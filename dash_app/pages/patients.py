# pages/patients.py
# Patients Analytics Page
# Medical Dashboard - Cabinet Médical

from dash import html, dcc, callback, Input, Output, register_page
import plotly.express as px
import pandas as pd

from data_loader import load_data, filter_data, COLORS
from components import create_kpi_card, create_chart_card, empty_figure, style_figure, format_number

# Register this page
register_page(__name__, path="/patients", name="Patients", title="Dashboard - Patients")

def layout():
    """Patients page layout."""
    return html.Div([
        # Page Title
        html.H2([
            html.I(className="fa-solid fa-users", style={"marginRight": "12px"}),
            "Analyses Patients"
        ], className="section-title"),
        
        # KPIs Section
        html.Div([
            create_kpi_card("kpi-patients-total", "Patients Uniques", "fa-solid fa-users", COLORS["primary"]),
            create_kpi_card("kpi-patients-new", "Nouveaux Patients", "fa-solid fa-user-plus", COLORS["success"]),
            create_kpi_card("kpi-patients-avg-age", "Âge Moyen", "fa-solid fa-chart-bar", COLORS["info"]),
            create_kpi_card("kpi-patients-rdv-avg", "RDV/Patient", "fa-regular fa-calendar", COLORS["teal"])
        ], className="kpi-grid"),
        
        # Charts Row 1
        html.Div([
            create_chart_card("chart-patients-ville"),
            create_chart_card("chart-patients-sexe")
        ], className="charts-grid"),
        
        # Charts Row 2
        html.Div([
            create_chart_card("chart-patients-age"),
            create_chart_card("chart-patients-trend")
        ], className="charts-grid")
        
    ], className="page-content")

# Callbacks
@callback(
    [
        Output("kpi-patients-total", "children"),
        Output("kpi-patients-new", "children"),
        Output("kpi-patients-avg-age", "children"),
        Output("kpi-patients-rdv-avg", "children")
    ],
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_patient_kpis(start_date, end_date, statut, ville, paiement):
    """Update patient KPIs."""
    df = load_data()
    filtered = filter_data(df, start_date, end_date, statut, ville, paiement)
    
    if filtered.empty:
        return "0", "0", "0", "0"
    
    # Total unique patients
    total_patients = filtered["patient_id"].nunique()
    
    # New patients (first RDV in period)
    first_rdv = df.groupby("patient_id")["date_rdv"].min().reset_index()
    first_rdv.columns = ["patient_id", "first_date"]
    
    if start_date and end_date:
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)
        new_patients = len(first_rdv[(first_rdv["first_date"] >= start) & (first_rdv["first_date"] <= end)])
    else:
        new_patients = 0
    
    # Average age
    avg_age = filtered.drop_duplicates("patient_id")["age"].mean()
    avg_age = round(avg_age) if pd.notna(avg_age) else 0
    
    # RDV per patient
    rdv_per_patient = len(filtered) / total_patients if total_patients > 0 else 0
    
    return (
        format_number(total_patients),
        format_number(new_patients),
        f"{avg_age} ans",
        f"{rdv_per_patient:.1f}"
    )

@callback(
    Output("chart-patients-ville", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_ville_chart(start_date, end_date, statut, ville, paiement):
    """Update patients by city chart."""
    df = load_data()
    filtered = filter_data(df, start_date, end_date, statut, ville, paiement)
    
    if filtered.empty:
        return empty_figure("Aucune donnée par ville")
    
    # Unique patients per city
    ville_dist = filtered.groupby("ville")["patient_id"].nunique().reset_index()
    ville_dist.columns = ["ville", "patients"]
    ville_dist = ville_dist.sort_values("patients", ascending=False).head(10)
    
    fig = px.bar(
        ville_dist, x="ville", y="patients",
        title="Répartition des patients par ville",
        labels={"ville": "Ville", "patients": "Patients uniques"},
        color="patients",
        color_continuous_scale=["#bdc3c7", COLORS["primary"]]
    )
    fig.update_layout(showlegend=False, coloraxis_showscale=False)
    return style_figure(fig)

@callback(
    Output("chart-patients-sexe", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_sexe_chart(start_date, end_date, statut, ville, paiement):
    """Update patients by sex chart."""
    df = load_data()
    filtered = filter_data(df, start_date, end_date, statut, ville, paiement)
    
    if filtered.empty:
        return empty_figure("Aucune donnée par sexe")
    
    # Unique patients per sex
    sexe_dist = filtered.drop_duplicates("patient_id")["sexe"].value_counts().reset_index()
    sexe_dist.columns = ["sexe", "count"]
    
    sex_labels = {"M": "Homme", "F": "Femme"}
    sexe_dist["label"] = sexe_dist["sexe"].map(sex_labels).fillna(sexe_dist["sexe"])
    
    fig = px.pie(
        sexe_dist, values="count", names="label",
        title="Répartition par sexe",
        color_discrete_sequence=[COLORS["primary"], COLORS["danger"], COLORS["gray"]]
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=320,
        margin=dict(l=20, r=20, t=50, b=20)
    )
    return fig

@callback(
    Output("chart-patients-age", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_age_chart(start_date, end_date, statut, ville, paiement):
    """Update patients by age group chart."""
    df = load_data()
    filtered = filter_data(df, start_date, end_date, statut, ville, paiement)
    
    if filtered.empty:
        return empty_figure("Aucune donnée par tranche d'âge")
    
    # Unique patients per age group
    age_dist = filtered.drop_duplicates("patient_id")["age_group"].value_counts().reset_index()
    age_dist.columns = ["age_group", "count"]
    
    # Order age groups logically
    age_order = ["<18", "18-29", "30-44", "45-59", "60+"]
    age_dist["order"] = age_dist["age_group"].apply(lambda x: age_order.index(x) if x in age_order else 99)
    age_dist = age_dist.sort_values("order")
    
    fig = px.bar(
        age_dist, x="age_group", y="count",
        title="Répartition par tranche d'âge",
        labels={"age_group": "Tranche d'âge", "count": "Patients"},
        color="count",
        color_continuous_scale=["#bdc3c7", COLORS["info"]]
    )
    fig.update_layout(showlegend=False, coloraxis_showscale=False)
    return style_figure(fig)

@callback(
    Output("chart-patients-trend", "figure"),
    [
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-statut", "value"),
        Input("filter-ville", "value"),
        Input("filter-paiement", "value")
    ]
)
def update_trend_chart(start_date, end_date, statut, ville, paiement):
    """Update new patients trend chart."""
    df = load_data()
    
    # Get first RDV for each patient
    first_rdv = df.groupby("patient_id")["date_rdv"].min().reset_index()
    first_rdv.columns = ["patient_id", "first_date"]
    first_rdv["month"] = first_rdv["first_date"].dt.to_period("M").astype(str)
    
    # Filter by date range
    if start_date and end_date:
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)
        first_rdv = first_rdv[(first_rdv["first_date"] >= start) & (first_rdv["first_date"] <= end)]
    
    if first_rdv.empty:
        return empty_figure("Aucun nouveau patient")
    
    trend = first_rdv.groupby("month").size().reset_index(name="new_patients")
    
    fig = px.line(
        trend, x="month", y="new_patients",
        title=" Évolution des nouveaux patients par mois",
        labels={"month": "Mois", "new_patients": "Nouveaux patients"},
        markers=True
    )
    fig.update_traces(line_color=COLORS["success"], line_width=2, marker_size=8)
    return style_figure(fig)
