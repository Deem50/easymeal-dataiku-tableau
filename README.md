# EasyMeal : analyse des ventes de distributeurs automatiques

![Dataiku](https://img.shields.io/badge/Dataiku-ETL-2AB1AC)
![Tableau](https://img.shields.io/badge/Tableau-dashboard-E97627?logo=tableau&logoColor=white)
![Python](https://img.shields.io/badge/Python-pandas-3776AB?logo=python&logoColor=white)

Projet data de bout en bout sur les ventes de deux distributeurs automatiques (une machine à café et un distributeur de snacks et boissons) d'octobre à décembre 2026 : **collecte par API, transformation dans Dataiku, tableau de bord dans Tableau**.

> **En bref** : 2 468 ventes pour 3 065 € de chiffre d'affaires. Les pauses du matin (9h-12h) et de l'après-midi (14h-17h) font les deux tiers des ventes, et 94 % des paiements se font sans contact.

![Aperçu des analyses EasyMeal : chiffre d'affaires par créneau, par catégorie, par semaine et par moyen de paiement](docs/apercu_analyses.png)

*Aperçu des analyses, généré en Python à partir des données nettoyées. Le tableau de bord interactif complet est dans `tableau/easymeal_dashboard.twbx`.*

<!-- Ajoute ici la capture du tableau de bord Tableau : ![Tableau de bord EasyMeal](docs/dashboard_tableau.png) -->

## Questions traitées

- Quels produits et quelles catégories rapportent le plus ?
- À quels moments de la journée et de la semaine les machines sont-elles utilisées ?
- Comment les clients paient-ils ?
- Où va-t-on ? Quelle tendance sur les trois mois ?

## Quelques constats

- Le distributeur de snacks pèse 68 % du chiffre d'affaires (2 093 €), la machine à café 32 % (972 €).
- Le café long est le produit le plus vendu (266 ventes), devant le Kinder Bueno et le Pepsi Max.
- La matinée (9h-12h) est le créneau le plus fort : 1 204 €, soit 39 % du chiffre d'affaires.
- Le sans contact représente 93,6 % des montants, les espèces 5,4 %.

## Démarche

```
API (5 exports CSV : 3 fichiers mensuels, 2 fichiers par machine)
        │
        ▼
Dataiku : Import ▸ Stack ▸ Distinct ▸ Prepare ▸ Join ▸ Export
        │   • Stack : 6 072 lignes
        │   • Distinct sur l'identifiant de vente : 2 468 lignes
        │     (une machine envoyait chaque vente en double, et les fichiers
        │      machine recoupaient les fichiers mensuels)
        │   • Prepare : fuseau horaire UTC vers Paris, mois, jour, créneau horaire,
        │     catégorie de produit, libellés de paiement, repérage des anomalies
        │   • Join : référentiel des machines
        ▼
Tableau : 4 feuilles, panier moyen et un tableau de bord
```

## Contenu du dépôt

| Dossier | Contenu |
|---------|---------|
| `data/brutes/` | les 5 exports CSV récupérés par l'API |
| `dataiku/recipe_easymeal.py` | la transformation complète en Python (recette Dataiku, exécutable aussi hors Dataiku) |
| `dataiku/machines.csv` | le référentiel des machines utilisé pour la jointure |
| `data/transformees/` | les sorties de chaque étape du flow (stack, distinct, données finales) |
| `tableau/easymeal_dashboard.twbx` | le classeur Tableau, données incluses |
| `docs/Guide_Dataiku_et_Tableau.pdf` | le flow Dataiku et le tableau de bord pas à pas |

## Reproduire la transformation sans Dataiku

```bash
pip install pandas
python dataiku/recipe_easymeal.py data/brutes data/transformees
```

Ouvre ensuite `tableau/easymeal_dashboard.twbx` avec Tableau Desktop ou Tableau Public.

## Compétences mobilisées

Collecte de données par API · ETL avec Dataiku (Stack, Distinct, Prepare, Join) · Python / pandas · contrôle qualité et dédoublonnage · data visualisation avec Tableau

## Auteur

**Boubacar Dembele**, étudiant en data chez Decode · [LinkedIn](https://www.linkedin.com/in/boubacar-sidiki-dembele-b55069251/)
