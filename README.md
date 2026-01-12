# Dashboard Cabinet Médical

Tableau de bord décisionnel pour un cabinet médical généraliste.

## Description

Ce projet est un système d'aide à la décision pour un cabinet médical, comprenant :
- Sources de données CSV
- ETL avec Talend
- Dashboard interactif avec Dash/Plotly

## Structure du Projet

```
dashboard-cabinet-medical/
├── data/
│   ├── raw/           # Données brutes (CSV sources)
│   └── analytics/     # Données transformées pour l'analyse
├── talend/            # Jobs ETL Talend
├── dash_app/          # Application Dash
├── scripts/           # Scripts utilitaires
├── docs/              # Documentation
└── presentation/      # Supports de présentation
```

## Installation

```bash
cd dash_app
pip install -r requirements.txt
```

## Utilisation

```bash
python dash_app/app.py
```

## Documentation

- [Manuel d'utilisation](docs/manuel_utilisation.md)
- [Architecture](docs/architecture.md)
