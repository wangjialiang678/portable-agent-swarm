"""Self-contained Orca-inspired team overview assets for the Portable Agent Swarm console."""

STYLE = """
.hm-sheet {
  --hm-bg: #ffffff;
  --hm-hover: #f5f5f5;
  --hm-selected: #eaeaea;
  --hm-rule: #e5e5e5;
  --hm-rule-soft: #ececec;
  --hm-rule-strong: #d4d4d4;
  --hm-ink: #0a0a0a;
  --hm-ink-2: #404040;
  --hm-muted: #696969;
  --hm-active: #2563eb;
  --hm-waiting: #ca8a04;
  --hm-complete: #15803d;
  --hm-blocked: #dc2626;
  --hm-unknown: #a3a3a3;
  background: var(--hm-bg);
  color: var(--hm-ink);
  border: 1px solid var(--hm-rule);
  border-radius: 12px;
  display: grid;
  min-width: 0;
  overflow: hidden;
  font-family: var(--font-sans);
}
:where(.hm-sheet button) { font: inherit; color: inherit; background: none; border: 0; padding: 0; text-align: left; cursor: pointer; }
.hm-sheet button:focus-visible { outline: 2px solid #171717; outline-offset: 2px; border-radius: 6px; }

/* Teammate Identity Palette (color strictly for identity) */
.hm-av-0 { --hm-av-fg: #4338ca; --hm-av-bg: #eef2ff; --hm-av-bd: #c7d2fe; }
.hm-av-1 { --hm-av-fg: #0f766e; --hm-av-bg: #f0fdfa; --hm-av-bd: #99f6e4; }
.hm-av-2 { --hm-av-fg: #b45309; --hm-av-bg: #fffbeb; --hm-av-bd: #fde68a; }
.hm-av-3 { --hm-av-fg: #be123c; --hm-av-bg: #fff1f2; --hm-av-bd: #fecdd3; }
.hm-av-4 { --hm-av-fg: #6d28d9; --hm-av-bg: #f5f3ff; --hm-av-bd: #ddd6fe; }
.hm-av-5 { --hm-av-fg: #0369a1; --hm-av-bg: #f0f9ff; --hm-av-bd: #bae6fd; }
.hm-av-6 { --hm-av-fg: #047857; --hm-av-bg: #ecfdf5; --hm-av-bd: #a7f3d0; }
.hm-av-7 { --hm-av-fg: #c2410c; --hm-av-bg: #fff7ed; --hm-av-bd: #fed7aa; }

/* Header */
.hm-header {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: 0.65rem 1rem; padding: 0.88rem 1.15rem; border-bottom: 1px solid var(--hm-rule-soft); background: var(--hm-bg);
}
.hm-head-main { display: grid; gap: 0.18rem; min-width: 0; }
.hm-title { font-size: clamp(1.02rem, 1.8vw, 1.16rem); font-weight: 650; line-height: 1.32; letter-spacing: -0.015em; color: var(--hm-ink); overflow-wrap: anywhere; }
.hm-meta-row { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 0.4rem 0.7rem; font-size: 0.78rem; color: var(--hm-muted); }
.hm-meta-tag { display: inline-flex; align-items: center; gap: 0.32rem; color: var(--hm-ink-2); font-weight: 500; }
.hm-meta-tag.is-blocked { color: var(--hm-blocked); }
.hm-meta-tag.is-replay { color: var(--hm-waiting); font-weight: 600; }
.hm-dot { width: 0.44rem; height: 0.44rem; border-radius: 50%; flex: 0 0 auto; background: var(--hm-unknown); }
.hm-dot.st-active { background: var(--hm-active); }
.hm-dot.st-waiting { background: var(--hm-waiting); }
.hm-dot.st-complete { background: var(--hm-complete); }
.hm-dot.st-blocked { background: var(--hm-blocked); }

.hm-switcher { display: inline-flex; align-items: center; gap: 0.16rem; padding: 0.18rem; border: 1px solid var(--hm-rule); border-radius: 8px; background: var(--hm-bg); }
.hm-switch-btn { padding: 0.3rem 0.78rem; border-radius: 6px; font-size: 0.8rem; font-weight: 500; color: var(--hm-muted); white-space: nowrap; transition: background-color 120ms ease, color 120ms ease; }
.hm-switch-btn:hover { color: var(--hm-ink); background: var(--hm-hover); }
.hm-switch-btn[aria-selected="true"] { background: var(--hm-selected); color: var(--hm-ink); font-weight: 600; }

/* Workspace: Left Teammate Rail + Main Surface */
.hm-body { display: grid; grid-template-columns: 14.5rem minmax(0, 1fr); align-items: start; min-width: 0; }
.hm-body.is-solo { grid-template-columns: minmax(0, 1fr); }

/* Lightweight Teammate List */
.hm-rail { padding: 0.78rem 0.62rem; border-right: 1px solid var(--hm-rule-soft); display: grid; align-content: start; grid-auto-rows: max-content; gap: 0.4rem; min-width: 0; align-self: stretch; background: var(--hm-bg); }
.hm-rail-title { padding: 0 0.45rem; font-size: 11.5px; font-weight: 600; color: var(--hm-muted); }
.hm-rail-list { list-style: none; padding: 0; margin: 0; display: grid; align-content: start; grid-auto-rows: max-content; gap: 2px; }
.hm-peer-btn { width: 100%; min-height: 40px; display: flex; align-items: center; gap: 8px; padding: 4px 8px; border-radius: 8px; background: var(--hm-bg); transition: background-color 120ms ease; min-width: 0; }
.hm-peer-btn:hover { background: var(--hm-hover); }
.hm-peer-btn.is-selected { background: var(--hm-selected); }
.hm-peer-btn.hm-is-replayed { background: var(--hm-hover); box-shadow: inset 2px 0 0 #171717; }
.hm-peer-info { display: grid; gap: 1px; line-height: 1.25; min-width: 0; flex: 1 1 auto; }
.hm-peer-top { display: flex; align-items: center; justify-content: space-between; gap: 0.35rem; min-width: 0; }
.hm-peer-id-row { display: inline-flex; align-items: center; gap: 0.3rem; min-width: 0; }
.hm-peer-name { font-size: 13px; font-weight: 500; color: var(--hm-ink); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.hm-peer-btn.is-selected .hm-peer-name { font-weight: 600; }
.hm-peer-sub { font-size: 11.5px; color: var(--hm-muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.hm-peer-time { font-size: 11px; font-family: var(--font-mono); font-variant-numeric: tabular-nums; color: var(--hm-muted); flex: 0 0 auto; }
.hm-lead-badge { flex: 0 0 auto; font-size: 0.67rem; font-weight: 500; color: var(--hm-muted); border: 1px solid var(--hm-rule); border-radius: 4px; padding: 0 0.26rem; line-height: 1.45; background: var(--hm-bg); }

/* Friendly Bot Avatar */
.hm-av-wrap {
  position: relative; width: 1.65rem; height: 1.65rem; flex: 0 0 auto; border-radius: 7px;
  background: var(--hm-av-bg); border: 1px solid var(--hm-av-bd); color: var(--hm-av-fg); display: grid; place-items: center;
}
.hm-av-wrap.is-sm { width: 1.38rem; height: 1.38rem; border-radius: 6px; }
.hm-av-svg { width: 1.12rem; height: 1.12rem; display: block; }
.hm-av-wrap.is-sm .hm-av-svg { width: 0.96rem; height: 0.96rem; }
.hm-av-dot { position: absolute; right: -2px; bottom: -2px; width: 0.48rem; height: 0.48rem; border-radius: 50%; border: 1.5px solid #ffffff; background: var(--hm-unknown); }
.hm-av-dot.st-active { background: var(--hm-active); }
.hm-av-dot.st-waiting { background: var(--hm-waiting); }
.hm-av-dot.st-complete { background: var(--hm-complete); }
.hm-av-dot.st-blocked { background: var(--hm-blocked); }

/* Main Column */
.hm-main { padding: 1rem 1.15rem 1.15rem; display: grid; gap: 1.1rem; min-width: 0; background: var(--hm-bg); }

/* Activity & Replay Strip */
.hm-activity { display: grid; gap: 0.42rem; padding: 0.66rem 0.85rem; border: 1px solid var(--hm-rule-soft); border-radius: 9px; background: var(--hm-bg); }
.hm-activity.is-replay { border-color: var(--hm-rule-strong); }
.hm-activity-top { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.4rem 0.75rem; }
.hm-activity-meta { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; }
.hm-kicker { font-size: 0.74rem; font-weight: 600; color: var(--hm-muted); }
.hm-replay-mark { padding: 0.05rem 0.38rem; border-radius: 4px; border: 1px solid #fde047; background: #ffffff; color: var(--hm-waiting); font-size: 0.72rem; font-weight: 600; }
.hm-time { font-size: 11.5px; font-family: var(--font-mono); font-variant-numeric: tabular-nums; color: var(--hm-muted); white-space: nowrap; }
.hm-activity-text { font-size: 0.88rem; line-height: 1.5; color: var(--hm-ink-2); display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.14rem 0.25rem; overflow-wrap: anywhere; }
.hm-replay-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 0.34rem; }
.hm-ctrl-btn { padding: 0.24rem 0.62rem; border: 1px solid var(--hm-rule-strong); border-radius: 6px; background: #ffffff; font-size: 0.76rem; font-weight: 500; color: var(--hm-ink); white-space: nowrap; transition: background-color 120ms ease, border-color 120ms ease; }
.hm-ctrl-btn:hover:not(:disabled) { background: var(--hm-hover); border-color: #a3a3a3; }
.hm-ctrl-btn:disabled { opacity: 0.4; cursor: not-allowed; }
.hm-ctrl-btn.is-primary { background: #171717; border-color: #171717; color: #ffffff; }
.hm-ctrl-btn.is-primary:hover:not(:disabled) { background: #262626; border-color: #262626; }
.hm-steps { display: inline-flex; align-items: center; gap: 0.26rem; margin-right: 0.16rem; }
.hm-step-dot { width: 0.46rem; height: 0.46rem; border-radius: 50%; background: var(--hm-rule-strong); transition: transform 120ms ease, background-color 120ms ease; }
.hm-step-dot[aria-current="step"] { background: #171717; transform: scale(1.25); }

/* Inline Actor Link */
.hm-inline-actor { display: inline-flex; align-items: center; gap: 0.28rem; font-weight: 600; color: var(--hm-ink); padding: 0.02rem 0.26rem; border-radius: 5px; transition: background-color 120ms ease; }
.hm-inline-actor:hover { background: var(--hm-selected); }
.hm-id-dot { width: 0.42rem; height: 0.42rem; border-radius: 50%; flex: 0 0 auto; background: var(--hm-av-fg); }

/* Sections */
.hm-sec { display: grid; gap: 0.62rem; min-width: 0; }
.hm-sec-head { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 0.3rem 0.75rem; }
.hm-sec-head h3 { font-size: 0.84rem; font-weight: 600; color: var(--hm-ink); }
.hm-sec-note { font-size: 0.75rem; color: var(--hm-muted); }

/* Attention & Outcomes */
.hm-attention-list, .hm-outcomes, .hm-relay-track { list-style: none; padding: 0; margin: 0; display: grid; gap: 0.5rem; }
.hm-attention-item {
  display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 0.35rem 0.75rem;
  padding: 0.58rem 0.8rem; border: 1px solid var(--hm-rule); border-radius: 9px; background: #ffffff; font-size: 0.85rem; line-height: 1.48; color: var(--hm-ink-2);
}
.hm-attention-item.is-blocked { border-color: #fecaca; }
.hm-attention-main { display: flex; flex-wrap: wrap; align-items: center; gap: 0.3rem 0.45rem; min-width: 0; overflow-wrap: anywhere; }
.hm-tag { font-size: 0.72rem; font-weight: 600; padding: 0.05rem 0.4rem; border-radius: 5px; border: 1px solid var(--hm-rule); background: #ffffff; color: var(--hm-ink-2); white-space: nowrap; }
.hm-tag.is-blocked { border-color: #fecaca; color: var(--hm-blocked); }
.hm-tag.is-wait { border-color: #fde047; color: var(--hm-waiting); }
.hm-tag.is-good { border-color: #bbf7d0; color: var(--hm-complete); }

.hm-outcome-card { display: grid; gap: 0.4rem; padding: 0.72rem 0.88rem; border: 1px solid var(--hm-rule); border-radius: 10px; background: #ffffff; min-width: 0; }
.hm-outcome-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.35rem 0.65rem; }
.hm-outcome-who { display: inline-flex; align-items: center; gap: 0.42rem; min-width: 0; }
.hm-outcome-body { font-size: 14.5px; line-height: 1.56; color: var(--hm-ink); overflow-wrap: anywhere; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }

/* Team Work Grid */
.hm-work-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.72rem; }
.hm-work-grid.is-single { grid-template-columns: minmax(0, 1fr); }
.hm-card { background: #ffffff; border: 1px solid var(--hm-rule); border-radius: 10px; transition: border-color 120ms ease, background-color 120ms ease; min-width: 0; }
.hm-card:hover { border-color: var(--hm-rule-strong); }
.hm-card.is-selected { background: #f5f5f5; border-color: #171717; }
.hm-card.hm-is-replayed { border-color: #171717; }
.hm-member { display: grid; align-content: start; gap: 0.52rem; padding: 0.8rem 0.9rem; }
.hm-member-hit { display: grid; gap: 0.48rem; width: 100%; min-width: 0; }
.hm-member-head { display: flex; align-items: center; justify-content: space-between; gap: 0.5rem; min-width: 0; }
.hm-person-id { display: inline-flex; align-items: center; gap: 0.48rem; min-width: 0; }
.hm-person-names { display: inline-flex; flex-wrap: wrap; align-items: baseline; gap: 0.14rem 0.34rem; min-width: 0; }
.hm-person-name { font-size: 14px; font-weight: 600; color: var(--hm-ink); overflow-wrap: anywhere; }
.hm-person-role { font-size: 12px; color: var(--hm-muted); }
.hm-status-meta { display: inline-flex; align-items: center; gap: 0.44rem; flex: 0 0 auto; }
.hm-state-chip { display: inline-flex; align-items: center; gap: 0.28rem; font-size: 12px; font-weight: 500; color: var(--hm-muted); white-space: nowrap; }
.hm-state-chip.st-blocked { color: var(--hm-blocked); font-weight: 600; }
.hm-task-primary { font-size: 15px; line-height: 1.55; color: var(--hm-ink); overflow-wrap: anywhere; }
.hm-task-primary.is-empty { color: var(--hm-muted); font-size: 13.5px; }
.hm-dep-line { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.26rem; padding-top: 0.42rem; border-top: 1px solid var(--hm-rule-soft); font-size: 12.5px; line-height: 1.45; color: var(--hm-ink-2); }
.hm-dep-line.is-blocked { color: var(--hm-blocked); }
.hm-dep-line.is-waiting { color: var(--hm-waiting); }

/* Relay Track (交接路线) */
.hm-relay-summary { display: flex; flex-wrap: wrap; align-items: center; gap: 0.3rem 0.45rem; padding: 0.6rem 0.85rem; border: 1px solid var(--hm-rule-soft); border-radius: 9px; background: #ffffff; font-size: 0.85rem; color: var(--hm-ink-2); }
.hm-leg { display: grid; grid-template-columns: 1.9rem minmax(0, 1fr) minmax(7rem, 9.5rem) minmax(0, 1fr); align-items: center; gap: 0.55rem 0.75rem; padding: 0.7rem 0.85rem; }
.hm-leg > .direct-message { grid-column: 1 / -1; }
.hm-leg-num { font-size: 0.78rem; font-weight: 600; font-family: var(--font-mono); font-variant-numeric: tabular-nums; color: var(--hm-muted); text-align: center; }
.hm-station { display: grid; gap: 0.28rem; padding: 0.56rem 0.72rem; border: 1px solid var(--hm-rule-soft); border-radius: 8px; background: #ffffff; width: 100%; transition: background-color 120ms ease, border-color 120ms ease; }
.hm-station:hover { background: var(--hm-hover); border-color: var(--hm-rule-strong); }
.hm-station.is-selected { background: var(--hm-selected); border-color: #171717; }
.hm-station-task { font-size: 13.5px; line-height: 1.48; color: var(--hm-ink-2); overflow-wrap: anywhere; }
.hm-bridge { display: grid; justify-items: center; gap: 0.16rem; text-align: center; }
.hm-bridge-rail { width: 100%; height: 0.9rem; display: block; }
.hm-bridge-meta { font-size: 0.73rem; color: var(--hm-muted); font-variant-numeric: tabular-nums; }
.hm-bridge-meta.is-ack { color: var(--hm-complete); font-weight: 500; }
.hm-bridge-meta.is-wait { color: var(--hm-waiting); font-weight: 500; }
.hm-empty-note { padding: 0.92rem 1rem; border: 1px solid var(--hm-rule-soft); border-radius: 9px; color: var(--hm-muted); font-size: 0.85rem; line-height: 1.55; background: #ffffff; }

/* Live Change Pulse */
.hm-just-changed { animation: hm-highlight 2.2s ease-out 1; }
@keyframes hm-highlight { 0% { background-color: #f3f3f4; border-color: #a3a3a3; } 100% { background-color: #ffffff; } }
@media (prefers-reduced-motion: reduce) { .hm-just-changed { animation: none; } }

@media (max-width: 74rem) {
  .workspace[data-inspector-open="true"] .hm-body,
  .workspace[data-inspector-open="true"] .hm-work-grid,
  .workspace[data-inspector-open="true"] .hm-leg { grid-template-columns: minmax(0, 1fr); }
  .workspace[data-inspector-open="true"] .hm-rail { border-right: 0; border-bottom: 1px solid var(--hm-rule-soft); padding: 0.7rem 1rem; }
  .workspace[data-inspector-open="true"] .hm-rail-list { display: flex; flex-wrap: wrap; gap: 0.35rem; }
  .workspace[data-inspector-open="true"] .hm-peer-btn { width: auto; max-width: 14rem; border: 1px solid var(--hm-rule-soft); padding: 0.34rem 0.52rem; }
  .workspace[data-inspector-open="true"] .hm-bridge-rail { display: none; }
  .workspace[data-inspector-open="true"] .hm-bridge { justify-items: start; text-align: left; padding-left: 0.55rem; border-left: 1.5px solid var(--hm-rule-strong); }
}
@media (max-width: 56rem) {
  .hm-body, .hm-work-grid, .hm-leg { grid-template-columns: minmax(0, 1fr); }
  .hm-rail { border-right: 0; border-bottom: 1px solid var(--hm-rule-soft); padding: 0.72rem 1rem; }
  .hm-rail-list { display: flex; flex-wrap: wrap; gap: 0.35rem; }
  .hm-peer-btn { width: auto; max-width: 14.5rem; border: 1px solid var(--hm-rule-soft); padding: 0.36rem 0.55rem; }
  .hm-leg-num { text-align: left; }
  .hm-bridge-rail { display: none; }
  .hm-bridge { justify-items: start; text-align: left; padding-left: 0.55rem; border-left: 1.5px solid var(--hm-rule-strong); }
}
@media (max-width: 34rem) {
  .hm-header { padding: 0.78rem 0.85rem; }
  .hm-main { padding: 0.82rem 0.85rem 0.95rem; gap: 0.92rem; }
  .hm-rail { padding: 0.68rem 0.85rem; }
  .hm-switcher { width: 100%; display: grid; grid-template-columns: repeat(2, 1fr); }
  .hm-switch-btn { text-align: center; padding: 0.36rem 0.5rem; }
}
"""


SCRIPT = r"""
function renderHumanOverview() {
  const hm = renderHumanOverview._hm || (renderHumanOverview._hm = {
    mode: "scene",
    lastRunKey: null,
    lastEventId: null,
    seenReceipts: new Set(),
    receiptWithoutTime: null,
    flashUntil: 0,
    flashEventId: null,
    flashActors: new Set(),
    replayIndex: null,
    replayEnd: null,
  });

  const data = (app && app.data) || {};
  const members = Array.isArray(data.members) ? data.members : [];
  const membersMap = data.membersMap instanceof Map ? data.membersMap : new Map(members.map(m => [m.name, m]));
  const events = (data.events || []).filter(ev => ev.kind !== "mode" && ev.kind !== "review" && (ev.kind !== "member" || ev.member));
  const runs = Array.isArray(data.runs) ? data.runs : [];
  const runId = data.runId != null ? String(data.runId) : null;
  const activeRun = data.currentRun || (runId ? (runs.find(r => String(r.run_id) === runId) || null) : null);

  const HM_SVG = "http://www.w3.org/2000/svg";
  const HM_STATES = { active: "进行中", waiting: "等待中", complete: "已完成", blocked: "受阻", unknown: "未回报" };
  const HM_VERBS = {
    ready: "提交了成果",
    assign: "分派了任务",
    check: "送交了验收",
    ack: "确认接手",
    message: "发了消息",
    task: "更新了任务",
  };
  const HM_WINDOW = 8;

  function hmSvg(tag, attrs) {
    const n = document.createElementNS(HM_SVG, tag);
    for (const [k, v] of Object.entries(attrs || {})) n.setAttribute(k, String(v));
    return n;
  }

  function hmHash(str) {
    let h = 2166136261;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  // Stable collision-avoiding identity slots per member name
  const identitySlots = new Map();
  const usedSlots = new Set();
  const stableOrder = members.slice().sort((a, b) => {
    if (Boolean(a.isCoordinator) !== Boolean(b.isCoordinator)) return a.isCoordinator ? -1 : 1;
    return String(a.name || "").localeCompare(String(b.name || ""));
  });
  for (const m of stableOrder) {
    if (!m || !m.name) continue;
    let slot = hmHash(m.name) % 8;
    for (let step = 0; step < 8 && usedSlots.has(slot); step++) slot = (slot + 1) % 8;
    usedSlots.add(slot);
    identitySlots.set(m.name, slot);
  }

  function hmSlot(name) {
    if (!name) return 0;
    return identitySlots.has(name) ? identitySlots.get(name) : (hmHash(String(name)) % 8);
  }

  function hmName(target) {
    if (!target) return "未命名成员";
    if (typeof target === "object") {
      if (typeof target.displayName === "string" && target.displayName.trim()) return target.displayName.trim();
      return hmName(target.name);
    }
    const raw = String(target).trim();
    if (!raw) return "未命名成员";
    const found = membersMap.get(raw);
    if (found && typeof found.displayName === "string" && found.displayName.trim()) return found.displayName.trim();
    return humanName(raw);
  }

  function hmHumanize(text) {
    let out = String(text || "").replace(/\s+/g, " ").trim();
    if (!out) return "";
    for (const m of members) {
      if (!m || !m.name) continue;
      const friendly = hmName(m);
      if (!friendly || friendly === m.name) continue;
      const esc = m.name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      out = out.replace(new RegExp("@" + esc + "(?![A-Za-z0-9_-])", "gi"), friendly);
      if (m.name.length >= 3) {
        out = out.replace(new RegExp("(^|[^A-Za-z0-9_-])" + esc + "(?![A-Za-z0-9_-])", "g"), "$1" + friendly);
      }
    }
    return out;
  }

  function hmClock(val, short) {
    if (!val) return "";
    const d = new Date(val);
    if (Number.isNaN(d.getTime())) return String(val);
    return d.toLocaleTimeString("zh-CN", short
      ? { hour: "2-digit", minute: "2-digit", hour12: false }
      : { hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false });
  }

  function hmTimeEl(val, cls, short) {
    const label = hmClock(val, short);
    if (!label) return null;
    const d = new Date(val);
    const valid = !Number.isNaN(d.getTime());
    const node = el(valid ? "time" : "span", label, cls || "hm-time");
    if (valid) node.dateTime = d.toISOString();
    return node;
  }

  function hmIsLead(member) {
    return member?.isCoordinator === true;
  }

  function hmStatus(member) {
    const raw = String((member && member.state) || "unknown").trim().toLowerCase();
    const state = Object.hasOwn(HM_STATES, raw) ? raw : "unknown";
    const label = member && typeof member.stateLabel === "string" ? member.stateLabel.trim() : "";
    const isCode = /^(active|running|working|waiting|idle|complete|completed|done|blocked|unknown)$/i.test(label);
    const text = label && !isCode ? label : HM_STATES[state];
    return { state, text };
  }

  function hmOneLine(text, limit) {
    const clean = hmHumanize(text);
    if (!clean) return "";
    const first = clean.split(/\n/)[0].trim() || clean;
    const max = limit || 76;
    return first.length > max ? first.slice(0, max - 1) + "…" : first;
  }

  function hmBotAvatar(memberOrName, opts) {
    const name = typeof memberOrName === "object" ? memberOrName?.name : memberOrName;
    const member = typeof memberOrName === "object" ? memberOrName : membersMap.get(name);
    const slot = hmSlot(name);
    const isLead = hmIsLead(member);
    const wrap = el("span", undefined, "hm-av-wrap hm-av-" + slot + (opts && opts.small ? " is-sm" : ""));
    wrap.setAttribute("aria-hidden", "true");

    const svg = hmSvg("svg", {
      class: "hm-av-svg", viewBox: "0 0 24 24", fill: "none",
      stroke: "currentColor", "stroke-width": 1.75, "stroke-linecap": "round", "stroke-linejoin": "round",
    });

    if (isLead) {
      svg.append(
        hmSvg("path", { d: "M12 3.2L14 5.2L12 7.2L10 5.2Z", fill: "currentColor", stroke: "none" }),
        hmSvg("rect", { x: 4.5, y: 8.2, width: 15, height: 11.3, rx: 4 }),
        hmSvg("circle", { cx: 9.5, cy: 13.4, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("circle", { cx: 14.5, cy: 13.4, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("path", { d: "M9.6 16.5C10.5 17.3 13.5 17.3 14.4 16.5" })
      );
    } else if (slot === 0) {
      svg.append(
        hmSvg("line", { x1: 12, y1: 4.5, x2: 12, y2: 8 }),
        hmSvg("circle", { cx: 12, cy: 3.8, r: 1.3, fill: "currentColor", stroke: "none" }),
        hmSvg("rect", { x: 4.8, y: 8, width: 14.4, height: 11.4, rx: 3.8 }),
        hmSvg("circle", { cx: 9.6, cy: 13.2, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("circle", { cx: 14.4, cy: 13.2, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("path", { d: "M9.8 16.3H14.2" })
      );
    } else if (slot === 1) {
      svg.append(
        hmSvg("rect", { x: 4.5, y: 6.8, width: 15, height: 12.2, rx: 5 }),
        hmSvg("rect", { x: 7.2, y: 10.2, width: 9.6, height: 4.4, rx: 2.2 }),
        hmSvg("circle", { cx: 10, cy: 12.4, r: 0.95, fill: "currentColor", stroke: "none" }),
        hmSvg("circle", { cx: 14, cy: 12.4, r: 0.95, fill: "currentColor", stroke: "none" }),
        hmSvg("path", { d: "M10.2 16.6H13.8" })
      );
    } else if (slot === 2) {
      svg.append(
        hmSvg("path", { d: "M8.8 7.8L7 4.4M15.2 7.8L17 4.4" }),
        hmSvg("rect", { x: 4.5, y: 7.8, width: 15, height: 11.4, rx: 4 }),
        hmSvg("circle", { cx: 9.5, cy: 13, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("circle", { cx: 14.5, cy: 13, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("path", { d: "M9.5 16.2C10.8 17.1 13.2 17.1 14.5 16.2" })
      );
    } else if (slot === 3) {
      svg.append(
        hmSvg("path", { d: "M6.5 9.5L7.8 5.2L10.8 8.2M17.5 9.5L16.2 5.2L13.2 8.2" }),
        hmSvg("rect", { x: 4.8, y: 8.2, width: 14.4, height: 11, rx: 4.2 }),
        hmSvg("circle", { cx: 9.5, cy: 13.3, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("circle", { cx: 14.5, cy: 13.3, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("path", { d: "M10.2 16.4H13.8" })
      );
    } else if (slot === 4) {
      svg.append(
        hmSvg("circle", { cx: 12, cy: 12.6, r: 6.8 }),
        hmSvg("path", { d: "M3.5 10.8V14.4M20.5 10.8V14.4" }),
        hmSvg("circle", { cx: 9.7, cy: 12, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("circle", { cx: 14.3, cy: 12, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("path", { d: "M9.8 15.3C10.8 16.1 13.2 16.1 14.2 15.3" })
      );
    } else if (slot === 5) {
      svg.append(
        hmSvg("path", { d: "M12 8V4.6C12 4.6 14.8 4.4 15.3 6.3" }),
        hmSvg("rect", { x: 4.8, y: 8, width: 14.4, height: 11.2, rx: 3.4 }),
        hmSvg("circle", { cx: 9.6, cy: 13.2, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("circle", { cx: 14.4, cy: 13.2, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("path", { d: "M9.6 16.4C10.8 17.2 13.2 17.2 14.4 16.4" })
      );
    } else if (slot === 6) {
      svg.append(
        hmSvg("rect", { x: 4.6, y: 6.8, width: 14.8, height: 12.4, rx: 4.2 }),
        hmSvg("circle", { cx: 9.3, cy: 12.4, r: 2 }),
        hmSvg("circle", { cx: 14.7, cy: 12.4, r: 2 }),
        hmSvg("line", { x1: 11.3, y1: 12.4, x2: 12.7, y2: 12.4 }),
        hmSvg("path", { d: "M10.2 16.4H13.8" })
      );
    } else {
      svg.append(
        hmSvg("line", { x1: 9.2, y1: 5.2, x2: 14.8, y2: 5.2 }),
        hmSvg("line", { x1: 12, y1: 5.2, x2: 12, y2: 7.8 }),
        hmSvg("rect", { x: 4.8, y: 7.8, width: 14.4, height: 11.4, rx: 2.8 }),
        hmSvg("circle", { cx: 9.5, cy: 13, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("circle", { cx: 14.5, cy: 13, r: 1.15, fill: "currentColor", stroke: "none" }),
        hmSvg("path", { d: "M9.5 16.3C10.7 17.1 13.3 17.1 14.5 16.3" })
      );
    }
    wrap.append(svg);

    if (opts && opts.showDot && member) {
      const st = hmStatus(member);
      if (st.state !== "unknown" || member.stateSource !== "run") {
        wrap.append(el("span", undefined, "hm-av-dot st-" + st.state));
      }
    }
    return wrap;
  }

  function hmActorBtn(machineName, key, label) {
    const b = el("button", undefined, "hm-inline-actor hm-av-" + hmSlot(machineName));
    b.type = "button";
    if (key) b.dataset.focusKey = key;
    b.append(el("span", undefined, "hm-id-dot"), el("span", label || hmName(machineName)));
    b.addEventListener("click", ev => { ev.stopPropagation(); selectMember(machineName, true); });
    return b;
  }

  function hmActors(ev) {
    return new Set([ev && ev.senderName, ev && ev.toName, ev && ev.member].filter(Boolean));
  }

  function hmFindPeerInText(text, selfName) {
    if (!text) return null;
    const low = text.toLowerCase();
    for (const m of members) {
      if (!m || !m.name || m.name === selfName) continue;
      const friendly = hmName(m).toLowerCase();
      const machine = m.name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      const mention = new RegExp("(^|[^A-Za-z0-9_-])@?" + machine + "(?![A-Za-z0-9_-])", "i");
      if (mention.test(text) || (friendly.length >= 2 && low.includes(friendly))) return m.name;
    }
    return null;
  }

  // Acknowledgements update their handoff in place and carry their own timestamp.
  const runKey = (runId || "single") + "|" + (app.pinnedRunId || "live");
  const latestEvent = events.length ? events[events.length - 1] : null;
  const latestId = latestEvent?.id ?? null;
  const receipts = events.filter(ev => ev.kind === "handoff" && ev.directed && ev.acknowledged);
  const now = Date.now();
  const runChanged = hm.lastRunKey !== runKey;
  const newEvent = !runChanged && hm.lastEventId !== latestId && latestEvent;
  const newReceipts = runChanged ? [] : receipts.filter(ev => !hm.seenReceipts.has(ev.id));
  if (runChanged) {
    hm.lastRunKey = runKey;
    hm.replayIndex = null;
    hm.replayEnd = null;
    hm.flashUntil = 0;
    hm.flashEventId = null;
    hm.flashActors = new Set();
    hm.receiptWithoutTime = null;
  } else if (newEvent) {
    hm.receiptWithoutTime = null;
  }
  const newUntimedReceipt = newReceipts.filter(ev => !Number.isFinite(Date.parse(ev.acknowledgedAt))).at(-1);
  if (newUntimedReceipt) hm.receiptWithoutTime = newUntimedReceipt.id;
  const latestTimedReceipt = receipts.reduce((latest, ev) => {
    const time = Date.parse(ev.acknowledgedAt);
    return Number.isFinite(time) && (!latest || time > Date.parse(latest.acknowledgedAt)) ? ev : latest;
  }, null);
  const lastEventTime = Date.parse(latestEvent?.time);
  const latestReceipt = receipts.find(ev => ev.id === hm.receiptWithoutTime)
    || (latestTimedReceipt && (!Number.isFinite(lastEventTime) || Date.parse(latestTimedReceipt.acknowledgedAt) >= lastEventTime)
      ? latestTimedReceipt
      : null);
  const changedEvent = newReceipts.find(ev => ev.id === latestReceipt?.id) || newEvent || newReceipts.at(-1);
  if (changedEvent) {
    hm.flashUntil = now + 2400;
    hm.flashEventId = changedEvent.id;
    hm.flashActors = hmActors(changedEvent);
  }
  hm.lastEventId = latestId;
  hm.seenReceipts = new Set(receipts.map(ev => ev.id));

  if (hm.replayIndex !== null) {
    hm.replayEnd = Math.min(hm.replayEnd, events.length);
    hm.replayIndex = hm.replayEnd ? Math.min(hm.replayIndex, hm.replayEnd - 1) : null;
  }

  const isReplay = hm.replayIndex !== null;
  const showingReceipt = !isReplay && Boolean(latestReceipt);
  const activeEv = isReplay ? events[hm.replayIndex] : (latestReceipt || latestEvent);
  const scopeEvents = isReplay ? events.slice(0, hm.replayIndex + 1) : events;
  const isFresh = !isReplay && now < hm.flashUntil;
  const spotActors = isReplay ? hmActors(activeEv) : new Set();
  const lead = members.find(hmIsLead) || null;
  const missionTitle = (activeRun && activeRun.title) || (lead && lead.task ? hmOneLine(lead.task, 48) : "") || "团队协作现场";

  function hmHandoffAck(ev) {
    if (!ev.acknowledged) return isReplay ? "" : "待接手";
    if (!isReplay) return "已接手";
    const receiptTime = Date.parse(ev.acknowledgedAt);
    const replayTime = Date.parse(activeEv?.time);
    return Number.isFinite(receiptTime) && Number.isFinite(replayTime) && receiptTime < replayTime ? "已接手" : "";
  }

  function hmEventNodes(ev, keyPrefix, receipt, shownOutcomeIds) {
    const wrap = document.createDocumentFragment();
    if (!ev) return wrap;
    if (receipt) {
      wrap.append(
        hmActorBtn(ev.toName, keyPrefix + "-t"),
        el("span", "确认接手了"),
        hmActorBtn(ev.senderName, keyPrefix + "-s"),
        el("span", "的交接")
      );
      return wrap;
    }
    if (ev.kind === "member" && ev.member) {
      const m = membersMap.get(ev.member);
      const st = hmStatus({ state: ev.state || (m && m.state) });
      const label = ev.displayName && ev.displayName !== ev.member ? ev.displayName : null;
      wrap.append(
        hmActorBtn(ev.member, keyPrefix + "-m", label),
        el("span", (isReplay || data.recordingOnly ? "当时登记为" : "更新为") + st.text)
      );
      return wrap;
    }
    if (ev.directed && ev.senderName && ev.toName) {
      const from = hmActorBtn(ev.senderName, keyPrefix + "-s");
      const to = hmActorBtn(ev.toName, keyPrefix + "-t");
      if (ev.kind === "handoff") {
        const ack = hmHandoffAck(ev);
        wrap.append(from, el("span", "交给"), to);
        if (ack) wrap.append(el("span", "· " + ack));
      } else {
        wrap.append(from, el("span", "向"), to, el("span", HM_VERBS[ev.kind] || "发送了消息"));
      }
      return wrap;
    }
    const pub = ev.broadcast ? ev.publicText : null;
    const dupInOutcomes = !isReplay && shownOutcomeIds && shownOutcomeIds.has(ev.id);
    if (ev.senderName) wrap.append(hmActorBtn(ev.senderName, keyPrefix + "-p"));
    wrap.append(el("span", pub && !dupInOutcomes ? "：" + hmOneLine(pub, 96) : (HM_VERBS[ev.kind] || "更新了动态")));
    return wrap;
  }

  const latestRealTime = (() => {
    if (activeEv) return showingReceipt ? activeEv.acknowledgedAt : activeEv.time;
    let best = null;
    let bestMs = -Infinity;
    for (const m of members) {
      const t = memberLastTime(m).time;
      const ms = t ? Date.parse(t) : NaN;
      if (Number.isFinite(ms) && ms > bestMs) { bestMs = ms; best = t; }
    }
    return best;
  })();

  const frag = document.createDocumentFragment();
  const sheet = el("section", undefined, "hm-sheet hm-mode-" + hm.mode);
  sheet.setAttribute("aria-label", "团队概览");

  // 1. Clean White Header
  const header = el("header", undefined, "hm-header");
  const headMain = el("div", undefined, "hm-head-main");
  headMain.append(el("h2", missionTitle, "hm-title"));

  const metaRow = el("div", undefined, "hm-meta-row");
  const outcome = String((activeRun && activeRun.outcome) || "").toLowerCase();
  if (isReplay) {
    const tag = el("span", undefined, "hm-meta-tag is-replay");
    tag.append(el("span", undefined, "hm-dot st-waiting"), el("span", "回放模式 · 成员分工为最近记录"));
    metaRow.append(tag);
  } else if (outcome === "failed" || outcome === "interrupted") {
    const tag = el("span", undefined, "hm-meta-tag is-blocked");
    tag.append(el("span", undefined, "hm-dot st-blocked"), el("span", outcome === "failed" ? "本轮已失败" : "本轮已中断"));
    metaRow.append(tag);
  } else if (data.historical) {
    metaRow.append(el("span", "历史轮次", "hm-meta-tag"));
  }
  const headTime = hmTimeEl(latestRealTime);
  if (headTime) {
    const stamp = el("span", isReplay ? "回放时刻 " : "最近更新 ");
    stamp.append(headTime);
    metaRow.append(stamp);
  }
  if (metaRow.childNodes.length) headMain.append(metaRow);

  const switcher = el("div", undefined, "hm-switcher");
  switcher.setAttribute("role", "tablist");
  switcher.setAttribute("aria-label", "切换概览视图");
  for (const [id, label] of [["scene", "团队现场"], ["relay", "交接路线"]]) {
    const btn = el("button", label, "hm-switch-btn");
    btn.type = "button";
    btn.setAttribute("role", "tab");
    btn.setAttribute("aria-selected", String(hm.mode === id));
    btn.dataset.focusKey = "hm-mode:" + id;
    btn.addEventListener("click", () => { if (hm.mode !== id) { hm.mode = id; renderStage(); } });
    switcher.append(btn);
  }
  header.append(headMain, switcher);
  sheet.append(header);

  // 2. Body: Left Teammate Rail + Right Main Stage
  const body = el("div", undefined, "hm-body" + (members.length ? "" : " is-solo"));

  if (members.length) {
    const rail = el("nav", undefined, "hm-rail");
    rail.setAttribute("aria-label", "团队成员");
    rail.append(el("div", "团队成员", "hm-rail-title"));
    const list = el("ul", undefined, "hm-rail-list");
    for (const m of members) {
      const li = el("li");
      const sel = app.selectedMember === m.name;
      const hit = isFresh && hm.flashActors.has(m.name);
      const spot = isReplay && spotActors.has(m.name);
      const btn = el("button", undefined, "hm-peer-btn"
        + (sel ? " is-selected" : "")
        + (hit ? " hm-just-changed" : "")
        + (spot ? " hm-is-replayed" : ""));
      btn.type = "button";
      btn.dataset.focusKey = "hm-rail:" + m.name;
      btn.setAttribute("aria-pressed", String(sel));
      btn.append(hmBotAvatar(m, { showDot: true }));

      const info = el("span", undefined, "hm-peer-info");
      const top = el("span", undefined, "hm-peer-top");
      const idRow = el("span", undefined, "hm-peer-id-row");
      idRow.append(el("span", hmName(m), "hm-peer-name"));
      if (hmIsLead(m)) idRow.append(el("span", "领队", "hm-lead-badge"));
      top.append(idRow);
      const peerTime = hmTimeEl(memberLastTime(m).time, "hm-peer-time", true);
      if (peerTime) top.append(peerTime);
      info.append(top);

      const recentMsg = publicMemberMessage(m);
      const subText = (m.task ? hmOneLine(m.task, 26) : "")
        || (recentMsg ? hmOneLine(recentMsg.text, 26) : "")
        || memberRole(m)
        || (hmStatus(m).text !== "未回报" ? hmStatus(m).text : "");
      if (subText) info.append(el("span", subText, "hm-peer-sub"));
      btn.append(info);
      btn.addEventListener("click", () => selectMember(m.name, true));
      li.append(btn);
      list.append(li);
    }
    rail.append(list);
    body.append(rail);
  }

  const main = el("div", undefined, "hm-main");

  function hmActivityStrip(shownOutcomeIds) {
    if (!activeEv) return null;
    const reading = !isReplay && events.findLast(event => {
      const message = app.directedMessages.get(event.id);
      return message?.open && message.origin === "hm-pulse";
    });
    const shownEvent = reading || activeEv;
    const held = Boolean(reading && reading !== activeEv);
    const showReceipt = showingReceipt && !held;
    const strip = el("div", undefined, "hm-activity" + (isReplay ? " is-replay" : "") + (isFresh ? " hm-just-changed" : ""));
    const top = el("div", undefined, "hm-activity-top");
    const meta = el("div", undefined, "hm-activity-meta");
    const end = isReplay ? hm.replayEnd : events.length;
    const winStart = Math.max(0, end - HM_WINDOW);
    const winCount = end - winStart;

    if (isReplay) {
      meta.append(el("span", "回放", "hm-replay-mark"), el("span", "第 " + (hm.replayIndex - winStart + 1) + " / " + winCount + " 步", "hm-kicker"));
    } else {
      meta.append(el("span", held ? "正在查看的动态" : "最新动态", "hm-kicker"));
    }
    const tsNode = hmTimeEl(showReceipt ? shownEvent.acknowledgedAt : shownEvent.time);
    if (tsNode) meta.append(tsNode);

    const ctrls = el("div", undefined, "hm-replay-bar");
    if (isReplay || end > 1) {
      if (!isReplay) {
        const startBtn = el("button", "回放步骤", "hm-ctrl-btn");
        startBtn.type = "button";
        startBtn.dataset.focusKey = "hm-replay-start";
        startBtn.addEventListener("click", () => { hm.replayEnd = end; hm.replayIndex = end - 2; renderStage(); });
        ctrls.append(startBtn);
      } else {
        const dots = el("div", undefined, "hm-steps");
        for (let i = winStart; i < end; i++) {
          const d = el("button", undefined, "hm-step-dot");
          d.type = "button";
          const clock = hmClock(events[i].time);
          d.title = "第 " + (i - winStart + 1) + " 步" + (clock ? "（" + clock + "）" : "");
          d.setAttribute("aria-label", d.title);
          if (i === hm.replayIndex) d.setAttribute("aria-current", "step");
          d.dataset.focusKey = "hm-step:" + i;
          d.addEventListener("click", () => { hm.replayIndex = i; renderStage(); });
          dots.append(d);
        }
        const prevBtn = el("button", "上一步", "hm-ctrl-btn");
        prevBtn.type = "button";
        prevBtn.disabled = hm.replayIndex <= winStart;
        prevBtn.dataset.focusKey = "hm-replay-prev";
        prevBtn.addEventListener("click", () => { hm.replayIndex = Math.max(winStart, hm.replayIndex - 1); renderStage(); });

        const nextBtn = el("button", "下一步", "hm-ctrl-btn");
        nextBtn.type = "button";
        nextBtn.disabled = hm.replayIndex >= end - 1;
        nextBtn.dataset.focusKey = "hm-replay-next";
        nextBtn.addEventListener("click", () => { hm.replayIndex = Math.min(end - 1, hm.replayIndex + 1); renderStage(); });

        const liveBtn = el("button", "回到最新", "hm-ctrl-btn is-primary");
        liveBtn.type = "button";
        liveBtn.dataset.focusKey = "hm-replay-live";
        liveBtn.addEventListener("click", () => { hm.replayIndex = null; renderStage(); });

        ctrls.append(dots, prevBtn, nextBtn, liveBtn);
      }
    }
    top.append(meta, ctrls);
    const line = el("p", undefined, "hm-activity-text");
    line.append(hmEventNodes(shownEvent, "hm-pulse", showReceipt, shownOutcomeIds));
    strip.append(top, line);
    const shownAsHandoff = hm.mode === "relay" && shownEvent.kind === "handoff" && shownEvent.senderName !== shownEvent.toName;
    if (!shownAsHandoff && shownEvent.directed && (shownEvent.canReadMessage || shownEvent.publicSummary)) {
      strip.append(renderDirectedMessage(shownEvent, "hm-pulse", false));
    }
    return strip;
  }

  function hmWorkCard(member, focusPrefix) {
    const st = hmStatus(member);
    const sel = app.selectedMember === member.name;
    const hit = isFresh && hm.flashActors.has(member.name);
    const spot = isReplay && spotActors.has(member.name);
    const card = el("article", undefined, "hm-card hm-member" + (sel ? " is-selected" : "") + (hit ? " hm-just-changed" : "") + (spot ? " hm-is-replayed" : ""));

    const hitBtn = el("button", undefined, "hm-member-hit");
    hitBtn.type = "button";
    hitBtn.dataset.focusKey = (focusPrefix || "hm-m:") + member.name;
    hitBtn.setAttribute("aria-pressed", String(sel));

    const head = el("div", undefined, "hm-member-head");
    const id = el("span", undefined, "hm-person-id");
    id.append(hmBotAvatar(member, { small: true }));
    const names = el("span", undefined, "hm-person-names");
    names.append(el("span", hmName(member), "hm-person-name"));
    if (hmIsLead(member)) {
      names.append(el("span", "领队", "hm-lead-badge"));
    } else {
      const role = memberRole(member);
      if (role) names.append(el("span", role, "hm-person-role"));
    }
    id.append(names);

    const statusMeta = el("span", undefined, "hm-status-meta");
    const stateChip = el("span", undefined, "hm-state-chip st-" + st.state);
    stateChip.append(el("span", undefined, "hm-dot st-" + st.state), el("span", st.text));
    statusMeta.append(stateChip);
    const timeEl = hmTimeEl(memberLastTime(member).time);
    if (timeEl) statusMeta.append(timeEl);
    head.append(id, statusMeta);
    hitBtn.append(head);

    const taskText = member.task ? hmOneLine(member.task, 120) : "";
    const recentMsg = !taskText ? publicMemberMessage(member) : null;
    const msgText = recentMsg ? hmHumanize(recentMsg.text) : "";

    if (taskText) hitBtn.append(el("p", taskText, "hm-task-primary"));
    else if (msgText) hitBtn.append(el("p", hmOneLine(msgText, 120), "hm-task-primary"));
    else hitBtn.append(el("p", "暂未登记任务", "hm-task-primary is-empty"));

    hitBtn.addEventListener("click", () => selectMember(member.name, true));
    card.append(hitBtn);

    if (member.dependency) {
      const peer = hmFindPeerInText(member.dependency, member.name);
      const depCls = "hm-dep-line" + (st.state === "blocked" ? " is-blocked" : (st.state === "waiting" ? " is-waiting" : ""));
      const depLine = el("div", undefined, depCls);
      depLine.append(el("span", (st.state === "blocked" ? "阻塞：" : "依赖：") + hmOneLine(member.dependency, 72)));
      if (peer) depLine.append(hmActorBtn(peer, "hm-dep-" + member.name + "-" + peer));
      card.append(depLine);
    }
    return card;
  }

  if (hm.mode === "scene") {
    if (isReplay) {
      const replayStrip = hmActivityStrip(null);
      if (replayStrip) main.append(replayStrip);
    }

    // 1) Lead & Team Work FIRST at top of screen
    const wSec = el("div", undefined, "hm-sec");
    if (!members.length) {
      wSec.append(el("p", "本轮暂无成员记录。", "hm-empty-note"));
    } else {
      const wHead = el("div", undefined, "hm-sec-head");
      wHead.append(el("h3", "领队与成员分工"));
      const grid = el("div", undefined, "hm-work-grid" + (members.length === 1 ? " is-single" : ""));
      for (const m of members) grid.append(hmWorkCard(m, "hm-m:"));
      wSec.append(wHead, grid);
    }
    main.append(wSec);

    // 2) Blockers & Unacknowledged Handoffs (omitted when empty)
    const blockedMembers = members.filter(m => m.state === "blocked");
    const pendingHandoffs = scopeEvents.filter(ev =>
      ev.kind === "handoff" && ev.directed && ev.senderName !== ev.toName && hmHandoffAck(ev) === "待接手"
    ).slice(-3).reverse();

    if (blockedMembers.length || pendingHandoffs.length) {
      const aSec = el("div", undefined, "hm-sec");
      const aHead = el("div", undefined, "hm-sec-head");
      aHead.append(el("h3", "阻塞与待接手"));
      const ul = el("ul", undefined, "hm-attention-list");

      for (const m of blockedMembers) {
        const li = el("li", undefined, "hm-attention-item is-blocked");
        const left = el("div", undefined, "hm-attention-main");
        left.append(el("span", "受阻", "hm-tag is-blocked"), hmActorBtn(m.name, "hm-blk-" + m.name), el("span", hmOneLine(m.dependency || m.task || "已标记受阻", 88)));
        li.append(left);
        const t = hmTimeEl(memberLastTime(m).time);
        if (t) li.append(t);
        ul.append(li);
      }
      for (const ev of pendingHandoffs) {
        const li = el("li", undefined, "hm-attention-item");
        const left = el("div", undefined, "hm-attention-main");
        left.append(el("span", "待接手", "hm-tag is-wait"), hmActorBtn(ev.senderName, "hm-pend-s-" + ev.id), el("span", "→"), hmActorBtn(ev.toName, "hm-pend-t-" + ev.id));
        li.append(left);
        const t = hmTimeEl(ev.time);
        if (t) li.append(t);
        ul.append(li);
      }
      aSec.append(aHead, ul);
      main.append(aSec);
    }

    // 3) Public Deliverables: real ready / check broadcasts only, deduplicated
    const rawOutcomes = scopeEvents.filter(ev =>
      ev.broadcast && ev.publicText && (ev.kind === "ready" || ev.kind === "check")
    ).reverse();
    const seenOutcomes = new Set();
    const outcomes = [];
    for (const ev of rawOutcomes) {
      const clean = hmHumanize(ev.publicText);
      if (!clean) continue;
      const key = (ev.senderName || "") + "\0" + clean;
      if (seenOutcomes.has(key)) continue;
      seenOutcomes.add(key);
      outcomes.push({ ev, text: clean });
      if (outcomes.length >= 4) break;
    }
    const shownOutcomeIds = new Set(outcomes.map(item => item.ev.id));

    if (outcomes.length) {
      const oSec = el("div", undefined, "hm-sec");
      const oHead = el("div", undefined, "hm-sec-head");
      oHead.append(el("h3", "公开成果"));
      if (rawOutcomes.length > outcomes.length) oHead.append(el("span", "最近 " + outcomes.length + " 条", "hm-sec-note"));
      const ul = el("ul", undefined, "hm-outcomes");
      for (const item of outcomes) {
        const ev = item.ev;
        const li = el("li", undefined, "hm-outcome-card" + (isFresh && ev.id === hm.flashEventId ? " hm-just-changed" : ""));
        const top = el("div", undefined, "hm-outcome-head");
        const who = el("div", undefined, "hm-outcome-who");
        if (ev.senderName) who.append(hmBotAvatar(ev.senderName, { small: true }), hmActorBtn(ev.senderName, "hm-out-" + ev.id));
        who.append(el("span", ev.kind === "check" ? "验收" : "交付", "hm-tag is-good"));
        top.append(who);
        const t = hmTimeEl(ev.time);
        if (t) top.append(t);
        li.append(top, el("p", item.text, "hm-outcome-body"));
        ul.append(li);
      }
      oSec.append(oHead, ul);
      main.append(oSec);
    }

    // 4) Latest Activity & Replay (kept accessible without duplicating outcomes)
    if (!isReplay) {
      const strip = hmActivityStrip(shownOutcomeIds);
      if (strip) main.append(strip);
    }
  } else {
    // Mode 2: 交接路线
    const strip = hmActivityStrip(null);
    if (strip) main.append(strip);
    const legs = scopeEvents.filter(ev => ev.kind === "handoff" && ev.directed && ev.senderName !== ev.toName);
    const linked = new Set();
    for (const leg of legs) { linked.add(leg.senderName); linked.add(leg.toName); }

    const lastLeg = legs.length ? legs[legs.length - 1] : null;
    if (lastLeg) {
      const summary = el("div", undefined, "hm-relay-summary");
      summary.append(el("span", "最近交接：", "hm-kicker"), hmActorBtn(lastLeg.senderName, "hm-rs-from"), el("span", "→"), hmActorBtn(lastLeg.toName, "hm-rs-to"));
      const ack = hmHandoffAck(lastLeg);
      if (ack) summary.append(el("span", ack, "hm-tag" + (ack === "已接手" ? " is-good" : " is-wait")));
      const lt = hmTimeEl(lastLeg.time);
      if (lt) summary.append(lt);
      main.append(summary);
    }

    const tSec = el("div", undefined, "hm-sec");
    const tHead = el("div", undefined, "hm-sec-head");
    const visibleLegs = legs.slice(-12);
    tHead.append(el("h3", "交接路线"));
    if (legs.length > 12) tHead.append(el("span", "最近 12 次交接", "hm-sec-note"));
    tSec.append(tHead);

    if (!visibleLegs.length) {
      tSec.append(el("p", isReplay ? "回看到这一步时还没有交接记录。" : "本轮暂无成员间的交接记录。", "hm-empty-note"));
    } else {
      const ol = el("ol", undefined, "hm-relay-track");
      const base = legs.length - visibleLegs.length;
      visibleLegs.forEach((leg, i) => {
        const fromM = membersMap.get(leg.senderName) || { name: leg.senderName, state: "unknown" };
        const toM = membersMap.get(leg.toName) || { name: leg.toName, state: "unknown" };
        const hit = isFresh && leg.id === hm.flashEventId;
        const spot = isReplay && leg.id === activeEv?.id;
        const li = el("li", undefined, "hm-card hm-leg" + (hit ? " hm-just-changed" : "") + (spot ? " hm-is-replayed" : ""));
        li.append(el("span", String(base + i + 1).padStart(2, "0"), "hm-leg-num"));

        function hmStation(m, key) {
          const sel = app.selectedMember === m.name;
          const btn = el("button", undefined, "hm-station" + (sel ? " is-selected" : ""));
          btn.type = "button";
          btn.dataset.focusKey = key;
          btn.setAttribute("aria-pressed", String(sel));
          const top = el("div", undefined, "hm-member-head");
          const id = el("span", undefined, "hm-person-id");
          id.append(hmBotAvatar(m, { small: true, showDot: true }), el("span", hmName(m), "hm-person-name"));
          top.append(id);
          btn.append(top);
          if (m.task) btn.append(el("p", hmOneLine(m.task, 58), "hm-station-task"));
          btn.addEventListener("click", () => selectMember(m.name, true));
          return btn;
        }

        const bridge = el("div", undefined, "hm-bridge");
        const ack = hmHandoffAck(leg);
        const rail = hmSvg("svg", { class: "hm-bridge-rail", viewBox: "0 0 112 16", fill: "none", "aria-hidden": "true" });
        const stroke = ack === "待接手" ? "var(--hm-waiting)" : (ack === "已接手" ? "var(--hm-complete)" : "#a3a3a3");
        rail.append(
          hmSvg("circle", { cx: 6, cy: 8, r: 2.6, fill: stroke }),
          hmSvg("line", { x1: 9, y1: 8, x2: 100, y2: 8, stroke: stroke, "stroke-width": 1.5 }),
          hmSvg("path", { d: "M96 4L104 8L96 12", stroke: stroke, "stroke-width": 1.6, "stroke-linecap": "round", "stroke-linejoin": "round" })
        );
        bridge.append(rail);
        const metaText = [ack, hmClock(leg.time)].filter(Boolean).join(" · ");
        const metaCls = "hm-bridge-meta" + (ack === "已接手" ? " is-ack" : (ack ? " is-wait" : ""));
        if (metaText) bridge.append(el("span", metaText, metaCls));

        li.append(hmStation(fromM, "hm-relay-f-" + leg.id), bridge, hmStation(toM, "hm-relay-t-" + leg.id));
        if (leg.canReadMessage || leg.publicSummary) li.append(renderDirectedMessage(leg, "hm-relay", false));
        ol.append(li);
      });
      tSec.append(ol);
    }
    main.append(tSec);

    const rest = members.filter(m => !linked.has(m.name));
    if (linked.size && rest.length) {
      const rSec = el("div", undefined, "hm-sec");
      const rHead = el("div", undefined, "hm-sec-head");
      rHead.append(el("h3", "未在交接中的成员"));
      const grid = el("div", undefined, "hm-work-grid" + (rest.length === 1 ? " is-single" : ""));
      for (const m of rest) grid.append(hmWorkCard(m, "hm-u:"));
      rSec.append(rHead, grid);
      main.append(rSec);
    }
  }

  body.append(main);
  sheet.append(body);
  frag.append(sheet);
  return frag;
}
"""


__all__ = ("SCRIPT", "STYLE")
