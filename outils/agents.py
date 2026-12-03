"""Lancement d'agents `claude -p` sur l'abonnement, partagé par les scripts qui en ont besoin.

- ANTHROPIC_API_KEY est retirée de l'environnement des agents (sinon l'API serait facturée) ;
- le shell des agents revient à la racine du projet après chaque commande ;
- au plus `jobs` agents en même temps ; pause commune quand la limite d'usage est atteinte ;
- journal de chaque agent, journal général et consommation (prix public de l'API, pour information).
"""
import datetime, json, os, re, subprocess, threading, time

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
            if isinstance(ev, dict) and ev.get("type") == "system" and ev.get("apiKeySource") not in (None, "none"):
                # garde-fou : un agent qui ne tourne pas sur l'abonnement arrête tout (voir --setting-sources ci-dessus)
                print(f"ARRÊT : un agent a utilisé une clé API ({ev.get('apiKeySource')}) au lieu de l'abonnement", flush=True)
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
