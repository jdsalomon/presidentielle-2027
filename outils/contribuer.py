"""Contribuer avec ses propres jetons : prendre la prochaine unité libre, la faire tourner, proposer le résultat.

Une unité, c'est un candidat x un thème pour une étape :
  faits        les affirmations et chiffres du programme sont-ils exacts (outils/verifier_faits.py) ;
  chiffrage    combien coûtent les mesures que le programme ne chiffre pas (outils/chiffrer_manques.py) ;
  faisabilite  que faudrait-il changer en droit, qui doit dire oui, qu'ont donné les précédents (outils/verifier_faisabilite.py).
Les agents sont ceux du projet, avec les mêmes consignes ; seul change celui qui paie.

Déroulé :
1. choisit l'unité libre la plus prioritaire (ni finie, ni prise par une pull request ouverte) ;
2. la réserve : branche contribution/<étape>/<candidat>/<thème> et pull request en brouillon sur le dépôt principal ;
3. fait tourner l'agent, sur votre abonnement Claude (par défaut) ou votre clé d'API (--payer cle-api) ;
4. écrit provenance.json (qui, quand, quel modèle, coût au prix de l'API), enregistre les seuls fichiers de l'unité,
   pousse la branche et passe la pull request en « prête » : les contrôles automatiques tournent alors sur GitHub.

Seconde vérification (--confirmer) : une autre personne refait les verdicts sévères d'une unité contribuée et un
échantillon des autres. Tant qu'elle manque ou diverge, ces verdicts sont publiés « à confirmer ».

Usage :
  python3 -I outils/contribuer.py --lister            les prochaines unités libres et leur coût habituel
  python3 -I outils/contribuer.py                     prend et traite la plus prioritaire (seconde vérification d'abord)
  python3 -I outils/contribuer.py --etape faisabilite --unite le-pen-rn/sante
  python3 -I outils/contribuer.py --confirmer         seconde vérification la plus prioritaire
Options : --payer abonnement|cle-api ; --nombre N (unités à la suite) ; --sans-pr (en local seulement, rien sur GitHub) ;
--dans-action (GitHub Actions d'un fork : pousse la branche, sans pull request, voir .github/workflows/contribuer.yml).
Prérequis : Claude Code (`claude`), connecté à un abonnement ou avec ANTHROPIC_API_KEY ; GitHub CLI (`gh auth login`) ;
une copie faite par `gh repo fork jdsalomon/presidentielle-2027 --clone`. Mode d'emploi : CONTRIBUTING.md.
"""
import argparse, csv, datetime, glob, json, os, random, re, subprocess, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPOT = "jdsalomon/presidentielle-2027"
ETAPES = ["faits", "chiffrage", "faisabilite"]
DOSSIER = {"faits": "verification/faits/_travail", "chiffrage": "verification/chiffrage/_travail",
           "faisabilite": "verification/faisabilite/_travail"}

def sh(*cmd, ok=True):
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=R)
    if ok and p.returncode != 0:
        raise SystemExit(f"échec : {' '.join(cmd)}\n{p.stderr.strip() or p.stdout.strip()}")
    return p.stdout.strip()

def maintenant():
    return datetime.datetime.now(datetime.timezone.utc).astimezone().isoformat(timespec="seconds")

# ------------------------------------------------ files d'attente
def modules():
    """Importés après le choix du payeur (agents.py le lit au chargement)."""
    if os.path.join(R, "outils") not in sys.path:
        sys.path.insert(0, os.path.join(R, "outils"))
    import verifier_faits as vf, chiffrer_manques as cm, verifier_faisabilite as fz
    return vf, cm, fz

def fini(etape, u):
    return os.path.exists(os.path.join(R, DOSSIER[etape], u["dossier"], u["theme"], "FINI"))

def file_etape(etape):
    vf, cm, fz = modules()
    if etape == "faits":
        return vf.file_priorite()
    if etape == "chiffrage":
        return [u for u in vf.file_priorite() if u["theme"] != "budget"]
    return fz.file_faisabilite()

def a_faire(etape, u):
    vf, cm, fz = modules()
    if fini(etape, u):
        return False
    if etape == "faits":
        return bool(vf.elements(u)["a_verifier"])
    if etape == "chiffrage":
        return bool(cm.a_chiffrer(u)[0] or cm.a_examiner(u))
    return bool(fz.positions(u))

def prises():
    """Branches des pull requests ouvertes sur le dépôt principal : les unités qu'elles traitent sont réservées."""
    try:
        L = json.loads(sh("gh", "pr", "list", "--repo", DEPOT, "--state", "open", "--limit", "500", "--json", "headRefName"))
    except SystemExit as e:
        print(f"Impossible de lire les pull requests ouvertes ({e}) : la réservation n'est pas vérifiée.")
        return set()
    return {x["headRefName"] for x in L}

def branche(etape, u, confirmation=False):
    return f"{'confirmation' if confirmation else 'contribution'}/{etape}/{u['dossier']}/{u['theme']}"

def libres(etape, deja, n):
    out = []
    for u in sorted(file_etape(etape), key=lambda u: -float(u["priorite"])):
        if branche(etape, u) in deja or not a_faire(etape, u):
            continue
        out.append(u)
        if len(out) >= n:
            break
    return out

def lire_json(chemin):
    return json.load(open(chemin, encoding="utf-8")) if os.path.exists(chemin) else None

def verdicts(d):
    """Verdicts d'une unité de faits (les révisions r*.jsonl remplacent les lignes f*.jsonl)."""
    vf, _, _ = modules()
    revues = {v["ref"]: v for v in vf.lignes_unite(d, "r") if v.get("ref")}
    return {v["ref"]: revues.get(v["ref"], v)["verdict"] for v in vf.lignes_unite(d, "f")
            if v.get("ref") and v.get("type") not in ("incoherence", "omission")}

def a_confirmer(moi, deja):
    """Unités de faits contribuées (hors mainteneurs), avec au moins un verdict sévère, sans seconde vérification d'une autre personne."""
    vf, _, _ = modules()
    out = []
    for u in sorted(file_etape("faits"), key=lambda u: -float(u["priorite"])):
        d = os.path.join(R, DOSSIER["faits"], u["dossier"], u["theme"])
        p = lire_json(os.path.join(d, "provenance.json"))
        if not p or p.get("contributeur") in vf.MAINTENEURS or p.get("contributeur") == moi or not fini("faits", u):
            continue
        c = lire_json(os.path.join(d, "confirmation.json"))
        if (c and c.get("contributeur") != p.get("contributeur")) or branche("faits", u, True) in deja:
            continue
        if any(vf.CLASSE.get(v) == "severe" for v in verdicts(d).values()):
            out.append(u)
    return out

# ------------------------------------------------ coût habituel (historique du projet)
def cout_habituel(etape):
    chemin = os.path.join(R, os.path.dirname(DOSSIER[etape]), "_travail", "consommation.tsv")
    if not os.path.exists(chemin):
        return None
    par = {}
    for x in csv.DictReader(open(chemin, encoding="utf-8"), delimiter="\t"):
        try:
            par[x["unite"]] = par.get(x["unite"], 0.0) + float(x["prix_liste_usd"] or 0)
        except (KeyError, ValueError):
            continue
    V = sorted(v for k, v in par.items() if "/" in k and v > 0)
    return V[len(V) // 2] if V else None

# ------------------------------------------------ faire tourner une unité
def journaux_recents(etape, u, depuis):
    motif = os.path.join(R, DOSSIER[etape], "journaux", f"{u['dossier']}-{u['theme']}*")
    return [j for j in glob.glob(motif) if os.path.getmtime(j) >= depuis]

def modele_utilise(journaux):
    for j in journaux:
        for l in open(j, encoding="utf-8"):
            try:
                ev = json.loads(l)
            except ValueError:
                continue
            if isinstance(ev, dict) and ev.get("type") == "system" and ev.get("model"):
                return ev.get("model"), ev.get("claude_code_version")
    return None, None

def cout_depuis(etape, u, debut):
    chemin = os.path.join(R, os.path.dirname(DOSSIER[etape]), "_travail", "consommation.tsv")
    total = 0.0
    if os.path.exists(chemin):
        for x in csv.DictReader(open(chemin, encoding="utf-8"), delimiter="\t"):
            if x.get("unite", "").startswith(u["unite"]) and x.get("date", "") >= debut.strftime("%Y-%m-%d %H:%M"):
                try:
                    total += float(x["prix_liste_usd"] or 0)
                except ValueError:
                    pass
    return round(total, 2)

def lancer(etape, u, modele, confirmation_refs=None):
    """Fait tourner l'unité ; renvoie True si elle est finie et valide."""
    vf, cm, fz = modules()
    from agents import Agents
    ag = Agents(os.path.join(R, DOSSIER[etape]), "contribuer.log", 1, modele)
    if confirmation_refs is not None:
        rel = f"{DOSSIER['faits']}/{u['dossier']}/{u['theme']}/confirmation"
        return vf.faire_unite(ag, u, travail_rel=rel, refs=confirmation_refs)
    if etape == "faits":
        return vf.faire_unite(ag, u)   # le dédoublonnage des incohérences, commun au candidat, reste aux mainteneurs
    if etape == "chiffrage":
        cm.partiels(ag, u)
        return cm.faire_unite(ag, u)
    return fz.faire_unite(ag, u)

# ------------------------------------------------ git et GitHub
# Les pull requests sont modifiées par l'API de GitHub (gh api), pas par « gh pr edit / ready / close » : dans les
# versions de gh d'avant 2025, ces commandes interrogent les « Projects (classic) », supprimés, et échouent.
def pr_numero(url):
    return url.rstrip("/").rsplit("/", 1)[1]

def pr_corps(url, corps):
    sh("gh", "api", "-X", "PATCH", f"repos/{DEPOT}/pulls/{pr_numero(url)}", "-f", f"body={corps}", "--silent")

def pr_prete(url):
    """Sort la pull request du brouillon (seulement possible en GraphQL)."""
    noeud = sh("gh", "api", f"repos/{DEPOT}/pulls/{pr_numero(url)}", "--jq", ".node_id")
    sh("gh", "api", "graphql", "-f", "query=mutation($id: ID!) { markPullRequestReadyForReview(input: {pullRequestId: $id}) "
       "{ pullRequest { isDraft } } }", "-f", f"id={noeud}", "--silent")

def pr_fermer(url, commentaire):
    sh("gh", "api", f"repos/{DEPOT}/issues/{pr_numero(url)}/comments", "-f", f"body={commentaire}", "--silent", ok=False)
    sh("gh", "api", "-X", "PATCH", f"repos/{DEPOT}/pulls/{pr_numero(url)}", "-f", "state=closed", "--silent", ok=False)

def remotes():
    """(dépôt principal, copie où pousser) : noms des remotes git."""
    R_ = {}
    for l in sh("git", "remote", "-v").splitlines():
        nom, url = l.split()[:2]
        m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(\.git)?$", url)
        if m:
            R_[nom] = m.group(1)
    principal = next((n for n, d in R_.items() if d.lower() == DEPOT.lower() and n == "upstream"), None) or \
        next((n for n, d in R_.items() if d.lower() == DEPOT.lower()), None)
    if not principal:
        sh("git", "remote", "add", "upstream", f"https://github.com/{DEPOT}.git")
        principal, R_["upstream"] = "upstream", DEPOT
    copie = "origin" if "origin" in R_ else principal
    return principal, copie, R_.get(copie, DEPOT).split("/")[0]

def fichiers_unite(etape, u):
    return [f"{DOSSIER[etape]}/{u['dossier']}/{u['theme']}"]

def restaurer_hors_unite():
    """Les fichiers suivis que les agents modifient hors de l'unité (consommation.tsv) reviennent à leur état :
    le coût est noté dans provenance.json, et deux contributions ne se marchent pas dessus."""
    for f in sh("git", "diff", "--name-only").splitlines():
        if f.endswith("consommation.tsv"):
            sh("git", "checkout", "--", f)

def resume_unite(etape, u, confirmation=False):
    d = os.path.join(R, DOSSIER[etape], u["dossier"], u["theme"])
    if etape == "faits" and confirmation:
        c = lire_json(os.path.join(d, "confirmation.json")) or {}
        acc = sum(1 for r, ok in (c.get("accords") or {}).items() if ok)
        return f"Seconde vérification de {len(c.get('verdicts', {}))} verdicts : {acc} concordent."
    if etape == "faits":
        from collections import Counter
        n = Counter(verdicts(d).values())
        return "Verdicts : " + (", ".join(f"{k} {v}" for k, v in n.most_common()) or "aucun")
    n = sum(1 for f in glob.glob(os.path.join(d, "[ep][0-9]*.jsonl")) for l in open(f, encoding="utf-8") if l.strip())
    return f"{n} ligne(s) produites."

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--etape", choices=["auto"] + ETAPES, default="auto")
    ap.add_argument("--unite", help="candidat/thème, par exemple le-pen-rn/sante")
    ap.add_argument("--confirmer", action="store_true", help="seconde vérification d'une unité de faits contribuée")
    ap.add_argument("--payer", choices=["abonnement", "cle-api"], default="abonnement")
    ap.add_argument("--modele", default="sonnet")
    ap.add_argument("--nombre", type=int, default=1)
    ap.add_argument("--lister", action="store_true")
    ap.add_argument("--sans-pr", action="store_true", help="tout en local, rien sur GitHub")
    ap.add_argument("--dans-action", action="store_true", help="GitHub Actions d'un fork : pousse la branche sans ouvrir de pull request")
    a = ap.parse_args()
    os.environ["P27_PAYER"] = a.payer
    if a.confirmer and a.etape not in ("auto", "faits"):
        ap.error("--confirmer concerne l'étape faits")
    github = not a.sans_pr
    moi = os.environ.get("GITHUB_ACTOR") if a.dans_action else None
    if not moi:
        moi = sh("gh", "api", "user", "--jq", ".login", ok=False) or os.environ.get("USER", "inconnu")
    deja = prises() if github or a.lister else set()

    if a.lister:
        conf = a_confirmer(moi, deja)
        if conf:
            print(f"Secondes vérifications en attente ({len(conf)}) : " + ", ".join(u["unite"] for u in conf[:10]))
        for e in ETAPES:
            c = cout_habituel(e)
            L = libres(e, deja, 8)
            habituel = f"environ {c:.2f} $ au prix de l'API" if c else "inconnu"
            print(f"\n{e} : coût habituel d'une unité {habituel}")
            for u in L:
                print(f"  {u['unite']}  ({u['candidat']}, priorité {float(u['priorite']):.0f})")
        return

    if github and not a.dans_action and sh("git", "status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("Des modifications ne sont pas enregistrées (git status) : enregistrez-les ou mettez-les de côté d'abord.")
    if github:
        principal, copie, proprietaire = remotes()
        sh("git", "fetch", "-q", principal, "main")
        depart = sh("git", "rev-parse", "--abbrev-ref", "HEAD")

    ok = True
    try:   # en cas d'arrêt, on revient quand même sur la branche de départ
        for _ in range(a.nombre):
            if github:
                sh("git", "switch", "-q", "--detach", f"{principal}/main")   # l'état à jour du dépôt principal décide de ce qui reste
            depart_commit = sh("git", "rev-parse", "HEAD")
            # choix de l'unité
            confirmation = a.confirmer
            if a.unite:
                etape = "faits" if confirmation else (a.etape if a.etape != "auto" else "faits")
                u = next((x for x in file_etape(etape) if x["unite"] == a.unite), None)
                if not u:
                    raise SystemExit(f"Unité inconnue pour {etape} : {a.unite}")
            else:
                conf = a_confirmer(moi, deja) if a.etape in ("auto", "faits") else []
                if confirmation or (a.etape == "auto" and conf):
                    if not conf:
                        raise SystemExit("Aucune seconde vérification en attente.")
                    etape, u, confirmation = "faits", conf[0], True
                else:
                    choix = [(float(x["priorite"]), -ETAPES.index(e), e, x) for e in (ETAPES if a.etape == "auto" else [a.etape])
                             for x in libres(e, deja, 1)]
                    if not choix:
                        raise SystemExit("Plus rien à faire pour cette étape : merci !")
                    _, _, etape, u = max(choix, key=lambda c: c[:2])
            nom_branche = branche(etape, u, confirmation)
            print(f"{'Seconde vérification' if confirmation else 'Unité'} : {etape} {u['unite']} ({u['candidat']}), payée par : {a.payer}")
            c = cout_habituel(etape)
            if c:
                print(f"Coût habituel : environ {c:.2f} $ au prix de l'API (sur un abonnement, il compte dans ses limites d'usage).")

            # réservation
            pr = None
            if github:
                sh("git", "switch", "-q", "-C", nom_branche)
                if not a.dans_action:
                    sh("git", "commit", "-q", "--allow-empty", "-m", f"Je prends {etape} {u['unite']}")
                    sh("git", "push", "-q", "-u", copie, nom_branche)
                    tete = nom_branche if copie == principal else f"{proprietaire}:{nom_branche}"
                    corps = (f"{'Seconde vérification' if confirmation else 'Contribution'} en cours : **{etape}**, {u['candidat']}, "
                             f"thème `{u['theme']}`, avec `outils/contribuer.py`. Payée par : {a.payer}.\n\n"
                             "Cette pull request réserve l'unité ; elle passera en « prête » à la fin du travail.")
                    pr = sh("gh", "pr", "create", "--repo", DEPOT, "--draft", "--head", tete, "--base", "main",
                            "--title", f"{'Confirmation' if confirmation else 'Contribution'} : {etape}, {u['unite']}", "--body", corps)
                    print(f"Réservée : {pr}")

            # travail
            debut = datetime.datetime.now()
            d = os.path.join(R, DOSSIER[etape], u["dossier"], u["theme"])
            refs = None
            if confirmation:
                V = verdicts(d)
                vf, _, _ = modules()
                severes = sorted(r for r, v in V.items() if vf.CLASSE.get(v) == "severe")
                autres = sorted(r for r in V if r not in severes)
                random.shuffle(autres)
                refs = set(severes + autres[:max(1, len(severes))])   # autant de verdicts non sévères, tirés au hasard, en témoin
            ok = lancer(etape, u, a.modele, refs)
            journaux = journaux_recents(etape, u, debut.timestamp())
            modele, version = modele_utilise(journaux)
            cout = cout_depuis(etape, u, debut)
            if github:
                restaurer_hors_unite()
            if confirmation and ok:
                V2 = verdicts(os.path.join(d, "confirmation"))
                vf, _, _ = modules()
                json.dump({"contributeur": moi, "payer": a.payer, "modele": modele, "claude_code": version, "date": maintenant(),
                           "cout_prix_liste_usd": cout, "refs": sorted(refs), "verdicts": V2,
                           "accords": {r: vf.CLASSE.get(V2.get(r)) == vf.CLASSE.get(V.get(r)) for r in sorted(refs)}},
                          open(os.path.join(d, "confirmation.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            elif ok:
                json.dump({"etape": etape, "unite": u["unite"], "contributeur": moi, "payer": a.payer, "modele": modele,
                           "claude_code": version, "debut": debut.astimezone().isoformat(timespec="seconds"), "fin": maintenant(),
                           "depot_commit": depart_commit, "cout_prix_liste_usd": cout},
                          open(os.path.join(d, "provenance.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            resume = resume_unite(etape, u, confirmation) if ok else "Échec : l'agent n'a pas fini l'unité (voir le journal local)."
            print(f"{'Fini' if ok else 'ÉCHEC'} : {etape} {u['unite']}, environ {cout:.2f} $ au prix de l'API. {resume}")

            # proposition
            if github:
                if ok:
                    sh("git", "add", "--", *fichiers_unite(etape, u))
                    sh("git", "commit", "-q", "-m", f"{'Confirmation' if confirmation else 'Contribution'} : {etape}, {u['unite']}\n\n{resume}")
                    sh("git", "push", "-q", "-u", copie, nom_branche)
                    if pr:
                        pr_corps(pr,
                           f"{'Seconde vérification' if confirmation else 'Contribution'} : **{etape}**, {u['candidat']}, thème `{u['theme']}`.\n\n"
                           f"{resume}\n\nPayée par : {a.payer} ; modèle : {modele or 'inconnu'} ; environ {cout:.2f} $ au prix de l'API.\n\n"
                           "Les contrôles automatiques (format, citations, extraits des sources) tournent sur cette pull request.")
                        pr_prete(pr)
                        print(f"Proposée : {pr}")
                    elif a.dans_action:
                        lien = f"https://github.com/{DEPOT}/compare/main...{proprietaire}:{nom_branche}?expand=1"
                        print(f"Branche poussée. Ouvrir la pull request : {lien}")
                        if os.environ.get("GITHUB_STEP_SUMMARY"):
                            open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(
                                f"## {etape} : {u['unite']}\n\n{resume}\n\nEnviron {cout:.2f} $ au prix de l'API.\n\n"
                                f"**[Ouvrir la pull request]({lien})**\n")
                else:
                    sh("git", "checkout", "--", ".", ok=False)
                    if pr:
                        pr_fermer(pr, "Échec de l'agent : l'unité est libérée.")
                        sh("git", "push", "-q", copie, "--delete", nom_branche, ok=False)
                deja.add(nom_branche)
            if not ok:
                break
            a.unite = None
    finally:
        if github and not a.dans_action:
            sh("git", "switch", "-q", depart, ok=False)
    if not ok:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
