# Architecture du Projet

## Vue d'ensemble

Le projet Dashboard Cabinet Médical est une solution décisionnelle complète comprenant trois couches principales :

```
┌─────────────────────────────────────────────────────────────────┐
│                    DASHBOARD (Dash/Plotly)                      │
│                    Port: 8050 - Interface Web                   │
├─────────────────────────────────────────────────────────────────┤
│                         ETL (Talend)                            │
│              Extraction, Transformation, Chargement             │
├─────────────────────────────────────────────────────────────────┤
│                    SOURCES DE DONNÉES                           │
│         patients.csv | rendez_vous.csv | consultations.csv      │
│                      paiements.csv | medecins.csv               │
└─────────────────────────────────────────────────────────────────┘
```

## Structure des fichiers

### Dash Application (`dash_app/`)

| Fichier | Description |
|---------|-------------|
| `app.py` | Point d'entrée de l'application Dash |
| `layout.py` | Définition de l'interface utilisateur (filtres, KPIs, graphiques) |
| `callbacks.py` | Logique d'interactivité et mise à jour des composants |
| `requirements.txt` | Dépendances Python |

### Flux de données

1. **Sources brutes** (`data/raw/`) → Fichiers CSV originaux
2. **ETL Talend** (`talend/`) → Transformation et agrégation
3. **Analytics** (`data/analytics/fact_visits.csv`) → Table de faits dénormalisée
4. **Dashboard** → Visualisation interactive

## Fonctionnalités du Dashboard

### Filtres interactifs
- **Période** : Sélection de plage de dates
- **Statut** : Réalisé, Annulé, NoShow
- **Ville** : Filtrage géographique
- **Mode de paiement** : Cash, Card, Assurance

### KPIs affichés
- Total des rendez-vous
- RDV réalisés
- Annulations
- No-shows
- Patients uniques
- Chiffre d'affaires

### Graphiques
1. **Évolution temporelle** : RDV par jour (courbe)
2. **Répartition statuts** : Distribution (camembert)
3. **Revenus mensuels** : CA par mois (barres)
4. **Top motifs** : 10 motifs les plus fréquents (barres horizontales)

## Comment exécuter

```bash
# Installation des dépendances
pip install -r dash_app/requirements.txt

# Lancement du dashboard
python dash_app/app.py

# Ouvrir dans le navigateur
# http://127.0.0.1:8050
```

## Technologies

- **Python 3.8+**
- **Dash** : Framework web pour analytics
- **Plotly** : Bibliothèque de visualisation
- **Pandas** : Manipulation de données
- **Talend Open Studio** : ETL
