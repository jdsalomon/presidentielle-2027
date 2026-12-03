"""Rend les fichiers mesures/<bloc>/<candidat>.jsonl lisibles :
- mesures/<bloc>/<candidat>.md : fiche par candidat, mesures groupées par catégorie, avec chiffres et sources ;
- mesures/toutes-les-mesures.csv : une ligne par mesure, tous candidats (pour la comparaison à venir).

Usage : python3 -I outils/rendre_mesures.py
"""
import csv, glob, json, os, re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(R, "mesures")
consignes = open(os.path.join(M, "CONSIGNES.md"), encoding="utf-8").read()
section = consignes.split("## Catégories", 1)[1].split("\n## ", 1)[0]
ORDRE = re.findall(r"^\| `([a-z-]+)` \| (.+?) \|$", section, flags=re.M)

def source_txt(s):
    f = s["fichier"].removeprefix("corpus/")
    return f"{f}" + (f", p. {s['page']}" if s.get("page") is not None else "")

lignes_csv = []
for chemin in sorted(glob.glob(os.path.join(M, "*", "*.jsonl"))):
    mesures = [json.loads(l) for l in open(chemin, encoding="utf-8") if l.strip()]
    if not mesures:
        continue
    candidat = mesures[0]["candidat"]
    rel = os.path.relpath(chemin, M)
    out = [f"# {candidat} : mesures", "",
           f"{len(mesures)} mesures extraites de `corpus/{rel[:-6]}/`. Fichier source : `{os.path.basename(chemin)}`.", ""]
    for slug, desc in ORDRE:
        groupe = [m for m in mesures if m["categorie"] == slug]
        if not groupe:
            continue
        out += [f"## {slug} ({len(groupe)})", ""]
        for m in groupe:
            num = f"{m['numero_officiel']} · " if m.get("numero_officiel") else ""
            out.append(f"- **{num}{m['intitule']}**" + (" *(document ancien)*" if m["document_statut"] == "ancien" else ""))
            if m.get("detail"):
                out.append(f"  {m['detail']}")
            if m["chiffres"]:
                out.append("  Chiffres : " + " ; ".join(f"{c['valeur']} {c.get('unite', '')}".strip() + f" ({c['type']})" for c in m["chiffres"]))
            if m.get("echeance"):
                out.append(f"  Échéance : {m['echeance']}")
            extra = [c for c in m["categories_secondaires"]]
            out.append(f"  `{m['id']}` · " + ", ".join(m["tags"]) + (f" · aussi : {', '.join(extra)}" if extra else "")
                       + " · source : " + " ; ".join(source_txt(s) for s in m["sources"]))
        out.append("")
    open(chemin[:-6] + ".md", "w", encoding="utf-8").write("\n".join(out))
    bloc = rel.split(os.sep)[0]
    for m in mesures:
        lignes_csv.append({
            "id": m["id"], "bloc": bloc, "candidat": m["candidat"], "categorie": m["categorie"],
            "categories_secondaires": "|".join(m["categories_secondaires"]), "tags": "|".join(m["tags"]),
            "intitule": m["intitule"], "chiffres": " ; ".join(f"{c['valeur']} {c.get('unite', '')}".strip() for c in m["chiffres"]),
            "echeance": m.get("echeance") or "", "instrument": m.get("instrument") or "", "precision": m["precision"],
            "numero_officiel": m.get("numero_officiel") or "", "document_statut": m["document_statut"],
            "sources": " ; ".join(source_txt(s) for s in m["sources"])})
    print(f"{len(mesures):5} mesures  {rel[:-6]}.md")

if lignes_csv:
    with open(os.path.join(M, "toutes-les-mesures.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes_csv[0].keys()))
        w.writeheader(); w.writerows(lignes_csv)
    print(f"-- {len(lignes_csv)} mesures -> mesures/toutes-les-mesures.csv")
