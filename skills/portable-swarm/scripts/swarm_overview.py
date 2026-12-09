"""Self-contained editorial human overview assets for the Portable Agent Swarm console."""

STYLE = """
.hm-sheet {
  --hm-paper: #fbf9f4;
  --hm-card: #ffffff;
  --hm-tint: #f3ede3;
  --hm-rule: #e5ddd1;
  --hm-rule-strong: #cdc2b2;
  --hm-ink: #191715;
  --hm-ink-2: #46403a;
  --hm-muted: #787066;
  --hm-accent: #c84323;
  --hm-accent-soft: #fdf1ed;
  --hm-accent-bd: #efc2b4;
  --hm-forest: #1c654b;
  --hm-ochre: #96600d;
  --hm-crimson: #b42318;
  --hm-crimson-soft: #fef3f2;
  --hm-serif: "Songti SC", "STSong", "Noto Serif CJK SC", "Source Han Serif SC", Georgia, serif;
  background: var(--hm-paper);
  color: var(--hm-ink);
  border: 1px solid var(--hm-rule);
  border-top: 3px solid var(--hm-ink);
  border-radius: 14px;
  padding: clamp(1.15rem, 2.8vw, 2.2rem);
  box-shadow: 0 10px 28px rgba(25, 23, 21, 0.045);
  display: grid;
  gap: clamp(1.1rem, 2.3vw, 1.7rem);
  min-width: 0;
}
.hm-sheet.hm-mode-relay {
  --hm-paper: #f6f8fc;
  --hm-tint: #ebf1f8;
  --hm-rule: #d7e0ec;
  --hm-rule-strong: #b7c6d8;
  --hm-ink: #13253c;
  --hm-ink-2: #354962;
  --hm-muted: #62748b;
  --hm-accent: #1c5192;
  --hm-accent-soft: #edf4fc;
  --hm-accent-bd: #bad2ee;
  border-top-color: var(--hm-accent);
}
:where(.hm-sheet button) {
  font: inherit; color: inherit; background: none; border: 0; padding: 0; text-align: left; cursor: pointer;
}
.hm-sheet button:focus-visible { outline: 2px solid var(--hm-accent); outline-offset: 2px; border-radius: 6px; }

/* Masthead & Mode Switcher */
.hm-masthead { display: grid; gap: 0.7rem; padding-bottom: 1.1rem; border-bottom: 1px solid var(--hm-rule); }
.hm-mast-bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.65rem 1rem; }
.hm-dateline { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 0.45rem 0.75rem; font-size: 0.8rem; color: var(--hm-muted); }
.hm-live-tag { display: inline-flex; align-items: center; gap: 0.4rem; color: var(--hm-ink); font-weight: 600; }
.hm-live-dot { width: 0.48rem; height: 0.48rem; border-radius: 50%; background: var(--hm-accent); box-shadow: 0 0 0 3px var(--hm-accent-soft); }
.hm-live-dot.is-calm { background: var(--hm-forest); box-shadow: none; }
.hm-live-dot.is-replay { background: var(--hm-ochre); box-shadow: none; }
.hm-live-dot.is-pulse { animation: hm-breathe 2.4s ease-in-out infinite; }
.hm-switcher {
  display: inline-flex; align-items: center; gap: 0.18rem; padding: 0.2rem;
  border-radius: 999px; border: 1px solid var(--hm-rule-strong); background: var(--hm-card);
}
.hm-switch-btn {
  padding: 0.34rem 0.9rem; border-radius: 999px; font-size: 0.82rem; font-weight: 600;
  color: var(--hm-muted); white-space: nowrap; transition: background-color 150ms ease, color 150ms ease;
}
.hm-switch-btn:hover { color: var(--hm-ink); }
.hm-switch-btn[aria-selected="true"] { background: var(--hm-ink); color: #ffffff; }
.hm-mode-relay .hm-switch-btn[aria-selected="true"] { background: var(--hm-accent); }
.hm-title {
  font-family: var(--hm-serif); font-size: clamp(1.42rem, 3vw, 2.08rem); font-weight: 700;
  line-height: 1.26; letter-spacing: -0.015em; color: var(--hm-ink); overflow-wrap: anywhere;
}

/* Shared Editorial Card & Typography Primitives */
.hm-card {
  background: var(--hm-card); border: 1px solid var(--hm-rule); border-radius: 12px;
  transition: border-color 150ms ease, box-shadow 150ms ease, background-color 200ms ease; min-width: 0;
}
.hm-card:hover { border-color: var(--hm-rule-strong); }
.hm-card.is-selected { border-color: var(--hm-accent); box-shadow: 0 0 0 1px var(--hm-accent); }
.hm-kicker { font-size: 0.75rem; font-weight: 700; letter-spacing: 0.08em; color: var(--hm-muted); }
.hm-person-id { display: inline-flex; align-items: center; gap: 0.52rem; min-width: 0; }
.hm-mark { width: 1.28rem; height: 1.28rem; flex: 0 0 auto; display: block; }
.hm-person-name { font-size: 0.95rem; font-weight: 700; color: var(--hm-ink); overflow-wrap: anywhere; }
.hm-person-role { font-size: 0.78rem; color: var(--hm-muted); margin-left: 0.35rem; font-weight: 500; }
.hm-state-word { font-size: 0.79rem; font-weight: 600; white-space: nowrap; color: var(--hm-muted); }
.hm-state-word.st-active { color: var(--hm-accent); }
.hm-state-word.st-waiting { color: var(--hm-ochre); }
.hm-state-word.st-complete { color: var(--hm-forest); }
.hm-state-word.st-blocked { color: var(--hm-crimson); }
.hm-task-line { font-size: 0.94rem; line-height: 1.56; color: var(--hm-ink-2); overflow-wrap: anywhere; }
.hm-inline-actor {
  font-weight: 700; color: var(--hm-ink); border-bottom: 1px solid var(--hm-rule-strong);
  transition: color 120ms ease, border-color 120ms ease;
}
.hm-inline-actor:hover { color: var(--hm-accent); border-bottom-color: var(--hm-accent); }

/* Hero: Primary Action + Pinned Lead (团队现场) */
.hm-hero { display: grid; grid-template-columns: minmax(0, 1.32fr) minmax(0, 1fr); gap: 1rem 1.4rem; align-items: stretch; }
.hm-action-box {
  display: grid; align-content: center; gap: 0.45rem; padding: 1.08rem 1.22rem;
  background: var(--hm-tint); border-left: 3px solid var(--hm-ink); border-radius: 0 11px 11px 0;
}
.hm-action-box.tone-blocked { background: var(--hm-crimson-soft); border-left-color: var(--hm-crimson); }
.hm-action-box.tone-done { border-left-color: var(--hm-forest); }
.hm-action-box.tone-live { border-left-color: var(--hm-accent); }
.hm-action-headline {
  font-family: var(--hm-serif); font-size: clamp(1.06rem, 1.9vw, 1.24rem); font-weight: 700;
  line-height: 1.42; color: var(--hm-ink); display: flex; flex-wrap: wrap; gap: 0.15rem 0.25rem;
}
.hm-action-sub { font-size: 0.94rem; line-height: 1.56; color: var(--hm-ink-2); }
.hm-lead { display: grid; align-content: start; gap: 0.52rem; padding: 1.05rem 1.2rem; width: 100%; }

/* Latest Change & Controlled Replay Strip */
.hm-pulse {
  display: grid; gap: 0.65rem; padding: 0.92rem 1.15rem; background: var(--hm-card);
  border: 1px solid var(--hm-rule); border-left: 3px solid var(--hm-accent); border-radius: 10px;
}
.hm-pulse.is-replay { border-left-color: var(--hm-ochre); background: #fffcf5; }
.hm-pulse-top { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.5rem 0.9rem; }
.hm-pulse-meta { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 0.5rem; }
.hm-replay-mark {
  padding: 0.08rem 0.48rem; border-radius: 4px; border: 1px solid #e4c78a;
  background: #fef6e4; color: var(--hm-ochre); font-size: 0.75rem; font-weight: 700;
}
.hm-time { font-size: 0.8rem; color: var(--hm-muted); font-variant-numeric: tabular-nums; }
.hm-pulse-text { font-size: 1rem; line-height: 1.56; display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.15rem 0.26rem; }
.hm-replay-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 0.38rem; }
.hm-ctrl-btn {
  padding: 0.26rem 0.66rem; border: 1px solid var(--hm-rule-strong); border-radius: 6px;
  background: var(--hm-paper); font-size: 0.78rem; font-weight: 600; color: var(--hm-ink-2); white-space: nowrap;
}
.hm-ctrl-btn:hover:not(:disabled) { border-color: var(--hm-ink); color: var(--hm-ink); }
.hm-ctrl-btn:disabled { opacity: 0.42; cursor: not-allowed; }
.hm-ctrl-btn.is-primary { background: var(--hm-ink); border-color: var(--hm-ink); color: #ffffff; }
.hm-steps { display: inline-flex; align-items: center; gap: 0.28rem; margin-right: 0.2rem; }
.hm-step-dot { width: 0.54rem; height: 0.54rem; border-radius: 50%; background: var(--hm-rule-strong); transition: transform 140ms ease, background-color 140ms ease; }
.hm-step-dot[aria-current="step"] { background: var(--hm-ochre); transform: scale(1.28); }

/* Sections & Roster (团队现场) */
.hm-sec { display: grid; gap: 0.85rem; }
.hm-sec-head {
  display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between;
  gap: 0.35rem 0.8rem; padding-bottom: 0.45rem; border-bottom: 1px solid var(--hm-rule);
}
.hm-sec-head h3 { font-family: var(--hm-serif); font-size: 1.02rem; font-weight: 700; color: var(--hm-ink); }
.hm-sec-note { font-size: 0.8rem; color: var(--hm-muted); }
.hm-roster { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.9rem; }
.hm-member { display: grid; align-content: start; gap: 0.52rem; padding: 1rem 1.1rem; }
.hm-member-hit { display: grid; gap: 0.46rem; width: 100%; }
.hm-member-head { display: flex; align-items: center; justify-content: space-between; gap: 0.5rem; }
.hm-wait-line {
  display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.28rem; padding-top: 0.48rem;
  border-top: 1px dashed var(--hm-rule); font-size: 0.81rem; line-height: 1.45; color: var(--hm-ochre);
}
.hm-wait-line.is-blocked { color: var(--hm-crimson); }
.hm-done-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(15.5rem, 1fr)); gap: 0.65rem; }
.hm-done-item { display: grid; gap: 0.3rem; padding: 0.74rem 0.92rem; background: rgba(255, 255, 255, 0.72); width: 100%; }
.hm-done-item:hover { background: var(--hm-card); }

/* Architectural Relay Track (交接路线) */
.hm-relay-summary {
  padding: 0.95rem 1.15rem; background: var(--hm-tint); border-radius: 10px;
  border-left: 3px solid var(--hm-accent); font-size: 0.94rem; line-height: 1.56; color: var(--hm-ink-2);
}
.hm-relay-track { list-style: none; padding: 0; display: grid; gap: 0.85rem; }
.hm-leg {
  position: relative; display: grid;
  grid-template-columns: 2.3rem minmax(0, 1fr) minmax(8.5rem, 11.2rem) minmax(0, 1.18fr);
  align-items: center; gap: 0.72rem 0.92rem; padding: 0.92rem 1.05rem;
}
.hm-leg:not(:last-child)::after {
  content: ""; position: absolute; left: 2.15rem; top: calc(100% + 1px); height: 0.85rem;
  border-left: 1.5px dashed var(--hm-rule-strong); pointer-events: none;
}
.hm-leg-num {
  width: 2.05rem; height: 2.05rem; border-radius: 50%; border: 1px solid var(--hm-rule-strong);
  background: var(--hm-paper); display: grid; place-items: center; font-family: var(--hm-serif);
  font-size: 0.86rem; font-weight: 700; color: var(--hm-accent); font-variant-numeric: tabular-nums;
}
.hm-station { display: grid; gap: 0.28rem; padding: 0.62rem 0.78rem; background: var(--hm-paper); width: 100%; }
.hm-station:hover { background: var(--hm-card); }
.hm-bridge { display: grid; justify-items: center; gap: 0.2rem; text-align: center; }
.hm-bridge-verb { font-size: 0.79rem; font-weight: 700; color: var(--hm-ink); }
.hm-bridge-rail { width: 100%; height: 1rem; display: block; }
.hm-bridge-ack { font-size: 0.75rem; color: var(--hm-muted); font-variant-numeric: tabular-nums; }
.hm-bridge-ack.is-ack { color: var(--hm-forest); font-weight: 600; }
.hm-bridge-ack.is-wait { color: #c84323; font-weight: 600; }
.hm-empty-note {
  padding: 1.1rem 1.18rem; border: 1px dashed var(--hm-rule-strong); border-radius: 10px;
  color: var(--hm-muted); font-size: 0.88rem; line-height: 1.6;
}

/* Live Change Highlight & Replay Spotlight */
.hm-just-changed { animation: hm-highlight 2.4s ease-out 1; }
.hm-is-replayed { border-color: var(--hm-ochre); background: #fffcf5; box-shadow: 0 0 0 1px rgba(150, 96, 13, 0.32); }
@keyframes hm-breathe { 0%, 100% { box-shadow: 0 0 0 2px var(--hm-accent-soft); } 50% { box-shadow: 0 0 0 6px var(--hm-accent-soft); } }
@keyframes hm-highlight {
  0% { background-color: var(--hm-accent-soft); border-color: var(--hm-accent); }
  35% { background-color: var(--hm-accent-soft); border-color: var(--hm-accent-bd); }
  100% { background-color: var(--hm-card); }
}
@media (prefers-reduced-motion: reduce) {
  .hm-live-dot.is-pulse, .hm-just-changed { animation: none; }
  .hm-just-changed { border-color: var(--hm-accent); }
}
@media (max-width: 52rem) {
  .hm-hero, .hm-roster, .hm-leg { grid-template-columns: minmax(0, 1fr); }
  .hm-leg:not(:last-child)::after, .hm-bridge-rail { display: none; }
  .hm-bridge { justify-items: start; text-align: left; padding-left: 0.6rem; border-left: 2px solid var(--hm-accent-bd); }
}
@media (max-width: 34rem) {
  .hm-sheet { padding: 0.95rem 0.88rem; gap: 1rem; }
  .hm-switcher { width: 100%; display: grid; grid-template-columns: repeat(2, 1fr); }
  .hm-switch-btn { text-align: center; padding: 0.4rem 0.5rem; }
  .hm-done-list { grid-template-columns: minmax(0, 1fr); }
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
  const events = (data.events || []).filter(ev => ev.kind !== "mode" && (ev.kind !== "member" || ev.member));
  const runs = Array.isArray(data.runs) ? data.runs : [];
  const runId = data.runId != null ? String(data.runId) : null;
  const activeRun = runId ? (runs.find(r => String(r.run_id) === runId) || null) : null;

  const HM_SVG = "http://www.w3.org/2000/svg";
  const HM_STATES = { active: "正在处理", waiting: "等候衔接", complete: "已完成", blocked: "卡住了", unknown: "暂未回报" };
  const HM_STIFF = { "活跃": "正在处理", "等待": "等候衔接", "完成": "已完成", "阻塞": "卡住了", "未知": "暂未回报" };
  const HM_VERBS = {
    ready: "提交了成果", assign: "分派了任务",
    check: "送交了验收", ack: "确认接手", message: "发了消息", task: "更新了任务",
  };
  const HM_WINDOW = 8;

  function hmSvg(tag, attrs) {
    const n = document.createElementNS(HM_SVG, tag);
    for (const [k, v] of Object.entries(attrs || {})) n.setAttribute(k, String(v));
    return n;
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

  function hmClock(val) {
    if (!val) return "时间未记";
    const d = new Date(val);
    return Number.isNaN(d.getTime()) ? String(val) : d.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false });
  }

  function hmStatus(member) {
    const raw = String((member && member.state) || "unknown").trim().toLowerCase();
    const state = Object.hasOwn(HM_STATES, raw) ? raw : "unknown";
    const label = member && typeof member.stateLabel === "string" ? member.stateLabel.trim() : "";
    const isCode = /^(active|running|working|waiting|idle|complete|completed|done|blocked|unknown)$/i.test(label);
    const text = label && !isCode ? (member.stateSource === "run_lifecycle" ? label : (HM_STIFF[label] || label)) : HM_STATES[state];
    return { state, text };
  }

  function hmIsLead(member) {
    return member?.isCoordinator === true;
  }

  function hmOneLine(text, limit) {
    const clean = hmHumanize(text);
    if (!clean) return "";
    const first = clean.split(/[。！？\n]/)[0].trim() || clean;
    return first.length > (limit || 68) ? first.slice(0, (limit || 68) - 1) + "…" : first;
  }

  function hmTask(member) {
    if (member && member.task) return hmOneLine(member.task, 72);
    return "暂无任务说明";
  }

  function hmMark(state, isLead) {
    const svg = hmSvg("svg", { class: "hm-mark", viewBox: "0 0 24 24", fill: "none", "aria-hidden": "true" });
    if (isLead) {
      svg.append(
        hmSvg("path", { d: "M12 2.5L14.8 9.2L21.5 12L14.8 14.8L12 21.5L9.2 14.8L2.5 12L9.2 9.2Z", stroke: "var(--hm-accent)", "stroke-width": 1.7, "stroke-linejoin": "round" }),
        hmSvg("circle", { cx: 12, cy: 12, r: 2.3, fill: "var(--hm-ink)" })
      );
    } else if (state === "active") {
      svg.append(
        hmSvg("path", { d: "M12 3.5A8.5 8.5 0 1 1 5.2 17.1", stroke: "var(--hm-accent)", "stroke-width": 1.8, "stroke-linecap": "round" }),
        hmSvg("circle", { cx: 12, cy: 12, r: 3, fill: "var(--hm-accent)" })
      );
    } else if (state === "waiting") {
      svg.append(hmSvg("path", { d: "M7 4.5H17M7 19.5H17M8.5 4.5C8.5 9.2 12 10.6 12 12C12 13.4 8.5 14.8 8.5 19.5M15.5 4.5C15.5 9.2 12 10.6 12 12C12 13.4 15.5 14.8 15.5 19.5", stroke: "var(--hm-ochre)", "stroke-width": 1.65, "stroke-linecap": "round" }));
    } else if (state === "complete") {
      svg.append(
        hmSvg("circle", { cx: 12, cy: 12, r: 8.5, stroke: "var(--hm-forest)", "stroke-width": 1.65 }),
        hmSvg("path", { d: "M8.3 12.2L10.9 14.8L16 9.5", stroke: "var(--hm-forest)", "stroke-width": 1.9, "stroke-linecap": "round", "stroke-linejoin": "round" })
      );
    } else if (state === "blocked") {
      svg.append(
        hmSvg("polygon", { points: "12 3 21 12 12 21 3 12", stroke: "var(--hm-crimson)", "stroke-width": 1.75, "stroke-linejoin": "round" }),
        hmSvg("path", { d: "M12 8.2V12.6M12 15.8V16", stroke: "var(--hm-crimson)", "stroke-width": 2, "stroke-linecap": "round" })
      );
    } else {
      svg.append(hmSvg("circle", { cx: 12, cy: 12, r: 7.5, stroke: "var(--hm-muted)", "stroke-width": 1.6, "stroke-dasharray": "3.2 3" }));
    }
    return svg;
  }

  function hmActorBtn(machineName, key, label) {
    const b = el("button", label || hmName(machineName), "hm-inline-actor");
    b.type = "button";
    if (key) b.dataset.focusKey = key;
    b.addEventListener("click", ev => { ev.stopPropagation(); selectMember(machineName, true); });
    return b;
  }

  function hmActors(ev) {
    return new Set([ev && ev.senderName, ev && ev.toName, ev && ev.member].filter(Boolean));
  }

  function hmHandoffAck(ev) {
    if (!ev.acknowledged) return isReplay ? "" : "待确认";
    if (!isReplay) return "已接手";
    const receiptTime = Date.parse(ev.acknowledgedAt);
    const replayTime = Date.parse(activeEv?.time);
    return receiptTime < replayTime ? "已接手" : "";
  }

  function hmEventNodes(ev, keyPrefix, receipt) {
    const wrap = document.createDocumentFragment();
    if (!ev) {
      wrap.append(el("span", "本轮暂无动态记录。"));
      return wrap;
    }
    if (receipt) {
      wrap.append(hmActorBtn(ev.toName, keyPrefix + "-t"), el("span", "确认接手了"),
        hmActorBtn(ev.senderName, keyPrefix + "-s"), el("span", "的交接。"));
      return wrap;
    }
    if (ev.kind === "member" && ev.member) {
      const m = membersMap.get(ev.member);
      const st = hmStatus({ state: ev.state || (m && m.state) });
      const label = ev.displayName !== ev.member ? ev.displayName : null;
      wrap.append(hmActorBtn(ev.member, keyPrefix + "-m", label),
        el("span", (isReplay || data.recordingOnly ? "当时登记为" : "登记为") + st.text + "。"));
      return wrap;
    }
    if (ev.directed && ev.senderName && ev.toName) {
      const from = hmActorBtn(ev.senderName, keyPrefix + "-s");
      const to = hmActorBtn(ev.toName, keyPrefix + "-t");
      if (ev.kind === "handoff") {
        const ack = hmHandoffAck(ev);
        wrap.append(from, el("span", "交给了"), to, el("span", ack ? "，" + ack + "。" : "。"));
      } else {
        wrap.append(from, el("span", "向"), to, el("span", (HM_VERBS[ev.kind] || "发送了一条消息") + "。"));
      }
      return wrap;
    }
    const pub = ev.broadcast ? ev.publicText : null;
    if (ev.senderName) wrap.append(hmActorBtn(ev.senderName, keyPrefix + "-p"));
    if (pub) {
      wrap.append(el("span", "同步给全队：" + hmOneLine(pub, 88)));
    } else {
      wrap.append(el("span", (HM_VERBS[ev.kind] || "登记了一条动态") + "。"));
    }
    return wrap;
  }

  function hmFindPeerInText(text, selfName) {
    if (!text) return null;
    const low = text.toLowerCase();
    for (const m of members) {
      if (!m || !m.name || m.name === selfName) continue;
      const friendly = hmName(m).toLowerCase();
      const machine = m.name.replace(/[.*+?^$\{\}()|[\]\\]/g, "\\$&");
      const mention = new RegExp("(^|[^A-Za-z0-9_-])@?" + machine + "(?![A-Za-z0-9_-])", "i");
      if (mention.test(text) || (friendly.length >= 2 && low.includes(friendly))) {
        return m.name;
      }
    }
    return null;
  }

  function hmWaitInfo(member) {
    if (!member) return null;
    if (member.dependency) {
      const peer = hmFindPeerInText(member.dependency, member.name);
      const clean = hmOneLine(member.dependency, 56);
      return { peer, blocked: member.state === "blocked", text: clean };
    }
    if (member.state === "waiting") {
      return { peer: null, blocked: false, text: "等待原因尚未登记" };
    }
    if (member.state === "blocked") {
      return { peer: null, blocked: true, text: "受阻原因尚未登记" };
    }
    return null;
  }

  function hmPrimaryVerdict(lead) {
    const outcome = String((activeRun && activeRun.outcome) || "").toLowerCase();
    const blocked = members.filter(m => m.state === "blocked");
    const active = members.filter(m => m.state === "active");
    const waiting = members.filter(m => m.state === "waiting");
    const complete = members.filter(m => m.state === "complete");

    if (outcome === "completed" || outcome === "complete" || outcome === "done") {
      return {
        tone: "done",
        text: "这一轮已经收口，可以查收结果",
        sub: data.review
          ? "全队工作已告一段落，需要看细节可点开任意成员或切换上方复盘。"
          : "本轮任务已标记完成，点击下方任意成员可查看各自交付记录。",
      };
    }
    if (outcome === "failed" || outcome === "interrupted") {
      return {
        tone: "blocked",
        text: (outcome === "failed" ? "这一轮已失败" : "这一轮已中断") + "，可查看收尾记录",
        sub: lead ? "可先点开领队「" + hmName(lead) + "」确认卡点与遗留事项。" : "可点开下方成员确认中断前的最后进展。",
      };
    }
    if (data.recordingOnly) {
      return { tone: "calm", text: "可查看本轮记录", sub: "成员卡显示本轮最后登记的任务与状态。" };
    }
    if (blocked.length) {
      return {
        tone: "blocked",
        blockedActors: blocked.slice(0, 2),
        text: "登记了阻碍",
        sub: "可打开成员详情查看登记的原因或依赖。",
      };
    }
    if (!members.length) {
      return {
        tone: "calm",
        text: "本轮暂无成员记录",
        sub: "",
      };
    }
    if (active.length) {
      return {
        tone: "live",
        text: active.length + " 位成员登记为进行中",
        sub: waiting.length ? "另有 " + waiting.length + " 位成员登记为等待。" : "",
      };
    }
    if (waiting.length) {
      return {
        tone: "calm",
        text: waiting.length + " 位成员登记为等待",
        sub: "已登记的等待原因显示在成员卡上。",
      };
    }
    if (complete.length === members.length) {
      return {
        tone: "done",
        text: "成员均已登记为完成",
        sub: "点击成员可查看交付记录。",
      };
    }
    return {
      tone: "calm",
      text: "本轮暂无开展中的任务记录",
      sub: "",
    };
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
    hm.flashUntil = now + 2600;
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
  const missionTitle = (activeRun && activeRun.title) || (lead && lead.task ? hmOneLine(lead.task, 42) : "") || "本次团队协作现场";

  const frag = document.createDocumentFragment();
  const sheet = el("section", undefined, "hm-sheet hm-mode-" + hm.mode);
  sheet.setAttribute("aria-label", "团队进展概览");

  // 1. Editorial Masthead
  const masthead = el("header", undefined, "hm-masthead");
  const mastBar = el("div", undefined, "hm-mast-bar");
  const dateline = el("div", undefined, "hm-dateline");
  const liveTag = el("span", undefined, "hm-live-tag");
  const dotCls = isReplay ? "hm-live-dot is-replay" : (data.recordingOnly || app.pinnedRunId ? "hm-live-dot is-calm" : "hm-live-dot is-pulse");
  const label = isReplay ? "回放中" : (data.historical ? "历史轮次" : (data.recordingOnly ? "本轮已结束" : (app.pinnedRunId ? "已固定轮次" : "团队进展")));
  liveTag.append(el("span", undefined, dotCls), el("span", label));
  dateline.append(liveTag);
  if (isReplay) dateline.append(el("span", "成员卡显示最近登记的任务和状态"));

  const switcher = el("div", undefined, "hm-switcher");
  switcher.setAttribute("role", "tablist");
  switcher.setAttribute("aria-label", "切换概览风格");
  for (const [id, label] of [["scene", "团队现场"], ["relay", "交接路线"]]) {
    const btn = el("button", label, "hm-switch-btn");
    btn.type = "button"; btn.setAttribute("role", "tab"); btn.setAttribute("aria-selected", String(hm.mode === id));
    btn.dataset.focusKey = "hm-mode:" + id;
    btn.addEventListener("click", () => { if (hm.mode !== id) { hm.mode = id; renderStage(); } });
    switcher.append(btn);
  }
  mastBar.append(dateline, switcher);
  masthead.append(mastBar, el("h2", missionTitle, "hm-title"));
  sheet.append(masthead);

  // Shared: Latest Change + Controlled Replay
  function hmPulseStrip() {
    const pulse = el("div", undefined, "hm-pulse" + (isReplay ? " is-replay" : "") + (isFresh ? " hm-just-changed" : ""));
    const top = el("div", undefined, "hm-pulse-top");
    const meta = el("div", undefined, "hm-pulse-meta");
    const end = isReplay ? hm.replayEnd : events.length;
    const winStart = Math.max(0, end - HM_WINDOW);
    const winCount = end - winStart;

    if (isReplay) {
      const stepNo = hm.replayIndex - winStart + 1;
      meta.append(
        el("span", "回放", "hm-replay-mark"),
        el("span", "第 " + stepNo + " 步，共 " + winCount + " 步", "hm-kicker")
      );
    } else {
      meta.append(el("span", "最近一次变化", "hm-kicker"));
    }
    if (activeEv) {
      const timestamp = showingReceipt ? activeEv.acknowledgedAt : activeEv.time;
      const timestampNode = el(timestamp ? "time" : "span", hmClock(timestamp), "hm-time");
      if (timestamp) timestampNode.dateTime = timestamp;
      meta.append(timestampNode);
    }

    const ctrls = el("div", undefined, "hm-replay-bar");
    if (isReplay || end > 1) {
      if (!isReplay) {
        const startBtn = el("button", "回看最近几步", "hm-ctrl-btn");
        startBtn.type = "button";
        startBtn.dataset.focusKey = "hm-replay-start";
        startBtn.addEventListener("click", () => {
          hm.replayEnd = end;
          hm.replayIndex = end - 2;
          renderStage();
        });
        ctrls.append(startBtn);
      } else {
        const dots = el("div", undefined, "hm-steps");
        for (let i = winStart; i < end; i++) {
          const d = el("button", undefined, "hm-step-dot");
          d.type = "button";
          d.title = "回看第 " + (i - winStart + 1) + " 步（" + hmClock(events[i].time) + "）";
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

        const liveBtn = el("button", "回到最近动态", "hm-ctrl-btn is-primary");
        liveBtn.type = "button";
        liveBtn.dataset.focusKey = "hm-replay-live";
        liveBtn.addEventListener("click", () => { hm.replayIndex = null; renderStage(); });

        ctrls.append(dots, prevBtn, nextBtn, liveBtn);
      }
    }
    top.append(meta, ctrls);
    const body = el("p", undefined, "hm-pulse-text");
    body.append(hmEventNodes(activeEv, "hm-pulse", showingReceipt));
    pulse.append(top, body);
    return pulse;
  }

  // Shared: Clickable Member Card
  function hmMemberCard(member, compact, focusPrefix) {
    const st = hmStatus(member);
    const sel = app.selectedMember === member.name;
    const hit = isFresh && hm.flashActors.has(member.name);
    const spot = isReplay && spotActors.has(member.name);
    const flags = (sel ? " is-selected" : "") + (hit ? " hm-just-changed" : "") + (spot ? " hm-is-replayed" : "");

    if (compact) {
      const btn = el("button", undefined, "hm-card hm-done-item" + flags);
      btn.type = "button"; btn.dataset.focusKey = (focusPrefix || "hm-m:") + member.name; btn.setAttribute("aria-pressed", String(sel));
      const head = el("div", undefined, "hm-member-head");
      const id = el("span", undefined, "hm-person-id");
      id.append(hmMark(st.state, hmIsLead(member)), el("span", hmName(member), "hm-person-name"));
      head.append(id, el("span", st.text, "hm-state-word st-" + st.state));
      btn.append(head, el("p", hmTask(member), "hm-task-line"));
      btn.addEventListener("click", () => selectMember(member.name, true));
      return btn;
    }

    const card = el("article", undefined, "hm-card hm-member" + flags);
    const hitBtn = el("button", undefined, "hm-member-hit");
    hitBtn.type = "button"; hitBtn.dataset.focusKey = (focusPrefix || "hm-m:") + member.name; hitBtn.setAttribute("aria-pressed", String(sel));
    const head = el("div", undefined, "hm-member-head");
    const id = el("span", undefined, "hm-person-id");
    id.append(hmMark(st.state, hmIsLead(member)));
    const nm = el("span");
    nm.append(el("span", hmName(member), "hm-person-name"));
    const role = memberRole(member);
    if (role) nm.append(el("span", role, "hm-person-role"));
    id.append(nm);
    head.append(id, el("span", st.text, "hm-state-word st-" + st.state));
    hitBtn.append(head, el("p", hmTask(member), "hm-task-line"));
    hitBtn.addEventListener("click", () => selectMember(member.name, true));
    card.append(hitBtn);

    const wait = hmWaitInfo(member);
    if (wait) {
      const wLine = el("div", undefined, "hm-wait-line" + (wait.blocked ? " is-blocked" : ""));
      wLine.append(el("span", wait.text));
      if (wait.peer) wLine.append(hmActorBtn(wait.peer, "hm-wait-" + member.name + "-" + wait.peer));
      card.append(wLine);
    }
    return card;
  }

  // DESIGN 1: 团队现场 (Warm Editorial Dispatch)
  if (hm.mode === "scene") {
    const hero = el("div", undefined, "hm-hero");
    const v = hmPrimaryVerdict(lead);
    const box = el("div", undefined, "hm-action-box tone-" + v.tone);
    const headP = el("p", undefined, "hm-action-headline");
    if (v.blockedActors) {
      v.blockedActors.forEach((m, idx) => {
        if (idx) headP.append(el("span", "、"));
        headP.append(hmActorBtn(m.name, "hm-blk-" + m.name));
      });
      headP.append(el("span", v.text));
    } else {
      headP.textContent = v.text;
    }
    box.append(headP);
    if (v.sub) box.append(el("p", v.sub, "hm-action-sub"));
    hero.append(box);

    if (lead) {
      const lst = hmStatus(lead);
      const lFlags = (app.selectedMember === lead.name ? " is-selected" : "") + (isFresh && hm.flashActors.has(lead.name) ? " hm-just-changed" : "") + (isReplay && spotActors.has(lead.name) ? " hm-is-replayed" : "");
      const leadBtn = el("button", undefined, "hm-card hm-lead" + lFlags);
      leadBtn.type = "button"; leadBtn.dataset.focusKey = "hm-lead:" + lead.name;
      leadBtn.setAttribute("aria-pressed", String(app.selectedMember === lead.name));
      const top = el("div", undefined, "hm-member-head");
      const id = el("span", undefined, "hm-person-id");
      id.append(hmMark(lst.state, true), el("span", hmName(lead), "hm-person-name"));
      top.append(id, el("span", lst.text, "hm-state-word st-" + lst.state));
      leadBtn.append(el("span", "领队统筹", "hm-kicker"), top, el("p", hmTask(lead), "hm-task-line"));
      leadBtn.addEventListener("click", () => selectMember(lead.name, true));
      hero.append(leadBtn);
    } else {
      const noLead = el("div", undefined, "hm-card hm-lead");
      noLead.append(el("span", "领队统筹", "hm-kicker"), el("p", "本轮暂无领队记录。", "hm-task-line"));
      hero.append(noLead);
    }
    sheet.append(hero, hmPulseStrip());

    const peers = members.filter(m => !lead || m.name !== lead.name);
    const activePeers = peers.filter(m => m.state !== "complete");
    const donePeers = peers.filter(m => m.state === "complete");

    const sec = el("div", undefined, "hm-sec");
    const sHead = el("div", undefined, "hm-sec-head");
    sHead.append(el("h3", data.recordingOnly ? "成员的最后记录" : "成员的任务与依赖"), el("span", "点任意成员看详细记录", "hm-sec-note"));
    sec.append(sHead);
    if (!peers.length) sec.append(el("p", lead ? "本轮仅有领队记录。" : "本轮暂无成员记录。", "hm-empty-note"));
    else if (!activePeers.length) sec.append(el("p", "其他成员均已登记为完成。", "hm-empty-note"));
    else {
      const grid = el("div", undefined, "hm-roster");
      for (const m of activePeers) grid.append(hmMemberCard(m, false, "hm-m:"));
      sec.append(grid);
    }
    sheet.append(sec);

    if (donePeers.length) {
      const dSec = el("div", undefined, "hm-sec");
      const dHead = el("div", undefined, "hm-sec-head");
      dHead.append(el("h3", "已登记完成"));
      const list = el("div", undefined, "hm-done-list");
      for (const m of donePeers) list.append(hmMemberCard(m, true, "hm-d:"));
      dSec.append(dHead, list);
      sheet.append(dSec);
    }
  } else {
    // DESIGN 2: 交接路线 (Architectural Baton-Pass Relay)
    const legs = scopeEvents.filter(ev => ev.kind === "handoff" && ev.directed && ev.senderName !== ev.toName);

    const linked = new Set();
    for (const leg of legs) { linked.add(leg.senderName); linked.add(leg.toName); }

    const lastLeg = legs.length ? legs[legs.length - 1] : null;
    sheet.append(hmPulseStrip());
    if (lastLeg) {
      const summary = el("p", "最近一次交接：" + hmName(lastLeg.senderName) + " 交给 "
        + hmName(lastLeg.toName), "hm-relay-summary");
      const ack = hmHandoffAck(lastLeg);
      if (ack) summary.append("，" + (ack === "已接手" ? hmName(lastLeg.toName) + ack : ack));
      sheet.append(summary);
    }

    const tSec = el("div", undefined, "hm-sec");
    const tHead = el("div", undefined, "hm-sec-head");
    const visibleLegs = legs.slice(-12);
    tHead.append(
      el("h3", "交接路线")
    );
    if (legs.length > 12) tHead.append(el("span", "展示最近 12 次交接", "hm-sec-note"));
    tSec.append(tHead);

    if (!visibleLegs.length) {
      tSec.append(el("p", isReplay ? "回看到这一步时还没有交接记录。" : "本轮暂无成员间的交接记录。", "hm-empty-note"));
    } else {
      const ol = el("ol", undefined, "hm-relay-track");
      const base = legs.length - visibleLegs.length;
      visibleLegs.forEach((leg, i) => {
        const fromM = membersMap.get(leg.senderName);
        const toM = membersMap.get(leg.toName);
        const hit = isFresh && leg.id === hm.flashEventId;
        const spot = isReplay && leg.id === activeEv?.id;
        const li = el("li", undefined, "hm-card hm-leg" + (hit ? " hm-just-changed" : "") + (spot ? " hm-is-replayed" : ""));
        li.append(el("span", String(base + i + 1).padStart(2, "0"), "hm-leg-num"));

        function hmStation(m, key) {
          const st = hmStatus(m);
          const sel = app.selectedMember === m.name;
          const btn = el("button", undefined, "hm-card hm-station" + (sel ? " is-selected" : ""));
          btn.type = "button"; btn.dataset.focusKey = key; btn.setAttribute("aria-pressed", String(sel));
          const top = el("div", undefined, "hm-member-head");
          const id = el("span", undefined, "hm-person-id");
          id.append(hmMark(st.state, hmIsLead(m)), el("span", hmName(m), "hm-person-name"));
          top.append(id, el("span", st.text, "hm-state-word st-" + st.state));
          btn.append(top, el("p", hmTask(m), "hm-task-line"));
          btn.addEventListener("click", () => selectMember(m.name, true));
          return btn;
        }

        const bridge = el("div", undefined, "hm-bridge");
        bridge.append(el("span", "交给", "hm-bridge-verb"));
        const rail = hmSvg("svg", { class: "hm-bridge-rail", viewBox: "0 0 120 16", fill: "none", "aria-hidden": "true" });
        const ack = hmHandoffAck(leg);
        const stroke = ack === "待确认" ? "var(--hm-ochre)" : "var(--hm-accent)";
        rail.append(
          hmSvg("circle", { cx: 6, cy: 8, r: 3, fill: stroke }),
          hmSvg("line", { x1: 10, y1: 8, x2: 108, y2: 8, stroke: stroke, "stroke-width": 1.6 }),
          hmSvg("path", { d: "M104 3.5L113 8L104 12.5", stroke: stroke, "stroke-width": 1.7, "stroke-linecap": "round", "stroke-linejoin": "round" })
        );
        bridge.append(rail);
        const ackText = [ack, hmClock(leg.time)].filter(Boolean).join(" · ");
        const ackCls = "hm-bridge-ack" + (ack === "已接手" ? " is-ack" : (ack ? " is-wait" : ""));
        bridge.append(el("span", ackText, ackCls));

        li.append(
          hmStation(fromM, "hm-relay-f-" + leg.id),
          bridge,
          hmStation(toM, "hm-relay-t-" + leg.id)
        );
        ol.append(li);
      });
      tSec.append(ol);
    }
    sheet.append(tSec);

    const rest = members.filter(m => !linked.has(m.name));
    if (rest.length) {
      const rSec = el("div", undefined, "hm-sec");
      const rHead = el("div", undefined, "hm-sec-head");
      rHead.append(el("h3", linked.size ? "其他成员" : "成员的任务与依赖"), el("span", "点任意成员看详细记录", "hm-sec-note"));
      const grid = el("div", undefined, "hm-roster");
      for (const m of rest) grid.append(hmMemberCard(m, false, "hm-u:"));
      rSec.append(rHead, grid);
      sheet.append(rSec);
    }
  }

  frag.append(sheet);
  return frag;
}
"""


__all__ = ("SCRIPT", "STYLE")
