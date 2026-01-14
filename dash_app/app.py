# app.py
import os
import sys
from dash import Dash, html, dcc, page_container, page_registry

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data_loader import get_filter_options

# External stylesheets - Font Awesome & Google Fonts
FA_CSS = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css"
GOOGLE_FONTS = "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap"

app = Dash(
    __name__,
    use_pages=True,
    suppress_callback_exceptions=True,
    external_stylesheets=[FA_CSS, GOOGLE_FONTS],
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}]
)

app.title = "Cabinet Médical - Dashboard"
filter_opts = get_filter_options()

# Icon mapping for navigation - Professional medical icons
NAV_ICONS = {
    "/": "fa-solid fa-chart-line",
    "/patients": "fa-solid fa-user-group",
    "/qualite": "fa-solid fa-clipboard-check"
}

def serve_layout():
    return html.Div([
        # === LEFT SIDEBAR ===
        html.Aside([
            # Logo Area
            html.Div([
                html.I(className="fa-solid fa-stethoscope logo-icon"),
                html.H1("Cabinet Médical", className="logo-text")
            ], className="sidebar-header"),
            
            # Navigation Links
            html.Nav([
                dcc.Link([
                    html.I(className=NAV_ICONS.get(page["path"], "fa-solid fa-circle")),
                    html.Span(page["name"])
                ], href=page["path"], className="nav-link")
                for page in page_registry.values()
            ], className="sidebar-nav")
        ], className="sidebar"),

        # === MAIN CONTENT WRAPPER ===
        html.Main([
            # --- Top Filter Bar ---
            html.Header([
                html.Div([
                    # Date Filter
                    html.Div([
                        html.Label([
                            html.I(className="fa-regular fa-calendar-days"),
                            " Période"
                        ], className="filter-label"),
                        dcc.DatePickerRange(
                            id="filter-date-range",
                            start_date=filter_opts["min_date"],
                            end_date=filter_opts["max_date"],
                            display_format="DD/MM/YYYY",
                            style={"width": "100%"}
                        )
                    ], className="filter-item"),

                    # Statut Filter
                    html.Div([
                        html.Label([
                            html.I(className="fa-solid fa-circle-check"),
                            " Statut"
                        ], className="filter-label"),
                        dcc.Dropdown(
                            id="filter-statut",
                            options=filter_opts["statut"],
                            multi=True,
                            placeholder="Tous les statuts"
                        )
                    ], className="filter-item"),

                    # Ville Filter
                    html.Div([
                        html.Label([
                            html.I(className="fa-solid fa-location-dot"),
                            " Ville"
                        ], className="filter-label"),
                        dcc.Dropdown(
                            id="filter-ville",
                            options=filter_opts["ville"],
                            multi=True,
                            placeholder="Toutes les villes"
                        )
                    ], className="filter-item"),

                    # Paiement Filter
                    html.Div([
                        html.Label([
                            html.I(className="fa-regular fa-credit-card"),
                            " Paiement"
                        ], className="filter-label"),
                        dcc.Dropdown(
                            id="filter-paiement",
                            options=filter_opts["paiement"],
                            multi=True,
                            placeholder="Mode de paiement"
                        )
                    ], className="filter-item"),
                    
                ], className="filters-row")
            ], className="top-bar"),

            # --- Page Content Injection ---
            html.Div(
                page_container,
                className="page-container-wrapper"
            )

        ], className="content-wrapper")

    ], className="app-container")

app.layout = serve_layout

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8050)