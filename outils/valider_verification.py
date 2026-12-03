"""Valide les affirmations (a*.jsonl) et chiffrages (b*.jsonl) selon verification/CONSIGNES.md.

Usage : python3 -I outils/valider_verification.py <dossier ou fichier> [...]
  - dossier de travail verification/_travail/<bloc>/<candidat>/p1/ : ses a*.jsonl et b*.jsonl, validés ensemble ;
  - fichiers finaux verification/<bloc>/<candidat>.affirmations.jsonl ou .chiffrages.jsonl.
Contrôle le format, les catégories, les id de mesures (qui doivent exister dans mesures/<bloc>/<candidat>.jsonl),
et retrouve chaque `citation` dans les pages citées du corpus. Code de sortie 1 s'il reste des erreurs.
"""
import json, os, re, sys, unicodedata

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
consignes = open(os.path.join(R, "mesures", "CONSIGNES.md"), encoding="utf-8").read()
section = consignes.split("## Catégories", 1)[1].split("\n## ", 1)[0]
CATEGORIES = set(re.findall(r"^\| `([a-z-]+)` \|", section, flags=re.M))
TYPES_A = {"constat", "prevision", "budget-global"}
TYPES_B = {"cout", "economie", "recette", "financement", "source"}
STATUTS = {"programme-2027", "ancien"}
CHAMPS_A = ["id", "candidat", "categorie", "tags", "type", "affirmation", "chiffres", "source_citee", "citation",
            "sources", "mesures_liees", "document_statut"]
CHAMPS_B = ["mesures", "type", "valeur", "objet", "source_citee", "citation", "sources"]

def norm(s):
    s = unicodedata.normalize("NFKC", s).lower().replace("­", "")
    s = re.sub(r"-\s+", "", s)
    return " ".join(re.sub(r"[\W_]+", " ", s).split())

_cache = {}
def pages_de(fichier):
    if fichier not in _cache:
        txt = open(os.path.join(R, fichier), encoding="utf-8").read()
        corps = txt.split("\n---\n", 1)[1] if txt.startswith("---") else txt
        parts = re.split(r"^\[page (\d+)\]$", corps, flags=re.M)
        _cache[fichier] = ({None: norm(corps)} if len(parts) == 1 else
                           {int(parts[i]): norm(parts[i + 1]) for i in range(1, len(parts), 2)})
    return _cache[fichier]

def candidat_de(chemin):
    parts = os.path.abspath(chemin).split(os.sep)
    if "_travail" in parts:                   # verification/_travail/<bloc>/<candidat>/p1
        i = parts.index("_travail")
        return parts[i + 1], parts[i + 2]
    return parts[-2], os.path.basename(chemin).split(".")[0]

def lignes(chemin, prefixe):
    if os.path.isdir(chemin):
        for f in sorted(x for x in os.listdir(chemin) if x.startswith(prefixe) and x.endswith(".jsonl")):
            for n, l in enumerate(open(os.path.join(chemin, f), encoding="utf-8"), 1):
                yield f"{f} ligne {n}", l
    elif os.path.basename(chemin).split(".")[1:2] == [{"a": "affirmations", "b": "chiffrages"}[prefixe]]:
        for n, l in enumerate(open(chemin, encoding="utf-8"), 1):
            yield f"ligne {n}", l

def verifier_source_citee(sc, e):
    if sc is None:
        return
    if not isinstance(sc, dict) or not str(sc.get("texte") or "").strip():
        e("source_citee doit être null ou {\"texte\": …, \"precision\": …, \"url\": …}")

def verifier_citation(m, e):
    if not isinstance(m["citation"], str) or not m["citation"].strip():
        e("citation vide"); return
    if len(m["citation"]) > 300:
        e("citation > 300 caractères")
    if not m["sources"]:
        e("aucune source"); return
    cit, trouve = norm(m["citation"]), False
    for s in m["sources"]:
        f, p = s.get("fichier", ""), s.get("page")
        if not f.startswith("corpus/") or not os.path.exists(os.path.join(R, f)):
            e(f"fichier source introuvable '{f}'"); continue
        pages = pages_de(f)
        if None in pages:
            if p is not None:
                e(f"page {p} donnée pour une page web ({f})")
            trouve |= cit in pages[None]
        elif p not in pages:
            e(f"page {p} absente de {f}")
        else:
            trouve |= cit in pages[p]
    if not trouve:
        e(f"citation introuvable dans les sources citées : « {m['citation'][:80]}… »")

def valider(chemin):
    bloc, cand = candidat_de(chemin)
    fm = os.path.join(R, "mesures", bloc, cand + ".jsonl")
    if not os.path.exists(fm):
        print(f"== {chemin}: fichier de mesures introuvable ({fm})"); return False
    ids_mesures = {json.loads(l)["id"] for l in open(fm, encoding="utf-8") if l.strip()}
    erreurs, vus, na, nb = [], set(), 0, 0
    for n, ligne in lignes(chemin, "a"):
        if not ligne.strip():
            continue
        e = lambda msg: erreurs.append(f"{n}: {msg}")
        try:
            m = json.loads(ligne)
        except json.JSONDecodeError as x:
            e(f"JSON invalide ({x})"); continue
        manque = [c for c in CHAMPS_A if c not in m]
        if manque:
            e(f"champs manquants {manque}"); continue
        na += 1
        if not re.fullmatch(re.escape(cand) + r"-a\d{3,}", str(m["id"])): e(f"id '{m['id']}' ne suit pas {cand}-aNNN")
        if m["id"] in vus: e(f"id en double '{m['id']}'")
        vus.add(m["id"])
        if m["categorie"] not in CATEGORIES: e(f"catégorie inconnue '{m['categorie']}'")
        if not isinstance(m["tags"], list) or not m["tags"]: e("tags vides")
        if m["type"] not in TYPES_A: e(f"type inconnu '{m['type']}' (constat, prevision ou budget-global)")
        if not str(m["affirmation"]).strip(): e("affirmation vide")
        for ch in m["chiffres"]:
            if not isinstance(ch, dict) or not ch.get("valeur"): e(f"chiffre mal formé {ch}")
        verifier_source_citee(m["source_citee"], e)
        inconnues = [x for x in m["mesures_liees"] if x not in ids_mesures]
        if inconnues: e(f"mesures_liees inconnues {inconnues}")
        if m["document_statut"] not in STATUTS: e(f"document_statut inconnu '{m['document_statut']}'")
        verifier_citation(m, e)
    for n, ligne in lignes(chemin, "b"):
        if not ligne.strip():
            continue
        e = lambda msg: erreurs.append(f"{n}: {msg}")
        try:
            m = json.loads(ligne)
        except json.JSONDecodeError as x:
            e(f"JSON invalide ({x})"); continue
        manque = [c for c in CHAMPS_B if c not in m]
        if manque:
            e(f"champs manquants {manque}"); continue
        nb += 1
        if not m["mesures"]: e("aucune mesure")
        inconnues = [x for x in m["mesures"] if x not in ids_mesures]
        if inconnues: e(f"mesures inconnues {inconnues}")
        if m["type"] not in TYPES_B: e(f"type inconnu '{m['type']}'")
        if not str(m["valeur"]).strip(): e("valeur vide")
        verifier_source_citee(m["source_citee"], e)
        verifier_citation(m, e)
    print(f"== {chemin}: {na} affirmations, {nb} chiffrages, {len(erreurs)} erreur(s)")
    for x in erreurs[:60]:
        print("   ERREUR " + x)
    return not erreurs

ok = all([valider(c) for c in sys.argv[1:] if not c.startswith("--")])
sys.exit(0 if ok else 1)
