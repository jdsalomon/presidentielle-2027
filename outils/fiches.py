"""Point d'entrée par candidat : une fiche par candidat, un tableau d'ensemble et un index pour les agents.

Tout est tiré des fichiers déjà produits (aucun agent) :
candidats.csv, verification/priorites/sondages.csv, programmes/telechargements.tsv, mesures/, comparaison/positions.csv,
verification/bilan.csv, verification/faits/bilan.csv, verification/chiffrage/bilan.csv, verification/faisabilite/bilan.csv.

Sorties : candidats/README.md, candidats/<dossier>.md, candidats/index.json.
Usage : python3 -I outils/fiches.py
"""
import collections, csv, json, os

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(R, "candidats")
BLOCS = {"extreme-gauche": "1-extreme-gauche", "gauche": "2-gauche", "centre": "3-centre", "droite": "4-droite",
         "extreme-droite": "5-extreme-droite", "divers": "6-divers"}
STATUTS = {"COMPLET": "programme 2027 qui couvre la plupart des domaines",
           "PARTIEL": "livrets thématiques, premier volume, plateforme de parti ou programme en cours d'actualisation",
           "ANCIEN": "rien de publié pour 2027, seulement des documents antérieurs",
           "AUCUN": "seulement des déclarations, des interviews ou des vidéos"}

def lire(chemin, delim=","):
    p = os.path.join(R, chemin)
    return list(csv.DictReader(open(p, encoding="utf-8"), delimiter=delim)) if os.path.exists(p) else []

def par_dossier(chemin):
    return {r["dossier"]: r for r in lire(chemin) if r.get("dossier")}

def existe(chemin):
    return os.path.exists(os.path.join(R, chemin))

def nb(x):
    return f"{float(x):.0f}" if x not in (None, "") else "?"

sondages = par_dossier("verification/priorites/sondages.csv")
date_sondage = next(iter(sondages.values()), {}).get("date", "")
faits = par_dossier("verification/faits/bilan.csv")
chiffrage = par_dossier("verification/chiffrage/bilan.csv")
faisab = par_dossier("verification/faisabilite/bilan.csv")
releve = {r["candidat"]: r for r in lire("verification/bilan.csv")}
positions = collections.Counter(r["candidat"] for r in lire("comparaison/positions.csv"))
docs = collections.defaultdict(list)
for r in lire("programmes/telechargements.tsv", "\t"):
    if "/_versions/" in r["chemin"]:
        continue
    bloc, d = r["chemin"].split("/")[:2]
    docs[d].append(r)

os.makedirs(OUT, exist_ok=True)
index, lignes = [], []
for c in lire("candidats.csv"):
    d = os.path.basename(c["dossier"]) if c["dossier"] else ""
    bloc = BLOCS.get(c["bloc"], c["bloc"])
    nom = c["candidat"]
    s = sondages.get(d, {})
    f = {k: v for k, v in {
        "fiche": f"candidats/{d}.md",
        "documents_texte": f"corpus/{bloc}/{d}/",
        "mesures_jsonl": f"mesures/{bloc}/{d}.jsonl",
        "mesures_md": f"mesures/{bloc}/{d}.md",
        "releve_md": f"verification/{bloc}/{d}.md",
        "affirmations_jsonl": f"verification/{bloc}/{d}.affirmations.jsonl",
        "chiffrages_jsonl": f"verification/{bloc}/{d}.chiffrages.jsonl",
        "faits_md": f"verification/faits/{bloc}/{d}.md",
        "faits_jsonl": f"verification/faits/{bloc}/{d}.jsonl",
        "chiffrage_md": f"verification/chiffrage/{bloc}/{d}.md",
        "chiffrage_jsonl": f"verification/chiffrage/{bloc}/{d}.jsonl",
        "faisabilite_md": f"verification/faisabilite/{bloc}/{d}.md",
        "faisabilite_jsonl": f"verification/faisabilite/{bloc}/{d}.jsonl",
    }.items() if d and (k == "fiche" or existe(v))}
    n_mes = sum(1 for _ in open(os.path.join(R, f["mesures_jsonl"]), encoding="utf-8")) if "mesures_jsonl" in f else 0
    fa, ch, fs, rv = faits.get(d), chiffrage.get(d), faisab.get(d), releve.get(nom)
    retire = c["declaration"].startswith("retiré")
    e = {"nom": nom, "parti": c["parti"], "bloc": bloc, "dossier": d or None, "declaration": c["declaration"],
         "retire": retire, "statut_programme": c["statut_programme"], "resume": c["resume"],
         "sondage_pct": float(s["moyenne_pct"]) if s else None, "sondage_date": s.get("date") if s else None,
         "documents": [{"fichier": r["chemin"], "url": r["url"], "telecharge_le": r["date"]} for r in docs.get(d, [])],
         "mesures": n_mes, "positions_comparees": positions.get(nom, 0),
         "releve": {k: rv[k] for k in ("a_incidence_budgetaire", "non_chiffrees", "budget_global", "affirmations",
                                       "affirmations_sourcees")} if rv else None,
         "faits": {k: fa[k] for k in ("unites_verifiees", "unites", "couverture_priorite_pct", "elements_verifies", "faux",
                                      "trompeur", "sous-estime", "surestime", "approximatif", "exact", "invérifiable", "a-confirmer",
                                      "sources_deformees_ou_introuvables", "erreurs_de_calcul")} if fa else None,
         "chiffrage": {k: ch[k] for k in ("mesures_chiffrees", "mesures_non_chiffrees_total", "creuse_bas", "creuse_haut",
                                          "comble_bas", "comble_haut")} if ch else None,
         "faisabilite": {k: fs[k] for k in ("themes", "positions", "possible", "sous_conditions", "bloque", "incertain",
                                            "majorite_suffit", "autres_acteurs", "opposition_declaree", "avec_precedent")} if fs else None,
         "fichiers": f}
    index.append(e)
    if not d:
        continue
    # fiche
    L = [f"# {nom} ({c['parti']})", ""]
    L.append(f"- **Bloc** : {bloc[2:]} · **Candidature** : {c['declaration']}" + (" · **retiré de la course**" if retire else ""))
    L.append(f"- **Programme** : {c['statut_programme']} ({STATUTS.get(c['statut_programme'], '')}). {c['resume']}")
    if s:
        L.append(f"- **Sondages** : {s['moyenne_pct']} % (moyenne de {s['enquetes']} enquêtes, france-vote.fr, au {s['date']})")
    L += ["", "## Ce qu'on a", "", "| Étape | Résultat | Fichiers |", "|---|---|---|"]
    def lien(k, t):
        return f"[{t}](../{f[k]})" if k in f else ""
    L.append(f"| Documents | {len(docs.get(d, []))} documents archivés (texte) | {lien('documents_texte', 'corpus')} |")
    L.append(f"| Mesures | {n_mes} mesures, avec citation et page | {lien('mesures_md', 'fiche')} · {lien('mesures_jsonl', 'jsonl')} |")
    L.append(f"| Comparaison | {positions.get(nom, 0)} positions sur des sujets communs à tous les candidats | [par thème](../comparaison/README.md) |")
    if rv:
        L.append(f"| Chiffrages et sources fournis | {rv['non_chiffrees']}/{rv['a_incidence_budgetaire']} mesures à incidence budgétaire non chiffrées ; "
                 f"{rv['affirmations_sourcees']}/{rv['affirmations']} affirmations sourcées ; budget d'ensemble : {rv['budget_global']} | "
                 f"{lien('releve_md', 'fiche')} · {lien('affirmations_jsonl', 'affirmations')} · {lien('chiffrages_jsonl', 'chiffrages')} |")
    if fa:
        L.append(f"| Faits vérifiés | {fa['elements_verifies']} éléments ({fa['unites_verifiees']}/{fa['unites']} thèmes, {fa['couverture_priorite_pct']} % de la priorité) : "
                 f"{fa['faux']} faux, {fa['trompeur']} trompeurs, {fa['approximatif']} approximatifs, {fa['exact']} exacts, {fa['invérifiable']} invérifiables"
                 + (f", {fa['a-confirmer']} à confirmer" if int(fa.get('a-confirmer') or 0) else "") + " | "
                 f"{lien('faits_md', 'fiche')} · {lien('faits_jsonl', 'jsonl')} |")
    else:
        L.append("| Faits vérifiés | pas encore | |")
    if ch:
        L.append(f"| Mesures non chiffrées, estimées | {ch['mesures_chiffrees']}/{ch['mesures_non_chiffrees_total']} estimées : creusent le déficit de "
                 f"{nb(ch['creuse_bas'])} à {nb(ch['creuse_haut'])} Md€/an, le réduisent de {nb(ch['comble_bas'])} à {nb(ch['comble_haut'])} | "
                 f"{lien('chiffrage_md', 'fiche')} · {lien('chiffrage_jsonl', 'jsonl')} |")
    else:
        L.append("| Mesures non chiffrées, estimées | pas encore | |")
    if fs:
        L.append(f"| Faisabilité | {fs['positions']}/{positions.get(nom, 0)} positions : {fs['possible']} possibles, {fs['sous_conditions']} sous conditions, "
                 f"{fs['bloque']} bloquées en l'état, {fs['incertain']} incertaines ; {fs['majorite_suffit']} passent avec une majorité | "
                 f"{lien('faisabilite_md', 'fiche')} · {lien('faisabilite_jsonl', 'jsonl')} |")
    else:
        L.append("| Faisabilité | pas encore | |")
    if docs.get(d):
        L += ["", "## Documents sources", "", "<details><summary>" + f"{len(docs[d])} documents (adresse d'origine, date de téléchargement)</summary>", ""]
        L += [f"- [{os.path.basename(r['chemin'])}]({r['url']}) ({r['date']})" for r in docs[d]]
        L += ["", "</details>"]
    L += ["", "Les analyses sont faites par des agents avec recherche web : chaque élément cite ses sources, à contrôler avant de le reprendre. "
          "Méthode : [docs/METHODE.md](../docs/METHODE.md)."]
    open(os.path.join(OUT, d + ".md"), "w", encoding="utf-8").write("\n".join(L) + "\n")

# tableau d'ensemble
index.sort(key=lambda e: (-(e["sondage_pct"] or -1), e["nom"]))
T = ["# Candidats", "",
     f"Un candidat par ligne, du plus haut au plus bas dans les sondages (moyenne france-vote.fr au {date_sondage}), puis par ordre alphabétique. "
     "Chaque nom mène à sa fiche, qui renvoie à tous ses fichiers. Version pour les agents : [index.json](index.json).", "",
     "| Candidat | Parti | Sondages | Programme | Mesures | Faits vérifiés | Non chiffré, estimé (Md€/an qui creusent le déficit) | Faisabilité (positions) |",
     "|---|---|---:|---|---:|---|---|---|"]
for e in index:
    nom = f"[{e['nom']}]({e['dossier']}.md)" if e["dossier"] else e["nom"]
    if e["retire"]:
        nom += " (retiré)"
    fa, ch, fs = e["faits"], e["chiffrage"], e["faisabilite"]
    T.append("| " + " | ".join([
        nom, e["parti"], f"{e['sondage_pct']} %" if e["sondage_pct"] is not None else "",
        e["statut_programme"], str(e["mesures"] or ""),
        f"{fa['elements_verifies']} ({fa['couverture_priorite_pct']} %)" if fa else "",
        f"{nb(ch['creuse_bas'])} à {nb(ch['creuse_haut'])}" if ch else "",
        f"{fs['positions']}/{e['positions_comparees']}" if fs else ""]) + " |")
T += ["", "Faits vérifiés : nombre d'éléments, et entre parenthèses la part de la priorité du candidat couverte. "
      "Programme : " + " ; ".join(f"{k} = {v}" for k, v in STATUTS.items()) + "."]
open(os.path.join(OUT, "README.md"), "w", encoding="utf-8").write("\n".join(T) + "\n")
json.dump({"sondages_au": date_sondage, "candidats": index}, open(os.path.join(OUT, "index.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"{len(index)} candidats, {sum(1 for e in index if e['dossier'])} fiches -> candidats/")
