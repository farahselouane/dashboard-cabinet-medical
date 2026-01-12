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
pip install -r dash_app/requirements.txt
```

## Lancement du Dashboard

```bash
python dash_app/app.py
```

Ouvrir le navigateur à l'adresse : **http://127.0.0.1:8050**

## Fonctionnalités du Dashboard

### Filtres
- 📅 **Période** : Sélection de plage de dates
- 📊 **Statut** : Réalisé, Annulé, NoShow (multi-sélection)
- 🏙️ **Ville** : Filtrage par ville (multi-sélection)
- 💳 **Mode de paiement** : Cash, Card, Assurance (multi-sélection)

### Indicateurs (KPIs)
| Indicateur | Description |
|------------|-------------|
| Total RDV | Nombre total de rendez-vous |
| RDV Réalisés | Consultations effectuées |
| Annulations | RDV annulés |
| No-Show | Patients absents |
| Patients Uniques | Nombre de patients distincts |
| Chiffre d'Affaires | Revenus (RDV réalisés uniquement) |

### Graphiques
- 📈 Évolution des RDV par jour
- 🥧 Répartition par statut
- 💰 Chiffre d'affaires par mois
- 🩺 Top 10 motifs de consultation

## Documentation

- [Manuel d'utilisation](docs/manuel_utilisation.md)
- [Architecture](docs/architecture.md)

