"""Contrôle automatique des sources de vérification : chaque extrait cité par un agent se trouve-t-il bien dans la page ?

Pour chaque URL des `sources_verification` (verification/faits/_travail/*/*/f*.jsonl) : téléchargement (curl, une fois
par URL, mis en cache dans verification/faits/_travail/pages/), texte extrait (HTML : balises retirées ; PDF : pdftotext),
puis recherche de l'extrait, sans tenir compte de la casse, de la ponctuation ni des espaces.
Statuts : `retrouve` (extrait entier), `approchant` (au moins 80 % de ses suites de 6 mots), `chiffres-retrouves`
(extrait reformulé, mais tous ses nombres, hors années seules, sont dans la page), `absent`,
`page-inaccessible` (erreur, page vide, page de blocage des robots ou rendue en JavaScript : rien ne peut être conclu).
Sortie : verification/faits/_travail/extraits.csv ; le rendu (outils/verifier_faits.py) l'utilise.

Usage : python3 -I outils/controler_extraits.py [--jobs 4] [--incremental] [--unites cand/theme ... --sortie f.csv]
  --incremental  garde le statut des extraits déjà dans extraits.csv et ne télécharge que les pages des extraits nouveaux
                 (publication automatique, sans le cache des pages)
  --unites       contrôle seulement ces unités et écrit le résultat dans --sortie, sans toucher à extraits.csv
                 (vérification d'une contribution)
Les pages téléchargées sont des données : elles ne sont jamais exécutées.
"""
import argparse, concurrent.futures as cf, csv, glob, hashlib, html, json, os, re, subprocess, unicodedata

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(R, "verification", "faits", "_travail")
PAGES = os.path.join(T, "pages")

def norm(s):
    s = unicodedata.normalize("NFKC", s).lower().replace("­", "")
    s = re.sub(r"-\s+", "", s)
    return " ".join(re.sub(r"[\W_]+", " ", s).split())

def texte_html(t):
    t = re.sub(r"(?is)<(script|style|noscript|svg)\b[^>]*>.*?</\1\s*>", " ", t)
    return html.unescape(re.sub(r"(?s)<[^>]+>", " ", t))

def recuperer(url):
    """Texte normalisé de la page (mis en cache), ou None."""
    h = hashlib.sha1(url.encode()).hexdigest()[:16]
    cache = os.path.join(PAGES, h + ".txt")
    if os.path.exists(cache):
        t = open(cache, encoding="utf-8").read()
        return t or None
    brut = os.path.join(PAGES, h + ".brut")
    p = subprocess.run(["curl", "-sL", "--compressed", "--max-time", "40", "--max-filesize", "60000000", "-A", "Mozilla/5.0 (verification)",
                        "-o", brut, "-w", "%{http_code} %{content_type}", "--", url], capture_output=True, text=True)
    code, _, type_ = p.stdout.partition(" ")
    t = ""
    # 401, 403, 407, 429 : accès refusé ou robots bloqués ; 5xx : site en panne. Rien ne peut être conclu sur l'extrait.
    # 404 et 410 restent lisibles : une page qui n'existe pas ne contient pas l'extrait.
    refus = code in ("401", "403", "407", "429") or code.startswith("5")
    if p.returncode == 0 and os.path.exists(brut) and not refus:
        debut = open(brut, "rb").read(5)
        if debut.startswith(b"%PDF") or "pdf" in type_.lower():
            q = subprocess.run(["pdftotext", "-q", brut, "-"], capture_output=True, text=True)
            t = q.stdout
        else:
            t = texte_html(open(brut, encoding="utf-8", errors="ignore").read())
        t = norm(t)
    if os.path.exists(brut):
        os.remove(brut)
    open(cache, "w", encoding="utf-8").write(t)
    return t or None

BLOCAGE = re.compile(r"access denied|permission to access|captcha|enable javascript|activez javascript|just a moment|"
                     r"checking your browser|are you a robot|êtes vous un robot|request blocked|forbidden|"
                     r"you have been blocked|attention required|not a bot|site web indisponible|service unavailable")

def statut(extrait, page):
    if page is None or len(page) < 500 or (len(page) < 3000 and BLOCAGE.search(page)):
        return "page-inaccessible"     # erreur, page vide ou page de blocage des robots
    e = norm(extrait)
    if not e:
        return "absent"
    if e in page:
        return "retrouve"
    mots = e.split()
    if len(mots) >= 8:
        suites = [" ".join(mots[i:i + 6]) for i in range(len(mots) - 5)]
        if sum(s in page for s in suites) >= 0.8 * len(suites):
            return "approchant"
    nombres = [norm(n) for n in re.findall(r"\d(?:[\d\s.,]*\d)?", extrait)]
    nombres = [n for n in nombres if n and not re.fullmatch(r"(19|20)\d\d", n)]     # les années seules ne prouvent rien
    if nombres and all(re.search(r"(?<!\d )\b" + re.escape(n) + r"\b(?! \d)", page) for n in nombres):
        return "chiffres-retrouves"    # extrait reformulé, mais tous ses chiffres sont dans la page
    return "absent"

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--incremental", action="store_true")
    ap.add_argument("--unites", nargs="*")
    ap.add_argument("--sortie")
    a = ap.parse_args()
    if bool(a.unites) != bool(a.sortie):
        ap.error("--unites et --sortie vont ensemble")
    os.makedirs(PAGES, exist_ok=True)
    connus = {}
    if a.incremental and os.path.exists(os.path.join(T, "extraits.csv")):
        connus = {(x["url"], x["extrait"]): x["statut"] for x in csv.DictReader(open(os.path.join(T, "extraits.csv"), encoding="utf-8"))}
    lignes = []
    for f in sorted(glob.glob(os.path.join(T, "*", "*", "[fr][0-9]*.jsonl"))):
        unite = "/".join(f.split(os.sep)[-3:-1])
        if a.unites and unite not in a.unites:
            continue
        for l in open(f, encoding="utf-8"):
            if not l.strip():
                continue
            v = json.loads(l)
            for s in v.get("sources_verification") or []:
                if str(s.get("url", "")).startswith("http"):
                    lignes.append({"unite": unite, "ref": v.get("ref") or "+".join(v.get("refs", [])),
                                   "url": s["url"], "extrait": s.get("extrait", "")})
    urls = sorted({x["url"] for x in lignes if (x["url"], x["extrait"]) not in connus})
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        pages = dict(zip(urls, ex.map(recuperer, urls)))
    for x in lignes:
        x["statut"] = connus.get((x["url"], x["extrait"])) or statut(x["extrait"], pages[x["url"]])
    with open(a.sortie or os.path.join(T, "extraits.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["unite", "ref", "url", "statut", "extrait"])
        w.writeheader(); w.writerows(lignes)
    from collections import Counter
    c = Counter(x["statut"] for x in lignes)
    print(f"{len(lignes)} extraits, {len(urls)} pages : " + ", ".join(f"{k} {v}" for k, v in c.most_common()))
