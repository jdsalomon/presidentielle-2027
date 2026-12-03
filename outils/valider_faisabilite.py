"""Valide les lignes de faisabilité (p*.jsonl) selon verification/faisabilite/CONSIGNES.md.

Usage : python3 -I outils/valider_faisabilite.py verification/faisabilite/_travail/<candidat>/<thème> [--partiel]
Le dossier contient elements.json (les positions à examiner, écrit par outils/verifier_faisabilite.py).
Code de sortie 1 s'il reste des erreurs.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources   # noqa: E402

VOIES = {"aucune", "reglement", "loi", "loi-organique", "revision-constitutionnelle", "droit-europeen", "traite", "sans-objet"}
VERDICTS_J = {"possible", "sous-conditions", "bloque-en-l-etat", "incertain", "sans-objet"}
ACCORDS = {"gouvernement", "assemblee-nationale", "senat", "congres-3-5", "referendum", "conseil-ue-majorite-qualifiee",
           "conseil-ue-unanimite", "etats-membres-ratification", "parlement-europeen", "partenaires-sociaux", "collectivites",
           "autres-etats"}
VERDICTS_P = {"majorite-suffit", "autres-acteurs", "opposition-declaree", "sans-objet"}
CHAMPS = ["ref", "position", "juridique", "politique", "precedents", "precedents_bilan"]

def verifier_sources(L, e, ou):
    if not isinstance(L, list):
        e(f"{ou} : sources doit être une liste"); return []
    for s in L:
        if not isinstance(s, dict) or not str(s.get("url", "")).startswith("http") or not str(s.get("extrait", "")).strip():
            e(f"{ou} : source incomplète (url http et extrait requis) : {str(s)[:80]}")
    return L

def valider(dossier, partiel):
    attendus = [x["ref"] for x in json.load(open(os.path.join(dossier, "elements.json"), encoding="utf-8"))["a_examiner"]]
    erreurs, vus = [], []
    for f in sorted(x for x in os.listdir(dossier) if re.fullmatch(r"p\d+\.jsonl", x)):
        for n, l in enumerate(open(os.path.join(dossier, f), encoding="utf-8"), 1):
            if not l.strip():
                continue
            e = lambda msg: erreurs.append(f"{f} ligne {n}: {msg}")
            try:
                m = json.loads(l)
            except json.JSONDecodeError as x:
                e(f"JSON invalide ({x})"); continue
            manque = [c for c in CHAMPS if c not in m]
            if manque:
                e(f"champs manquants {manque}"); continue
            if m["ref"] not in attendus: e(f"ref '{m['ref']}' absente de la liste")
            if m["ref"] in vus: e(f"ref '{m['ref']}' examinée deux fois")
            vus.append(m["ref"])
            j, p = m["juridique"], m["politique"]
            if not isinstance(j, dict) or not isinstance(p, dict):
                e("juridique et politique doivent être des objets"); continue
            for c in ("voie", "verdict", "explication", "sources"):
                if c not in j: e(f"juridique.{c} manquant")
            for c in ("accords", "verdict", "explication", "sources"):
                if c not in p: e(f"politique.{c} manquant")
            if j.get("voie") not in VOIES: e(f"juridique.voie inconnue '{j.get('voie')}'")
            if j.get("verdict") not in VERDICTS_J: e(f"juridique.verdict inconnu '{j.get('verdict')}'")
            if p.get("verdict") not in VERDICTS_P: e(f"politique.verdict inconnu '{p.get('verdict')}'")
            if not isinstance(p.get("accords"), list) or any(a not in ACCORDS for a in p.get("accords", [])):
                e(f"politique.accords : liste de valeurs parmi {sorted(ACCORDS)}")
            sj = verifier_sources(j.get("sources", []), e, "juridique")
            sp = verifier_sources(p.get("sources", []), e, "politique")
            if j.get("verdict") != "sans-objet":
                if not str(j.get("explication", "")).strip(): e("juridique.explication vide")
                if not sj: e("juridique : au moins une source (sinon verdict sans-objet)")
            if p.get("verdict") != "sans-objet":
                if not str(p.get("explication", "")).strip(): e("politique.explication vide")
                if not p.get("accords"): e("politique.accords vide")
            if j.get("verdict") == "bloque-en-l-etat" and sources.preuve(sj) != "officielle":
                e("bloque-en-l-etat sans source officielle (texte ou décision qui bloque) : sinon incertain")
            if p.get("verdict") == "opposition-declaree" and not sp:
                e("opposition-declaree sans source (vote ou déclaration datés)")
            pr = m["precedents"]
            if not isinstance(pr, list) or len(pr) > 3:
                e("precedents : liste de 0 à 3 précédents"); pr = []
            for k, x in enumerate(pr, 1):
                if not isinstance(x, dict) or any(c not in x for c in ("pays", "periode", "mesure", "resultat", "sources")):
                    e(f"précédent {k} : champs pays, periode, mesure, resultat, sources requis"); continue
                sx = verifier_sources(x["sources"], e, f"précédent {k}")
                if not sx: e(f"précédent {k} sans source")
                evalue = not re.search(r"pas d.évaluation trouvée", str(x["resultat"]), re.I)
                if evalue and sources.preuve(sx) not in ("officielle", "institut"):
                    e(f"précédent {k} : résultat sans évaluation officielle ni recherche publiée (sinon « pas d'évaluation trouvée »)")
            if not str(m["precedents_bilan"]).strip(): e("precedents_bilan vide")
    manquants = [r for r in attendus if r not in vus]
    if manquants and not partiel:
        erreurs.append(f"{len(manquants)} position(s) non examinée(s) : {', '.join(manquants[:15])}{' …' if len(manquants) > 15 else ''}")
    print(f"== {dossier}: {len(vus)}/{len(attendus)} positions examinées, {len(erreurs)} erreur(s)")
    for x in erreurs[:60]:
        print("   ERREUR " + x)
    return not erreurs

partiel = "--partiel" in sys.argv
ok = all([valider(d, partiel) for d in sys.argv[1:] if not d.startswith("--")])
sys.exit(0 if ok else 1)
