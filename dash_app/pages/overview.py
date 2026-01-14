# pages/overview.py
# Overview Page - Main KPIs and Charts
# Medical Dashboard - Cabinet Médical

from dash import html, dcc, callback, Input, Output, register_page
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from data_loader import load_data, filter_data, COLORS, STATUT_COLORS
from components import create_kpi_card, create_chart_card, empty_figure, style_figure, format_number

# Register this page
register_page(__name__, path="/", name="Vue d'ensemble", title="Dashboard - Vue d'ensemble")

def layout():
    """Overview page layout."""
    return html.Div([
        # Page Title
        html.H2([
            html.I(className="fa-solid fa-chart-line", style={"marginRight": "12px"}),
            "Vue d'ensemble"
        ], className="section-title"),
        
        # KPIs Section
        html.Div([
            create_kpi_card("kpi-total", "Total RDV", "fa-regular fa-calendar", COLORS["primary"]),
            create_kpi_card("kpi-realise", "RDV Réalisés", "fa-solid fa-circle-check", COLORS["success"]),
            create_kpi_card("kpi-annule", "Annulations", "fa-solid fa-circle-xmark", COLORS["danger"]),
            create_kpi_card("kpi-noshow", "No-Show", "fa-solid fa-triangle-exclamation", COLORS["warning"]),
            create_kpi_card("kpi-patients", "Patients Uniques", "fa-solid fa-user-group", COLORS["info"]),
            create_kpi_card("kpi-revenue", "Chiffre d'Affaires", "fa-solid fa-coins", COLORS["secondary"])
        ], className="kpi-grid"),
        
        # Charts Row 1 - Activity
        html.Div([
            create_chart_card("chart-rdv-jour"),
            create_chart_card("chart-statut-pie")
        ], className="charts-grid"),
        
        # Charts Row 2 - Revenue & Insights
        html.Div([
            create_chart_card("chart-revenue-mois"),
            create_chart_card("chart-top-motifs")
        ], className="charts-grid")
        
    ], className="page-content")

# Callbacks
@callback(
    [
        Output("kpi-total", "children"),
        Output("kpi-realise", "children"),
        Output("kpi-annule", "children"),
        Output("kpi-noshow", "children"),
        Output("kpi-patients", "children"),
        Output("kpi-revenue", "children")
    ],
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_kpis(start_date, end_date, statut, ville, paiement):
    """Update KPI values."""
    df = load_data()
    filtered = filter_data(df, start_date, end_date, statut, ville, paiement)
    
    total_rdv = len(filtered)
    rdv_realise = len(filtered[filtered["statut"] == "Réalisé"]) if not filtered.empty else 0
    rdv_annule = len(filtered[filtered["statut"] == "Annulé"]) if not filtered.empty else 0
    rdv_noshow = len(filtered[filtered["statut"] == "NoShow"]) if not filtered.empty else 0
    patients_uniques = filtered["patient_id"].nunique() if not filtered.empty else 0
    
    realise_df = filtered[filtered["statut"] == "Réalisé"] if not filtered.empty else pd.DataFrame()
    chiffre_affaires = realise_df["montant"].sum() if not realise_df.empty else 0
    
    return (
        format_number(total_rdv),
        format_number(rdv_realise),
        format_number(rdv_annule),
        format_number(rdv_noshow),
        format_number(patients_uniques),
        format_number(chiffre_affaires, " DH")
    )

@callback(
    Output("chart-rdv-jour", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_rdv_chart(start_date, end_date, statut, ville, paiement):
    """Update RDV chart with weekly aggregation and 7-day moving average."""
    df = load_data()
    filtered = filter_data(df, start_date, end_date, statut, ville, paiement)
    
    if filtered.empty:
        return empty_figure("Aucun RDV pour cette période")
    
    # Daily aggregation
    rdv_jour = filtered.groupby(filtered["date_rdv"].dt.date).size().reset_index(name="count")
    rdv_jour.columns = ["date", "count"]
    rdv_jour["date"] = pd.to_datetime(rdv_jour["date"])
    rdv_jour = rdv_jour.sort_values("date")
    
    # Calculate 7-day moving average
    rdv_jour["ma_7"] = rdv_jour["count"].rolling(window=7, min_periods=1).mean()
    
    # Weekly aggregation (Monday start)
    rdv_jour["week"] = rdv_jour["date"].dt.to_period("W-MON").dt.start_time
    rdv_week = rdv_jour.groupby("week")["count"].sum().reset_index()
    rdv_week.columns = ["week", "count"]
    
    # Create figure with both weekly bars and moving average line
    fig = go.Figure()
    
    # Weekly bars
    fig.add_trace(go.Bar(
        x=rdv_week["week"],
        y=rdv_week["count"],
        name="RDV par semaine",
        marker_color=COLORS["primary"],
        marker_line_width=0,
        opacity=0.85,
        hovertemplate="<b>Semaine du %{x|%d/%m/%Y}</b><br>%{y} rendez-vous<extra></extra>"
    ))
    
    # 7-day moving average line
    fig.add_trace(go.Scatter(
        x=rdv_jour["date"],
        y=rdv_jour["ma_7"],
        name="Moyenne mobile 7 jours",
        mode="lines",
        line=dict(color=COLORS["danger"], width=2.5, shape="spline"),
        hovertemplate="<b>%{x|%d/%m/%Y}</b><br>Moyenne: %{y:.1f}<extra></extra>"
    ))
    
    return style_figure(fig, title="Évolution des rendez-vous")

@callback(
    Output("chart-statut-pie", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_statut_chart(start_date, end_date, statut, ville, paiement):
    """Update status distribution pie chart."""
    df = load_data()
    filtered = filter_data(df, start_date, end_date, statut, ville, paiement)
    
    if filtered.empty:
        return empty_figure("Aucune donnée de statut")
    
    statut_dist = filtered["statut"].value_counts().reset_index()
    statut_dist.columns = ["statut", "count"]
    colors = [STATUT_COLORS.get(s, COLORS["gray"]) for s in statut_dist["statut"]]
    
    fig = go.Figure(data=[go.Pie(
        labels=statut_dist["statut"],
        values=statut_dist["count"],
        hole=0.55,
        marker_colors=colors,
        textposition="inside",
        textinfo="percent",
        textfont=dict(size=13, color="white", family="Inter, sans-serif"),
        hovertemplate="<b>%{label}</b><br>%{value} rendez-vous<br>%{percent}<extra></extra>",
        sort=False
    )])
    
    # Add center annotation
    total_count = statut_dist["count"].sum()
    fig.add_annotation(
        text=f"<b>{total_count}</b><br><span style='font-size:11px;color:#5A6A7E'>Total</span>",
        x=0.5, y=0.5,
        font=dict(size=20, color="#1A2332", family="Inter, sans-serif"),
        showarrow=False
    )
    
    fig.update_layout(
        title=dict(
            text="Répartition par statut",
            font=dict(size=14, color="#1A2332", family="Inter, sans-serif"),
            x=0.01, xanchor="left"
        ),
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=340,
        margin=dict(l=25, r=25, t=50, b=25),
        font=dict(family="Inter, sans-serif"),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5,
            font=dict(size=11, color="#5A6A7E")
        )
    )
    return fig

@callback(
    Output("chart-revenue-mois", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_revenue_chart(start_date, end_date, statut, ville, paiement):
    """Update revenue by month chart."""
    df = load_data()
    filtered = filter_data(df, start_date, end_date, statut, ville, paiement)
    realise_df = filtered[filtered["statut"] == "Réalisé"] if not filtered.empty else pd.DataFrame()
    
    if realise_df.empty:
        return empty_figure("Aucun revenu pour cette période")
    
    realise_df = realise_df.copy()
    revenue_mois = realise_df.groupby("month_year")["montant"].sum().reset_index()
    revenue_mois.columns = ["month", "revenue"]
    
    fig = go.Figure(data=[go.Bar(
        x=revenue_mois["month"],
        y=revenue_mois["revenue"],
        marker_color=COLORS["secondary"],
        marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>%{y:,.0f} DH<extra></extra>",
        text=revenue_mois["revenue"].apply(lambda x: f"{x/1000:.0f}k" if x >= 1000 else f"{x:.0f}"),
        textposition="outside",
        textfont=dict(size=10, color="#5A6A7E")
    )])
    
    fig.update_layout(
        xaxis_title="",
        yaxis_title="Montant (DH)",
        yaxis_tickformat=",.0f"
    )
    
    return style_figure(fig, title="Chiffre d'affaires mensuel")

@callback(
    Output("chart-top-motifs", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_motifs_chart(start_date, end_date, statut, ville, paiement):
    """Update top motifs chart."""
    df = load_data()
    filtered = filter_data(df, start_date, end_date, statut, ville, paiement)
    
    if filtered.empty or "motif" not in filtered.columns:
        return empty_figure("Aucun motif disponible")
    
    top_motifs = filtered["motif"].value_counts().head(8).reset_index()
    top_motifs.columns = ["motif", "count"]
    top_motifs = top_motifs.sort_values("count", ascending=True)
    
    # Create gradient colors based on value
    max_val = top_motifs["count"].max()
    colors = [f"rgba(30, 136, 229, {0.4 + 0.6 * (v / max_val)})" for v in top_motifs["count"]]
    
    fig = go.Figure(data=[go.Bar(
        x=top_motifs["count"],
        y=top_motifs["motif"],
        orientation="h",
        marker_color=colors,
        marker_line_width=0,
        text=top_motifs["count"],
        textposition="outside",
        textfont=dict(size=11, color="#5A6A7E"),
        hovertemplate="<b>%{y}</b><br>%{x} consultations<extra></extra>"
    )])
    
    fig.update_layout(
        margin=dict(l=10, r=50, t=50, b=40),
        xaxis_title="",
        yaxis_title="",
        yaxis=dict(tickfont=dict(size=11))
    )
    
    return style_figure(fig, title="Principaux motifs de consultation")
