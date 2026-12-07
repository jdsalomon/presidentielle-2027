"""Lancement d'agents `claude -p`, partagé par les scripts qui en ont besoin.

- par défaut, les agents tournent sur l'abonnement Claude de la personne connectée à Claude Code : ANTHROPIC_API_KEY est
  retirée de leur environnement, et tout s'arrête si un agent utilise malgré tout une clé API ;
- P27_PAYER=cle-api (choix explicite, voir outils/contribuer.py --payer) : les agents utilisent ANTHROPIC_API_KEY, facturée
  à son titulaire, et tout s'arrête si elle manque ;
- le shell des agents revient à la racine du projet après chaque commande ;
- au plus `jobs` agents en même temps ; pause commune quand la limite d'usage est atteinte ;
- journal de chaque agent, journal général et consommation (prix public de l'API, pour information).
"""
import datetime, json, os, re, subprocess, threading, time

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAYER = os.environ.get("P27_PAYER", "abonnement")
if PAYER not in ("abonnement", "cle-api"):
    raise SystemExit(f"P27_PAYER : abonnement ou cle-api, pas « {PAYER} »")
ATTENTE_LIMITE = 20 * 60
DUREE_MAX = 2 * 3600

class Agents:
    def __init__(self, travail, nom_log, jobs=6, modele="sonnet"):
        self.travail, self.modele = travail, modele
        self.fichier_log = os.path.join(travail, nom_log)
        self.places = threading.Semaphore(jobs)
        self.verrou = threading.Lock()
        self.reprise_apres = 0.0
        os.makedirs(os.path.join(travail, "journaux"), exist_ok=True)

    def log(self, msg):
        ligne = f"{datetime.datetime.now():%H:%M:%S} {msg}"
        with self.verrou:
            print(ligne, flush=True)
            with open(self.fichier_log, "a", encoding="utf-8") as f:
                f.write(ligne + "\n")

    def lancer(self, args_claude, prompt, journal):
        """Lance claude -p, enregistre le flux dans `journal`, renvoie l'événement final."""
        env = dict(os.environ)
        if PAYER == "cle-api":
            if not env.get("ANTHROPIC_API_KEY"):
                print("ARRÊT : P27_PAYER=cle-api, mais ANTHROPIC_API_KEY n'est pas définie", flush=True)
                os._exit(3)
        else:
            env.pop("ANTHROPIC_API_KEY", None)   # ne suffit pas seul : voir --setting-sources plus bas
        env["CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR"] = "1"
        while time.time() < self.reprise_apres:
            time.sleep(30)
        with self.places:
            with open(journal, "w", encoding="utf-8") as j:
                try:
                    subprocess.run(["claude", "-p", "--safe-mode", "--strict-mcp-config", "--setting-sources", "project,local", "--model", self.modele] + args_claude,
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
            if isinstance(ev, dict) and ev.get("type") == "system" and "apiKeySource" in ev:
                # garde-fou : l'agent doit payer comme prévu (voir --setting-sources ci-dessus)
                source = ev.get("apiKeySource") or "none"
                if source != ("ANTHROPIC_API_KEY" if PAYER == "cle-api" else "none"):
                    print(f"ARRÊT : un agent a payé par « {source} » au lieu de « {PAYER} »", flush=True)
                    os._exit(3)
            if isinstance(ev, dict) and ev.get("type") == "result":
                fin = ev
        return fin or {"is_error": True, "result": open(journal, encoding="utf-8").read()[-500:]}

    def limite(self, fin):
        return bool(fin.get("is_error") and re.search(r"limit|rate|429|overloaded", str(fin.get("result", "")), re.I))

    def pause(self, unite):
        self.log(f"limite d'usage ({unite}) : pause de {ATTENTE_LIMITE // 60} min")
        self.reprise_apres = max(self.reprise_apres, time.time() + ATTENTE_LIMITE)

    def conso(self, unite, fin, statut):
        u = fin.get("usage") or {}
        champs = [f"{datetime.datetime.now():%Y-%m-%d %H:%M}", unite,
                  str(round((fin.get("duration_ms") or 0) / 60000, 1)), str(fin.get("num_turns", "")),
                  str(u.get("input_tokens", "")), str(u.get("cache_read_input_tokens", "")),
                  str(u.get("cache_creation_input_tokens", "")), str(u.get("output_tokens", "")),
                  str(round(fin.get("total_cost_usd") or 0, 2)), statut]
        chemin = os.path.join(self.travail, "consommation.tsv")
        with self.verrou:
            neuf = not os.path.exists(chemin)
            with open(chemin, "a", encoding="utf-8") as f:
                if neuf:
                    f.write("date\tunite\tminutes\ttours\tentree\tcache_lu\tcache_ecrit\tsortie\tprix_liste_usd\tstatut\n")
                f.write("\t".join(champs) + "\n")
