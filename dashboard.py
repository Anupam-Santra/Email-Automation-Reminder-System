# =============================================================================
# dashboard.py - Enterprise-Level Dash Dashboard
# Email Automation & Reminder System
# =============================================================================

import dash
from dash import dcc, html, dash_table, Input, Output, State, ctx, no_update
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import base64
import io
import os
from datetime import datetime

# ── Internal modules ──────────────────────────────────────────────────────────
from src.contact_manager   import load_contacts, add_contact, delete_contact, search_contacts
from src.reminder_manager  import (load_reminders, add_reminder, delete_reminder,
                                    update_reminder_status, get_reminders_summary,
                                    REMINDER_TYPES, PRIORITY_LEVELS)
from src.template_engine   import list_templates, save_template
from src.scheduler         import run_all_pending, is_scheduler_running
from src.report_generator  import load_report, get_report_summary, clear_report
from src.config            import DASHBOARD_HOST, DASHBOARD_PORT, DASHBOARD_DEBUG

# =============================================================================
# APP INIT
# =============================================================================
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap",
        "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css",
    ],
    suppress_callback_exceptions=True,
    title="AutoMail — Enterprise Reminder System",
)
server = app.server

# =============================================================================
# THEME DEFINITIONS
# =============================================================================
DARK_THEME = {
    "--bg-primary"    : "#0A0D14",
    "--bg-secondary"  : "#111827",
    "--bg-card"       : "#151E2D",
    "--bg-card-hover" : "#1C2B40",
    "--border-color"  : "#1E3A5F",
    "--text-primary"  : "#E8EDF5",
    "--text-secondary": "#8FA3BF",
    "--text-muted"    : "#4A6080",
    "--accent-blue"   : "#2563EB",
    "--accent-cyan"   : "#06B6D4",
    "--accent-green"  : "#10B981",
    "--accent-amber"  : "#F59E0B",
    "--accent-red"    : "#EF4444",
    "--accent-purple" : "#8B5CF6",
    "--sidebar-bg"    : "#0D1520",
    "--table-header"  : "#0F1E30",
    "--input-bg"      : "#0D1823",
    "--shadow"        : "0 4px 24px rgba(0,0,0,0.5)",
    "--plotly-bg"     : "#151E2D",
    "--plotly-paper"  : "#151E2D",
    "--plotly-font"   : "#8FA3BF",
    "--plotly-grid"   : "#1E3A5F",
}

LIGHT_THEME = {
    "--bg-primary"    : "#F0F4FA",
    "--bg-secondary"  : "#E8EEF8",
    "--bg-card"       : "#FFFFFF",
    "--bg-card-hover" : "#F5F8FF",
    "--border-color"  : "#D1DDF0",
    "--text-primary"  : "#0F1C2E",
    "--text-secondary": "#4A6080",
    "--text-muted"    : "#8FA3BF",
    "--accent-blue"   : "#2563EB",
    "--accent-cyan"   : "#0891B2",
    "--accent-green"  : "#059669",
    "--accent-amber"  : "#D97706",
    "--accent-red"    : "#DC2626",
    "--accent-purple" : "#7C3AED",
    "--sidebar-bg"    : "#1B2B45",
    "--table-header"  : "#EEF2FF",
    "--input-bg"      : "#F8FAFF",
    "--shadow"        : "0 4px 24px rgba(37,99,235,0.08)",
    "--plotly-bg"     : "#FFFFFF",
    "--plotly-paper"  : "#FFFFFF",
    "--plotly-font"   : "#4A6080",
    "--plotly-grid"   : "#E8EEF8",
}

# =============================================================================
# GLOBAL CSS
# =============================================================================
GLOBAL_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }

body {
    font-family: 'DM Sans', sans-serif;
    background: var(--bg-primary);
    color: var(--text-primary);
    transition: background 0.3s ease, color 0.3s ease;
    min-height: 100vh;
}

:root {
    --bg-primary: #0A0D14; --bg-secondary: #111827; --bg-card: #151E2D;
    --bg-card-hover: #1C2B40; --border-color: #1E3A5F;
    --text-primary: #E8EDF5; --text-secondary: #8FA3BF; --text-muted: #4A6080;
    --accent-blue: #2563EB; --accent-cyan: #06B6D4; --accent-green: #10B981;
    --accent-amber: #F59E0B; --accent-red: #EF4444; --accent-purple: #8B5CF6;
    --sidebar-bg: #0D1520; --table-header: #0F1E30; --input-bg: #0D1823;
    --shadow: 0 4px 24px rgba(0,0,0,0.5);
}

/* ── SCROLLBAR ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg-secondary); }
::-webkit-scrollbar-thumb { background: var(--border-color); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--accent-blue); }

/* ── SIDEBAR ── */
.sidebar {
    width: 240px; min-height: 100vh; background: var(--sidebar-bg);
    border-right: 1px solid var(--border-color); padding: 0;
    position: fixed; top: 0; left: 0; z-index: 100;
    display: flex; flex-direction: column;
    transition: background 0.3s ease;
}
.sidebar-logo {
    padding: 24px 20px 20px;
    border-bottom: 1px solid var(--border-color);
}
.sidebar-logo .logo-icon {
    width: 40px; height: 40px; background: var(--accent-blue);
    border-radius: 10px; display: flex; align-items: center; justify-content: center;
    font-size: 18px; color: white; margin-bottom: 10px;
}
.sidebar-logo h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 18px; font-weight: 700; color: var(--text-primary);
    letter-spacing: -0.3px;
}
.sidebar-logo p { font-size: 11px; color: var(--text-muted); margin-top: 2px; }

.nav-section { padding: 16px 12px 8px; }
.nav-label { font-size: 10px; font-weight: 600; color: var(--text-muted);
    letter-spacing: 1.2px; text-transform: uppercase; padding: 0 8px; margin-bottom: 6px; }
.nav-item {
    display: flex; align-items: center; gap: 10px;
    padding: 10px 12px; border-radius: 8px; cursor: pointer;
    color: var(--text-secondary); font-size: 13px; font-weight: 500;
    transition: all 0.2s ease; margin-bottom: 2px; text-decoration: none;
}
.nav-item:hover { background: var(--bg-card); color: var(--text-primary); }
.nav-item.active {
    background: linear-gradient(135deg, var(--accent-blue) 0%, #1D4ED8 100%);
    color: white; box-shadow: 0 4px 12px rgba(37,99,235,0.35);
}
.nav-item i { width: 16px; text-align: center; font-size: 14px; }
.nav-badge {
    margin-left: auto; background: var(--accent-red); color: white;
    font-size: 10px; padding: 2px 6px; border-radius: 10px; font-weight: 700;
}

/* ── TOPBAR ── */
.topbar {
    height: 64px; background: var(--bg-secondary);
    border-bottom: 1px solid var(--border-color);
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 28px; position: sticky; top: 0; z-index: 50;
}
.topbar-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 20px; font-weight: 700; color: var(--text-primary);
}
.topbar-right { display: flex; align-items: center; gap: 16px; }

/* ── THEME TOGGLE ── */
.theme-toggle {
    width: 52px; height: 28px; background: var(--border-color);
    border-radius: 14px; position: relative; cursor: pointer;
    transition: background 0.3s ease; border: none; outline: none;
}
.theme-toggle.light { background: var(--accent-blue); }
.theme-toggle-knob {
    position: absolute; top: 4px; left: 4px;
    width: 20px; height: 20px; background: white;
    border-radius: 50%; transition: transform 0.3s ease;
    display: flex; align-items: center; justify-content: center; font-size: 10px;
}
.theme-toggle.light .theme-toggle-knob { transform: translateX(24px); }

/* ── MAIN CONTENT ── */
.main-content {
    margin-left: 240px; min-height: 100vh;
    background: var(--bg-primary); transition: background 0.3s ease;
}
.page-content { padding: 28px; }

/* ── METRIC CARDS ── */
.metric-card {
    background: var(--bg-card); border: 1px solid var(--border-color);
    border-radius: 14px; padding: 22px; position: relative; overflow: hidden;
    transition: all 0.25s ease; box-shadow: var(--shadow);
}
.metric-card:hover { transform: translateY(-2px); border-color: var(--accent-blue); }
.metric-card::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0;
    height: 3px; background: linear-gradient(90deg, var(--accent-blue), var(--accent-cyan));
}
.metric-card.green::before { background: linear-gradient(90deg, var(--accent-green), #34D399); }
.metric-card.amber::before { background: linear-gradient(90deg, var(--accent-amber), #FCD34D); }
.metric-card.red::before   { background: linear-gradient(90deg, var(--accent-red), #F87171); }
.metric-card.purple::before { background: linear-gradient(90deg, var(--accent-purple), #A78BFA); }

.metric-icon {
    width: 44px; height: 44px; border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 18px; margin-bottom: 14px;
}
.metric-icon.blue   { background: rgba(37,99,235,0.15); color: var(--accent-blue); }
.metric-icon.green  { background: rgba(16,185,129,0.15); color: var(--accent-green); }
.metric-icon.amber  { background: rgba(245,158,11,0.15); color: var(--accent-amber); }
.metric-icon.red    { background: rgba(239,68,68,0.15); color: var(--accent-red); }
.metric-icon.purple { background: rgba(139,92,246,0.15); color: var(--accent-purple); }
.metric-icon.cyan   { background: rgba(6,182,212,0.15); color: var(--accent-cyan); }

.metric-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 32px; font-weight: 700; color: var(--text-primary); line-height: 1;
}
.metric-label { font-size: 12px; color: var(--text-muted); margin-top: 6px; text-transform: uppercase;
    letter-spacing: 0.8px; font-weight: 500; }

/* ── CARDS ── */
.card {
    background: var(--bg-card); border: 1px solid var(--border-color);
    border-radius: 14px; padding: 24px; box-shadow: var(--shadow);
    transition: background 0.3s ease;
}
.card-header {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 20px; padding-bottom: 14px;
    border-bottom: 1px solid var(--border-color);
}
.card-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 15px; font-weight: 600; color: var(--text-primary);
}
.card-subtitle { font-size: 12px; color: var(--text-muted); margin-top: 2px; }

/* ── BUTTONS ── */
.btn-primary {
    background: linear-gradient(135deg, var(--accent-blue) 0%, #1D4ED8 100%);
    color: white; border: none; border-radius: 8px;
    padding: 10px 20px; font-size: 13px; font-weight: 600;
    cursor: pointer; transition: all 0.2s ease; display: inline-flex;
    align-items: center; gap: 8px; letter-spacing: 0.2px;
}
.btn-primary:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(37,99,235,0.4);
}
.btn-success {
    background: linear-gradient(135deg, var(--accent-green) 0%, #059669 100%);
    color: white; border: none; border-radius: 8px;
    padding: 10px 20px; font-size: 13px; font-weight: 600;
    cursor: pointer; transition: all 0.2s ease; display: inline-flex;
    align-items: center; gap: 8px;
}
.btn-success:hover { transform: translateY(-1px); box-shadow: 0 6px 20px rgba(16,185,129,0.4); }
.btn-danger {
    background: linear-gradient(135deg, var(--accent-red) 0%, #DC2626 100%);
    color: white; border: none; border-radius: 8px;
    padding: 8px 16px; font-size: 12px; font-weight: 600; cursor: pointer;
    transition: all 0.2s ease; display: inline-flex; align-items: center; gap: 6px;
}
.btn-danger:hover { transform: translateY(-1px); box-shadow: 0 4px 14px rgba(239,68,68,0.4); }
.btn-outline {
    background: transparent; color: var(--text-secondary);
    border: 1px solid var(--border-color); border-radius: 8px;
    padding: 10px 20px; font-size: 13px; font-weight: 500;
    cursor: pointer; transition: all 0.2s ease; display: inline-flex;
    align-items: center; gap: 8px;
}
.btn-outline:hover { border-color: var(--accent-blue); color: var(--accent-blue); }

/* ── INPUTS ── */
.form-input {
    width: 100%; background: var(--input-bg); border: 1px solid var(--border-color);
    border-radius: 8px; padding: 10px 14px; color: var(--text-primary);
    font-size: 13px; font-family: 'DM Sans', sans-serif;
    transition: border-color 0.2s ease; outline: none;
}
.form-input:focus { border-color: var(--accent-blue); box-shadow: 0 0 0 3px rgba(37,99,235,0.15); }
.form-label {
    display: block; font-size: 12px; font-weight: 600;
    color: var(--text-secondary); margin-bottom: 6px; letter-spacing: 0.3px;
}
.form-group { margin-bottom: 16px; }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.form-row-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; }

/* ── STATUS BADGES ── */
.badge {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 4px 10px; border-radius: 20px; font-size: 11px; font-weight: 600;
}
.badge-sent    { background: rgba(16,185,129,0.15); color: var(--accent-green); }
.badge-failed  { background: rgba(239,68,68,0.15); color: var(--accent-red); }
.badge-pending { background: rgba(245,158,11,0.15); color: var(--accent-amber); }
.badge-dryrun  { background: rgba(6,182,212,0.15); color: var(--accent-cyan); }
.badge-cancelled { background: rgba(139,92,246,0.15); color: var(--accent-purple); }

/* ── PRIORITY BADGES ── */
.priority-high   { color: var(--accent-red); font-weight: 600; font-size: 12px; }
.priority-medium { color: var(--accent-amber); font-weight: 600; font-size: 12px; }
.priority-low    { color: var(--accent-green); font-weight: 600; font-size: 12px; }

/* ── TABLE ── */
.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.data-table th {
    background: var(--table-header); color: var(--text-secondary);
    font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.8px;
    padding: 12px 16px; text-align: left; border-bottom: 1px solid var(--border-color);
}
.data-table td {
    padding: 13px 16px; border-bottom: 1px solid var(--border-color);
    color: var(--text-primary); transition: background 0.15s ease;
}
.data-table tr:hover td { background: var(--bg-card-hover); }
.data-table tr:last-child td { border-bottom: none; }

/* ── ALERT / TOAST ── */
.alert {
    padding: 14px 18px; border-radius: 10px; font-size: 13px;
    font-weight: 500; display: flex; align-items: center; gap: 10px;
    margin-bottom: 16px;
}
.alert-success {
    background: rgba(16,185,129,0.12); border: 1px solid rgba(16,185,129,0.3);
    color: var(--accent-green);
}
.alert-error {
    background: rgba(239,68,68,0.12); border: 1px solid rgba(239,68,68,0.3);
    color: var(--accent-red);
}
.alert-info {
    background: rgba(37,99,235,0.12); border: 1px solid rgba(37,99,235,0.3);
    color: var(--accent-blue);
}
.alert-warning {
    background: rgba(245,158,11,0.12); border: 1px solid rgba(245,158,11,0.3);
    color: var(--accent-amber);
}

/* ── PREVIEW BOX ── */
.preview-box {
    background: var(--bg-secondary); border: 1px solid var(--border-color);
    border-radius: 10px; padding: 20px; font-family: 'Courier New', monospace;
    font-size: 12px; color: var(--text-secondary); white-space: pre-wrap;
    max-height: 300px; overflow-y: auto; line-height: 1.7;
}

/* ── SECTION TABS ── */
.tab-row { display: flex; gap: 4px; background: var(--bg-secondary);
    padding: 4px; border-radius: 10px; margin-bottom: 20px; }
.tab-btn {
    flex: 1; padding: 9px 16px; border: none; border-radius: 8px;
    font-size: 12px; font-weight: 600; cursor: pointer;
    background: transparent; color: var(--text-secondary);
    transition: all 0.2s ease;
}
.tab-btn.active { background: var(--bg-card); color: var(--text-primary);
    box-shadow: 0 2px 8px rgba(0,0,0,0.2); }

/* ── SCHEDULER STATUS ── */
.scheduler-status {
    display: flex; align-items: center; gap: 8px;
    font-size: 12px; font-weight: 600;
}
.status-dot {
    width: 8px; height: 8px; border-radius: 50%;
    animation: pulse 2s infinite;
}
.status-dot.running { background: var(--accent-green); }
.status-dot.stopped { background: var(--accent-red); animation: none; }
@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.5; transform: scale(1.3); }
}

/* ── DRY RUN BANNER ── */
.dry-run-banner {
    background: linear-gradient(135deg, rgba(6,182,212,0.15), rgba(37,99,235,0.1));
    border: 1px solid rgba(6,182,212,0.3); border-radius: 10px;
    padding: 12px 18px; display: flex; align-items: center; gap: 10px;
    font-size: 13px; color: var(--accent-cyan); font-weight: 500;
    margin-bottom: 20px;
}

/* ── DIVIDER ── */
.divider { border: none; border-top: 1px solid var(--border-color); margin: 20px 0; }
"""

# =============================================================================
# HELPERS
# =============================================================================
def _dd_options(lst):
    return [{"label": x, "value": x} for x in lst]

def _contact_options():
    df = load_contacts()
    if df.empty:
        return []
    return [{"label": f"{r['name']} ({r['email']})", "value": r["id"]} for _, r in df.iterrows()]

def _render_status_badge(status):
    cls_map = {"Sent": "badge-sent", "Failed": "badge-failed",
               "Pending": "badge-pending", "Dry-Run": "badge-dryrun", "Cancelled": "badge-cancelled"}
    icon_map = {"Sent": "fa-check-circle", "Failed": "fa-times-circle",
                "Pending": "fa-clock", "Dry-Run": "fa-flask", "Cancelled": "fa-ban"}
    cls  = cls_map.get(status, "badge-pending")
    icon = icon_map.get(status, "fa-question-circle")
    return html.Span([html.I(className=f"fa-solid {icon}"), f" {status}"], className=f"badge {cls}")

def _render_priority_badge(priority):
    cls = f"priority-{priority.lower()}" if priority else ""
    icons = {"High": "▲", "Medium": "●", "Low": "▼"}
    return html.Span(f"{icons.get(priority,'')} {priority}", className=cls)


# =============================================================================
# CHART BUILDERS
# =============================================================================
def _donut_chart(values, labels, colors, title=""):
    fig = go.Figure(go.Pie(
        values=values, labels=labels,
        hole=0.65,
        marker=dict(colors=colors, line=dict(color="rgba(0,0,0,0)", width=0)),
        textinfo="none",
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Share: %{percent}<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        showlegend=True,
        legend=dict(font=dict(size=11, color="#8FA3BF"), orientation="v",
                    x=1.05, y=0.5, bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=10, r=80, t=10, b=10),
        height=200,
        annotations=[dict(text=f"<b>{sum(values)}</b>", x=0.5, y=0.5,
                          font_size=22, showarrow=False, font_color="#E8EDF5")],
    )
    return fig


def _bar_chart(categories, values, color="#2563EB"):
    fig = go.Figure(go.Bar(
        x=categories, y=values,
        marker=dict(
            color=values,
            colorscale=[[0, "#1E3A5F"], [1, color]],
            line=dict(width=0),
        ),
        hovertemplate="<b>%{x}</b><br>Count: %{y}<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=10, b=10), height=220,
        xaxis=dict(showgrid=False, color="#8FA3BF", tickfont=dict(size=11)),
        yaxis=dict(showgrid=True, gridcolor="#1E3A5F", color="#8FA3BF", tickfont=dict(size=11)),
    )
    return fig


# =============================================================================
# PAGE BUILDERS
# =============================================================================
def _page_overview():
    rs = get_reminders_summary()
    rp = get_report_summary()
    contacts_df = load_contacts()
    total_contacts = len(contacts_df) if not contacts_df.empty else 0

    # Charts
    status_vals   = [rs["pending"], rs["sent"], rs["failed"]]
    status_labels = ["Pending", "Sent", "Failed"]
    status_colors = ["#F59E0B", "#10B981", "#EF4444"]

    by_type_df = load_reminders()
    type_cats, type_vals = [], []
    if not by_type_df.empty:
        grp = by_type_df.groupby("reminder_type").size().sort_values(ascending=False)
        type_cats = list(grp.index)
        type_vals = list(grp.values)

    return html.Div([
        # ── DRY RUN BANNER ──
        html.Div([
            html.I(className="fa-solid fa-flask"),
            html.Span("DRY-RUN MODE ACTIVE — No real emails will be sent. "
                      "All operations are simulated and logged safely.", style={"flex": 1}),
            html.Span("Safe Mode ✓", style={"fontWeight": "700", "color": "var(--accent-green)"}),
        ], className="dry-run-banner"),

        # ── METRIC CARDS ──
        html.Div([
            _metric_card("Total Contacts",  total_contacts,    "fa-users",          "blue",   ""),
            _metric_card("Total Reminders", rs["total"],       "fa-bell",           "purple", "purple"),
            _metric_card("Pending",         rs["pending"],     "fa-clock",          "amber",  "amber"),
            _metric_card("Sent",            rs["sent"],        "fa-paper-plane",    "green",  "green"),
            _metric_card("Failed",          rs["failed"],      "fa-times-circle",   "red",    "red"),
            _metric_card("Dry-Run Done",    rp["dry_run"],     "fa-flask",          "blue",   ""),
        ], style={"display": "grid", "gridTemplateColumns": "repeat(6,1fr)", "gap": "16px", "marginBottom": "24px"}),

        # ── CHARTS ROW ──
        html.Div([
            html.Div([
                html.Div([
                    html.Div([
                        html.Div("Status Distribution", className="card-title"),
                        html.Div("Current reminder states", className="card-subtitle"),
                    ]),
                ], className="card-header"),
                dcc.Graph(figure=_donut_chart(
                    [v if v > 0 else 0 for v in status_vals],
                    status_labels, status_colors
                ), config={"displayModeBar": False}),
            ], className="card", style={"flex": "1"}),

            html.Div([
                html.Div([
                    html.Div([
                        html.Div("Reminders by Type", className="card-title"),
                        html.Div("Volume breakdown across categories", className="card-subtitle"),
                    ]),
                ], className="card-header"),
                dcc.Graph(figure=_bar_chart(type_cats, type_vals),
                          config={"displayModeBar": False}),
            ], className="card", style={"flex": "2"}),
        ], style={"display": "flex", "gap": "20px", "marginBottom": "24px"}),

        # ── RECENT REMINDERS TABLE ──
        html.Div([
            html.Div([
                html.Div([
                    html.Div("Recent Reminders", className="card-title"),
                    html.Div("Latest scheduled reminder activity", className="card-subtitle"),
                ]),
                html.Span(f"{rs['total']} Total", className="badge badge-pending"),
            ], className="card-header"),
            _reminders_table_view(limit=6),
        ], className="card"),
    ], className="page-content")


def _metric_card(label, value, icon, icon_cls, card_cls):
    return html.Div([
        html.Div([html.I(className=f"fa-solid {icon}")],
                 className=f"metric-icon {icon_cls}"),
        html.Div(str(value), className="metric-value"),
        html.Div(label, className="metric-label"),
    ], className=f"metric-card {card_cls}")


def _reminders_table_view(limit=None):
    df = load_reminders()
    contacts_df = load_contacts()
    if df.empty:
        return html.Div("No reminders found.", style={"color": "var(--text-muted)", "fontSize": "13px"})
    if not contacts_df.empty:
        df = df.merge(contacts_df[["id", "name"]], left_on="contact_id", right_on="id", how="left")
        df["name"] = df["name"].fillna("Unknown")
    else:
        df["name"] = "Unknown"
    if limit:
        df = df.head(limit)
    rows = []
    for _, r in df.iterrows():
        rows.append(html.Tr([
            html.Td(r.get("reminder_id", ""), style={"color": "var(--accent-cyan)", "fontWeight": "600"}),
            html.Td(r.get("name", "")),
            html.Td(r.get("reminder_type", "")),
            html.Td(r.get("subject", ""), style={"maxWidth": "200px", "overflow": "hidden",
                                                   "textOverflow": "ellipsis", "whiteSpace": "nowrap"}),
            html.Td(r.get("scheduled_date", "")),
            html.Td(r.get("scheduled_time", "")),
            html.Td(_render_priority_badge(str(r.get("priority", "")))),
            html.Td(_render_status_badge(str(r.get("status", "Pending")))),
        ]))
    return html.Div(html.Table([
        html.Thead(html.Tr([
            html.Th(h) for h in ["ID", "Contact", "Type", "Subject", "Date", "Time", "Priority", "Status"]
        ])),
        html.Tbody(rows),
    ], className="data-table"), style={"overflowX": "auto"})


# ── CONTACTS PAGE ──────────────────────────────────────────────────────────────
def _page_contacts():
    df = load_contacts()
    return html.Div([
        html.Div([
            html.Div([
                html.Div("Contact Management", className="card-title"),
                html.Div("Add, view, and manage your contact list", className="card-subtitle"),
            ]),
            html.Div(f"{len(df)} Contacts", className="badge badge-dryrun"),
        ], className="card-header", style={"marginBottom": "20px"}),

        # ADD CONTACT FORM
        html.Div([
            html.Div([
                html.Div("Add New Contact", className="card-title"),
            ], className="card-header"),
            html.Div([
                html.Div([
                    html.Div([
                        html.Label("Full Name *", className="form-label"),
                        dcc.Input(id="c-name", placeholder="e.g. Rahul Sharma",
                                  className="form-input", style={"width": "100%"}),
                    ], className="form-group"),
                    html.Div([
                        html.Label("Email Address *", className="form-label"),
                        dcc.Input(id="c-email", placeholder="rahul@company.com",
                                  type="email", className="form-input", style={"width": "100%"}),
                    ], className="form-group"),
                ], style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"}),
                html.Div([
                    html.Div([
                        html.Label("Department", className="form-label"),
                        dcc.Input(id="c-dept", placeholder="e.g. Engineering",
                                  className="form-input", style={"width": "100%"}),
                    ], className="form-group"),
                    html.Div([
                        html.Label("Role", className="form-label"),
                        dcc.Input(id="c-role", placeholder="e.g. Software Developer",
                                  className="form-input", style={"width": "100%"}),
                    ], className="form-group"),
                    html.Div([
                        html.Label("Phone", className="form-label"),
                        dcc.Input(id="c-phone", placeholder="9876543210",
                                  className="form-input", style={"width": "100%"}),
                    ], className="form-group"),
                ], style={"display": "grid", "gridTemplateColumns": "1fr 1fr 1fr", "gap": "16px"}),
                html.Button([html.I(className="fa-solid fa-plus"), " Add Contact"],
                            id="btn-add-contact", className="btn-primary"),
                html.Div(id="contact-add-msg", style={"marginTop": "12px"}),
            ]),
        ], className="card", style={"marginBottom": "20px"}),

        # CONTACTS TABLE
        html.Div([
            html.Div([
                html.Div("All Contacts", className="card-title"),
                dcc.Input(id="contact-search", placeholder="🔍  Search contacts...",
                          className="form-input", style={"width": "260px"}),
            ], className="card-header"),
            html.Div(id="contacts-table-container", children=_build_contacts_table(df)),
        ], className="card"),
    ], className="page-content")


def _build_contacts_table(df):
    if df.empty:
        return html.Div("No contacts found.", style={"color": "var(--text-muted)"})
    rows = []
    for _, r in df.iterrows():
        rows.append(html.Tr([
            html.Td(str(r.get("id", "")), style={"color": "var(--accent-cyan)", "fontWeight": "600"}),
            html.Td(r.get("name", "")),
            html.Td(r.get("email", ""), style={"color": "var(--text-secondary)"}),
            html.Td(r.get("department", "")),
            html.Td(r.get("role", ""), style={"color": "var(--text-muted)"}),
            html.Td(r.get("phone", "")),
            html.Td(
                html.Button([html.I(className="fa-solid fa-trash")],
                            id={"type": "del-contact", "index": int(r["id"])},
                            className="btn-danger",
                            style={"padding": "6px 12px", "fontSize": "11px"}),
            ),
        ]))
    return html.Div(html.Table([
        html.Thead(html.Tr([html.Th(h) for h in ["ID","Name","Email","Dept","Role","Phone","Action"]])),
        html.Tbody(rows),
    ], className="data-table"), style={"overflowX": "auto"})


# ── REMINDERS PAGE ─────────────────────────────────────────────────────────────
def _page_reminders():
    return html.Div([
        # ADD REMINDER FORM
        html.Div([
            html.Div([
                html.Div("Schedule New Reminder", className="card-title"),
            ], className="card-header"),
            html.Div([
                html.Div([
                    html.Div([
                        html.Label("Select Contact *", className="form-label"),
                        dcc.Dropdown(id="r-contact", options=_contact_options(),
                                     placeholder="Choose a contact...",
                                     style={"fontSize": "13px"}),
                    ], className="form-group"),
                    html.Div([
                        html.Label("Reminder Type *", className="form-label"),
                        dcc.Dropdown(id="r-type", options=_dd_options(REMINDER_TYPES),
                                     placeholder="Select type...",
                                     style={"fontSize": "13px"}),
                    ], className="form-group"),
                ], style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"}),
                html.Div([
                    html.Label("Subject *", className="form-label"),
                    dcc.Input(id="r-subject", placeholder="e.g. Q2 Performance Review Due",
                              className="form-input", style={"width": "100%"}),
                ], className="form-group"),
                html.Div([
                    html.Div([
                        html.Label("Scheduled Date *", className="form-label"),
                        dcc.Input(id="r-date", type="date", className="form-input",
                                  style={"width": "100%"}),
                    ], className="form-group"),
                    html.Div([
                        html.Label("Scheduled Time *", className="form-label"),
                        dcc.Input(id="r-time", type="time", value="09:00",
                                  className="form-input", style={"width": "100%"}),
                    ], className="form-group"),
                    html.Div([
                        html.Label("Priority", className="form-label"),
                        dcc.Dropdown(id="r-priority", options=_dd_options(PRIORITY_LEVELS),
                                     value="Medium", style={"fontSize": "13px"}),
                    ], className="form-group"),
                ], style={"display": "grid", "gridTemplateColumns": "1fr 1fr 1fr", "gap": "16px"}),
                html.Div([
                    html.Label("Notes", className="form-label"),
                    dcc.Textarea(id="r-notes", placeholder="Additional notes or instructions...",
                                 className="form-input",
                                 style={"width": "100%", "height": "80px", "resize": "vertical"}),
                ], className="form-group"),
                html.Button([html.I(className="fa-solid fa-bell"), " Schedule Reminder"],
                            id="btn-add-reminder", className="btn-primary"),
                html.Div(id="reminder-add-msg", style={"marginTop": "12px"}),
            ]),
        ], className="card", style={"marginBottom": "20px"}),

        # REMINDERS TABLE
        html.Div([
            html.Div([
                html.Div("All Scheduled Reminders", className="card-title"),
                html.Button([html.I(className="fa-solid fa-rotate-right"), " Refresh"],
                            id="btn-refresh-reminders", className="btn-outline",
                            style={"padding": "8px 16px", "fontSize": "12px"}),
            ], className="card-header"),
            html.Div(id="reminders-table-container", children=_reminders_table_view()),
        ], className="card"),
    ], className="page-content")


# ── EMAIL COMPOSER PAGE ────────────────────────────────────────────────────────
def _page_composer():
    return html.Div([
        html.Div([
            html.Div("Email Composer & Preview", className="card-title"),
            html.Div("Preview personalized emails before sending", className="card-subtitle"),
        ], className="card-header", style={"marginBottom": "20px"}),

        html.Div([
            # LEFT — compose form
            html.Div([
                html.Div([
                    html.Div("Compose Preview", className="card-title"),
                ], className="card-header"),
                html.Div([
                    html.Div([
                        html.Label("Select Contact", className="form-label"),
                        dcc.Dropdown(id="comp-contact", options=_contact_options(),
                                     placeholder="Choose a contact...", style={"fontSize": "13px"}),
                    ], className="form-group"),
                    html.Div([
                        html.Label("Reminder Type", className="form-label"),
                        dcc.Dropdown(id="comp-type", options=_dd_options(REMINDER_TYPES),
                                     placeholder="Select type...", style={"fontSize": "13px"}),
                    ], className="form-group"),
                    html.Button([html.I(className="fa-solid fa-eye"), " Preview Email"],
                                id="btn-preview", className="btn-outline",
                                style={"marginBottom": "12px"}),
                    html.Button([html.I(className="fa-solid fa-paper-plane"), " Send / Simulate Now"],
                                id="btn-send-one", className="btn-primary"),
                    html.Div(id="comp-send-msg", style={"marginTop": "12px"}),
                ]),
            ], className="card", style={"flex": "1"}),

            # RIGHT — preview
            html.Div([
                html.Div([
                    html.Div("Email Preview", className="card-title"),
                    html.Span("Live", className="badge badge-sent"),
                ], className="card-header"),
                html.Div(id="email-preview-box",
                         children=html.Div("Select a contact and type to preview the email.",
                                           style={"color": "var(--text-muted)", "fontSize": "13px"}),
                         className="preview-box"),
            ], className="card", style={"flex": "2"}),
        ], style={"display": "flex", "gap": "20px"}),
    ], className="page-content")


# ── TEMPLATES PAGE ─────────────────────────────────────────────────────────────
def _page_templates():
    templates = list_templates()
    options   = [{"label": t["reminder_type"], "value": t["filename"]} for t in templates]
    first_tmpl = templates[0] if templates else {}

    return html.Div([
        html.Div("Template Editor", className="card-title"),
        html.Div("View and edit email templates for each reminder type", className="card-subtitle",
                 style={"marginBottom": "20px"}),

        html.Div([
            # LEFT — selector
            html.Div([
                html.Div([html.Div("Select Template", className="card-title")], className="card-header"),
                dcc.RadioItems(
                    id="tmpl-selector",
                    options=options,
                    value=first_tmpl.get("filename"),
                    labelStyle={"display": "flex", "alignItems": "center", "gap": "8px",
                                "padding": "10px 12px", "cursor": "pointer",
                                "borderRadius": "8px", "marginBottom": "4px",
                                "fontSize": "13px", "color": "var(--text-secondary)"},
                    inputStyle={"accentColor": "var(--accent-blue)"},
                ),
            ], className="card", style={"flex": "1", "minWidth": "200px"}),

            # RIGHT — editor
            html.Div([
                html.Div([
                    html.Div("Template Content", className="card-title"),
                    html.Button([html.I(className="fa-solid fa-floppy-disk"), " Save Template"],
                                id="btn-save-tmpl", className="btn-success"),
                ], className="card-header"),
                html.Div([
                    html.Div([
                        html.Div("Available placeholders:", className="form-label",
                                 style={"marginBottom": "6px"}),
                        html.Div([
                            html.Span("{name}", className="badge badge-dryrun",
                                      style={"marginRight": "6px"}),
                            html.Span("{subject}", className="badge badge-dryrun",
                                      style={"marginRight": "6px"}),
                            html.Span("{scheduled_date}", className="badge badge-dryrun",
                                      style={"marginRight": "6px"}),
                            html.Span("{scheduled_time}", className="badge badge-dryrun",
                                      style={"marginRight": "6px"}),
                            html.Span("{priority}", className="badge badge-dryrun",
                                      style={"marginRight": "6px"}),
                            html.Span("{notes}", className="badge badge-dryrun"),
                        ], style={"marginBottom": "14px", "flexWrap": "wrap", "display": "flex", "gap": "4px"}),
                    ]),
                    dcc.Textarea(id="tmpl-content",
                                 value=first_tmpl.get("content", ""),
                                 className="form-input",
                                 style={"width": "100%", "height": "340px",
                                        "fontFamily": "'Courier New', monospace",
                                        "fontSize": "12px", "resize": "vertical"}),
                ]),
                html.Div(id="tmpl-save-msg", style={"marginTop": "12px"}),
            ], className="card", style={"flex": "3"}),
        ], style={"display": "flex", "gap": "20px"}),
    ], className="page-content")


# ── SCHEDULER PAGE ─────────────────────────────────────────────────────────────
def _page_scheduler():
    rs = get_reminders_summary()
    return html.Div([
        html.Div([
            html.Div("Scheduler & Automation", className="card-title"),
            html.Div("Trigger, monitor, and control the email dispatch engine", className="card-subtitle"),
        ], className="card-header", style={"marginBottom": "20px"}),

        # CONTROL PANEL
        html.Div([
            html.Div([
                html.Div([
                    html.Div("Dispatch Control", className="card-title"),
                ], className="card-header"),
                html.Div([
                    html.Div([
                        html.Div([
                            html.Div("Pending Reminders", className="metric-label"),
                            html.Div(str(rs["pending"]), className="metric-value",
                                     style={"fontSize": "40px", "color": "var(--accent-amber)"}),
                            html.Div("Ready to process", style={"fontSize": "11px",
                                     "color": "var(--text-muted)", "marginTop": "4px"}),
                        ]),
                        html.Div([
                            html.Div("Already Sent", className="metric-label"),
                            html.Div(str(rs["sent"]), className="metric-value",
                                     style={"fontSize": "40px", "color": "var(--accent-green)"}),
                            html.Div("Completed", style={"fontSize": "11px",
                                     "color": "var(--text-muted)", "marginTop": "4px"}),
                        ]),
                    ], style={"display": "flex", "gap": "40px", "marginBottom": "24px"}),

                    html.Div([
                        html.Button([html.I(className="fa-solid fa-rocket"), " Run All Pending (Dry-Run)"],
                                    id="btn-run-all", className="btn-success",
                                    style={"marginRight": "12px"}),
                        html.Button([html.I(className="fa-solid fa-rotate-right"), " Reset All to Pending"],
                                    id="btn-reset-status", className="btn-outline"),
                    ], style={"marginBottom": "16px"}),
                    html.Div(id="scheduler-run-msg"),
                ]),
            ], className="card"),
        ], style={"marginBottom": "20px"}),

        # DRY RUN LOG RESULTS
        html.Div([
            html.Div([
                html.Div("Run Results", className="card-title"),
                html.Span("Auto-refreshes after run", style={"fontSize": "11px",
                          "color": "var(--text-muted)"}),
            ], className="card-header"),
            html.Div(id="run-results-container",
                     children=html.Div("Click 'Run All Pending' to see results here.",
                                       style={"color": "var(--text-muted)", "fontSize": "13px"})),
        ], className="card"),
    ], className="page-content")


# ── REPORTS PAGE ───────────────────────────────────────────────────────────────
def _page_reports():
    df = load_report()
    rp = get_report_summary()
    return html.Div([
        html.Div([
            html.Div("Reports & Analytics", className="card-title"),
            html.Div("Full email dispatch history and performance metrics", className="card-subtitle"),
        ], className="card-header", style={"marginBottom": "20px"}),

        # SUMMARY METRICS
        html.Div([
            _metric_card("Total Processed", rp["total"],        "fa-envelope",     "blue",   ""),
            _metric_card("Dry-Run Sent",    rp["dry_run"],      "fa-flask",        "green",  "green"),
            _metric_card("Actually Sent",   rp["sent"],         "fa-paper-plane",  "purple", "purple"),
            _metric_card("Failed",          rp["failed"],       "fa-times-circle", "red",    "red"),
        ], style={"display": "grid", "gridTemplateColumns": "repeat(4,1fr)",
                  "gap": "16px", "marginBottom": "24px"}),

        # REPORT TABLE + ACTIONS
        html.Div([
            html.Div([
                html.Div("Email Dispatch Log", className="card-title"),
                html.Div([
                    html.Button([html.I(className="fa-solid fa-download"), " Export CSV"],
                                id="btn-export-csv", className="btn-outline",
                                style={"marginRight": "8px", "padding": "8px 14px", "fontSize": "12px"}),
                    html.Button([html.I(className="fa-solid fa-trash"), " Clear Report"],
                                id="btn-clear-report", className="btn-danger"),
                ], style={"display": "flex", "alignItems": "center"}),
            ], className="card-header"),
            dcc.Download(id="download-report"),
            html.Div(id="clear-report-msg"),
            html.Div(id="report-table-container", children=_build_report_table(df)),
        ], className="card"),
    ], className="page-content")


def _build_report_table(df):
    if df.empty:
        return html.Div(
            [html.I(className="fa-solid fa-inbox",
                    style={"fontSize": "28px", "color": "var(--text-muted)", "marginBottom": "10px"}),
             html.Div("No report data yet. Run the scheduler to generate records.",
                      style={"color": "var(--text-muted)", "fontSize": "13px"})],
            style={"textAlign": "center", "padding": "40px"}
        )
    rows = []
    for _, r in df.iterrows():
        rows.append(html.Tr([
            html.Td(str(r.get("reminder_id", "")), style={"color": "var(--accent-cyan)", "fontWeight": "600"}),
            html.Td(str(r.get("name", ""))),
            html.Td(str(r.get("email", "")), style={"color": "var(--text-secondary)", "fontSize": "12px"}),
            html.Td(str(r.get("reminder_type", ""))),
            html.Td(str(r.get("subject", "")),
                    style={"maxWidth": "180px", "overflow": "hidden",
                           "textOverflow": "ellipsis", "whiteSpace": "nowrap"}),
            html.Td(_render_status_badge(str(r.get("status", "")))),
            html.Td(str(r.get("timestamp", "")), style={"fontSize": "11px", "color": "var(--text-muted)"}),
        ]))
    return html.Div(html.Table([
        html.Thead(html.Tr([html.Th(h) for h in
                            ["ID", "Name", "Email", "Type", "Subject", "Status", "Timestamp"]])),
        html.Tbody(rows),
    ], className="data-table"), style={"overflowX": "auto"})


# =============================================================================
# LAYOUT
# =============================================================================
def _sidebar():
    nav_items = [
        ("overview",   "fa-chart-pie",       "Overview",          "MAIN"),
        ("contacts",   "fa-users",            "Contacts",          None),
        ("reminders",  "fa-bell",             "Reminders",         None),
        ("composer",   "fa-envelope-open-text","Email Composer",   None),
        ("templates",  "fa-file-lines",       "Templates",         "TOOLS"),
        ("scheduler",  "fa-rocket",           "Scheduler",         None),
        ("reports",    "fa-chart-bar",        "Reports",           None),
    ]
    items = []
    current_section = None
    for page_id, icon, label, section in nav_items:
        if section and section != current_section:
            current_section = section
            items.append(html.Div(section, className="nav-label",
                                  style={"paddingTop": "12px"}))
        items.append(
            html.Div([
                html.I(className=f"fa-solid {icon}"),
                html.Span(label),
            ], className="nav-item", id=f"nav-{page_id}",
               **{"data-page": page_id})
        )
    return html.Div([
        html.Div([
            html.Div([html.I(className="fa-solid fa-envelope-circle-check",
                             style={"color": "white", "fontSize": "18px"})],
                     className="logo-icon"),
            html.H1("AutoMail"),
            html.P("Enterprise Reminder System"),
        ], className="sidebar-logo"),
        html.Div(items, className="nav-section", style={"flex": "1"}),
        html.Div([
            html.Hr(className="divider"),
            html.Div([
                html.Div([html.I(className="fa-solid fa-circle-info",
                                 style={"color": "var(--accent-blue)"}),
                          html.Span(" v1.0.0 — Dry-Run Mode",
                                    style={"fontSize": "11px", "color": "var(--text-muted)"})],
                         style={"display": "flex", "alignItems": "center", "gap": "6px"}),
            ], style={"padding": "0 20px 20px"}),
        ]),
    ], className="sidebar")


app.layout = html.Div([
    dcc.Store(id="current-page", data="overview"),
    dcc.Store(id="theme-store", data="dark"),
    dcc.Location(id="url"),

    # DYNAMIC THEME STYLE (CSS variables injected via callback)
    html.Div(id="theme-style-container"),

    # SIDEBAR
    _sidebar(),

    # MAIN
    html.Div([
        # TOPBAR
        html.Div([
            html.Div(id="topbar-title", children="Overview", className="topbar-title"),
            html.Div([
                # THEME TOGGLE
                html.Button([
                    html.Div(id="toggle-knob",
                             children=html.I(className="fa-solid fa-moon"),
                             className="theme-toggle-knob"),
                ], id="theme-toggle-btn", className="theme-toggle",
                   title="Toggle Dark/Light Mode"),
                html.Div([
                    html.Div(className="status-dot running", id="sched-dot"),
                    html.Span("Scheduler Ready", id="sched-label",
                              style={"fontSize": "12px", "color": "var(--text-secondary)"}),
                ], className="scheduler-status"),
            ], className="topbar-right"),
        ], className="topbar"),

        # PAGE CONTENT
        html.Div(id="page-content"),
    ], className="main-content"),

    # INTERVAL for live refresh
    dcc.Interval(id="live-interval", interval=30_000, n_intervals=0),
])


# =============================================================================
# CALLBACKS
# =============================================================================

# ── THEME TOGGLE ──────────────────────────────────────────────────────────────
@app.callback(
    Output("theme-store", "data"),
    Output("theme-toggle-btn", "className"),
    Output("toggle-knob", "children"),
    Input("theme-toggle-btn", "n_clicks"),
    State("theme-store", "data"),
    prevent_initial_call=True,
)
def toggle_theme(n, current):
    if current == "dark":
        return ("light",
                "theme-toggle light",
                html.I(className="fa-solid fa-sun"))
    return ("dark",
            "theme-toggle",
            html.I(className="fa-solid fa-moon"))


@app.callback(
    Output("theme-style-container", "children"),
    Input("theme-store", "data"),
)
def apply_theme(theme):
    t = LIGHT_THEME if theme == "light" else DARK_THEME
    css_vars = "\n".join([f"  {k}: {v};" for k, v in t.items()])
    # Dash-specific overrides
    extra = """
    .Select-control, .Select-menu-outer, .Select-option, .VirtualizedSelectOption {
        background-color: var(--input-bg) !important;
        color: var(--text-primary) !important;
        border-color: var(--border-color) !important;
    }
    .Select-value-label { color: var(--text-primary) !important; }
    .Select--single > .Select-control .Select-value { color: var(--text-primary) !important; }
    .dropdown .Select-control { background: var(--input-bg); }
    textarea, input[type=text], input[type=email], input[type=date], input[type=time] {
        background: var(--input-bg) !important;
        color: var(--text-primary) !important;
        border-color: var(--border-color) !important;
    }
    """
    return html.Style(f":root {{\n{css_vars}\n}}\n{extra}")


# ── NAVIGATION ────────────────────────────────────────────────────────────────
for _pid in ["overview", "contacts", "reminders", "composer", "templates", "scheduler", "reports"]:
    app.clientside_callback(
        f"""
        function(n) {{
            if (!n) return window.dash_clientside.no_update;
            document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
            var el = document.getElementById('nav-{_pid}');
            if (el) el.classList.add('active');
            return '{_pid}';
        }}
        """,
        Output("current-page", "data", allow_duplicate=True),
        Input(f"nav-{_pid}", "n_clicks"),
        prevent_initial_call=True,
    )


@app.callback(
    Output("page-content", "children"),
    Output("topbar-title", "children"),
    Input("current-page", "data"),
    Input("live-interval", "n_intervals"),
)
def render_page(page, _):
    pages = {
        "overview"  : ("Overview",          _page_overview),
        "contacts"  : ("Contact Management","_page_contacts"),
        "reminders" : ("Reminders",         "_page_reminders"),
        "composer"  : ("Email Composer",    "_page_composer"),
        "templates" : ("Template Editor",   "_page_templates"),
        "scheduler" : ("Scheduler",         "_page_scheduler"),
        "reports"   : ("Reports & Analytics","_page_reports"),
    }
    title, builder = pages.get(page, ("Overview", _page_overview))
    if callable(builder):
        content = builder()
    else:
        content = globals()[builder]()
    return content, title


# ── ADD CONTACT ───────────────────────────────────────────────────────────────
@app.callback(
    Output("contact-add-msg", "children"),
    Output("contacts-table-container", "children"),
    Input("btn-add-contact", "n_clicks"),
    State("c-name", "value"), State("c-email", "value"),
    State("c-dept", "value"), State("c-role", "value"),
    State("c-phone", "value"),
    prevent_initial_call=True,
)
def cb_add_contact(n, name, email, dept, role, phone):
    if not name or not email:
        return (html.Div([html.I(className="fa-solid fa-triangle-exclamation"),
                          " Name and Email are required."], className="alert alert-error"),
                _build_contacts_table(load_contacts()))
    ok = add_contact(name or "", email or "", dept or "", role or "", phone or "")
    if ok:
        return (html.Div([html.I(className="fa-solid fa-check-circle"),
                          f" Contact '{name}' added successfully!"], className="alert alert-success"),
                _build_contacts_table(load_contacts()))
    return (html.Div([html.I(className="fa-solid fa-times-circle"),
                      " Failed to add contact."], className="alert alert-error"),
            _build_contacts_table(load_contacts()))


# ── CONTACT SEARCH ────────────────────────────────────────────────────────────
@app.callback(
    Output("contacts-table-container", "children", allow_duplicate=True),
    Input("contact-search", "value"),
    prevent_initial_call=True,
)
def cb_search_contacts(query):
    if not query:
        return _build_contacts_table(load_contacts())
    return _build_contacts_table(search_contacts(query))


# ── ADD REMINDER ──────────────────────────────────────────────────────────────
@app.callback(
    Output("reminder-add-msg", "children"),
    Output("reminders-table-container", "children"),
    Input("btn-add-reminder", "n_clicks"),
    State("r-contact", "value"), State("r-type", "value"),
    State("r-subject", "value"), State("r-date", "value"),
    State("r-time", "value"), State("r-priority", "value"),
    State("r-notes", "value"),
    prevent_initial_call=True,
)
def cb_add_reminder(n, contact_id, r_type, subject, date, time, priority, notes):
    if not all([contact_id, r_type, subject, date]):
        return (html.Div([html.I(className="fa-solid fa-triangle-exclamation"),
                          " Contact, Type, Subject, and Date are required."],
                         className="alert alert-error"),
                _reminders_table_view())
    ok = add_reminder(contact_id, r_type, subject or "", date or "",
                      time or "09:00", priority or "Medium", notes or "")
    if ok:
        return (html.Div([html.I(className="fa-solid fa-check-circle"),
                          " Reminder scheduled successfully!"], className="alert alert-success"),
                _reminders_table_view())
    return (html.Div([html.I(className="fa-solid fa-times-circle"),
                      " Failed to schedule reminder."], className="alert alert-error"),
            _reminders_table_view())


# ── REFRESH REMINDERS ─────────────────────────────────────────────────────────
@app.callback(
    Output("reminders-table-container", "children", allow_duplicate=True),
    Input("btn-refresh-reminders", "n_clicks"),
    prevent_initial_call=True,
)
def cb_refresh_reminders(_):
    return _reminders_table_view()


# ── EMAIL PREVIEW ─────────────────────────────────────────────────────────────
@app.callback(
    Output("email-preview-box", "children"),
    Input("btn-preview", "n_clicks"),
    State("comp-contact", "value"),
    State("comp-type", "value"),
    prevent_initial_call=True,
)
def cb_preview_email(_, contact_id, r_type):
    if not contact_id or not r_type:
        return html.Div("Please select a contact and reminder type.",
                        style={"color": "var(--accent-amber)"})
    from src.contact_manager import get_contact_by_id
    from src.template_engine import load_template, personalize_template
    contact = get_contact_by_id(int(contact_id))
    if not contact:
        return html.Div("Contact not found.", style={"color": "var(--accent-red)"})
    sample_reminder = {
        "subject"        : f"[Preview] {r_type} Notification",
        "scheduled_date" : datetime.now().strftime("%Y-%m-%d"),
        "scheduled_time" : "09:00",
        "priority"       : "High",
        "notes"          : "This is a preview. No actual email is sent.",
        "reminder_type"  : r_type,
    }
    template = load_template(r_type)
    subject, body = personalize_template(template, contact, sample_reminder)
    return html.Div([
        html.Div([
            html.Span("TO: ", style={"color": "var(--text-muted)"}),
            html.Span(f"{contact['name']} <{contact['email']}>",
                      style={"color": "var(--accent-cyan)"}),
        ], style={"marginBottom": "4px"}),
        html.Div([
            html.Span("SUBJECT: ", style={"color": "var(--text-muted)"}),
            html.Span(subject, style={"color": "var(--text-primary)", "fontWeight": "600"}),
        ], style={"marginBottom": "12px"}),
        html.Hr(style={"borderColor": "var(--border-color)", "margin": "8px 0"}),
        html.Pre(body, style={"whiteSpace": "pre-wrap", "margin": "0",
                               "fontSize": "12px", "lineHeight": "1.7"}),
    ])


# ── SEND ONE EMAIL ────────────────────────────────────────────────────────────
@app.callback(
    Output("comp-send-msg", "children"),
    Input("btn-send-one", "n_clicks"),
    State("comp-contact", "value"),
    State("comp-type", "value"),
    prevent_initial_call=True,
)
def cb_send_one(_, contact_id, r_type):
    if not contact_id or not r_type:
        return html.Div("Select contact and type first.", className="alert alert-warning")
    from src.contact_manager import get_contact_by_id
    from src.template_engine import load_template, personalize_template
    from src.email_sender    import send_email
    contact = get_contact_by_id(int(contact_id))
    if not contact:
        return html.Div("Contact not found.", className="alert alert-error")
    sample_reminder = {
        "subject": f"{r_type} — Test Email", "scheduled_date": datetime.now().strftime("%Y-%m-%d"),
        "scheduled_time": "09:00", "priority": "High",
        "notes": "Sent from Email Composer panel (Dry-Run).", "reminder_type": r_type,
    }
    template = load_template(r_type)
    subject, body = personalize_template(template, contact, sample_reminder)
    result = send_email(contact["email"], contact["name"], subject, body, dry_run=True)
    return html.Div([html.I(className="fa-solid fa-flask"),
                     f" [DRY-RUN] Simulated → {contact['email']}"],
                    className="alert alert-info")


# ── TEMPLATE EDITOR ───────────────────────────────────────────────────────────
@app.callback(
    Output("tmpl-content", "value"),
    Input("tmpl-selector", "value"),
    prevent_initial_call=True,
)
def cb_load_template(filename):
    if not filename:
        return ""
    templates = list_templates()
    for t in templates:
        if t["filename"] == filename:
            return t["content"]
    return ""


@app.callback(
    Output("tmpl-save-msg", "children"),
    Input("btn-save-tmpl", "n_clicks"),
    State("tmpl-selector", "value"),
    State("tmpl-content", "value"),
    prevent_initial_call=True,
)
def cb_save_template(_, filename, content):
    if not filename or content is None:
        return html.Div("Nothing to save.", className="alert alert-warning")
    ok = save_template(filename, content)
    if ok:
        return html.Div([html.I(className="fa-solid fa-floppy-disk"),
                         " Template saved successfully!"], className="alert alert-success")
    return html.Div("Failed to save template.", className="alert alert-error")


# ── RUN ALL PENDING ───────────────────────────────────────────────────────────
@app.callback(
    Output("scheduler-run-msg", "children"),
    Output("run-results-container", "children"),
    Input("btn-run-all", "n_clicks"),
    prevent_initial_call=True,
)
def cb_run_all(_):
    results = run_all_pending(dry_run=True)
    if not results:
        return (html.Div([html.I(className="fa-solid fa-circle-info"),
                          " No pending reminders to process."], className="alert alert-info"),
                html.Div("Nothing processed.", style={"color": "var(--text-muted)"}))

    rows = []
    for r in results:
        rows.append(html.Tr([
            html.Td(r.get("reminder_id", ""), style={"color": "var(--accent-cyan)", "fontWeight": "600"}),
            html.Td(r.get("name", "")),
            html.Td(r.get("email", ""), style={"fontSize": "12px", "color": "var(--text-secondary)"}),
            html.Td(r.get("reminder_type", "")),
            html.Td(_render_status_badge(r.get("status", ""))),
            html.Td(r.get("timestamp", ""), style={"fontSize": "11px", "color": "var(--text-muted)"}),
        ]))

    table = html.Div(html.Table([
        html.Thead(html.Tr([html.Th(h) for h in
                            ["ID", "Name", "Email", "Type", "Status", "Timestamp"]])),
        html.Tbody(rows),
    ], className="data-table"), style={"overflowX": "auto"})

    summary = html.Div([
        html.I(className="fa-solid fa-check-circle"),
        f" Processed {len(results)} reminder(s) in Dry-Run mode.",
    ], className="alert alert-success", style={"marginBottom": "16px"})

    return (html.Div([html.I(className="fa-solid fa-rocket"),
                      f" {len(results)} reminder(s) dispatched (Dry-Run)."],
                     className="alert alert-success"),
            html.Div([summary, table]))


# ── RESET STATUS ──────────────────────────────────────────────────────────────
@app.callback(
    Output("scheduler-run-msg", "children", allow_duplicate=True),
    Input("btn-reset-status", "n_clicks"),
    prevent_initial_call=True,
)
def cb_reset_status(_):
    df = load_reminders()
    for _, row in df.iterrows():
        update_reminder_status(row["reminder_id"], "Pending")
    return html.Div([html.I(className="fa-solid fa-rotate-right"),
                     " All reminders reset to Pending status."],
                    className="alert alert-info")


# ── EXPORT REPORT ─────────────────────────────────────────────────────────────
@app.callback(
    Output("download-report", "data"),
    Input("btn-export-csv", "n_clicks"),
    prevent_initial_call=True,
)
def cb_export_report(_):
    df = load_report()
    if df.empty:
        return no_update
    return dcc.send_data_frame(df.to_csv, "email_report.csv", index=False)


# ── CLEAR REPORT ──────────────────────────────────────────────────────────────
@app.callback(
    Output("clear-report-msg", "children"),
    Output("report-table-container", "children"),
    Input("btn-clear-report", "n_clicks"),
    prevent_initial_call=True,
)
def cb_clear_report(_):
    clear_report()
    return (html.Div([html.I(className="fa-solid fa-trash"),
                      " Report cleared successfully."], className="alert alert-warning"),
            _build_report_table(load_report()))


# ── INIT ACTIVE NAV ───────────────────────────────────────────────────────────
app.clientside_callback(
    """
    function(page) {
        document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
        var el = document.getElementById('nav-' + page);
        if (el) el.classList.add('active');
        return window.dash_clientside.no_update;
    }
    """,
    Output("current-page", "data", allow_duplicate=True),
    Input("current-page", "data"),
    prevent_initial_call=True,
)


# =============================================================================
# ENTRY POINT
# =============================================================================
if __name__ == "__main__":
    from src.logger_setup import setup_logging
    import os
    os.makedirs("outputs", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    setup_logging()
    app.run(
        host=DASHBOARD_HOST,
        port=DASHBOARD_PORT,
        debug=DASHBOARD_DEBUG,
    )
