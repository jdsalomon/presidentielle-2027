"""File de priorité des vérifications : poids du candidat (sondages) x poids du thème (enjeux prioritaires des Français).

Entrées (verification/priorites/) :
- sondages.csv : moyenne des intentions de vote au 1er tour par candidat (source et date dans le fichier) ;
  un candidat absent des sondages reçoit la plus petite moyenne observée ;
- enjeux.csv : part des Français citant chaque enjeu parmi les 3 à régler en priorité (Ifop, novembre 2026),
  et le ou les thèmes (catégories de mesures/CONSIGNES.md) qui le couvrent ; le poids d'un thème est la somme
  des enjeux qui lui sont rattachés ; un thème rattaché à aucun enjeu reçoit le plus petit poids observé.
Unités de vérification : un candidat x un thème (ses affirmations, chiffrages et mesures chiffrées de ce thème),
plus une unité « budget » par candidat qui annonce un chiffrage d'ensemble (poids du thème finances publiques).

Sortie : verification/priorites/file.csv (unités triées par priorité décroissante) et poids.md (les poids retenus).
Usage : python3 -I outils/prioriser.py
"""
import collections, csv, glob, json, os, re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(R, "verification", "priorites")
consignes = open(os.path.join(R, "mesures", "CONSIGNES.md"), encoding="utf-8").read()
section = consignes.split("## Catégories", 1)[1].split("\n## ", 1)[0]
THEMES = re.findall(r"^\| `([a-z-]+)` \|", section, flags=re.M)

def charger(chemin):
    return [json.loads(l) for l in open(chemin, encoding="utf-8") if l.strip()] if os.path.exists(chemin) else []

sondages = {r["dossier"]: float(r["moyenne_pct"]) for r in csv.DictReader(open(os.path.join(P, "sondages.csv"), encoding="utf-8"))}
plancher_cand = min(sondages.values())
poids_theme = collections.Counter()
for r in csv.DictReader(open(os.path.join(P, "enjeux.csv"), encoding="utf-8")):
    for t in r["themes"].split("|"):
        poids_theme[t] += float(r["total_citations_pct"])
plancher_theme = min(v for v in poids_theme.values() if v > 0)
for t in THEMES:
    if t not in poids_theme:
        poids_theme[t] = plancher_theme

unites = []
cands = {}
for fm in sorted(glob.glob(os.path.join(R, "mesures", "[0-9]*", "*.jsonl"))):
    bloc, cand = os.path.basename(os.path.dirname(fm)), os.path.basename(fm)[:-6]
    mesures = {m["id"]: m for m in charger(fm)}
    if not mesures:
        continue
    nom = next(iter(mesures.values()))["candidat"]
    aff = charger(os.path.join(R, "verification", bloc, cand + ".affirmations.jsonl"))
    chi = charger(os.path.join(R, "verification", bloc, cand + ".chiffrages.jsonl"))
    wc = sondages.get(cand, plancher_cand)
    cands[cand] = (nom, wc, cand in sondages)
    par_theme = collections.defaultdict(lambda: {"affirmations": 0, "chiffrees": 0, "chiffrages": 0, "mesures_chiffrees": 0})
    for a in aff:
        if a["type"] == "budget-global":
            continue
        u = par_theme[a["categorie"]]
        u["affirmations"] += 1
        u["chiffrees"] += bool(a["chiffres"])
    for b in chi:
        par_theme[mesures[b["mesures"][0]]["categorie"]]["chiffrages"] += 1
    for m in mesures.values():
        if any(x["type"] in ("cout", "economie", "recette") for x in m["chiffres"]):
            par_theme[m["categorie"]]["mesures_chiffrees"] += 1
    for t, u in par_theme.items():
        n = u["affirmations"] + u["chiffrages"] + u["mesures_chiffrees"]
        if n:
            unites.append({"unite": f"{cand}/{t}", "candidat": nom, "bloc": bloc, "dossier": cand, "theme": t,
                           "poids_candidat": wc, "poids_theme": poids_theme[t], "priorite": round(wc * poids_theme[t], 1),
                           "elements": n, **u})
    nb_budget = sum(a["type"] == "budget-global" for a in aff)
    if nb_budget:
        t = "finances-publiques-fiscalite"
        unites.append({"unite": f"{cand}/budget", "candidat": nom, "bloc": bloc, "dossier": cand, "theme": "budget",
                       "poids_candidat": wc, "poids_theme": poids_theme[t], "priorite": round(wc * poids_theme[t], 1),
                       "elements": nb_budget, "affirmations": nb_budget, "chiffrees": nb_budget, "chiffrages": 0,
                       "mesures_chiffrees": 0})

unites.sort(key=lambda u: (-u["priorite"], u["unite"] != f"{u['dossier']}/budget", u["unite"]))
total = sum(u["priorite"] for u in unites)
cumul = 0
for i, u in enumerate(unites, 1):
    cumul += u["priorite"]
    u["rang"] = i
    u["part_cumulee_pct"] = round(100 * cumul / total, 1)
champs = ["rang", "unite", "candidat", "theme", "priorite", "poids_candidat", "poids_theme", "elements",
          "affirmations", "chiffrees", "chiffrages", "mesures_chiffrees", "part_cumulee_pct", "bloc", "dossier"]
with open(os.path.join(P, "file.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=champs)
    w.writeheader()
    w.writerows({k: u[k] for k in champs} for u in unites)

out = ["# Poids retenus pour prioriser les vérifications", "",
       "Priorité d'une unité (un candidat x un thème) = moyenne des intentions de vote du candidat x poids du thème.", "",
       "## Candidats", "", "Moyenne des intentions de vote au premier tour : `sondages.csv` (source et date dans le fichier). "
       f"Candidat absent des sondages : {plancher_cand} (la plus petite moyenne observée).", "",
       "| Candidat | Poids | Sondé |", "|---|---|---|"]
out += [f"| {n} | {w} | {'oui' if s else 'non'} |" for n, w, s in sorted(cands.values(), key=lambda x: -x[1])]
out += ["", "## Thèmes", "", "Somme des parts de Français citant les enjeux rattachés au thème parmi les 3 à régler le plus "
        "rapidement (Ifop, 9-12 novembre 2026, 2 006 personnes ; `enjeux.csv`, PDF dans `sources/`). "
        f"Thème rattaché à aucun enjeu : {plancher_theme} (le plus petit poids observé).", "",
        "| Thème | Poids |", "|---|---|"]
out += [f"| {t} | {poids_theme[t]:g} |" for t in sorted(THEMES, key=lambda t: -poids_theme[t])]
out += ["", f"## File ({len(unites)} unités)", "", "Les 40 premières unités ; la liste complète est dans `file.csv`.", "",
        "| Rang | Unité | Priorité | Éléments | Part cumulée |", "|---|---|---|---|---|"]
out += [f"| {u['rang']} | {u['unite']} | {u['priorite']} | {u['elements']} | {u['part_cumulee_pct']} % |" for u in unites[:40]]
open(os.path.join(P, "poids.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"{len(unites)} unités, {sum(u['elements'] for u in unites)} éléments -> verification/priorites/file.csv, poids.md")
for u in unites[:25]:
    print(f"{u['rang']:3} {u['unite']:55} {u['priorite']:7} {u['elements']:4} {u['part_cumulee_pct']:5} %")
