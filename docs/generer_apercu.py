import sys, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
d = pd.read_csv(sys.argv[1]); out = sys.argv[2]
B, T1, T2, G = "#257de0", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"axes.edgecolor":G,"axes.labelcolor":T2,
  "xtick.color":T2,"ytick.color":T2,"axes.titlecolor":T1,"axes.titlesize":13,"axes.titleweight":"bold","axes.titlelocation":"left"})
fig, ax = plt.subplots(2, 2, figsize=(14, 9), dpi=110)
fig.patch.set_facecolor("white")
eur = lambda v: f"{v:,.0f} €".replace(",", " ")
def clean(a, grid="x"):
    for s in ("top","right"): a.spines[s].set_visible(False)
    a.grid(axis=grid, color=G, lw=0.8); a.set_axisbelow(True)
# 1. Quand
m = d.groupby("moment_journee").montant.sum()
lab = [x.split(". ",1)[1].replace(" (","\n(") for x in m.index]
a = ax[0,0]; bars = a.bar(lab, m.values, color=B, width=0.6); clean(a,"y")
a.set_title("1. Quand ? Chiffre d'affaires par créneau")
for b,v in zip(bars,m.values): a.text(b.get_x()+b.get_width()/2, v+15, eur(v), ha="center", color=T1, fontsize=10)
a.tick_params(axis="x", labelsize=9.5); a.set_ylabel("€")
# 2. Quoi
c = d.groupby("categorie").montant.sum().sort_values()
a = ax[0,1]; bars = a.barh(c.index, c.values, color=B, height=0.6); clean(a)
a.set_title("2. Quoi ? Chiffre d'affaires par catégorie")
for b,v in zip(bars,c.values): a.text(v+10, b.get_y()+b.get_height()/2, eur(v), va="center", color=T1, fontsize=10)
a.set_xlim(0, c.max()*1.18)
# 3. Évolution
d["date"] = pd.to_datetime(d["date"])
w = d.set_index("date").montant.resample("W-MON", label="left", closed="left").sum()
a = ax[1,0]; a.plot(w.index, w.values, color=B, lw=2, marker="o", ms=5); clean(a,"y")
a.set_title("3. Évolution : chiffre d'affaires par semaine"); a.set_ylabel("€"); a.set_ylim(0, w.max()*1.2)
a.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
a.annotate("semaine incomplète\n(données jusqu'au 14/12)", xy=(w.index[-1], w.values[-1]), xytext=(-120, 8), textcoords="offset points", color=T2, fontsize=9.5)
# 4. Paiement
p = d.groupby("paiement").montant.sum(); p = (p/p.sum()*100).sort_values()
a = ax[1,1]; bars = a.barh(p.index, p.values, color=B, height=0.5); clean(a)
a.set_title("4. Paiement : part du chiffre d'affaires"); a.set_xlim(0, 110)
for b,v in zip(bars,p.values): a.text(v+1.5, b.get_y()+b.get_height()/2, f"{v:.1f} %".replace(".",","), va="center", color=T1, fontsize=10)
fig.suptitle(f"EasyMeal : {len(d):,} ventes".replace(",", " ") + f" et {eur(d.montant.sum())} de chiffre d'affaires (octobre à mi-décembre 2026)", x=0.01, ha="left", fontsize=16, fontweight="bold", color=T1)
fig.text(0.01, 0.005, "Aperçu généré en Python (pandas, matplotlib) à partir de data/transformees/3_easymeal_ventes_clean.csv. Le tableau de bord complet est dans tableau/easymeal_dashboard.twbx.", color=T2, fontsize=9.5)
fig.tight_layout(rect=(0,0.02,1,0.95), h_pad=3, w_pad=4)
fig.savefig(out, facecolor="white")
