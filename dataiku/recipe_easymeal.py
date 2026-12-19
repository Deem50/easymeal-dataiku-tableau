# -*- coding: utf-8 -*-
"""
EasyMeal - Recette Python Dataiku (équivalent du flow Stack -> Distinct -> Prepare -> Join)

Dans Dataiku : créez une recette Python avec en entrée les 5 datasets importés
(ventes_2026_10, ventes_2026_11, ventes_2026_12, machine_356948, machine_358001)
et en sortie le dataset "easymeal_ventes_clean". Collez ce code.
Hors Dataiku : `python dataiku_recipe_easymeal.py <dossier_csv> <dossier_sortie>`
"""
import re
import sys
import pandas as pd

# ---------------------------------------------------------------- Référentiels
MACHINES = pd.DataFrame({
    "machineId": ["358001", "356948"],
    "machine": ["Machine à café", "Distributeur de snacks"],
    "machine_marque": ["Necta", "Distributeur mixte (snacks + boissons froides)"],
})

PAIEMENT = {               # harmonisation de paymentMethod
    "CASHLESS": "Sans contact (badge / appli)",
    "CREDIT CARD": "Carte bancaire",
    "CASH": "Espèces",
}

CATEGORIE = {              # préfixe du nom produit -> catégorie (déduit des produits)
    "NECTA": "Boisson chaude",
    "D": "Snack sucré / salé",
    "AA": "Soda canette",
    "B": "Boisson bouteille",
    "C": "Eau",
    "CA": "Boisson énergisante / premium",
}

MOIS = {10: "Octobre", 11: "Novembre", 12: "Décembre", 1: "Janvier", 2: "Février",
        3: "Mars", 4: "Avril", 5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août", 9: "Septembre"}
JOURS = {1: "Lundi", 2: "Mardi", 3: "Mercredi", 4: "Jeudi", 5: "Vendredi", 6: "Samedi", 7: "Dimanche"}


def moment(h):
    if h < 9:
        return "1. Ouverture (avant 9h)"
    if h < 12:
        return "2. Matinée (9h-12h)"
    if h < 14:
        return "3. Midi (12h-14h)"
    if h < 17:
        return "4. Après-midi (14h-17h)"
    return "5. Soir (17h et après)"


def transform(frames):
    # 1. STACK ---------------------------------------------------------------
    stacked = pd.concat(frames, ignore_index=True)
    print("Lignes après Stack   :", len(stacked))

    # 2. DISTINCT sur id (et pas sur toutes les colonnes : le même achat peut
    #    avoir "Necta  - " avec deux espaces dans un fichier et un seul dans l'autre)
    df = stacked.drop_duplicates(subset="id", keep="first").copy()
    print("Lignes après Distinct:", len(df))

    # 3. PREPARE -------------------------------------------------------------
    # 3.1 Dates : UTC -> heure de Paris (gère le passage à l'heure d'hiver du 25/10)
    ts = pd.to_datetime(df["timestamp"], utc=True)
    paris = ts.dt.tz_convert("Europe/Paris")
    df["timestamp_utc"] = ts.dt.strftime("%Y-%m-%d %H:%M:%S")
    df["date_heure_paris"] = paris.dt.strftime("%Y-%m-%d %H:%M:%S")
    df["date"] = paris.dt.strftime("%Y-%m-%d")

    # 3.2 Composantes
    df["annee"] = paris.dt.year
    df["mois_num"] = paris.dt.month
    df["mois"] = df["mois_num"].map(MOIS)
    df["semaine_iso"] = paris.dt.isocalendar().week.astype(int)
    df["jour_semaine_num"] = paris.dt.day_of_week + 1          # 1 = lundi
    df["jour_semaine"] = df["jour_semaine_num"].map(JOURS)
    df["heure"] = paris.dt.hour
    df["moment_journee"] = df["heure"].apply(moment)

    # 3.3 Machine (Join avec le référentiel machines)
    df["machineId"] = df["machineId"].astype(str)
    df = df.merge(MACHINES, on="machineId", how="left")

    # 3.4 Paiement
    df["paiement"] = (df["paymentMethod"].str.strip().str.upper()
                      .map(PAIEMENT).fillna("Autre"))

    # 3.5 Produit : espaces normalisés, puis préfixe / nom (Split + Trim)
    df["product"] = df["product"].str.replace(r"\s+", " ", regex=True).str.strip()
    parts = df["product"].str.extract(r"^\s*([A-Za-z]+)\s*-\s*(.+)$")
    df["categorie_code"] = parts[0].str.upper()
    df["categorie"] = df["categorie_code"].map(CATEGORIE).fillna("Autre")
    df["produit"] = parts[1].str.strip()
    df["sans_gobelet"] = df["produit"].str.contains("Sans Gobelet", case=False)
    df["produit_base"] = (df["produit"].str.replace(r"\s*\(Sans Gobelet\)", "", regex=True,
                                                    flags=re.IGNORECASE).str.strip())

    # 3.6 Montant et qualité
    df["montant"] = (df["price"] * df["quantity"]).round(2)
    df["week_end"] = df["jour_semaine_num"] >= 6
    df["hors_horaires"] = (df["heure"] < 7) | (df["heure"] >= 20)
    df["anomalie"] = df["week_end"] | df["hors_horaires"] | (df["price"] <= 0) | (df["quantity"] <= 0)

    cols = ["id", "timestamp_utc", "date_heure_paris", "date", "annee", "mois_num", "mois",
            "semaine_iso", "jour_semaine_num", "jour_semaine", "heure", "moment_journee",
            "machineId", "machine", "categorie_code", "categorie", "produit", "produit_base",
            "sans_gobelet", "selection", "quantity", "price", "montant", "paymentMethod",
            "paiement", "week_end", "hors_horaires", "anomalie"]
    return df[cols].sort_values("date_heure_paris").reset_index(drop=True)


try:
    import dataiku
    IN_DATAIKU = True
except ImportError:
    IN_DATAIKU = False

if IN_DATAIKU:
    names = ["ventes_2026_10", "ventes_2026_11", "ventes_2026_12", "machine_356948", "machine_358001"]
    frames = [dataiku.Dataset(n).get_dataframe(dtype={"id": str, "machineId": str}) for n in names]
    out = transform(frames)
    dataiku.Dataset("easymeal_ventes_clean").write_with_schema(out)
else:
    import os
    src, dst = sys.argv[1], sys.argv[2]
    files = [("ventes_2026-10.csv", "utf-8"), ("ventes_2026-11.csv", "utf-8"),
             ("ventes_2026-12.csv", "utf-8"),
             ("machine_356948.csv", "latin-1"),   # exports machine en ISO-8859-1
             ("machine_358001.csv", "latin-1")]
    frames = [pd.read_csv(os.path.join(src, f), encoding=e, dtype={"id": str, "machineId": str})
              for f, e in files]
    out = transform(frames)
    out.to_csv(os.path.join(dst, "easymeal_ventes_clean.csv"), index=False, encoding="utf-8")
    MACHINES.to_csv(os.path.join(dst, "machines.csv"), index=False, encoding="utf-8")
    print("Écrit :", len(out), "lignes")
