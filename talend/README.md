# Manuel d’utilisation – Job Talend (Cabinet Médical)

## 1) Prérequis
- Windows 10/11
- Java installé (JRE/JDK)
- Le fichier du Job Talend exporté (ZIP)

## 2) Structure attendue des données
Les fichiers sources doivent être dans :
`data/raw/`
- patients.csv
- rendez_vous.csv
- consultations.csv
- paiements.csv

## 3) Exécution du Job (sans Talend)
1. Décompresser le fichier ZIP du job dans un dossier.
2. Ouvrir le dossier généré.
3. Lancer le script `.bat` (ex: `job_clinic_etl_fact_visits_run.bat`).
4. Vérifier la génération du fichier de sortie :
`data/analytics/fact_visits.csv`

## 4) Résultat
Le fichier `fact_visits.csv` est une table analytique (fact table) utilisée par le dashboard.
Il contient :
- Informations RDV + patient + consultation + paiement
- Champs temporels (year, month, day)

## 5) Dépannage
- Si le fichier de sortie ne se crée pas : vérifier que le dossier `data/analytics/` existe.
- Fermer Excel si `fact_visits.csv` est ouvert (Excel bloque l’écriture).
