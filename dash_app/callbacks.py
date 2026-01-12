# callbacks.py
# Dashboard callbacks and interactivity
# Medical Dashboard - Cabinet Médical

import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Input, Output, callback

# Data path
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                         "data", "analytics", "fact_visits.csv")

# Color palette
COLORS = {
    "primary": "#3498db",
    "success": "#27ae60",
    "danger": "#e74c3c",
    "warning": "#f39c12",
    "info": "#9b59b6",
    "teal": "#1abc9c"
}

STATUT_COLORS = {
    "Réalisé": COLORS["success"],
    "Annulé": COLORS["danger"],
    "NoShow": COLORS["warning"]
}

def load_data():
    """Load and prepare data from CSV."""
    try:
        df = pd.read_csv(DATA_PATH)
        df["date_rdv"] = pd.to_datetime(df["date_rdv"], errors="coerce")
        df["montant"] = pd.to_numeric(df["montant"], errors="coerce").fillna(0)
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()

def filter_data(df, start_date, end_date, statut, ville, paiement):
    """Apply filters to dataframe."""
    if df.empty:
        return df
    
    filtered = df.copy()
    
    # Date filter
    if start_date and end_date:
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)
        filtered = filtered[(filtered["date_rdv"] >= start) & (filtered["date_rdv"] <= end)]
    
    # Statut filter
    if statut and len(statut) > 0:
        filtered = filtered[filtered["statut"].isin(statut)]
    
    # Ville filter
    if ville and len(ville) > 0:
        filtered = filtered[filtered["ville"].isin(ville)]
    
    # Paiement filter
    if paiement and len(paiement) > 0:
        filtered = filtered[filtered["mode_paiement"].isin(paiement)]
    
    return filtered

def empty_figure(title="Aucune donnée"):
    """Create an empty figure with message."""
    fig = go.Figure()
    fig.add_annotation(
        text=title,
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
        height=300
    )
    return fig

def register_callbacks(app):
    """Register all callbacks for the dashboard."""
    
    @app.callback(
        [
            Output("kpi-total", "children"),
            Output("kpi-realise", "children"),
            Output("kpi-annule", "children"),
            Output("kpi-noshow", "children"),
            Output("kpi-patients", "children"),
            Output("kpi-revenue", "children"),
            Output("chart-rdv-jour", "figure"),
            Output("chart-statut-pie", "figure"),
            Output("chart-revenue-mois", "figure"),
            Output("chart-top-motifs", "figure")
        ],
        [
            Input("filter-date-range", "start_date"),
            Input("filter-date-range", "end_date"),
            Input("filter-statut", "value"),
            Input("filter-ville", "value"),
            Input("filter-paiement", "value")
        ]
    )
    def update_dashboard(start_date, end_date, statut, ville, paiement):
        """Update all dashboard components based on filters."""
        
        # Load and filter data
        df = load_data()
        filtered = filter_data(df, start_date, end_date, statut, ville, paiement)
        
        # Calculate KPIs
        total_rdv = len(filtered)
        rdv_realise = len(filtered[filtered["statut"] == "Réalisé"]) if not filtered.empty else 0
        rdv_annule = len(filtered[filtered["statut"] == "Annulé"]) if not filtered.empty else 0
        rdv_noshow = len(filtered[filtered["statut"] == "NoShow"]) if not filtered.empty else 0
        patients_uniques = filtered["patient_id"].nunique() if not filtered.empty else 0
        
        # Revenue only for "Réalisé" status
        realise_df = filtered[filtered["statut"] == "Réalisé"] if not filtered.empty else pd.DataFrame()
        chiffre_affaires = realise_df["montant"].sum() if not realise_df.empty else 0
        
        # Format KPIs
        kpi_total = f"{total_rdv:,}".replace(",", " ")
        kpi_realise = f"{rdv_realise:,}".replace(",", " ")
        kpi_annule = f"{rdv_annule:,}".replace(",", " ")
        kpi_noshow = f"{rdv_noshow:,}".replace(",", " ")
        kpi_patients = f"{patients_uniques:,}".replace(",", " ")
        kpi_revenue = f"{chiffre_affaires:,.0f} DH".replace(",", " ")
        
        # Chart 1: RDV by day (line chart)
        if not filtered.empty:
            rdv_jour = filtered.groupby(filtered["date_rdv"].dt.date).size().reset_index(name="count")
            rdv_jour.columns = ["date", "count"]
            fig_rdv_jour = px.line(
                rdv_jour, x="date", y="count",
                title="📈 Évolution des RDV par jour",
                labels={"date": "Date", "count": "Nombre de RDV"}
            )
            fig_rdv_jour.update_traces(line_color=COLORS["primary"], line_width=2)
            fig_rdv_jour.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                height=300,
                margin=dict(l=40, r=20, t=50, b=40),
                xaxis=dict(gridcolor="#eee"),
                yaxis=dict(gridcolor="#eee")
            )
        else:
            fig_rdv_jour = empty_figure("Aucun RDV pour cette période")
        
        # Chart 2: Statut distribution (pie chart)
        if not filtered.empty:
            statut_dist = filtered["statut"].value_counts().reset_index()
            statut_dist.columns = ["statut", "count"]
            colors = [STATUT_COLORS.get(s, "#95a5a6") for s in statut_dist["statut"]]
            fig_statut = px.pie(
                statut_dist, values="count", names="statut",
                title="📊 Répartition par statut",
                color_discrete_sequence=colors
            )
            fig_statut.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                height=300,
                margin=dict(l=20, r=20, t=50, b=20)
            )
            fig_statut.update_traces(textposition="inside", textinfo="percent+label")
        else:
            fig_statut = empty_figure("Aucune donnée de statut")
        
        # Chart 3: Revenue by month (bar chart)
        if not realise_df.empty:
            realise_df = realise_df.copy()
            realise_df["month"] = realise_df["date_rdv"].dt.to_period("M").astype(str)
            revenue_mois = realise_df.groupby("month")["montant"].sum().reset_index()
            revenue_mois.columns = ["month", "revenue"]
            fig_revenue = px.bar(
                revenue_mois, x="month", y="revenue",
                title="💰 Chiffre d'affaires par mois",
                labels={"month": "Mois", "revenue": "Montant (DH)"}
            )
            fig_revenue.update_traces(marker_color=COLORS["teal"])
            fig_revenue.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                height=300,
                margin=dict(l=40, r=20, t=50, b=40),
                xaxis=dict(gridcolor="#eee"),
                yaxis=dict(gridcolor="#eee")
            )
        else:
            fig_revenue = empty_figure("Aucun revenu pour cette période")
        
        # Chart 4: Top 10 motifs (horizontal bar)
        if not filtered.empty and "motif" in filtered.columns:
            top_motifs = filtered["motif"].value_counts().head(10).reset_index()
            top_motifs.columns = ["motif", "count"]
            top_motifs = top_motifs.sort_values("count", ascending=True)
            fig_motifs = px.bar(
                top_motifs, x="count", y="motif",
                orientation="h",
                title="🩺 Top 10 motifs de consultation",
                labels={"count": "Nombre", "motif": "Motif"}
            )
            fig_motifs.update_traces(marker_color=COLORS["info"])
            fig_motifs.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                height=300,
                margin=dict(l=120, r=20, t=50, b=40),
                xaxis=dict(gridcolor="#eee"),
                yaxis=dict(gridcolor="#eee")
            )
        else:
            fig_motifs = empty_figure("Aucun motif disponible")
        
        return (
            kpi_total, kpi_realise, kpi_annule, kpi_noshow, 
            kpi_patients, kpi_revenue,
            fig_rdv_jour, fig_statut, fig_revenue, fig_motifs
        )
