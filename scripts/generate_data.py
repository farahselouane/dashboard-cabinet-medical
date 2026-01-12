import os
import random
from datetime import datetime, timedelta
import pandas as pd

# =========================
# CONFIG (PRO DATASET)
# =========================
N_PATIENTS = 2000
RDV_PER_MONTH = 1200
MONTHS = 12

START_DATE = datetime.today().replace(day=1) - timedelta(days=30 * (MONTHS - 1))
END_DATE = datetime.today()

OUTPUT_DIR = os.path.join("data", "raw")
os.makedirs(OUTPUT_DIR, exist_ok=True)

random.seed(42)

# =========================
# HELPERS
# =========================
FIRST_NAMES_F = ["Sara", "Imane", "Khadija", "Aya", "Salma", "Nour", "Hajar", "Maryam", "Asma", "Rania"]
FIRST_NAMES_M = ["Youssef", "Ahmed", "Omar", "Hamza", "Mehdi", "Anas", "Soufiane", "Karim", "Hicham", "Ayoub"]
LAST_NAMES = ["El Amrani", "Bennani", "El Idrissi", "Alaoui", "Berrada", "El Fassi", "Chraibi", "Naji", "Tahiri", "Lahlou"]
CITIES = ["Rabat", "Casablanca", "Salé", "Témara", "Kenitra", "Marrakech", "Fès", "Tanger", "Agadir", "Oujda"]

MOTIFS = ["Fièvre", "Toux", "Maux de tête", "Contrôle", "Douleur abdominale", "Allergie", "Fatigue", "Hypertension", "Diabète", "Certificat médical"]
DIAGNOSTICS = ["Grippe", "Rhume", "Migraine", "Gastro-entérite", "Allergie", "Hypertension", "Diabète", "Angine", "Stress", "Infection"]

STATUTS = ["Réalisé", "Annulé", "NoShow", "Reporté"]
STATUT_WEIGHTS = [0.78, 0.10, 0.08, 0.04]  # realistic
CANAUX = ["Téléphone", "Sur place", "WhatsApp"]
MODE_PAIEMENT = ["Cash", "Card", "Assurance"]
MODE_WEIGHTS = [0.55, 0.35, 0.10]

def random_phone():
    # Moroccan style (simple)
    return "06" + "".join(str(random.randint(0, 9)) for _ in range(8))

def daterange_days(start, end):
    days = (end - start).days
    return start + timedelta(days=random.randint(0, max(days, 1)))

def random_time_slot():
    # clinic hours: 09:00–13:00 and 15:00–19:00
    morning = [(h, m) for h in range(9, 13) for m in (0, 15, 30, 45)]
    evening = [(h, m) for h in range(15, 19) for m in (0, 15, 30, 45)]
    h, m = random.choice(morning + evening)
    return f"{h:02d}:{m:02d}:00"

def age_group(age):
    if age < 18: return "<18"
    if age < 30: return "18-29"
    if age < 45: return "30-44"
    if age < 60: return "45-59"
    return "60+"

# =========================
# 1) PATIENTS
# =========================
patients = []
for pid in range(1, N_PATIENTS + 1):
    sexe = random.choice(["F", "M"])
    prenom = random.choice(FIRST_NAMES_F if sexe == "F" else FIRST_NAMES_M)
    nom = random.choice(LAST_NAMES)
    ville = random.choice(CITIES)

    # Birthdate: 1–85 years old
    age = random.randint(1, 85)
    dob = datetime.today() - timedelta(days=age * 365 + random.randint(0, 364))

    insc = daterange_days(START_DATE - timedelta(days=120), END_DATE)

    patients.append({
        "patient_id": pid,
        "nom": nom,
        "prenom": prenom,
        "sexe": sexe,
        "date_naissance": dob.date().isoformat(),
        "age": age,
        "age_group": age_group(age),
        "ville": ville,
        "telephone": random_phone(),
        "date_inscription": insc.date().isoformat()
    })

df_patients = pd.DataFrame(patients)

# =========================
# 2) MEDECIN (single)
# =========================
df_medecins = pd.DataFrame([{
    "medecin_id": 1,
    "nom": "Dr. Généraliste",
    "specialite": "Médecine générale"
}])

# =========================
# 3) RDV
# =========================
# generate month by month
rdv_rows = []
rdv_id = 1

current = START_DATE
for _ in range(MONTHS):
    month_start = current.replace(day=1)
    month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)

    for _i in range(RDV_PER_MONTH):
        p = random.randint(1, N_PATIENTS)
        date_rdv = daterange_days(month_start, month_end).date().isoformat()
        heure_rdv = random_time_slot()
        statut = random.choices(STATUTS, weights=STATUT_WEIGHTS, k=1)[0]
        motif = random.choice(MOTIFS)
        canal = random.choice(CANAUX)

        rdv_rows.append({
            "rdv_id": rdv_id,
            "patient_id": p,
            "medecin_id": 1,
            "date_rdv": date_rdv,
            "heure_rdv": heure_rdv,
            "statut": statut,
            "motif": motif,
            "canal": canal
        })
        rdv_id += 1

    current = (month_start + timedelta(days=32)).replace(day=1)

df_rdv = pd.DataFrame(rdv_rows)

# =========================
# 4) CONSULTATIONS (only for Réalisé)
# =========================
consult_rows = []
consult_id = 1

realises = df_rdv[df_rdv["statut"] == "Réalisé"].copy()

for _, row in realises.iterrows():
    # consultation date = same day as RDV
    duree = random.randint(10, 40)
    diag = random.choice(DIAGNOSTICS)

    consult_rows.append({
        "consult_id": consult_id,
        "rdv_id": int(row["rdv_id"]),
        "date_consult": row["date_rdv"],
        "diagnostic": diag,
        "duree_minutes": duree,
        "notes": ""
    })
    consult_id += 1

df_consult = pd.DataFrame(consult_rows)

# =========================
# 5) PAIEMENTS (only for consultations)
# =========================
pay_rows = []
pay_id = 1

for _, row in df_consult.iterrows():
    # typical consultation price range (MAD)
    montant = random.choice([120, 150, 170, 200, 250, 300])
    mode = random.choices(MODE_PAIEMENT, weights=MODE_WEIGHTS, k=1)[0]
    statut_pay = random.choices(["Payé", "En attente"], weights=[0.93, 0.07], k=1)[0]

    # date paiement = same day or +0..3 days
    dt = datetime.fromisoformat(row["date_consult"]) + timedelta(days=random.randint(0, 3))

    pay_rows.append({
        "pay_id": pay_id,
        "consult_id": int(row["consult_id"]),
        "montant": montant,
        "mode_paiement": mode,
        "statut_paiement": statut_pay,
        "date_paiement": dt.date().isoformat()
    })
    pay_id += 1

df_pay = pd.DataFrame(pay_rows)

# =========================
# SAVE
# =========================
df_patients.to_csv(os.path.join(OUTPUT_DIR, "patients.csv"), index=False)
df_rdv.to_csv(os.path.join(OUTPUT_DIR, "rendez_vous.csv"), index=False)
df_consult.to_csv(os.path.join(OUTPUT_DIR, "consultations.csv"), index=False)
df_pay.to_csv(os.path.join(OUTPUT_DIR, "paiements.csv"), index=False)

# Optional: save medecins as well
df_medecins.to_csv(os.path.join(OUTPUT_DIR, "medecins.csv"), index=False)

print("✅ Data generated successfully in data/raw/")
print("Files: patients.csv, rendez_vous.csv, consultations.csv, paiements.csv, medecins.csv")
print("Rows:", len(df_patients), len(df_rdv), len(df_consult), len(df_pay))
