# components.py
# Reusable UI components
# Medical Dashboard - Cabinet Médical

from dash import html, dcc
import plotly.graph_objects as go

# Font Awesome icon mapping - Professional medical icons
FA_ICONS = {
    "calendar": "fa-regular fa-calendar",
    "calendar-check": "fa-regular fa-calendar-check",
    "check": "fa-solid fa-circle-check",
    "times": "fa-solid fa-circle-xmark",
    "warning": "fa-solid fa-triangle-exclamation",
    "users": "fa-solid fa-user-group",
    "user": "fa-solid fa-user",
    "user-plus": "fa-solid fa-user-plus",
    "money": "fa-solid fa-coins",
    "chart": "fa-solid fa-chart-simple",
    "chart-line": "fa-solid fa-chart-line",
    "clock": "fa-regular fa-clock",
    "percent": "fa-solid fa-percent",
    "hospital": "fa-solid fa-hospital",
    "stethoscope": "fa-solid fa-stethoscope",
    "heart-pulse": "fa-solid fa-heart-pulse",
    "clipboard": "fa-solid fa-clipboard-check",
}

# Medical Design System Colors
DESIGN_COLORS = {
    "primary": "#1E88E5",
    "primary_dark": "#1565C0",
    "primary_light": "#E3F2FD",
    "secondary": "#26A69A",
    "success": "#43A047",
    "success_light": "#E8F5E9",
    "warning": "#FB8C00",
    "warning_light": "#FFF3E0",
    "danger": "#E53935",
    "danger_light": "#FFEBEE",
    "info": "#5C6BC0",
    "info_light": "#E8EAF6",
    "text_primary": "#1A2332",
    "text_secondary": "#5A6A7E",
    "text_muted": "#8E99A4",
    "border": "#E8ECF1",
    "bg_card": "#FFFFFF",
}

def create_kpi_card(card_id, label, icon_key="chart", color="#1E88E5"):
    """Create a professional KPI card component with Font Awesome icon."""
    # Resolve icon class from mapping or use directly
    icon_class = FA_ICONS.get(icon_key, icon_key) if icon_key in FA_ICONS else icon_key
    
    # Generate light background color for icon wrapper
    icon_bg = f"{color}12"  # 12% opacity hex
    
    return html.Div([
        html.Div([
            html.Div([
                html.I(className=icon_class)
            ], className="kpi-icon-wrapper", style={
                "backgroundColor": icon_bg, 
                "color": color
            }),
            html.P(id=card_id, children="0", className="kpi-value"),
        ], className="kpi-content"),
        html.P(label, className="kpi-label")
    ], className="kpi-card", style={"borderTopColor": color})

def create_chart_card(graph_id, title=None):
    """Create a chart container card with consistent styling."""
    children = []
    if title:
        children.append(html.H3(title, className="chart-title"))
    children.append(dcc.Graph(id=graph_id, config={"displayModeBar": False}))
    
    return html.Div(children, className="chart-card")

def create_section_title(title, icon_class="fa-solid fa-chart-line"):
    """Create a section title with Font Awesome icon."""
    return html.H2([
        html.I(className=icon_class, style={"marginRight": "12px"}),
        title
    ], className="section-title")

def empty_figure(message="Aucune donnée disponible", height=320):
    """Create an empty figure with a message - professional styling."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper", yref="paper",
        x=0.5, y=0.5,
        showarrow=False,
        font=dict(size=14, color=DESIGN_COLORS["text_muted"], family="Inter, sans-serif")
    )
    fig.update_layout(
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        plot_bgcolor=DESIGN_COLORS["bg_card"],
        paper_bgcolor=DESIGN_COLORS["bg_card"],
        height=height,
        margin=dict(l=20, r=20, t=20, b=20)
    )
    return fig

def style_figure(fig, height=340, title=None):
    """Apply consistent professional medical styling to a Plotly figure."""
    layout_updates = dict(
        plot_bgcolor=DESIGN_COLORS["bg_card"],
        paper_bgcolor=DESIGN_COLORS["bg_card"],
        height=height,
        margin=dict(l=55, r=25, t=50 if title else 30, b=50),
        xaxis=dict(
            gridcolor="rgba(0, 0, 0, 0.04)",
            showgrid=True,
            gridwidth=1,
            linecolor=DESIGN_COLORS["border"],
            linewidth=1,
            tickfont=dict(size=11, color=DESIGN_COLORS["text_secondary"], family="Inter, sans-serif"),
            title_font=dict(size=12, color=DESIGN_COLORS["text_secondary"], family="Inter, sans-serif"),
            zeroline=False,
        ),
        yaxis=dict(
            gridcolor="rgba(0, 0, 0, 0.04)",
            showgrid=True,
            gridwidth=1,
            linecolor=DESIGN_COLORS["border"],
            linewidth=1,
            tickfont=dict(size=11, color=DESIGN_COLORS["text_secondary"], family="Inter, sans-serif"),
            title_font=dict(size=12, color=DESIGN_COLORS["text_secondary"], family="Inter, sans-serif"),
            zeroline=False,
        ),
        font=dict(family="Inter, -apple-system, sans-serif", size=12, color=DESIGN_COLORS["text_primary"]),
        title=dict(
            font=dict(size=14, color=DESIGN_COLORS["text_primary"], family="Inter, sans-serif"),
            x=0.01,
            xanchor="left",
            y=0.98,
            yanchor="top"
        ) if title else None,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(255, 255, 255, 0)",
            font=dict(size=11, color=DESIGN_COLORS["text_secondary"]),
            itemsizing="constant"
        ),
        hoverlabel=dict(
            bgcolor=DESIGN_COLORS["bg_card"],
            bordercolor=DESIGN_COLORS["border"],
            font_size=12,
            font_family="Inter, sans-serif",
            font_color=DESIGN_COLORS["text_primary"]
        ),
        bargap=0.3,
        bargroupgap=0.1,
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
