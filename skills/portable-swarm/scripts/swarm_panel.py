"""Pure-frontend HTML/CSS/JS assets for the read-only Portable Agent Swarm console."""

from swarm_orca import STYLE as ORCA_STYLE
from swarm_overview import SCRIPT as OVERVIEW_SCRIPT, STYLE as OVERVIEW_STYLE

STYLE = """
:root {
  color-scheme: light;
  --bg: #f3f5f8;
  --bg-dot: #d6dee8;
  --surface: #ffffff;
  --surface-subtle: #f8fafc;
  --surface-tint: #eff3f8;
  --border: #dce3ec;
  --border-strong: #c4d0df;
  --ink: #0f172a;
  --ink-secondary: #334155;
  --ink-muted: #64748b;
  --accent: #1d4ed8;
  --accent-hover: #1e40af;
  --accent-soft: #eff6ff;
  --accent-border: #bfdbfe;
  --active: #1d4ed8;
  --active-bg: #eff6ff;
  --active-bd: #bfdbfe;
  --waiting: #b45309;
  --waiting-bg: #fffbeb;
  --waiting-bd: #fde68a;
  --complete: #047857;
  --complete-bg: #ecfdf5;
  --complete-bd: #a7f3d0;
  --blocked: #b91c1c;
  --blocked-bg: #fef2f2;
  --blocked-bd: #fecaca;
  --unknown: #475569;
  --unknown-bg: #f1f5f9;
  --unknown-bd: #cbd5e1;
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
  --shadow-md: 0 6px 20px rgba(15, 23, 42, 0.06), 0 1px 3px rgba(15, 23, 42, 0.04);
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --font-sans: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei UI", "Noto Sans CJK SC",
    -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  --font-mono: "SF Mono", ui-monospace, Menlo, Monaco, Consolas, monospace;
}

*, *::before, *::after {
  box-sizing: border-box;
}

html, body {
  margin: 0;
  padding: 0;
  max-width: 100%;
  overflow-x: clip;
  background-color: var(--bg);
  background-image:
    linear-gradient(180deg, rgba(255, 255, 255, 0.86) 0%, rgba(243, 245, 248, 0.94) 16rem, rgba(243, 245, 248, 0.98) 100%),
    radial-gradient(var(--bg-dot) 1px, transparent 1px);
  background-size: 100% 100%, 24px 24px;
  color: var(--ink);
  font: 14px/1.5 var(--font-sans);
  -webkit-font-smoothing: antialiased;
}

h1, h2, h3, h4, p, ul, ol, dl, dd, dt {
  margin: 0;
}

button, select {
  font: inherit;
  color: inherit;
}

button {
  cursor: pointer;
}

button:focus-visible, select:focus-visible, summary:focus-visible, [tabindex]:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

[hidden] {
  display: none !important;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
  border: 0;
}

.app-shell {
  max-width: 92rem;
  margin: 0 auto;
  padding: clamp(0.75rem, 2vw, 1.5rem);
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 0.9rem;
}

/* Top Bar */
.topbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem 1.25rem;
  padding: 0.85rem 1.1rem;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  min-width: 0;
}

.brand-group {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-width: 0;
  flex: 1 1 16rem;
}

.brand-mark {
  width: 2.25rem;
  height: 2.25rem;
  flex: 0 0 auto;
  border-radius: 10px;
  background: linear-gradient(145deg, #1d4ed8 0%, #1e3a8a 100%);
  color: #ffffff;
  display: grid;
  place-items: center;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.25), 0 2px 6px rgba(29, 78, 216, 0.25);
}

.brand-mark svg {
  width: 1.25rem;
  height: 1.25rem;
  display: block;
}

.brand-text {
  min-width: 0;
  display: grid;
  gap: 0.15rem;
}

.brand-title-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.45rem 0.6rem;
}

.brand-title-row h1 {
  font-size: clamp(1.1rem, 2.2vw, 1.32rem);
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.2;
}

.run-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.4rem;
  font-size: 0.82rem;
  color: var(--ink-muted);
  min-width: 0;
}

.run-title-text {
  color: var(--ink-secondary);
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 28rem;
}

.topbar-controls {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.55rem 0.75rem;
  min-width: 0;
}

.run-picker {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  min-width: 0;
  max-width: 100%;
}

.run-picker label {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--ink-muted);
  white-space: nowrap;
}

#run-select {
  appearance: none;
  background-color: var(--surface-subtle);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  padding: 0.4rem 2rem 0.4rem 0.65rem;
  font-size: 0.84rem;
  font-weight: 500;
  color: var(--ink);
  max-width: min(21rem, 62vw);
  min-width: 10rem;
  text-overflow: ellipsis;
  background-image:
    linear-gradient(45deg, transparent 50%, var(--ink-muted) 50%),
    linear-gradient(135deg, var(--ink-muted) 50%, transparent 50%);
  background-position:
    calc(100% - 13px) 52%,
    calc(100% - 8px) 52%;
  background-size: 5px 5px, 5px 5px;
  background-repeat: no-repeat;
}

#run-select:hover {
  border-color: var(--accent);
}

.btn-ghost {
  padding: 0.38rem 0.7rem;
  border-radius: var(--radius-sm);
  border: 1px solid var(--accent-border);
  background: var(--accent-soft);
  color: var(--accent);
  font-size: 0.8rem;
  font-weight: 600;
  white-space: nowrap;
  transition: background-color 140ms ease, border-color 140ms ease;
}

.btn-ghost:hover {
  background: #dbeafe;
  border-color: var(--accent);
}

.btn-subtle {
  padding: 0.34rem 0.68rem;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink-secondary);
  font-size: 0.8rem;
  font-weight: 500;
  white-space: nowrap;
  transition: background-color 140ms ease, border-color 140ms ease;
}

.btn-subtle:hover {
  background: var(--surface-tint);
  border-color: var(--border-strong);
}

.connection-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.36rem 0.72rem;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface-subtle);
  color: var(--ink-secondary);
  font-size: 0.8rem;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
  max-width: 100%;
}

.connection-pill::before {
  content: "";
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  flex: 0 0 auto;
  background: var(--complete);
  box-shadow: 0 0 0 3px rgba(4, 120, 87, 0.16);
}

.connection-pill[data-mode="pinned"]::before {
  background: var(--waiting);
  box-shadow: 0 0 0 3px rgba(180, 83, 9, 0.16);
}

.connection-pill[data-error] {
  border-color: var(--blocked-bd);
  background: var(--blocked-bg);
  color: var(--blocked);
  font-weight: 600;
}

.connection-pill[data-error]::before {
  background: var(--blocked);
  box-shadow: 0 0 0 3px rgba(185, 28, 28, 0.2);
}

/* Banners */
.banner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem 1rem;
  padding: 0.65rem 1rem;
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  background: var(--surface);
  font-size: 0.86rem;
}

.banner[data-tone="error"] {
  border-color: var(--blocked-bd);
  background: var(--blocked-bg);
  color: var(--blocked);
}

.banner[data-tone="history"] {
  border-color: var(--waiting-bd);
  background: var(--waiting-bg);
  color: #92400e;
}

.banner-text {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0.35rem 0.65rem;
  min-width: 0;
}

.banner-text strong {
  font-weight: 700;
}

/* Control Strip: View Tabs + Status Counts */
.control-strip {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.7rem 1rem;
}

.view-tabs {
  display: inline-grid;
  grid-auto-flow: column;
  gap: 0.25rem;
  padding: 0.25rem;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
}

.view-tab {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.4rem;
  padding: 0.45rem 0.85rem;
  border: 1px solid transparent;
  border-radius: 9px;
  background: transparent;
  color: var(--ink-secondary);
  font-size: 0.88rem;
  font-weight: 600;
  white-space: nowrap;
}

.view-tab:hover {
  background: var(--surface-tint);
  color: var(--ink);
}

.view-tab[aria-selected="true"] {
  background: var(--accent-soft);
  border-color: var(--accent-border);
  color: var(--accent);
}

.counts-bar {
  list-style: none;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(5, minmax(0, auto));
  gap: 0.42rem;
}

.count-btn {
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.55rem;
  min-width: 5.5rem;
  padding: 0.42rem 0.68rem;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface);
  box-shadow: var(--shadow-sm);
  transition: border-color 140ms ease, background-color 140ms ease, transform 120ms ease;
}

.count-btn:hover {
  border-color: var(--border-strong);
  background: var(--surface-subtle);
}

.count-btn .status {
  white-space: normal;
}

.count-btn[aria-pressed="true"] {
  border-color: var(--accent);
  background: var(--accent-soft);
  box-shadow: 0 0 0 1px var(--accent);
}

/* Semantic Status & Outcome Pills */
.status {
  display: inline-flex;
  align-items: center;
  gap: 0.36rem;
  font-size: 0.8rem;
  font-weight: 600;
  white-space: nowrap;
  color: var(--ink-secondary);
}

.status::before {
  content: "";
  width: 0.46rem;
  height: 0.46rem;
  border-radius: 50%;
  flex: 0 0 auto;
  background: var(--unknown);
}

.status.active::before { background: var(--active); }
.status.waiting::before { background: var(--waiting); }
.status.complete::before { background: var(--complete); }
.status.blocked::before { background: var(--blocked); }
.status.unknown::before { background: var(--unknown); }

.status-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.16rem 0.52rem;
  border-radius: 999px;
  border: 1px solid var(--unknown-bd);
  background: var(--unknown-bg);
  color: var(--unknown);
  font-size: 0.76rem;
  font-weight: 600;
  white-space: nowrap;
}

.status-pill::before {
  content: "";
  width: 0.42rem;
  height: 0.42rem;
  border-radius: 50%;
  background: currentColor;
}

.status-pill.active {
  border-color: var(--active-bd);
  background: var(--active-bg);
  color: var(--active);
}

.status-pill.waiting {
  border-color: var(--waiting-bd);
  background: var(--waiting-bg);
  color: var(--waiting);
}

.status-pill.complete {
  border-color: var(--complete-bd);
  background: var(--complete-bg);
  color: var(--complete);
}

.status-pill.blocked {
  border-color: var(--blocked-bd);
  background: var(--blocked-bg);
  color: var(--blocked);
}

.outcome-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  padding: 0.14rem 0.54rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
  border: 1px solid var(--border);
  background: var(--surface-tint);
  color: var(--ink-secondary);
  white-space: nowrap;
}

.outcome-pill.running {
  border-color: var(--active-bd);
  background: var(--active-bg);
  color: var(--active);
}

.outcome-pill.completed {
  border-color: var(--complete-bd);
  background: var(--complete-bg);
  color: var(--complete);
}

.outcome-pill.failed {
  border-color: var(--blocked-bd);
  background: var(--blocked-bg);
  color: var(--blocked);
}

.outcome-pill.interrupted {
  border-color: var(--waiting-bd);
  background: var(--waiting-bg);
  color: var(--waiting);
}

.meta-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  padding: 0.12rem 0.46rem;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--surface-subtle);
  color: var(--ink-secondary);
  font-size: 0.74rem;
  white-space: nowrap;
}

.meta-chip.mono {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

.meta-chip.warn {
  border-color: var(--waiting-bd);
  background: var(--waiting-bg);
  color: var(--waiting);
}

.meta-chip.danger {
  border-color: var(--blocked-bd);
  background: var(--blocked-bg);
  color: var(--blocked);
}

.meta-chip.good {
  border-color: var(--complete-bd);
  background: var(--complete-bg);
  color: var(--complete);
}

/* Workspace Master-Detail */
.workspace {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 1rem;
  align-items: start;
}

.workspace[data-inspector-open="true"] {
  grid-template-columns: minmax(0, 1fr) 23.5rem;
}

.stage {
  min-width: 0;
  display: grid;
  gap: 1rem;
}

/* Cards & Section Headers */
.panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
  min-width: 0;
}

.panel-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem 0.85rem;
  padding: 0.85rem 1.05rem;
  border-bottom: 1px solid var(--border);
  background: var(--surface-subtle);
}

.panel-head-title {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 0.45rem;
  min-width: 0;
}

.panel-head h2 {
  font-size: 0.96rem;
  font-weight: 700;
  color: var(--ink);
}

.panel-hint {
  font-size: 0.79rem;
  color: var(--ink-muted);
}

.panel-body {
  padding: 0.95rem 1.05rem;
  min-width: 0;
}

/* Filter Pill Row */
.filter-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
}

.filter-pill {
  padding: 0.25rem 0.62rem;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink-secondary);
  font-size: 0.78rem;
  font-weight: 500;
  white-space: nowrap;
}

.filter-pill:hover {
  background: var(--surface-tint);
}

.filter-pill[aria-pressed="true"] {
  border-color: var(--accent-border);
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 600;
}

.member-name {
  font-weight: 700;
  color: var(--ink);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.member-role {
  font-size: 0.77rem;
  color: var(--ink-muted);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* Timeline / Event Feed */
.event-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.event-item {
  display: grid;
  gap: 0.3rem;
  padding: 0.72rem 1.05rem;
  border-top: 1px solid #ebf0f6;
  overflow-wrap: anywhere;
}

.event-item:first-child {
  border-top: 0;
}

.event-item.is-directed {
  background: linear-gradient(90deg, rgba(239, 246, 255, 0.55) 0%, rgba(255, 255, 255, 0) 45%);
}

.event-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.35rem 0.75rem;
}

.event-route {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.32rem;
  min-width: 0;
}

.kind-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.1rem 0.44rem;
  border-radius: 5px;
  font-size: 0.74rem;
  font-weight: 600;
  border: 1px solid var(--border);
  background: var(--surface-tint);
  color: var(--ink-secondary);
}

.kind-badge.handoff {
  border-color: var(--accent-border);
  background: var(--accent-soft);
  color: var(--accent);
}

.kind-badge.ready, .kind-badge.check {
  border-color: var(--complete-bd);
  background: var(--complete-bg);
  color: var(--complete);
}

.actor-link {
  border: 0;
  background: transparent;
  padding: 0.05rem 0.28rem;
  border-radius: 5px;
  font-weight: 600;
  font-size: 0.84rem;
  color: var(--ink);
}

.actor-link:hover {
  background: var(--accent-soft);
  color: var(--accent);
}

.actor-link.is-selected {
  background: var(--accent-soft);
  color: var(--accent);
  box-shadow: inset 0 0 0 1px var(--accent-border);
}

.actor-all {
  font-size: 0.8rem;
  color: var(--ink-muted);
  padding: 0 0.2rem;
}

.route-arrow {
  color: var(--ink-muted);
  font-size: 0.82rem;
}

.event-stamp {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  font-size: 0.76rem;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  color: var(--ink-muted);
  white-space: nowrap;
}

.event-body {
  font-size: 0.88rem;
  color: var(--ink-secondary);
  white-space: pre-wrap;
  line-height: 1.48;
}

.event-body.private-placeholder {
  color: var(--ink-muted);
  font-size: 0.82rem;
  font-style: normal;
  display: inline-flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.4rem;
}

/* Members Table View */
.table-wrap {
  width: 100%;
  overflow-x: auto;
}

.members-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
  table-layout: fixed;
}

.members-table thead th {
  padding: 0.6rem 0.85rem;
  background: var(--surface-subtle);
  border-bottom: 1px solid var(--border);
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--ink-muted);
  white-space: nowrap;
}

.members-table th.col-name { width: 22%; }
.members-table th.col-state { width: 11%; }
.members-table th.col-work { width: 35%; }
.members-table th.col-dep { width: 21%; }
.members-table th.col-time { width: 11%; }

.members-table tbody tr {
  border-top: 1px solid #ebf0f6;
  transition: background-color 120ms ease;
}

.members-table tbody tr:first-child {
  border-top: 0;
}

.members-table tbody tr:hover {
  background: #f6f9ff;
}

.members-table tbody tr.is-selected {
  background: var(--accent-soft);
}

.members-table td {
  padding: 0.65rem 0.85rem;
  vertical-align: top;
  min-width: 0;
  overflow-wrap: anywhere;
}

.row-select-btn {
  display: grid;
  gap: 0.15rem;
  width: 100%;
  border: 0;
  background: none;
  padding: 0;
  text-align: left;
  color: inherit;
}

.row-select-btn .member-name {
  display: flex;
  align-items: center;
  gap: 0.35rem;
}

.row-select-btn .member-name::after {
  content: "›";
  color: var(--ink-muted);
  font-weight: 400;
  margin-left: auto;
}

.members-table tbody tr.is-selected .row-select-btn .member-name {
  color: var(--accent);
}

.work-primary {
  font-size: 0.86rem;
  color: var(--ink);
  line-height: 1.42;
}

.work-public-msg {
  margin-top: 0.26rem;
  font-size: 0.79rem;
  color: var(--ink-muted);
  line-height: 1.38;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.time-text {
  font-size: 0.78rem;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  color: var(--ink-muted);
  white-space: nowrap;
}

/* Graph View */
.graph-canvas-wrap {
  width: 100%;
  overflow-x: auto;
  background:
    radial-gradient(#e2e8f0 1px, transparent 1px),
    var(--surface-subtle);
  background-size: 18px 18px;
  border-bottom: 1px solid var(--border);
  padding: 0.9rem;
}

.graph-svg {
  display: block;
  width: 100%;
  height: auto;
  max-width: 100%;
}

.graph-edge-path {
  fill: none;
  stroke: #8596ab;
  stroke-width: 1.75;
  transition: stroke 140ms ease, stroke-width 140ms ease, opacity 140ms ease;
}

.graph-edge.is-related .graph-edge-path {
  stroke: var(--accent);
  stroke-width: 2.4;
}

.graph-edge.is-dim .graph-edge-path {
  opacity: 0.28;
}

.graph-arrow-default {
  fill: #64748b;
}

.graph-arrow-active {
  fill: #1d4ed8;
}

.graph-node {
  cursor: pointer;
}

.graph-node-bg {
  fill: #ffffff;
  stroke: #cbd5e1;
  stroke-width: 1.25;
  transition: stroke 140ms ease, fill 140ms ease;
}

.graph-node:hover .graph-node-bg {
  stroke: #64748b;
  fill: #f8fafc;
}

.graph-node.is-selected .graph-node-bg {
  fill: #eff6ff;
  stroke: #1d4ed8;
  stroke-width: 2.25;
}

.graph-node:focus-visible .graph-node-bg {
  stroke: #1d4ed8;
  stroke-width: 2.5;
}

.graph-node-bar.active { fill: #1d4ed8; }
.graph-node-bar.waiting { fill: #b45309; }
.graph-node-bar.complete { fill: #047857; }
.graph-node-bar.blocked { fill: #b91c1c; }
.graph-node-bar.unknown { fill: #64748b; }

.graph-node-name {
  fill: #0f172a;
  font-size: 13px;
  font-weight: 700;
  font-family: var(--font-sans);
}

.graph-node.is-selected .graph-node-name {
  fill: #1d4ed8;
}

.graph-node-sub {
  fill: #64748b;
  font-size: 11px;
  font-family: var(--font-sans);
}

.graph-node-task {
  fill: var(--ink-secondary);
  font-size: 11px;
  font-family: var(--font-sans);
}

.graph-note {
  padding: 0.65rem 1.05rem;
  font-size: 0.82rem;
  color: var(--ink-muted);
  background: var(--surface);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.4rem 0.9rem;
}

.graph-lists {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
}

.ledger-list {
  list-style: none;
  padding: 0;
  display: grid;
  gap: 0.55rem;
}

.ledger-item {
  display: grid;
  gap: 0.3rem;
  padding: 0.68rem 0.8rem;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--surface-subtle);
  overflow-wrap: anywhere;
}

.ledger-item-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.35rem 0.6rem;
}

.ledger-item-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem 0.55rem;
  font-size: 0.78rem;
  color: var(--ink-muted);
}

/* Collaboration improvements */
.improvement-list {
  list-style: none;
  padding: 0;
}

.improvement-item {
  display: grid;
  gap: 0.65rem;
  padding: 1rem 0;
  border-bottom: 1px solid var(--border);
  overflow-wrap: anywhere;
}

.improvement-item:first-child { padding-top: 0; }
.improvement-item:last-child {
  padding-bottom: 0;
  border-bottom: 0;
}

.improvement-item h3 {
  color: var(--ink);
  font-size: 0.95rem;
}

.improvement-detail {
  display: grid;
  grid-template-columns: max-content minmax(0, 1fr);
  gap: 0.25rem 0.75rem;
  color: var(--ink-secondary);
}

.improvement-detail dt {
  font-weight: 600;
}

.improvement-detail dd {
  white-space: pre-wrap;
}

/* Inspector Drawer */
.inspector {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  position: sticky;
  top: 1rem;
  max-height: calc(100vh - 2rem);
  overflow-y: auto;
  min-width: 0;
}

.inspector-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.65rem;
  padding: 0.9rem 1rem;
  border-bottom: 1px solid var(--border);
  background: var(--surface-subtle);
  position: sticky;
  top: 0;
  z-index: 2;
}

.inspector-title-block {
  display: grid;
  gap: 0.28rem;
  min-width: 0;
}

.inspector-name-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
}

.inspector-name-row h2 {
  font-size: 1.02rem;
  font-weight: 700;
  overflow-wrap: anywhere;
}

.inspector-close {
  flex: 0 0 auto;
  padding: 0.28rem 0.6rem;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink-secondary);
  font-size: 0.78rem;
  font-weight: 600;
}

.inspector-close:hover {
  background: var(--surface-tint);
  color: var(--ink);
}

.inspector-body {
  padding: 0.95rem 1rem 1.15rem;
  display: grid;
  gap: 1rem;
}

.inspector-section {
  display: grid;
  gap: 0.45rem;
  min-width: 0;
}

.inspector-section h3 {
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--ink-muted);
  letter-spacing: 0.02em;
}

.inspector-diagnostics summary {
  color: var(--ink-secondary);
  font-size: 0.82rem;
  cursor: pointer;
}

.inspector-diagnostics .detail-dl {
  margin-top: 0.45rem;
}

.detail-dl {
  display: grid;
  gap: 0.55rem;
}

.detail-field {
  display: grid;
  gap: 0.14rem;
  padding: 0.55rem 0.7rem;
  border-radius: var(--radius-sm);
  border: 1px solid #e7edf5;
  background: var(--surface-subtle);
}

.detail-field dt {
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--ink-muted);
}

.detail-field dd {
  font-size: 0.85rem;
  color: var(--ink);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  line-height: 1.45;
}

.peer-list {
  list-style: none;
  padding: 0;
  display: grid;
  gap: 0.4rem;
}

.peer-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.35rem 0.5rem;
  padding: 0.48rem 0.65rem;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--surface-subtle);
  font-size: 0.81rem;
}

.inspector-events {
  list-style: none;
  padding: 0;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  overflow: hidden;
}

.inspector-events .event-item {
  padding: 0.58rem 0.72rem;
}

.empty-state {
  padding: 1.5rem 1rem;
  text-align: center;
  color: var(--ink-muted);
  font-size: 0.86rem;
  display: grid;
  gap: 0.3rem;
}

.empty-state strong {
  color: var(--ink-secondary);
  font-size: 0.92rem;
}

/* Responsive Breakpoints */
@media (max-width: 64rem) {
  .workspace[data-inspector-open="true"] {
    grid-template-columns: minmax(0, 1fr);
  }
  .inspector {
    order: -1;
    position: static;
    max-height: none;
  }
  .graph-lists {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 48rem) {
  .members-table thead {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
  }
  .members-table,
  .members-table tbody,
  .members-table tr,
  .members-table td {
    display: block;
    width: 100%;
  }
  .members-table tbody tr {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    grid-template-areas:
      "name state"
      "work work"
      "dep dep"
      ". time";
    gap: 0.35rem 0.6rem;
    padding: 0.78rem 0.85rem;
  }
  .members-table td {
    padding: 0;
  }
  .members-table td.cell-name { grid-area: name; }
  .members-table td.cell-state { grid-area: state; justify-self: end; }
  .members-table td.cell-work { grid-area: work; }
  .members-table td.cell-dep { grid-area: dep; font-size: 0.81rem; color: var(--ink-secondary); }
  .members-table td.cell-dep.is-empty { display: none; }
  .members-table td.cell-dep:not(.is-empty)::before { content: "依赖："; color: var(--ink-muted); font-weight: 600; }
  .members-table td.cell-time { grid-area: time; justify-self: end; }
}

@media (max-width: 34rem) {
  .app-shell {
    padding: 0.6rem;
    gap: 0.7rem;
  }
  .topbar {
    padding: 0.75rem 0.8rem;
    gap: 0.6rem;
  }
  .brand-group {
    flex-basis: 100%;
  }
  .run-title-text {
    max-width: 100%;
    white-space: normal;
  }
  .topbar-controls {
    width: 100%;
    flex-direction: column;
    align-items: stretch;
  }
  .run-picker {
    width: 100%;
    flex-wrap: wrap;
  }
  #run-select {
    flex: 1 1 8rem;
    width: 0;
    min-width: 0;
    max-width: 100%;
  }
  .connection-pill {
    justify-content: flex-start;
    white-space: normal;
    line-height: 1.35;
  }
  .control-strip {
    flex-direction: column;
    align-items: stretch;
    gap: 0.55rem;
    min-width: 0;
  }
  .view-tabs {
    display: grid;
    grid-auto-columns: minmax(max-content, 1fr);
    width: 100%;
  }
  .view-tab {
    flex-direction: column;
    gap: 0.1rem;
    padding: 0.42rem 0.25rem;
    font-size: 0.82rem;
  }
  .counts-bar {
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 0.28rem;
  }
  .count-btn {
    min-width: 0;
    flex-direction: column;
    justify-content: center;
    gap: 0.12rem;
    padding: 0.36rem 0.2rem;
    border-top-width: 2px;
  }
  .count-btn[data-state="active"] { border-top-color: var(--active); }
  .count-btn[data-state="waiting"] { border-top-color: var(--waiting); }
  .count-btn[data-state="complete"] { border-top-color: var(--complete); }
  .count-btn[data-state="blocked"] { border-top-color: var(--blocked); }
  .count-btn[data-state="unknown"] { border-top-color: var(--unknown); }
  .count-btn .status {
    font-size: 0.73rem;
    gap: 0.22rem;
  }
  .count-btn .status::before {
    display: none;
  }
  .panel-head {
    padding: 0.72rem 0.82rem;
  }
  .panel-body {
    padding: 0.75rem 0.82rem;
  }
  .event-item {
    padding: 0.65rem 0.82rem;
  }
  .graph-svg.is-wide {
    min-width: 34rem;
  }
}
""" + OVERVIEW_STYLE + ORCA_STYLE


SCRIPT = r"""
(() => {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";
  const STATE_ORDER = ["active", "waiting", "complete", "blocked", "unknown"];
  const STATE_LABELS = {
    active: "进行中",
    waiting: "等待中",
    complete: "已完成",
    blocked: "遇到阻碍",
    unknown: "暂无状态",
  };
  const RECORDED_STATE_LABELS = {
    active: "最后记录为进行中",
    waiting: "最后记录为等待",
    blocked: "最后记录有阻碍",
  };
  const STATE_PRIORITY = { blocked: 0, active: 1, waiting: 2, unknown: 3, complete: 4 };
  const STATE_ALIASES = {
    active: "active", running: "active", working: "active", "活跃": "active",
    waiting: "waiting", idle: "waiting", "等待": "waiting",
    complete: "complete", completed: "complete", done: "complete", "完成": "complete",
    blocked: "blocked", "阻塞": "blocked",
    unknown: "unknown", "未知": "unknown",
  };
  const KIND_LABELS = {
    member: "成员状态",
    ready: "交付",
    task: "任务",
    assign: "分派",
    message: "消息",
    check: "验收",
    handoff: "交接",
    ack: "确认",
  };
  const OUTCOME_LABELS = {
    completed: { text: "已完成", cls: "completed" },
    complete: { text: "已完成", cls: "completed" },
    done: { text: "已完成", cls: "completed" },
    failed: { text: "已失败", cls: "failed" },
    interrupted: { text: "已中断", cls: "interrupted" },
    running: { text: "进行中", cls: "running" },
    active: { text: "进行中", cls: "running" },
  };
  const timeFormat = new Intl.DateTimeFormat("zh-CN", {
    hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23",
  });
  const dateTimeFormat = new Intl.DateTimeFormat("zh-CN", {
    month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23",
  });

  const urlParams = new URLSearchParams(location.search);
  const authToken = urlParams.get("token") || "";
  const initialRunParam = (urlParams.get("run") || "").trim();

  const app = {
    pinnedRunId: initialRunParam || null,
    activeView: "overview",
    restoreImprovements: false,
    selectedMember: null,
    selectedMemberLabel: null,
    memberTriggerKey: null,
    statusFilter: null,
    eventFilter: "all",
    data: null,
    snapshotPin: null,
    previousPayload: "",
    runsSignature: "",
    lastSuccessAt: null,
    offline: false,
    errorKind: null,
    requestSeq: 0,
    timerId: null,
    controller: null,
  };

  const runMetaNode = document.getElementById("run-meta");
  const runSelectNode = document.getElementById("run-select");
  const followLiveBtn = document.getElementById("follow-live");
  const connectionNode = document.getElementById("connection");
  const bannerNode = document.getElementById("banner");
  const countsNode = document.getElementById("counts");
  const viewTabsNode = document.getElementById("view-tabs");
  const workspaceNode = document.getElementById("workspace");
  const stageNode = document.getElementById("stage");
  const inspectorNode = document.getElementById("inspector");

  const countBtnNodes = new Map();
  const tabNodes = new Map();

  function el(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined && text !== null) node.textContent = String(text);
    if (className) node.className = className;
    return node;
  }

  function svgEl(tag, attrs, text) {
    const node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      for (const [key, value] of Object.entries(attrs)) {
        if (value !== undefined && value !== null) node.setAttribute(key, String(value));
      }
    }
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function normalizeState(value) {
    if (typeof value !== "string") return "unknown";
    const key = value.trim().toLowerCase();
    return Object.hasOwn(STATE_ALIASES, key) ? STATE_ALIASES[key] : "unknown";
  }

  function isBroadcast(recipient) {
    if (typeof recipient !== "string") return false;
    const value = recipient.trim().toLowerCase();
    return value === "@all" || value === "all";
  }

  function normalizeActor(value) {
    if (typeof value !== "string") return null;
    const trimmed = value.trim();
    if (!trimmed || isBroadcast(trimmed)) return null;
    const stripped = trimmed.replace(/^@+/, "");
    return stripped || null;
  }

  function kindLabel(kind) {
    if (typeof kind !== "string" || !kind) return "事件";
    return Object.hasOwn(KIND_LABELS, kind) ? KIND_LABELS[kind] : kind;
  }

  function outcomeMeta(outcome) {
    if (outcome === null || outcome === undefined || outcome === "") {
      return { text: "进行中", cls: "running" };
    }
    const key = String(outcome).trim().toLowerCase();
    if (Object.hasOwn(OUTCOME_LABELS, key)) return OUTCOME_LABELS[key];
    return { text: String(outcome), cls: "running" };
  }

  function runOutcomeMeta(run, historical = false) {
    const outcome = outcomeMeta(run.outcome);
    if (outcome.cls !== "running") return outcome;
    if (run.finished_at_ms !== null) return { text: "已结束", cls: "completed" };
    if (historical) return { text: "历史记录", cls: "running" };
    return outcome;
  }

  function formatClock(value) {
    if (value instanceof Date) {
      return Number.isNaN(value.getTime()) ? "—" : timeFormat.format(value);
    }
    if (typeof value === "number" && Number.isFinite(value)) {
      const date = new Date(value);
      return Number.isNaN(date.getTime()) ? String(value) : timeFormat.format(date);
    }
    if (typeof value === "string" && value.trim()) {
      const date = new Date(value);
      return Number.isNaN(date.getTime()) ? value.trim() : timeFormat.format(date);
    }
    return "—";
  }

  function formatDateTime(msOrIso) {
    if (msOrIso === null || msOrIso === undefined || msOrIso === "") return "—";
    const date = new Date(msOrIso);
    if (Number.isNaN(date.getTime())) return String(msOrIso);
    return dateTimeFormat.format(date);
  }

  function timeNode(value, id) {
    if (!value) return el("span", id ? "#" + id : "—", "time-text");
    const date = new Date(value);
    const valid = !Number.isNaN(date.getTime());
    const node = el(valid ? "time" : "span", valid ? timeFormat.format(date) : String(value), "time-text");
    node.title = valid ? date.toLocaleString("zh-CN") : String(value);
    if (valid) node.dateTime = date.toISOString();
    return node;
  }

  function statusPill(state, customLabel) {
    const canonical = normalizeState(state);
    const label = typeof customLabel === "string" && customLabel.trim()
      ? customLabel.trim()
      : STATE_LABELS[canonical];
    return el("span", label, "status-pill " + canonical);
  }

  function stateFilterLabel(state) {
    if (displayedSnapshot()?.recordingOnly && RECORDED_STATE_LABELS[state]) {
      return RECORDED_STATE_LABELS[state];
    }
    return STATE_LABELS[state];
  }

  function displayText(value) {
    return typeof value === "string" ? value.trim() || null : null;
  }

  function readableName(id) {
    const name = normalizeActor(id) || displayText(id) || "";
    const basename = name.split(/[\\/]/).filter(Boolean).pop() || name;
    const words = basename.replace(/([a-z0-9])([A-Z])/g, "$1 $2").replace(/[_-]+/g, " ").trim();
    return words ? words[0].toUpperCase() + words.slice(1) : name;
  }

  function humanName(id) {
    return app.data?.membersMap.get(id)?.displayName || readableName(id);
  }

  function memberRole(member) {
    const role = member.role;
    if (!role || role === member.displayName) return null;
    const label = /^[\w-]+$/.test(role) ? readableName(role) : role;
    return label === member.displayName ? null : label;
  }

  function dependencyLabel(value) {
    const member = app.data?.membersMap.get(normalizeActor(value));
    return member?.displayName || value;
  }

  function publicBroadcastText(event) {
    if (!event || ["member", "mode", "review"].includes(event.kind)) return null;
    if (!isBroadcast(event.to)) return null;
    return typeof event.text === "string" && event.text.length ? event.text : null;
  }

  function publicMemberMessage(member) {
    const recent = member && member.message;
    return publicBroadcastText(recent)?.trim() ? recent : null;
  }

  function truncateLabel(text, maxUnits) {
    const str = String(text || "");
    let units = 0;
    let out = "";
    for (const ch of str) {
      const w = ch.charCodeAt(0) > 127 ? 1.8 : 1;
      if (units + w > maxUnits) return out + "…";
      out += ch;
      units += w;
    }
    return out;
  }

  function normalizeSnapshot(raw) {
    const src = raw && typeof raw === "object" ? raw : {};
    const rawMembers = Array.isArray(src.members) ? src.members : [];
    const rawEvents = Array.isArray(src.events) ? src.events : [];
    const rawRuns = Array.isArray(src.runs) ? src.runs : [];
    const runId = src.run_id !== undefined && src.run_id !== null ? String(src.run_id) : null;

    const runs = rawRuns
      .filter(r => r && typeof r === "object" && r.run_id !== undefined && r.run_id !== null)
      .map(r => ({
        run_id: String(r.run_id),
        title: displayText(r.title) || "",
        outcome: r.outcome ?? null,
        started_at_ms: typeof r.started_at_ms === "number" ? r.started_at_ms : null,
        finished_at_ms: Number.isFinite(r.finished_at_ms) ? r.finished_at_ms : null,
      }));
    const currentRun = runs.find(r => r.run_id === runId) || null;
    const historical = Boolean(currentRun && currentRun !== runs[0]);
    const recordingOnly = historical || Boolean(currentRun && runOutcomeMeta(currentRun).cls !== "running");
    const findings = currentRun && currentRun.finished_at_ms !== null && Array.isArray(src.findings)
      ? src.findings.map(item => ({
        title: displayText(item?.title),
        evidence: displayText(item?.evidence),
        impact: displayText(item?.impact),
        action: displayText(item?.action),
      })).filter(item => item.title && item.evidence && item.impact && item.action)
      : [];

    const canonicalByFold = new Map();
    const membersMap = new Map();

    function registerMember(name, patch) {
      const clean = normalizeActor(name);
      if (!clean) return null;
      const fold = clean.toLowerCase();
      const canonical = canonicalByFold.get(fold) || clean;
      canonicalByFold.set(fold, canonical);
      let entry = membersMap.get(canonical);
      if (!entry) {
        entry = {
          name: canonical,
          displayName: readableName(canonical),
          isCoordinator: false,
          state: "unknown",
          stateLabel: null,
          stateSource: null,
          role: null,
          task: null,
          dependency: null,
          updated: null,
          updateId: null,
          message: null,
          model: null,
          reasoningEffort: null,
          source: null,
        };
        membersMap.set(canonical, entry);
      }
      if (patch) Object.assign(entry, patch);
      return entry;
    }

    function eventActor(value) {
      const name = normalizeActor(value);
      if (!name) return null;
      return canonicalByFold.get(name.toLowerCase()) || registerMember(name).name;
    }

    for (const item of rawMembers) {
      if (!item || typeof item !== "object") continue;
      const name = normalizeActor(item.name);
      if (!name) continue;
      const explicitName = displayText(item.displayName);
      const role = displayText(item.role);
      const state = normalizeState(item.state);
      const isCoordinator = item.isCoordinator === true;
      const shownName = explicitName && explicitName !== name
        ? explicitName
        : (isCoordinator ? "协调者" : (role && /\p{Script=Han}/u.test(role) ? role : readableName(name)));
      registerMember(item.name, {
        displayName: shownName,
        isCoordinator,
        state,
        stateLabel: (recordingOnly ? RECORDED_STATE_LABELS[state] : null)
          || displayText(item.stateLabel) || STATE_LABELS[state],
        stateSource: displayText(item.stateSource),
        role,
        task: typeof item.task === "string" && item.task.trim() ? item.task.trim() : null,
        dependency: typeof item.dependency === "string" && item.dependency.trim() ? item.dependency.trim() : null,
        updated: typeof item.updated === "string" && item.updated.trim() ? item.updated.trim() : null,
        updateId: typeof item.updateId === "number" ? item.updateId : null,
        message: publicMemberMessage(item),
        model: typeof item.model === "string" && item.model.trim() ? item.model.trim() : null,
        reasoningEffort: typeof item.reasoningEffort === "string" && item.reasoningEffort.trim()
          ? item.reasoningEffort.trim() : null,
        source: typeof item.source === "string" && item.source.trim() ? item.source.trim() : null,
      });
    }

    const events = [];
    const edgeMap = new Map();

    for (const item of rawEvents) {
      if (!item || typeof item !== "object") continue;
      const kind = displayText(item.kind) || "event";
      if (kind === "mode" || kind === "review") continue;
      const broadcast = isBroadcast(item.to);
      const senderCanonical = eventActor(item.sender);
      const toCanonical = eventActor(item.to);
      const memberActor = broadcast && kind === "member" ? eventActor(item.member) : null;
      const directed = Boolean(!broadcast && senderCanonical && toCanonical);
      const normalized = {
        id: item.id,
        sender: typeof item.sender === "string" ? item.sender : "",
        to: typeof item.to === "string" ? item.to : "",
        senderName: senderCanonical,
        toName: toCanonical,
        kind,
        time: typeof item.time === "string" && item.time.trim() ? item.time.trim() : null,
        member: memberActor,
        displayName: memberActor ? displayText(item.displayName) : null,
        state: memberActor ? normalizeState(item.state) : null,
        broadcast,
        directed,
        publicText: publicBroadcastText(item),
        acknowledged: typeof item.acknowledged === "boolean" ? item.acknowledged : Boolean(item.acknowledged_by),
        acknowledgedBy: normalizeActor(item.acknowledged_by),
        acknowledgedAt: displayText(item.acknowledgedAt),
      };
      events.push(normalized);

      if (directed && senderCanonical !== toCanonical) {
        const key = senderCanonical + "\0" + toCanonical;
        let edge = edgeMap.get(key);
        if (!edge) {
          edge = {
            from: senderCanonical,
            to: toCanonical,
            count: 0,
            kinds: new Map(),
            lastEvent: null,
          };
          edgeMap.set(key, edge);
        }
        edge.count += 1;
        edge.kinds.set(normalized.kind, (edge.kinds.get(normalized.kind) || 0) + 1);
        edge.lastEvent = normalized;
      }
    }

    const members = Array.from(membersMap.values()).sort((a, b) => {
      if (a.isCoordinator !== b.isCoordinator) return a.isCoordinator ? -1 : 1;
      const p = STATE_PRIORITY[a.state] - STATE_PRIORITY[b.state];
      if (p !== 0) return p;
      return a.displayName.localeCompare(b.displayName, "zh-CN");
    });

    const edges = Array.from(edgeMap.values()).sort((a, b) => {
      if (b.count !== a.count) return b.count - a.count;
      return (b.lastEvent?.id || 0) - (a.lastEvent?.id || 0);
    });

    return { members, membersMap, events, edges, runs, runId, findings, currentRun, historical, recordingOnly };
  }

  function memberLastTime(member) {
    const recent = publicMemberMessage(member);
    if (recent && typeof recent.id === "number" && recent.id > (member.updateId || 0)) {
      return { time: recent.time, id: recent.id };
    }
    return { time: member.updated, id: member.updateId };
  }

  function initStaticControls() {
    for (const state of STATE_ORDER) {
      const li = el("li");
      const btn = el("button", undefined, "count-btn");
      btn.type = "button";
      btn.dataset.state = state;
      btn.setAttribute("aria-pressed", "false");
      btn.title = "点击按「" + STATE_LABELS[state] + "」筛选成员";
      const label = el("span", STATE_LABELS[state], "status " + state);
      btn.append(label);
      btn.addEventListener("click", () => {
        app.statusFilter = app.statusFilter === state ? null : state;
        syncCountFilterButtons();
        renderStage();
      });
      li.append(btn);
      countsNode.append(li);
      countBtnNodes.set(state, btn);
    }

    const tabs = [
      { id: "overview", label: "概览" },
      { id: "members", label: "成员" },
      { id: "messages", label: "消息" },
      { id: "graph", label: "协作图" },
      { id: "improvements", label: "协作改进" },
    ];
    for (const tab of tabs) {
      const btn = el("button", tab.label, "view-tab");
      btn.type = "button";
      btn.setAttribute("role", "tab");
      btn.setAttribute("aria-controls", "stage");
      btn.id = "tab-" + tab.id;
      btn.dataset.view = tab.id;
      btn.setAttribute("aria-selected", String(tab.id === app.activeView));
      btn.tabIndex = tab.id === app.activeView ? 0 : -1;
      btn.hidden = tab.id === "improvements";
      btn.addEventListener("click", () => switchView(tab.id));
      btn.addEventListener("keydown", event => {
        const ids = [...tabNodes.keys()].filter(id => !tabNodes.get(id).hidden);
        const idx = ids.indexOf(tab.id);
        let next = -1;
        if (event.key === "ArrowRight") next = (idx + 1) % ids.length;
        else if (event.key === "ArrowLeft") next = (idx - 1 + ids.length) % ids.length;
        else if (event.key === "Home") next = 0;
        else if (event.key === "End") next = ids.length - 1;
        if (next >= 0) {
          event.preventDefault();
          switchView(ids[next]);
          tabNodes.get(ids[next])?.focus();
        }
      });
      viewTabsNode.append(btn);
      tabNodes.set(tab.id, btn);
    }

    runSelectNode.addEventListener("change", () => {
      const chosen = runSelectNode.value;
      selectRun(chosen ? chosen : null);
    });

    followLiveBtn.addEventListener("click", () => {
      selectRun(null);
      runSelectNode.focus({ preventScroll: true });
    });

    document.addEventListener("keydown", event => {
      if (event.key === "Escape" && app.selectedMember) {
        selectMember(null);
      }
    });
  }

  function syncCountFilterButtons() {
    for (const [state, btn] of countBtnNodes) {
      btn.setAttribute("aria-pressed", String(app.statusFilter === state));
    }
  }

  function switchView(viewId) {
    const tab = tabNodes.get(viewId);
    if (!tab || tab.hidden) return;
    app.restoreImprovements = false;
    if (app.activeView === viewId) return;
    app.activeView = viewId;
    updateViewTabs();
    updateStatusFilters();
    updateRunMeta();
    renderStage();
  }

  function updateViewTabs() {
    const improvements = tabNodes.get("improvements");
    const data = displayedSnapshot();
    const available = Boolean(data?.findings.length);
    const loseView = !available && app.activeView === "improvements";
    const focus = document.activeElement;
    const restoreFocus = loseView && (focus === improvements || stageNode.contains(focus));
    improvements.hidden = !available;
    if (loseView) app.activeView = "overview";
    if (app.restoreImprovements && available) app.activeView = "improvements";
    if (data || app.errorKind) app.restoreImprovements = false;
    for (const [id, btn] of tabNodes) {
      const selected = id === app.activeView;
      btn.setAttribute("aria-selected", String(selected));
      btn.tabIndex = selected ? 0 : -1;
    }
    if (restoreFocus) tabNodes.get("overview").focus({ preventScroll: true });
  }

  function displayedSnapshot() {
    return app.snapshotPin === app.pinnedRunId && app.errorKind !== "unknown_run" ? app.data : null;
  }

  function selectRun(runId) {
    const normalized = runId !== null && runId !== undefined && String(runId).trim()
      ? String(runId).trim()
      : null;
    if (app.pinnedRunId === normalized && app.errorKind !== "unknown_run") return;
    // Restore the selected view if the new round also has improvements to show.
    if (app.activeView === "improvements") app.restoreImprovements = true;
    app.pinnedRunId = normalized;
    app.previousPayload = "";
    app.errorKind = null;
    app.offline = false;
    syncRunSelectValue();
    renderAll();
    fetchSnapshot(true);
  }

  function selectMember(name, fromUserClick) {
    if (!name) {
      const trigger = app.memberTriggerKey;
      app.selectedMember = null;
      app.selectedMemberLabel = null;
      app.memberTriggerKey = null;
      renderWorkspace();
      if (!focusByKey(stageNode, trigger)) tabNodes.get(app.activeView)?.focus();
      return;
    }
    const entry = displayedSnapshot()?.membersMap.get(name);
    app.selectedMember = name;
    app.selectedMemberLabel = entry?.displayName || readableName(name);
    const trigger = captureFocusKey(stageNode);
    if (trigger) app.memberTriggerKey = trigger;
    renderWorkspace();
    if (fromUserClick && window.matchMedia("(max-width: 64rem)").matches && !inspectorNode.hidden) {
      inspectorNode.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  function captureFocusKey(container) {
    const active = document.activeElement;
    if (!active || !container.contains(active)) return null;
    return active.dataset && active.dataset.focusKey ? active.dataset.focusKey : null;
  }

  function focusByKey(container, focusKey) {
    if (!focusKey) return false;
    const candidates = container.querySelectorAll("[data-focus-key]");
    for (const candidate of candidates) {
      if (candidate.dataset.focusKey === focusKey) {
        candidate.focus({ preventScroll: true });
        return true;
      }
    }
    return false;
  }

  function syncRunSelectValue() {
    const target = app.pinnedRunId || "";
    const hasOption = Array.from(runSelectNode.options).some(opt => opt.value === target);
    if (!hasOption && target) {
      const fallback = el("option", "轮次 #" + target);
      fallback.value = target;
      runSelectNode.append(fallback);
    }
    runSelectNode.value = target;
    followLiveBtn.hidden = app.pinnedRunId === null;
  }

  function updateRunSelector() {
    const data = app.data;
    const runs = data ? data.runs : [];
    const sig = runs.map(r => r.run_id + "|" + r.title + "|" + (r.outcome ?? "") + "|" + r.finished_at_ms).join("\n")
      + "::" + (app.pinnedRunId || "");
    if (sig === app.runsSignature) {
      followLiveBtn.hidden = app.pinnedRunId === null;
      return;
    }
    app.runsSignature = sig;
    const frag = document.createDocumentFragment();
    const liveOpt = el("option", runs.length ? "跟随最新轮次" : "查看当前任务板");
    liveOpt.value = "";
    frag.append(liveOpt);

    const seenTitles = new Set();
    const duplicateTitles = new Set();
    for (const run of runs) {
      if (seenTitles.has(run.title)) duplicateTitles.add(run.title);
      seenTitles.add(run.title);
    }

    let pinnedSeen = app.pinnedRunId === null;
    for (const run of runs) {
      if (run.run_id === app.pinnedRunId) pinnedSeen = true;
      const meta = runOutcomeMeta(run, run !== runs[0]);
      const title = run.title || "轮次 " + run.run_id;
      const suffix = run.title && duplicateTitles.has(run.title) ? " #" + run.run_id : "";
      const label = title + suffix + "（" + meta.text + "）";
      const opt = el("option", label);
      opt.value = run.run_id;
      frag.append(opt);
    }
    if (!pinnedSeen && app.pinnedRunId) {
      const opt = el("option", "#" + app.pinnedRunId + "（已指定轮次）");
      opt.value = app.pinnedRunId;
      frag.append(opt);
    }
    runSelectNode.replaceChildren(frag);
    runSelectNode.value = app.pinnedRunId || "";
    followLiveBtn.hidden = app.pinnedRunId === null;
  }

  function updateRunMeta() {
    const data = displayedSnapshot();
    runMetaNode.hidden = app.activeView === "overview";
    const frag = document.createDocumentFragment();
    if (!data) {
      if (!app.errorKind) frag.append(el("span", "正在读取任务板…"));
      runMetaNode.replaceChildren(frag);
      return;
    }
    const activeRun = data.currentRun;
    if (activeRun) {
      const title = activeRun.title || "轮次 " + activeRun.run_id;
      const titleSpan = el("span", title, "run-title-text");
      titleSpan.title = title;
      frag.append(titleSpan);
      const om = runOutcomeMeta(activeRun, data.historical);
      frag.append(el("span", om.text, "outcome-pill " + om.cls));
    } else if (data.runId) {
      frag.append(el("span", "轮次 #" + data.runId, "meta-chip mono"));
    } else {
      frag.append(el("span", "任务板"));
    }
    runMetaNode.replaceChildren(frag);
  }

  function updateChromeStatus() {
    const data = displayedSnapshot();
    const lastText = data && app.lastSuccessAt ? formatClock(app.lastSuccessAt) : null;
    let connectionLabel;
    if (app.offline) {
      connectionNode.setAttribute("data-error", "");
      connectionNode.removeAttribute("data-mode");
      connectionLabel = lastText
        ? "连接中断，正在重试 · 上次更新 " + lastText
        : "连接中断，正在重试 · 尚未收到数据";
    } else if (app.errorKind === "unknown_run") {
      connectionNode.setAttribute("data-error", "");
      connectionNode.removeAttribute("data-mode");
      connectionLabel = "未找到指定轮次";
    } else {
      connectionNode.removeAttribute("data-error");
      if (app.pinnedRunId !== null) {
        connectionNode.setAttribute("data-mode", "pinned");
        connectionLabel = data ? (data.historical ? "历史轮次" : "所选轮次") : "正在读取所选轮次…";
      } else {
        connectionNode.removeAttribute("data-mode");
        connectionLabel = data ? (data.recordingOnly ? "轮次记录" : "实时更新") : "读取任务板…";
      }
    }
    if (connectionNode.textContent !== connectionLabel) connectionNode.textContent = connectionLabel;

    // Banner handling (offline / unknown run / pinned historical run)
    if (app.offline) {
      bannerNode.hidden = false;
      bannerNode.dataset.tone = "error";
      const textWrap = el("div", undefined, "banner-text");
      textWrap.append(
        el("strong", "与本地任务板服务的连接暂时中断"),
        el("span", lastText
          ? "正在重连。上次更新于 " + lastText + "。"
          : "正在重连。")
      );
      const retryBtn = el("button", "立即重试", "btn-subtle");
      retryBtn.type = "button";
      retryBtn.addEventListener("click", () => fetchSnapshot(true));
      bannerNode.replaceChildren(textWrap, retryBtn);
    } else if (app.errorKind === "unknown_run") {
      bannerNode.hidden = false;
      bannerNode.dataset.tone = "error";
      const textWrap = el("div", undefined, "banner-text");
      textWrap.append(
        el("strong", "轮次 #" + app.pinnedRunId + " 不存在或不可用"),
        el("span", "可切换回最新轮次。")
      );
      const backBtn = el("button", "回到当前轮次", "btn-ghost");
      backBtn.type = "button";
      backBtn.addEventListener("click", () => selectRun(null));
      bannerNode.replaceChildren(textWrap, backBtn);
    } else {
      bannerNode.hidden = true;
      bannerNode.replaceChildren();
    }
  }

  function updateStatusFilters() {
    const data = displayedSnapshot();
    countsNode.hidden = app.activeView !== "members" || !data;
    for (const [state, button] of countBtnNodes) {
      const label = stateFilterLabel(state);
      button.firstElementChild.textContent = label;
      button.title = "筛选状态为「" + label + "」的成员";
    }
  }

  function createActorButton(name, focusPrefix) {
    const label = humanName(name);
    const btn = el("button", label, "actor-link");
    btn.type = "button";
    if (app.selectedMember === name) btn.classList.add("is-selected");
    if (focusPrefix) btn.dataset.focusKey = focusPrefix + ":" + name;
    btn.addEventListener("click", event => {
      event.stopPropagation();
      selectMember(name, true);
    });
    return btn;
  }

  function renderEventItem(event, focusPrefix) {
    const li = el("li", undefined, "event-item" + (event.directed ? " is-directed" : ""));
    const meta = el("div", undefined, "event-meta");
    const route = el("div", undefined, "event-route");

    const badgeCls = ["handoff", "ready", "check"].includes(event.kind)
      ? "kind-badge " + event.kind
      : "kind-badge";
    route.append(el("span", kindLabel(event.kind), badgeCls));

    if (event.senderName) {
      route.append(createActorButton(event.senderName, focusPrefix ? focusPrefix + "-s-" + event.id : null));
    } else if (event.sender) {
      route.append(el("span", humanName(event.sender), "actor-all"));
    }

    route.append(el("span", "→", "route-arrow"));

    if (event.broadcast) {
      route.append(el("span", "全员公开", "actor-all"));
    } else if (event.toName) {
      route.append(createActorButton(event.toName, focusPrefix ? focusPrefix + "-t-" + event.id : null));
    } else if (event.to) {
      route.append(el("span", humanName(event.to), "actor-all"));
    }

    const stamp = el("div", undefined, "event-stamp");
    if (event.time) stamp.append(timeNode(event.time, event.id));
    else if (event.id !== undefined && event.id !== null) stamp.append(timeNode(null, event.id));
    meta.append(route, stamp);
    li.append(meta);

    if (event.kind === "member" && event.member) {
      const stateText = STATE_LABELS[normalizeState(event.state)];
      const who = event.displayName && event.displayName !== event.member
        ? event.displayName
        : humanName(event.member);
      const body = el("p", who + " · 状态更新为「" + stateText + "」", "event-body");
      li.append(body);
    } else if (event.publicText) {
      li.append(el("p", event.publicText, "event-body"));
    } else if (!event.broadcast && event.kind !== "member") {
      const placeholder = el("p", undefined, "event-body private-placeholder");
      const label = event.kind === "handoff" ? "定向交接（私信正文已隐藏）" : "定向消息（私信正文已隐藏）";
      placeholder.append(el("span", label));
      if (event.kind === "handoff" && event.acknowledged) {
        placeholder.append(el("span", "已确认接手", "meta-chip good"));
      }
      li.append(placeholder);
    }
    return li;
  }

  function filteredMembers() {
    const members = app.data ? app.data.members : [];
    if (!app.statusFilter) return members;
    return members.filter(m => m.state === app.statusFilter && m.stateSource !== "run");
  }

  function renderMessagesView() {
    const data = app.data;
    const evPanel = el("section", undefined, "panel");
    evPanel.setAttribute("aria-labelledby", "messages-heading");
    const eHead = el("div", undefined, "panel-head");
    const eTitle = el("h2", "消息与状态记录");
    eTitle.id = "messages-heading";

    const filterGroup = el("div", undefined, "filter-pills");
    filterGroup.setAttribute("role", "group");
    filterGroup.setAttribute("aria-label", "事件类型筛选");
    const eventFilters = [
      { id: "all", label: "全部" },
      { id: "directed", label: "定向消息" },
      { id: "broadcast", label: "公开消息" },
      { id: "member", label: "状态变更" },
    ];
    for (const f of eventFilters) {
      const btn = el("button", f.label, "filter-pill");
      btn.type = "button";
      btn.dataset.focusKey = "event-filter:" + f.id;
      btn.setAttribute("aria-pressed", String(app.eventFilter === f.id));
      btn.addEventListener("click", () => {
        app.eventFilter = f.id;
        renderStage();
      });
      filterGroup.append(btn);
    }
    eHead.append(eTitle, filterGroup);
    evPanel.append(eHead);

    const visibleEvents = data.events.slice().reverse().filter(ev => {
      if (app.eventFilter === "directed") return ev.directed;
      if (app.eventFilter === "broadcast") return ev.broadcast && ev.kind !== "member";
      if (app.eventFilter === "member") return ev.kind === "member";
      return true;
    });

    if (!visibleEvents.length) {
      const empty = el("div", undefined, "empty-state");
      empty.append(
        el("strong", data.events.length ? "当前筛选条件下暂无记录" : "本轮暂无记录")
      );
      evPanel.append(empty);
    } else {
      const ol = el("ol", undefined, "event-list");
      for (const ev of visibleEvents) {
        ol.append(renderEventItem(ev, "message"));
      }
      evPanel.append(ol);
    }
    return evPanel;
  }

  function renderMembersView() {
    const data = app.data;
    const panel = el("section", undefined, "panel");
    panel.setAttribute("aria-labelledby", "members-heading");

    const head = el("div", undefined, "panel-head");
    const heading = el("h2", "成员与任务");
    heading.id = "members-heading";
    const list = filteredMembers();
    head.append(heading);
    if (app.statusFilter) {
      const clearBtn = el("button", "显示全部状态", "btn-subtle");
      clearBtn.type = "button";
      clearBtn.dataset.focusKey = "members-clear-filter";
      clearBtn.addEventListener("click", () => {
        app.statusFilter = null;
        syncCountFilterButtons();
        renderStage();
      });
      head.append(clearBtn);
    }
    panel.append(head);

    if (!list.length) {
      const empty = el("div", undefined, "empty-state");
      empty.append(el("strong", data.members.length ? "当前筛选状态下暂无成员" : "暂无成员"));
      panel.append(empty);
      return panel;
    }

    const wrap = el("div", undefined, "table-wrap");
    const table = el("table", undefined, "members-table");
    table.setAttribute("aria-label", "成员状态列表");

    const thead = el("thead");
    const headRow = el("tr");
    const cols = [
      ["成员 / 角色", "col-name"],
      ["状态", "col-state"],
      ["任务 / 最近公开消息", "col-work"],
      ["依赖 / 下一步", "col-dep"],
      ["最近更新", "col-time"],
    ];
    for (const [label, cls] of cols) {
      const th = el("th", label, cls);
      th.scope = "col";
      headRow.append(th);
    }
    thead.append(headRow);
    table.append(thead);

    const tbody = el("tbody");
    for (const member of list) {
      const tr = el("tr");
      if (app.selectedMember === member.name) tr.classList.add("is-selected");

      // Name cell with keyboard focusable button
      const nameTd = el("td", undefined, "cell-name");
      const btn = el("button", undefined, "row-select-btn");
      btn.type = "button";
      btn.dataset.focusKey = "member:" + member.name;
      btn.setAttribute("aria-pressed", String(app.selectedMember === member.name));
      const shownName = member.displayName;
      const nameSpan = el("span", shownName, "member-name");
      nameSpan.title = shownName;
      btn.append(nameSpan);
      const roleMeta = memberRole(member);
      if (roleMeta) {
        const roleEl = el("span", roleMeta, "member-role");
        roleEl.title = roleMeta;
        btn.append(roleEl);
      }
      btn.addEventListener("click", () => selectMember(member.name, true));
      nameTd.append(btn);

      // State cell
      const stateTd = el("td", undefined, "cell-state");
      stateTd.append(statusPill(member.state, member.stateLabel));

      // Work + public message cell
      const workTd = el("td", undefined, "cell-work");
      workTd.append(el("p", member.task || "—", "work-primary"));
      const recent = publicMemberMessage(member);
      if (recent) {
        workTd.append(el("p", "公开：" + recent.text, "work-public-msg"));
      }

      // Dependency cell
      const depTd = el("td", undefined, member.dependency ? "cell-dep" : "cell-dep is-empty");
      depTd.append(el("span", dependencyLabel(member.dependency) || "—"));

      // Time cell
      const timeTd = el("td", undefined, "cell-time");
      const last = memberLastTime(member);
      timeTd.append(timeNode(last.time, last.id));

      tr.append(nameTd, stateTd, workTd, depTd, timeTd);
      tr.addEventListener("click", event => {
        if (!btn.contains(event.target) && !window.getSelection()?.toString()) {
          selectMember(member.name, true);
        }
      });
      tbody.append(tr);
    }
    table.append(tbody);
    wrap.append(table);
    panel.append(wrap);
    return panel;
  }

  function computeGraphLayout(members, edges) {
    const NODE_W = 186;
    const NODE_H = 69;
    const COL_GAP = 82;
    const ROW_GAP = 26;
    const PAD_X = 28;
    const PAD_Y = 28;

    const names = members.map(m => m.name);
    const adj = new Map(names.map(n => [n, []]));
    const inDeg = new Map(names.map(n => [n, 0]));
    const outDeg = new Map(names.map(n => [n, 0]));
    const connected = new Set();

    for (const edge of edges) {
      if (!adj.has(edge.from) || !adj.has(edge.to)) continue;
      adj.get(edge.from).push(edge.to);
      outDeg.set(edge.from, (outDeg.get(edge.from) || 0) + 1);
      inDeg.set(edge.to, (inDeg.get(edge.to) || 0) + 1);
      connected.add(edge.from);
      connected.add(edge.to);
    }

    const positions = new Map();
    if (!edges.length) {
      const cols = Math.max(1, Math.min(3, members.length));
      members.forEach((member, idx) => {
        const col = idx % cols;
        const row = Math.floor(idx / cols);
        positions.set(member.name, {
          x: PAD_X + col * (NODE_W + 36),
          y: PAD_Y + row * (NODE_H + ROW_GAP),
          w: NODE_W,
          h: NODE_H,
        });
      });
      const rows = Math.max(1, Math.ceil(members.length / cols));
      return {
        width: PAD_X * 2 + cols * NODE_W + Math.max(0, cols - 1) * 36,
        height: PAD_Y * 2 + rows * NODE_H + Math.max(0, rows - 1) * ROW_GAP,
        positions,
      };
    }

    // Layered BFS from roots (real directed edges only; cycles broken deterministically)
    const layer = new Map();
    const connectedList = names.filter(n => connected.has(n));
    const isolatedList = names.filter(n => !connected.has(n));

    let roots = connectedList.filter(n => (inDeg.get(n) || 0) === 0);
    if (!roots.length && connectedList.length) {
      const sorted = connectedList.slice().sort((a, b) => {
        const leadA = app.data.membersMap.get(a)?.isCoordinator;
        const leadB = app.data.membersMap.get(b)?.isCoordinator;
        if (leadA !== leadB) return leadA ? -1 : 1;
        const diff = (outDeg.get(b) || 0) - (outDeg.get(a) || 0);
        return diff !== 0 ? diff : a.localeCompare(b, "zh-CN");
      });
      roots = [sorted[0]];
    }

    const queue = [];
    for (const r of roots) {
      layer.set(r, 0);
      queue.push(r);
    }
    while (queue.length) {
      const cur = queue.shift();
      const curLayer = layer.get(cur);
      for (const next of adj.get(cur) || []) {
        if (!layer.has(next)) {
          layer.set(next, curLayer + 1);
          queue.push(next);
        }
      }
    }
    for (const n of connectedList) {
      if (!layer.has(n)) layer.set(n, 1);
    }

    const columns = new Map();
    for (const n of connectedList) {
      const c = layer.get(n);
      if (!columns.has(c)) columns.set(c, []);
      columns.get(c).push(n);
    }
    const sortedCols = Array.from(columns.keys()).sort((a, b) => a - b);
    let maxRows = 1;
    for (const c of sortedCols) {
      columns.get(c).sort((a, b) => a.localeCompare(b, "zh-CN"));
      maxRows = Math.max(maxRows, columns.get(c).length);
    }

    const mainHeight = maxRows * NODE_H + Math.max(0, maxRows - 1) * ROW_GAP;
    sortedCols.forEach((colKey, colIdx) => {
      const items = columns.get(colKey);
      const colHeight = items.length * NODE_H + Math.max(0, items.length - 1) * ROW_GAP;
      const startY = PAD_Y + Math.round((mainHeight - colHeight) / 2);
      items.forEach((name, rowIdx) => {
        positions.set(name, {
          x: PAD_X + colIdx * (NODE_W + COL_GAP),
          y: startY + rowIdx * (NODE_H + ROW_GAP),
          w: NODE_W,
          h: NODE_H,
        });
      });
    });

    const connectedWidth = PAD_X * 2 + sortedCols.length * NODE_W + Math.max(0, sortedCols.length - 1) * COL_GAP;
    let totalWidth = connectedWidth;
    let totalHeight = PAD_Y * 2 + mainHeight;

    if (isolatedList.length) {
      const isoCols = Math.max(1, Math.min(Math.max(sortedCols.length, 3), isolatedList.length));
      const isoStartY = totalHeight + 18;
      isolatedList.forEach((name, idx) => {
        const col = idx % isoCols;
        const row = Math.floor(idx / isoCols);
        positions.set(name, {
          x: PAD_X + col * (NODE_W + 32),
          y: isoStartY + row * (NODE_H + ROW_GAP),
          w: NODE_W,
          h: NODE_H,
        });
      });
      const isoRows = Math.ceil(isolatedList.length / isoCols);
      const isoWidth = PAD_X * 2 + isoCols * NODE_W + Math.max(0, isoCols - 1) * 32;
      totalWidth = Math.max(totalWidth, isoWidth);
      totalHeight = isoStartY + isoRows * NODE_H + Math.max(0, isoRows - 1) * ROW_GAP + PAD_Y;
    }

    return { width: totalWidth, height: totalHeight, positions };
  }

  function edgeKindSummary(kindsMap) {
    const entries = Array.from(kindsMap.entries()).sort((a, b) => b[1] - a[1]);
    if (!entries.length) return "";
    const [topKind] = entries[0];
    if (entries.length === 1) return kindLabel(topKind);
    return kindLabel(topKind) + "等";
  }

  function renderGraphView() {
    const data = app.data;
    const frag = document.createDocumentFragment();

    // 1. SVG Topology Panel
    const graphPanel = el("section", undefined, "panel");
    graphPanel.setAttribute("aria-labelledby", "graph-heading");
    const gHead = el("div", undefined, "panel-head");
    const gTitle = el("h2", "成员协作图");
    gTitle.id = "graph-heading";
    gHead.append(gTitle);
    graphPanel.append(gHead);

    if (!data.members.length) {
      const empty = el("div", undefined, "empty-state");
      empty.append(el("strong", "暂无成员与关系记录"));
      graphPanel.append(empty);
    } else {
      const layout = computeGraphLayout(data.members, data.edges);
      const canvasWrap = el("div", undefined, "graph-canvas-wrap");
      const svg = svgEl("svg", {
        class: layout.width > 560 ? "graph-svg is-wide" : "graph-svg",
        viewBox: "0 0 " + layout.width + " " + layout.height,
        role: "group",
        "aria-label": "蜂群成员定向交接关系图",
      });

      const defs = svgEl("defs");
      function addMarker(id, cls) {
        const marker = svgEl("marker", {
          id,
          viewBox: "0 0 10 10",
          refX: "8.5",
          refY: "5",
          markerWidth: "7",
          markerHeight: "7",
          orient: "auto-start-reverse",
        });
        marker.append(svgEl("path", { d: "M 0 1.2 L 9 5 L 0 8.8 z", class: cls }));
        defs.append(marker);
      }
      addMarker("arrow-default", "graph-arrow-default");
      addMarker("arrow-active", "graph-arrow-active");
      svg.append(defs);

      // Quick bidirectional lookup
      const edgeLookup = new Set(data.edges.map(e => e.from + "\0" + e.to));

      const edgesLayer = svgEl("g");
      for (const edge of data.edges) {
        const fromBox = layout.positions.get(edge.from);
        const toBox = layout.positions.get(edge.to);
        if (!fromBox || !toBox) continue;

        const isBidirectional = edgeLookup.has(edge.to + "\0" + edge.from);
        const related = app.selectedMember && (edge.from === app.selectedMember || edge.to === app.selectedMember);
        const dimmed = Boolean(app.selectedMember && !related);

        const gEdge = svgEl("g", {
          class: "graph-edge" + (related ? " is-related" : "") + (dimmed ? " is-dim" : ""),
        });

        // Compute anchor points & clean curved path
        const fromCx = fromBox.x + fromBox.w / 2;
        const fromCy = fromBox.y + fromBox.h / 2;
        const toCx = toBox.x + toBox.w / 2;
        const toCy = toBox.y + toBox.h / 2;
        const dx = toCx - fromCx;
        const dy = toCy - fromCy;

        let x1, y1, x2, y2, cx, cy;
        const offsetSign = isBidirectional ? (edge.from < edge.to ? -1 : 1) : 0;

        if (Math.abs(dx) >= Math.abs(dy) * 0.7) {
          const right = dx >= 0;
          x1 = right ? fromBox.x + fromBox.w : fromBox.x;
          y1 = fromCy + offsetSign * 11;
          x2 = right ? toBox.x - 2 : toBox.x + toBox.w + 2;
          y2 = toCy + offsetSign * 11;
          const midX = (x1 + x2) / 2;
          const arc = isBidirectional ? offsetSign * 26 : (Math.abs(dy) < 8 ? 0 : Math.sign(dy) * 10);
          cx = midX;
          cy = (y1 + y2) / 2 + arc;
        } else {
          const down = dy >= 0;
          x1 = fromCx + offsetSign * 18;
          y1 = down ? fromBox.y + fromBox.h : fromBox.y;
          x2 = toCx + offsetSign * 18;
          y2 = down ? toBox.y - 2 : toBox.y + toBox.h + 2;
          cx = (x1 + x2) / 2 + (isBidirectional ? offsetSign * 30 : 18);
          cy = (y1 + y2) / 2;
        }

        const pathD = "M " + x1.toFixed(1) + " " + y1.toFixed(1)
          + " Q " + cx.toFixed(1) + " " + cy.toFixed(1) + " "
          + x2.toFixed(1) + " " + y2.toFixed(1);

        gEdge.append(svgEl("path", {
          d: pathD,
          class: "graph-edge-path",
          "marker-end": related ? "url(#arrow-active)" : "url(#arrow-default)",
        }));
        const kindNames = [...edge.kinds.keys()].map(kindLabel).join("、");
        gEdge.prepend(svgEl("title", undefined,
          humanName(edge.from) + " → " + humanName(edge.to) + " · " + kindNames));
        edgesLayer.append(gEdge);
      }
      svg.append(edgesLayer);

      const nodesLayer = svgEl("g");
      for (const member of data.members) {
        const box = layout.positions.get(member.name);
        if (!box) continue;
        const selected = app.selectedMember === member.name;
        const shownName = member.displayName;
        const stateText = member.stateLabel || STATE_LABELS[member.state];
        const role = memberRole(member);
        const gNode = svgEl("g", {
          class: "graph-node" + (selected ? " is-selected" : ""),
          tabindex: "0",
          role: "button",
          "aria-pressed": String(selected),
          "aria-label": shownName + "，" + stateText
            + (role ? "，" + role : "") + (member.task ? "，" + member.task : ""),
          "data-focus-key": "graph-node:" + member.name,
        });
        gNode.append(svgEl("title", undefined, shownName
          + " (" + stateText + ")"
          + (member.task ? "\n" + member.task : "")));
        gNode.append(svgEl("rect", {
          x: box.x, y: box.y, width: box.w, height: box.h, rx: 10, class: "graph-node-bg",
        }));
        gNode.append(svgEl("rect", {
          x: box.x + 1, y: box.y + 8, width: 4, height: box.h - 16, rx: 2,
          class: "graph-node-bar " + member.state,
        }));
        gNode.append(svgEl("text", {
          x: box.x + 14, y: box.y + 24, class: "graph-node-name",
        }, truncateLabel(shownName, 16)));

        const subText = [stateText, role].filter(Boolean).join(" · ");
        gNode.append(svgEl("text", {
          x: box.x + 14, y: box.y + 42, class: "graph-node-sub",
        }, truncateLabel(subText, 19)));
        if (member.task) {
          const task = member.task.replace(/\s+/g, " ");
          gNode.append(svgEl("text", {
            x: box.x + 14, y: box.y + 58, class: "graph-node-task",
          }, truncateLabel(task, 24)));
        }

        gNode.addEventListener("click", () => selectMember(member.name, true));
        gNode.addEventListener("keydown", event => {
          if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            selectMember(member.name, true);
          }
        });
        nodesLayer.append(gNode);
      }
      svg.append(nodesLayer);
      canvasWrap.append(svg);
      graphPanel.append(canvasWrap);

      const note = el("div", undefined, "graph-note");
      note.append(el("span", data.edges.length
        ? "选择成员可查看交接对象与详情。"
        : "本轮暂无成员间定向往来。"));
      graphPanel.append(note);
    }
    frag.append(graphPanel);

    // 2. Two factual tables underneath: Observed Directed Handoffs + Declared Dependencies
    const listsGrid = el("div", undefined, "graph-lists");

    // Left: Observed Directed Handoffs
    const edgePanel = el("section", undefined, "panel");
    edgePanel.setAttribute("aria-labelledby", "edges-list-title");
    const epHead = el("div", undefined, "panel-head");
    const epTitle = el("h2", "成员间的交接与消息");
    epTitle.id = "edges-list-title";
    epHead.append(epTitle);
    edgePanel.append(epHead);

    const epBody = el("div", undefined, "panel-body");
    if (!data.edges.length) {
      const empty = el("div", undefined, "empty-state");
      empty.append(el("strong", "尚无定向交接记录"));
      epBody.append(empty);
    } else {
      const ul = el("ul", undefined, "ledger-list");
      for (const edge of data.edges) {
        const li = el("li", undefined, "ledger-item");
        const head = el("div", undefined, "ledger-item-head");
        const route = el("div", undefined, "event-route");
        route.append(
          createActorButton(edge.from, "edge-f-" + edge.from + "-" + edge.to),
          el("span", "→", "route-arrow"),
          createActorButton(edge.to, "edge-t-" + edge.from + "-" + edge.to)
        );
        head.append(route);
        li.append(head);

        const meta = el("div", undefined, "ledger-item-meta");
        for (const kind of edge.kinds.keys()) {
          meta.append(el("span", kindLabel(kind), "meta-chip"));
        }
        if (edge.lastEvent) {
          meta.append(el("span", "最近"), timeNode(edge.lastEvent.time, edge.lastEvent.id));
        }
        li.append(meta);
        ul.append(li);
      }
      epBody.append(ul);
    }
    edgePanel.append(epBody);
    listsGrid.append(edgePanel);

    // Right: Member-declared Dependencies (verbatim, no fabricated arrows)
    const depPanel = el("section", undefined, "panel");
    depPanel.setAttribute("aria-labelledby", "deps-list-title");
    const dpHead = el("div", undefined, "panel-head");
    const dpTitle = el("h2", "成员登记的依赖");
    dpTitle.id = "deps-list-title";
    const withDeps = data.members.filter(m => Boolean(m.dependency));
    dpHead.append(dpTitle);
    depPanel.append(dpHead);

    const dpBody = el("div", undefined, "panel-body");
    if (!withDeps.length) {
      const empty = el("div", undefined, "empty-state");
      empty.append(el("strong", "暂无依赖记录"));
      dpBody.append(empty);
    } else {
      const ul = el("ul", undefined, "ledger-list");
      for (const member of withDeps) {
        const li = el("li", undefined, "ledger-item");
        const head = el("div", undefined, "ledger-item-head");
        head.append(createActorButton(member.name, "dep-actor"), statusPill(member.state, member.stateLabel));
        li.append(head, el("p", dependencyLabel(member.dependency), "work-primary"));
        ul.append(li);
      }
      dpBody.append(ul);
    }
    depPanel.append(dpBody);
    listsGrid.append(depPanel);

    frag.append(listsGrid);
    return frag;
  }

  function renderImprovementsView() {
    const panel = el("section", undefined, "panel");
    panel.setAttribute("aria-labelledby", "improvements-heading");
    const head = el("div", undefined, "panel-head");
    const heading = el("h2", "协作改进");
    heading.id = "improvements-heading";
    head.append(heading);

    const body = el("div", undefined, "panel-body");
    const list = el("ul", undefined, "improvement-list");
    for (const finding of app.data.findings) {
      const item = el("li", undefined, "improvement-item");
      const detail = el("dl", undefined, "improvement-detail");
      detail.append(
        el("dt", "事实"), el("dd", finding.evidence),
        el("dt", "影响"), el("dd", finding.impact),
        el("dt", "改法"), el("dd", finding.action)
      );
      item.append(el("h3", finding.title), detail);
      list.append(item);
    }
    body.append(list);
    panel.append(head, body);
    return panel;
  }

  function renderInspector() {
    const data = displayedSnapshot();
    const selectedName = app.selectedMember;
    if (!selectedName || !data) {
      inspectorNode.hidden = true;
      workspaceNode.setAttribute("data-inspector-open", "false");
      inspectorNode.replaceChildren();
      return;
    }

    inspectorNode.hidden = false;
    workspaceNode.setAttribute("data-inspector-open", "true");

    const member = data.membersMap.get(selectedName) || null;
    const frag = document.createDocumentFragment();

    const head = el("div", undefined, "inspector-head");
    const titleBlock = el("div", undefined, "inspector-title-block");
    const nameRow = el("div", undefined, "inspector-name-row");
    const shownName = member?.displayName || app.selectedMemberLabel || readableName(selectedName);
    nameRow.append(el("h2", shownName));
    if (member) nameRow.append(statusPill(member.state, member.stateLabel));
    titleBlock.append(nameRow);

    const role = member && memberRole(member);
    if (role) titleBlock.append(el("p", role, "panel-hint"));

    const closeBtn = el("button", "收起", "inspector-close");
    closeBtn.type = "button";
    closeBtn.dataset.focusKey = "inspector-close";
    closeBtn.setAttribute("aria-label", "关闭成员详情");
    closeBtn.addEventListener("click", () => selectMember(null));
    head.append(titleBlock, closeBtn);
    frag.append(head);

    const body = el("div", undefined, "inspector-body");
    if (!member) {
      const empty = el("div", undefined, "empty-state");
      empty.append(el("strong", shownName + "在所选轮次没有记录"));
      body.append(empty);
      frag.append(body);
      inspectorNode.replaceChildren(frag);
      return;
    }

    // Section 1: Core snapshot fields
    const workSec = el("section", undefined, "inspector-section");
    workSec.append(el("h3", "状态与任务"));
    const dl = el("dl", undefined, "detail-dl");

    function addField(fields, label, value, extraNode) {
      const wrap = el("div", undefined, "detail-field");
      wrap.append(el("dt", label));
      const dd = el("dd", value);
      if (extraNode) dd.append(" ", extraNode);
      wrap.append(dd);
      fields.append(wrap);
    }

    addField(dl, "任务", member.task || "尚无任务说明");
    if (member.dependency) addField(dl, "依赖 / 下一步", dependencyLabel(member.dependency));

    const recent = publicMemberMessage(member);
    if (recent) {
      addField(dl, "最近公开消息", recent.text, timeNode(recent.time, recent.id));
    }

    const last = memberLastTime(member);
    const stampText = last.time ? formatDateTime(last.time) : (last.id ? "事件 #" + last.id : "—");
    addField(dl, "最近更新", stampText);
    workSec.append(dl);
    body.append(workSec);

    // Section 2: Real Directed Peers
    const peersSec = el("section", undefined, "inspector-section");
    const relatedEdges = data.edges.filter(e => e.from === member.name || e.to === member.name);
    peersSec.append(el("h3", "交接与消息"));
    if (!relatedEdges.length) {
      peersSec.append(el("p", "本轮尚无涉及该成员的定向交接或消息。", "panel-hint"));
    } else {
      const ul = el("ul", undefined, "peer-list");
      for (const edge of relatedEdges) {
        const li = el("li", undefined, "peer-row");
        const isOut = edge.from === member.name;
        const peerName = isOut ? edge.to : edge.from;
        const dirWrap = el("div", undefined, "event-route");
        dirWrap.append(
          el("span", isOut ? "发往" : "来自", "meta-chip"),
          createActorButton(peerName, "inspector-peer-" + (isOut ? "o-" : "i-"))
        );
        const summary = el("span", edgeKindSummary(edge.kinds), "meta-chip");
        li.append(dirWrap, summary);
        ul.append(li);
      }
      peersSec.append(ul);
    }
    body.append(peersSec);

    // Section 3: Member-scoped Timeline
    const evSec = el("section", undefined, "inspector-section");
    const relatedEvents = data.events.filter(ev =>
      ev.senderName === member.name || ev.toName === member.name || ev.member === member.name
    ).reverse();
    evSec.append(el("h3", "相关时间线"));
    if (!relatedEvents.length) {
      evSec.append(el("p", "当前轮次暂无与该成员直接相关的事件。", "panel-hint"));
    } else {
      const ol = el("ol", undefined, "inspector-events");
      for (const ev of relatedEvents) {
        ol.append(renderEventItem(ev, "insp-ev"));
      }
      evSec.append(ol);
    }
    body.append(evSec);

    const diagnostics = el("details", undefined, "inspector-section inspector-diagnostics");
    diagnostics.dataset.member = member.name;
    const previous = inspectorNode.querySelector(".inspector-diagnostics");
    diagnostics.open = previous?.dataset.member === member.name && previous.open;
    const diagnosticsTitle = el("summary", "运行信息");
    diagnosticsTitle.dataset.focusKey = "inspector-diagnostics";
    const diagnosticsFields = el("dl", undefined, "detail-dl");
    addField(diagnosticsFields, "成员 ID", member.name);
    if (member.source === "codex") addField(diagnosticsFields, "来源", "Codex");
    if (member.model) addField(diagnosticsFields, "模型", member.model);
    if (member.reasoningEffort) addField(diagnosticsFields, "推理档位", member.reasoningEffort);
    diagnostics.append(diagnosticsTitle, diagnosticsFields);
    body.append(diagnostics);

    frag.append(body);
    inspectorNode.replaceChildren(frag);
  }

  function renderStage() {
    const focusKey = captureFocusKey(stageNode);
    stageNode.setAttribute("aria-labelledby", "tab-" + app.activeView);
    if (!displayedSnapshot()) {
      const loading = el("section", undefined, "panel");
      const empty = el("div", undefined, "empty-state");
      const label = app.errorKind === "unknown_run"
        ? "该轮次暂无可显示的记录"
        : (app.offline ? "正在重新连接…" : "正在读取任务板…");
      empty.append(el("strong", label));
      loading.append(empty);
      stageNode.replaceChildren(loading);
      return;
    }

    let content;
    if (app.activeView === "members") content = renderMembersView();
    else if (app.activeView === "messages") content = renderMessagesView();
    else if (app.activeView === "graph") content = renderGraphView();
    else if (app.activeView === "improvements") content = renderImprovementsView();
    else content = renderHumanOverview();

    stageNode.replaceChildren(content);
    focusByKey(stageNode, focusKey);
  }

  function renderWorkspace() {
    const inspFocus = captureFocusKey(inspectorNode);
    renderStage();
    renderInspector();
    if (inspFocus) focusByKey(inspectorNode, inspFocus);
  }

  function renderAll() {
    updateRunSelector();
    updateViewTabs();
    updateRunMeta();
    updateStatusFilters();
    updateChromeStatus();
    renderWorkspace();
  }

  function buildApiUrl() {
    const query = new URLSearchParams();
    if (authToken) query.set("token", authToken);
    if (app.pinnedRunId !== null && app.pinnedRunId !== "") {
      query.set("run", String(app.pinnedRunId));
    }
    const qs = query.toString();
    return qs ? "/api?" + qs : "/api";
  }

  async function fetchSnapshot(immediate) {
    if (app.timerId !== null) {
      clearTimeout(app.timerId);
      app.timerId = null;
    }
    if (immediate && app.controller) {
      try { app.controller.abort(); } catch (_) {}
    }
    const seq = ++app.requestSeq;
    const controller = typeof AbortController === "function" ? new AbortController() : null;
    app.controller = controller;
    try {
      const options = { cache: "no-store" };
      if (controller) options.signal = controller.signal;
      const response = await fetch(buildApiUrl(), options);
      if (seq !== app.requestSeq) return;
      if (response.status === 404 && app.pinnedRunId !== null) {
        app.offline = false;
        app.errorKind = "unknown_run";
        app.previousPayload = "";
        renderAll();
        return;
      }
      if (!response.ok) throw new Error("board unavailable");
      const payload = await response.text();
      if (seq !== app.requestSeq) return;
      const parsed = JSON.parse(payload);
      app.lastSuccessAt = new Date();
      app.offline = false;
      app.errorKind = null;
      if (payload !== app.previousPayload) {
        app.data = normalizeSnapshot(parsed);
        app.snapshotPin = app.pinnedRunId;
        const selected = app.data.membersMap.get(app.selectedMember);
        if (selected) app.selectedMemberLabel = selected.displayName;
        app.previousPayload = payload;
        renderAll();
      } else {
        updateChromeStatus();
      }
    } catch (error) {
      if (seq !== app.requestSeq) return;
      if (error && error.name === "AbortError") return;
      app.offline = true;
      app.errorKind = "network";
      if (displayedSnapshot()) updateChromeStatus();
      else renderAll();
    } finally {
      if (seq === app.requestSeq) {
        app.timerId = setTimeout(() => fetchSnapshot(false), 2000);
      }
    }
  }

""" + OVERVIEW_SCRIPT + r"""

  initStaticControls();
  renderStage();
  updateChromeStatus();
  fetchSnapshot(false);
})();
"""


HTML = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>蜂群控制台</title>
  <style>{STYLE}</style>
</head>
<body>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand-group">
        <div class="brand-mark" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <polygon points="12 3 19 7 19 17 12 21 5 17 5 7"></polygon>
            <circle cx="12" cy="12" r="2.2" fill="currentColor" stroke="none"></circle>
            <line x1="12" y1="3" x2="12" y2="9.8"></line>
            <line x1="19" y1="17" x2="14" y2="13.2"></line>
            <line x1="5" y1="17" x2="10" y2="13.2"></line>
          </svg>
        </div>
        <div class="brand-text">
          <div class="brand-title-row">
            <h1>蜂群控制台</h1>
          </div>
          <div id="run-meta" class="run-meta">正在读取任务板快照…</div>
        </div>
      </div>
      <div class="topbar-controls">
        <div class="run-picker">
          <label for="run-select">轮次</label>
          <select id="run-select" aria-label="选择运行轮次">
            <option value="">跟随最新轮次</option>
          </select>
          <button id="follow-live" type="button" class="btn-ghost" hidden>回到当前</button>
        </div>
        <p id="connection" class="connection-pill" role="status" aria-live="polite">读取任务板…</p>
      </div>
    </header>

    <div id="banner" class="banner" role="status" aria-live="polite" hidden></div>

    <div class="control-strip">
      <nav id="view-tabs" class="view-tabs" role="tablist" aria-label="视图切换"></nav>
      <ul id="counts" class="counts-bar" aria-label="按成员状态筛选" hidden></ul>
    </div>

    <main id="workspace" class="workspace" data-inspector-open="false">
      <div id="stage" class="stage" role="tabpanel" tabindex="0"></div>
      <aside id="inspector" class="inspector" aria-label="成员详情" hidden></aside>
    </main>
  </div>
  <script>{SCRIPT}</script>
</body>
</html>
""".encode("utf-8")


__all__ = ("HTML", "SCRIPT", "STYLE")
