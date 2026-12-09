"""Orca-inspired minimal white-surface stylesheet for the Portable Agent Swarm console."""

STYLE = """
:root {
  color-scheme: light;
  --bg: #ffffff;
  --bg-dot: transparent;
  --surface: #ffffff;
  --surface-subtle: #ffffff;
  --surface-tint: #f5f5f5;
  --border: #e5e5e5;
  --border-strong: #d4d4d4;
  --ink: #0a0a0a;
  --ink-secondary: #404040;
  --ink-muted: #696969;
  --accent: #171717;
  --accent-hover: #262626;
  --accent-soft: #eaeaea;
  --accent-border: #d4d4d4;
  --active: #2563eb;
  --active-bg: #ffffff;
  --active-bd: #e5e5e5;
  --waiting: #ca8a04;
  --waiting-bg: #ffffff;
  --waiting-bd: #e5e5e5;
  --complete: #15803d;
  --complete-bg: #ffffff;
  --complete-bd: #e5e5e5;
  --blocked: #dc2626;
  --blocked-bg: #ffffff;
  --blocked-bd: #fecaca;
  --unknown: #737373;
  --unknown-bg: #ffffff;
  --unknown-bd: #e5e5e5;
  --shadow-sm: none;
  --shadow-md: 0 2px 12px rgba(10, 10, 10, 0.045);
  --radius-sm: 8px;
  --radius-md: 10px;
  --radius-lg: 12px;
}

html, body { background-color: #ffffff; background-image: none; color: var(--ink); }

button:focus-visible, select:focus-visible, summary:focus-visible, [tabindex]:focus-visible {
  outline: 2px solid #171717;
  outline-offset: 2px;
}

/* Shared White Surfaces */
.topbar, .panel, .inspector, .banner, .view-tabs, .count-btn, .ledger-item,
.detail-field, .peer-row, .inspector-events, .connection-pill, .filter-pill,
.btn-subtle, .inspector-close, .run-chip-btn, .metric-card, .suggestion-item,
.omission-item, .event-item, .event-item.is-directed, .members-table tbody tr {
  background: #ffffff;
  box-shadow: none;
}

.topbar, .panel, .inspector, .banner, .view-tabs, .count-btn, .ledger-item,
.connection-pill, .filter-pill, .inspector-close, .run-chip-btn, .metric-card,
.suggestion-item {
  border-color: var(--border);
}

.inspector { box-shadow: var(--shadow-md); }
.panel-head, .inspector-head, .members-table thead th, .mini-table thead th, .graph-note {
  background: #ffffff;
  border-bottom-color: #ececec;
}
.detail-field, .peer-row, .inspector-events { border-color: #ececec; }
.event-item, .members-table tbody tr, .mini-table th, .mini-table td { border-top-color: #efefef; }

/* Top Bar & Black Short Actions */
.brand-mark { background: #171717; color: #ffffff; border-radius: 8px; box-shadow: none; }
#run-select { background-color: #ffffff; border-color: var(--border-strong); color: var(--ink); }
#run-select:hover { border-color: #171717; }
.btn-ghost { background: #171717; border-color: #171717; color: #ffffff; }
.btn-ghost:hover { background: #262626; border-color: #262626; }
.btn-subtle { border-color: var(--border-strong); color: var(--ink); }
.btn-subtle:hover, .inspector-close:hover, .run-chip-btn:hover { background: #f5f5f5; border-color: #a3a3a3; color: var(--ink); }

.connection-pill { color: var(--ink-secondary); }
.connection-pill::before, .connection-pill[data-mode="pinned"]::before, .connection-pill[data-error]::before { box-shadow: none; }
.connection-pill[data-error], .banner[data-tone="error"] { background: #ffffff; border-color: #fca5a5; color: var(--blocked); }
.banner[data-tone="history"], .omission-item { background: #ffffff; border-color: #fde047; color: #854d0e; }
.omission-title { color: #854d0e; }

/* View Switcher & Gray Selection */
.view-tabs { border-radius: 10px; }
.view-tab { color: var(--ink-muted); border-color: transparent; border-radius: 7px; font-weight: 500; }
.view-tab:hover, .filter-pill:hover, .actor-link:hover { background: #f5f5f5; color: var(--ink); }
.view-tab[aria-selected="true"] { background: #eaeaea; border-color: transparent; color: var(--ink); font-weight: 600; }
.tab-badge { background: #f5f5f5; color: var(--ink-muted); }
.view-tab[aria-selected="true"] .tab-badge { background: #dcdcdc; color: var(--ink); }
.filter-pill[aria-pressed="true"] { background: #eaeaea; border-color: var(--border-strong); color: var(--ink); font-weight: 600; }
.count-btn { border: 1px solid var(--border); border-radius: 8px; }
.count-btn:hover { background: #fafafa; border-color: var(--border-strong); }
.count-btn[aria-pressed="true"], .run-chip-btn[aria-current="true"] {
  background: #eaeaea;
  border-color: #171717;
  color: var(--ink);
  box-shadow: none;
}

/* Status & Semantic Chips (color strictly on concrete status) */
.status-pill, .outcome-pill, .meta-chip, .kind-badge, .kind-badge.handoff, .kind-badge.mode {
  background: #ffffff;
  border-color: var(--border);
  color: var(--ink-secondary);
}
.status-pill.active::before { background: var(--active); }
.status-pill.waiting::before { background: var(--waiting); }
.status-pill.complete::before { background: var(--complete); }
.status-pill.blocked { border-color: #fecaca; color: var(--blocked); }
.status-pill.blocked::before { background: var(--blocked); }
.status-pill.unknown::before { background: var(--unknown); }
.outcome-pill.running { color: var(--active); }
.outcome-pill.completed { color: var(--complete); }
.outcome-pill.failed { border-color: #fecaca; color: var(--blocked); }
.outcome-pill.interrupted { border-color: #fde68a; color: var(--waiting); }
.meta-chip.warn { border-color: #fde68a; color: var(--waiting); }
.meta-chip.danger { border-color: #fecaca; color: var(--blocked); }
.meta-chip.good, .kind-badge.ready, .kind-badge.check { border-color: #bbf7d0; color: var(--complete); }

/* Members & Messages */
.actor-link { color: var(--ink); }
.actor-link.is-selected { background: #eaeaea; color: var(--ink); box-shadow: inset 0 0 0 1px var(--border-strong); }
.members-table tbody tr:hover { background: #fafafa; }
.members-table tbody tr.is-selected { background: #eaeaea; }
.members-table tbody tr.is-selected .row-select-btn .member-name { color: var(--ink); }
.work-primary { font-size: 15px; line-height: 1.5; color: var(--ink); }
.time-text { font-size: 11.5px; color: var(--ink-muted); }

/* Graph View */
.graph-canvas-wrap { background: #ffffff; border-bottom: 1px solid #ececec; }
.graph-edge-path { stroke: #b5b5b5; stroke-width: 1.5; }
.graph-edge.is-related .graph-edge-path { stroke: #171717; stroke-width: 2.1; }
.graph-edge-pill { fill: #ffffff; stroke: #e5e5e5; }
.graph-edge.is-related .graph-edge-pill { fill: #eaeaea; stroke: #a3a3a3; }
.graph-edge-label { fill: #525252; }
.graph-edge.is-related .graph-edge-label { fill: #0a0a0a; }
.graph-arrow-default { fill: #a3a3a3; }
.graph-arrow-active { fill: #171717; }
.graph-node-bg { fill: #ffffff; stroke: #e5e5e5; stroke-width: 1.2; }
.graph-node:hover .graph-node-bg { fill: #fafafa; stroke: #a3a3a3; }
.graph-node.is-selected .graph-node-bg { fill: #eaeaea; stroke: #171717; stroke-width: 1.8; }
.graph-node:focus-visible .graph-node-bg { stroke: #171717; stroke-width: 2.2; }
.graph-node-bar.active { fill: var(--active); }
.graph-node-bar.waiting { fill: var(--waiting); }
.graph-node-bar.complete { fill: var(--complete); }
.graph-node-bar.blocked { fill: var(--blocked); }
.graph-node-bar.unknown { fill: #a3a3a3; }
.graph-node-name, .graph-node.is-selected .graph-node-name { fill: #0a0a0a; }
.graph-node-sub { fill: #696969; }
.graph-node-task, .graph-node-io { fill: #404040; }

/* Improvements, Review & Inspector Diagnostics */
.improvement-item { border-bottom-color: #ececec; }
.improvement-detail dt { color: var(--ink); }
.improvement-detail dd, .inspector-diagnostics summary { color: var(--ink-secondary); }
.suggestion-index { background: #f5f5f5; border-color: var(--border); color: var(--ink); }

@media (max-width: 34rem) {
  .count-btn { border-top-width: 2px; }
  .count-btn[data-state="active"] { border-top-color: var(--active); }
  .count-btn[data-state="waiting"] { border-top-color: var(--waiting); }
  .count-btn[data-state="complete"] { border-top-color: var(--complete); }
  .count-btn[data-state="blocked"] { border-top-color: var(--blocked); }
  .count-btn[data-state="unknown"] { border-top-color: var(--unknown); }
}
"""


__all__ = ("STYLE",)
