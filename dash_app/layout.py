# layout.py
# Dashboard layout definition
# Medical Dashboard - Cabinet Médical

import os
import pandas as pd
from dash import html, dcc

# Data path
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                         "data", "analytics", "fact_visits.csv")

def load_data():
    """Load and prepare data from CSV."""
    try:
        df = pd.read_csv(DATA_PATH)
        df["date_rdv"] = pd.to_datetime(df["date_rdv"], errors="coerce")
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()

# Inline CSS styles
STYLES = {
    "container": {
        "fontFamily": "Segoe UI, Tahoma, Geneva, Verdana, sans-serif",
        "backgroundColor": "#f5f7fa",
        "minHeight": "100vh",
        "padding": "20px"
    },
    "header": {
        "backgroundColor": "#2c3e50",
        "color": "white",
        "padding": "20px 30px",
        "marginBottom": "20px",
        "borderRadius": "8px",
        "textAlign": "center"
    },
    "filters_container": {
        "display": "grid",
        "gridTemplateColumns": "repeat(auto-fit, minmax(200px, 1fr))",
        "gap": "15px",
        "backgroundColor": "white",
        "padding": "20px",
        "borderRadius": "8px",
        "marginBottom": "20px",
        "boxShadow": "0 2px 4px rgba(0,0,0,0.1)"
    },
    "filter_item": {
        "display": "flex",
        "flexDirection": "column",
        "gap": "5px"
    },
    "filter_label": {
        "fontWeight": "600",
        "color": "#34495e",
        "fontSize": "14px"
    },
    "kpi_grid": {
        "display": "grid",
        "gridTemplateColumns": "repeat(auto-fit, minmax(150px, 1fr))",
        "gap": "15px",
        "marginBottom": "20px"
    },
    "kpi_card": {
        "backgroundColor": "white",
        "padding": "20px",
        "borderRadius": "8px",
        "textAlign": "center",
        "boxShadow": "0 2px 4px rgba(0,0,0,0.1)"
    },
    "kpi_value": {
        "fontSize": "28px",
        "fontWeight": "700",
        "color": "#2c3e50",
        "margin": "0"
    },
    "kpi_label": {
        "fontSize": "13px",
        "color": "#7f8c8d",
        "marginTop": "5px"
    },
    "charts_grid": {
        "display": "grid",
        "gridTemplateColumns": "repeat(auto-fit, minmax(450px, 1fr))",
        "gap": "20px"
    },
    "chart_card": {
        "backgroundColor": "white",
        "padding": "20px",
        "borderRadius": "8px",
        "boxShadow": "0 2px 4px rgba(0,0,0,0.1)"
    }
}

# KPI card colors
KPI_COLORS = {
    "total": "#3498db",
    "realise": "#27ae60",
    "annule": "#e74c3c",
    "noshow": "#f39c12",
    "patients": "#9b59b6",
    "revenue": "#1abc9c"
}

def create_kpi_card(id_prefix, label, color):
    """Create a KPI card component."""
    style = STYLES["kpi_card"].copy()
    style["borderTop"] = f"4px solid {color}"
    return html.Div([
        html.P(id=f"kpi-{id_prefix}", children="0", style=STYLES["kpi_value"]),
        html.P(label, style=STYLES["kpi_label"])
    ], style=style)

def create_layout():
    """Create the dashboard layout."""
    df = load_data()
    
    # Get unique values for filters
    if not df.empty and "date_rdv" in df.columns:
        min_date = df["date_rdv"].min()
        max_date = df["date_rdv"].max()
    else:
        min_date = pd.Timestamp.now() - pd.Timedelta(days=365)
        max_date = pd.Timestamp.now()
    
    statut_options = [{"label": s, "value": s} for s in df["statut"].dropna().unique()] if "statut" in df.columns else []
    ville_options = [{"label": v, "value": v} for v in sorted(df["ville"].dropna().unique())] if "ville" in df.columns else []
    paiement_options = [{"label": p, "value": p} for p in df["mode_paiement"].dropna().unique()] if "mode_paiement" in df.columns else []
    
    return html.Div([
        # Header
        html.Div([
            html.H1("🏥 Dashboard Cabinet Médical", style={"margin": "0"}),
            html.P("Tableau de bord décisionnel - Suivi des rendez-vous et performances", 
                   style={"margin": "10px 0 0 0", "opacity": "0.9"})
        ], style=STYLES["header"]),
        
        # Filters
        html.Div([
            html.Div([
                html.Label("📅 Période", style=STYLES["filter_label"]),
                dcc.DatePickerRange(
                    id="filter-date-range",
                    start_date=min_date,
                    end_date=max_date,
                    display_format="DD/MM/YYYY",
                    style={"width": "100%"}
                )
            ], style=STYLES["filter_item"]),
            
            html.Div([
                html.Label("📊 Statut", style=STYLES["filter_label"]),
                dcc.Dropdown(
                    id="filter-statut",
                    options=statut_options,
                    multi=True,
                    placeholder="Tous les statuts..."
                )
            ], style=STYLES["filter_item"]),
            
            html.Div([
                html.Label("🏙️ Ville", style=STYLES["filter_label"]),
                dcc.Dropdown(
                    id="filter-ville",
                    options=ville_options,
                    multi=True,
                    placeholder="Toutes les villes..."
                )
            ], style=STYLES["filter_item"]),
            
            html.Div([
                html.Label("💳 Mode de paiement", style=STYLES["filter_label"]),
                dcc.Dropdown(
                    id="filter-paiement",
                    options=paiement_options,
                    multi=True,
                    placeholder="Tous les modes..."
                )
            ], style=STYLES["filter_item"])
        ], style=STYLES["filters_container"]),
        
        # KPI Cards
        html.Div([
            create_kpi_card("total", "Total RDV", KPI_COLORS["total"]),
            create_kpi_card("realise", "RDV Réalisés", KPI_COLORS["realise"]),
            create_kpi_card("annule", "Annulations", KPI_COLORS["annule"]),
            create_kpi_card("noshow", "No-Show", KPI_COLORS["noshow"]),
            create_kpi_card("patients", "Patients Uniques", KPI_COLORS["patients"]),
            create_kpi_card("revenue", "Chiffre d'Affaires", KPI_COLORS["revenue"])
        ], style=STYLES["kpi_grid"]),
        
        # Charts
        html.Div([
            html.Div([
                dcc.Graph(id="chart-rdv-jour", config={"displayModeBar": False})
            ], style=STYLES["chart_card"]),
            
            html.Div([
                dcc.Graph(id="chart-statut-pie", config={"displayModeBar": False})
            ], style=STYLES["chart_card"]),
            
            html.Div([
                dcc.Graph(id="chart-revenue-mois", config={"displayModeBar": False})
            ], style=STYLES["chart_card"]),
            
            html.Div([
                dcc.Graph(id="chart-top-motifs", config={"displayModeBar": False})
            ], style=STYLES["chart_card"])
        ], style=STYLES["charts_grid"]),
        
        # Store for data
        dcc.Store(id="data-store")
        
    ], style=STYLES["container"])
