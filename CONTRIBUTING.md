# Contribuer avec vos jetons

Le projet avance quand des agents tournent : chaque vérification coûte des jetons (tokens) Claude. Vous pouvez en donner sans rien nous confier, ni argent ni clé. Vous faites tourner, chez vous ou dans votre copie GitHub, les mêmes agents avec les mêmes consignes, et vous proposez le résultat par une pull request. Il est contrôlé automatiquement, puis relu avant d'être publié.

**Nous ne demandons jamais votre clé d'API.** Ne la collez nulle part : ni dans une issue, ni dans une pull request, ni dans un fichier du dépôt.

## Ce que vous faites tourner

Le travail est découpé en unités : un candidat x un thème, pour l'une de ces étapes.

| Étape | Ce que fait l'agent | Consignes |
|---|---|---|
| `faits` | vérifie les affirmations, chiffres et budgets du programme, avec des sources | [verification/faits/CONSIGNES.md](verification/faits/CONSIGNES.md) |
| `chiffrage` | estime le coût des mesures que le candidat ne chiffre pas | [verification/chiffrage/CONSIGNES.md](verification/chiffrage/CONSIGNES.md) |
| `faisabilite` | dit ce qu'il faudrait changer en droit, qui doit dire oui, ce qu'ont donné les précédents | [verification/faisabilite/CONSIGNES.md](verification/faisabilite/CONSIGNES.md) |

Les unités passent dans l'ordre de priorité du projet (poids du candidat dans les sondages x importance du thème). Le script prend la plus utile qui reste et que personne n'a déjà prise ; il commence par les secondes vérifications en attente (voir plus bas).

Pour voir ce qui reste et le coût habituel d'une unité :

```bash
python3 -I outils/contribuer.py --lister
```

Le coût est donné au prix public de l'API. Sur un abonnement Claude, la même unité ne coûte rien de plus : elle compte dans vos limites d'usage.

## Première façon : sur votre ordinateur, avec Claude Code

Il faut Python 3.11 ou plus, [Claude Code](https://claude.com/claude-code) connecté à votre compte, [GitHub CLI](https://cli.github.com) connecté (`gh auth login`) et `pdftotext` (paquet poppler).

```bash
gh repo fork jdsalomon/presidentielle-2027 --clone
cd presidentielle-2027
python3 -I outils/contribuer.py                  # une unité, sur votre abonnement Claude
python3 -I outils/contribuer.py --nombre 3       # trois à la suite
python3 -I outils/contribuer.py --payer cle-api  # avec votre clé ANTHROPIC_API_KEY plutôt que l'abonnement
```

Le script :

1. réserve l'unité en ouvrant une pull request en brouillon (personne d'autre ne la prendra) ;
2. fait tourner l'agent : quelques minutes pour une unité de faits ou de chiffrage, un quart d'heure au plus pour la faisabilité ;
3. écrit `provenance.json` : votre compte GitHub, la date, le modèle et le coût ;
4. pousse le résultat et passe la pull request en « prête ».

Si l'agent échoue, la pull request est fermée et l'unité redevient libre.

Par défaut, les agents tournent sur votre abonnement : le script s'arrête si un agent part sur une clé d'API. Avec `--payer cle-api`, c'est l'inverse : votre clé est utilisée et facturée sur votre compte Anthropic. Une limite de dépense sur cette clé est une bonne précaution.

Options : `--etape faits|chiffrage|faisabilite`, `--unite le-pen-rn/sante` (une unité précise), `--confirmer` (une seconde vérification), `--sans-pr` (tout en local, rien sur GitHub).

## Seconde façon : dans GitHub, avec votre clé d'API

Rien à installer. L'agent tourne dans GitHub Actions, sur votre copie du dépôt.

1. Faites un fork du dépôt (bouton « Fork »).
2. Dans votre fork : Settings, Secrets and variables, Actions, « New repository secret ». Nom : `ANTHROPIC_API_KEY`, valeur : votre clé. Elle n'est visible que de vous et de GitHub.
3. Onglet Actions : autorisez les workflows, puis ouvrez « Contribuer avec ma clé d'API » et cliquez « Run workflow ».
4. À la fin, le résumé de l'exécution donne un lien « Ouvrir la pull request » : cliquez, puis validez.

Avant chaque contribution, cliquez « Sync fork » sur la page de votre fork pour partir de la dernière version.

## Ce qui est contrôlé

Sur chaque pull request, un contrôle automatique vérifie :

- qu'elle ne touche qu'une seule unité, sans rien supprimer ;
- que l'unité n'était pas déjà faite, et que `provenance.json` nomme bien l'auteur de la pull request ;
- le format, avec le validateur de l'étape. Par exemple, un verdict « faux » ou « trompeur » doit s'appuyer sur une source officielle ou un institut d'évaluation, pas sur la presse seule ;
- que les extraits de sources cités se retrouvent dans les pages. Un extrait absent arrive parfois (page modifiée depuis, reformulation). Le contrôle échoue s'il y en a beaucoup plus que d'habitude dans le projet : moins d'une chance sur mille d'en avoir autant par hasard.

Ensuite, une personne qui maintient le projet relit et fusionne. Le site se met à jour tout seul après la fusion.

## Les verdicts sévères attendent une seconde vérification

Un verdict « faux » ou « trompeur » met en cause un candidat. Venu d'une contribution, il est publié « à confirmer », sans son explication, jusqu'à ce qu'une autre personne refasse la vérification et arrive à la même conclusion. La seconde vérification refait tous les verdicts sévères de l'unité et, en témoin, autant d'autres verdicts tirés au hasard. Si elle diverge, le verdict reste « à confirmer » et un mainteneur tranche.

Pour en faire une : `python3 -I outils/contribuer.py --confirmer`, ou la case « confirmer » dans GitHub Actions. On ne peut pas confirmer sa propre contribution.

Les estimations de coût et les analyses de faisabilité sont publiées après relecture, avec le nom de la personne qui les a lancées.

## Règles

- **Ne modifiez pas à la main ce que produit l'agent.** Si un résultat vous semble faux, ouvrez une [issue](https://github.com/jdsalomon/presidentielle-2027/issues) avec la source qui le contredit.
- **Neutralité.** Les agents appliquent les mêmes consignes à tous les candidats ; ne choisissez pas vos unités pour viser un candidat. Laisser le script choisir est le plus simple.
- **Liens d'intérêts.** Si vous êtes membre, salarié ou bénévole d'un parti ou d'une équipe de campagne, dites-le dans la pull request.
- **Votre nom est public.** Votre compte GitHub, la date et le modèle utilisé apparaissent à côté de vos résultats sur le site et dans les données.
- **Licence.** Vos contributions sont publiées sous la licence du projet ([LICENSE.md](LICENSE.md)) : CC BY 4.0 pour les données, MIT pour le code.

## Autres contributions

Une erreur, une source manquante, un document de candidat qui manque ou qui a changé : ouvrez une [issue](https://github.com/jdsalomon/presidentielle-2027/issues). Pour le code, une pull request ordinaire suffit.
