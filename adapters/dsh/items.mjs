import { createHash, randomUUID } from 'node:crypto'

const answer = /^R([1-9]\d*)\/D([1-9]\d*)\s+([\s\S]+)$/iu
const reassign = /^R([1-9]\d*)\/I([1-9]\d*)\s+([\s\S]+)$/iu
const retry = /^R([1-9]\d*)$/iu
const noticeLabels = {
  assignment: '事项派发', decision_answer: '用户决定已答复', review: '事项待验收', revision: '事项退回',
}

export function itemCommand(input) {
  const command = /^(answer|reassign|retry)(?:\s+([\s\S]+))?$/u.exec(input.trim())
  if (!command) return undefined
  const [, action, value = ''] = command
  const pattern = action === 'answer' ? answer : action === 'reassign' ? reassign : retry
  const match = pattern.exec(value)
  if (!match) return { action: 'item-help' }
  return { action, run: match[1], id: match[2], value: match[3]?.trim() }
}

export function naturalItemCommand(input) {
  const reply = /^蜂窝答复(?:\s*[:：]\s*|\s+)([\s\S]+)$/u.exec(input)
  if (reply) return itemCommand(`answer ${reply[1]}`)
  const transfer = /^蜂窝转派(?:\s*[:：]\s*|\s+)(R[1-9]\d*\/I[1-9]\d*)\s+(?:给\s*)?([\s\S]+)$/iu.exec(input)
  return transfer ? itemCommand(`reassign ${transfer[1]} ${transfer[2]}`) : undefined
}

export function itemHelp(slashCommand) {
  return `${slashCommand} reassign R<轮次>/I<事项> <成员> · ${slashCommand} answer R<轮次>/D<决定> <答复> · ${slashCommand} retry R<轮次>`
}

const requestKey = (...parts) => 'dsh:' + createHash('sha256').update(JSON.stringify(parts)).digest('hex')
const extractRecipient = to => to.replace(/^@/u, '')
const availableChild = child => child.mode === 'continuable'
const failureText = (notice, error) => `#${notice.id} 待重试（${error.message}）`

function routeFor(children, identifier) {
  if (children.some(child => child.id === identifier)) return identifier
  const labelled = children.filter(child => child.label === identifier)
  if (labelled.length > 1) throw new Error('本聊天存在同名成员，请传原生会话 ID')
  return labelled[0]?.id ?? identifier
}

export async function relayItemNotices({ ctx, agent, board, callBoard, signal, runId, tried, select = () => true }) {
  if (signal?.aborted) return ''
  const rows = await callBoard(['pending', board, '--run', String(runId)])
  const notices = rows.split('\n').filter(Boolean).map(row => JSON.parse(row)).filter(notice =>
    Boolean(notice.notification)
    && notice.delivery_status !== 'sent'
    && select(notice)
    && !tried?.has(notice.id),
  )
  if (!notices.length) return ''
  let children
  const results = []
  for (const notice of notices) {
    if (signal?.aborted) break
    tried?.add(notice.id)
    const recipient = extractRecipient(notice.to)
    const delivery = status => ['delivery', board, '--run', String(runId), '--event',
      String(notice.id), '--recipient', recipient, '--status', status]
    let reservation
    try {
      reservation = JSON.parse(await callBoard(delivery('begin')))
    } catch (error) {
      results.push(failureText(notice, error))
      continue
    }
    if (!reservation.claimed) continue
    const finishDelivery = status => callBoard([...delivery(status), '--attempt', String(reservation.delivery_attempt)])
    const action = noticeLabels[notice.notification] ?? '协作事项更新'
    const payload = `${action}。打开蜂窝板 ${board}，轮次 R${runId}，通知 #${notice.id}，事项 I${notice.item_id}。收件身份 ${recipient}。用 pending --recipient 查看本人的待办，再按事件编号 ack --json。以 claimed:true 为准。进度、交付和验收使用原事项编号。`
    const local = recipient === 'coordinator' || recipient === agent.id
    try {
      if (local) {
        agent.steer({ id: randomUUID(), role: 'user',
          source: { kind: 'portable-swarm', form: 'instructions' },
          content: [{ type: 'text', text: payload }] })
      } else {
        children ??= await ctx.subagents.listChildren(agent.id, signal)
        const target = children.find(child => availableChild(child) && child.id === recipient)
        if (!target) throw new Error('原生接收者不在本聊天，或会话不可继续')
        const send = ctx.subagents.followup ?? ctx.subagents.sendMessage
        if (!send) throw new Error('本宿主未提供原生唤醒入口')
        const receipt = await send.call(ctx.subagents, agent, target.id, [{ type: 'text', text: payload }], {
          source: { kind: 'coordinator', form: 'relay', senderSessionId: agent.id }, signal,
        })
        if (typeof receipt !== 'string' || !receipt) throw new Error('宿主未返回接收凭据')
      }
    } catch (error) {
      try {
        await finishDelivery('failed')
      } catch (persistError) {
        results.push(`#${notice.id} 投递未确认，回执未能写入任务板（${persistError.message}）`)
        continue
      }
      results.push(failureText(notice, error))
      continue
    }
    try {
      await finishDelivery('sent')
      results.push(`#${notice.id} ${local ? '已在协调者会话提示，等待领取' : '宿主已接收，等待成员领取'}`)
    } catch (error) {
      results.push(`#${notice.id} 宿主已接收，任务板回执未能写入（${error.message}）`)
    }
  }
  return results.join('。')
}

export async function operateOnItem({ ctx, agent, state, intent, callBoard, signal, slashCommand }) {
  if (intent.action === 'item-help') return itemHelp(slashCommand)
  if (!state.board || state.legacy) return '请在事项或决定所在的原聊天操作。'
  const board = state.board
  const runId = intent.run
  const scope = ['--run', runId]
  const relay = select => relayItemNotices({ ctx, agent, board, callBoard, signal, runId, select })
  if (intent.action === 'retry') return (await relay()) || `R${runId} 没有可重试的事项通知。`

  let itemId = intent.id
  let decision
  if (intent.action === 'answer') {
    const decisions = JSON.parse(await callBoard(['decisions', board, ...scope, '--decision', intent.id]))
    decision = decisions.find(row => String(row.id) === intent.id)
    if (!decision) return `当前聊天的 R${runId} 没有决定 D${intent.id}。`
    itemId = String(decision.item_id)
  }
  const items = JSON.parse(await callBoard(['items', board, ...scope]))
  const item = items.find(row => String(row.id) === itemId)
  if (!item) return `当前聊天的 R${runId} 没有事项 I${itemId}。`
  const args = ['item', intent.action, board, ...scope, '--item', itemId, '--version', String(item.version)]
  let report
  if (intent.action === 'answer') {
    if (decision.state === 'answered') {
      if (decision.answer !== intent.value) return `R${runId}/D${intent.id} 已记录答复。`
      const delivery = await relay(notice => notice.notification === 'decision_answer'
        && String(notice.item_id) === itemId && notice.item_version === decision.answered_version)
      return [`R${runId}/D${intent.id} 的答复已在原聊天记录。`, delivery].filter(Boolean).join('\n')
    }
    args.push('--decision', intent.id, `--summary=${intent.value}`, '--request-id', requestKey('answer', intent.id))
    report = `已在原聊天记录 R${runId}/D${intent.id} 的答复。`
  } else {
    const children = await ctx.subagents.listChildren(agent.id, signal).catch(() => [])
    const target = routeFor(children, extractRecipient(intent.value))
    if (item.assignee === target) {
      const delivery = await relay(notice => notice.notification === 'assignment' && String(notice.item_id) === itemId)
      return [`R${runId}/I${itemId} 已指派给 ${target}。`, delivery].filter(Boolean).join('\n')
    }
    args.push('--actor', 'coordinator', '--assignee', target,
      '--request-id', requestKey('reassign', runId, itemId, item.version, target))
    report = `已将 R${runId}/I${itemId} 转派给 ${target}。`
  }
  signal?.throwIfAborted()
  const update = JSON.parse(await callBoard(args))
  const result = update.notification_id ? await relay(notice => notice.id === update.notification_id) : ''
  return [report, result].filter(Boolean).join('\n')
}
