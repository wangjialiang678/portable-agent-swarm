import { execFile, spawn } from 'node:child_process'
import { createHash, randomUUID } from 'node:crypto'
import { readFile, stat } from 'node:fs/promises'
import { homedir } from 'node:os'
import { isAbsolute, join, resolve } from 'node:path'
import { createInterface } from 'node:readline'
import { fileURLToPath } from 'node:url'
import { promisify } from 'node:util'
import { itemCommand, itemHelp, naturalItemCommand, operateOnItem, relayItemNotices } from './items.mjs'

export const name = 'portable-swarm'
export const inject = ['agents', 'subagents']

const run = promisify(execFile)
const boardScript = fileURLToPath(new URL(
  '../../skills/portable-swarm/scripts/swarm_board.py', import.meta.url,
))
const contextSource = { kind: 'portable-swarm', form: 'instructions' }
const modePattern = '(?:蜂窝模式|蜂群模式|swarm(?:[ \\t]*模式)?)'
const delimiter = '(?=$|[\\s:：,，。])'
const enable = new RegExp(
  `^(?:请\\s*)?(?:(?:这次|本轮|本对话|接下来)\\s*)?(?:(?:开启|启用|打开|进入|切换到|使用|用|启动)\\s*)?${modePattern}${delimiter}`,
  'iu',
)
const disable = new RegExp(`^(?:请\\s*)?(?:关闭|停止|退出|停用)\\s*${modePattern}${delimiter}`, 'iu')
const question = /^(?:怎么|如何|是什么|有什么|有没有|可以吗|能否|是否|介绍|用法|例子|的用法|[?？])/u
const skipDelegation = /^(?:仅这次单人|仅本轮单人|这次单人|本轮单人)(?=$|[\s:：,，。])/u
const outcomeLabels = { completed: '已完成', failed: '以失败结束', interrupted: '已中止' }

function commandInput(input) {
  const text = input.trim()
  const item = itemCommand(text)
  if (item) return item
  if (text === 'status' || text === 'help' || text === 'off') return { action: text }
  const recap = /^(finish|review)(?:\s+(.*))?$/su.exec(text)
  if (recap) return { action: recap[1], argument: recap[2] }
  const task = text.replace(/^on(?:\s+|$)/u, '')
  return { action: 'on', task }
}

function explicitIntent(input, slashCommand) {
  const text = input.trim()
  if (text === slashCommand || (text.startsWith(slashCommand) && /\s/u.test(text[slashCommand.length]))) {
    return commandInput(text.slice(slashCommand.length))
  }
  const item = naturalItemCommand(text)
  if (item) return item
  if (disable.test(text)) return { action: 'off' }
  const match = enable.exec(text)
  if (match === null) return undefined
  const rest = text.slice(match[0].length).replace(/^[\s:：,，。]+/u, '')
  if (question.test(rest)) return undefined
  return { action: 'on', task: rest }
}

function textBlock(text) {
  return { type: 'text', text }
}

function message(text) {
  return { id: randomUUID(), role: 'user', source: contextSource, content: [textBlock(text)] }
}

async function callBoard(args) {
  return (await run('python3', [boardScript, ...args], { timeout: 35_000 })).stdout.trim()
}

async function boardMode(board) {
  const child = spawn('python3', [boardScript, 'read', board], {
    stdio: ['ignore', 'pipe', 'pipe'],
    timeout: 35_000,
  })
  let diagnostic = ''
  child.stderr.on('data', bytes => { diagnostic = (diagnostic + bytes).slice(-3000) })
  const exited = new Promise((accept, reject) => {
    child.once('error', reject)
    child.once('close', code => {
      if (code === 0) accept()
      else reject(new Error(diagnostic.trim() || `swarm_board read exited with ${code}`))
    })
  })
  let mode
  let itemEvents = false
  const members = new Map()
  const lines = createInterface({ input: child.stdout, crlfDelay: Infinity })
  await Promise.all([exited, (async () => {
    for await (const line of lines) {
      const entry = JSON.parse(line)
      if (entry.sender === 'coordinator' && entry.kind === 'mode'
          && (entry.text === 'swarm=on' || entry.text === 'swarm=off')) {
        mode = { active: entry.text === 'swarm=on', eventId: entry.id }
      }
      if (entry.kind === 'item') itemEvents = true
      if (entry.kind === 'member') {
        try {
          const member = JSON.parse(entry.text)
          if (typeof member?.name === 'string') members.set(member.name, member.state)
        } catch {
          // A free-form message with this kind is not a member snapshot.
        }
      }
    }
  })()])
  return { ...mode, members, itemEvents }
}

function legacyStatePath(stateRoot, sessionId) {
  const id = createHash('sha256').update(sessionId).digest('hex')
  return join(stateRoot, `${id}.json`)
}

async function readLegacyBoard(stateRoot, sessionId) {
  let binding
  try {
    binding = JSON.parse(await readFile(legacyStatePath(stateRoot, sessionId), 'utf8'))
  } catch (error) {
    if (error.code === 'ENOENT') return undefined
    throw error
  }
  const board = binding?.board
  if (typeof board !== 'string' || !isAbsolute(board)) throw new Error('无效的 DSH 蜂窝模式任务板绑定')
  return board
}

async function exists(board) {
  try {
    if (!(await stat(board)).isFile()) throw new Error(`任务板路径不是文件 ${board}`)
    return true
  } catch (error) {
    if (error.code === 'ENOENT') return false
    throw error
  }
}

function chatArgs(sessionId) {
  return ['--host', 'dsh', '--chat', sessionId]
}

async function readState(stateRoot, sessionId) {
  const persistent = await callBoard(['path', ...chatArgs(sessionId)])
  if (await exists(persistent)) return { board: persistent, active: false, ...await boardMode(persistent) }
  const legacy = await readLegacyBoard(stateRoot, sessionId)
  if (!legacy) return { active: false }
  if (!await exists(legacy)) return { active: false, stale: legacy }
  return { board: legacy, legacy, active: false, ...await boardMode(legacy) }
}

async function persistentState(state, sessionId) {
  if (state.board && !state.legacy) return state
  const args = state.legacy ? ['--legacy-board', state.legacy] : []
  const board = await callBoard(['init', ...chatArgs(sessionId), ...args])
  return { board, active: false, ...await boardMode(board) }
}

async function notifyMembers(ctx, agent, state, signal) {
  const text = `协调员已切换为 swarm=${state.active ? 'on' : 'off'}。任务板 ${state.board}，事件 #${state.eventId}。请应用此模式并汇报现有任务。`
  try {
    const children = await ctx.subagents.listChildren(agent.id, signal)
    const running = children.filter(child => {
      const member = child.mode === 'continuable' && ctx.agents.get(child.id)
      return member && member.status !== 'idle'
    })
    const send = ctx.subagents.followup ?? ctx.subagents.sendMessage
    const outcomes = await Promise.allSettled(running.map(async child => {
      await send.call(ctx.subagents, agent, child.id, [textBlock(text)], {
        source: { kind: 'coordinator', form: 'relay', senderSessionId: agent.id }, signal,
      })
    }))
    const failures = running.filter((_, index) => outcomes[index].status === 'rejected')
    const warning = failures.length ? `；未确认送达 ${failures.map(child => child.id).join('、')}，成员再次运行时读取模式` : ''
    return `宿主已接收 ${outcomes.length - failures.length} 条成员通知${warning}。`
  } catch (error) {
    return `未确认成员通知（${error.message}）。成员再次运行时读取模式。`
  }
}

function statusText(state) {
  const mode = `swarm=${state.active ? 'on' : 'off'}${state.board ? ` · ${state.board}` : ''}${state.eventId === undefined ? '' : ` · #${state.eventId}`}`
  const stale = state.stale ? `\n旧任务板已丢失（${state.stale}），重新启用可建立本聊天的新板。` : ''
  const active = Array.from(state.members ?? []).filter(([, status]) => status === 'active')
  const members = active.length ? `\n活跃成员 ${active.map(([name]) => name).join('、')}` : ''
  return `${mode}${members}${stale}`
}

function modelContext(state, isMember, note, singleTurn, taskKey, current) {
  const notice = note ? ` ${note}` : ''
  if (!state.active) return `本会话蜂窝模式已关闭（${statusText(state)}）。${notice}`
  if (singleTurn) return `用户仅要求本轮单人处理。保留 ${statusText(state)}，从下一项任务恢复协作。`
  const round = current && current.finished_at_ms == null
    ? ` 未收尾轮次 ${current.run_id}（键 ${current.key}）。继续既有任务时复用该轮，先检查 pending 并按宿主机制补发。`
    : ''
  const itemInstructions = isMember
    ? '事项通知先看自己的 pending 和事件编号，再用 ack --json 确认。需要用户决定时在板上 ask，向领队原生发送轮次和决定编号。'
    : '事项用看板的 item 协议。登记 DSH 原生子会话 ID 作为事项接手者与提问者身份。适配器代发事项转派及答复通知；向用户报宿主接收、成员领取或待重试的实际状态。用户决定须来自当前根聊天的真实用户输入。'
  const instruction = isMember
    ? '你是成员。按简报的 run_id 和职责工作，用原生消息与任务板记录交接，按事件 ID 确认接手。'
    : `按 portable-swarm Skill 先估算并行收益。真正的新任务用 start ${taskKey ? `及该任务键 ${taskKey}` : '及新的稳定任务键'} 单开一轮，恢复任务沿用原 run_id。给原生子代理传板、run_id 和职责。核实交付后用 finish --outcome completed --require-ack --findings-only 收尾，仍有待领取交接则先补发。失败或中止分别用 failed 或 interrupted，保留欠项。只在命令返回协作问题时于聊天报告事实、影响和改法。纯状态或模式指令不建轮。`
  return `蜂窝模式。从本会话的持久状态恢复 ${statusText(state)}。通用任务板脚本 ${boardScript}。${round} ${instruction} ${itemInstructions}${notice}`
}

export function apply(ctx, config = {}) {
  const commandName = config.commandName === 'portable-swarm' ? 'portable-swarm' : 'swarm'
  const slashCommand = `/${commandName}`
  const helpText = `${slashCommand} [on] [任务] · ${slashCommand} status · ${slashCommand} off · ${slashCommand} review [轮次编号] · ${slashCommand} finish [completed|failed|interrupted] · ${itemHelp(slashCommand)}`
  const stateRoot = resolve(process.env.DSH_HOME || join(homedir(), '.dsh'), 'portable-swarm')
  const itemActions = new Set(['answer', 'reassign', 'retry', 'item-help'])
  const transitions = new Map()
  const singleTasks = new WeakMap()
  const turnChecks = new WeakMap()
  const itemRequests = new WeakMap()
  const relayChecks = new WeakMap()

  function itemOperation(agent, state, intent, signal) {
    return operateOnItem({ ctx, agent, state, intent, callBoard, signal, slashCommand })
  }

  function relayForTurn(agent, state, turn, runId, signal) {
    let check = relayChecks.get(agent.session)
    if (!check || check.turn !== turn) {
      check = { turn, tried: new Set() }
      relayChecks.set(agent.session, check)
    }
    return relayItemNotices({ ctx, agent, board: state.board, callBoard, signal, runId, tried: check.tried })
  }

  async function changeMode(agent, action, signal) {
    const update = (transitions.get(agent.id) ?? Promise.resolve()).catch(() => {}).then(async () => {
      signal.throwIfAborted()
      const previous = await readState(stateRoot, agent.id)
      const active = action === 'on'
      if (previous.active === active && (!active || !previous.legacy)) return { state: previous }
      const state = await persistentState(previous, agent.id)
      if (state.active !== active) {
        state.eventId = Number(await callBoard([
          'post', state.board, '--sender', 'coordinator', '--to', '@all', '--kind', 'mode',
          '--text', `swarm=${active ? 'on' : 'off'}`,
        ]))
        state.active = active
      }
      const recovery = previous.stale ? '旧任务板已丢失，已为本聊天建立新板。' : ''
      const delivery = await notifyMembers(ctx, agent, state, signal)
      return { state, notice: [recovery, delivery].filter(Boolean).join(' ') }
    })
    transitions.set(agent.id, update)
    try {
      return await update
    } finally {
      if (transitions.get(agent.id) === update) transitions.delete(agent.id)
    }
  }

  async function roundCommand(state, { action, argument }) {
    if (action === 'finish') {
      const outcome = argument ?? 'completed'
      if (!Object.hasOwn(outcomeLabels, outcome)) return helpText
      if (!state.board || state.legacy) return '本会话没有已开始的任务轮次。'
      const guard = outcome === 'completed' ? ['--require-ack'] : []
      const result = JSON.parse(await callBoard(['finish', state.board, '--outcome', outcome, ...guard]))
      const findings = await callBoard(['review', state.board, '--run', String(result.run_id), '--findings-only'])
      const status = `第 ${result.run_id} 轮${outcomeLabels[result.outcome]}。`
      return findings ? `${status}\n\n${findings}` : status
    }
    if (argument && !/^[1-9]\d*$/u.test(argument)) return helpText
    if (!state.board || state.legacy) return ''
    return callBoard(['review', state.board, '--findings-only', ...(argument ? ['--run', argument] : [])])
  }

  ctx.inject(['commands'], commandCtx => {
    commandCtx.commands.register({
      name: commandName,
      description: '管理本对话的蜂窝模式、事项和用户决定',
      input: { hint: 'on [任务] | off | status | review [轮次] | finish [结果] | reassign R…/I… 成员 | answer R…/D… 答复 | retry R…' },
      async handler({ agent, rawInput, signal }) {
        if (agent.session.header.parentSession) return { kind: 'error', text: `请在协调员所在的根对话操作 ${slashCommand}。` }
        const intent = commandInput(rawInput)
        const { action, task } = intent
        if (action === 'help') return { kind: 'success', text: helpText }
        try {
          if (itemActions.has(action)) {
            const state = await readState(stateRoot, agent.id)
            return { kind: 'success', text: await itemOperation(agent, state, intent, signal) }
          }
          if (action === 'status' || action === 'review' || action === 'finish') {
            const state = await readState(stateRoot, agent.id)
            const text = action === 'status' ? statusText(state) : await roundCommand(state, intent)
            return { kind: 'success', text }
          }
          const { state, notice } = await changeMode(agent, action, signal)
          if (task) agent.steer({ ...message(task), source: { kind: 'user' } })
          return { kind: 'success', text: [statusText(state), notice].filter(Boolean).join('\n') }
        } catch (error) {
          return { kind: 'error', text: `蜂窝模式操作失败。${error.stderr?.trim() || error.message}` }
        }
      },
    })
  })

  ctx.on('agent/pre-step', async ({ agent, messages, turn, signal }, next) => {
    const decision = await next()
    if (decision.kind === 'reject' || messages.length === 0 || signal.aborted) return decision
    const parentId = agent.session.header.parentSession
    const human = messages.findLast(item => item.role === 'user' && item.source?.kind === 'user')
    const input = human?.content.filter(block => block.type === 'text').map(block => block.text).join('\n')
    if (!parentId && human) singleTasks.set(agent.session, skipDelegation.test(input.trim()))
    const intent = !parentId && input ? explicitIntent(input, slashCommand) : undefined
    try {
      let { state, notice } = intent?.action === 'on' || intent?.action === 'off'
        ? await changeMode(agent, intent.action, signal)
        : { state: await readState(stateRoot, parentId || agent.id) }
      if (!state.board && !state.stale && !intent) return decision
      if (intent?.action === 'status') {
        return { ...decision, messages: [...decision.messages, message(statusText(state))] }
      }
      if (intent?.action === 'help') {
        return { ...decision, messages: [...decision.messages, message(helpText)] }
      }
      if (intent?.action === 'review' || intent?.action === 'finish') {
        const result = await roundCommand(state, intent)
        const instruction = result ? `向用户简短转述以下结果。\n${result}` : '命令已执行。返回空文本。'
        return { ...decision, messages: [...decision.messages, message(instruction)] }
      }
      if (itemActions.has(intent?.action)) {
        let request = itemRequests.get(agent.session)
        if (request?.id !== human.id) {
          request = { id: human.id, result: itemOperation(agent, state, intent, signal) }
          itemRequests.set(agent.session, request)
        }
        const result = await request.result
        return { ...decision, messages: [...decision.messages, message(`用户的事项操作已处理。请转述以下结果。\n${result}`)] }
      }
      const singleTurn = singleTasks.get(agent.session) === true
      if (!parentId && human && state.active && state.legacy && !singleTurn) {
        state = await persistentState(state, agent.id)
        notice = await notifyMembers(ctx, agent, state, signal)
      }
      const current = !parentId && state.active && !singleTurn && !state.legacy
        ? JSON.parse(await callBoard(['current', state.board]))
        : null
      if (state.itemEvents && current?.finished_at_ms === null) {
        const delivery = await relayForTurn(agent, state, turn, current.run_id, signal)
        notice = [notice, delivery].filter(Boolean).join('。')
      }
      const taskKey = human?.id && `dsh:${human.id}`
      if (!parentId && state.active && !singleTurn && taskKey && (!intent || intent.task)) {
        const previous = turnChecks.get(agent.session)
        if (previous?.turn !== turn || previous?.taskKey !== taskKey) {
          turnChecks.set(agent.session, { turn, taskKey, reminded: false })
        }
      }
      return {
        ...decision,
        messages: [...decision.messages, message(modelContext(
          state, Boolean(parentId), notice, singleTurn, taskKey, current,
        ))],
      }
    } catch (error) {
      return {
        ...decision,
        messages: [...decision.messages, message(`蜂窝模式操作未完成。向用户说明原因并按实际状态继续。详情 ${error.stderr?.trim() || error.message}`)],
      }
    }
  })

  ctx.on('agent/turn-stopping', async ({ agent, turn, signal }) => {
    const check = turnChecks.get(agent.session)
    if (!check || check.turn !== turn || check.reminded || signal.aborted) return
    try {
      const state = await readState(stateRoot, agent.id)
      if (!state.active || state.legacy) return
      const current = JSON.parse(await callBoard(['current', state.board, '--key', check.taskKey]))
      if (!current || current.finished_at_ms !== null || signal.aborted) return
      const delivery = state.itemEvents ? await relayForTurn(agent, state, turn, current.run_id, signal) : ''
      const pending = await callBoard(['pending', state.board, '--run', String(current.run_id)])
      if (signal.aborted) return
      check.reminded = true
      const handoff = pending ? '先检查 pending 并通过宿主补发仍需处理的交接。' : ''
      agent.steer(message(`蜂窝板 ${state.board} 的轮次 ${current.run_id} 仍开放。${handoff}${delivery ? `本轮事项通知结果 ${delivery}。` : ''}核实交付和实际结果。正常完成用 finish --outcome completed --require-ack --findings-only。失败或中止用 failed 或 interrupted 保留欠项。只在命令有输出时报告可改进的协作问题。仍依赖外部输入时保留轮次并说明。`))
    } catch (error) {
      if (signal.aborted) return
      check.reminded = true
      agent.steer(message(`蜂窝轮次无法核对收尾。请向用户说明现有结果和待验证状态。详情 ${error.stderr?.trim() || error.message}`))
    }
  })
}
