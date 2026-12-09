"""Pure-frontend HTML/CSS/JS assets for the read-only Portable Agent Swarm console."""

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

button:focus-visible, select:focus-visible, [tabindex]:focus-visible {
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

.tab-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 1.3rem;
  height: 1.2rem;
  padding: 0 0.32rem;
  border-radius: 999px;
  background: var(--surface-tint);
  color: var(--ink-secondary);
  font-size: 0.73rem;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

.view-tab[aria-selected="true"] .tab-badge {
  background: #dbeafe;
  color: var(--accent);
}

.tab-dot {
  width: 0.44rem;
  height: 0.44rem;
  border-radius: 50%;
  background: var(--complete);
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

.count-btn strong {
  font-size: 0.98rem;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  color: var(--ink);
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

.kind-badge.mode {
  border-color: #cbd5e1;
  background: #f8fafc;
  color: #334155;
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
.members-table th.col-work { width: 31%; }
.members-table th.col-dep { width: 18%; }
.members-table th.col-io { width: 9%; }
.members-table th.col-time { width: 9%; }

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

.io-summary {
  font-size: 0.78rem;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  color: var(--ink-secondary);
  white-space: nowrap;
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

.graph-edge-pill {
  fill: #ffffff;
  stroke: #cbd5e1;
  stroke-width: 1;
}

.graph-edge.is-related .graph-edge-pill {
  fill: #eff6ff;
  stroke: #93c5fd;
}

.graph-edge.is-dim .graph-edge-pill,
.graph-edge.is-dim .graph-edge-label {
  opacity: 0.35;
}

.graph-edge-label {
  fill: #334155;
  font-size: 11px;
  font-family: var(--font-sans);
  font-weight: 600;
}

.graph-edge.is-related .graph-edge-label {
  fill: #1d4ed8;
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

.graph-node-io {
  fill: #475569;
  font-size: 10.5px;
  font-family: var(--font-mono);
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

/* Review View */
.runs-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
}

.run-chip-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.42rem;
  padding: 0.38rem 0.72rem;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink-secondary);
  font-size: 0.82rem;
  max-width: 100%;
}

.run-chip-btn:hover {
  border-color: var(--border-strong);
  background: var(--surface-subtle);
}

.run-chip-btn[aria-current="true"] {
  border-color: var(--accent);
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 600;
}

.run-chip-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 14rem;
}

.review-summary-text {
  font-size: 0.92rem;
  color: var(--ink-secondary);
  line-height: 1.6;
  white-space: pre-wrap;
  margin-bottom: 0.85rem;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(11.5rem, 1fr));
  gap: 0.65rem;
}

.metric-card {
  display: grid;
  gap: 0.22rem;
  padding: 0.75rem 0.85rem;
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  background: var(--surface-subtle);
  min-width: 0;
}

.metric-label {
  font-size: 0.77rem;
  color: var(--ink-muted);
  font-weight: 500;
}

.metric-value {
  font-size: 1.12rem;
  font-weight: 700;
  color: var(--ink);
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}

.metric-sub {
  font-size: 0.75rem;
  color: var(--ink-muted);
  overflow-wrap: anywhere;
}

.review-two-col {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
}

.suggestion-list {
  list-style: none;
  padding: 0;
  display: grid;
  gap: 0.55rem;
}

.suggestion-item {
  display: grid;
  grid-template-columns: 1.65rem minmax(0, 1fr);
  gap: 0.6rem;
  align-items: start;
  padding: 0.7rem 0.82rem;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--surface-subtle);
  overflow-wrap: anywhere;
}

.suggestion-index {
  width: 1.55rem;
  height: 1.55rem;
  border-radius: 999px;
  background: var(--accent-soft);
  border: 1px solid var(--accent-border);
  color: var(--accent);
  display: grid;
  place-items: center;
  font-size: 0.76rem;
  font-weight: 700;
  font-family: var(--font-mono);
}

.suggestion-content {
  display: grid;
  gap: 0.22rem;
  min-width: 0;
}

.suggestion-title {
  font-weight: 600;
  color: var(--ink);
  font-size: 0.88rem;
}

.suggestion-detail {
  font-size: 0.84rem;
  color: var(--ink-secondary);
  line-height: 1.5;
  white-space: pre-wrap;
}

.omission-list {
  list-style: none;
  padding: 0;
  display: grid;
  gap: 0.55rem;
}

.omission-item {
  display: grid;
  gap: 0.35rem;
  padding: 0.68rem 0.82rem;
  border-radius: var(--radius-sm);
  border: 1px solid var(--waiting-bd);
  background: var(--waiting-bg);
}

.omission-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.4rem;
}

.omission-title {
  font-weight: 600;
  font-size: 0.86rem;
  color: #92400e;
}

.omission-evidence {
  display: flex;
  flex-wrap: wrap;
  gap: 0.3rem;
}

.mini-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.84rem;
}

.mini-table th, .mini-table td {
  padding: 0.5rem 0.65rem;
  border-top: 1px solid #ebf0f6;
  text-align: left;
}

.mini-table thead th {
  border-top: 0;
  background: var(--surface-subtle);
  color: var(--ink-muted);
  font-size: 0.76rem;
  font-weight: 600;
}

.extra-dl {
  display: grid;
  grid-template-columns: minmax(7rem, max-content) minmax(0, 1fr);
  gap: 0.45rem 0.9rem;
  font-size: 0.84rem;
}

.extra-dl dt {
  color: var(--ink-muted);
  font-weight: 600;
}

.extra-dl dd {
  color: var(--ink-secondary);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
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
  .graph-lists,
  .review-two-col {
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
      "io time";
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
  .members-table td.cell-io { grid-area: io; }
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
    grid-template-columns: repeat(5, minmax(0, 1fr));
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
  .count-btn strong {
    font-size: 0.9rem;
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
  .metrics-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.5rem;
  }
  .mini-table {
    font-size: 0.78rem;
  }
  .mini-table th, .mini-table td {
    padding: 0.44rem 0.42rem;
  }
  .extra-dl {
    grid-template-columns: minmax(0, 1fr);
    gap: 0.25rem;
  }
}
""" + OVERVIEW_STYLE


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
    mode: "模式",
    member: "成员状态",
    ready: "交付",
    task: "任务",
    assign: "分派",
    message: "消息",
    check: "验收",
    handoff: "交接",
    ack: "确认",
    review: "复盘",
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
  const OMISSION_LABELS = {
    invalid_round_timing: "轮次起止时间不完整或异常",
    missing_member_updates: "本轮缺少成员状态上报",
    invalid_member_events: "存在格式异常的成员状态事件",
    missing_member_timestamps: "部分成员状态事件缺少时间戳",
    incomplete_member_intervals: "部分等待或阻塞时长区间未闭合",
    unclosed_member_states: "结轮时仍有成员未标记完成",
    unclosed_tasks: "结轮时仍有未收口任务",
    unacknowledged_handoffs: "存在尚未确认接手的定向交接",
    handoffs_without_recipient: "存在未指定接手人的交接事件",
    incomplete_handoff_timing: "部分交接缺少可计算的确认耗时",
  };
  const METRIC_LABELS = {
    wall_clock_ms: "轮次总耗时",
    duration_ms: "总耗时",
    elapsed_ms: "已耗时",
    recorded: "登记成员",
    member_count: "成员总数",
    peak_active: "同时活跃峰值",
    peak_parallel: "并行峰值",
    waiting_ms: "累计等待时长",
    blocked_ms: "累计阻塞时长",
    blocked_wall_clock_ms: "阻塞覆盖时长",
    blocked_wall_clock_fraction: "阻塞时间占比",
    sent: "发出交接",
    acknowledged: "已确认交接",
    unacknowledged: "未确认交接",
    median_ack_ms: "交接确认中位耗时",
    handoff_count: "交接次数",
    handoffs: "定向交接",
    event_count: "总事件数",
    timed_event_count: "带时间戳事件",
    member_update_count: "状态上报次数",
    rework_count: "返工次数",
    omission_count: "记录缺口数",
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

  const countValueNodes = new Map();
  const countBtnNodes = new Map();
  const tabNodes = new Map();
  const tabBadgeNodes = new Map();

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

  function formatDurationMs(ms) {
    if (ms === null || ms === undefined || typeof ms !== "number" || !Number.isFinite(ms)) {
      return "未测得";
    }
    if (ms < 0) return "—";
    if (ms === 0) return "0 秒";
    if (ms < 1000) return Math.round(ms) + " 毫秒";
    const totalSec = ms / 1000;
    if (totalSec < 60) {
      const fixed = totalSec >= 10 ? totalSec.toFixed(1) : totalSec.toFixed(2);
      return fixed.replace(/\.0+$/, "") + " 秒";
    }
    const mins = Math.floor(totalSec / 60);
    const remSec = Math.round(totalSec % 60);
    if (mins < 60) {
      return remSec ? mins + " 分 " + remSec + " 秒" : mins + " 分";
    }
    const hours = Math.floor(mins / 60);
    const remMin = mins % 60;
    return remMin ? hours + " 小时 " + remMin + " 分" : hours + " 小时";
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
    if (!event || event.kind === "member") return null;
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
    const review = src.review && typeof src.review === "object" ? src.review : null;

    const runs = rawRuns
      .filter(r => r && typeof r === "object" && r.run_id !== undefined && r.run_id !== null)
      .map(r => ({
        run_id: String(r.run_id),
        title: displayText(r.title) || "",
        outcome: r.outcome ?? null,
        started_at_ms: typeof r.started_at_ms === "number" ? r.started_at_ms : null,
        finished_at_ms: typeof r.finished_at_ms === "number" ? r.finished_at_ms : null,
      }));
    const currentRun = runs.find(r => r.run_id === runId) || null;
    const historical = Boolean(currentRun && currentRun !== runs[0]);
    const recordingOnly = historical || Boolean(currentRun && runOutcomeMeta(currentRun).cls !== "running");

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
          outCount: 0,
          inCount: 0,
        };
        membersMap.set(canonical, entry);
      }
      if (patch) Object.assign(entry, patch);
      return entry;
    }

    function eventActor(value, modeEvent) {
      const name = normalizeActor(value);
      if (!name) return null;
      return canonicalByFold.get(name.toLowerCase()) || (!modeEvent ? registerMember(name).name : null);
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
      const modeEvent = kind === "mode";
      const broadcast = isBroadcast(item.to);
      const senderCanonical = eventActor(item.sender, modeEvent);
      const toCanonical = eventActor(item.to, modeEvent);
      const memberActor = broadcast && kind === "member" ? eventActor(item.member, false) : null;
      const directed = Boolean(!modeEvent && !broadcast && senderCanonical && toCanonical);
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
            events: [],
          };
          edgeMap.set(key, edge);
        }
        edge.count += 1;
        edge.kinds.set(normalized.kind, (edge.kinds.get(normalized.kind) || 0) + 1);
        edge.lastEvent = normalized;
        edge.events.push(normalized);
        const fromMember = membersMap.get(senderCanonical);
        const toMember = membersMap.get(toCanonical);
        if (fromMember) fromMember.outCount += 1;
        if (toMember) toMember.inCount += 1;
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

    return { members, membersMap, events, edges, runs, runId, review, currentRun, historical, recordingOnly };
  }

  function hasReviewContent(review) {
    if (!review || typeof review !== "object") return false;
    return Object.keys(review).some(key => {
      const val = review[key];
      if (val === null || val === undefined || val === "") return false;
      if (Array.isArray(val)) return val.length > 0;
      if (typeof val === "object") return Object.keys(val).length > 0;
      return true;
    });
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
      const val = el("strong", "0");
      btn.append(label, val);
      btn.addEventListener("click", () => {
        app.statusFilter = app.statusFilter === state ? null : state;
        syncCountFilterButtons();
        renderStage();
      });
      li.append(btn);
      countsNode.append(li);
      countValueNodes.set(state, val);
      countBtnNodes.set(state, btn);
    }

    const tabs = [
      { id: "overview", label: "概览" },
      { id: "members", label: "成员", badge: true },
      { id: "messages", label: "消息" },
      { id: "graph", label: "协作图", badge: true },
      { id: "review", label: "复盘", dot: true },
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
      if (tab.badge) {
        const badge = el("span", "0", "tab-badge");
        badge.setAttribute("aria-hidden", "true");
        btn.append(badge);
        tabBadgeNodes.set(tab.id, badge);
      }
      if (tab.dot) {
        const dot = el("span", undefined, "tab-dot");
        dot.hidden = true;
        dot.setAttribute("aria-label", "有复盘记录");
        btn.append(dot);
        tabBadgeNodes.set(tab.id, dot);
      }
      btn.addEventListener("click", () => switchView(tab.id));
      btn.addEventListener("keydown", event => {
        const ids = tabs.map(t => t.id);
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
    if (!tabNodes.has(viewId)) return;
    if (app.activeView === viewId) return;
    app.activeView = viewId;
    for (const [id, btn] of tabNodes) {
      const selected = id === viewId;
      btn.setAttribute("aria-selected", String(selected));
      btn.tabIndex = selected ? 0 : -1;
    }
    updateSummaryCounters();
    updateRunMeta();
    renderStage();
  }

  function displayedSnapshot() {
    return app.snapshotPin === app.pinnedRunId && app.errorKind !== "unknown_run" ? app.data : null;
  }

  function selectRun(runId) {
    const normalized = runId !== null && runId !== undefined && String(runId).trim()
      ? String(runId).trim()
      : null;
    if (app.pinnedRunId === normalized && app.errorKind !== "unknown_run") return;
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

    let pinnedSeen = app.pinnedRunId === null;
    for (const run of runs) {
      if (run.run_id === app.pinnedRunId) pinnedSeen = true;
      const meta = runOutcomeMeta(run, run !== runs[0]);
      const label = "#" + run.run_id + " · " + (run.title || "未命名轮次") + "（" + meta.text + "）";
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
      frag.append(el("span", "轮次 #" + activeRun.run_id, "meta-chip mono"));
      if (activeRun.title) {
        const titleSpan = el("span", activeRun.title, "run-title-text");
        titleSpan.title = activeRun.title;
        frag.append(titleSpan);
      }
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
    if (app.offline) {
      connectionNode.setAttribute("data-error", "");
      connectionNode.removeAttribute("data-mode");
      connectionNode.textContent = lastText
        ? "连接中断，正在重试 · 上次更新 " + lastText
        : "连接中断，正在重试 · 尚未收到数据";
    } else if (app.errorKind === "unknown_run") {
      connectionNode.setAttribute("data-error", "");
      connectionNode.removeAttribute("data-mode");
      connectionNode.textContent = lastText
        ? "未找到指定轮次 · 上次更新 " + lastText
        : "未找到指定轮次";
    } else {
      connectionNode.removeAttribute("data-error");
      if (app.pinnedRunId !== null) {
        connectionNode.setAttribute("data-mode", "pinned");
        connectionNode.textContent = lastText
          ? (data.historical ? "历史轮次" : "已固定轮次") + " · " + lastText
          : "正在读取所选轮次…";
      } else {
        connectionNode.removeAttribute("data-mode");
        connectionNode.textContent = lastText
          ? (data.recordingOnly ? "轮次记录" : "已同步") + " · " + lastText
          : "读取任务板…";
      }
    }

    // Banner handling (offline / unknown run / pinned historical run)
    if (app.offline) {
      bannerNode.hidden = false;
      bannerNode.dataset.tone = "error";
      const textWrap = el("div", undefined, "banner-text");
      textWrap.append(
        el("strong", "与本地任务板服务的连接暂时中断"),
        el("span", lastText
          ? "当前保留上次成功快照（上次更新 " + lastText + "），每 2 秒自动重连。"
          : "尚未获取快照，每 2 秒自动重连。")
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

  function updateSummaryCounters() {
    const data = displayedSnapshot();
    const members = data ? data.members : [];
    countsNode.hidden = app.activeView !== "members" || !data;
    for (const state of STATE_ORDER) {
      const count = members.filter(m => m.state === state && m.stateSource !== "run").length;
      countValueNodes.get(state).textContent = String(count);
      const button = countBtnNodes.get(state);
      const label = stateFilterLabel(state);
      button.firstElementChild.textContent = label;
      button.title = "筛选状态为「" + label + "」的成员";
    }
    const membersBadge = tabBadgeNodes.get("members");
    if (membersBadge) {
      membersBadge.hidden = app.activeView === "overview" || !data;
      membersBadge.textContent = String(members.length);
    }
    const graphBadge = tabBadgeNodes.get("graph");
    if (graphBadge) {
      graphBadge.hidden = app.activeView === "overview" || !data;
      graphBadge.textContent = String(data ? data.edges.length : 0);
    }
    const reviewDot = tabBadgeNodes.get("review");
    if (reviewDot) reviewDot.hidden = !hasReviewContent(data?.review);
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

    const badgeCls = ["handoff", "ready", "check", "mode"].includes(event.kind)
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
    if (event.id !== undefined && event.id !== null) stamp.append(el("span", "#" + event.id));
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
    const eTitleWrap = el("div", undefined, "panel-head-title");
    const eTitle = el("h2", "消息与状态记录");
    eTitle.id = "messages-heading";
    eTitleWrap.append(eTitle, el("span", "共 " + data.events.length + " 条记录", "panel-hint"));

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
    eHead.append(eTitleWrap, filterGroup);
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
    const titleWrap = el("div", undefined, "panel-head-title");
    const heading = el("h2", "成员明细表");
    heading.id = "members-heading";
    const list = filteredMembers();
    const hint = app.statusFilter
      ? "筛选「" + stateFilterLabel(app.statusFilter) + "」：" + list.length + " / " + data.members.length + " 位"
      : "共 " + data.members.length + " 位 · 点击任意行在右侧查看详情与该成员时间线";
    titleWrap.append(heading, el("span", hint, "panel-hint"));
    head.append(titleWrap);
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
      empty.append(
        el("strong", data.members.length ? "当前筛选状态下暂无成员" : "暂无成员"),
        el("span", "成员登记或 Codex 子线程启动后会自动补全角色、任务、模型与更新时间。")
      );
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
      ["定向往来", "col-io"],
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
      workTd.append(el("p", member.task || (member.source === "codex" ? "任务说明待上报" : "—"), "work-primary"));
      const recent = publicMemberMessage(member);
      if (recent) {
        workTd.append(el("p", "公开：" + recent.text, "work-public-msg"));
      }

      // Dependency cell
      const depTd = el("td", undefined, member.dependency ? "cell-dep" : "cell-dep is-empty");
      depTd.append(el("span", dependencyLabel(member.dependency) || "—"));

      // Directed I/O cell
      const ioTd = el("td", undefined, "cell-io");
      const ioText = (member.outCount || member.inCount)
        ? "发" + member.outCount + " / 收" + member.inCount
        : "—";
      ioTd.append(el("span", ioText, "io-summary"));

      // Time cell
      const timeTd = el("td", undefined, "cell-time");
      const last = memberLastTime(member);
      timeTd.append(timeNode(last.time, last.id));

      tr.append(nameTd, stateTd, workTd, depTd, ioTd, timeTd);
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
    const NODE_H = 66;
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
    const gTitleWrap = el("div", undefined, "panel-head-title");
    const gTitle = el("h2", "成员协作图");
    gTitle.id = "graph-heading";
    gTitleWrap.append(
      gTitle,
      el("span", data.members.length + " 位成员 · " + data.edges.length + " 条定向连线", "panel-hint")
    );
    gHead.append(gTitleWrap);
    graphPanel.append(gHead);

    if (!data.members.length) {
      const empty = el("div", undefined, "empty-state");
      empty.append(
        el("strong", "暂无成员与关系记录"),
        el("span", "任务板产生成员与定向交接后，将在此展示真实流向图。")
      );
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

        // Midpoint of quadratic bezier at t=0.5
        const lx = 0.25 * x1 + 0.5 * cx + 0.25 * x2;
        const ly = 0.25 * y1 + 0.5 * cy + 0.25 * y2;
        const labelText = edgeKindSummary(edge.kinds) + " ×" + edge.count;
        const pillW = Math.max(48, labelText.length * 10 + 16);
        gEdge.append(svgEl("rect", {
          x: (lx - pillW / 2).toFixed(1),
          y: (ly - 10).toFixed(1),
          width: pillW.toFixed(1),
          height: "20",
          rx: "10",
          class: "graph-edge-pill",
        }));
        gEdge.append(svgEl("text", {
          x: lx.toFixed(1),
          y: (ly + 3.5).toFixed(1),
          "text-anchor": "middle",
          class: "graph-edge-label",
        }, labelText));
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
            + (role ? "，" + role : "")
            + "，发 " + member.outCount + " 收 " + member.inCount,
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

        const ioLabel = (member.outCount || member.inCount)
          ? "发 " + member.outCount + " · 收 " + member.inCount
          : (member.dependency ? "含依赖声明" : "无定向边");
        gNode.append(svgEl("text", {
          x: box.x + 14, y: box.y + 57, class: "graph-node-io",
        }, ioLabel));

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
    epHead.append(epTitle, el("span", "共 " + data.edges.length + " 组方向", "panel-hint"));
    edgePanel.append(epHead);

    const epBody = el("div", undefined, "panel-body");
    if (!data.edges.length) {
      const empty = el("div", undefined, "empty-state");
      empty.append(
        el("strong", "尚无定向交接记录"),
        el("span", "当成员向特定接收人发出 handoff、ready 或定向消息后，会按真实方向汇总于此。")
      );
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
        head.append(route, el("span", "共 " + edge.count + " 次", "meta-chip mono"));
        li.append(head);

        const meta = el("div", undefined, "ledger-item-meta");
        for (const [k, cnt] of edge.kinds.entries()) {
          meta.append(el("span", kindLabel(k) + " " + cnt, "meta-chip"));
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
    dpHead.append(dpTitle, el("span", withDeps.length + " 条原文申报 · 不自动推导连线", "panel-hint"));
    depPanel.append(dpHead);

    const dpBody = el("div", undefined, "panel-body");
    if (!withDeps.length) {
      const empty = el("div", undefined, "empty-state");
      empty.append(
        el("strong", "当前无成员声明等待或阻塞依赖"),
        el("span", "这里显示成员登记的依赖。")
      );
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

  function formatMetricValue(key, value) {
    if (value === null || value === undefined || value === "") return "未测得";
    if (typeof value === "boolean") return value ? "是" : "否";
    if (typeof value === "number") {
      if (/_ms$/i.test(key)) return formatDurationMs(value);
      if (/_fraction$|_ratio$|_rate$/i.test(key) && value >= 0 && value <= 1) {
        return Math.round(value * 1000) / 10 + "%";
      }
      return value.toLocaleString("zh-CN");
    }
    if (typeof value === "string") return value;
    if (Array.isArray(value)) {
      if (!value.length) return "无";
      return value.map(item => (typeof item === "object" && item !== null ? summarizeObject(item) : String(item))).join("、");
    }
    if (typeof value === "object") {
      if (value.member && typeof value.duration_ms === "number") {
        return humanName(value.member) + " · " + formatDurationMs(value.duration_ms);
      }
      return summarizeObject(value);
    }
    return String(value);
  }

  function summarizeObject(obj) {
    if (!obj || typeof obj !== "object") return String(obj ?? "—");
    const parts = [];
    for (const [k, v] of Object.entries(obj)) {
      if (v === null || v === undefined || v === "") continue;
      if (typeof v === "object") continue;
      const label = Object.hasOwn(METRIC_LABELS, k) ? METRIC_LABELS[k] : k;
      parts.push(label + " " + formatMetricValue(k, v));
    }
    return parts.length ? parts.join(" · ") : "—";
  }

  function extractReviewMetrics(review) {
    const cards = [];
    const seenKeys = new Set();

    function pushCard(id, label, value, sub) {
      if (seenKeys.has(id)) return;
      seenKeys.add(id);
      cards.push({ label, value, sub: sub || null });
    }

    // Structured swarm_review.py schema v1 fields
    if ("wall_clock_ms" in review) {
      const span = review.started_at_ms && review.finished_at_ms
        ? formatClock(review.started_at_ms) + " → " + formatClock(review.finished_at_ms)
        : (review.started_at_ms ? "开始于 " + formatClock(review.started_at_ms) : null);
      pushCard("wall_clock_ms", "轮次总耗时", formatDurationMs(review.wall_clock_ms), span);
    }
    if (review.members && typeof review.members === "object" && !Array.isArray(review.members)) {
      const m = review.members;
      if ("recorded" in m) pushCard("members.recorded", "登记成员", formatMetricValue("recorded", m.recorded));
      if ("peak_active" in m) {
        pushCard("members.peak_active", "同时活跃峰值",
          typeof m.peak_active === "number" ? m.peak_active + " 人" : "未测得",
          "按状态上报顺序实测");
      }
      if ("waiting_ms" in m) {
        const sub = m.longest_wait && m.longest_wait.member
          ? "最长：" + humanName(m.longest_wait.member) + " " + formatDurationMs(m.longest_wait.duration_ms)
          : null;
        pushCard("members.waiting_ms", "累计等待时长", formatDurationMs(m.waiting_ms), sub);
      }
      if ("blocked_ms" in m) {
        const subParts = [];
        if (typeof m.blocked_wall_clock_ms === "number" && m.blocked_wall_clock_ms > 0) {
          subParts.push("覆盖 " + formatDurationMs(m.blocked_wall_clock_ms));
        }
        if (typeof m.blocked_wall_clock_fraction === "number" && m.blocked_wall_clock_fraction > 0) {
          subParts.push("占比 " + Math.round(m.blocked_wall_clock_fraction * 100) + "%");
        }
        if (m.longest_block && m.longest_block.member) {
          subParts.push("最长 " + humanName(m.longest_block.member));
        }
        pushCard("members.blocked_ms", "累计阻塞时长", formatDurationMs(m.blocked_ms), subParts.join(" · ") || null);
      }
    }
    if (review.handoffs && typeof review.handoffs === "object" && !Array.isArray(review.handoffs)) {
      const h = review.handoffs;
      if ("sent" in h) {
        const ack = typeof h.acknowledged === "number" ? h.acknowledged : 0;
        const unack = typeof h.unacknowledged === "number" ? h.unacknowledged : 0;
        pushCard("handoffs.sent", "定向交接", ack + " / " + h.sent + " 已确认",
          unack ? "待确认 " + unack + " 条" : (h.sent ? "已全部确认" : "无交接事件"));
      }
      if ("median_ack_ms" in h) {
        pushCard("handoffs.median_ack_ms", "交接确认中位耗时", formatDurationMs(h.median_ack_ms),
          Array.isArray(h.latencies_ms) && h.latencies_ms.length
            ? "样本 " + h.latencies_ms.length + " 条" : null);
      }
    }
    if (review.evidence && typeof review.evidence === "object" && !Array.isArray(review.evidence)) {
      const ev = review.evidence;
      if ("event_count" in ev) {
        const parts = [];
        if (typeof ev.timed_event_count === "number") parts.push("含时间戳 " + ev.timed_event_count);
        if (typeof ev.member_update_count === "number") parts.push("状态上报 " + ev.member_update_count);
        pushCard("evidence.event_count", "复盘依据事件", String(ev.event_count) + " 条", parts.join(" · ") || null);
      }
    }

    // Dynamic review.metrics (object map OR array of metric items)
    const rawMetrics = review.metrics;
    if (Array.isArray(rawMetrics)) {
      rawMetrics.forEach((item, idx) => {
        if (!item) return;
        if (typeof item === "string" || typeof item === "number") {
          pushCard("metrics[" + idx + "]", "指标 #" + (idx + 1), String(item));
          return;
        }
        if (typeof item === "object") {
          const key = item.key || item.name || item.label || ("metric_" + idx);
          const label = item.label || (Object.hasOwn(METRIC_LABELS, key) ? METRIC_LABELS[key] : String(key));
          const val = "value" in item ? formatMetricValue(String(key), item.value) : summarizeObject(item);
          const sub = item.detail || item.note || item.unit || null;
          pushCard("metrics:" + key, label, val, sub ? String(sub) : null);
        }
      });
    } else if (rawMetrics && typeof rawMetrics === "object") {
      for (const [key, val] of Object.entries(rawMetrics)) {
        if (val && typeof val === "object" && !Array.isArray(val) && !(val.member && "duration_ms" in val)) {
          for (const [subKey, subVal] of Object.entries(val)) {
            if (Array.isArray(subVal) && subVal.length && typeof subVal[0] === "object") continue;
            const parentLabel = Object.hasOwn(METRIC_LABELS, key) ? METRIC_LABELS[key] : key;
            const childLabel = Object.hasOwn(METRIC_LABELS, subKey) ? METRIC_LABELS[subKey] : subKey;
            pushCard("metrics:" + key + "." + subKey, parentLabel + " · " + childLabel,
              formatMetricValue(subKey, subVal));
          }
        } else {
          const label = Object.hasOwn(METRIC_LABELS, key) ? METRIC_LABELS[key] : key;
          pushCard("metrics:" + key, label, formatMetricValue(key, val));
        }
      }
    }
    return cards;
  }

  function extractSuggestions(review) {
    if (!review || typeof review !== "object") return [];
    const sources = [review.suggestions, review.recommendations, review.next_steps, review.actions];
    const items = [];
    const dedupe = new Set();
    for (const src of sources) {
      if (!src) continue;
      const list = Array.isArray(src) ? src : [src];
      for (const raw of list) {
        if (raw === null || raw === undefined || raw === "") continue;
        if (typeof raw === "string") {
          const text = raw.trim();
          if (text && !dedupe.has(text)) {
            dedupe.add(text);
            items.push({ title: null, detail: text, tag: null });
          }
        } else if (typeof raw === "object") {
          const title = raw.title || raw.action || raw.summary || null;
          const detail = raw.detail || raw.text || raw.reason || raw.description || raw.message || null;
          const tag = raw.priority || raw.category || raw.owner || null;
          const key = String(title || "") + "|" + String(detail || "");
          if ((title || detail) && !dedupe.has(key)) {
            dedupe.add(key);
            items.push({
              title: title ? String(title) : null,
              detail: detail ? String(detail) : null,
              tag: tag ? String(tag) : null,
            });
          } else if (!title && !detail) {
            const fallback = summarizeObject(raw);
            if (fallback !== "—" && !dedupe.has(fallback)) {
              dedupe.add(fallback);
              items.push({ title: null, detail: fallback, tag: null });
            }
          }
        }
      }
    }
    return items;
  }

  function renderReviewView() {
    const data = app.data;
    const frag = document.createDocumentFragment();

    // Historical runs switcher strip for fast round-by-round review comparison
    if (data.runs.length > 1) {
      const stripPanel = el("section", undefined, "panel");
      stripPanel.setAttribute("aria-labelledby", "review-runs-title");
      const sHead = el("div", undefined, "panel-head");
      const sTitle = el("h2", "切换轮次复盘");
      sTitle.id = "review-runs-title";
      sHead.append(sTitle, el("span", "共记录 " + data.runs.length + " 轮", "panel-hint"));
      stripPanel.append(sHead);

      const sBody = el("div", undefined, "panel-body");
      const strip = el("div", undefined, "runs-strip");
      for (const run of data.runs) {
        const btn = el("button", undefined, "run-chip-btn");
        btn.type = "button";
        const isCurrent = data.runId === run.run_id;
        btn.setAttribute("aria-current", String(isCurrent));
        btn.dataset.focusKey = "review-run:" + run.run_id;
        btn.append(el("span", "#" + run.run_id, "meta-chip mono"));
        const titleSpan = el("span", run.title || "未命名轮次", "run-chip-title");
        titleSpan.title = run.title || "未命名轮次";
        btn.append(titleSpan);
        const om = runOutcomeMeta(run, run !== data.runs[0]);
        btn.append(el("span", om.text, "outcome-pill " + om.cls));
        btn.addEventListener("click", () => selectRun(run.run_id));
        strip.append(btn);
      }
      sBody.append(strip);
      stripPanel.append(sBody);
      frag.append(stripPanel);
    }

    const review = data.review;
    const activeRun = data.runId ? data.runs.find(r => r.run_id === data.runId) || null : null;

    if (!hasReviewContent(review)) {
      const emptyPanel = el("section", undefined, "panel");
      const eHead = el("div", undefined, "panel-head");
      const headTitle = el("h2", "每轮复盘");
      eHead.append(headTitle);
      if (activeRun) {
        const om = runOutcomeMeta(activeRun, data.historical);
        eHead.append(el("span", "#" + activeRun.run_id + " · " + om.text, "outcome-pill " + om.cls));
      }
      emptyPanel.append(eHead);

      const empty = el("div", undefined, "empty-state");
      empty.append(
        el("strong", "当前轮次尚未保存复盘数据"),
        el("span", activeRun
          ? "轮次 #" + activeRun.run_id + (activeRun.title ? "（" + activeRun.title + "）" : "")
            + "收口或生成复盘后，将在此展示实测耗时、交接确认与下轮建议。"
          : "本任务板尚未写入轮次复盘记录。如有历史轮次，可从顶部切换查看。")
      );
      emptyPanel.append(empty);
      frag.append(emptyPanel);
      return frag;
    }

    // Review Header + Metrics Panel
    const mainPanel = el("section", undefined, "panel");
    mainPanel.setAttribute("aria-labelledby", "review-main-title");
    const rHead = el("div", undefined, "panel-head");
    const rTitleWrap = el("div", undefined, "panel-head-title");
    const rTitle = el("h2", review.title || activeRun?.title || "本轮复盘摘要");
    rTitle.id = "review-main-title";
    rTitleWrap.append(rTitle);
    const displayRunId = review.run_id ?? data.runId;
    if (displayRunId !== null && displayRunId !== undefined) {
      rTitleWrap.append(el("span", "轮次 #" + displayRunId, "meta-chip mono"));
    }
    const om = activeRun
      ? runOutcomeMeta({ ...activeRun, outcome: review.outcome ?? activeRun.outcome }, data.historical)
      : outcomeMeta(review.outcome);
    rHead.append(rTitleWrap, el("span", om.text, "outcome-pill " + om.cls));
    mainPanel.append(rHead);

    const rBody = el("div", undefined, "panel-body");
    const summaryText = review.summary || review.conclusion || review.note;
    if (typeof summaryText === "string" && summaryText.trim()) {
      rBody.append(el("p", summaryText.trim(), "review-summary-text"));
    }

    const metricCards = extractReviewMetrics(review);
    if (metricCards.length) {
      const grid = el("div", undefined, "metrics-grid");
      for (const card of metricCards) {
        const box = el("div", undefined, "metric-card");
        box.append(el("span", card.label, "metric-label"), el("strong", card.value, "metric-value"));
        if (card.sub) box.append(el("span", card.sub, "metric-sub"));
        grid.append(box);
      }
      rBody.append(grid);
    } else {
      rBody.append(el("p", "复盘记录中暂无结构化指标字段。", "panel-hint"));
    }
    mainPanel.append(rBody);
    frag.append(mainPanel);

    // Suggestions + Omissions two-column section
    const twoCol = el("div", undefined, "review-two-col");

    // Suggestions
    const sugPanel = el("section", undefined, "panel");
    sugPanel.setAttribute("aria-labelledby", "review-sug-title");
    const sugHead = el("div", undefined, "panel-head");
    const sugTitle = el("h2", "下轮改进建议");
    sugTitle.id = "review-sug-title";
    const suggestions = extractSuggestions(review);
    sugHead.append(sugTitle, el("span", suggestions.length + " 条", "panel-hint"));
    sugPanel.append(sugHead);

    const sugBody = el("div", undefined, "panel-body");
    if (!suggestions.length) {
      const empty = el("div", undefined, "empty-state");
      empty.append(
        el("strong", "暂无需要特别调整的建议"),
        el("span", "本轮未触发延迟、未确认交接或状态缺失类提醒。")
      );
      sugBody.append(empty);
    } else {
      const ol = el("ol", undefined, "suggestion-list");
      suggestions.forEach((item, idx) => {
        const li = el("li", undefined, "suggestion-item");
        li.append(el("span", String(idx + 1), "suggestion-index"));
        const content = el("div", undefined, "suggestion-content");
        if (item.title) content.append(el("p", item.title, "suggestion-title"));
        if (item.detail) content.append(el("p", item.detail, "suggestion-detail"));
        if (item.tag) content.append(el("span", item.tag, "meta-chip"));
        li.append(content);
        ol.append(li);
      });
      sugBody.append(ol);
    }
    sugPanel.append(sugBody);
    twoCol.append(sugPanel);

    // Omissions / Gaps
    const omPanel = el("section", undefined, "panel");
    omPanel.setAttribute("aria-labelledby", "review-om-title");
    const omHead = el("div", undefined, "panel-head");
    const omTitle = el("h2", "记录缺口与核对项");
    omTitle.id = "review-om-title";
    const rawOmissions = Array.isArray(review.omissions)
      ? review.omissions
      : (Array.isArray(review.gaps) ? review.gaps : []);
    omHead.append(omTitle, el("span", rawOmissions.length ? rawOmissions.length + " 项" : "记录完整", "panel-hint"));
    omPanel.append(omHead);

    const omBody = el("div", undefined, "panel-body");
    if (!rawOmissions.length) {
      const empty = el("div", undefined, "empty-state");
      empty.append(
        el("strong", "未发现记录缺口"),
        el("span", "时间边界、成员状态闭合与交接确认均无异常记录。")
      );
      omBody.append(empty);
    } else {
      const ul = el("ul", undefined, "omission-list");
      for (const omItem of rawOmissions) {
        const li = el("li", undefined, "omission-item");
        if (typeof omItem === "string") {
          li.append(el("p", omItem, "omission-title"));
        } else if (omItem && typeof omItem === "object") {
          const code = omItem.code || omItem.type || omItem.kind || "";
          const label = omItem.message || omItem.label
            || (Object.hasOwn(OMISSION_LABELS, code) ? OMISSION_LABELS[code] : (code || "待核对项"));
          const head = el("div", undefined, "omission-head");
          head.append(el("span", label, "omission-title"));
          if (typeof omItem.count === "number") {
            head.append(el("span", omItem.count + " 处", "meta-chip warn mono"));
          }
          li.append(head);

          const evWrap = el("div", undefined, "omission-evidence");
          if (Array.isArray(omItem.event_ids)) {
            for (const eid of omItem.event_ids) evWrap.append(el("span", "事件 #" + eid, "meta-chip mono"));
          }
          if (Array.isArray(omItem.members)) {
            for (const mName of omItem.members) evWrap.append(createActorButton(String(mName), "om-member"));
          }
          if (Array.isArray(omItem.task_ids)) {
            for (const tid of omItem.task_ids) evWrap.append(el("span", "任务 #" + tid, "meta-chip mono"));
          }
          if (evWrap.childNodes.length) li.append(evWrap);
        }
        ul.append(li);
      }
      omBody.append(ul);
    }
    omPanel.append(omBody);
    twoCol.append(omPanel);
    frag.append(twoCol);

    // Per-member timing breakdown (factual only, from review.members.details)
    const memberDetails = review.members && Array.isArray(review.members.details) ? review.members.details : [];
    if (memberDetails.length) {
      const detPanel = el("section", undefined, "panel");
      detPanel.setAttribute("aria-labelledby", "review-member-timing");
      const dHead = el("div", undefined, "panel-head");
      const dTitle = el("h2", "成员状态与等待阻塞明细");
      dTitle.id = "review-member-timing";
      dHead.append(dTitle, el("span", "仅按已记录时间戳统计，缺失项保留「未测得」", "panel-hint"));
      detPanel.append(dHead);

      const tWrap = el("div", undefined, "table-wrap");
      const table = el("table", undefined, "mini-table");
      const thead = el("thead");
      const hr = el("tr");
      for (const label of ["成员", "终态", "等待时长", "阻塞时长"]) {
        const th = el("th", label);
        th.scope = "col";
        hr.append(th);
      }
      thead.append(hr);
      table.append(thead);

      const tbody = el("tbody");
      for (const row of memberDetails) {
        if (!row || typeof row !== "object") continue;
        const tr = el("tr");
        const nameTd = el("td");
        nameTd.append(row.name ? createActorButton(String(row.name), "rev-member") : el("span", "—"));
        const stTd = el("td");
        stTd.append(statusPill(row.state, RECORDED_STATE_LABELS[normalizeState(row.state)]));
        const waitTd = el("td", formatDurationMs(row.waiting_ms), "time-text");
        const blkTd = el("td", formatDurationMs(row.blocked_ms), "time-text");
        tr.append(nameTd, stTd, waitTd, blkTd);
        tbody.append(tr);
      }
      table.append(tbody);
      tWrap.append(table);
      detPanel.append(tWrap);
      frag.append(detPanel);
    }

    // Catch-all for any extra dynamic fields on review
    const knownTopKeys = new Set([
      "schema_version", "run_id", "title", "outcome", "started_at_ms", "finished_at_ms",
      "wall_clock_ms", "members", "handoffs", "omissions", "gaps", "recommendations",
      "suggestions", "next_steps", "actions", "evidence", "metrics", "summary", "conclusion", "note",
    ]);
    const extraEntries = Object.entries(review).filter(([k, v]) => {
      if (knownTopKeys.has(k)) return false;
      if (v === null || v === undefined || v === "") return false;
      if (Array.isArray(v) && !v.length) return false;
      return true;
    });
    if (extraEntries.length) {
      const extraPanel = el("section", undefined, "panel");
      const exHead = el("div", undefined, "panel-head");
      exHead.append(el("h2", "补充复盘字段"), el("span", "动态扩展内容", "panel-hint"));
      extraPanel.append(exHead);

      const exBody = el("div", undefined, "panel-body");
      const dl = el("dl", undefined, "extra-dl");
      for (const [key, val] of extraEntries) {
        dl.append(
          el("dt", Object.hasOwn(METRIC_LABELS, key) ? METRIC_LABELS[key] : key),
          el("dd", formatMetricValue(key, val))
        );
      }
      exBody.append(dl);
      extraPanel.append(exBody);
      frag.append(extraPanel);
    }

    return frag;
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

    function addField(label, value, extraNode) {
      const wrap = el("div", undefined, "detail-field");
      wrap.append(el("dt", label));
      const dd = el("dd", value);
      if (extraNode) dd.append(" ", extraNode);
      wrap.append(dd);
      dl.append(wrap);
    }

    addField("任务", member.task || "尚无任务说明");
    if (member.dependency) addField("依赖 / 下一步", dependencyLabel(member.dependency));

    const recent = publicMemberMessage(member);
    if (recent) {
      addField("最近公开消息", recent.text, timeNode(recent.time, recent.id));
    }

    const modelText = [
      member.model,
      member.reasoningEffort ? "推理档位 " + member.reasoningEffort : null,
    ].filter(Boolean).join(" · ");
    addField("成员 ID", member.name);
    if (member.source === "codex") addField("来源", "Codex");
    if (modelText) addField("模型与推理档位", modelText);

    const last = memberLastTime(member);
    const stampText = last.time ? formatDateTime(last.time) : (last.id ? "事件 #" + last.id : "—");
    addField("最近更新", stampText);
    workSec.append(dl);
    body.append(workSec);

    // Section 2: Real Directed Peers
    const peersSec = el("section", undefined, "inspector-section");
    const relatedEdges = data.edges.filter(e => e.from === member.name || e.to === member.name);
    peersSec.append(el("h3", "交接与消息（" + relatedEdges.length + "）"));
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
        const summary = el("span", edgeKindSummary(edge.kinds) + " ×" + edge.count, "meta-chip mono");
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
    evSec.append(el("h3", "相关时间线（" + relatedEvents.length + "）"));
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
    else if (app.activeView === "review") content = renderReviewView();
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
    updateRunMeta();
    updateSummaryCounters();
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
      updateChromeStatus();
      if (!displayedSnapshot()) renderStage();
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
      <div id="stage" class="stage" role="tabpanel"></div>
      <aside id="inspector" class="inspector" aria-label="成员详情" hidden></aside>
    </main>
  </div>
  <script>{SCRIPT}</script>
</body>
</html>
""".encode("utf-8")


__all__ = ("HTML", "SCRIPT", "STYLE")
