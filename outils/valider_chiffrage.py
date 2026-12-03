"""Valide les estimations de mesures non chiffrées (e*.jsonl) selon verification/chiffrage/CONSIGNES.md.

Usage : python3 -I outils/valider_chiffrage.py verification/chiffrage/_travail/<candidat>/<thème> [--partiel]
Le dossier contient elements.json (les mesures à chiffrer, écrit par outils/chiffrer_manques.py).
Code de sortie 1 s'il reste des erreurs.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources   # noqa: E402

SENS = {"cout", "perte-recette", "economie", "recette"}
METHODES = {"estimation-officielle", "estimation-independante", "calcul", "inestimable"}
CONFIANCE = {"haute", "moyenne", "faible"}
CHAMPS = ["ref", "intitule", "sens", "montant_bas", "montant_haut", "horizon", "methode", "calcul", "hypotheses",
          "doublon_de", "objectif_global", "operation_financiere", "sources_verification", "confiance"]

def valider(dossier, partiel):
    attendus = [e["ref"] for e in json.load(open(os.path.join(dossier, "elements.json"), encoding="utf-8"))["a_chiffrer"]]
    erreurs, vus = [], []
    for f in sorted(x for x in os.listdir(dossier) if re.fullmatch(r"e\d+\.jsonl", x)):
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
            if m["ref"] in vus: e(f"ref '{m['ref']}' chiffrée deux fois")
            vus.append(m["ref"])
            if m["sens"] not in SENS: e(f"sens inconnu '{m['sens']}'")
            if m["methode"] not in METHODES: e(f"methode inconnue '{m['methode']}'")
            if m["confiance"] not in CONFIANCE: e(f"confiance inconnue '{m['confiance']}'")
            if m["doublon_de"] is not None and m["doublon_de"] not in attendus: e(f"doublon_de '{m['doublon_de']}' absent de la liste")
            bas, haut = m["montant_bas"], m["montant_haut"]
            if m["methode"] == "inestimable":
                if bas is not None or haut is not None: e("inestimable : montants à null")
            else:
                if not all(isinstance(x, (int, float)) and x >= 0 for x in (bas, haut)):
                    e("montant_bas et montant_haut doivent être des nombres positifs (Md€)")
                elif bas > haut:
                    e("montant_bas > montant_haut")
            if not str(m["calcul"]).strip(): e("calcul vide")
            sv = m["sources_verification"]
            if not isinstance(sv, list): e("sources_verification doit être une liste"); continue
            for s in sv:
                if not isinstance(s, dict) or not str(s.get("url", "")).startswith("http") or not str(s.get("extrait", "")).strip():
                    e(f"source incomplète (url http et extrait requis) : {str(s)[:80]}")
            p = sources.preuve(sv)
            if m["methode"] != "inestimable" and not sv: e("estimation sans source")
            if m["methode"] == "estimation-officielle" and p != "officielle":
                e("estimation-officielle sans source officielle (sinon : estimation-independante ou calcul)")
            if m["methode"] in ("estimation-independante", "calcul") and p not in ("officielle", "institut"):
                e(f"{m['methode']} sans source officielle ni d'institut (la presse seule ne suffit pas : chercher les données officielles)")
            if not isinstance(m["objectif_global"], bool): e("objectif_global doit valoir true ou false")
            if not isinstance(m["operation_financiere"], bool): e("operation_financiere doit valoir true ou false")
            if re.search(r"en une (seule )?fois", str(m["horizon"]), re.I) and m["operation_financiere"] is not True:
                e("montant « en une fois » : le ramener en Md€ par an (lissé sur la durée), sauf opération financière (operation_financiere: true)")
    manquants = [r for r in attendus if r not in vus]
    if manquants and not partiel:
        erreurs.append(f"{len(manquants)} mesure(s) non chiffrée(s) : {', '.join(manquants[:15])}{' …' if len(manquants) > 15 else ''}")
    print(f"== {dossier}: {len(vus)}/{len(attendus)} mesures chiffrées, {len(erreurs)} erreur(s)")
    for x in erreurs[:60]:
        print("   ERREUR " + x)
    return not erreurs

partiel = "--partiel" in sys.argv
ok = all([valider(d, partiel) for d in sys.argv[1:] if not d.startswith("--")])
sys.exit(0 if ok else 1)
