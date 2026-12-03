"""Construit corpus/ : un fichier Markdown lisible par les agents pour chaque document de programmes/.

- PDF : texte page par page, marqueurs « [page N] ». Base : le texte intégré au PDF (pdftotext en
  ordre de lecture, qui suit les colonnes). On y ajoute, sous « [texte en image, OCR] », les lignes
  de l'OCR (Vision macOS, français) dont la majorité des mots sont absents du texte intégré : c'est
  le texte contenu dans des images. Une page sans texte intégré est donc entièrement en OCR.
  L'OCR est mis en cache à côté du PDF (<nom>.ocr.txt).
- Pages web (types web/dom du manifeste) : texte du DOM rendu (<nom>.txt), sans pagination.
- En-tête YAML : candidat, document, URL source, fichier original, type, pages, méthode du texte.

Usage : python3 -I outils/construire_corpus.py [filtre-sur-le-chemin] [--jobs N]
"""
import csv, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P, C = os.path.join(R, "programmes"), os.path.join(R, "corpus")
OCR = os.path.join(R, "outils", "bin", "ocr")
import argparse
ap = argparse.ArgumentParser()
ap.add_argument("filtre", nargs="?", default="", help="ne traiter que les chemins contenant ce texte")
ap.add_argument("--jobs", type=int, default=3)
a = ap.parse_args()
filtre, jobs = a.filtre, a.jobs

kind = {}
for l in open(os.path.join(R, "outils", "manifest.tsv"), encoding="utf-8"):
    if l.startswith("#") or not l.strip():
        continue
    d, n, k, u = l.rstrip("\n").split("\t")
    kind[f"{d}/{n}"] = k
cand = {}
for r in csv.DictReader(open(os.path.join(R, "candidats.csv"), encoding="utf-8")):
    if r["dossier"]:
        cand[r["dossier"].removeprefix("programmes/")] = r

def candidat_de(chemin):
    for dossier, r in cand.items():
        if chemin.startswith(dossier + "/"):
            return r
    return {"candidat": "?", "parti": "?"}

# Sections de navigation des sites de campagne (liens vers d'autres mesures, actualités, dons) :
# retirées du titre « ## … » jusqu'au titre suivant, pour éviter de faux doublons entre pages.
NAVIGATION = re.compile(r"^## (Dans le même thème|Autres mesures|Dans les actualités|Les autres thématiques|"
                        r"Vos avis|la campagne au creux de votre main|Un geste pour une campagne|Le projet «|Discutons-en ensemble)", re.I)

def sans_navigation(txt):
    out, saute = [], False
    for ligne in txt.splitlines():
        if ligne.startswith("## "):
            saute = bool(NAVIGATION.match(ligne))
        if not saute:
            out.append(ligne)
    return "\n".join(out) + "\n"

def normmots(s):
    return re.sub(r"[\W_]+", " ", s.lower()).split()

def pages_pdftotext(pdf):
    out = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout
    return out.split("\f")

def pages_ocr(pdf):
    cache = pdf[:-4] + ".ocr.txt"
    if not os.path.exists(cache) or os.path.getmtime(cache) < os.path.getmtime(pdf):
        out = subprocess.run([OCR, pdf], capture_output=True, text=True).stdout
        open(cache, "w", encoding="utf-8").write(out)
    txt = open(cache, encoding="utf-8").read()
    parts = re.split(r"^===== page (\d+) =====$", txt, flags=re.M)
    return {int(parts[i]): parts[i + 1].strip("\n") for i in range(1, len(parts), 2)}

def entete(meta):
    lignes = ["---"] + [f'{k}: "{str(v).replace(chr(34), chr(39))}"' for k, v in meta.items()] + ["---", ""]
    return "\n".join(lignes)

def traiter(r):
    chemin, url = r["chemin"], r["url"]
    base = chemin[:-4]  # sans .pdf / .txt
    k = kind.get(base, "pdf")
    c = candidat_de(chemin)
    meta = {"candidat": c["candidat"], "parti": c["parti"], "document": os.path.basename(base),
            "source_url": url, "fichier_original": "programmes/" + chemin, "telecharge_le": r["date"]}
    dest = os.path.join(C, base + ".md")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if k in ("web", "dom"):
        txt = sans_navigation(open(os.path.join(P, base + ".txt"), encoding="utf-8").read())
        meta.update(type="page-web", pages="-", texte="DOM rendu (html2txt)")
        open(dest, "w", encoding="utf-8").write(entete(meta) + txt)
        return base, "web", 0
    pdf = os.path.join(P, chemin)
    emb = pages_pdftotext(pdf)
    ocr = pages_ocr(pdf)
    n = int(r["pages"])  # nombre de pages selon pdfinfo (journal de téléchargement)
    corps, nocr = [], 0
    for i in range(1, n + 1):
        e = (emb[i - 1] if i - 1 < len(emb) else "").strip()
        connu = " " + " ".join(normmots(e)) + " "
        extra = []
        for ligne in ocr.get(i, "").splitlines():
            m = normmots(ligne)
            # un mot est « connu » s'il figure dans le texte intégré, même à l'intérieur d'un mot
            # (fragments de césure : « tantes » dans « importantes »)
            if m and sum(w not in connu for w in m) * 2 > len(m):   # majorité de mots absents
                extra.append(ligne.strip())
        t = e
        if extra:
            nocr += 1
            t = (e + "\n" if e else "") + "[texte en image, OCR]\n" + "\n".join(extra)
        corps.append(f"[page {i}]\n{t}\n")
    methode = "pdftotext" if nocr == 0 else f"pdftotext + OCR des images sur {nocr}/{n} pages"
    meta.update(type="pdf", pages=n, texte=methode)
    open(dest, "w", encoding="utf-8").write(entete(meta) + "\n".join(corps))
    return base, methode, nocr

rows = [r for r in csv.DictReader(open(os.path.join(P, "telechargements.tsv"), encoding="utf-8"), delimiter="\t")
        if filtre in r["chemin"]]
with ThreadPoolExecutor(jobs) as ex:
    for base, methode, nocr in ex.map(traiter, rows):
        if nocr:
            print(f"{methode:28} {base}")
print(f"-- {len(rows)} documents -> corpus/")
