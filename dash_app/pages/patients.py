# pages/patients.py
# Patients Analytics Page
# Medical Dashboard - Cabinet Médical

from dash import html, dcc, callback, Input, Output, register_page
import plotly.express as px
import plotly.graph_objects as go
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
            html.I(className="fa-solid fa-user-group", style={"marginRight": "12px"}),
            "Analyses Patients"
        ], className="section-title"),
        
        # KPIs Section
        html.Div([
            create_kpi_card("kpi-patients-total", "Patients Uniques", "fa-solid fa-user-group", COLORS["primary"]),
            create_kpi_card("kpi-patients-new", "Nouveaux Patients", "fa-solid fa-user-plus", COLORS["success"]),
            create_kpi_card("kpi-patients-avg-age", "Âge Moyen", "fa-solid fa-chart-simple", COLORS["info"]),
            create_kpi_card("kpi-patients-rdv-avg", "RDV par Patient", "fa-regular fa-calendar-check", COLORS["secondary"])
        ], className="kpi-grid"),
        
        # Charts Row 1 - Distribution
        html.Div([
            create_chart_card("chart-patients-ville"),
            create_chart_card("chart-patients-sexe")
        ], className="charts-grid"),
        
        # Charts Row 2 - Demographics & Trends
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
    ville_dist = ville_dist.sort_values("patients", ascending=False).head(8)
    
    # Create gradient colors
    max_val = ville_dist["patients"].max()
    colors = [f"rgba(30, 136, 229, {0.4 + 0.6 * (v / max_val)})" for v in ville_dist["patients"]]
    
    fig = go.Figure(data=[go.Bar(
        x=ville_dist["ville"],
        y=ville_dist["patients"],
        marker_color=colors,
        marker_line_width=0,
        text=ville_dist["patients"],
        textposition="outside",
        textfont=dict(size=11, color="#5A6A7E"),
        hovertemplate="<b>%{x}</b><br>%{y} patients<extra></extra>"
    )])
    
    fig.update_layout(
        xaxis_title="",
        yaxis_title="Patients uniques"
    )
    
    return style_figure(fig, title="Répartition par ville")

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
    
    # Professional color scheme for gender
    gender_colors = {"Homme": COLORS["primary"], "Femme": "#E91E63", "Autre": COLORS["gray"]}
    colors = [gender_colors.get(l, COLORS["gray"]) for l in sexe_dist["label"]]
    
    fig = go.Figure(data=[go.Pie(
        labels=sexe_dist["label"],
        values=sexe_dist["count"],
        hole=0.55,
        marker_colors=colors,
        textposition="inside",
        textinfo="percent",
        textfont=dict(size=13, color="white", family="Inter, sans-serif"),
        hovertemplate="<b>%{label}</b><br>%{value} patients<br>%{percent}<extra></extra>",
        sort=False
    )])
    
    # Center annotation
    total = sexe_dist["count"].sum()
    fig.add_annotation(
        text=f"<b>{total}</b><br><span style='font-size:11px;color:#5A6A7E'>Patients</span>",
        x=0.5, y=0.5,
        font=dict(size=18, color="#1A2332", family="Inter, sans-serif"),
        showarrow=False
    )
    
    fig.update_layout(
        title=dict(
            text="Répartition par sexe",
            font=dict(size=14, color="#1A2332", family="Inter, sans-serif"),
            x=0.01, xanchor="left"
        ),
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=340,
        margin=dict(l=20, r=20, t=50, b=30),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.1,
            xanchor="center",
            x=0.5,
            font=dict(size=11, color="#5A6A7E")
        )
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
    
    # Gradient purple colors
    colors = ["#E8EAF6", "#C5CAE9", "#9FA8DA", "#7986CB", "#5C6BC0"]
    bar_colors = [colors[min(i, len(colors)-1)] for i in range(len(age_dist))]
    
    fig = go.Figure(data=[go.Bar(
        x=age_dist["age_group"],
        y=age_dist["count"],
        marker_color=bar_colors,
        marker_line_width=0,
        text=age_dist["count"],
        textposition="outside",
        textfont=dict(size=11, color="#5A6A7E"),
        hovertemplate="<b>%{x}</b><br>%{y} patients<extra></extra>"
    )])
    
    fig.update_layout(
        xaxis_title="Tranche d'âge",
        yaxis_title="Nombre de patients"
    )
    
    return style_figure(fig, title="Répartition par tranche d'âge")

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
    
    fig = go.Figure()
    
    # Area fill
    fig.add_trace(go.Scatter(
        x=trend["month"],
        y=trend["new_patients"],
        fill="tozeroy",
        fillcolor="rgba(67, 160, 71, 0.1)",
        line=dict(color=COLORS["success"], width=2.5),
        mode="lines+markers",
        marker=dict(size=7, color=COLORS["success"]),
        hovertemplate="<b>%{x}</b><br>%{y} nouveaux patients<extra></extra>",
        name="Nouveaux patients"
    ))
    
    fig.update_layout(
        xaxis_title="",
        yaxis_title="Nouveaux patients",
        showlegend=False
    )
    
    return style_figure(fig, title="Évolution des nouveaux patients")
