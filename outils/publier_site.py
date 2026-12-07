"""Site public : une page par thème, par question comparée, par candidat et par candidat × thème, plus une recherche.

Tout est tiré des fichiers du dépôt, sans agent. Les pages se lisent sans JavaScript, donc aussi par les moteurs de
recherche et les agents ; le JavaScript (outils/gabarit_site/app.js) ajoute la recherche et le choix des candidats comparés.
Aucune ressource tierce : polices du système, ni cookie ni mesure d'audience.

Sortie : site/ (effacé puis régénéré entièrement, non suivi par git).
Usage : python3 -I outils/publier_site.py --base https://presidentielle-2027-7vp.pages.dev
Déploiement (Cloudflare Pages) : npx wrangler pages deploy site --project-name presidentielle-2027
"""
import math, collections, csv, datetime, glob, hashlib, html, json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources  # noqa: E402

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(R, "site")
GABARIT = os.path.join(R, "outils", "gabarit_site")
DEPOT = "https://github.com/jdsalomon/presidentielle-2027"
BASE = sys.argv[sys.argv.index("--base") + 1].rstrip("/") if "--base" in sys.argv else ""
SITE = BASE or "https://presidentielle-2027-7vp.pages.dev"
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]

NOMS_THEMES = {
    "securite-justice": "Sécurité et justice", "immigration": "Immigration",
    "finances-publiques-fiscalite": "Finances publiques et impôts", "travail-salaires": "Travail et salaires",
    "retraites": "Retraites", "protection-sociale": "Protection sociale", "sante": "Santé", "ecole": "École",
    "enseignement-superieur-recherche": "Enseignement supérieur et recherche", "famille-enfance": "Famille et enfance",
    "logement": "Logement", "entreprises-industrie": "Entreprises et industrie", "energie-climat": "Énergie et climat",
    "environnement-biodiversite": "Environnement et biodiversité", "agriculture-alimentation": "Agriculture et alimentation",
    "transports": "Transports", "defense": "Défense", "europe-international": "Europe et international",
    "institutions-democratie": "Institutions et démocratie", "etat-services-publics": "État et services publics",
    "numerique-ia": "Numérique et IA", "outre-mer": "Outre-mer", "territoires-ruralite": "Territoires et ruralité",
    "culture-medias-sport": "Culture, médias et sport", "egalite-droits-libertes": "Égalité, droits et libertés",
    "autre": "Autres sujets"}
BLOCS = {"extreme-gauche": "1-extreme-gauche", "gauche": "2-gauche", "centre": "3-centre", "droite": "4-droite",
         "extreme-droite": "5-extreme-droite", "divers": "6-divers"}
NOMS_BLOCS = {"1-extreme-gauche": "extrême gauche", "2-gauche": "gauche", "3-centre": "centre", "4-droite": "droite",
              "5-extreme-droite": "extrême droite", "6-divers": "divers"}
STATUTS = {"COMPLET": ("Programme complet", "un programme 2027 qui couvre la plupart des domaines"),
           "PARTIEL": ("Programme partiel", "des livrets thématiques, un premier volume ou une plateforme de parti"),
           "ANCIEN": ("Pas de programme 2027", "seulement des documents antérieurs à 2027"),
           "AUCUN": ("Rien de publié", "seulement des déclarations, des interviews ou des vidéos")}
VERDICTS = {"faux": ("Faux", "rouge"), "trompeur": ("Trompeur", "orange"), "sous-estime": ("Sous-estimé", "violet"),
            "surestime": ("Surestimé", "violet"), "approximatif": ("Approximatif", "ocre"),
            "invérifiable": ("Invérifiable", "neutre"), "a-confirmer": ("À confirmer", "neutre"), "exact": ("Exact", "vert")}
SOURCE_CANDIDAT = {"conforme": "la source citée dans le programme dit bien cela", "deformee": "la source citée dans le programme est déformée",
                   "introuvable": "la source citée dans le programme est introuvable", "absente": "aucune source citée dans le programme"}
EXTRAITS = {"retrouve": ("✓", "extrait retrouvé dans la page"), "chiffres-retrouves": ("≈", "chiffres retrouvés dans la page"),
            "approchant": ("≈", "formulation approchante dans la page"), "absent": ("✗", "extrait absent de la page"),
            "page-inaccessible": ("?", "page inaccessible au contrôle")}
JURIDIQUE = {"possible": ("Possible en droit", "vert"), "sous-conditions": ("Possible sous conditions", "ocre"),
             "bloque-en-l-etat": ("Bloqué en l'état du droit", "rouge"), "incertain": ("Juridiquement incertain", "neutre")}
POLITIQUE = {"majorite-suffit": ("Une majorité suffit", "vert"), "autres-acteurs": ("Il faut l'accord d'autres acteurs", "ocre"),
             "opposition-declaree": ("Opposition déjà déclarée", "rouge")}
VOIES = {"aucune": "aucun texte à changer", "reglement": "un décret ou un arrêté", "loi": "une loi",
         "loi-organique": "une loi organique", "revision-constitutionnelle": "une révision de la Constitution",
         "droit-europeen": "un changement du droit européen", "traite": "un changement des traités"}
ACTEURS = {"gouvernement": "le gouvernement", "assemblee-nationale": "l'Assemblée nationale", "senat": "le Sénat",
           "collectivites": "les collectivités", "parlement-europeen": "le Parlement européen",
           "conseil-ue-majorite-qualifiee": "une majorité qualifiée des États de l'UE", "conseil-ue-unanimite": "l'unanimité des États de l'UE",
           "autres-etats": "d'autres États", "partenaires-sociaux": "les partenaires sociaux", "referendum": "un référendum",
           "etats-membres-ratification": "la ratification par chaque État de l'UE", "congres-3-5": "le Congrès aux trois cinquièmes"}
SENS = {"cout": "coût", "perte-recette": "perte de recettes", "economie": "économie", "recette": "recette"}
CONFIANCE = {"haute": "confiance haute", "moyenne": "confiance moyenne", "faible": "confiance faible"}

e = html.escape

def p(*parts):
    return os.path.join(R, *parts)

def jl(chemin):
    return [json.loads(l) for l in open(chemin, encoding="utf-8") if l.strip()] if os.path.exists(chemin) else []

def lire_csv(chemin, delim=","):
    return list(csv.DictReader(open(chemin, encoding="utf-8"), delimiter=delim)) if os.path.exists(chemin) else []

def date_fr(iso):
    a, m, j = (int(x) for x in iso[:10].split("-"))
    return f"{j}{'er' if j == 1 else ''} {MOIS[m - 1]} {a}"

def nb(x, dec=0):
    s = f"{float(x):,.{dec}f}"
    return s.replace(",", " ").replace(".", ",")

def pluriel(n, mot, pl=None):
    return f"{nb(n)} {mot if n == 1 else (pl or mot + 's')}"

# ---------------------------------------------------------------- données
consignes = open(p("mesures", "CONSIGNES.md"), encoding="utf-8").read()
section = consignes.split("## Catégories", 1)[1].split("\n## ", 1)[0]
THEMES = [(t, NOMS_THEMES.get(t, t), d) for t, d in re.findall(r"^\| `([a-z-]+)` \| (.+?) \|$", section, flags=re.M)]
TH = {t: (n, d) for t, n, d in THEMES}

sond = {r["dossier"]: r for r in lire_csv(p("verification", "priorites", "sondages.csv"))}
date_sondages = next(iter(sond.values()), {}).get("date", "")
cands, par_nom = {}, {}
sans_dossier = []
for c in lire_csv(p("candidats.csv")):
    d = os.path.basename(c["dossier"]) if c["dossier"] else None
    s = sond.get(d or "", {})
    x = {"nom": c["candidat"], "court": c["candidat"].split(" ", 1)[-1], "parti": c["parti"], "bloc": BLOCS.get(c["bloc"], c["bloc"]),
         "d": d, "declaration": c["declaration"], "retire": c["declaration"].startswith("retiré"), "statut": c["statut_programme"],
         "resume": c["resume"], "pct": float(s["moyenne_pct"]) if s else None, "enquetes": s.get("enquetes")}
    par_nom[x["nom"]] = x
    if d and os.path.exists(p("mesures", x["bloc"], d + ".jsonl")):
        cands[d] = x
    else:
        sans_dossier.append(x)

def rang(x):
    return (-(x["pct"] if x["pct"] is not None else -1), x["nom"])

ORDRE = sorted(cands, key=lambda d: rang(cands[d]))
TOP = [d for d in ORDRE if not cands[d]["retire"]][:6]

mes, drap, est, fz = {}, {}, {}, {}
verifs = collections.defaultdict(lambda: collections.defaultdict(list))
incoh = collections.defaultdict(lambda: collections.defaultdict(list))
mes_par = collections.defaultdict(lambda: collections.defaultdict(list))
budget_annonce = collections.defaultdict(list)
for d, c in cands.items():
    b = c["bloc"]
    for m in jl(p("mesures", b, d + ".jsonl")):
        m["_d"] = d
        mes[m["id"]] = m
        mes_par[d][m["categorie"]].append(m)
    for v in jl(p("verification", b, d + ".mesures.jsonl")):
        drap[v["mesure"]] = v
    for a in jl(p("verification", b, d + ".affirmations.jsonl")):
        if a.get("type") == "budget-global":
            budget_annonce[d].append(a)
    for v in jl(p("verification", "faits", b, d + ".jsonl")):
        t = v.get("unite", "").split("/")[-1]
        t = "finances-publiques-fiscalite" if t == "budget" or t not in TH else t
        (incoh if v.get("type") in ("incoherence", "omission") else verifs)[d][t].append(v)
    for x in jl(p("verification", "chiffrage", b, d + ".jsonl")):
        est[x["ref"]] = x
    for x in jl(p("verification", "faisabilite", b, d + ".jsonl")):
        fz[(d, x["ref"])] = x

sujets, sujets_par = {}, collections.defaultdict(list)
pos_par = collections.defaultdict(list)
for t, _, _ in THEMES:
    for s in jl(p("comparaison", t + ".jsonl")):
        s["positions"] = [x for x in s["positions"] if x["dossier"] in cands]
        s["_poids"] = math.fsum(cands[x["dossier"]]["pct"] or 0 for x in s["positions"])
        sujets[s["id"]] = s
        sujets_par[t].append(s)
        for x in s["positions"]:
            pos_par[x["dossier"]].append((s, x))
for t in sujets_par:
    sujets_par[t].sort(key=lambda s: (-s["_poids"], -len(s["positions"]), s["question"]))

docs = collections.defaultdict(list)
for r in lire_csv(p("programmes", "telechargements.tsv"), "\t"):
    if "/_versions/" not in r["chemin"]:
        docs[r["chemin"].split("/")[1]].append(r)
extraits = {(x["url"], x["extrait"]): x["statut"] for x in lire_csv(p("verification", "faits", "_travail", "extraits.csv"))}
bil_chif = {r["dossier"]: r for r in lire_csv(p("verification", "chiffrage", "bilan.csv"))}
bil_releve = {r["candidat"]: r for r in lire_csv(p("verification", "bilan.csv"))}

_url = {}
def url_doc(fichier, page=None):
    if fichier not in _url:
        chemin = p(fichier)
        u = re.search(r'^source_url: "?(.+?)"?$', open(chemin, encoding="utf-8").read(800), re.M) if os.path.exists(chemin) else None
        _url[fichier] = u.group(1) if u and u.group(1).startswith("http") else None
    u = _url[fichier]
    if u and page is not None and u.lower().endswith(".pdf"):
        u += f"#page={page}"
    return u

# ---------------------------------------------------------------- adresses
def u_theme(t): return f"/t/{t}/"
def u_sujet(sid): return f"/s/{sid}/"
def u_cand(d): return f"/c/{d}/"
def u_ct(d, t): return f"/c/{d}/{t}/"
def u_mes(mid):
    m = mes[mid]
    return u_ct(m["_d"], m["categorie"]) + "#" + mid

# ---------------------------------------------------------------- morceaux
def marque(texte, couleur):
    return f'<span class="b b-{couleur}">{e(texte)}</span>'

def liste_sources(L, avec_controle=False):
    if not L:
        return ""
    items = []
    for s in L:
        nom = s.get("editeur") or s.get("titre") or s.get("url", "")
        titre = s.get("titre") if s.get("editeur") and s.get("titre") else ""
        lien = f'<a href="{e(s["url"])}" rel="nofollow noopener">{e(nom)}</a>' if s.get("url") else e(nom)
        bits = [lien + (f", {e(titre)}" if titre else "") + (f", {e(s['date'])}" if s.get("date") else "")]
        if s.get("extrait"):
            ctl = ""
            if avec_controle:
                st = extraits.get((s.get("url"), s.get("extrait")))
                if st in EXTRAITS:
                    sym, txt = EXTRAITS[st]
                    ctl = f' <span class="ctl" title="{e(txt)}">{sym}<span class="vh"> {e(txt)}</span></span>'
            bits.append(f'<q>{e(s["extrait"])}</q>{ctl}')
        items.append("<li>" + " ".join(bits) + "</li>")
    return '<ul class="sources">' + "".join(items) + "</ul>"

def contribution(x):
    """Ligne « contribution de @… » pour un résultat produit par un bénévole avec outils/contribuer.py."""
    c = (x or {}).get("contribution")
    if not c or not re.fullmatch(r"[A-Za-z0-9-]{1,39}", str(c.get("par", ""))):
        return ""
    return (f'<p class="meta">Contribution bénévole de <a href="https://github.com/{c["par"]}">@{c["par"]}</a>'
            + (f", {date_fr(c['date'])}" if re.fullmatch(r"\d{4}-\d\d-\d\d", str(c.get("date", ""))) else "") + (f", modèle {e(c['modele'])}" if c.get("modele") else "")
            + f' (<a href="{DEPOT}/blob/main/CONTRIBUTING.md">comment contribuer</a>).</p>')

def j_contribution(x):
    c = (x or {}).get("contribution")
    return {"par": c.get("par"), "date": c.get("date"), "modele": c.get("modele")} if c else None

def badges_faisa(x):
    if not x:
        return ""
    out = []
    j, po = x["juridique"], x["politique"]
    if j.get("verdict") in JURIDIQUE:
        out.append(marque(*JURIDIQUE[j["verdict"]]))
    if po.get("verdict") in POLITIQUE:
        out.append(marque(*POLITIQUE[po["verdict"]]))
    if x.get("precedents"):
        out.append(f'<span class="b b-sans">{pluriel(len(x["precedents"]), "précédent")} à l\'étranger</span>')
    return '<p class="badges">' + " ".join(out) + "</p>" if out else ""

def detail_faisa(x):
    j, po = x["juridique"], x["politique"]
    L = ['<div class="faisa">']
    if j.get("verdict") in JURIDIQUE:
        voie = VOIES.get(j.get("voie"))
        L.append(f'<h4>En droit : {e(JURIDIQUE[j["verdict"]][0].lower())}' + (f", il faut {e(voie)}" if voie and j.get("voie") != "aucune" else "") + "</h4>")
        L.append(f"<p>{e(j.get('explication', ''))}</p>" + liste_sources(j.get("sources")))
    if po.get("verdict") in POLITIQUE:
        qui = [ACTEURS.get(a, a.replace("-", " ")) for a in po.get("accords", [])]
        L.append(f'<h4>En politique : {e(POLITIQUE[po["verdict"]][0].lower())}</h4>')
        if qui:
            L.append(f'<p class="meta">Qui doit dire oui : {e(", ".join(qui))}.</p>')
        L.append(f"<p>{e(po.get('explication', ''))}</p>" + liste_sources(po.get("sources")))
    L.append(contribution(x))
    pr = x.get("precedents") or []
    if pr or x.get("precedents_bilan"):
        L.append("<h4>Ailleurs</h4>")
        if x.get("precedents_bilan"):
            L.append(f"<p>{e(x['precedents_bilan'])}</p>")
        if pr:
            L.append('<ul class="precedents">')
            for q in pr:
                L.append(f"<li><strong>{e(q.get('pays', ''))}</strong>, {e(q.get('periode', ''))}. {e(q.get('mesure', ''))} "
                         f"<span class=\"res\">Résultat : {e(q.get('resultat', ''))}</span>{liste_sources(q.get('sources'))}</li>")
            L.append("</ul>")
    L.append("</div>")
    return "".join(L)

def fourchette(x):
    if x.get("methode") == "inestimable" or x.get("montant_bas") is None:
        return "impossible à estimer"
    b, h = x["montant_bas"], x["montant_haut"]
    dec = 1 if max(abs(b), abs(h or 0)) < 10 else 0
    return (f"{nb(b, dec)} Md€" if b == h else f"{nb(b, dec)} à {nb(h, dec)} Md€") + " par an"

def resume_estim(x):
    if not x:
        return ""
    if x.get("methode") == "inestimable":
        return "Coût impossible à estimer"
    t = f"{SENS.get(x['sens'], x['sens']).capitalize()} estimé : {fourchette(x)}, {CONFIANCE.get(x.get('confiance'), '')}"
    if x.get("doublon_de"):
        t += " (déjà compté avec une autre mesure)"
    if x.get("objectif_global"):
        t += " (objectif d'ensemble, non additionné)"
    return t

def mesure_courte(mid):
    m = mes.get(mid)
    if not m:
        return ""
    src = ""
    for s in m.get("sources", [])[:1]:
        u = url_doc(s["fichier"], s.get("page"))
        lib = "programme" + (f", page {s['page']}" if s.get("page") else "")
        src = f' <a class="src" href="{e(u)}" rel="nofollow noopener">{lib}</a>' if u else ""
    cout = f'<p class="meta">{e(resume_estim(est.get(mid)))}</p>' if est.get(mid) else ""
    return (f'<li><a href="{u_mes(mid)}">{e(m["intitule"])}</a>'
            + (f'<blockquote>« {e(m["citation"])} »{src}</blockquote>' if m.get("citation") else "") + cout + "</li>")

# ---------------------------------------------------------------- gabarit de page
css = open(os.path.join(GABARIT, "style.css"), encoding="utf-8").read()
js = open(os.path.join(GABARIT, "app.js"), encoding="utf-8").read()
V = hashlib.sha256((css + js).encode()).hexdigest()[:10]
AUJ = date_fr(datetime.date.today().isoformat())
pages_ecrites = []
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)

def ecrire(chemin, titre, corps, desc="", classe="", fil=None, script=""):
    fil_html = ""
    if fil:
        fil_html = '<nav class="fil" aria-label="Fil d\'Ariane"><ol>' + "".join(
            f'<li><a href="{u}">{e(t)}</a></li>' if u else f'<li aria-current="page">{e(t)}</li>' for t, u in fil) + "</ol></nav>"
    canon = f'<link rel="canonical" href="{BASE}{chemin}">' if BASE else ""
    for x, y in ((" ?", "\u202f?"), (" !", "\u202f!"), (" ;", "\u202f;"), (" :", "\u00a0:"), (" %", "\u202f%"), ("« ", "«\u00a0"), (" »", "\u00a0»")):
        corps = corps.replace(x, y)
    doc = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titre)}</title><meta name="description" content="{e(desc[:300])}">{canon}
<meta name="color-scheme" content="light dark">
<link rel="stylesheet" href="/style.css?v={V}"><script src="/app.js?v={V}" defer></script>{script}
</head><body class="{classe}" data-top="{','.join(TOP)}">
<a class="saut" href="#contenu">Aller au contenu</a>
<header class="tete"><div class="cadre">
<a class="nom-site" href="/">Programmes 2027</a>
<nav class="menu" aria-label="Sections"><a href="/#themes">Thèmes</a><a href="/#candidats">Candidats</a><a href="/assistant/">Poser une question</a><a href="/methode/">Méthode</a></nav>
<form class="cherche-mini" action="/" role="search"><label class="vh" for="q-mini">Chercher dans les programmes</label><input id="q-mini" name="q" type="search" placeholder="Chercher" autocomplete="off"></form>
</div></header>
<main id="contenu" class="cadre">{fil_html}{corps}</main>
<footer class="pied"><div class="cadre">
<p>Données au {AUJ}. Les analyses sont produites par des agents (Claude) avec recherche web, selon des consignes identiques pour tous les candidats, et citent leurs sources : vérifiez-les avant de reprendre un élément. Ce site n'est lié à aucun candidat ni parti.</p>
<p><a href="/methode/">Méthode</a> <a href="/assistant/#api">API et serveur MCP</a> <a href="{DEPOT}">Données et code sur GitHub</a> <a href="{DEPOT}/issues">Signaler une erreur</a> <a href="{DEPOT}/blob/main/CONTRIBUTING.md">Contribuer</a> <a href="/confidentialite/">Confidentialité</a> <a href="{DEPOT}/blob/main/LICENSE.md">Licence CC BY 4.0</a></p>
</div></footer>
</body></html>
"""
    cible = os.path.join(OUT, chemin.strip("/"))
    if not chemin.endswith(".html"):
        cible = os.path.join(cible, "index.html")
    os.makedirs(os.path.dirname(cible), exist_ok=True)
    open(cible, "w", encoding="utf-8").write(doc)
    pages_ecrites.append(chemin)

def choix_candidats(n_defaut=True):
    """Boutons pour choisir les candidats comparés (le JavaScript les active ; sans lui, les 6 en tête restent affichés)."""
    btn = "".join(f'<button type="button" data-d="{d}" aria-pressed="{"true" if d in TOP else "false"}">{e(cands[d]["court"])}</button>'
                  for d in ORDRE if pos_par.get(d))
    return (f'<details class="choix"><summary>Candidats comparés : <span class="choix-n">{len(TOP)}</span></summary>'
            '<p class="raccourcis"><button type="button" data-raccourci="top">Les 6 en tête des sondages</button>'
            '<button type="button" data-raccourci="tous">Tous</button><button type="button" data-raccourci="aucun">Aucun</button></p>'
            f'<div class="choix-liste">{btn}</div></details>')

# ---------------------------------------------------------------- accueil
n_mes = len(mes)
n_pos = sum(len(s["positions"]) for s in sujets.values())
themes_html = "".join(
    f'<li><a href="{u_theme(t)}">{e(n)}</a> <span class="meta">{pluriel(len(sujets_par[t]), "question")}</span></li>'
    for t, n, _ in THEMES if sujets_par.get(t))
lignes = []
for x in sorted(list(cands.values()) + sans_dossier, key=rang):
    nom = f'<a href="{u_cand(x["d"])}">{e(x["nom"])}</a>' if x["d"] in cands else e(x["nom"])
    if x["retire"]:
        nom += ' <span class="meta">retiré</span>'
    st = STATUTS.get(x["statut"], (x["statut"], ""))[0]
    lignes.append(f'<tr><th scope="row">{nom}</th><td>{e(x["parti"])}</td>'
                  f'<td class="num">{nb(x["pct"], 1) + " %" if x["pct"] is not None else ""}</td><td>{e(st)}</td>'
                  f'<td class="num">{nb(sum(len(v) for v in mes_par[x["d"]].values())) if x["d"] in cands else ""}</td></tr>')
exemples = ["âge de départ à la retraite", "SMIC", "nucléaire", "regroupement familial", "dette", "réseaux sociaux"]
corps = f"""<section class="une">
<h1>Que proposent les candidats à la présidentielle 2027 ?</h1>
<p class="chapo">{len(cands)} programmes découpés en {nb(n_mes)} mesures et comparés sur {nb(len(sujets))} questions. Pour chacun : les chiffres qu'il avance sont-ils exacts, combien coûte ce qu'il ne chiffre pas, et que faudrait-il pour le faire.</p>
<form class="cherche" action="/" role="search"><label for="q">Chercher une mesure, une question ou un candidat</label>
<input id="q" name="q" type="search" placeholder="Retraite à 60 ans, SMIC, nucléaire, Lisnard…" autocomplete="off" spellcheck="false"></form>
<p class="exemples">Par exemple : {" ".join(f'<a href="/?q={e(q)}">{e(q)}</a>' for q in exemples)}</p>
<p class="meta">Ou <a href="/assistant/">posez votre question à Claude ou à ChatGPT</a>, qui lisent ces données.</p>
</section>
<div id="resultats" aria-live="polite"></div>
<section id="themes" class="bloc-accueil"><h2>Comparer par thème</h2>
<p class="meta">Chaque thème ouvre un tableau : une ligne par question, une colonne par candidat.</p>
<ul class="themes">{themes_html}</ul></section>
<section id="candidats" class="bloc-accueil"><h2>Les candidats</h2>
<p class="meta">Classés par moyenne des sondages (france-vote.fr, au {date_fr(date_sondages)}).</p>
<div class="tableau"><table class="liste"><thead><tr><th scope="col">Candidat</th><th scope="col">Parti</th><th scope="col" class="num">Sondages</th><th scope="col">Programme</th><th scope="col" class="num">Mesures</th></tr></thead>
<tbody>{"".join(lignes)}</tbody></table></div></section>"""
ecrire("/", "Présidentielle 2027 : les programmes au crible", corps,
       f"Ce que proposent les {len(cands)} candidats, question par question, avec citations, vérification des chiffres, coûts et faisabilité.",
       classe="accueil")

# ---------------------------------------------------------------- thèmes
for t, nom_t, desc_t in THEMES:
    S = sujets_par.get(t)
    if not S:
        continue
    cols = [d for d in ORDRE if pos_par.get(d)]
    tete = "".join(f'<th scope="col" data-d="{d}"{" class=on" if d in TOP else ""}><a href="{u_ct(d, t)}">{e(cands[d]["court"])}</a></th>' for d in cols)
    rangs = []
    for s in S:
        val = {x["dossier"]: x["valeur"] for x in s["positions"]}
        cel = "".join(
            f'<td data-d="{d}"{" class=on" if d in TOP else ""}>' + (f'<a href="{u_sujet(s["id"])}#{d}">{e(val[d])}</a>' if d in val else '<span class="rien" title="Rien de publié">—</span>') + "</td>"
            for d in cols)
        rangs.append(f'<tr><th scope="row"><a href="{u_sujet(s["id"])}">{e(s["question"])}</a></th>{cel}</tr>')
    corps = f"""<h1>{e(nom_t)}</h1>
<p class="chapo">{e(desc_t[0].upper() + desc_t[1:])}. {pluriel(len(S), "question")} comparée{"s" if len(S) > 1 else ""}, les plus suivies d'abord.</p>
{choix_candidats()}
<p class="meta legende">Chaque case résume une réponse ; ouvrez la question pour lire ses mesures et leurs sources. « — » : rien de publié sur la question.</p>
<div class="mx-cadre" tabindex="0" role="region" aria-label="Tableau de comparaison"><table class="mx"><thead><tr><th scope="col">Question</th>{tete}</tr></thead>
<tbody>{"".join(rangs)}</tbody></table></div>"""
    ecrire(u_theme(t), f"{nom_t} : ce que proposent les candidats, Présidentielle 2027", corps,
           f"{nom_t} : les réponses des candidats à la présidentielle 2027 sur {len(S)} questions.",
           classe="page-theme", fil=[("Accueil", "/"), (nom_t, None)])

# ---------------------------------------------------------------- questions
for t, nom_t, _ in THEMES:
    S = sujets_par.get(t, [])
    for i, s in enumerate(S):
        groupes = collections.defaultdict(list)
        for x in s["positions"]:
            groupes[x["valeur"]].append(x)
        ordre_g = sorted(groupes.items(), key=lambda kv: (-math.fsum(cands[x["dossier"]]["pct"] or 0 for x in kv[1]), -len(kv[1]), kv[0]))
        blocs = []
        for valeur, L in ordre_g:
            L.sort(key=lambda x: rang(cands[x["dossier"]]))
            arts = []
            for x in L:
                d, c = x["dossier"], cands[x["dossier"]]
                f = fz.get((d, s["id"]))
                ms = [m for m in x["mesures"] if m in mes]
                n_est = sum(1 for m in ms if m in est)
                resume = [pluriel(len(ms), "mesure citée", "mesures citées")]
                if n_est:
                    resume.append(f"{n_est} coût{'s' if n_est > 1 else ''} estimé{'s' if n_est > 1 else ''}")
                if f:
                    resume.append("faisabilité et précédents")
                detail = ('<ul class="mesures">' + "".join(mesure_courte(m) for m in ms) + "</ul>") + (detail_faisa(f) if f else "")
                arts.append(f"""<article class="pos" id="{d}" data-d="{d}">
<h3><a href="{u_ct(d, t)}">{e(c['nom'])}</a> <span class="meta">{e(c['parti'])}{f", {nb(c['pct'], 1)} %" if c['pct'] is not None else ""}</span></h3>
<p>{e(x['position'])}</p>{'<p class="meta">D’après un document antérieur à 2027.</p>' if x.get('ancien') else ''}
{badges_faisa(f)}
<details><summary>{e(", ".join(resume))}</summary>{detail}</details>
</article>""")
            blocs.append(f'<section class="reponse"><h2><span class="valeur">{e(valeur)}</span> <span class="meta">{pluriel(len(L), "candidat")}</span></h2>{"".join(arts)}</section>')
        sans = [par_nom[n] for n in s.get("sans_mesure", []) if n in par_nom and par_nom[n]["d"] in cands]
        sans.sort(key=rang)
        sans_html = ""
        if sans:
            sans_html = ('<section class="sans"><h2>Rien de publié sur cette question</h2><p>'
                         + ", ".join(f'<a href="{u_cand(x["d"])}" data-d="{x["d"]}">{e(x["nom"])}</a>' for x in sans)
                         + ". Ne pas en conclure qu'ils s'y opposent.</p></section>")
        voisins = []
        if i > 0:
            voisins.append(f'<a rel="prev" href="{u_sujet(S[i - 1]["id"])}"><span class="meta">Question précédente</span>{e(S[i - 1]["question"])}</a>')
        if i + 1 < len(S):
            voisins.append(f'<a rel="next" href="{u_sujet(S[i + 1]["id"])}"><span class="meta">Question suivante</span>{e(S[i + 1]["question"])}</a>')
        n_c = len(s["positions"])
        corps = f"""<h1 class="question">{e(s['question'])}</h1>
<p class="chapo">{e(s.get('description', ''))}</p>
<div class="vue"><p class="bascule" role="group" aria-label="Candidats affichés"><button type="button" data-mode="tous" aria-pressed="true">{pluriel(n_c, "candidat")}</button><button type="button" data-mode="sel" aria-pressed="false">Ma sélection</button></p>{choix_candidats()}</div>
<p class="meta legende">{pluriel(len(groupes), "réponse différente", "réponses différentes")}, de la plus soutenue à la moins soutenue dans les sondages.</p>
<p class="vide-sel meta" hidden>Aucun des candidats choisis n'a publié de mesure sur cette question.</p>
{"".join(blocs)}{sans_html}
<nav class="voisins" aria-label="Autres questions du thème">{"".join(voisins)}</nav>
<p class="note">Les réponses courtes et les résumés sont rédigés par un agent à partir des mesures citées, qui renvoient chacune au programme. <a href="{u_theme(t)}">Toutes les questions : {e(nom_t)}</a>.</p>"""
        ecrire(u_sujet(s["id"]), f"{s['question']} Présidentielle 2027", corps,
               f"{s['question']} Les réponses de {n_c} candidats à la présidentielle 2027, avec leurs mesures et leurs sources.",
               classe="page-question", fil=[("Accueil", "/"), (nom_t, u_theme(t)), ("Question", None)])

# ---------------------------------------------------------------- candidats
ORDRE_V = ["faux", "trompeur", "sous-estime", "surestime", "approximatif", "invérifiable", "a-confirmer", "exact"]

def barre(comptes, etiquettes):
    total = sum(comptes.values())
    if not total:
        return ""
    seg = "".join(f'<span class="s-{etiquettes[k][1]}" style="flex:{n}"></span>' for k, n in comptes.items() if n)
    leg = "".join(f'<li>{marque(etiquettes[k][0], etiquettes[k][1])} {nb(n)}</li>' for k, n in comptes.items() if n)
    return f'<div class="barre" aria-hidden="true">{seg}</div><ul class="legende-barre">{leg}</ul>'

for d in ORDRE:
    c = cands[d]
    V_ = [v for L in verifs[d].values() for v in L]
    cv = collections.Counter(v["verdict"] for v in V_)
    F_ = [x for (dd, _), x in fz.items() if dd == d]
    cj = collections.Counter(x["juridique"].get("verdict") for x in F_)
    n_mes_c = sum(len(L) for L in mes_par[d].values())
    st_nom, st_def = STATUTS.get(c["statut"], (c["statut"], ""))
    faits_html = "<p>Pas encore vérifié.</p>"
    if V_:
        faits_html = (barre({k: cv[k] for k in ORDRE_V}, VERDICTS)
                      + f"<p>{pluriel(len(V_), 'affirmation ou chiffre vérifié', 'affirmations ou chiffres vérifiés')}, en commençant par les thèmes qui comptent le plus pour les Français.</p>")
    bc, rv = bil_chif.get(d), bil_releve.get(c["nom"])
    cout_html = ""
    if rv:
        cout_html += (f"<p>Sur {pluriel(int(rv['a_incidence_budgetaire']), 'mesure')} qui pèsent sur le budget, "
                      f"{nb(int(rv['non_chiffrees']))} ne sont pas chiffrées dans le programme.</p>")
    if bc and bc.get("creuse_bas") not in (None, ""):
        part = int(bc.get("dont_partielles") or 0)
        cout_html += (f"<p>Estimées par le dépôt ({nb(int(bc['mesures_chiffrees']))} sur {nb(int(bc['mesures_non_chiffrees_total']))}"
                      + (f", en comptant {pluriel(part, 'mesure chiffrée', 'mesures chiffrées')} en partie seulement" if part else "") + "), elles "
                      f"<strong>creusent le déficit de {nb(float(bc['creuse_bas']))} à {nb(float(bc['creuse_haut']))} Md€ par an</strong> "
                      f"et le réduisent de {nb(float(bc['comble_bas']))} à {nb(float(bc['comble_haut']))} Md€ par an.</p>")
    elif rv:
        cout_html += "<p>Leur coût n'est pas encore estimé.</p>"
    if budget_annonce.get(d):
        cout_html += ('<details><summary>Budget d\'ensemble annoncé dans le programme</summary><ul>'
                      + "".join(f"<li>{e(a['affirmation'])}</li>" for a in budget_annonce[d][:8]) + "</ul></details>")
    faisa_html = "<p>Pas encore examiné.</p>"
    if F_:
        maj = sum(1 for x in F_ if x["politique"].get("verdict") == "majorite-suffit")
        prec = sum(1 for x in F_ if x.get("precedents"))
        faisa_html = (barre({k: cj[k] for k in JURIDIQUE}, JURIDIQUE)
                      + f"<p>{pluriel(len(F_), 'position examinée', 'positions examinées')} sur {nb(len(pos_par[d]))}. "
                        f"{nb(maj)} passent avec une majorité au Parlement ; {nb(prec)} ont un précédent à l'étranger.</p>")
    rangs = []
    for t, nom_t, _ in THEMES:
        nm, nq = len(mes_par[d].get(t, [])), sum(1 for s, _ in pos_par[d] if s["theme"] == t)
        if not (nm or nq):
            continue
        vt = verifs[d].get(t, [])
        ft = sum(1 for v in vt if v["verdict"] in ("faux", "trompeur"))
        bt = sum(1 for (dd, ref), x in fz.items() if dd == d and ref.startswith(t + "/") and x["juridique"].get("verdict") == "bloque-en-l-etat")
        rangs.append(f'<tr><th scope="row"><a href="{u_ct(d, t)}">{e(nom_t)}</a></th><td class="num">{nm}</td><td class="num">{nq}</td>'
                     f'<td class="num">{len(vt) or ""}</td><td class="num">{ft or ""}</td><td class="num">{bt or ""}</td></tr>')
    docs_html = "".join(f'<li><a href="{e(r["url"])}" rel="nofollow noopener">{e(os.path.basename(r["chemin"]))}</a> <span class="meta">téléchargé le {date_fr(r["date"])}</span></li>' for r in docs.get(d, []))
    sondage = (f"{nb(c['pct'], 1)} % dans les sondages (moyenne de {c['enquetes']} enquêtes, france-vote.fr, au {date_fr(date_sondages)})"
               if c["pct"] is not None else "Pas de moyenne de sondages")
    corps = f"""<h1>{e(c['nom'])}</h1>
<p class="chapo">{e(c['parti'])}, {NOMS_BLOCS.get(c['bloc'], '')}. {sondage}.{' Candidature retirée.' if c['retire'] else ''}</p>
<dl class="fiche">
<div><dt>Programme</dt><dd>{e(st_nom)} : {e(st_def)}. {e(c['resume'])}</dd></div>
<div><dt>Mesures</dt><dd>{nb(n_mes_c)}, chacune avec sa citation et sa page</dd></div>
<div><dt>Questions comparées</dt><dd>{nb(len(pos_par[d]))}</dd></div>
</dl>
<section class="volet"><h2>Les affirmations sont-elles exactes ?</h2>{faits_html}</section>
<section class="volet"><h2>Combien coûte ce qui n'est pas chiffré ?</h2>{cout_html or '<p>Pas encore examiné.</p>'}</section>
<section class="volet"><h2>Est-ce faisable ?</h2>{faisa_html}</section>
<section><h2>Par thème</h2>
<div class="tableau"><table class="liste"><thead><tr><th scope="col">Thème</th><th scope="col" class="num">Mesures</th><th scope="col" class="num">Questions</th><th scope="col" class="num">Vérifications</th><th scope="col" class="num">Faux ou trompeur</th><th scope="col" class="num">Bloqué en droit</th></tr></thead>
<tbody>{"".join(rangs)}</tbody></table></div></section>
{f'<section><h2>Documents analysés</h2><ul class="docs">{docs_html}</ul></section>' if docs_html else ''}"""
    ecrire(u_cand(d), f"{c['nom']} : programme, vérifications, coûts, Présidentielle 2027", corps,
           f"Le programme de {c['nom']} ({c['parti']}) pour la présidentielle 2027 : {n_mes_c} mesures, vérification des chiffres, coûts et faisabilité.",
           classe="page-candidat", fil=[("Accueil", "/"), ("Candidats", "/#candidats"), (c["nom"], None)])

    # candidat × thème
    for t, nom_t, _ in THEMES:
        M = mes_par[d].get(t, [])
        P = sorted([(s, x) for s, x in pos_par[d] if s["theme"] == t], key=lambda sx: (-sx[0]["_poids"], sx[0]["question"]))
        if not (M or P):
            continue
        VT = sorted(verifs[d].get(t, []), key=lambda v: (ORDRE_V.index(v["verdict"]) if v["verdict"] in ORDRE_V else 9, v["ref"]))
        IT = incoh[d].get(t, [])
        CT = [est[m["id"]] for m in M if m["id"] in est]
        parts, somm = [], []
        if P:
            somm.append(("positions", f"Réponses aux questions ({len(P)})"))
            arts = []
            for s, x in P:
                f = fz.get((d, s["id"]))
                arts.append(f"""<article class="pos"><h3><a href="{u_sujet(s['id'])}#{d}">{e(s['question'])}</a></h3>
<p><span class="valeur">{e(x['valeur'])}</span> {e(x['position'])}</p>{badges_faisa(f)}
{f'<details><summary>Faisabilité et précédents</summary>{detail_faisa(f)}</details>' if f else ''}</article>""")
            parts.append(f'<section id="positions"><h2>Réponses aux questions comparées</h2><p class="meta">Comparez avec les autres candidats en ouvrant chaque question.</p>{"".join(arts)}</section>')
        if VT:
            somm.append(("verifications", f"Vérifications ({len(VT)})"))
            arts = []
            for v in VT:
                lib, coul = VERDICTS.get(v["verdict"], (v["verdict"], "neutre"))
                sc = SOURCE_CANDIDAT.get(v.get("source_candidat"), "")
                det = (f"<p>{e(v.get('explication', ''))}</p>" + (f"<p class=\"meta\">Calcul : {e(v['calcul'])}</p>" if v.get("calcul") else "")
                       + (f"<p class=\"meta\">Source : {e(sc)}.</p>" if sc else "") + liste_sources(v.get("sources_verification"), True)
                       + contribution(v))
                reel = (f"<p><strong>En réalité :</strong> {e(v['realite'])}</p>" if v.get("realite")
                        else f"<p>{e(v.get('explication', ''))}</p>")
                arts.append(f"""<article class="verif" id="v-{e(v['ref'])}"><p class="badges">{marque(lib, coul)} <span class="meta">preuve : {e(sources.preuve(v.get('sources_verification')))}</span></p>
<blockquote>{e(v['enonce'])}</blockquote>{reel}
<details><summary>Explication et sources</summary>{det}</details></article>""")
            parts.append(f'<section id="verifications"><h2>Affirmations vérifiées</h2><p class="meta">Du plus grave au plus exact. Le niveau de preuve dit si la meilleure source est officielle, un institut ou la presse ; les symboles disent si l\'extrait cité a été retrouvé dans la page (✓), approché (≈), pas retrouvé (✗) ou pas contrôlable (?).</p>{"".join(arts)}</section>')
        if IT:
            somm.append(("incoherences", f"Incohérences et omissions ({len(IT)})"))
            parts.append('<section id="incoherences"><h2>Incohérences et omissions</h2><ul class="incoh">'
                         + "".join(f'<li>{marque("Incohérence" if x["type"] == "incoherence" else "Omission", "orange" if x["type"] == "incoherence" else "neutre")} {e(x["explication"])}</li>' for x in IT)
                         + "</ul></section>")
        if CT:
            somm.append(("couts", f"Coûts estimés ({len(CT)})"))
            arts = []
            for x in sorted(CT, key=lambda x: -(abs(x.get("montant_haut") or 0))):
                det = (f"<p>{e(x.get('calcul', ''))}</p>" + (f"<p class=\"meta\">Hypothèses : {e(x['hypotheses'])}</p>" if x.get("hypotheses") else "")
                       + liste_sources(x.get("sources_verification")) + contribution(x))
                arts.append(f"""<article class="cout"><h3><a href="#{e(x['ref'])}">{e(mes[x['ref']]['intitule'] if x['ref'] in mes else x['intitule'])}</a></h3>
<p>{e(resume_estim(x))}.</p><details><summary>Calcul et sources</summary>{det}</details></article>""")
            parts.append(f'<section id="couts"><h2>Coût estimé des mesures non chiffrées</h2><p class="meta">Estimations du dépôt pour les mesures que le programme ne chiffre pas, en milliards d\'euros par an.</p>{"".join(arts)}</section>')
        if M:
            somm.append(("mesures", f"Mesures ({len(M)})"))
            arts = []
            for m in M:
                srcs = []
                for s_ in m.get("sources", [])[:3]:
                    u = url_doc(s_["fichier"], s_.get("page"))
                    lib = os.path.basename(s_["fichier"])[:-3] + (f", page {s_['page']}" if s_.get("page") else "")
                    srcs.append(f'<a href="{e(u)}" rel="nofollow noopener">{e(lib)}</a>' if u else e(lib))
                dr = drap.get(m["id"], {})
                tags = [marque(t_, "neutre") for t_ in dr.get("drapeaux", [])]
                if m.get("document_statut") == "ancien":
                    tags.append(marque("document antérieur à 2027", "neutre"))
                ch = " ; ".join(f"{x['valeur']} {x.get('unite') or ''}".strip() for x in m.get("chiffres", []))
                arts.append(f"""<article class="mesure" id="{e(m['id'])}"><h3>{e(m['intitule'])}</h3>
{f"<p>{e(m['detail'])}</p>" if m.get('detail') else ''}
{f'<p class="meta">Chiffres : {e(ch)}</p>' if ch else ''}{f'<p class="meta">Échéance : {e(m["echeance"])}</p>' if m.get('echeance') else ''}
{f'<blockquote>« {e(m["citation"])} »</blockquote>' if m.get('citation') else ''}
<p class="meta">Source : {", ".join(srcs) or "non précisée"}. <span class="id">{e(m['id'])}</span></p>
{f'<p class="meta">{e(resume_estim(est[m["id"]]))}.</p>' if m["id"] in est else ''}
{f'<p class="badges">{" ".join(tags)}</p>' if tags else ''}</article>""")
            parts.append(f'<section id="mesures"><h2>Mesures</h2>{"".join(arts)}</section>')
        sommaire = '<nav class="sommaire" aria-label="Sur cette page"><ul>' + "".join(f'<li><a href="#{a}">{e(t_)}</a></li>' for a, t_ in somm) + "</ul></nav>"
        corps = f"""<h1>{e(c['nom'])} <span class="sous-titre">{e(nom_t)}</span></h1>
{sommaire}{"".join(parts)}"""
        ecrire(u_ct(d, t), f"{c['nom']}, {nom_t} : mesures et vérifications, Présidentielle 2027", corps,
               f"{nom_t} : les propositions de {c['nom']} pour la présidentielle 2027, ses affirmations vérifiées, les coûts et la faisabilité.",
               classe="page-cand-theme", fil=[("Accueil", "/"), (c["nom"], u_cand(d)), (nom_t, None)])

# ---------------------------------------------------------------- méthode
corps = f"""<h1>Méthode</h1>
<div class="texte">
<p class="chapo">Tout ce qui est sur ce site vient des documents publiés par les candidats, traités par des agents (Claude, d'Anthropic) selon des consignes écrites identiques pour tous. Chaque élément renvoie à sa source.</p>
<h2>Les étapes</h2>
<ol>
<li><strong>Les documents.</strong> Programmes, livrets et pages de campagne de chaque candidat sont archivés avec leur date de téléchargement. Les anciennes versions sont gardées.</li>
<li><strong>Les mesures.</strong> Chaque document est découpé en mesures, avec la citation exacte et la page. Un contrôle automatique vérifie que chaque citation figure bien dans le document.</li>
<li><strong>La comparaison.</strong> Pour chaque thème, des questions neutres et précises sont posées (« Quel âge de départ à la retraite ? »), puis la réponse de chaque candidat est résumée à partir de ses mesures. Les candidats qui donnent la même réponse sont regroupés.</li>
<li><strong>Les faits.</strong> Les affirmations chiffrées et les chiffrages des candidats sont vérifiés avec recherche web : la source citée dit-elle cela, le calcul est-il juste, la réalité est-elle celle décrite.</li>
<li><strong>Les coûts.</strong> Les mesures que le candidat ne chiffre pas sont estimées, en fourchette, avec la méthode et les sources, sans compter deux fois ce que le candidat chiffre déjà.</li>
<li><strong>La faisabilité.</strong> Pour chaque position : quel texte il faudrait changer (loi, Constitution, droit européen, traités), qui doit dire oui, et ce qu'ont donné des mesures comparables à l'étranger. Elle ne juge pas le fond.</li>
</ol>
<h2>Dans quel ordre</h2>
<p>Les vérifications commencent par les candidats en tête des sondages (moyenne france-vote.fr) et par les thèmes qui comptent le plus pour les Français (enquête Ifop). Les petits candidats sont donc moins couverts : la page de chaque candidat dit ce qui a été fait.</p>
<h2>Limites</h2>
<ul>
<li>Le travail est fait par des agents, pas relu ligne à ligne par des journalistes. Contrôlez la source avant de reprendre un élément.</li>
<li>Un programme incomplet paraît moins disant. « Rien de publié » sur une question ne veut pas dire que le candidat s'y oppose.</li>
<li>Le nombre de mesures dépend du découpage : comparez le contenu plutôt que les totaux.</li>
<li>Les coûts estimés sont des fourchettes, souvent de confiance faible.</li>
<li>Les programmes évoluent : chaque document porte sa date.</li>
</ul>
<h2>Réutiliser</h2>
<p>Toutes les données sont sur <a href="{DEPOT}">GitHub</a>, en fichiers JSON et CSV, sous licence CC BY 4.0 (le code est sous licence MIT ; les textes des programmes restent à leurs auteurs). Un guide pour interroger les données avec un agent est dans <a href="{DEPOT}/blob/main/AGENTS.md">AGENTS.md</a>, et la méthode détaillée dans <a href="{DEPOT}/blob/main/docs/METHODE.md">docs/METHODE.md</a>.</p>
<h2>Signaler une erreur</h2>
<p>Ouvrez une <a href="{DEPOT}/issues">issue sur GitHub</a> avec l'adresse de la page et la source qui contredit l'élément.</p>
</div>"""
ecrire("/methode/", "Méthode : Présidentielle 2027, les programmes au crible", corps,
       "Comment les programmes de la présidentielle 2027 sont découpés, comparés et vérifiés.", fil=[("Accueil", "/"), ("Méthode", None)])

# ---------------------------------------------------------------- API publique (JSON statique)
# Fichiers servis tels quels sous /api/ ; /api/recherche et /mcp sont calculés par _worker.js à partir de ces fichiers.
DATE_ISO = datetime.date.today().isoformat()

def ecrire_json(chemin, obj):
    cible = os.path.join(OUT, chemin.lstrip("/"))
    os.makedirs(os.path.dirname(cible), exist_ok=True)
    json.dump(obj, open(cible, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return os.path.getsize(cible)

def a_q(sid): return f"/api/questions/{sid}.json"
def a_t(t): return f"/api/themes/{t}.json"
def a_c(d): return f"/api/candidats/{d}.json"
def a_ct(d, t, sec): return f"/api/candidats/{d}/{t}/{sec}.json"

def j_src(L, extrait=False):
    out = []
    for s in L or []:
        x = {"titre": s.get("titre") or s.get("editeur") or "", "editeur": s.get("editeur") or "", "url": s.get("url"), "date": s.get("date") or None}
        if extrait and s.get("extrait"):
            x["extrait"] = s["extrait"]
        out.append(x)
    return out

def j_faisa(x):
    if not x:
        return None
    j, po = x["juridique"], x["politique"]
    return {"juridique": {"verdict": j.get("verdict"), "voie": j.get("voie"), "explication": j.get("explication"), "sources": j_src(j.get("sources"))},
            "politique": {"verdict": po.get("verdict"), "accords_necessaires": po.get("accords", []), "explication": po.get("explication"),
                          "sources": j_src(po.get("sources"))},
            "precedents": [{"pays": q.get("pays"), "periode": q.get("periode"), "mesure": q.get("mesure"), "resultat": q.get("resultat"),
                            "sources": j_src(q.get("sources"))} for q in x.get("precedents") or []],
            "precedents_bilan": x.get("precedents_bilan"), "contribution": j_contribution(x)}

def j_est(x):
    if not x:
        return None
    return {"resume": resume_estim(x), "sens": x.get("sens"), "montant_bas_md_eur_par_an": x.get("montant_bas"),
            "montant_haut_md_eur_par_an": x.get("montant_haut"), "methode": x.get("methode"), "confiance": x.get("confiance"),
            "horizon": x.get("horizon"), "deja_compte_avec": x.get("doublon_de"), "objectif_global": bool(x.get("objectif_global")),
            "operation_financiere": bool(x.get("operation_financiere")), "calcul": x.get("calcul"), "hypotheses": x.get("hypotheses"),
            "sources": j_src(x.get("sources_verification")), "contribution": j_contribution(x)}

def j_sources_mesure(m):
    return [{"document": os.path.basename(s["fichier"]), "page": s.get("page"), "url": url_doc(s["fichier"], s.get("page"))}
            for s in m.get("sources", [])[:3]]

def j_mesure(mid, complet=True):
    m = mes[mid]
    x = {"id": mid, "intitule": m["intitule"], "citation": m.get("citation"), "sources": j_sources_mesure(m),
         "document_anterieur_2027": m.get("document_statut") == "ancien", "url": SITE + u_mes(mid)}
    if complet:
        dr = drap.get(mid, {})
        x.update({"theme": m["categorie"], "detail": m.get("detail"), "chiffres": m.get("chiffres", []), "echeance": m.get("echeance"),
                  "incidence_budgetaire": dr.get("incidence"), "chiffrage_par_le_programme": dr.get("chiffrage"),
                  "signalements": dr.get("drapeaux", []), "cout_estime": j_est(est.get(mid))})
    else:
        x["cout_estime"] = resume_estim(est[mid]) if mid in est else None
    return x

def j_cand_court(d):
    c = cands[d]
    return {"id": d, "nom": c["nom"], "parti": c["parti"], "sondage_pct": c["pct"]}

AVERTISSEMENT = ("Les positions et mesures viennent des documents des candidats (citation et page). Les vérifications, coûts estimés et la "
                 "faisabilité sont des analyses produites par des agents (Claude) avec recherche web, sourcées mais non relues par des journalistes. "
                 "« sans_mesure » : le candidat n'a rien publié sur la question, ce qui ne veut pas dire qu'il s'y oppose.")
tailles = []
idx_api = {"titre": "Présidentielle 2027 : les programmes au crible", "site": SITE, "depot": DEPOT, "licence": "CC BY 4.0",
           "donnees_au": DATE_ISO, "sondages_au": date_sondages, "avertissement": AVERTISSEMENT,
           "candidats": [], "themes": [],
           "adresses": {"recherche": "/api/recherche?q=", "mesures": "/api/mesures?q=&candidat=&theme=", "question": "/api/questions/{theme}/{slug}.json", "theme": "/api/themes/{theme}.json",
                        "candidat": "/api/candidats/{candidat}.json",
                        "candidat_theme": "/api/candidats/{candidat}/{theme}/{positions|verifications|mesures}.json",
                        "mcp": "/mcp", "openapi": "/api/openapi.json"}}
for d in ORDRE:
    c = cands[d]
    idx_api["candidats"].append({"id": d, "nom": c["nom"], "parti": c["parti"], "bloc": c["bloc"], "sondage_pct": c["pct"],
                                 "statut_programme": c["statut"], "retire": c["retire"], "mesures": sum(len(v) for v in mes_par[d].values()),
                                 "questions": len(pos_par[d]), "url": SITE + u_cand(d), "api": a_c(d)})
for t, n, desc in THEMES:
    if sujets_par.get(t):
        idx_api["themes"].append({"id": t, "nom": n, "description": desc, "questions": len(sujets_par[t]), "url": SITE + u_theme(t), "api": a_t(t)})
tailles.append(("/api/index.json", ecrire_json("/api/index.json", idx_api)))

for t, nom_t, desc_t in THEMES:
    S = sujets_par.get(t)
    if not S:
        continue
    tailles.append((a_t(t), ecrire_json(a_t(t), {
        "theme": t, "nom": nom_t, "description": desc_t, "url": SITE + u_theme(t), "donnees_au": DATE_ISO,
        "candidats": [j_cand_court(d) for d in ORDRE if any(x["dossier"] == d for s in S for x in s["positions"])],
        "questions": [{"id": s["id"], "question": s["question"], "url": SITE + u_sujet(s["id"]), "api": a_q(s["id"]),
                       "reponses": {x["dossier"]: x["valeur"] for x in s["positions"]}} for s in S],
        "note": "reponses : réponse courte de chaque candidat (clé = id du candidat) ; un candidat absent n'a rien publié sur la question."})))
    ecrire_json(f"/api/themes/{t}/mesures-liste.json", [[m["id"], m["intitule"], d] for d in ORDRE for m in mes_par[d].get(t, [])])
    for s in S:
        groupes = collections.defaultdict(list)
        for x in s["positions"]:
            groupes[x["valeur"]].append(x)
        ordre_g = sorted(groupes.items(), key=lambda kv: (-math.fsum(cands[x["dossier"]]["pct"] or 0 for x in kv[1]), -len(kv[1]), kv[0]))
        sans = sorted([par_nom[n] for n in s.get("sans_mesure", []) if n in par_nom and par_nom[n]["d"] in cands], key=rang)
        tailles.append((a_q(s["id"]), ecrire_json(a_q(s["id"]), {
            "id": s["id"], "theme": t, "theme_nom": nom_t, "question": s["question"], "description": s.get("description"),
            "url": SITE + u_sujet(s["id"]), "donnees_au": DATE_ISO,
            "reponses": [{"valeur": v, "candidats": [dict(j_cand_court(x["dossier"]), position=x["position"], document_anterieur_2027=bool(x.get("ancien")),
                                                          url=SITE + u_sujet(s["id"]) + "#" + x["dossier"],
                                                          mesures=[j_mesure(m, False) for m in x["mesures"] if m in mes],
                                                          faisabilite=j_faisa(fz.get((x["dossier"], s["id"]))))
                                                     for x in sorted(L, key=lambda x: rang(cands[x["dossier"]]))]} for v, L in ordre_g],
            "sans_mesure": [{"id": x["d"], "nom": x["nom"]} for x in sans],
            "avertissement": AVERTISSEMENT})))

for d in ORDRE:
    c = cands[d]
    V_ = [v for L in verifs[d].values() for v in L]
    F_ = [x for (dd, _), x in fz.items() if dd == d]
    bc, rv = bil_chif.get(d), bil_releve.get(c["nom"])
    themes_c = []
    for t, nom_t, _ in THEMES:
        M = mes_par[d].get(t, [])
        P = sorted([(s, x) for s, x in pos_par[d] if s["theme"] == t], key=lambda sx: (-sx[0]["_poids"], sx[0]["question"]))
        if not (M or P):
            continue
        VT = sorted(verifs[d].get(t, []), key=lambda v: (ORDRE_V.index(v["verdict"]) if v["verdict"] in ORDRE_V else 9, v["ref"]))
        tete = {"candidat": j_cand_court(d), "theme": t, "theme_nom": nom_t, "url": SITE + u_ct(d, t), "donnees_au": DATE_ISO}
        tailles.append((a_ct(d, t, "positions"), ecrire_json(a_ct(d, t, "positions"), dict(tete, positions=[
            {"question_id": s["id"], "question": s["question"], "valeur": x["valeur"], "position": x["position"],
             "document_anterieur_2027": bool(x.get("ancien")), "url": SITE + u_sujet(s["id"]) + "#" + d, "api_question": a_q(s["id"]),
             "mesures": [m for m in x["mesures"] if m in mes], "faisabilite": j_faisa(fz.get((d, s["id"])))} for s, x in P]))))
        tailles.append((a_ct(d, t, "verifications"), ecrire_json(a_ct(d, t, "verifications"), dict(tete, verifications=[
            {"ref": v["ref"], "verdict": v["verdict"], "enonce": v["enonce"], "realite": v.get("realite"), "explication": v.get("explication"),
             "calcul": v.get("calcul"), "source_citee_par_le_programme": v.get("source_candidat"),
             "niveau_de_preuve": sources.preuve(v.get("sources_verification")), "sources": j_src(v.get("sources_verification"), True),
             "contribution": j_contribution(v), "url": SITE + u_ct(d, t) + "#v-" + v["ref"]} for v in VT],
            incoherences=[{"type": x["type"], "explication": x["explication"], "refs": x.get("refs", [])} for x in incoh[d].get(t, [])]))))
        tailles.append((a_ct(d, t, "mesures"), ecrire_json(a_ct(d, t, "mesures"), dict(tete, mesures=[j_mesure(m["id"]) for m in M]))))
        themes_c.append({"id": t, "nom": nom_t, "mesures": len(M), "questions": len(P), "verifications": len(VT), "url": SITE + u_ct(d, t),
                         "api": {k: a_ct(d, t, k) for k in ("positions", "verifications", "mesures")}})
    ecrire_json(f"/api/candidats/{d}/mesures-liste.json", [[m["id"], m["intitule"], m["categorie"]] for L in mes_par[d].values() for m in L])
    st_nom, st_def = STATUTS.get(c["statut"], (c["statut"], ""))
    tailles.append((a_c(d), ecrire_json(a_c(d), {
        "id": d, "nom": c["nom"], "parti": c["parti"], "bloc": c["bloc"], "declaration": c["declaration"], "retire": c["retire"],
        "statut_programme": c["statut"], "statut_explication": st_def, "documents_resume": c["resume"],
        "sondage": {"pct": c["pct"], "enquetes": c["enquetes"], "date": date_sondages, "source": "france-vote.fr (moyenne sur 120 jours)"},
        "url": SITE + u_cand(d), "donnees_au": DATE_ISO,
        "mesures": sum(len(L) for L in mes_par[d].values()), "questions": len(pos_par[d]),
        "faits_verifies": dict(collections.Counter(v["verdict"] for v in V_), total=len(V_)),
        "chiffrage": ({"mesures_a_incidence_budgetaire": int(rv["a_incidence_budgetaire"]), "non_chiffrees_par_le_programme": int(rv["non_chiffrees"])} if rv else {})
                     | ({"estimees": int(bc["mesures_chiffrees"]), "a_estimer": int(bc["mesures_non_chiffrees_total"]),
                         "creusent_le_deficit_md_eur_par_an": [float(bc["creuse_bas"]), float(bc["creuse_haut"])],
                         "reduisent_le_deficit_md_eur_par_an": [float(bc["comble_bas"]), float(bc["comble_haut"])]}
                        if bc and bc.get("creuse_bas") not in (None, "") else {}),
        "budget_annonce": [a["affirmation"] for a in budget_annonce.get(d, [])[:8]],
        "faisabilite": dict(collections.Counter(x["juridique"].get("verdict") for x in F_), positions_examinees=len(F_),
                            majorite_suffit=sum(1 for x in F_ if x["politique"].get("verdict") == "majorite-suffit"),
                            opposition_declaree=sum(1 for x in F_ if x["politique"].get("verdict") == "opposition-declaree"),
                            avec_precedent=sum(1 for x in F_ if x.get("precedents"))),
        "themes": themes_c,
        "documents": [{"fichier": os.path.basename(r["chemin"]), "url": r["url"], "telecharge_le": r["date"]} for r in docs.get(d, [])],
        "avertissement": AVERTISSEMENT})))

# index de la recherche côté serveur (questions, candidats, thèmes ; les mesures se cherchent par candidat ou par thème)
idx_srv = []
for d in ORDRE:
    c = cands[d]
    idx_srv.append(["c", c["nom"], d, f"{c['parti']} {NOMS_BLOCS.get(c['bloc'], '')}", c["pct"] or 0])
for t, n, desc in THEMES:
    if sujets_par.get(t):
        idx_srv.append(["t", n, t, f"{t} {desc}", 0])
for s in sujets.values():
    vals = " ; ".join(sorted({x["valeur"] for x in s["positions"]}))
    idx_srv.append(["q", s["question"], s["id"], f"{TH[s['theme']][0]} | {s.get('description') or ''} | {vals}", s["_poids"] / 10])
ecrire_json("/api/index-recherche.json", {"donnees_au": DATE_ISO, "site": SITE, "e": idx_srv})
grands = sorted(tailles, key=lambda x: -x[1])[:3]
print("API : " + ", ".join(f"{c} {t / 1e3:.0f} ko" for c, t in grands))

# ---------------------------------------------------------------- assistant, MCP, API, llms.txt
EXEMPLES_Q = ["Quel âge de départ à la retraite proposent les candidats en tête des sondages ?",
              "Que proposent les candidats sur le nucléaire ?",
              "Quelles mesures des candidats en tête seraient bloquées par la Constitution ?"]
corps = f"""<h1>Poser une question</h1>
<p class="chapo">Claude, l'assistant d'Anthropic, lit les données de ce site pour vous répondre, avec les liens vers les pages d'où viennent ses réponses. Il fonctionne avec votre propre clé d'API Anthropic.</p>
<details id="zone-cle" class="cle" open><summary>Votre clé d'API Anthropic</summary>
<form id="form-cle" class="ligne-cle"><label for="cle">Clé (elle commence par sk-ant-)</label>
<input id="cle" type="password" autocomplete="off" spellcheck="false" placeholder="sk-ant-…"><button type="submit">Enregistrer pour cet onglet</button></form>
<p class="meta"><span id="etat-cle"></span> <button type="button" id="oublier" class="lien" hidden>Oublier la clé</button></p>
<ul class="meta">
<li>La clé reste dans ce navigateur, le temps de l'onglet, et n'est envoyée qu'à api.anthropic.com. Ce site n'a pas de serveur qui la reçoive ; <a href="{DEPOT}/blob/main/outils/gabarit_site/assistant.js">son code est public</a>.</li>
<li>Chaque question est facturée sur votre compte Anthropic, en général quelques centimes ; le coût estimé s'affiche sous chaque réponse.</li>
<li>Par prudence, créez une clé réservée à cet usage, avec une limite de dépense, et supprimez-la ensuite. Ne collez jamais une clé sur un site en qui vous n'avez pas confiance.</li>
<li>Pas de clé ? Elle se crée sur <a href="https://platform.claude.com/">platform.claude.com</a>. Sans clé, ajoutez ce site à votre propre assistant (Claude, ChatGPT…), <a href="#mcp">voir plus bas</a>.</li>
</ul></details>
<section class="conversation" aria-label="Conversation">
<div id="fil"></div>
<form id="form-question" class="demande"><label class="vh" for="question">Votre question</label>
<textarea id="question" rows="3" placeholder="Votre question sur les programmes"></textarea>
<div class="actions"><button type="submit" id="envoyer">Envoyer</button><button type="button" id="arreter" hidden>Arrêter</button><button type="button" id="recommencer" class="lien" hidden>Nouvelle conversation</button></div></form>
<p class="exemples">Par exemple : {" ".join(f'<button type="button" class="lien" data-exemple>{e(q)}</button>' for q in EXEMPLES_Q)}</p>
<noscript><p class="vide">Cette page a besoin de JavaScript. Les mêmes données se consultent sans lui depuis l'<a href="/">accueil</a>.</p></noscript>
</section>
<section id="mcp"><h2>Utiliser ces données depuis votre assistant</h2>
<p>Ce site est aussi un serveur MCP : Claude, ChatGPT et les autres assistants qui savent l'utiliser y lisent les mêmes données pour répondre à vos questions, sans clé ni compte ici.</p>
<p class="adresse"><code>{SITE}/mcp</code></p>
<ul>
<li><strong>Claude</strong> (claude.ai et applications) : Paramètres, Connecteurs, « Ajouter un connecteur personnalisé », puis collez l'adresse.</li>
<li><strong>ChatGPT</strong> : dans les connecteurs (mode développeur), ajoutez un serveur MCP avec cette adresse, sans authentification.</li>
<li><strong>Claude Code</strong> : <code>claude mcp add --transport http programmes-2027 {SITE}/mcp</code></li>
<li>Tout autre client MCP en HTTP (« streamable HTTP »), sans authentification.</li>
</ul>
<p class="meta">Outils proposés : recherche, comparaison des candidats sur une question, questions d'un thème, fiche d'un candidat, ses positions, vérifications et mesures par thème, recherche et détail des mesures. Lecture seule.</p></section>
<section id="api"><h2>API pour les développeurs</h2>
<p>Les mêmes données en JSON, sans clé, ouvertes à tous les sites (CORS) :</p>
<ul>
<li><a href="/api/index.json">/api/index.json</a> : candidats, thèmes et adresses de l'API</li>
<li><a href="/api/recherche?q=retraite">/api/recherche?q=retraite</a> : candidats, thèmes et questions</li>
<li><a href="/api/questions/retraites/age-legal.json">/api/questions/retraites/age-legal.json</a> : une question, la réponse de chaque candidat</li>
<li><code>/api/candidats/&lt;candidat&gt;.json</code> et <code>/api/candidats/&lt;candidat&gt;/&lt;thème&gt;/positions.json</code> (ou <code>verifications.json</code>, <code>mesures.json</code>)</li>
<li><a href="/api/openapi.json">/api/openapi.json</a> : description OpenAPI ; <a href="/llms.txt">/llms.txt</a> : résumé pour les agents ; <a href="{DEPOT}">le dépôt GitHub</a> : toutes les données brutes</li>
</ul>
<p class="meta">Une réponse de plus de 90 ko est découpée : reprenez à <code>pagination.suivant</code> avec <code>?debut=</code>. Licence CC BY 4.0 : citez « Présidentielle 2027 : les programmes au crible ».</p></section>"""
ecrire("/assistant/", "Poser une question : Présidentielle 2027", corps,
       "Interroger les programmes de la présidentielle 2027 avec Claude (votre clé d'API), depuis votre assistant (serveur MCP) ou par l'API JSON.",
       classe="page-assistant", fil=[("Accueil", "/"), ("Poser une question", None)],
       script=f'<script type="module" src="/assistant.js?v={V}"></script>')

ecrire("/confidentialite/", "Confidentialité : Présidentielle 2027", f"""<h1>Confidentialité</h1>
<p>Ce site ne dépose aucun cookie, ne mesure pas l'audience et ne demande ni compte ni donnée personnelle.</p>
<ul>
<li><strong>Hébergement.</strong> Le site est servi par Cloudflare (Cloudflare Pages), qui traite les adresses IP et des journaux techniques pour acheminer les pages et protéger le service.</li>
<li><strong>Recherche.</strong> Elle se fait dans votre navigateur : vos mots ne sont pas envoyés.</li>
<li><strong>Poser une question.</strong> Votre clé d'API et vos questions partent directement de votre navigateur vers Anthropic (api.anthropic.com), selon les conditions de votre compte Anthropic. Ce site ne les reçoit pas. La clé reste dans le stockage de l'onglet et s'efface à sa fermeture.</li>
<li><strong>Serveur MCP et API.</strong> Quand un assistant (Claude, ChatGPT…) ou un programme interroge ce site, il reçoit seulement les paramètres de la demande (mots cherchés, identifiants de candidat, de thème ou de question), jamais la conversation. Ces paramètres ne sont pas conservés, en dehors des journaux techniques de Cloudflare.</li>
<li><strong>Contributions.</strong> Les vérifications faites par des bénévoles affichent le nom de leur compte GitHub, la date et le modèle utilisé, comme dans l'historique public du dépôt.</li>
</ul>
<p>Questions ou demandes : <a href="{DEPOT}/issues">ouvrir une issue sur GitHub</a>.</p>""",
       "Ce que le site fait des données : ni cookie, ni mesure d'audience, ni compte.", fil=[("Accueil", "/"), ("Confidentialité", None)])

# description OpenAPI (actions d'un GPT personnalisé, autres clients)
def op(oid, resume, params, desc=""):
    return {"get": {"operationId": oid, "summary": resume, "description": desc or resume, "parameters": params,
                    "responses": {"200": {"description": "JSON", "content": {"application/json": {"schema": {"type": "object"}}}},
                                  "404": {"description": "Inconnu", "content": {"application/json": {"schema": {"type": "object"}}}}}}}
def pp(nom, desc, enum=None):
    return {"name": nom, "in": "path", "required": True, "description": desc, "schema": {"type": "string", **({"enum": enum} if enum else {})}}
def pq(nom, desc, typ="string", requis=False):
    return {"name": nom, "in": "query", "required": requis, "description": desc, "schema": {"type": typ}}
P_CANDIDATS = pq("candidats", "Limiter à ces candidats : identifiants ou noms séparés par des virgules (le-pen,melenchon)")
P_DEBUT = pq("debut", "Reprendre une réponse découpée à pagination.suivant", "integer")
openapi = {
    "openapi": "3.1.0",
    "info": {"title": "Présidentielle 2027 : les programmes au crible", "version": "1",
             "description": "Programmes des candidats à la présidentielle française de 2027 : mesures citées avec leur page, comparaison question par question, "
                            "vérification des affirmations, coût des mesures non chiffrées, faisabilité juridique et politique. Lecture seule, sans clé. "
                            "Contenu en français. " + AVERTISSEMENT},
    "servers": [{"url": SITE}],
    "paths": {
        "/api/index.json": op("apercu", "Candidats (identifiants, partis, sondages), thèmes et mode d'emploi", []),
        "/api/recherche": op("chercher", "Chercher candidats, thèmes et questions comparées", [pq("q", "Mots en français, par exemple retraite, nucléaire, ISF", requis=True), pq("limite", "Nombre de résultats (15 par défaut, 50 au plus)", "integer")],
                             "Recherche sans accents ni casse. Un résultat de type question a un identifiant <thème>/<question> à passer à comparerQuestion."),
        "/api/questions/{theme}/{question}.json": op("comparerQuestion", "La réponse de chaque candidat à une question", [pp("theme", "Première partie de l'identifiant de question"), pp("question", "Seconde partie de l'identifiant de question"), P_CANDIDATS, pq("court", "1 pour la vue courte : positions, titres des mesures, verdicts de faisabilité, sans citations ni sources"), P_DEBUT],
                                                    "Réponses regroupées, chacune avec la position du candidat, les mesures citées (citation, page) et la faisabilité quand elle a été examinée ; sans_mesure liste les candidats qui n'ont rien publié sur la question."),
        "/api/themes/{theme}.json": op("questionsDuTheme", "Les questions d'un thème et la réponse courte de chaque candidat", [pp("theme", "Identifiant du thème", [t for t, _, _ in THEMES if sujets_par.get(t)]), P_CANDIDATS, P_DEBUT]),
        "/api/candidats/{candidat}.json": op("ficheCandidat", "Fiche d'un candidat : programme, sondages, vérifications, coût, faisabilité, thèmes", [pp("candidat", "Identifiant (voir apercu) ou nom, par exemple le-pen")]),
        "/api/candidats/{candidat}/{theme}/{section}.json": op("candidatTheme", "Positions, vérifications ou mesures d'un candidat sur un thème", [pp("candidat", "Identifiant ou nom"), pp("theme", "Identifiant du thème"), pp("section", "positions, verifications ou mesures", ["positions", "verifications", "mesures"]), P_DEBUT]),
        "/api/mesures": op("chercherMesures", "Chercher les mesures d'un candidat ou d'un thème", [pq("q", "Mots en français"), pq("candidat", "Identifiant ou nom"), pq("theme", "Identifiant du thème"), pq("limite", "Nombre de résultats (25 par défaut)", "integer")],
                           "Il faut un candidat ou un thème. Les identifiants de mesure renvoyés se passent à mesure."),
        "/api/mesures/{id}": op("mesure", "Une mesure en détail : citation, page, chiffres, coût annoncé et coût estimé", [pp("id", "Identifiant de mesure, par exemple melenchon-lfi-026")]),
    },
}
ecrire_json("/api/openapi.json", openapi)

llms = [f"# Présidentielle 2027 : les programmes au crible", "",
        f"> Les programmes des {len(cands)} candidats à l'élection présidentielle française de 2027, découpés en {nb(len(mes))} mesures citées avec leur page, "
        f"comparés sur {nb(len(sujets))} questions, puis vérifiés : exactitude des affirmations, coût des mesures non chiffrées, faisabilité juridique et politique, précédents à l'étranger. Contenu en français, données au {AUJ}.", "",
        AVERTISSEMENT, "",
        "## Pour un agent", "",
        f"- [Serveur MCP]({SITE}/mcp) : HTTP « streamable », sans authentification, lecture seule ; outils search, get_question, get_theme, get_candidate, get_candidate_theme, search_measures, get_measure, get_overview",
        f"- [API JSON]({SITE}/api/index.json) : sans clé, CORS ouvert ; recherche : {SITE}/api/recherche?q=retraite",
        f"- [Description OpenAPI]({SITE}/api/openapi.json)",
        f"- [Mode d'emploi]({SITE}/assistant/) : MCP, API, et questions posées avec sa propre clé d'API Anthropic",
        f"- [Dépôt GitHub]({DEPOT}) : toutes les données brutes (JSONL, CSV) ; [AGENTS.md]({DEPOT}/blob/main/AGENTS.md) décrit les fichiers et les identifiants", "",
        "## Adresses des pages", "",
        f"- {SITE}/t/<thème>/ : tableau d'un thème, une ligne par question, une colonne par candidat",
        f"- {SITE}/s/<thème>/<question>/ : une question, la réponse de chaque candidat",
        f"- {SITE}/c/<candidat>/ et {SITE}/c/<candidat>/<thème>/ : fiche d'un candidat, détail par thème (#<id de mesure>, #v-<ref> pour une vérification)",
        f"- {SITE}/sitemap.xml : toutes les pages", "",
        "## Thèmes", ""]
llms += [f"- [{n}]({SITE}{u_theme(t)}) : {pluriel(len(sujets_par[t]), 'question')} ; {desc}" for t, n, desc in THEMES if sujets_par.get(t)]
llms += ["", "## Candidats", "", f"Par moyenne des sondages (france-vote.fr, au {date_fr(date_sondages)}).", ""]
llms += [f"- [{cands[d]['nom']}]({SITE}{u_cand(d)}) : {cands[d]['parti']}, {nb(cands[d]['pct'], 1) + ' %' if cands[d]['pct'] is not None else 'sans sondage'}, "
         f"{STATUTS.get(cands[d]['statut'], (cands[d]['statut'],))[0].lower()}, identifiant {d}" + (" (retiré)" if cands[d]["retire"] else "") for d in ORDRE]
llms += ["", "## Optional", "", f"- [Méthode]({SITE}/methode/)", f"- [Confidentialité]({SITE}/confidentialite/)", f"- [Licence CC BY 4.0]({DEPOT}/blob/main/LICENSE.md)", ""]
open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write("\n".join(llms))

# partie dynamique (Cloudflare Pages, mode avancé) et bibliothèque d'Anthropic pour la page /assistant/
shutil.copy(os.path.join(GABARIT, "_worker.js"), os.path.join(OUT, "_worker.js"))
json.dump({"version": 1, "include": ["/mcp", "/mcp/", "/api", "/api/*"], "exclude": []}, open(os.path.join(OUT, "_routes.json"), "w"))
shutil.copytree(os.path.join(GABARIT, "vendor"), os.path.join(OUT, "vendor"))
shutil.copy(os.path.join(GABARIT, "assistant.js"), os.path.join(OUT, "assistant.js"))

# ---------------------------------------------------------------- recherche, fichiers fixes
index = []
for d in ORDRE:
    c = cands[d]
    index.append(["c", c["nom"], u_cand(d), c["parti"], f"{c['parti']} {NOMS_BLOCS.get(c['bloc'], '')}", c["pct"] or 0])
for t, n, desc in THEMES:
    if sujets_par.get(t):
        index.append(["t", n, u_theme(t), pluriel(len(sujets_par[t]), "question"), desc, 0])
for s in sujets.values():
    vals = " ".join(sorted({x["valeur"] for x in s["positions"]}))
    index.append(["s", s["question"], u_sujet(s["id"]), f"{TH[s['theme']][0]}, {pluriel(len(s['positions']), 'candidat')}",
                  f"{TH[s['theme']][0]} {vals}", s["_poids"] / 10])
for mid, m in mes.items():
    c = cands[m["_d"]]
    index.append(["m", m["intitule"], u_mes(mid), f"{c['nom']}, {TH.get(m['categorie'], (m['categorie'],))[0]}",
                  f"{c['nom']} {TH.get(m['categorie'], ('',))[0]} {(m.get('detail') or '')[:160]}", c["pct"] or 0])
for d in ORDRE:
    c = cands[d]
    for t, L in verifs[d].items():
        for v in L:
            lib = VERDICTS.get(v["verdict"], (v["verdict"],))[0]
            index.append(["v", v["enonce"], u_ct(d, t) + "#v-" + v["ref"], f"{lib}, {c['nom']}", f"{c['nom']} {lib} {TH[t][0]}", c["pct"] or 0])
os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
json.dump({"v": V, "e": index}, open(os.path.join(OUT, "data", "recherche.json"), "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))

open(os.path.join(OUT, "style.css"), "w", encoding="utf-8").write(css)
open(os.path.join(OUT, "app.js"), "w", encoding="utf-8").write(js)
open(os.path.join(OUT, "_headers"), "w", encoding="utf-8").write("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: interest-cohort=()
  Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self' https://api.anthropic.com; base-uri 'none'; form-action 'self'; frame-ancestors 'none'
/style.css
  Cache-Control: public, max-age=31536000, immutable
/app.js
  Cache-Control: public, max-age=31536000, immutable
/data/*
  Cache-Control: public, max-age=3600
/vendor/*
  Cache-Control: public, max-age=86400
/llms.txt
  Content-Type: text/plain; charset=utf-8
  Access-Control-Allow-Origin: *
""")
open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(
    "User-agent: *\nAllow: /\n" + (f"Sitemap: {BASE}/sitemap.xml\n" if BASE else ""))
ecrire("/404.html", "Page introuvable : Présidentielle 2027", f"""<h1>Cette page n'existe pas</h1>
<p class="chapo">L'adresse a peut-être changé. Cherchez la mesure ou la question depuis l'accueil.</p>
<form class="cherche" action="/" role="search"><label for="q">Chercher une mesure, une question ou un candidat</label>
<input id="q" name="q" type="search" autocomplete="off"></form>""")
if BASE:
    urls = "".join(f"<url><loc>{BASE}{u}</loc></url>" for u in pages_ecrites if not u.endswith(".html"))
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
taille = sum(os.path.getsize(os.path.join(a, f)) for a, _, F in os.walk(OUT) for f in F)
print(f"{len(pages_ecrites)} pages, {len(index)} entrées de recherche, {taille / 1e6:.1f} Mo -> site/")
