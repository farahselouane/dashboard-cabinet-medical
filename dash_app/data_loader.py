# data_loader.py
# Centralized data loading and preprocessing
# Medical Dashboard - Cabinet Médical

import os
import pandas as pd

# Data path
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                         "data", "analytics", "fact_visits.csv")

# Cache for loaded data
_cached_data = None

def load_data(force_reload=False):
    """Load and prepare data from CSV with caching."""
    global _cached_data
    
    if _cached_data is not None and not force_reload:
        return _cached_data.copy()
    
    try:
        df = pd.read_csv(DATA_PATH)
        df["date_rdv"] = pd.to_datetime(df["date_rdv"], errors="coerce")
        df["montant"] = pd.to_numeric(df["montant"], errors="coerce").fillna(0)
        df["duree_minutes"] = pd.to_numeric(df["duree_minutes"], errors="coerce").fillna(0)
        df["age"] = pd.to_numeric(df["age"], errors="coerce").fillna(0)
        
        # Add derived columns
        df["weekday"] = df["date_rdv"].dt.day_name()
        df["month_year"] = df["date_rdv"].dt.to_period("M").astype(str)
        
        _cached_data = df
        return df.copy()
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()

def get_filter_options():
    """Get unique values for filters."""
    df = load_data()
    
    options = {
        "min_date": df["date_rdv"].min() if not df.empty else pd.Timestamp.now() - pd.Timedelta(days=365),
        "max_date": df["date_rdv"].max() if not df.empty else pd.Timestamp.now(),
        "statut": [{"label": s, "value": s} for s in df["statut"].dropna().unique()] if "statut" in df.columns else [],
        "ville": [{"label": v, "value": v} for v in sorted(df["ville"].dropna().unique())] if "ville" in df.columns else [],
        "paiement": [{"label": p, "value": p} for p in df["mode_paiement"].dropna().unique()] if "mode_paiement" in df.columns else []
    }
    
    return options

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

# Color palette - Medical Design System
COLORS = {
    "primary": "#1E88E5",      # Medical Blue
    "primary_dark": "#1565C0",
    "secondary": "#26A69A",    # Teal
    "success": "#43A047",      # Green
    "danger": "#E53935",       # Red
    "warning": "#FB8C00",      # Amber
    "info": "#5C6BC0",         # Indigo
    "teal": "#26A69A",         # Teal (alias)
    "dark": "#1A2332",
    "gray": "#8E99A4",
    "light_gray": "#F5F7FA"
}

STATUT_COLORS = {
    "Réalisé": COLORS["success"],
    "Annulé": COLORS["danger"],
    "NoShow": COLORS["warning"]
}

WEEKDAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WEEKDAY_FR = {
    "Monday": "Lundi",
    "Tuesday": "Mardi", 
    "Wednesday": "Mercredi",
    "Thursday": "Jeudi",
    "Friday": "Vendredi",
    "Saturday": "Samedi",
    "Sunday": "Dimanche"
}
