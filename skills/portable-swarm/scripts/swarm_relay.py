"""Self-contained item relay and member direct-relation view assets for Portable Agent Swarm."""

STYLE = """
.rl-root {
  --rl-bg: #ffffff;
  --rl-hover: #f5f5f5;
  --rl-selected: #eaeaea;
  --rl-rule: #e5e5e5;
  --rl-rule-soft: #ececec;
  --rl-rule-strong: #d4d4d4;
  --rl-ink: #0a0a0a;
  --rl-ink-2: #404040;
  --rl-muted: #696969;
  --rl-active: #2563eb;
  --rl-waiting: #ca8a04;
  --rl-complete: #15803d;
  --rl-blocked: #dc2626;
  --rl-unknown: #737373;
  background: var(--rl-bg);
  color: var(--rl-ink);
  border: 1px solid var(--rl-rule);
  border-radius: 12px;
  display: grid;
  min-width: 0;
  overflow: hidden;
  font-family: var(--font-sans);
}
:where(.rl-root button) { font: inherit; color: inherit; background: none; border: 0; padding: 0; text-align: left; cursor: pointer; }
.rl-root button:focus-visible { outline: 2px solid #171717; outline-offset: 2px; border-radius: 6px; }

.rl-head {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: 0.65rem 1rem; padding: 0.88rem 1.15rem; border-bottom: 1px solid var(--rl-rule-soft); background: var(--rl-bg);
}
.rl-head-title { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.35rem 0.65rem; min-width: 0; }
.rl-head-title h2 { font-size: 16px; font-weight: 650; color: var(--rl-ink); letter-spacing: -0.015em; }
.rl-head-note { font-size: 12px; color: var(--rl-muted); }

.rl-switcher { display: inline-flex; align-items: center; gap: 2px; padding: 3px; border: 1px solid var(--rl-rule); border-radius: 8px; background: var(--rl-bg); }
.rl-switch-btn { padding: 5px 12px; border-radius: 6px; font-size: 12.5px; font-weight: 500; color: var(--rl-muted); white-space: nowrap; transition: background-color 120ms ease, color 120ms ease; }
.rl-switch-btn:hover { background: var(--rl-hover); color: var(--rl-ink); }
.rl-switch-btn[aria-selected="true"] { background: var(--rl-selected); color: var(--rl-ink); font-weight: 600; }

.rl-body { padding: 1rem 1.15rem 1.15rem; display: grid; gap: 1rem; min-width: 0; background: var(--rl-bg); }
.rl-pills { display: flex; flex-wrap: wrap; gap: 6px; }
.rl-pill {
  display: inline-flex; align-items: center; gap: 5px; padding: 4px 10px;
  border: 1px solid var(--rl-rule); border-radius: 999px; background: #ffffff;
  color: var(--rl-muted); font-size: 12px; font-weight: 500; white-space: nowrap;
  transition: background-color 120ms ease, border-color 120ms ease, color 120ms ease;
}
.rl-pill:hover { background: var(--rl-hover); color: var(--rl-ink); }
.rl-pill[aria-pressed="true"], .rl-pill[aria-selected="true"] { background: var(--rl-selected); border-color: var(--rl-rule-strong); color: var(--rl-ink); font-weight: 600; }
.rl-pill-count { font-family: var(--font-mono); font-size: 11px; font-variant-numeric: tabular-nums; color: var(--rl-muted); }

.rl-dot { width: 7px; height: 7px; border-radius: 50%; flex: 0 0 auto; background: var(--rl-unknown); }
.rl-dot.st-in_progress { background: var(--rl-active); }
.rl-dot.st-assigned, .rl-dot.st-delivered { background: var(--rl-waiting); }
.rl-dot.st-accepted { background: var(--rl-complete); }
.rl-dot.st-returned { background: var(--rl-blocked); }

.rl-chip {
  display: inline-flex; align-items: center; gap: 5px; padding: 2px 8px; border-radius: 999px;
  border: 1px solid var(--rl-rule); background: #ffffff; color: var(--rl-ink-2);
  font-size: 12px; font-weight: 500; white-space: nowrap;
}
.rl-chip.is-returned { border-color: #fecaca; color: var(--rl-blocked); }
.rl-chip.is-wait { border-color: #fde047; color: #854d0e; }
.rl-chip.is-good { border-color: #bbf7d0; color: var(--rl-complete); }
.rl-chip.is-active { border-color: #bfdbfe; color: var(--rl-active); }

.rl-code {
  display: inline-flex; align-items: center; padding: 2px 7px; border-radius: 6px;
  border: 1px solid var(--rl-rule); background: #ffffff; color: var(--rl-ink-2);
  font-family: var(--font-mono); font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap;
}
.rl-ver { font-family: var(--font-mono); font-size: 11px; color: var(--rl-muted); font-variant-numeric: tabular-nums; }
.rl-time { font-size: 11.5px; font-family: var(--font-mono); font-variant-numeric: tabular-nums; color: var(--rl-muted); white-space: nowrap; }
.rl-actor-text { font-weight: 600; font-size: 13.5px; color: var(--rl-ink); }
.rl-arrow { color: var(--rl-muted); font-size: 12.5px; padding: 0 2px; }

.rl-list, .rl-trail, .rl-sublist { list-style: none; padding: 0; margin: 0; display: grid; gap: 0.72rem; }
.rl-trail, .rl-sublist { gap: 0.45rem; }
.rl-item { display: grid; gap: 0.65rem; padding: 0.88rem 1rem; border: 1px solid var(--rl-rule); border-radius: 10px; background: #ffffff; min-width: 0; }
.rl-item.is-returned { border-color: #fecaca; }
.rl-item.has-decision { border-color: #fde047; }
.rl-item-head { display: flex; flex-wrap: wrap; align-items: flex-start; justify-content: space-between; gap: 0.45rem 0.85rem; }
.rl-item-id { display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; min-width: 0; flex: 1 1 16rem; }
.rl-item-title { font-size: 15px; font-weight: 600; line-height: 1.48; color: var(--rl-ink); overflow-wrap: anywhere; }
.rl-item-badges { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 0.36rem; }

.rl-facts { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.55rem 0.9rem; padding-top: 0.56rem; border-top: 1px solid var(--rl-rule-soft); margin: 0; }
.rl-fact { display: grid; gap: 2px; min-width: 0; align-content: start; }
.rl-fact dt { font-size: 11.5px; font-weight: 600; color: var(--rl-muted); }
.rl-fact dd { margin: 0; font-size: 13.5px; line-height: 1.48; color: var(--rl-ink); overflow-wrap: anywhere; display: flex; flex-wrap: wrap; align-items: center; gap: 0.25rem 0.38rem; }
.rl-muted { color: var(--rl-muted); font-size: 12.5px; }

.rl-box { display: grid; gap: 0.38rem; padding: 0.62rem 0.78rem; border: 1px solid var(--rl-rule); border-radius: 8px; background: #ffffff; min-width: 0; }
.rl-box.is-decision { border-color: #fde047; }
.rl-box.is-return { border-color: #fecaca; }
.rl-box-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.3rem 0.6rem; font-size: 12px; color: var(--rl-muted); }
.rl-box-title { font-weight: 600; color: var(--rl-ink); }
.rl-box.is-decision .rl-box-title { color: #854d0e; }
.rl-box.is-return .rl-box-title { color: var(--rl-blocked); }
.rl-box-text { font-size: 13.5px; line-height: 1.5; color: var(--rl-ink); overflow-wrap: anywhere; }
.rl-row-line { display: grid; gap: 3px; padding-top: 0.38rem; border-top: 1px solid var(--rl-rule-soft); }
.rl-row-line:first-child { padding-top: 0; border-top: 0; }

.rl-item-foot { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.4rem 0.75rem; padding-top: 0.42rem; border-top: 1px solid var(--rl-rule-soft); }
.rl-toggle-btn { display: inline-flex; align-items: center; gap: 5px; padding: 4px 9px; border: 1px solid var(--rl-rule); border-radius: 6px; background: #ffffff; color: var(--rl-ink-2); font-size: 12px; font-weight: 500; transition: background-color 120ms ease; }
.rl-toggle-btn:hover { background: var(--rl-hover); border-color: var(--rl-rule-strong); color: var(--rl-ink); }
.rl-toggle-btn[aria-expanded="true"] { background: var(--rl-selected); border-color: var(--rl-rule-strong); color: var(--rl-ink); }

.rl-step { display: grid; gap: 4px; padding: 0.56rem 0.72rem; border: 1px solid var(--rl-rule-soft); border-radius: 8px; background: #ffffff; min-width: 0; }
.rl-step.is-returned { border-color: #fecaca; }
.rl-step-top { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.3rem 0.65rem; }
.rl-step-main { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 0.3rem; min-width: 0; font-size: 13px; color: var(--rl-ink-2); }
.rl-step-summary { font-size: 13.5px; line-height: 1.5; color: var(--rl-ink); overflow-wrap: anywhere; }
.rl-step-detail { min-width: 0; overflow-wrap: anywhere; }

.rl-sec { display: grid; gap: 0.58rem; min-width: 0; }
.rl-sec-head { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 0.3rem 0.75rem; }
.rl-sec-head h3 { font-size: 13.5px; font-weight: 600; color: var(--rl-ink); }
.rl-member-bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.45rem 0.8rem; padding: 0.65rem 0.85rem; border: 1px solid var(--rl-rule-soft); border-radius: 9px; background: #ffffff; }
.rl-member-meta { display: grid; gap: 2px; min-width: 0; }
.rl-member-name-row { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; }
.rl-member-name { font-size: 14.5px; font-weight: 600; color: var(--rl-ink); }
.rl-member-task { font-size: 13.5px; color: var(--rl-ink-2); overflow-wrap: anywhere; }

.rl-empty { padding: 1.45rem 1rem; border: 1px solid var(--rl-rule-soft); border-radius: 10px; background: #ffffff; text-align: center; display: grid; gap: 4px; justify-items: center; }
.rl-empty strong { font-size: 14px; font-weight: 600; color: var(--rl-ink-2); }
.rl-empty span { font-size: 12.5px; color: var(--rl-muted); line-height: 1.5; }

@media (max-width: 52rem) {
  .rl-facts { grid-template-columns: minmax(0, 1fr); }
}
@media (max-width: 34rem) {
  .rl-head { padding: 0.75rem 0.85rem; }
  .rl-body { padding: 0.82rem 0.85rem 0.95rem; gap: 0.85rem; }
  .rl-switcher { width: 100%; display: grid; grid-template-columns: repeat(2, 1fr); }
  .rl-switch-btn { text-align: center; padding: 6px 8px; }
  .rl-item { padding: 0.75rem 0.82rem; }
}
"""


SCRIPT = r"""
function renderItemRelay({
  items: rawItems, members: rawMembers, handoffs: rawHandoffs,
  el, actorButton, formatTime, selectedMember, onSelectMember, runId, renderMessageDetail,
} = {}) {
  const store = renderItemRelay._runs || (renderItemRelay._runs = new Map());
  const scopeKey = String(runId ?? "default");
  if (!store.has(scopeKey)) store.set(scopeKey, { mode: "items", filter: "all", member: null, lastPropMember: null, expanded: new Set() });
  const state = store.get(scopeKey);
  const mk = typeof el === "function" ? el : (tag, text, cls) => {
    const n = document.createElement(tag);
    if (text != null) n.textContent = String(text);
    if (cls) n.className = cls;
    return n;
  };
  const isAll = v => typeof v === "string" && ["all", "@all", "*"].includes(v.trim().toLowerCase());
  const items = Array.isArray(rawItems) ? rawItems : [];
  const members = Array.isArray(rawMembers) ? rawMembers : [];
  const membersMap = new Map(members.filter(m => m && m.name).map(m => [m.name, m]));
  const handoffs = (Array.isArray(rawHandoffs) ? rawHandoffs : []).filter(h =>
    h && h.from && h.to && !isAll(h.from) && !isAll(h.to) && h.from !== h.to
  );

  const STATE_META = {
    assigned: ["已指派待接手", "is-wait"], in_progress: ["进行中", "is-active"],
    delivered: ["已交付待验收", "is-wait"], returned: ["已退回修改", "is-returned"], accepted: ["已验收通过", "is-good"],
  };
  const ACTION_META = {
    create: ["创建", ""], reassign: ["改派", ""], claim: ["已接手", "is-good"], deliver: ["提交交付", "is-wait"],
    return: ["退回修改", "is-returned"], accept: ["验收通过", "is-good"], ask: ["发起提问", "is-wait"], answer: ["用户决定", "is-good"],
  };
  const KIND_LABEL = { handoff: "定向交接", assign: "分派", ready: "交付", check: "送交验收", message: "定向消息" };
  const nameOf = id => membersMap.get(id)?.displayName || id || "未命名成员";
  const actorEl = (id, pfx) => !id ? null : (typeof actorButton === "function" ? actorButton(id, pfx) : mk("span", nameOf(id), "rl-actor-text"));

  function timeEl(val) {
    if (val == null || val === "") return null;
    if (typeof formatTime === "function") {
      const out = formatTime(val);
      if (out && typeof out === "object" && out.nodeType) return out;
      if (typeof out === "string" && out.trim() && out.trim() !== "—") {
        const d = new Date(val), n = mk(Number.isNaN(d.getTime()) ? "span" : "time", out.trim(), "rl-time");
        if (!Number.isNaN(d.getTime())) n.dateTime = d.toISOString();
        return n;
      }
    }
    const d = new Date(val);
    if (Number.isNaN(d.getTime())) return mk("span", String(val), "rl-time");
    const n = mk("time", d.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false }), "rl-time");
    n.dateTime = d.toISOString();
    return n;
  }

  function timelineOf(item) {
    return (Array.isArray(item.timeline) ? item.timeline : [])
      .map((s, i) => ({ s, i }))
      .sort((a, b) => (typeof a.s.at_ms === "number" && typeof b.s.at_ms === "number" && a.s.at_ms !== b.s.at_ms) ? a.s.at_ms - b.s.at_ms : a.i - b.i)
      .map(x => x.s);
  }

  const actorSet = new Set(members.map(m => m && m.name).filter(Boolean));
  for (const it of items) {
    for (const a of [it.assignee, it.reviewer, it.accepted_by, it.decision?.requested_by, it.decision?.answered_by]) {
      if (a && !isAll(a)) actorSet.add(a);
    }
    for (const s of (Array.isArray(it.timeline) ? it.timeline : [])) {
      if (s.actor && !isAll(s.actor)) actorSet.add(s.actor);
      if (s.assignee && !isAll(s.assignee)) actorSet.add(s.assignee);
    }
  }
  for (const h of handoffs) { actorSet.add(h.from); actorSet.add(h.to); }
  const actors = Array.from(actorSet).sort((a, b) => {
    const la = membersMap.get(a)?.isCoordinator === true, lb = membersMap.get(b)?.isCoordinator === true;
    return la !== lb ? (la ? -1 : 1) : nameOf(a).localeCompare(nameOf(b), "zh-CN");
  });

  if (selectedMember && selectedMember !== state.lastPropMember && actorSet.has(selectedMember)) state.member = selectedMember;
  state.lastPropMember = selectedMember || null;
  if (!state.member || !actorSet.has(state.member)) {
    state.member = (selectedMember && actorSet.has(selectedMember)) ? selectedMember : (actors[0] || null);
  }

  const root = mk("section", undefined, "rl-root");
  root.setAttribute("aria-label", "成果接力与成员关系");
  const focusNow = () => { const a = document.activeElement; return a && root.contains(a) && a.dataset ? a.dataset.focusKey || null : null; };
  const focusRestore = key => { if (!key) return; for (const n of root.querySelectorAll("[data-focus-key]")) if (n.dataset.focusKey === key) { n.focus({ preventScroll: true }); return; } };
  const fact = (dt, ...dd) => { const w = mk("div", undefined, "rl-fact"), d = mk("dd"); d.append(...dd); w.append(mk("dt", dt), d); return w; };
  const secBox = (title, note, listNode) => {
    const sec = mk("div", undefined, "rl-sec"), sh = mk("div", undefined, "rl-sec-head");
    sh.append(mk("h3", title));
    if (note) sh.append(mk("span", note, "rl-head-note"));
    sec.append(sh, listNode);
    return sec;
  };

  const emptyBox = (title, note, extra) => { const b = mk("div", undefined, "rl-empty"); b.append(mk("strong", title)); if (note) b.append(mk("span", note)); if (extra) b.append(extra); return b; };
  function tabBar(entries, current, wrapCls, btnCls, keyPrefix, ariaLabel, onPick) {
    const nav = mk("div", undefined, wrapCls);
    nav.setAttribute("role", "tablist");
    nav.setAttribute("aria-label", ariaLabel);
    entries.forEach(([id, label], idx) => {
      const sel = current === id, btn = mk("button", label, btnCls);
      btn.type = "button"; btn.setAttribute("role", "tab"); btn.setAttribute("aria-selected", String(sel));
      btn.tabIndex = sel ? 0 : -1; btn.dataset.focusKey = keyPrefix + id;
      btn.addEventListener("click", () => { if (current !== id) onPick(id); });
      btn.addEventListener("keydown", ev => {
        const next = ev.key === "ArrowRight" ? (idx + 1) % entries.length
          : ev.key === "ArrowLeft" ? (idx - 1 + entries.length) % entries.length
          : ev.key === "Home" ? 0 : ev.key === "End" ? entries.length - 1 : -1;
        if (next >= 0) { ev.preventDefault(); onPick(entries[next][0], keyPrefix + entries[next][0]); }
      });
      nav.append(btn);
    });
    return nav;
  }

  function nextWork(item) {
    if (item.decision?.state === "pending") return "等你在原聊天里答复";
    if (item.state === "assigned") return item.assignee ? "等待 " + nameOf(item.assignee) + " 接手开始" : "待指派负责人";
    if (item.state === "in_progress") return item.reviewer ? "推进中，完成后交 " + nameOf(item.reviewer) + " 验收" : "负责人推进中";
    if (item.state === "delivered") return "等待 " + (item.reviewer ? nameOf(item.reviewer) : "验收人") + " 验收（尚未通过）";
    if (item.state === "returned") return "由 " + (item.assignee ? nameOf(item.assignee) : "负责人") + " 按退回理由修改后重交";
    if (item.state === "accepted") return "已由 " + nameOf(item.accepted_by || item.reviewer) + " 验收通过";
    return "—";
  }

  function renderStep(step, itemId, idx) {
    const [label, chipCls] = ACTION_META[step.action] || [step.action || "更新", ""];
    const li = mk("li", undefined, "rl-step" + (step.action === "return" ? " is-returned" : ""));
    const top = mk("div", undefined, "rl-step-top"), main = mk("div", undefined, "rl-step-main"), pfx = "rl-tl-" + itemId + "-" + idx;
    if (step.version != null) main.append(mk("span", "v" + step.version, "rl-ver"));
    main.append(mk("span", label, "rl-chip" + (chipCls ? " " + chipCls : "")));
    if (step.actor) main.append(actorEl(step.actor, pfx + "-a"));
    const target = step.assignee && step.assignee !== step.actor ? step.assignee : null;
    const phrases = {
      create: [step.assignee ? "创建并指派给" : "创建了事项", step.assignee],
      reassign: ["改派给", step.assignee], claim: ["确认接手"], deliver: ["提交交付（待验收）"],
      return: [target ? "退回给" : "退回修改", target], accept: ["验收通过"], ask: ["发起决策提问"], answer: ["回复决策"],
    };
    const [verb, to] = phrases[step.action] || [];
    if (verb) main.append(mk("span", verb));
    if (to) main.append(actorEl(to, pfx + "-to"));
    top.append(main);
    const t = timeEl(step.at_ms);
    if (t) top.append(t);
    li.append(top);
    if (step.summary) li.append(mk("p", step.summary, "rl-step-summary"));
    return li;
  }

  function renderItemCard(item, roleTags) {
    const tl = timelineOf(item), returns = tl.filter(s => s.action === "return");
    const claimed = item.state === "in_progress" && tl.some(s => s.action === "claim");
    const pendingDec = item.decision?.state === "pending";
    const [stLabel, stChip] = STATE_META[item.state] || [item.state || "未知", ""];

    const li = mk("li", undefined, "rl-item" + (item.state === "returned" ? " is-returned" : (pendingDec ? " has-decision" : "")));
    const head = mk("div", undefined, "rl-item-head"), idWrap = mk("div", undefined, "rl-item-id"), badges = mk("div", undefined, "rl-item-badges");
    idWrap.append(mk("span", "I" + item.id, "rl-code"));
    if (item.version != null) idWrap.append(mk("span", "v" + item.version, "rl-ver"));
    idWrap.append(mk("h3", item.title || "未命名事项", "rl-item-title"));
    for (const tag of (roleTags || [])) idWrap.append(mk("span", tag, "rl-chip"));

    const stEl = mk("span", undefined, "rl-chip" + (stChip ? " " + stChip : ""));
    stEl.append(mk("span", undefined, "rl-dot st-" + item.state), mk("span", stLabel));
    badges.append(stEl);
    if (claimed) badges.append(mk("span", "已接手", "rl-chip is-good"));
    if (pendingDec) badges.append(mk("span", "待用户决定", "rl-chip is-wait"));
    const ut = timeEl(item.updated_at_ms);
    if (ut) badges.append(ut);
    head.append(idWrap, badges);
    li.append(head);

    const facts = mk("dl", undefined, "rl-facts");
    const verifier = item.state === "accepted" && item.accepted_by ? item.accepted_by : item.reviewer;
    const revExtra = item.state === "accepted" && item.accepted_by && item.reviewer && item.reviewer !== item.accepted_by
      ? mk("span", "（原验收人 " + nameOf(item.reviewer) + "）", "rl-muted") : null;
    facts.append(
      fact("现负责人", item.assignee ? actorEl(item.assignee, "rl-own-" + item.id) : mk("span", "未指派", "rl-muted")),
      fact(item.state === "accepted" && item.accepted_by ? "验收通过" : "验收人", verifier ? actorEl(verifier, "rl-rev-" + item.id) : mk("span", "未指定", "rl-muted"), ...(revExtra ? [revExtra] : [])),
      fact("下一步", nextWork(item))
    );
    li.append(facts);

    if (item.decision) {
      const d = item.decision, dBox = mk("div", undefined, "rl-box" + (d.state === "pending" ? " is-decision" : ""));
      const dHead = mk("div", undefined, "rl-box-head"), dLeft = mk("div", undefined, "rl-step-main");
      dLeft.append(mk("span", d.state === "pending" ? "待你决定" : "用户已决定", "rl-box-title"));
      if (d.requested_by) dLeft.append(mk("span", "由"), actorEl(d.requested_by, "rl-dec-" + item.id), mk("span", "提出"));
      dHead.append(dLeft);
      const dt = timeEl(d.state === "answered" ? d.answered_at_ms : d.requested_at_ms);
      if (dt) dHead.append(dt);
      dBox.append(dHead);
      if (d.question) dBox.append(mk("p", d.question, "rl-box-text"));
      if (d.state === "answered" && d.answer) {
        const aRow = mk("div", undefined, "rl-row-line");
        aRow.append(mk("p", "决定：" + d.answer + (d.answered_by ? "（" + nameOf(d.answered_by) + "）" : ""), "rl-box-text"));
        dBox.append(aRow);
      }
      li.append(dBox);
    }

    if (returns.length) {
      const rBox = mk("div", undefined, "rl-box is-return"), rHead = mk("div", undefined, "rl-box-head"), rList = mk("ol", undefined, "rl-sublist");
      rHead.append(mk("span", "退回理由（按时间 · 共 " + returns.length + " 次）", "rl-box-title"));
      returns.forEach((ret, i) => {
        const row = mk("li", undefined, "rl-row-line"), meta = mk("div", undefined, "rl-box-head"), left = mk("div", undefined, "rl-step-main");
        left.append(mk("span", "第 " + (i + 1) + " 次"));
        if (ret.actor) left.append(actorEl(ret.actor, "rl-ret-" + item.id + "-" + i));
        if (ret.assignee && ret.assignee !== ret.actor) left.append(mk("span", "退回给"), actorEl(ret.assignee, "rl-ret-to-" + item.id + "-" + i));
        meta.append(left);
        const rt = timeEl(ret.at_ms);
        if (rt) meta.append(rt);
        row.append(meta, ...(ret.summary ? [mk("p", ret.summary, "rl-box-text")] : []));
        rList.append(row);
      });
      rBox.append(rHead, rList);
      li.append(rBox);
    }

    if (tl.length) {
      const open = state.expanded.has(item.id), foot = mk("div", undefined, "rl-item-foot");
      const btn = mk("button", open ? "收起接力记录" : "展开接力记录（" + tl.length + " 步）", "rl-toggle-btn");
      btn.type = "button"; btn.dataset.focusKey = "rl-toggle:" + item.id; btn.setAttribute("aria-expanded", String(open));
      btn.addEventListener("click", () => { open ? state.expanded.delete(item.id) : state.expanded.add(item.id); paint(true); });
      foot.append(btn);
      li.append(foot);
      if (open) { const ol = mk("ol", undefined, "rl-trail"); tl.forEach((s, i) => ol.append(renderStep(s, item.id, i))); li.append(ol); }
    }
    return li;
  }

  function renderHandoffRow(h, roleTag, pfx) {
    const li = mk("li", undefined, "rl-step"), top = mk("div", undefined, "rl-step-top"), main = mk("div", undefined, "rl-step-main");
    if (roleTag) main.append(mk("span", roleTag, "rl-chip"));
    main.append(mk("span", KIND_LABEL[h.kind] || h.kind || "交接", "rl-chip"), actorEl(h.from, pfx + "-f-" + h.id), mk("span", "→", "rl-arrow"), actorEl(h.to, pfx + "-t-" + h.id));
    if (h.acknowledged === true) main.append(mk("span", "已确认接手", "rl-chip is-good"));
    else if (h.kind === "handoff") main.append(mk("span", "待确认接手", "rl-chip is-wait"));
    const t = timeEl(h.time);
    top.append(main, ...(t ? [t] : []));
    li.append(top);
    if (typeof renderMessageDetail === "function" && h.id != null) {
      const detail = renderMessageDetail(h.id, pfx + "-msg-" + h.id);
      if (detail && typeof detail === "object" && detail.nodeType) {
        const wrap = mk("div", undefined, "rl-step-detail");
        wrap.append(detail);
        li.append(wrap);
      }
    }
    return li;
  }

  function renderItemsView(body) {
    if (!items.length && !handoffs.length) { body.append(emptyBox("暂无成果接力与定向交接记录", "成员交出第一份成果后，可以在这里查看谁接手了。")); return; }
    if (items.length) {
      const filters = [
        ["all", "全部", () => true],
        ["returned", "有退回", it => it.state === "returned" || (Array.isArray(it.timeline) && it.timeline.some(s => s.action === "return"))],
        ["decision", "待决定", it => it.decision?.state === "pending"],
        ["delivered", "待验收", it => it.state === "delivered"],
        ["active", "推进中", it => it.state === "assigned" || it.state === "in_progress"],
        ["accepted", "已通过", it => it.state === "accepted"],
      ];
      const shown = filters.filter(([id, , fn]) => id === "all" || id === state.filter || items.some(fn));
      if (shown.length > 1) {
        const pills = mk("div", undefined, "rl-pills");
        pills.setAttribute("role", "group"); pills.setAttribute("aria-label", "按成果状态筛选");
        for (const [id, label, fn] of shown) {
          const btn = mk("button", undefined, "rl-pill");
          btn.type = "button"; btn.dataset.focusKey = "rl-filter:" + id; btn.setAttribute("aria-pressed", String(state.filter === id));
          btn.append(mk("span", label), mk("span", String(items.filter(fn).length), "rl-pill-count"));
          btn.addEventListener("click", () => { if (state.filter !== id) { state.filter = id; paint(true); } });
          pills.append(btn);
        }
        body.append(pills);
      }
      const visible = items.filter((filters.find(([id]) => id === state.filter) || filters[0])[2]);
      if (!visible.length) {
        const reset = mk("button", "显示全部", "rl-toggle-btn");
        reset.type = "button"; reset.dataset.focusKey = "rl-filter-reset";
        reset.addEventListener("click", () => { state.filter = "all"; paint(true); });
        body.append(emptyBox("当前筛选条件下暂无成果事项", null, reset));
      } else {
        const ul = mk("ul", undefined, "rl-list");
        for (const item of visible) ul.append(renderItemCard(item));
        body.append(ul);
      }
    }
    if (handoffs.length) {
      const ol = mk("ol", undefined, "rl-trail");
      handoffs.forEach(h => ol.append(renderHandoffRow(h, null, "rl-leg")));
      body.append(secBox(items.length ? "其他定向交接" : "真实定向交接记录", "共 " + handoffs.length + " 条", ol));
    }
  }

  function renderMemberView(body) {
    if (!actors.length) { body.append(emptyBox("暂无成员与直接关系记录")); return; }
    body.append(tabBar(actors.map(id => [id, nameOf(id)]), state.member, "rl-pills", "rl-pill", "rl-member:", "选择成员查看直接关系", (id, fk) => {
      state.member = id; paint(false); focusRestore(fk || ("rl-member:" + id));
      if (typeof onSelectMember === "function" && selectedMember !== id) onSelectMember(id);
    }));

    const target = state.member, mInfo = membersMap.get(target);
    const bar = mk("div", undefined, "rl-member-bar"), meta = mk("div", undefined, "rl-member-meta"), row = mk("div", undefined, "rl-member-name-row");
    row.append(mk("span", nameOf(target), "rl-member-name"), ...(mInfo?.stateLabel ? [mk("span", mInfo.stateLabel, "rl-chip")] : []));
    meta.append(row, ...(mInfo?.task ? [mk("p", mInfo.task, "rl-member-task")] : []));
    bar.append(meta, ...(typeof actorButton === "function" ? [actorEl(target, "rl-m-open")] : []));
    body.append(bar);

    const related = [];
    for (const it of items) {
      const tl = Array.isArray(it.timeline) ? it.timeline : [], tags = [];
      if (it.assignee === target) tags.push("现负责人");
      else if (tl.some(s => s.assignee === target)) tags.push("原负责人");
      if (it.accepted_by === target) tags.push("已验收");
      else if (it.reviewer === target) tags.push("验收人");
      if (!tags.length && (tl.some(s => s.actor === target) || it.decision?.requested_by === target || it.decision?.answered_by === target)) tags.push("曾参与");
      if (tags.length) related.push({ item: it, tags });
    }
    const recent = handoffs.filter(h => h.from === target || h.to === target).slice(-12).reverse();
    if (!related.length && !recent.length) { body.append(emptyBox(nameOf(target) + "暂无关联成果或定向交接记录")); return; }

    if (related.length) {
      const ul = mk("ul", undefined, "rl-list");
      for (const r of related) ul.append(renderItemCard(r.item, r.tags));
      body.append(secBox("负责与参与的成果（" + related.length + "）", null, ul));
    }
    if (recent.length) {
      const ol = mk("ol", undefined, "rl-trail");
      for (const hd of recent) ol.append(renderHandoffRow(hd, hd.from === target ? "发出" : "接收", "rl-mh"));
      body.append(secBox("最近直接交接（" + recent.length + "）", null, ol));
    }
  }

  function paint(preserveFocus) {
    const key = preserveFocus ? focusNow() : null, frag = document.createDocumentFragment();
    const head = mk("header", undefined, "rl-head"), titleWrap = mk("div", undefined, "rl-head-title");
    titleWrap.append(mk("h2", state.mode === "items" ? "成果接力" : "按成员查关系"));
    const note = items.length ? (items.length + " 项成果") : (handoffs.length ? handoffs.length + " 条定向交接" : "");
    if (note) titleWrap.append(mk("span", note, "rl-head-note"));
    head.append(titleWrap, tabBar([["items", "成果接力"], ["member", "按成员查关系"]], state.mode, "rl-switcher", "rl-switch-btn", "rl-mode:", "切换协作关系视图", (id, fk) => {
      state.mode = id; paint(false); focusRestore(fk || ("rl-mode:" + id));
    }));
    const body = mk("div", undefined, "rl-body");
    if (state.mode === "items") renderItemsView(body);
    else renderMemberView(body);
    frag.append(head, body);
    root.replaceChildren(frag);
    if (preserveFocus) focusRestore(key);
  }

  paint(false);
  return root;
}
"""


__all__ = ("SCRIPT", "STYLE")
