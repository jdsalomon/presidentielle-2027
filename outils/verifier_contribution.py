"""Contrôle automatique d'une pull request de contribution (.github/workflows/contribution.yml).

Ce script tourne depuis une copie du dépôt principal : le code qui contrôle n'est jamais celui de la pull request.
Il examine la copie de la pull request (--pr) :
1. les fichiers ajoutés ou modifiés appartiennent tous à une seule unité, verification/<étape>/_travail/<candidat>/<thème>/ ;
   rien n'est supprimé ni renommé ;
2. une contribution porte sur une unité qui n'était pas finie, et provenance.json nomme l'auteur de la pull request ;
   une seconde vérification n'ajoute que confirmation/ et confirmation.json, à une unité contribuée par une autre personne ;
3. le validateur de l'étape passe, sur les fichiers de l'unité copiés dans la copie du dépôt principal ;
4. faits : chaque extrait cité est cherché dans sa page. Échec si les extraits absents sont trop nombreux pour un travail
   honnête : moins d'une chance sur mille d'en avoir autant au taux habituel du projet (extraits.csv), loi binomiale.
Le résumé va dans $GITHUB_STEP_SUMMARY (sinon à l'écran).

Usage : python3 -I outils/verifier_contribution.py --pr <dossier de la pull request> --base-sha <sha> --auteur <login>
"""
import argparse, collections, csv, glob, json, math, os, re, shutil, subprocess, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "outils"))
UNITE = re.compile(r"^verification/(faits|chiffrage|faisabilite)/_travail/([^/]+)/([^/]+)/(.+)$")
VALIDATEUR = {"faits": "valider_faits.py", "chiffrage": "valider_chiffrage.py", "faisabilite": "valider_faisabilite.py"}
SEUIL = 1e-3   # probabilité sous laquelle le nombre d'extraits absents n'est plus compatible avec un travail honnête

def lire_json(chemin):
    try:
        return json.load(open(chemin, encoding="utf-8"))
    except (OSError, ValueError):
        return None

def queue_binomiale(k, n, p):
    """P(X >= k) pour X ~ B(n, p)."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pr", required=True)
    ap.add_argument("--base-sha", required=True)
    ap.add_argument("--auteur", required=True)
    a = ap.parse_args()
    erreurs, notes = [], []
    # depuis le point de départ de la branche : ce qui a changé ensuite sur le dépôt principal n'est pas compté
    lignes = subprocess.run(["git", "-C", a.pr, "diff", "--name-status", "--no-renames", f"{a.base_sha}...HEAD"],
                            capture_output=True, text=True, check=True).stdout.splitlines()
    unites, chemins = set(), []
    for l in lignes:
        etat, chemin = l.split("\t", 1)
        if etat == "D":
            erreurs.append(f"fichier supprimé : {chemin}")
            continue
        m = UNITE.match(chemin)
        if m and "/journaux/" not in chemin:
            unites.add(m.groups()[:3]); chemins.append(chemin)
        else:
            erreurs.append(f"hors d'une unité : {chemin}")
    if len(unites) != 1:
        erreurs.append(f"une contribution porte sur une seule unité ; ici : {sorted('/'.join(u) for u in unites) or 'aucune'}")
    if erreurs:
        return fin(erreurs, notes)
    etape, d, t = next(iter(unites))
    rel = f"verification/{etape}/_travail/{d}/{t}"
    dans_unite = [c[len(rel) + 1:] for c in chemins if c.startswith(rel + "/")]
    confirmation = all(c == "confirmation.json" or c.startswith("confirmation/") for c in dans_unite)
    base_unite, pr_unite = os.path.join(R, rel), os.path.join(a.pr, rel)
    notes.append(f"Unité : **{etape}**, `{d}/{t}` ({'seconde vérification' if confirmation else 'contribution'}), par @{a.auteur}.")

    # qui, et sur quoi
    if confirmation:
        p = lire_json(os.path.join(base_unite, "provenance.json"))
        c = lire_json(os.path.join(pr_unite, "confirmation.json"))
        if etape != "faits" or not os.path.exists(os.path.join(base_unite, "FINI")) or not p:
            erreurs.append("une seconde vérification porte sur une unité de faits finie et contribuée")
        elif p.get("contributeur") == a.auteur:
            erreurs.append("la seconde vérification doit venir d'une autre personne que la contribution")
        if not c or c.get("contributeur") != a.auteur:
            erreurs.append("confirmation.json doit nommer l'auteur de la pull request")
        dossier_valide = os.path.join(rel, "confirmation")
    else:
        p = lire_json(os.path.join(pr_unite, "provenance.json"))
        if os.path.exists(os.path.join(base_unite, "FINI")):
            erreurs.append("cette unité est déjà finie sur le dépôt principal")
        if not os.path.exists(os.path.join(pr_unite, "FINI")):
            erreurs.append("l'unité n'est pas finie (fichier FINI absent)")
        if not p or p.get("contributeur") != a.auteur:
            erreurs.append("provenance.json doit nommer l'auteur de la pull request")
        elif p.get("etape") != etape or p.get("unite") != f"{d}/{t}":
            erreurs.append("provenance.json ne décrit pas cette unité")
        else:
            notes.append(f"Payée par : {p.get('payer')} ; modèle : {p.get('modele')} ; environ {p.get('cout_prix_liste_usd')} $ au prix de l'API.")
        dossier_valide = rel
    if erreurs:
        return fin(erreurs, notes)

    # les fichiers de la pull request dans la copie du dépôt principal, puis le validateur de l'étape
    for c in chemins:
        os.makedirs(os.path.dirname(os.path.join(R, c)), exist_ok=True)
        shutil.copyfile(os.path.join(a.pr, c), os.path.join(R, c))
    v = subprocess.run([sys.executable, "-I", os.path.join(R, "outils", VALIDATEUR[etape]), dossier_valide],
                       capture_output=True, text=True, cwd=R)
    notes.append("Validateur : " + (v.stdout.strip().splitlines() or ["(rien)"])[0])
    if v.returncode != 0:
        erreurs += [x.strip() for x in v.stdout.splitlines() if "ERREUR" in x][:20] or ["le validateur échoue"]

    # faits : verdicts et extraits des sources
    if etape == "faits" and not erreurs:
        import controler_extraits as ce
        L = [json.loads(x) for f in sorted(glob.glob(os.path.join(R, dossier_valide, "[fr][0-9]*.jsonl")))
             for x in open(f, encoding="utf-8") if x.strip()]
        n = collections.Counter(x["verdict"] for x in L if x.get("verdict"))
        notes.append("Verdicts : " + ", ".join(f"{k} {v}" for k, v in n.most_common()))
        os.makedirs(ce.PAGES, exist_ok=True)
        st = collections.Counter()
        for x in L:
            for s in x.get("sources_verification") or []:
                if str(s.get("url", "")).startswith("http"):
                    st[ce.statut(s.get("extrait", ""), ce.recuperer(s["url"]))] += 1
        notes.append("Extraits des sources : " + ", ".join(f"{k} {v}" for k, v in st.most_common()))
        hist = collections.Counter(x["statut"] for x in csv.DictReader(open(os.path.join(ce.T, "extraits.csv"), encoding="utf-8")))
        cles = ("retrouve", "approchant", "chiffres-retrouves", "absent")
        taux = hist["absent"] / max(1, sum(hist[k] for k in cles))
        controlables = sum(st[k] for k in cles)
        if controlables:
            pr_ = queue_binomiale(st["absent"], controlables, taux)
            notes.append(f"{st['absent']} extraits absents sur {controlables} contrôlables (taux habituel du projet : {100 * taux:.1f} %) ; "
                         f"probabilité d'en avoir autant par hasard : {pr_:.2g}.")
            if pr_ < SEUIL:
                erreurs.append("trop d'extraits cités introuvables dans leur page pour un travail honnête : à revoir")
    return fin(erreurs, notes)

def fin(erreurs, notes):
    texte = "## Contrôle de la contribution\n\n" + "\n".join(f"- {x}" for x in notes) + "\n\n" + (
        "**Échec :**\n\n" + "\n".join(f"- {x}" for x in erreurs) if erreurs else "**Tout est en ordre.** La fusion reste la décision d'un mainteneur.") + "\n"
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(texte)
    print(texte)
    return 1 if erreurs else 0

if __name__ == "__main__":
    sys.exit(main())
