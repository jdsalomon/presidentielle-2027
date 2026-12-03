"""Valide les vérifications (f*.jsonl) d'une unité, selon verification/faits/CONSIGNES.md.

Usage : python3 -I outils/valider_faits.py verification/faits/_travail/<candidat>/<thème> [--partiel] [--revision]
  --revision : valide la reprise des sources (r*.jsonl, refs listées dans revision.json, champ source_primaire)
Le dossier contient elements.json (la liste à vérifier, écrite par outils/verifier_faits.py).
Contrôle le format, les verdicts, que chaque ref est dans la liste, que chaque élément est vérifié une fois
(sauf --partiel), et qu'un verdict autre que « invérifiable » s'appuie sur au moins une source avec URL et extrait.
Code de sortie 1 s'il reste des erreurs.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources   # noqa: E402

VERDICTS = {"exact", "approximatif", "trompeur", "faux", "invérifiable", "sous-estime", "surestime"}
SOURCE_CAND = {"conforme", "deformee", "introuvable", "absente"}
CALCUL = {"juste", "erreur", "non-applicable"}
CHAMPS = ["ref", "enonce", "verdict", "source_candidat", "calcul", "realite", "explication", "sources_verification"]

def valider(dossier, partiel, revision=False):
    elements = json.load(open(os.path.join(dossier, "elements.json"), encoding="utf-8"))
    attendus = [e["ref"] for e in elements["a_verifier"]]
    if revision:      # reprise des sources : seulement les refs de revision.json, dans r*.jsonl
        attendus = json.load(open(os.path.join(dossier, "revision.json"), encoding="utf-8"))["refs"]
    connus = set(attendus) | set(elements.get("refs_contexte", []))
    erreurs, vus, ninc = [], [], 0
    for f in sorted(x for x in os.listdir(dossier) if re.fullmatch(("r" if revision else "f") + r"\d+\.jsonl", x)):
        for n, l in enumerate(open(os.path.join(dossier, f), encoding="utf-8"), 1):
            if not l.strip():
                continue
            e = lambda msg: erreurs.append(f"{f} ligne {n}: {msg}")
            try:
                m = json.loads(l)
            except json.JSONDecodeError as x:
                e(f"JSON invalide ({x})"); continue
            if m.get("type") in ("incoherence", "omission"):
                ninc += 1
                if not m.get("refs"): e("incohérence sans refs")
                inconnues = [r for r in m.get("refs", []) if r not in connus]
                if inconnues: e(f"refs inconnues {inconnues}")
                if not str(m.get("explication", "")).strip(): e("explication vide")
                continue
            manque = [c for c in CHAMPS if c not in m]
            if manque:
                e(f"champs manquants {manque}"); continue
            if m["ref"] not in attendus: e(f"ref '{m['ref']}' absente de la liste à vérifier")
            if m["ref"] in vus: e(f"ref '{m['ref']}' vérifiée deux fois")
            vus.append(m["ref"])
            if m["verdict"] not in VERDICTS: e(f"verdict inconnu '{m['verdict']}'")
            if m["source_candidat"] not in SOURCE_CAND: e(f"source_candidat inconnu '{m['source_candidat']}'")
            if m["calcul"] not in CALCUL: e(f"calcul inconnu '{m['calcul']}'")
            for k in ("enonce", "realite", "explication"):
                if not str(m[k]).strip(): e(f"{k} vide")
            sv = m["sources_verification"]
            if not isinstance(sv, list): e("sources_verification doit être une liste"); continue
            for s in sv:
                if not isinstance(s, dict) or not str(s.get("url", "")).startswith("http") or not str(s.get("extrait", "")).strip():
                    e(f"source de vérification incomplète (url http et extrait requis) : {str(s)[:80]}")
            if m["verdict"] != "invérifiable" and not sv:
                e(f"verdict '{m['verdict']}' sans source de vérification")
            if revision and m.get("source_primaire") not in ("trouvee", "introuvable"):
                e("source_primaire doit valoir « trouvee » ou « introuvable »")
            if revision and m.get("source_primaire") == "trouvee" and sources.preuve(sv) not in ("officielle", "institut"):
                e("source_primaire « trouvee » mais aucune source officielle ou d'institut dans sources_verification")
            if (m["verdict"] in ("faux", "trompeur", "sous-estime", "surestime") and m["calcul"] != "erreur"
                    and sources.preuve(sv) not in ("officielle", "institut")):
                e(f"verdict '{m['verdict']}' ({m['ref']}) appuyé seulement sur la presse ou des sites secondaires : "
                  "trouver la source officielle ou l'évaluation d'institut, sinon adoucir le verdict (approximatif ou invérifiable)")
    manquants = [r for r in attendus if r not in vus]
    if manquants and not partiel:
        erreurs.append(f"{len(manquants)} élément(s) non vérifié(s) : {', '.join(manquants[:15])}{' …' if len(manquants) > 15 else ''}")
    print(f"== {dossier}: {len(vus)}/{len(attendus)} éléments vérifiés, {ninc} incohérence(s), {len(erreurs)} erreur(s)")
    for x in erreurs[:60]:
        print("   ERREUR " + x)
    return not erreurs

partiel = "--partiel" in sys.argv
ok = all([valider(d, partiel, "--revision" in sys.argv) for d in sys.argv[1:] if not d.startswith("--")])
sys.exit(0 if ok else 1)
