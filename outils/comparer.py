"""Relie les mesures des candidats à des sujets de comparaison, et résume la position de chacun, sujet par sujet.

Pour chaque thème (les catégories de mesures/CONSIGNES.md) :
1. sujets : un agent lit toutes les mesures du thème (catégorie principale ou secondaire), définit les sujets de
   comparaison (des questions précises : « Quel âge légal de départ à la retraite ? ») et range chaque mesure
   dans son ou ses sujets -> comparaison/_travail/<thème>/sujets.json ;
2. positions : un agent par lot de sujets écrit, pour chaque candidat qui a des mesures sur le sujet, sa position
   (une valeur courte, formulée de la même façon pour les candidats qui disent la même chose, et une ou deux
   phrases), avec les id des mesures sur lesquelles elle repose -> comparaison/_travail/<thème>/positions-<k>.json ;
   puis un agent relit toutes les valeurs du thème et fusionne celles qui disent la même chose en mots différents
   -> comparaison/_travail/<thème>/harmonisation.json ;
3. assemblage -> comparaison/<thème>.jsonl (un sujet par ligne, avec les positions) et comparaison/<thème>.md,
   puis comparaison/liens.csv (mesure -> sujets), comparaison/positions.csv et comparaison/README.md (sommaire).
Chaque réponse d'agent est vérifiée : ce qui est valide est gardé (un slug mal recopié est corrigé s'il est proche
d'un slug existant), le reste est écarté, puis seules les mesures encore sans sujet, ou les positions encore
manquantes, sont redemandées (ESSAIS_MAX tours).

Reprise : relancer la même commande ; ce qui est déjà dans _travail n'est pas refait.
Pour refaire un thème : supprimer comparaison/_travail/<thème>/ et comparaison/<thème>.*
Les agents tournent sur l'abonnement : ANTHROPIC_API_KEY est retirée de leur environnement.

Usage : python3 -I outils/comparer.py [thème ...] [--jobs 6] [--modele sonnet]
  sans thème : tous ceux qui ne sont pas finis (pas de comparaison/_travail/<thème>/harmonisation.json)
  --rendre   : refait seulement les fichiers rendus (md, csv, sommaire) à partir de comparaison/*.jsonl
  --maj      : après un ajout de mesures (outils/extraire.py --ajout, nouveau candidat, candidat réextrait) : range les
               mesures nouvelles dans les sujets existants (ou de nouveaux sujets), retire celles qui ont disparu, réécrit
               seulement les positions des candidats dont les mesures ont changé sur un sujet, puis harmonise ces sujets
"""
import argparse, collections, concurrent.futures as cf, csv, datetime, difflib, glob, json, os, re, subprocess, sys, threading, time, unicodedata

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(R, "comparaison")
T = os.path.join(C, "_travail")
PLAFOND = 45000          # mots de mesures par agent de positions (même plafond que l'extraction)
ESSAIS_MAX = 3
DUREE_MAX = 2 * 3600
ATTENTE_LIMITE = 20 * 60

consignes = open(os.path.join(R, "mesures", "CONSIGNES.md"), encoding="utf-8").read()
section = consignes.split("## Catégories", 1)[1].split("\n## ", 1)[0]
THEMES = dict(re.findall(r"^\| `([a-z-]+)` \| (.+?) \|$", section, flags=re.M))

CANDS, MESURES = {}, []          # CANDS : dossier -> nom, bloc (dans l'ordre des blocs)
for chemin in sorted(glob.glob(os.path.join(R, "mesures", "[0-9]*", "*.jsonl"))):
    bloc, cand = os.path.basename(os.path.dirname(chemin)), os.path.basename(chemin)[:-6]
    for l in open(chemin, encoding="utf-8"):
        if l.strip():
            m = json.loads(l)
            m["_cand"] = cand
            MESURES.append(m)
            CANDS.setdefault(cand, {"nom": m["candidat"], "bloc": bloc})
PAR_ID = {m["id"]: m for m in MESURES}
RANG = {c: i for i, c in enumerate(CANDS)}
PAR_NOM = {v["nom"]: k for k, v in CANDS.items()}

def court(cand):                 # « Jean-Luc Mélenchon » -> « Mélenchon », « Marine Le Pen » -> « Le Pen »
    nom = CANDS[cand]["nom"]
    return nom.split(" ", 1)[1] if " " in nom else nom

verrou = threading.Lock()
reprise_apres = [0.0]

def log(msg):
    ligne = f"{datetime.datetime.now():%H:%M:%S} {msg}"
    with verrou:
        print(ligne, flush=True)
        with open(os.path.join(T, "comparer.log"), "a", encoding="utf-8") as f:
            f.write(ligne + "\n")

# ---------- agents ----------

def lancer_claude(args_claude, prompt, journal):
    env = dict(os.environ)
    env.pop("ANTHROPIC_API_KEY", None)   # ne suffit pas seul : voir --setting-sources plus bas
    while time.time() < reprise_apres[0]:
        time.sleep(30)
    with places:
        with open(journal, "w", encoding="utf-8") as j:
            try:
                subprocess.run(["claude", "-p", "--safe-mode", "--strict-mcp-config", "--setting-sources", "project,local"] + args_claude,
                               input=prompt, stdout=j, stderr=subprocess.STDOUT, text=True,
                               cwd=R, env=env, timeout=DUREE_MAX)
            except subprocess.TimeoutExpired:
                return {"is_error": True, "result": "délai dépassé"}
    fin = None
    for l in open(journal, encoding="utf-8"):
        try:
            ev = json.loads(l)
        except json.JSONDecodeError:
            continue
        if isinstance(ev, dict) and ev.get("type") == "system" and ev.get("apiKeySource") not in (None, "none"):
            # garde-fou : un agent qui ne tourne pas sur l'abonnement arrête tout (voir --setting-sources ci-dessus)
            print(f"ARRÊT : un agent a utilisé une clé API ({ev.get('apiKeySource')}) au lieu de l'abonnement", flush=True)
            os._exit(3)
        if isinstance(ev, dict) and ev.get("type") == "result":
            fin = ev
    return fin or {"is_error": True, "result": open(journal, encoding="utf-8").read()[-500:]}

def noter_conso(unite, fin, statut):
    u = fin.get("usage") or {}
    champs = [f"{datetime.datetime.now():%Y-%m-%d %H:%M}", unite,
              str(round((fin.get("duration_ms") or 0) / 60000, 1)),
              str(u.get("input_tokens", "")), str(u.get("cache_read_input_tokens", "")),
              str(u.get("cache_creation_input_tokens", "")), str(u.get("output_tokens", "")),
              str(round(fin.get("total_cost_usd") or 0, 2)), statut]
    chemin = os.path.join(T, "consommation.tsv")
    with verrou:
        neuf = not os.path.exists(chemin)
        with open(chemin, "a", encoding="utf-8") as f:
            if neuf:
                f.write("date\tunite\tminutes\tentree\tcache_lu\tcache_ecrit\tsortie\tprix_liste_usd\tstatut\n")
            f.write("\t".join(champs) + "\n")

def appeler(unite, prompt, schema):
    """Un appel d'agent ; attend et recommence si la limite d'usage est atteinte. Renvoie la réponse structurée ou None."""
    args = ["--model", MODELE, "--tools", "", "--output-format", "json", "--json-schema", json.dumps(schema)]
    journal = os.path.join(T, "journaux", f"{unite.replace('/', '-')}.json")
    fin = lancer_claude(args, prompt, journal)
    while fin.get("is_error") and re.search(r"limit|rate|429|overloaded", str(fin.get("result", "")), re.I):
        noter_conso(unite, fin, "limite")
        log(f"limite d'usage ({unite}) : pause de {ATTENTE_LIMITE // 60} min")
        reprise_apres[0] = max(reprise_apres[0], time.time() + ATTENTE_LIMITE)
        fin = lancer_claude(args, prompt, journal)
    res = fin.get("structured_output")
    noter_conso(unite, fin, "ok" if res is not None else "erreur")
    if res is None:
        log(f"{unite} : pas de réponse structurée ({str(fin.get('result'))[:150]})")
    return res

def slugifier(x):
    x = unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", x).strip("-") or "sujet"

def proche(x, connus):
    """x s'il est connu, sinon le slug connu le plus proche (faute de frappe), sinon None."""
    if x in connus:
        return x
    p = difflib.get_close_matches(x, list(connus), n=1, cutoff=0.8)
    return p[0] if p else None

def demander(unite, prompt, schema, verifier):
    """Pose la question jusqu'à une réponse sans erreur (ESSAIS_MAX essais), en renvoyant les erreurs à l'agent."""
    texte = prompt
    for essai in range(1, ESSAIS_MAX + 1):
        res = appeler(f"{unite}-{essai}", texte, schema)
        if res is None:
            continue
        erreurs = verifier(res)
        if not erreurs:
            return res
        log(f"{unite} essai {essai} : {len(erreurs)} erreur(s) : " + " ; ".join(erreurs[:5]))
        texte = (prompt + "\n\nTa réponse précédente, ci-dessous, contenait ces erreurs. Refais la réponse complète en les corrigeant.\n"
                 + "\n".join(f"- {e}" for e in erreurs[:80]) + "\n\nRéponse précédente :\n" + json.dumps(res, ensure_ascii=False))
    return None

def plage(ns):
    """[1, 2, 3, 7] -> « 1-3, 7 »"""
    out, ns = [], sorted(ns)
    for n in ns:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(f"{a}-{b}" if a != b else f"{a}" for a, b in out)

def chiffres_txt(m):
    return " ; ".join(f"{c['valeur']} {c.get('unite', '')}".strip() for c in m["chiffres"])

# ---------- 1. sujets ----------

SCHEMA_SUJETS = {
    "type": "object",
    "properties": {
        "sujets": {"type": "array", "items": {"type": "object", "properties": {
            "slug": {"type": "string"}, "question": {"type": "string"}, "description": {"type": "string"}},
            "required": ["slug", "question", "description"]}},
        "affectations": {"type": "array", "items": {"type": "object", "properties": {
            "n": {"type": "integer"}, "sujets": {"type": "array", "items": {"type": "string"}}},
            "required": ["n", "sujets"]}}},
    "required": ["sujets", "affectations"]}

PROMPT_SUJETS = """Tu prépares la comparaison des programmes des candidats à l'élection présidentielle française de 2027, sur le thème « {theme} » ({couvre}).

Voici toutes les mesures des candidats qui touchent ce thème, une par ligne : n | candidat | intitulé | chiffres.
Un * devant l'intitulé signale une mesure dont le thème principal est un autre : elle ne touche celui-ci qu'en partie.

{lignes}

Ton travail :
1. Définis les sujets de comparaison du thème. Un sujet est une question précise sur laquelle on peut mettre les candidats côte à côte, par exemple « Quel âge légal de départ à la retraite ? » ou « Quelle place pour le nucléaire dans la production d'électricité ? », et pas un intitulé vague comme « Les retraites ». Il doit être assez précis pour que les réponses des candidats se comparent, et assez large pour réunir tous ceux qui traitent la même question, même s'ils y répondent de façon opposée ou par des moyens différents. Formule la question de façon neutre, sans reprendre le vocabulaire d'un camp. Un sujet qui ne concerne qu'un candidat est permis quand sa mesure n'entre dans aucune autre question.
2. Range chaque mesure dans le ou les sujets auxquels elle répond : le plus souvent un seul, plusieurs si elle répond à plusieurs questions. Chaque mesure sans * reçoit au moins un sujet. Une mesure marquée * qui n'apporte rien à la comparaison sur ce thème reçoit une liste vide.

Réponds avec :
- sujets : pour chacun un slug (court, en minuscules et tirets, ex. « age-legal »), la question, et une description d'une phrase de ce qu'il couvre ;
- affectations : pour chaque n de la liste, les slugs de ses sujets.
"""

PROMPT_COMPLEMENT = """Tu prépares la comparaison des programmes des candidats à l'élection présidentielle française de 2027, sur le thème « {theme} » ({couvre}).

Les sujets de comparaison de ce thème sont déjà définis (slug : question) :
{sujets}

Range dans ces sujets les mesures ci-dessous (n | candidat | intitulé | chiffres ; un * devant l'intitulé signale une mesure dont le thème principal est un autre) :

{lignes}

Chaque mesure va dans le ou les sujets auxquels elle répond. Si l'une ne répond à aucun sujet existant, crée un nouveau sujet : une question précise et neutre, sur laquelle on peut mettre les candidats côte à côte. Chaque mesure sans * reçoit au moins un sujet ; une mesure marquée * qui n'apporte rien à la comparaison sur ce thème reçoit une liste vide.
Réponds avec : sujets (seulement les nouveaux, avec slug, question et description ; liste vide s'il n'y en a pas) et affectations (pour chaque n ci-dessus, les slugs de ses sujets).
"""

def faire_sujets(theme):
    sortie = os.path.join(T, theme, "sujets.json")
    if os.path.exists(sortie):
        return json.load(open(sortie, encoding="utf-8"))
    liste = sorted((m for m in MESURES if theme == m["categorie"] or theme in m["categories_secondaires"]),
                   key=lambda m: (RANG[m["_cand"]], m["id"]))
    lignes = []
    for n, m in enumerate(liste, 1):
        ch = chiffres_txt(m)
        lignes.append(f"{n} | {CANDS[m['_cand']]['nom']} | {'' if m['categorie'] == theme else '*'}{m['intitule']}"
                      + (f" | {ch}" if ch else ""))

    sujets, affect = [], {}          # affect : n -> slugs ([] = mesure * écartée)

    def integrer(res):
        connus = {x["slug"] for x in sujets}
        renomme = {}
        for x in res["sujets"]:
            slug = slugifier(x["slug"])
            renomme[x["slug"]] = slug
            if slug not in connus:
                sujets.append({"slug": slug, "question": x["question"], "description": x["description"]})
                connus.add(slug)
        for a in res["affectations"]:
            if 1 <= a["n"] <= len(liste):
                ss = [proche(renomme.get(x, x), connus) for x in a["sujets"]]
                affect[a["n"]] = list(dict.fromkeys(affect.get(a["n"], []) + [x for x in ss if x]))

    def manquantes():
        return [n for n in range(1, len(liste) + 1)
                if n not in affect or (not affect[n] and liste[n - 1]["categorie"] == theme)]

    log(f"début sujets {theme} ({len(liste)} mesures)")
    for essai in range(1, ESSAIS_MAX + 1):
        if not sujets:
            prompt = PROMPT_SUJETS.format(theme=theme, couvre=THEMES[theme], lignes="\n".join(lignes))
        else:              # seulement les mesures encore sans sujet, avec les sujets déjà définis
            prompt = PROMPT_COMPLEMENT.format(theme=theme, couvre=THEMES[theme],
                                              sujets="\n".join(f"{x['slug']} : {x['question']}" for x in sujets),
                                              lignes="\n".join(lignes[n - 1] for n in manquantes()))
        res = appeler(f"{theme}/sujets-{essai}", prompt, SCHEMA_SUJETS)
        if res is not None:
            integrer(res)
        reste = manquantes()
        if sujets and not reste:
            break
        log(f"{theme}/sujets essai {essai} : {len(reste)} mesure(s) encore sans sujet ({plage(reste)})")
    if not sujets or manquantes():
        log(f"ÉCHEC sujets {theme}")
        return None
    res = {"sujets": sujets, "affectations": [{"n": n, "sujets": v} for n, v in sorted(affect.items())]}
    par_sujet = collections.defaultdict(list)
    for a in res["affectations"]:
        for s in dict.fromkeys(a["sujets"]):
            if liste[a["n"] - 1]["id"] not in par_sujet[s]:
                par_sujet[s].append(liste[a["n"] - 1]["id"])
    sujets = [dict(s, mesures=sorted(par_sujet[s["slug"]], key=lambda i: (RANG[PAR_ID[i]["_cand"]], i)))
              for s in res["sujets"] if par_sujet[s["slug"]]]
    ecartees = [liste[a["n"] - 1]["id"] for a in res["affectations"] if not a["sujets"]]
    out = {"theme": theme, "mesures_lues": len(liste), "ecartees": ecartees, "sujets": sujets}
    os.makedirs(os.path.dirname(sortie), exist_ok=True)
    json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(f"sujets {theme} : {len(sujets)} sujets, {len(liste) - len(ecartees)} mesures rangées, {len(ecartees)} écartées (*)")
    return out

# ---------- 2. positions ----------

SCHEMA_POSITIONS = {
    "type": "object",
    "properties": {"positions": {"type": "array", "items": {"type": "object", "properties": {
        "sujet": {"type": "string"}, "candidat": {"type": "string"}, "valeur": {"type": "string"},
        "position": {"type": "string"}, "mesures": {"type": "array", "items": {"type": "string"}}},
        "required": ["sujet", "candidat", "valeur", "position", "mesures"]}}},
    "required": ["positions"]}

PROMPT_POSITIONS = """Tu compares les programmes des candidats à l'élection présidentielle française de 2027, sur le thème « {theme} ».

Pour chaque sujet ci-dessous (slug : question), tu as les candidats qui ont des mesures sur ce sujet, et leurs mesures : id : intitulé — détail | chiffres | échéance. [ancien] signale une mesure tirée d'un document antérieur à la campagne 2027.

{blocs}

Pour chaque sujet, et pour chaque candidat listé sous ce sujet, écris sa position :
- valeur : le cœur de sa réponse à la question, en quelques mots, sans les nuances (elles vont dans « position »). Les candidats qui donnent la même réponse de fond reçoivent exactement la même valeur, mot pour mot, même si leurs modalités diffèrent : « 60 ans » pour tous ceux qui fixent l'âge de départ à 60 ans, que l'un ajoute 55 ans pour les métiers pénibles ou qu'un autre y arrive en abrogeant la réforme de 2023. Cherche le plus petit nombre de valeurs distinctes qui reste fidèle ; avant de répondre, relis les valeurs de chaque sujet et fusionne celles qui disent la même chose en mots différents (« indexation sur les prix » et « indexation sur l'inflation »). S'il ne répond pas directement à la question, la valeur résume ce qu'il propose sur le sujet.
- position : une ou deux phrases qui résument fidèlement ses mesures sur le sujet, chiffres compris.
- mesures : les id des mesures sur lesquelles repose la position, parmi celles listées pour lui sous ce sujet.
Fidélité : n'ajoute rien qui ne soit dans ses mesures, ne porte aucun jugement, et ne déduis pas sa position de ce qu'il ne dit pas (ne pas parler de l'âge légal n'est pas « maintenir » l'âge actuel).
N'écris rien pour un candidat qui n'est pas listé sous un sujet. Dans « sujet », reprends le slug ; dans « candidat », l'identifiant entre parenthèses.
"""

def groupes(s):
    g = collections.OrderedDict()
    for i in s["mesures"]:
        g.setdefault(PAR_ID[i]["_cand"], []).append(i)
    return g

def bloc_sujet(s, deja=None):
    out = [f"### {s['slug']} : {s['question']}", s["description"]]
    if deja:
        out.append("Valeurs déjà données à d'autres candidats sur ce sujet (reprends-les mot pour mot si la réponse est la même) : "
                   + ", ".join(f"« {v} »" for v in deja))
    for cand, ids in groupes(s).items():
        out.append(f"- {CANDS[cand]['nom']} ({cand})")
        for i in ids:
            m = PAR_ID[i]
            t = f"  - {i} : {m['intitule']}"
            if m["detail"]:
                t += f" — {m['detail']}"
            if m["chiffres"]:
                t += " | chiffres : " + chiffres_txt(m)
            if m["echeance"]:
                t += f" | échéance : {m['echeance']}"
            if m["document_statut"] == "ancien":
                t += " [ancien]"
            out.append(t)
    return "\n".join(out)

def faire_positions(theme, sujets, k, lot):
    """Positions d'un lot de sujets. Les positions valides sont gardées ; seules les manquantes sont redemandées."""
    sortie = os.path.join(T, theme, f"positions-{k}.json")
    if os.path.exists(sortie):
        return json.load(open(sortie, encoding="utf-8"))
    attendu = {(s["slug"], c): set(ids) for s in lot for c, ids in groupes(s).items()}
    slugs = {s["slug"] for s in lot}
    tenues = {}
    log(f"début positions {theme} lot {k} ({len(lot)} sujets, {len(attendu)} positions)")
    for essai in range(1, ESSAIS_MAX + 1):
        manque = {cle for cle in attendu if cle not in tenues}
        if not manque:
            break
        if essai == 1:
            blocs = [bloc_sujet(s) for s in lot]
        else:              # seulement les candidats encore sans position, avec les valeurs déjà employées
            blocs = []
            for s in lot:
                reste = dict(s, mesures=[i for i in s["mesures"] if (s["slug"], PAR_ID[i]["_cand"]) in manque])
                if reste["mesures"]:
                    deja = list(dict.fromkeys(p["valeur"] for (sl, _), p in tenues.items() if sl == s["slug"]))
                    blocs.append(bloc_sujet(reste, deja))
        res = appeler(f"{theme}/positions-{k}-{essai}", PROMPT_POSITIONS.format(theme=theme, blocs="\n\n".join(blocs)),
                      SCHEMA_POSITIONS)
        if res is None:
            continue
        ecartees = 0
        for p in res["positions"]:
            c = PAR_NOM.get(p["candidat"], p["candidat"])
            c = re.sub(r"^.*\((.+)\)\s*$", r"\1", c).strip()
            cle = (proche(p["sujet"], slugs), c)
            ids = [i for i in p["mesures"] if i in attendu.get(cle, ())]      # mesures non listées : retirées
            if cle not in manque or cle in tenues or not ids or not p["valeur"].strip() or not p["position"].strip():
                ecartees += 1
                continue
            tenues[cle] = {"sujet": cle[0], "candidat": c, "valeur": p["valeur"].strip(),
                           "position": p["position"].strip(), "mesures": ids}
        reste = len(attendu) - len(tenues)
        if ecartees or reste:
            log(f"{theme}/positions-{k} essai {essai} : {ecartees} position(s) écartée(s), {reste} encore manquante(s)")
    if len(tenues) < len(attendu):
        log(f"ÉCHEC positions {theme} lot {k}")
        return None
    res = {"positions": list(tenues.values())}
    json.dump(res, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return res

def lots(sujets):
    out, cour, n = [], [], 0
    for s in sujets:
        w = len(bloc_sujet(s).split())
        if cour and n + w > PLAFOND:
            out.append(cour); cour, n = [], 0
        cour.append(s); n += w
    if cour:
        out.append(cour)
    return out

# ---------- 2 bis. harmonisation des valeurs ----------

SCHEMA_HARMO = {
    "type": "object",
    "properties": {"fusions": {"type": "array", "items": {"type": "object", "properties": {
        "sujet": {"type": "string"}, "valeurs": {"type": "array", "items": {"type": "string"}},
        "valeur": {"type": "string"}},
        "required": ["sujet", "valeurs", "valeur"]}}},
    "required": ["fusions"]}

PROMPT_HARMO = """Tu relis la comparaison des programmes des candidats à l'élection présidentielle française de 2027, sur le thème « {theme} ».
Pour chaque sujet, chaque candidat a reçu une valeur courte qui résume sa réponse, afin de regrouper les candidats qui répondent la même chose. Voici, par sujet (slug : question), les valeurs distinctes, chacune avec ses candidats et leurs positions détaillées :

{blocs}

Repère, dans chaque sujet, les valeurs qui disent la même chose sur le fond en mots différents (« indexation sur les prix » et « indexation sur l'inflation ») et donne, pour chaque groupe, la valeur commune à utiliser. Ne fusionne pas des réponses qui diffèrent sur le fond (« 60 ans » et « 62 ans », « abrogation » et « suspension », « indexation sur l'inflation » et « indexation sur les salaires et l'inflation »), ni une réponse précise avec une réponse vague (« indexation sur l'inflation » et « indexer les retraites »). Dans le doute, ne fusionne pas. Liste vide s'il n'y a rien à fusionner.
Dans « sujet », reprends le slug ; dans « valeurs », recopie les valeurs à l'identique.
"""

def harmoniser(theme, sujets, positions):
    """Renvoie {(slug, valeur): valeur commune} ; le résultat de l'agent est gardé dans harmonisation.json."""
    sortie = os.path.join(T, theme, "harmonisation.json")
    valeurs = collections.defaultdict(lambda: collections.OrderedDict())     # slug -> valeur -> [positions]
    rang_sujet = {s["slug"]: i for i, s in enumerate(sujets)}
    for p in sorted(positions, key=lambda p: (rang_sujet[p["sujet"]], RANG[p["candidat"]])):
        valeurs[p["sujet"]].setdefault(p["valeur"].strip(), []).append(p)
    if os.path.exists(sortie):
        res = json.load(open(sortie, encoding="utf-8"))
    else:
        blocs = []
        for s in sujets:
            v = valeurs[s["slug"]]
            if len(v) < 2:
                continue
            blocs.append(f"### {s['slug']} : {s['question']}\n" + "\n".join(
                f"- « {val} » : " + " ; ".join(f"{court(p['candidat'])} : {p['position']}" for p in ps)
                for val, ps in v.items()))

        def verifier(res):
            erreurs, vus = [], set()
            for f in res["fusions"]:
                if f["sujet"] not in valeurs:
                    erreurs.append(f"sujet inconnu : {f['sujet']}"); continue
                if len(set(f["valeurs"])) < 2:
                    erreurs.append(f"{f['sujet']} : une fusion doit réunir au moins deux valeurs")
                if not f["valeur"].strip():
                    erreurs.append(f"{f['sujet']} : valeur commune vide")
                for v in f["valeurs"]:
                    if v not in valeurs[f["sujet"]]:
                        erreurs.append(f"{f['sujet']} : valeur « {v} » absente de ce sujet")
                    if (f["sujet"], v) in vus:
                        erreurs.append(f"{f['sujet']} : valeur « {v} » dans deux fusions")
                    vus.add((f["sujet"], v))
            return erreurs

        if not blocs:
            res = {"fusions": []}
        else:
            log(f"début harmonisation {theme} ({len(blocs)} sujets)")
            res = demander(f"{theme}/harmonisation",
                           PROMPT_HARMO.format(theme=theme, blocs="\n\n".join(blocs)), SCHEMA_HARMO, verifier)
            if res is None:
                log(f"ÉCHEC harmonisation {theme}")
                return None
        json.dump(res, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return {(f["sujet"], v): f["valeur"].strip() for f in res["fusions"] for v in f["valeurs"]}

# ---------- 3. assemblage et rendu ----------

def assembler(theme, sujets, positions):
    par_cle = {(p["sujet"], p["candidat"]): p for p in positions}
    lignes = []
    for s in sujets:
        pos = []
        for cand, ids in groupes(s).items():
            p = par_cle[(s["slug"], cand)]
            cites = [i for i in ids if i in p["mesures"]]
            pos.append({"candidat": CANDS[cand]["nom"], "dossier": cand, "bloc": CANDS[cand]["bloc"],
                        "valeur": p["valeur"].strip(), "position": p["position"].strip(), "mesures": cites,
                        "autres_mesures": [i for i in ids if i not in cites],
                        "ancien": all(PAR_ID[i]["document_statut"] == "ancien" for i in cites)})
        presents = {p["dossier"] for p in pos}
        lignes.append({"id": f"{theme}/{s['slug']}", "theme": theme, "question": s["question"],
                       "description": s["description"], "positions": pos,
                       "sans_mesure": [CANDS[c]["nom"] for c in CANDS if c not in presents]})
    lignes.sort(key=lambda x: -len(x["positions"]))          # les sujets qui réunissent le plus de candidats d'abord
    with open(os.path.join(C, f"{theme}.jsonl"), "w", encoding="utf-8") as f:
        for x in lignes:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")

def rendre_theme(theme):
    sujets = [json.loads(l) for l in open(os.path.join(C, f"{theme}.jsonl"), encoding="utf-8") if l.strip()]
    meta = json.load(open(os.path.join(T, theme, "sujets.json"), encoding="utf-8"))
    nb_cands = len({p["dossier"] for s in sujets for p in s["positions"]})
    out = [f"# {theme} : comparaison des candidats", "",
           f"Thème : {THEMES[theme]}. {len(sujets)} sujets ; {meta['mesures_lues'] - len(meta['ecartees'])} mesures de {nb_cands} candidats.",
           "",
           "Les positions résument les mesures extraites (`mesures/`), sans rien y ajouter. « Sans mesure » veut dire que le candidat "
           "n'a rien publié sur le sujet, pas qu'il s'y oppose. † : position tirée de documents antérieurs à la campagne 2027. "
           "Résumés écrits par un modèle (Sonnet) : se reporter aux mesures citées.", "",
           "## Sujets", ""]
    out += [f"{i}. {s['question']} ({len(s['positions'])} candidats)" for i, s in enumerate(sujets, 1)]
    for i, s in enumerate(sujets, 1):
        out += ["", f"## {i}. {s['question']}", "", f"*{s['description']}*", ""]
        if len(s["positions"]) > 1:
            par_valeur = collections.OrderedDict()
            for p in s["positions"]:
                par_valeur.setdefault(p["valeur"], []).append(court(p["dossier"]))
            out += ["**En bref :** " + " · ".join(f"{v} : {', '.join(c)}" for v, c in par_valeur.items()), ""]
        out += ["| Candidat | Position | Mesures |", "|---|---|---|"]
        for p in s["positions"]:
            ids = ", ".join(f"`{x}`" for x in p["mesures"])
            pos = f"**{p['valeur']}**{' †' if p['ancien'] else ''}. {p['position']}".replace("|", "/")
            out.append(f"| {p['candidat']} | {pos} | {ids} |")
        if s["sans_mesure"]:
            out += ["", "Sans mesure sur ce sujet : " + ", ".join(s["sans_mesure"]) + "."]
    open(os.path.join(C, f"{theme}.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")

def rendre_tout():
    faits = [t for t in THEMES if os.path.exists(os.path.join(C, f"{t}.jsonl"))]
    liens, positions, sommaire = [], [], []
    for t in faits:
        rendre_theme(t)
        sujets = [json.loads(l) for l in open(os.path.join(C, f"{t}.jsonl"), encoding="utf-8") if l.strip()]
        sommaire.append(f"- [{t}]({t}.md) : {len(sujets)} sujets ; " + " ; ".join(
            f"{s['question']} ({len(s['positions'])})" for s in sujets[:3]) + (" ; …" if len(sujets) > 3 else ""))
        for s in sujets:
            for p in s["positions"]:
                positions.append({"theme": t, "sujet": s["id"], "question": s["question"], "candidat": p["candidat"],
                                  "bloc": p["bloc"], "valeur": p["valeur"], "position": p["position"],
                                  "ancien": "oui" if p["ancien"] else "", "mesures": " ".join(p["mesures"])})
                for i in p["mesures"] + p["autres_mesures"]:
                    liens.append({"mesure": i, "candidat": p["candidat"], "sujet": s["id"], "question": s["question"],
                                  "citee": "oui" if i in p["mesures"] else "non"})
    for nom, rows in (("liens.csv", liens), ("positions.csv", positions)):
        if rows:
            with open(os.path.join(C, nom), "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader(); w.writerows(rows)
    restants = [t for t in THEMES if t not in faits]
    open(os.path.join(C, "README.md"), "w", encoding="utf-8").write("\n".join(
        ["# Comparaison des candidats par sujet", "",
         "Chaque thème est découpé en sujets (des questions précises). Pour chaque sujet : la position de chaque candidat "
         "qui a des mesures dessus, avec les id de ces mesures (voir `mesures/<bloc>/<candidat>.jsonl`).", "",
         "- `<thème>.md` : lecture ; `<thème>.jsonl` : un sujet par ligne, pour les agents ;",
         "- `positions.csv` : une ligne par sujet et par candidat ;",
         "- `liens.csv` : une ligne par mesure et par sujet (`citee` = non : mesure rangée dans le sujet mais pas retenue dans le résumé).",
         "", "Produit par `outils/comparer.py`.", "", "## Thèmes", ""] + sommaire
        + (["", f"Pas encore traités : {', '.join(restants)}."] if restants else [])) + "\n")
    print(f"rendu : {len(faits)} thèmes, {len(positions)} positions, {len(liens)} liens")

def traiter(theme):
    meta = faire_sujets(theme)
    if meta is None:
        return False
    sujets = meta["sujets"]
    ls = lots(sujets)
    with cf.ThreadPoolExecutor(len(ls)) as ex:
        res = list(ex.map(lambda kl: faire_positions(theme, sujets, kl[0], kl[1]), enumerate(ls, 1)))
    if any(r is None for r in res):
        return False
    positions = [p for r in res for p in r["positions"]]
    for p in positions:              # anciennes réponses : candidat donné par son nom
        p["candidat"] = PAR_NOM.get(p["candidat"], p["candidat"])
        p["valeur"] = p["valeur"].strip()
    fusion = harmoniser(theme, sujets, positions)
    if fusion is None:
        return False
    for p in positions:
        p["valeur"] = fusion.get((p["sujet"], p["valeur"]), p["valeur"])
    assembler(theme, sujets, positions)
    log(f"FINI {theme} : {len(sujets)} sujets, {len(positions)} positions, {len(fusion)} valeurs fusionnées")
    return True

# ---------- mode --maj : mesures ajoutées ou retirées depuis la comparaison ----------

def cand_de(i):
    return i.rsplit("-", 1)[0]

def groupes_ids(ids):
    g = collections.OrderedDict()
    for i in ids:
        g.setdefault(cand_de(i), []).append(i)
    return g

def demander_positions(theme, dossier, cles, sujets, deja):
    """Positions des couples (slug, candidat) de `cles`, avec les valeurs déjà données aux autres candidats (`deja`).
    Mise en cache dans <dossier>/positions-<k>.json ; seules les manquantes sont redemandées."""
    par_slug = {s["slug"]: s for s in sujets}
    reduits = []
    for s in sujets:
        ids = [i for i in s["mesures"] if (s["slug"], PAR_ID[i]["_cand"]) in cles]
        if ids:
            reduits.append(dict(s, mesures=ids))
    tenues = {}
    for k, lot in enumerate(lots(reduits), 1):
        sortie = os.path.join(dossier, f"positions-{k}.json")
        if os.path.exists(sortie):
            for p in json.load(open(sortie, encoding="utf-8"))["positions"]:
                tenues[(p["sujet"], p["candidat"])] = p
            continue
        attendu = {(s["slug"], c): set(ids) for s in lot for c, ids in groupes(s).items()}
        slugs = {s["slug"] for s in lot}
        lot_tenues = {}
        for essai in range(1, ESSAIS_MAX + 1):
            manque = {cle for cle in attendu if cle not in lot_tenues}
            if not manque:
                break
            blocs = []
            for s in lot:
                reste = dict(s, mesures=[i for i in s["mesures"] if (s["slug"], PAR_ID[i]["_cand"]) in manque])
                if reste["mesures"]:
                    vals = list(dict.fromkeys(deja.get(s["slug"], []) + [p["valeur"] for (sl, _), p in lot_tenues.items() if sl == s["slug"]]))
                    blocs.append(bloc_sujet(reste, vals))
            res = appeler(f"{theme}/maj-positions-{k}-{essai}", PROMPT_POSITIONS.format(theme=theme, blocs="\n\n".join(blocs)),
                          SCHEMA_POSITIONS)
            if res is None:
                continue
            for p in res["positions"]:
                c = PAR_NOM.get(p["candidat"], p["candidat"])
                c = re.sub(r"^.*\((.+)\)\s*$", r"\1", c).strip()
                cle = (proche(p["sujet"], slugs), c)
                ids = [i for i in p["mesures"] if i in attendu.get(cle, ())]
                if cle in manque and cle not in lot_tenues and ids and p["valeur"].strip() and p["position"].strip():
                    lot_tenues[cle] = {"sujet": cle[0], "candidat": c, "valeur": p["valeur"].strip(),
                                       "position": p["position"].strip(), "mesures": ids}
        if len(lot_tenues) < len(attendu):
            log(f"ÉCHEC positions (maj) {theme} lot {k} : {len(attendu) - len(lot_tenues)} manquante(s)")
            return None
        json.dump({"positions": list(lot_tenues.values())}, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        tenues.update(lot_tenues)
    return tenues

def mettre_a_jour(theme, date):
    """Intègre au thème les mesures ajoutées (rangées dans les sujets existants ou de nouveaux sujets) et retire les
    mesures disparues ; seules les positions des candidats dont les mesures ont changé sur un sujet sont réécrites,
    avec les valeurs déjà employées pour les autres, puis les valeurs des sujets touchés sont harmonisées.
    Travail dans _travail/<thème>/maj-<date>/ (anciens fichiers gardés dans avant/)."""
    base = os.path.join(T, theme)
    fs = os.path.join(base, "sujets.json")
    if not os.path.exists(fs):
        return traiter(theme)
    meta = json.load(open(fs, encoding="utf-8"))
    liste = sorted((m for m in MESURES if theme == m["categorie"] or theme in m["categories_secondaires"]),
                   key=lambda m: (RANG[m["_cand"]], m["id"]))
    actuelles = {m["id"] for m in liste}
    connues = {i for s in meta["sujets"] for i in s["mesures"]} | set(meta["ecartees"])
    nouvelles = [m for m in liste if m["id"] not in connues]
    retirees = connues - actuelles
    if not nouvelles and not retirees:
        return True
    dossier = os.path.join(base, f"maj-{date}")
    avant = os.path.join(dossier, "avant")
    os.makedirs(avant, exist_ok=True)
    for x in os.listdir(base):                       # sauvegarde de l'état avant la mise à jour (une fois)
        if x.endswith(".json") and not os.path.exists(os.path.join(avant, x)):
            subprocess.run(["cp", os.path.join(base, x), os.path.join(avant, x)])
    meta = json.load(open(os.path.join(avant, "sujets.json"), encoding="utf-8"))
    log(f"maj {theme} : {len(nouvelles)} mesure(s) nouvelle(s), {len(retirees)} retirée(s)")

    # 1. ranger les nouvelles mesures
    sujets = [dict(s, mesures=[i for i in s["mesures"] if i not in retirees]) for s in meta["sujets"]]
    ecartees = [i for i in meta["ecartees"] if i not in retirees]
    if nouvelles:
        fa = os.path.join(dossier, "affectations.json")
        if os.path.exists(fa):
            res = json.load(open(fa, encoding="utf-8"))
        else:
            lignes = []
            for n, m in enumerate(nouvelles, 1):
                ch = chiffres_txt(m)
                lignes.append(f"{n} | {CANDS[m['_cand']]['nom']} | {'' if m['categorie'] == theme else '*'}{m['intitule']}"
                              + (f" | {ch}" if ch else ""))
            neufs, affect = [], {}
            for essai in range(1, ESSAIS_MAX + 1):
                connus = {x["slug"] for x in sujets} | {x["slug"] for x in neufs}
                manque = [n for n in range(1, len(nouvelles) + 1)
                          if n not in affect or (not affect[n] and nouvelles[n - 1]["categorie"] == theme)]
                if not manque:
                    break
                tous = sujets + neufs
                prompt = PROMPT_COMPLEMENT.format(theme=theme, couvre=THEMES[theme],
                                                  sujets="\n".join(f"{x['slug']} : {x['question']}" for x in tous),
                                                  lignes="\n".join(lignes[n - 1] for n in manque))
                r = appeler(f"{theme}/maj-sujets-{essai}", prompt, SCHEMA_SUJETS)
                if r is None:
                    continue
                renomme = {}
                for x in r["sujets"]:
                    slug = slugifier(x["slug"])
                    renomme[x["slug"]] = slug
                    if slug not in connus:
                        neufs.append({"slug": slug, "question": x["question"], "description": x["description"]})
                        connus.add(slug)
                for a_ in r["affectations"]:
                    if a_["n"] in manque:
                        ss = [proche(renomme.get(x, x), connus) for x in a_["sujets"]]
                        affect[a_["n"]] = list(dict.fromkeys(x for x in ss if x))
            manque = [n for n in range(1, len(nouvelles) + 1)
                      if n not in affect or (not affect[n] and nouvelles[n - 1]["categorie"] == theme)]
            if manque:
                log(f"ÉCHEC maj sujets {theme} : {len(manque)} mesure(s) sans sujet")
                return False
            res = {"nouveaux_sujets": neufs,
                   "affectations": [{"id": nouvelles[n - 1]["id"], "sujets": v} for n, v in sorted(affect.items())]}
            json.dump(res, open(fa, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        sujets += [dict(x, mesures=[]) for x in res["nouveaux_sujets"]]
        par_slug = {x["slug"]: x for x in sujets}
        for a_ in res["affectations"]:
            if not a_["sujets"]:
                ecartees.append(a_["id"])
            for sl in a_["sujets"]:
                if sl in par_slug and a_["id"] not in par_slug[sl]["mesures"]:
                    par_slug[sl]["mesures"].append(a_["id"])
    for x in sujets:
        x["mesures"] = sorted(x["mesures"], key=lambda i: (RANG[PAR_ID[i]["_cand"]], i))
    sujets = [x for x in sujets if x["mesures"]]

    # 2. positions : gardées si les mesures du candidat sur le sujet n'ont pas changé
    fusion_avant = {}
    if os.path.exists(os.path.join(avant, "harmonisation.json")):
        for fu in json.load(open(os.path.join(avant, "harmonisation.json"), encoding="utf-8"))["fusions"]:
            for v in fu["valeurs"]:
                fusion_avant[(fu["sujet"], v)] = fu["valeur"].strip()
    anciennes = {}
    for x in sorted(os.listdir(avant)):
        if re.fullmatch(r"positions-\d+\.json", x):
            for p in json.load(open(os.path.join(avant, x), encoding="utf-8"))["positions"]:
                c = PAR_NOM.get(p["candidat"], p["candidat"]) if p["candidat"] not in CANDS else p["candidat"]
                p = dict(p, candidat=c, valeur=fusion_avant.get((p["sujet"], p["valeur"].strip()), p["valeur"].strip()))
                anciennes[(p["sujet"], c)] = p
    avant_ids = {(s["slug"], c): set(ids) for s in meta["sujets"] for c, ids in groupes_ids(s["mesures"]).items()}
    attendu = {(s["slug"], c): set(ids) for s in sujets for c, ids in groupes(s).items()}
    gardees = {k: v for k, v in anciennes.items() if k in attendu and avant_ids.get(k) == attendu[k]}
    a_faire = set(attendu) - set(gardees)
    deja = collections.defaultdict(list)
    for (sl, c), p in gardees.items():
        if p["valeur"] not in deja[sl]:
            deja[sl].append(p["valeur"])
    neuves = demander_positions(theme, dossier, a_faire, sujets, deja) if a_faire else {}
    if neuves is None:
        return False
    positions = list(gardees.values()) + list(neuves.values())

    # 3. harmonisation des sujets touchés
    touches = {sl for sl, _ in a_faire}
    fh = os.path.join(dossier, "harmonisation.json")
    if os.path.exists(fh):
        fus = json.load(open(fh, encoding="utf-8"))
    else:
        valeurs = collections.defaultdict(lambda: collections.OrderedDict())
        rang_sujet = {s["slug"]: i for i, s in enumerate(sujets)}
        for p in sorted(positions, key=lambda p: (rang_sujet[p["sujet"]], RANG[p["candidat"]])):
            valeurs[p["sujet"]].setdefault(p["valeur"], []).append(p)
        blocs = [f"### {s['slug']} : {s['question']}\n" + "\n".join(
                    f"- « {val} » : " + " ; ".join(f"{court(p['candidat'])} : {p['position']}" for p in ps)
                    for val, ps in valeurs[s["slug"]].items())
                 for s in sujets if s["slug"] in touches and len(valeurs[s["slug"]]) >= 2]
        def verifier(r):
            err, vus = [], set()
            for fu in r["fusions"]:
                if fu["sujet"] not in valeurs:
                    err.append(f"sujet inconnu : {fu['sujet']}"); continue
                if len(set(fu["valeurs"])) < 2: err.append(f"{fu['sujet']} : une fusion doit réunir au moins deux valeurs")
                if not fu["valeur"].strip(): err.append(f"{fu['sujet']} : valeur commune vide")
                for v in fu["valeurs"]:
                    if v not in valeurs[fu["sujet"]]: err.append(f"{fu['sujet']} : valeur « {v} » absente de ce sujet")
                    if (fu["sujet"], v) in vus: err.append(f"{fu['sujet']} : valeur « {v} » dans deux fusions")
                    vus.add((fu["sujet"], v))
            return err
        fus = {"fusions": []}
        if blocs:
            fus = demander(f"{theme}/maj-harmonisation", PROMPT_HARMO.format(theme=theme, blocs="\n\n".join(blocs)),
                           SCHEMA_HARMO, verifier)
            if fus is None:
                log(f"ÉCHEC maj harmonisation {theme}")
                return False
        json.dump(fus, open(fh, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    carte = {(fu["sujet"], v): fu["valeur"].strip() for fu in fus["fusions"] for v in fu["valeurs"]}
    for p in positions:
        p["valeur"] = carte.get((p["sujet"], p["valeur"]), p["valeur"])

    # 4. état à jour, dans le format du mode normal (valeurs déjà harmonisées)
    out = {"theme": theme, "mesures_lues": len(liste), "ecartees": ecartees, "sujets": sujets}
    json.dump(out, open(fs, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for x in os.listdir(base):
        if re.fullmatch(r"positions-\d+\.json", x):
            os.remove(os.path.join(base, x))
    par_cle = {(p["sujet"], p["candidat"]): p for p in positions}
    for k, lot in enumerate(lots(sujets), 1):
        ps = [par_cle[(s["slug"], c)] for s in lot for c in groupes(s)]
        json.dump({"positions": ps}, open(os.path.join(base, f"positions-{k}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"fusions": []}, open(os.path.join(base, "harmonisation.json"), "w", encoding="utf-8"))
    assembler(theme, sujets, positions)
    log(f"FINI maj {theme} : {len(sujets)} sujets, {len(gardees)} positions gardées, {len(neuves)} réécrites, {len(carte)} valeurs fusionnées")
    return True

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("themes", nargs="*")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--modele", default="sonnet")
    ap.add_argument("--rendre", action="store_true")
    ap.add_argument("--maj", action="store_true",
                    help="intègre les mesures ajoutées ou retirées depuis la comparaison (tous les thèmes, ou ceux donnés)")
    a = ap.parse_args()
    MODELE = a.modele
    places = threading.Semaphore(a.jobs)
    os.makedirs(os.path.join(T, "journaux"), exist_ok=True)
    inconnus = [t for t in a.themes if t not in THEMES]
    if inconnus:
        sys.exit(f"thème(s) inconnu(s) : {inconnus} ; thèmes : {', '.join(THEMES)}")
    if a.maj:
        date = datetime.date.today().isoformat()
        liste = a.themes or list(THEMES)
        with cf.ThreadPoolExecutor(len(liste)) as ex:
            bilan = dict(zip(liste, ex.map(lambda t: mettre_a_jour(t, date), liste)))
        log("bilan maj : " + ", ".join(f"{k} {'ok' if v else 'ÉCHEC'}" for k, v in bilan.items()))
    elif not a.rendre:
        liste = a.themes or [t for t in THEMES if not os.path.exists(os.path.join(T, t, "harmonisation.json"))]
        log(f"thèmes : {', '.join(liste)}")
        with cf.ThreadPoolExecutor(len(liste) or 1) as ex:
            bilan = dict(zip(liste, ex.map(traiter, liste)))
        log("bilan : " + ", ".join(f"{k} {'ok' if v else 'ÉCHEC'}" for k, v in bilan.items()))
    rendre_tout()
