"""Exporte les données du projet pour la page web (site/data/*.json), à partir des fichiers produits par les autres outils.

- candidats.json : un objet par candidat (sondage, chiffres clés, budget annoncé, bilans de vérification et de chiffrage) ;
- sujets.json : les sujets de comparaison avec la position de chaque candidat ;
- mesures.json : les mesures (intitulé, catégorie, chiffres, lien vers la source, drapeaux) ;
- verdicts.json : les vérifications (verdict, réalité, explication, sources et contrôle de leur extrait) ;
- incoherences.json, chiffrage.json : incohérences et omissions ; estimations des mesures non chiffrées ;
- meta.json : poids (sondages, enjeux), dates, consommation.
Usage : python3 -I outils/exporter_site.py
"""
import csv, glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources   # noqa: E402

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(R, "site", "data")
os.makedirs(S, exist_ok=True)

def charger(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []

def lire_csv(p):
    return list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []

_url = {}
def url_source(s):
    f = s["fichier"]
    if f not in _url:
        u = re.search(r'^source_url: "?(.+?)"?$', open(os.path.join(R, f), encoding="utf-8").read(800), re.M)
        _url[f] = u.group(1) if u and u.group(1).startswith("http") else None
    u = _url[f]
    if u and s.get("page") is not None and u.lower().endswith(".pdf"):
        u += f"#page={s['page']}"
    return {"f": f.removeprefix("corpus/"), "p": s.get("page"), "u": u}

def ch(L):
    return " ; ".join(f"{x['valeur']} {x.get('unite', '')}".strip() for x in L)

sondages = {r["dossier"]: float(r["moyenne_pct"]) for r in lire_csv(os.path.join(R, "verification", "priorites", "sondages.csv"))}
retires = {r["dossier"].removeprefix("programmes/").split("/")[-1] for r in lire_csv(os.path.join(R, "candidats.csv"))
           if r["declaration"].startswith("retiré")}
bil_verif = {r["dossier"] if "dossier" in r else None: r for r in lire_csv(os.path.join(R, "verification", "bilan.csv"))}
bil_faits = {r["dossier"]: r for r in lire_csv(os.path.join(R, "verification", "faits", "bilan.csv"))}
bil_chif = {r["dossier"]: r for r in lire_csv(os.path.join(R, "verification", "chiffrage", "bilan.csv"))}
extraits = {(x["url"], x["extrait"]): x["statut"] for x in lire_csv(os.path.join(R, "verification", "faits", "_travail", "extraits.csv"))}

candidats, mesures, verdicts, incoh, chiffrage = [], {}, [], [], []
for fm in sorted(glob.glob(os.path.join(R, "mesures", "[0-9]*", "*.jsonl"))):
    bloc, d = os.path.basename(os.path.dirname(fm)), os.path.basename(fm)[:-6]
    M = charger(fm)
    if not M:
        continue
    nom = M[0]["candidat"]
    V = {x["mesure"]: x for x in charger(os.path.join(R, "verification", bloc, d + ".mesures.jsonl"))}
    A = charger(os.path.join(R, "verification", bloc, d + ".affirmations.jsonl"))
    for m in M:
        v = V.get(m["id"], {})
        mesures[m["id"]] = {"d": d, "t": m["intitule"], "de": m["detail"], "c": m["categorie"], "ch": ch(m["chiffres"]),
                            "n": m["numero_officiel"], "a": m["document_statut"] == "ancien",
                            "s": [url_source(s) for s in m["sources"][:3]], "inc": v.get("incidence"),
                            "dr": v.get("drapeaux", [])}
    for v in charger(os.path.join(R, "verification", "faits", bloc, d + ".jsonl")):
        if v.get("type") in ("incoherence", "omission"):
            incoh.append({"d": d, "type": v["type"], "x": v["explication"], "refs": v["refs"],
                          "u": v.get("unite", "").split("/")[-1]})
            continue
        verdicts.append({"r": v["ref"], "d": d, "th": v["unite"].split("/")[-1], "v": v["verdict"], "e": v["enonce"],
                         "re": v["realite"], "x": v["explication"], "sc": v["source_candidat"], "ca": v["calcul"],
                         "pr": sources.preuve(v["sources_verification"]),
                         "s": [{"e": s.get("editeur") or s.get("titre") or "", "u": s["url"], "dt": s.get("date") or "",
                                "st": extraits.get((s["url"], s.get("extrait", "")), "")} for s in v["sources_verification"]]})
    for e in charger(os.path.join(R, "verification", "chiffrage", bloc, d + ".jsonl")):
        chiffrage.append({"r": e["ref"], "d": d, "t": e["intitule"], "se": e["sens"], "b": e["montant_bas"], "h": e["montant_haut"],
                          "hz": e["horizon"], "me": e["methode"], "co": e["confiance"], "ca": e["calcul"], "hy": e["hypotheses"],
                          "db": e["doublon_de"], "og": e.get("objectif_global", False), "of": e.get("operation_financiere", False), "pr": sources.preuve(e["sources_verification"]),
                          "s": [{"e": s.get("editeur") or s.get("titre") or "", "u": s["url"], "dt": s.get("date") or ""}
                                for s in e["sources_verification"]]})
    bv = next((r for r in lire_csv(os.path.join(R, "verification", "bilan.csv")) if r["candidat"] == nom), {})
    candidats.append({"d": d, "nom": nom, "bloc": bloc, "sondage": sondages.get(d), "retire": d in retires,
                      "mesures": len(M), "verif": bv, "faits": bil_faits.get(d, {}), "chiffrage": bil_chif.get(d, {}),
                      "budget": [{"t": a["affirmation"], "s": [url_source(s) for s in a["sources"][:1]]} for a in A if a["type"] == "budget-global"]})

sujets = []
for f in sorted(glob.glob(os.path.join(R, "comparaison", "*.jsonl"))):
    for s in charger(f):
        sujets.append({"id": s["id"], "th": s["theme"], "q": s["question"], "de": s["description"],
                       "p": [{"d": p["dossier"], "v": p["valeur"], "x": p["position"], "m": p["mesures"], "a": p["ancien"]} for p in s["positions"]]})

consignes = open(os.path.join(R, "mesures", "CONSIGNES.md"), encoding="utf-8").read()
section = consignes.split("## Catégories", 1)[1].split("\n## ", 1)[0]
themes = [{"id": a, "x": b} for a, b in re.findall(r"^\| `([a-z-]+)` \| (.+?) \|$", section, flags=re.M)]
meta = {"themes": themes, "sondages": lire_csv(os.path.join(R, "verification", "priorites", "sondages.csv")),
        "enjeux": lire_csv(os.path.join(R, "verification", "priorites", "enjeux.csv")),
        "file": [{k: u[k] for k in ("rang", "unite", "priorite", "elements", "part_cumulee_pct")}
                 for u in lire_csv(os.path.join(R, "verification", "priorites", "file.csv"))[:60]]}

for nom, obj in (("candidats", candidats), ("sujets", sujets), ("mesures", mesures), ("verdicts", verdicts),
                 ("incoherences", incoh), ("chiffrage", chiffrage), ("meta", meta)):
    p = os.path.join(S, nom + ".json")
    json.dump(obj, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{nom:13} {len(obj):6} {os.path.getsize(p) / 1e6:6.2f} Mo")
