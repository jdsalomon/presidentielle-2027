# Présidentielle 2027 : les programmes au crible

Les programmes de tous les candidats à l'élection présidentielle française de 2027, découpés en mesures, comparés question par question, puis examinés : ce qu'ils affirment est-il vrai, combien coûte ce qu'ils ne chiffrent pas, est-ce faisable en droit et en politique, qui l'a déjà fait ailleurs et avec quel résultat.

**Site : https://presidentielle-2027-7vp.pages.dev** (recherche, tableaux de comparaison par thème, une page par question et par candidat).

**Avec une IA** : le site est aussi un serveur MCP, `https://presidentielle-2027-7vp.pages.dev/mcp` (sans clé). Ajouté à Claude (Paramètres, Connecteurs) ou à ChatGPT (connecteurs, mode développeur), il permet de poser ses questions à l'assistant, qui répond avec ces données et leurs liens. On peut aussi [poser une question sur le site](https://presidentielle-2027-7vp.pages.dev/assistant/) avec sa propre clé d'API Anthropic, ou interroger l'[API JSON](https://presidentielle-2027-7vp.pages.dev/api/index.json) ([OpenAPI](https://presidentielle-2027-7vp.pages.dev/api/openapi.json), [llms.txt](https://presidentielle-2027-7vp.pages.dev/llms.txt)).

Le dépôt sert de référence à toute personne ou tout agent qui veut se renseigner. Chaque élément renvoie au document du candidat (fichier et page) et, pour les vérifications, aux sources consultées (adresse et extrait recopié).

**État au 4 décembre 2026** : 41 personnes suivies, dont 36 ont publié quelque chose.

| Étape | Couverture |
|---|---|
| Mesures extraites des programmes | 9 812 mesures, 36 candidats |
| Comparaison | 1 069 questions, 9 826 positions de candidats, 25 thèmes |
| Faits vérifiés (affirmations, chiffres, budgets) | 4 561 éléments, 33 candidats, dont 10 entièrement |
| Mesures non chiffrées par le candidat, estimées | 1 386 estimations, 18 candidats |
| Faisabilité juridique et politique, précédents | 2 599 positions, 7 candidats, dont les 6 en tête des sondages entièrement |

L'ordre de priorité suit les sondages et les sujets qui comptent le plus pour les Français : les candidats en tête sont vérifiés en premier et le plus complètement. Couverture candidat par candidat : [candidats/README.md](candidats/README.md).

## Par où commencer

| Je veux… | Aller à |
|---|---|
| Tout ce qu'on a sur un candidat | [candidats/](candidats/README.md) : une fiche par candidat, avec les liens vers chaque étape |
| Ce que propose un candidat | `mesures/<bloc>/<candidat>.md` (lisible) ou `.jsonl` (données) |
| Comparer les candidats sur une question (« Quel âge de départ à la retraite ? ») | [comparaison/README.md](comparaison/README.md), puis `comparaison/<thème>.md` |
| Savoir si ce qu'il affirme est vrai | `verification/faits/<bloc>/<candidat>.md` ; bilan : [verification/faits/README.md](verification/faits/README.md) |
| Ce qu'il chiffre lui-même, ses sources | `verification/<bloc>/<candidat>.md` |
| Combien coûte ce qu'il ne chiffre pas | `verification/chiffrage/<bloc>/<candidat>.md` ; bilan : [verification/chiffrage/README.md](verification/chiffrage/README.md) |
| Si c'est faisable, et ce qu'ont donné les précédents à l'étranger | `verification/faisabilite/<bloc>/<candidat>.md` |
| Lire le programme lui-même | `corpus/<bloc>/<candidat>/` (texte, avec marqueurs de page et adresse de l'original) |
| Toutes les données d'un coup | [mesures/toutes-les-mesures.csv](mesures/toutes-les-mesures.csv), [comparaison/positions.csv](comparaison/positions.csv), [candidats/index.json](candidats/index.json) |
| Interroger le dépôt avec un agent | [AGENTS.md](AGENTS.md) ; sans cloner : le serveur MCP `https://presidentielle-2027-7vp.pages.dev/mcp` ou l'API `https://presidentielle-2027-7vp.pages.dev/api/` |
| Publier un GPT personnalisé qui lit ces données | [docs/GPT.md](docs/GPT.md) |
| Régénérer et publier le site (pages, API, serveur MCP) | automatique à chaque mise à jour de `main` (`.github/workflows/publier.yml`) ; à la main : `python3 -I outils/publier_site.py --base https://presidentielle-2027-7vp.pages.dev`, puis `npx wrangler pages deploy site --project-name presidentielle-2027` |
| Faire avancer les vérifications avec mes jetons Claude | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Comprendre comment c'est fait | [docs/METHODE.md](docs/METHODE.md) et les `CONSIGNES.md` de chaque étape |

Les blocs (`1-extreme-gauche`, `2-gauche`, `3-centre`, `4-droite`, `5-extreme-droite`, `6-divers`) suivent le classement de franceinfo. Le nom de dossier d'un candidat est `<nom>-<parti>`, par exemple `glucksmann-place-publique-ps`.

## Comment lire les résultats

- **Tout est produit par des agents** (Claude Sonnet, avec recherche web), selon des consignes écrites identiques pour tous les candidats. Les extraits de sources sont contrôlés automatiquement dans les pages (✓ retrouvé, ≈ reformulé avec tous ses chiffres, ✗ absent, ? page illisible), et chaque verdict indique son niveau de preuve (officielle, institut, presse). Ce n'est pas un travail de journaliste relu ligne à ligne : contrôler la source avant de reprendre un élément.
- **Un programme incomplet paraît moins disant.** Beaucoup de candidats n'ont publié qu'une partie de leur programme (statut COMPLET, PARTIEL, ANCIEN ou AUCUN dans chaque fiche). « Sans mesure » sur une question veut dire que le candidat n'a rien publié dessus, pas qu'il s'y oppose.
- **Le nombre de mesures dépend du découpage** : une proposition qui regroupe plusieurs actions donne plusieurs lignes. Mieux vaut comparer le contenu que les totaux.
- **Les estimations de coût sont des fourchettes**, souvent de confiance faible, avec leur méthode et leurs sources. Elles s'ajoutent au budget annoncé par le candidat seulement si les horizons coïncident (voir chaque ligne).
- **La faisabilité ne juge pas le fond** : elle dit quel texte il faudrait changer, qui doit dire oui et ce qui s'est passé ailleurs.
- **Les données ont une date.** Les programmes évoluent : chaque document porte sa date de téléchargement (`programmes/telechargements.tsv`), et les anciennes versions sont gardées dans `programmes/<candidat>/_versions/`.

## Contribuer

Le projet avance au rythme des agents qui tournent. Vous pouvez donner des jetons sans rien nous confier : `python3 -I outils/contribuer.py` prend la prochaine unité utile (un candidat x un thème), la fait tourner sur votre abonnement Claude ou votre clé d'API, et propose le résultat en pull request. On peut aussi le faire depuis GitHub Actions dans un fork, sans rien installer. Chaque contribution est contrôlée automatiquement puis relue ; un verdict « faux » ou « trompeur » attend la seconde vérification d'une autre personne avant d'être publié. Mode d'emploi : [CONTRIBUTING.md](CONTRIBUTING.md).

## Signaler une erreur

Ouvrir une [issue](https://github.com/jdsalomon/presidentielle-2027/issues) avec l'identifiant de l'élément (par exemple `lisnard-nouvelle-energie-a007` ou le sujet `retraites/age-legal`) et la source qui le contredit.

## Licence

- **Analyses et données produites** (`mesures/`, `comparaison/`, `verification/`, `candidats/`, `docs/`, et le site public) : [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Réutilisation libre, en citant la source.
- **Code** (`outils/`) : licence MIT, sauf la bibliothèque d'Anthropic copiée dans `outils/gabarit_site/vendor/` (Apache 2.0).
- **Textes des programmes** (`programmes/`, `corpus/`) : ils appartiennent à leurs auteurs. Le dépôt n'en garde que le texte extrait, pour l'analyse et la citation ; il ne les place pas sous licence ouverte. Les originaux (PDF, pages web) se retéléchargent avec `outils/telecharger.sh`.

Détail : [LICENSE.md](LICENSE.md).

## Citer

> Présidentielle 2027 : les programmes au crible, https://github.com/jdsalomon/presidentielle-2027 (état au 4 décembre 2026).
