# Guide pour les agents

Ce dépôt documente les programmes des candidats à la présidentielle française de 2027. Tout est en français. Ce guide dit où trouver chaque information, le format des fichiers et comment répondre à partir de ces données.

## Règles pour répondre

1. **Séparer ce que dit le candidat de ce qu'on en dit.** `mesures/` et `verification/<bloc>/` (relevé) rapportent le programme. `verification/faits/`, `verification/chiffrage/` et `verification/faisabilite/` sont des analyses faites par des agents (Claude Sonnet, recherche web) : les présenter comme telles (« selon la vérification du dépôt… »), avec leurs sources.
2. **Citer.** Pour une mesure : son `id`, le document et la page (`sources[].fichier`, `sources[].page`) ; l'adresse de l'original est dans l'en-tête du fichier de `corpus/` (`source_url`). Pour une vérification : l'`url` et l'`extrait` de `sources_verification`.
3. **Dater.** Les programmes changent : la date de téléchargement de chaque document est dans `programmes/telechargements.tsv` et dans l'en-tête du corpus (`telecharge_le`). L'état général est en tête du [README](README.md).
4. **Ne pas surinterpréter les absences.** Un candidat dans `sans_mesure` d'un sujet n'a rien publié dessus, ce qui ne veut pas dire qu'il s'y oppose. Vérifier le statut de son programme (`statut_programme` : COMPLET, PARTIEL, ANCIEN, AUCUN) et la couverture des vérifications ([candidats/README.md](candidats/README.md)) avant de comparer.
5. **Ignorer les dossiers `_travail/`** : ce sont les sorties intermédiaires des agents, avec des chemins locaux. Les fichiers finaux sont à côté.

## Site

Le site https://presidentielle-2027-7vp.pages.dev présente les mêmes données en pages HTML lisibles sans JavaScript : `/t/<thème>/` (tableau questions × candidats), `/s/<thème>/<slug>/` (une question, réponses groupées, mesures, coûts, faisabilité), `/c/<dossier>/` (un candidat), `/c/<dossier>/<thème>/` (ses positions, vérifications, coûts et mesures du thème ; ancres `#<id de mesure>` et `#v-<ref>`). Liste complète : `/sitemap.xml`. Pour des calculs, préférer les fichiers du dépôt.

Sans cloner le dépôt :
- **Serveur MCP** `https://presidentielle-2027-7vp.pages.dev/mcp` (HTTP « streamable », sans état ni authentification, lecture seule). Outils : `search` (candidats, thèmes, questions), `get_question` (réponses de chaque candidat ; `details=true` pour citations, coûts, faisabilité et sources), `get_theme`, `get_candidate`, `get_candidate_theme` (`positions`, `verifications` ou `mesures`), `search_measures`, `get_measure`, `get_overview`. Les candidats et thèmes se désignent par identifiant ou par nom (« Le Pen », « retraite »).
- **API JSON** `https://presidentielle-2027-7vp.pages.dev/api/index.json`, décrite par `https://presidentielle-2027-7vp.pages.dev/api/openapi.json` : `/api/recherche?q=`, `/api/questions/<thème>/<slug>.json` (`?candidats=a,b`, `?court=1`), `/api/themes/<thème>.json`, `/api/candidats/<id>.json`, `/api/candidats/<id>/<thème>/<positions|verifications|mesures>.json`, `/api/mesures?q=&candidat=&theme=`, `/api/mesures/<id>`. CORS ouvert. Une réponse trop longue est découpée : reprendre à `pagination.suivant` avec `?debut=` (ou `offset` côté MCP).
- **`https://presidentielle-2027-7vp.pages.dev/llms.txt`** : résumé du site, des thèmes et des candidats.

## Trouver

| Question | Fichier |
|---|---|
| Liste des candidats, parti, bloc, sondage, statut, fichiers et chiffres clés | `candidats/index.json` (ou `candidats/<dossier>.md`) |
| Mesures d'un candidat | `mesures/<bloc>/<dossier>.jsonl` |
| Toutes les mesures de tous les candidats | `mesures/toutes-les-mesures.csv` |
| Position de chaque candidat sur une question précise | `comparaison/<thème>.jsonl` (un sujet par ligne) ; `comparaison/positions.csv` (une ligne par sujet et par candidat) |
| Sujets traités par une mesure | `comparaison/liens.csv` (mesure → sujet) |
| Chiffrages, financements et sources donnés par le candidat ; affirmations factuelles | `verification/<bloc>/<dossier>.chiffrages.jsonl`, `.affirmations.jsonl`, `.mesures.jsonl` (incidence budgétaire, chiffrée ou non) |
| Vérification des affirmations et chiffrages | `verification/faits/<bloc>/<dossier>.jsonl` |
| Estimation du coût des mesures non chiffrées | `verification/chiffrage/<bloc>/<dossier>.jsonl` |
| Faisabilité juridique et politique, précédents | `verification/faisabilite/<bloc>/<dossier>.jsonl` |
| Texte des programmes | `corpus/<bloc>/<dossier>/*.md` : en-tête YAML, puis texte avec des marqueurs `[page N]` |
| Bilans par candidat | `verification/bilan.csv`, `verification/faits/bilan.csv`, `verification/chiffrage/bilan.csv`, `verification/faisabilite/bilan.csv` |

Blocs : `1-extreme-gauche`, `2-gauche`, `3-centre`, `4-droite`, `5-extreme-droite`, `6-divers`. Dossier : `<nom>-<parti>`, par exemple `le-pen-rn`. Thèmes : les 25 catégories de [mesures/CONSIGNES.md](mesures/CONSIGNES.md) (`retraites`, `immigration`, `sante`…).

## Identifiants

- Mesure : `<dossier>-NNN` (`melenchon-lfi-001`).
- Affirmation relevée : `<dossier>-aNNN`.
- Chiffrage relevé : `<dossier>-cNNN`, où NNN est le rang de la ligne dans `.chiffrages.jsonl` (à partir de 1).
- Sujet de comparaison : `<thème>/<slug>` (`retraites/age-legal`).
- Dans les vérifications, `ref` désigne l'élément vérifié : une affirmation, un chiffrage, une mesure ou, pour la faisabilité, un sujet.

## Formats (une ligne JSON par élément)

**Mesure** (`mesures/`) : `id`, `candidat`, `categorie`, `categories_secondaires`, `tags`, `intitule`, `detail`, `chiffres` [{`valeur`, `unite`, `type`, `objet`}], `echeance`, `instrument`, `precision`, `numero_officiel`, `citation` (recopiée du document), `sources` [{`fichier`, `page`}], `document_statut`. Détail : [mesures/CONSIGNES.md](mesures/CONSIGNES.md).

**Sujet** (`comparaison/<thème>.jsonl`) : `id`, `theme`, `question`, `description`, `positions` [{`candidat`, `dossier`, `bloc`, `valeur` (réponse courte, la même pour les candidats d'accord), `position` (une ou deux phrases), `mesures` (ids), `autres_mesures`, `ancien` (document antérieur à 2027)}], `sans_mesure` (candidats sans mesure sur ce sujet).

**Vérification des faits** (`verification/faits/`) : `ref`, `enonce`, `verdict`, `source_candidat` (`conforme`, `deformee`, `introuvable`, `absente`), `calcul`, `realite`, `explication`, `sources_verification` [{`titre`, `editeur`, `url`, `date`, `extrait`}], `unite`. Verdicts : `exact`, `approximatif`, `trompeur`, `faux`, `sous-estime`, `surestime`, `invérifiable`, et `a-confirmer` (verdict sévère proposé par une contribution bénévole, pas encore confirmé par une seconde vérification : ne rien en conclure). Un résultat produit par un bénévole porte un champ `contribution` {`par` (compte GitHub), `date`, `modele`} ; il existe aussi dans les estimations de coût et la faisabilité. Les lignes `{"type": "incoherence" | "omission", "refs": [...], "explication": ...}` signalent les contradictions entre éléments. Détail : [verification/faits/CONSIGNES.md](verification/faits/CONSIGNES.md).

**Estimation de coût** (`verification/chiffrage/`) : `ref` (id de mesure), `intitule`, `sens` (`cout`, `perte-recette`, `economie`, `recette`), `montant_bas`, `montant_haut` (Md€ par an), `horizon`, `methode` (`estimation-officielle`, `estimation-independante`, `calcul`, `inestimable`), `calcul`, `hypotheses`, `confiance` (`haute`, `moyenne`, `faible`), `doublon_de`, `objectif_global` (objectif d'ensemble, non additionné), `operation_financiere` (pèse sur la dette, pas sur le déficit), `sources_verification`. Pour sommer : exclure `methode = inestimable`, `doublon_de` non nul, `objectif_global` et `operation_financiere` vrais. Détail : [verification/chiffrage/CONSIGNES.md](verification/chiffrage/CONSIGNES.md).

**Faisabilité** (`verification/faisabilite/`) : `ref` (sujet), `position`, `juridique` {`voie` (`aucune`, `reglement`, `loi`, `loi-organique`, `revision-constitutionnelle`, `droit-europeen`, `traite`, `sans-objet`), `verdict` (`possible`, `sous-conditions`, `bloque-en-l-etat`, `incertain`, `sans-objet`), `explication`, `sources`}, `politique` {`accords`, `verdict` (`majorite-suffit`, `autres-acteurs`, `opposition-declaree`, `sans-objet`), `explication`, `sources`}, `precedents` [{`pays`, `periode`, `mesure`, `resultat`, `sources`}], `precedents_bilan`. Détail : [verification/faisabilite/CONSIGNES.md](verification/faisabilite/CONSIGNES.md).

## Exemples

```bash
# Les candidats, du plus haut au plus bas dans les sondages
jq -r '.candidats[] | [.nom, .sondage_pct, .statut_programme, .dossier] | @tsv' candidats/index.json

# Qui propose quoi sur l'âge de départ à la retraite
jq -r 'select(.id=="retraites/age-legal") | .positions[] | "\(.candidat) : \(.valeur)"' comparaison/retraites.jsonl

# Les affirmations jugées fausses ou trompeuses d'un candidat, avec la réalité
jq -r 'select(.verdict=="faux" or .verdict=="trompeur") | "\(.verdict) | \(.enonce) | \(.realite)"' verification/faits/2-gauche/glucksmann-place-publique-ps.jsonl

# Ce que creusent au déficit les mesures non chiffrées (fourchette, Md€/an)
jq -s '[.[] | select(.methode!="inestimable" and .doublon_de==null and (.objectif_global|not) and (.operation_financiere|not) and (.sens=="cout" or .sens=="perte-recette"))] | [(map(.montant_bas)|add), (map(.montant_haut)|add)]' verification/chiffrage/4-droite/lisnard-nouvelle-energie.jsonl

# Les positions bloquées en droit, et ce qui les bloque
jq -r 'select(.juridique.verdict=="bloque-en-l-etat") | "\(.position)\n  \(.juridique.explication)"' verification/faisabilite/4-droite/lisnard-nouvelle-energie.jsonl
```
