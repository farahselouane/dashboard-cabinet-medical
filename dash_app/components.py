# components.py
# Reusable UI components
# Medical Dashboard - Cabinet Médical

from dash import html, dcc
import plotly.graph_objects as go

# Font Awesome icon mapping
FA_ICONS = {
    "calendar": "fa-regular fa-calendar",
    "check": "fa-solid fa-check-circle",
    "times": "fa-solid fa-times-circle",
    "warning": "fa-solid fa-exclamation-triangle",
    "users": "fa-solid fa-users",
    "money": "fa-solid fa-coins",
    "user-plus": "fa-solid fa-user-plus",
    "chart": "fa-solid fa-chart-bar",
    "clock": "fa-solid fa-clock",
    "percent": "fa-solid fa-percent",
}

def create_kpi_card(card_id, label, icon_key="chart", color="#3498db"):
    """Create a reusable KPI card component with Font Awesome icon."""
    icon_class = FA_ICONS.get(icon_key, icon_key) if icon_key in FA_ICONS else icon_key
    return html.Div([
        html.Div([
            html.Div([
                html.I(className=icon_class)
            ], className="kpi-icon-wrapper", style={"backgroundColor": f"{color}15", "color": color}),
            html.P(id=card_id, children="0", className="kpi-value"),
        ], className="kpi-content"),
        html.P(label, className="kpi-label")
    ], className="kpi-card", style={"borderTopColor": color})

def create_chart_card(graph_id, title=None):
    """Create a chart container card."""
    children = []
    if title:
        children.append(html.H3(title, className="chart-title"))
    children.append(dcc.Graph(id=graph_id, config={"displayModeBar": False}))
    
    return html.Div(children, className="chart-card")

def create_section_title(title, icon_class="fa-solid fa-chart-line"):
    """Create a section title with Font Awesome icon."""
    return html.H2([
        html.I(className=icon_class, style={"marginRight": "10px"}),
        title
    ], className="section-title")

def empty_figure(message="Aucune donnée disponible", height=300):
    """Create an empty figure with a message."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper", yref="paper",
        x=0.5, y=0.5,
        showarrow=False,
        font=dict(size=16, color="#7f8c8d")
    )
    fig.update_layout(
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=height,
        margin=dict(l=20, r=20, t=20, b=20)
    )
    return fig

def style_figure(fig, height=320, title=None):
    """Apply consistent professional styling to a figure."""
    layout_updates = dict(
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=height,
        margin=dict(l=50, r=25, t=45, b=45),
        xaxis=dict(
            gridcolor="rgba(0,0,0,0.06)",
            showgrid=True,
            linecolor="rgba(0,0,0,0.1)",
            tickfont=dict(size=11, color="#666")
        ),
        yaxis=dict(
            gridcolor="rgba(0,0,0,0.06)",
            showgrid=True,
            linecolor="rgba(0,0,0,0.1)",
            tickfont=dict(size=11, color="#666")
        ),
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#2c3e50"),
        title=dict(
            font=dict(size=14, color="#2c3e50", weight="bold"),
            x=0.02,
            xanchor="left"
        ) if title else None,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(255,255,255,0)",
            font=dict(size=11)
        ),
        hoverlabel=dict(
            bgcolor="white",
            font_size=12,
            font_family="Inter, sans-serif"
        )
    )
    if title:
        layout_updates["title_text"] = title
    fig.update_layout(**layout_updates)
    return fig

def format_number(value, suffix=""):
    """Format a number with space as thousand separator."""
    if value is None:
        return "0" + suffix
    return f"{value:,.0f}".replace(",", " ") + suffix

def format_percentage(value):
    """Format a value as percentage."""
    if value is None:
        return "0%"
    return f"{value:.1f}%"
