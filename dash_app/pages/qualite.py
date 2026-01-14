# pages/qualite.py
# Quality & Performance Analytics Page
# Medical Dashboard - Cabinet Médical

from dash import html, dcc, callback, Input, Output, register_page
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from data_loader import load_data, filter_data, COLORS, STATUT_COLORS, WEEKDAY_ORDER, WEEKDAY_FR
from components import create_kpi_card, create_chart_card, empty_figure, style_figure, format_number, format_percentage

# Register this page
register_page(__name__, path="/qualite", name="Qualité RDV", title="Dashboard - Qualité RDV")

def layout():
    """Quality page layout."""
    return html.Div([
        # Page Title
        html.H2([
            html.I(className="fa-solid fa-clipboard-check", style={"marginRight": "12px"}),
            "Qualité & Performance"
        ], className="section-title"),

        # KPIs Section
        html.Div([
            create_kpi_card("kpi-taux-realise", "Taux Réalisation", "fa-solid fa-circle-check", COLORS["success"]),
            create_kpi_card("kpi-taux-annulation", "Taux Annulation", "fa-solid fa-circle-xmark", COLORS["danger"]),
            create_kpi_card("kpi-taux-noshow", "Taux No-Show", "fa-solid fa-triangle-exclamation", COLORS["warning"]),
            create_kpi_card("kpi-duree-moyenne", "Durée Moyenne", "fa-regular fa-clock", COLORS["info"])
        ], className="kpi-grid"),
        
        # Charts Row 1 - Performance
        html.Div([
            create_chart_card("chart-rdv-weekday"),
            create_chart_card("chart-status-trend")
        ], className="charts-grid"),
        
        # Charts Row 2 - Insights
        html.Div([
            create_chart_card("chart-annulation-motifs"),
            create_chart_card("chart-canal-performance")
        ], className="charts-grid")
        
    ], className="page-content")

# Callbacks
@callback(
    [
        Output("kpi-taux-realise", "children"),
        Output("kpi-taux-annulation", "children"),
        Output("kpi-taux-noshow", "children"),
        Output("kpi-duree-moyenne", "children")
    ],
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_quality_kpis(start_date, end_date, statut, ville, paiement):
    """Update quality KPIs."""
    df = load_data()
    # Don't filter by statut for rate calculations
    filtered = filter_data(df, start_date, end_date, None, ville, paiement)
    
    if filtered.empty:
        return "0%", "0%", "0%", "0 min"
    
    total = len(filtered)
    realise = len(filtered[filtered["statut"] == "Réalisé"])
    annule = len(filtered[filtered["statut"] == "Annulé"])
    noshow = len(filtered[filtered["statut"] == "NoShow"])
    
    taux_realise = (realise / total * 100) if total > 0 else 0
    taux_annulation = (annule / total * 100) if total > 0 else 0
    taux_noshow = (noshow / total * 100) if total > 0 else 0
    
    # Average duration (only for completed visits)
    realise_df = filtered[filtered["statut"] == "Réalisé"]
    duree_moyenne = realise_df["duree_minutes"].mean() if not realise_df.empty else 0
    
    return (
        format_percentage(taux_realise),
        format_percentage(taux_annulation),
        format_percentage(taux_noshow),
        f"{duree_moyenne:.0f} min"
    )

@callback(
    Output("chart-rdv-weekday", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_weekday_chart(start_date, end_date, statut, ville, paiement):
    """Update RDV by weekday chart."""
    df = load_data()
    filtered = filter_data(df, start_date, end_date, statut, ville, paiement)
    
    if filtered.empty:
        return empty_figure("Aucune donnée par jour")
    
    weekday_dist = filtered.groupby("weekday").size().reset_index(name="count")
    weekday_dist["order"] = weekday_dist["weekday"].apply(lambda x: WEEKDAY_ORDER.index(x) if x in WEEKDAY_ORDER else 99)
    weekday_dist = weekday_dist.sort_values("order")
    weekday_dist["jour"] = weekday_dist["weekday"].map(WEEKDAY_FR)
    
    # Gradient colors based on count
    max_val = weekday_dist["count"].max()
    colors = [f"rgba(30, 136, 229, {0.4 + 0.6 * (v / max_val)})" for v in weekday_dist["count"]]
    
    fig = go.Figure(data=[go.Bar(
        x=weekday_dist["jour"],
        y=weekday_dist["count"],
        marker_color=colors,
        marker_line_width=0,
        text=weekday_dist["count"],
        textposition="outside",
        textfont=dict(size=11, color="#5A6A7E"),
        hovertemplate="<b>%{x}</b><br>%{y} rendez-vous<extra></extra>"
    )])
    
    fig.update_layout(
        xaxis_title="",
        yaxis_title="Nombre de RDV"
    )
    
    return style_figure(fig, title="Rendez-vous par jour de la semaine")

@callback(
    Output("chart-status-trend", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_status_trend(start_date, end_date, statut, ville, paiement):
    """Update status trend over time chart."""
    df = load_data()
    # Don't filter by statut to show all trends
    filtered = filter_data(df, start_date, end_date, None, ville, paiement)
    
    if filtered.empty:
        return empty_figure("Aucune tendance disponible")
    
    # Group by month and status
    trend = filtered.groupby(["month_year", "statut"]).size().reset_index(name="count")
    
    fig = go.Figure()
    
    for statut in ["Réalisé", "Annulé", "NoShow"]:
        statut_data = trend[trend["statut"] == statut]
        if not statut_data.empty:
            fig.add_trace(go.Scatter(
                x=statut_data["month_year"],
                y=statut_data["count"],
                name=statut,
                mode="lines+markers",
                line=dict(color=STATUT_COLORS.get(statut, COLORS["gray"]), width=2.5),
                marker=dict(size=7),
                hovertemplate=f"<b>{statut}</b><br>" + "%{x}<br>%{y} rendez-vous<extra></extra>"
            ))
    
    fig.update_layout(
        xaxis_title="",
        yaxis_title="Nombre de RDV"
    )
    
    return style_figure(fig, title="Évolution des statuts par mois")

@callback(
    Output("chart-annulation-motifs", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_annulation_motifs(start_date, end_date, statut, ville, paiement):
    """Update cancellation/noshow by motif chart."""
    df = load_data()
    # Filter for non-completed RDV
    filtered = filter_data(df, start_date, end_date, None, ville, paiement)
    non_realise = filtered[filtered["statut"].isin(["Annulé", "NoShow"])]
    
    if non_realise.empty:
        return empty_figure("Aucune annulation/no-show")
    
    motif_dist = non_realise.groupby(["motif", "statut"]).size().reset_index(name="count")
    motif_totals = motif_dist.groupby("motif")["count"].sum().nlargest(6).index
    motif_dist = motif_dist[motif_dist["motif"].isin(motif_totals)]
    
    fig = go.Figure()
    
    for statut in ["Annulé", "NoShow"]:
        statut_data = motif_dist[motif_dist["statut"] == statut]
        if not statut_data.empty:
            fig.add_trace(go.Bar(
                x=statut_data["motif"],
                y=statut_data["count"],
                name=statut,
                marker_color=STATUT_COLORS.get(statut, COLORS["gray"]),
                marker_line_width=0,
                hovertemplate=f"<b>{statut}</b><br>" + "%{x}<br>%{y} rendez-vous<extra></extra>"
            ))
    
    fig.update_layout(
        barmode="stack",
        xaxis_title="",
        yaxis_title="Nombre",
        xaxis_tickangle=-30
    )
    
    return style_figure(fig, height=360, title="Annulations par motif de RDV")

@callback(
    Output("chart-canal-performance", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_canal_performance(start_date, end_date, statut, ville, paiement):
    """Update performance by booking channel chart."""
    df = load_data()
    filtered = filter_data(df, start_date, end_date, None, ville, paiement)
    
    if filtered.empty or "canal" not in filtered.columns:
        return empty_figure("Aucune donnée par canal")
    
    # Calculate rates per channel
    canal_stats = filtered.groupby("canal").agg({
        "rdv_id": "count",
        "statut": lambda x: (x == "Réalisé").sum()
    }).reset_index()
    canal_stats.columns = ["canal", "total", "realise"]
    canal_stats["taux_realisation"] = (canal_stats["realise"] / canal_stats["total"] * 100).round(1)
    canal_stats = canal_stats.sort_values("taux_realisation", ascending=True)
    
    # Gradient colors based on performance
    colors = [f"rgba(38, 166, 154, {0.4 + 0.6 * (v / 100)})" for v in canal_stats["taux_realisation"]]
    
    fig = go.Figure(data=[go.Bar(
        x=canal_stats["taux_realisation"],
        y=canal_stats["canal"],
        orientation="h",
        marker_color=colors,
        marker_line_width=0,
        text=canal_stats["taux_realisation"].apply(lambda x: f"{x:.1f}%"),
        textposition="outside",
        textfont=dict(size=11, color="#5A6A7E"),
        hovertemplate="<b>%{y}</b><br>Taux: %{x:.1f}%<extra></extra>"
    )])
    
    fig.update_layout(
        xaxis_title="Taux de réalisation (%)",
        yaxis_title="",
        xaxis_range=[0, 105],
        margin=dict(l=10, r=50, t=50, b=40)
    )
    
    return style_figure(fig, title="Performance par canal de réservation")