"""Valide un fichier mesures/<bloc>/<candidat>.jsonl selon mesures/CONSIGNES.md.

Contrôle le format de chaque ligne, les catégories (lues dans CONSIGNES.md), les fichiers
et pages cités, et retrouve chaque `citation` dans le texte de ses sources (comparaison
insensible à la ponctuation, à la casse et aux sauts de ligne).

Usage : python3 -I outils/valider_mesures.py mesures/3-centre/philippe-horizons.jsonl [...] [--numeros 142]
(--numeros N : dernier numéro officiel attendu ; signale tout numéro manquant de 1 à N)
Un dossier de travail (mesures/_travail/<bloc>/<candidat>/p1/) est validé comme un seul fichier :
ses 01.jsonl, 02.jsonl... sont lus dans l'ordre, et les id doivent être uniques sur l'ensemble.
Code de sortie 1 s'il reste des erreurs.
"""
import collections, json, os, re, sys, unicodedata

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
consignes = open(os.path.join(R, "mesures", "CONSIGNES.md"), encoding="utf-8").read()
section = consignes.split("## Catégories", 1)[1].split("\n## ", 1)[0]
CATEGORIES = set(re.findall(r"^\| `([a-z-]+)` \|", section, flags=re.M))
TYPES = {"cible", "cout", "economie", "recette", "montant", "taux", "effectif", "duree", "date", "reference", "autre"}
INSTRUMENTS = {"constitution", "referendum", "loi", "ordonnance", "decret", "budget", "europe", "negociation", "autre", None}
PRECISIONS = {"chiffree", "precise", "intention"}
STATUTS = {"programme-2027", "ancien"}
CHAMPS = ["id", "candidat", "categorie", "categories_secondaires", "tags", "intitule", "detail", "chiffres",
          "echeance", "instrument", "precision", "numero_officiel", "citation", "sources", "document_statut"]

def norm(s):
    s = unicodedata.normalize("NFKC", s).lower().replace("­", "")
    s = re.sub(r"-\s+", "", s)               # césure en fin de ligne (« nue-» + saut ou espace)
    return " ".join(re.sub(r"[\W_]+", " ", s).split())

_cache = {}
def pages_de(fichier):
    if fichier not in _cache:
        txt = open(os.path.join(R, fichier), encoding="utf-8").read()
        corps = txt.split("\n---\n", 1)[1] if txt.startswith("---") else txt
        parts = re.split(r"^\[page (\d+)\]$", corps, flags=re.M)
        if len(parts) == 1:
            _cache[fichier] = {None: norm(corps)}
        else:
            _cache[fichier] = {int(parts[i]): norm(parts[i + 1]) for i in range(1, len(parts), 2)}
    return _cache[fichier]

DERNIER = int(sys.argv[sys.argv.index("--numeros") + 1]) if "--numeros" in sys.argv else None

def lignes(chemin):
    """(étiquette, texte) pour chaque ligne d'un .jsonl, ou de tous les .jsonl d'un dossier de travail."""
    if os.path.isdir(chemin):
        for f in sorted(x for x in os.listdir(chemin) if x.endswith(".jsonl")):
            for n, l in enumerate(open(os.path.join(chemin, f), encoding="utf-8"), 1):
                yield f"{f} ligne {n}", l
    else:
        for n, l in enumerate(open(chemin, encoding="utf-8"), 1):
            yield f"ligne {n}", l

def prefixe(chemin):
    parts = os.path.abspath(chemin).split(os.sep)
    if "_travail" in parts:                  # mesures/_travail/<bloc>/<candidat>/p1
        return parts[parts.index("_travail") + 2]
    return os.path.basename(chemin)[:-6]

def valider(chemin):
    erreurs, avert = [], []
    attendu = prefixe(chemin)
    vus, cats, numeros = set(), collections.Counter(), []
    for n, ligne in lignes(chemin):
        if not ligne.strip():
            continue
        e = lambda msg: erreurs.append(f"{n}: {msg}")
        try:
            m = json.loads(ligne)
        except json.JSONDecodeError as x:
            e(f"JSON invalide ({x})"); continue
        manque = [c for c in CHAMPS if c not in m]
        if manque:
            e(f"champs manquants {manque}"); continue
        i = m["id"]
        if not re.fullmatch(re.escape(attendu) + r"-\d{3,}", str(i)): e(f"id '{i}' ne suit pas {attendu}-NNN")
        if i in vus: e(f"id en double '{i}'")
        vus.add(i)
        if m["categorie"] not in CATEGORIES: e(f"catégorie inconnue '{m['categorie']}'")
        cats[m["categorie"]] += 1
        for c in m["categories_secondaires"]:
            if c not in CATEGORIES: e(f"catégorie secondaire inconnue '{c}'")
            if c == m["categorie"]: e("catégorie secondaire = catégorie principale")
        if not isinstance(m["tags"], list) or not m["tags"]: e("tags vides")
        if not isinstance(m["detail"], str): e("detail doit être une chaîne (vide permise)")
        for k in ("intitule", "citation"):
            if not isinstance(m[k], str) or not m[k].strip(): e(f"{k} vide")
        if len(m["citation"]) > 300: e("citation > 300 caractères")
        if m["instrument"] not in INSTRUMENTS: e(f"instrument inconnu '{m['instrument']}'")
        if m["precision"] not in PRECISIONS: e(f"precision inconnue '{m['precision']}'")
        if m["document_statut"] not in STATUTS: e(f"document_statut inconnu '{m['document_statut']}'")
        for ch in m["chiffres"]:
            if not isinstance(ch, dict) or not ch.get("valeur") or ch.get("type") not in TYPES:
                e(f"chiffre mal formé {ch}")
        if (m["precision"] == "chiffree") != any(c.get("type") != "reference" for c in m["chiffres"] if isinstance(c, dict)):
            avert.append(f"{n} ({i}): precision '{m['precision']}' mais {len(m['chiffres'])} chiffre(s)")
        if m["numero_officiel"]:
            numeros.append(m["numero_officiel"])
        if not m["sources"]:
            e("aucune source"); continue
        cit, trouve = norm(m["citation"]), False
        for s in m["sources"]:
            f, p = s.get("fichier", ""), s.get("page")
            if not f.startswith("corpus/") or not os.path.exists(os.path.join(R, f)):
                e(f"fichier source introuvable '{f}'"); continue
            pages = pages_de(f)
            if None in pages:
                if p is not None: e(f"page {p} donnée pour une page web ({f})")
                trouve |= cit in pages[None]
            elif p not in pages:
                e(f"page {p} absente de {f}")
            else:
                trouve |= cit in pages[p]
        if not trouve:
            e(f"citation introuvable dans les sources citées : « {m['citation'][:80]}… »")
    nums = sorted({int(x) for x in re.findall(r"\d+", " ".join(numeros))}) if numeros else []
    fin = max(nums[-1] if nums else 0, DERNIER or 0)
    trous = [k for k in range(1, fin + 1) if k not in nums] if (nums or DERNIER) else []
    print(f"== {chemin}: {len(vus)} mesures, {len(erreurs)} erreur(s), {len(avert)} avertissement(s)")
    print("   catégories : " + ", ".join(f"{c} {k}" for c, k in cats.most_common()))
    if trous:
        print(f"   numéros officiels manquants : {trous}")
    for x in erreurs[:60]:
        print("   ERREUR " + x)
    for x in avert[:20]:
        print("   avert. " + x)
    return not erreurs

fichiers = [a for a in sys.argv[1:] if not a.startswith("--") and not a.isdigit()]
ok = all([valider(c) for c in fichiers])
sys.exit(0 if ok else 1)
