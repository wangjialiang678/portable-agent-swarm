import { execFile, spawn } from 'node:child_process'
import { createHash, randomUUID } from 'node:crypto'
import { mkdir, readFile, rename, rm, writeFile } from 'node:fs/promises'
import { homedir } from 'node:os'
import { isAbsolute, join, resolve } from 'node:path'
import { createInterface } from 'node:readline'
import { fileURLToPath } from 'node:url'
import { promisify } from 'node:util'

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

function commandInput(input) {
  const text = input.trim()
  if (text === 'status' || text === 'help' || text === 'off') return { action: text }
  const task = text.replace(/^on(?:\s+|$)/u, '')
  return { action: 'on', task }
}

function explicitIntent(input, slashCommand) {
  const text = input.trim()
  if (text === slashCommand || (text.startsWith(slashCommand) && /\s/u.test(text[slashCommand.length]))) {
    return commandInput(text.slice(slashCommand.length))
  }
  if (disable.test(text)) return { action: 'off' }
  const match = enable.exec(text)
  if (match === null) return undefined
  const rest = text.slice(match[0].length).replace(/^[\s:：,，。]+/u, '')
  if (question.test(rest)) return undefined
  return { action: 'on' }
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
  const lines = createInterface({ input: child.stdout, crlfDelay: Infinity })
  await Promise.all([exited, (async () => {
    for await (const line of lines) {
      const entry = JSON.parse(line)
      if (entry.sender === 'coordinator' && entry.kind === 'mode'
          && (entry.text === 'swarm=on' || entry.text === 'swarm=off')) {
        mode = { active: entry.text === 'swarm=on', eventId: entry.id }
      }
    }
  })()])
  return mode
}

function statePath(stateRoot, sessionId) {
  const id = createHash('sha256').update(sessionId).digest('hex')
  return join(stateRoot, `${id}.json`)
}

async function readState(stateRoot, sessionId) {
  let binding
  try {
    binding = JSON.parse(await readFile(statePath(stateRoot, sessionId), 'utf8'))
  } catch (error) {
    if (error.code === 'ENOENT') return { active: false }
    throw error
  }
  const board = binding?.board
  if (typeof board !== 'string' || !isAbsolute(board)) throw new Error('无效的 DSH 蜂窝模式任务板绑定')
  return { board, active: false, ...await boardMode(board) }
}

async function bindBoard(stateRoot, sessionId, board) {
  await mkdir(stateRoot, { recursive: true, mode: 0o700 })
  const target = statePath(stateRoot, sessionId)
  const temporary = `${target}.${randomUUID()}.tmp`
  try {
    await writeFile(temporary, JSON.stringify({ board }), { flag: 'wx', mode: 0o600 })
    await rename(temporary, target)
  } finally {
    await rm(temporary, { force: true })
  }
}

async function notifyMembers(ctx, agent, state, signal) {
  const text = `协调员已切换为 swarm=${state.active ? 'on' : 'off'}。任务板 ${state.board}，事件 #${state.eventId}。请应用此模式并汇报现有任务。`
  try {
    const children = await ctx.subagents.listChildren(agent.id, signal)
    const running = children.filter(child => child.mode === 'continuable' && ctx.agents.get(child.id))
    const outcomes = await Promise.allSettled(running.map(child =>
      ctx.subagents.sendMessage(agent, child.id, [textBlock(text)], { signal }),
    ))
    const failures = running.filter((_, index) => outcomes[index].status === 'rejected')
    const warning = failures.length ? `；未确认送达 ${failures.map(child => child.id).join('、')}，成员再次运行时读取模式` : ''
    return `已通知 ${outcomes.length - failures.length} 位在场成员${warning}。`
  } catch (error) {
    return `未确认成员通知（${error.message}）。成员再次运行时读取模式。`
  }
}

function statusText(state) {
  return `swarm=${state.active ? 'on' : 'off'}${state.board ? ` · ${state.board}` : ''}${state.eventId === undefined ? '' : ` · #${state.eventId}`}`
}

function modelContext(state, isMember, note, singleTurn) {
  const notice = note ? ` ${note}` : ''
  if (!state.active) return `本会话蜂窝模式已关闭（${statusText(state)}）。${notice}`
  if (singleTurn) return `用户仅要求本轮单人处理。保留 ${statusText(state)}，从下一项任务恢复协作。`
  const instruction = isMember
    ? '你是成员，请守住分配范围，不递归派单，以同一块板记录交接。'
    : '本板已初始化，模式事件已写入。结合 portable-swarm Skill 按任务分工调用此宿主的原生子代理，给每位成员传递此板和范围。独立验证关键结果。'
  return `蜂窝模式。从本会话的持久状态恢复 ${statusText(state)}。通用任务板脚本 ${boardScript}。 ${instruction}${notice}`
}

export function apply(ctx, config = {}) {
  const commandName = config.commandName === 'portable-swarm' ? 'portable-swarm' : 'swarm'
  const slashCommand = `/${commandName}`
  const helpText = `${slashCommand} [on] [任务] · ${slashCommand} status · ${slashCommand} off`
  const stateRoot = resolve(process.env.DSH_HOME || join(homedir(), '.dsh'), 'portable-swarm')
  const transitions = new Map()
  const singleTasks = new WeakMap()

  async function changeMode(agent, action, signal) {
    const update = (transitions.get(agent.id) ?? Promise.resolve()).catch(() => {}).then(async () => {
      signal.throwIfAborted()
      const state = await readState(stateRoot, agent.id)
      const active = action === 'on'
      if (state.active === active) return { state }
      const board = state.board || await callBoard(['init'])
      if (!state.board) await bindBoard(stateRoot, agent.id, board)
      const eventId = Number(await callBoard([
        'post', board, '--sender', 'coordinator', '--to', '@all', '--kind', 'mode',
        '--text', `swarm=${active ? 'on' : 'off'}`,
      ]))
      const current = { active, board, eventId }
      return { state: current, notice: await notifyMembers(ctx, agent, current, signal) }
    })
    transitions.set(agent.id, update)
    try {
      return await update
    } finally {
      if (transitions.get(agent.id) === update) transitions.delete(agent.id)
    }
  }

  ctx.inject(['commands'], commandCtx => {
    commandCtx.commands.register({
      name: commandName,
      description: '启用或关闭本对话的蜂窝模式',
      input: { hint: 'on [任务] | off | status' },
      async handler({ agent, rawInput, signal }) {
        if (agent.session.header.parentSession) return { kind: 'error', text: `请在协调员所在的根对话操作 ${slashCommand}。` }
        const { action, task } = commandInput(rawInput)
        if (action === 'help') return { kind: 'success', text: helpText }
        if (action === 'status') return { kind: 'success', text: statusText(await readState(stateRoot, agent.id)) }
        const { state, notice } = await changeMode(agent, action, signal)
        if (task) agent.steer({ ...message(task), source: { kind: 'user' } })
        return { kind: 'success', text: [statusText(state), notice].filter(Boolean).join('\n') }
      },
    })
  })

  ctx.on('agent/pre-step', async ({ agent, messages, signal }, next) => {
    const decision = await next()
    if (decision.kind === 'reject' || messages.length === 0 || signal.aborted) return decision
    const parentId = agent.session.header.parentSession
    const human = messages.findLast(item => item.role === 'user' && item.source?.kind === 'user')
    const input = human?.content.filter(block => block.type === 'text').map(block => block.text).join('\n')
    if (!parentId && human) singleTasks.set(agent.session, skipDelegation.test(input.trim()))
    const intent = !parentId && input ? explicitIntent(input, slashCommand) : undefined
    try {
      const { state, notice } = intent?.action === 'on' || intent?.action === 'off'
        ? await changeMode(agent, intent.action, signal)
        : { state: await readState(stateRoot, parentId || agent.id) }
      if (!state.board && !intent) return decision
      if (intent?.action === 'status') {
        return { ...decision, messages: [...decision.messages, message(statusText(state))] }
      }
      if (intent?.action === 'help') {
        return { ...decision, messages: [...decision.messages, message(helpText)] }
      }
      return {
        ...decision,
        messages: [...decision.messages, message(modelContext(
          state, Boolean(parentId), notice, singleTasks.get(agent.session) === true,
        ))],
      }
    } catch (error) {
      return {
        ...decision,
        messages: [...decision.messages, message(`蜂窝模式状态不可用。向用户说明错误并按其要求继续。详情 ${error.message}`)],
      }
    }
  })
}
