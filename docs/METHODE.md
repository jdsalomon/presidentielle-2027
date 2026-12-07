# Méthode : comment le dépôt est fabriqué

Ce document décrit la chaîne de fabrication, étape par étape, et comment la relancer. Pour consulter les résultats, partir du [README](../README.md).

Archive des programmes publiés par les candidats, base de travail pour l'analyse.

État au **19 novembre 2026** (liste franceinfo du 17/11 : 38 déclarés, plus Bertrand et de Villepin, non déclarés formellement).

## Statut des programmes (41 personnes, au 24/11/2026)

Mise à jour du 24/11/2026 : Villepin, déclaré le 20/11, a publié « Réussir à nouveau » (258 propositions) et passe de PARTIEL à COMPLET ; Cazeneuve (La Convention) est ajouté ; Attal (+58 mesures en ligne), Philippe (thèmes logement et handicap) et Collovati ont enrichi leurs pages ; Ruffin s'est retiré le 21/11 (son analyse est gardée, il passe en dernière priorité).

| Statut | Nb | Qui |
|---|---|---|
| **COMPLET** | 8 | Mélenchon (LFI), Tondelier (Écologistes), Becht (sans étiquette), Branco (Les Ruches), Egger (Solution démocratique), Tinland, Rohou (MEI, limite), de Villepin |
| **PARTIEL** | 23 | Attal, Philippe, Retailleau, Glucksmann, Roussel, Ruffin (retiré), Zemmour, Lisnard, Dupont-Aignan, Philippot, Arthaud, Kazib, Labib, Mikolajczak, Batho, Bouamrane, Cazeneuve, Legendre, Collovati, Lalanne, Chevé, Mathieu, Mlekuz |
| **ANCIEN** (rien pour 2027, documents antérieurs archivés) | 4 | Le Pen (RN), Asselineau (UPR), Markovic (Parti animaliste), Lassalle |
| **AUCUN** | 6 | Bertrand, Platret, Polony, Riner, Durif, Billetdoux |

Le détail candidat par candidat est dans [candidats.csv](../candidats.csv) : bloc, parti, déclaration, statut, résumé, dossier.

Définitions :
- **COMPLET** : un programme présidentiel 2027 qui couvre la plupart des domaines.
- **PARTIEL** : livrets thématiques, premier volume, plateforme de parti, tracts, ou programme ancien en cours d'actualisation.
- **ANCIEN** : rien de publié pour 2027 ; seuls des documents antérieurs (2022, 2024) existent.
- **AUCUN** : seulement des déclarations, des interviews ou des vidéos.

## Récupérés à la main (19/11/2026)

1. **Tondelier, « Pour une prospérité écologique »** (208 p., juillet 2026) : le site est protégé par Cloudflare, le PDF a donc été téléchargé dans un navigateur.
   Le fichier `sommaire-programme-consultation` n'est que le sommaire de la plateforme de consultation (propositions des militants, déc. 2025), **pas** le programme final.
2. **Philippe, livret « Croire en nous » vol. 1** (40 p.) : obtenu via le formulaire du site. C'est un PDF d'images ; le `.txt` vient d'un OCR.
3. **Asselineau, programme 2022** : PDF scanné ; le `.txt` vient d'un OCR.

L'OCR passe par `outils/ocr.swift` (framework Vision de macOS, en français). `telecharger.sh` l'utilise automatiquement quand un PDF ne contient pas de texte.

## Organisation

```
programmes/
  1-extreme-gauche/  2-gauche/  3-centre/  4-droite/  5-extreme-droite/  6-divers/
    <nom>-<parti>/          un dossier par candidat ayant publié quelque chose
      AAAA-MM-<titre>.pdf   document officiel (ou capture PDF d'une page web)
      <titre>.txt           texte extrait, prêt pour l'analyse
      <titre>.html          DOM rendu (pour les pages web)
      livrets/ chapitres/ mesures/ ...   sous-documents
  telechargements.tsv       journal : date, chemin, URL source, pages, taille, sha256
corpus/                     même arborescence ; un .md par document, lisible par les agents :
                            en-tête (candidat, URL, fichier original, méthode) + texte avec marqueurs [page N]
mesures/
  CONSIGNES.md              format, catégories (liste fermée) et règles d'extraction
  <bloc>/<candidat>.jsonl   une mesure par ligne : catégories, tags, chiffres, citation, sources (fichier + page)
  <bloc>/<candidat>.md      la même chose en fiche lisible, groupée par catégorie
  toutes-les-mesures.csv    toutes les mesures de tous les candidats, une ligne chacune
  _travail/                 travail des agents : parties (p1/01.jsonl...), doublons.json, journaux, consommation.tsv
  _essais/opus/             première extraction de Philippe, faite par Opus (gardée pour comparaison)
comparaison/
  README.md                 sommaire des thèmes et de leurs sujets
  <thème>.md                par sujet (une question précise), la position de chaque candidat et les id de ses mesures
  <thème>.jsonl             la même chose pour les agents : un sujet par ligne, avec ses positions
  positions.csv             une ligne par sujet et par candidat
  liens.csv                 une ligne par mesure et par sujet : relie chaque mesure aux sujets qu'elle traite
  _travail/<thème>/         réponses des agents (sujets.json, positions-<k>.json), journaux, consommation.tsv
verification/
  CONSIGNES.md              ce qu'on relève : affirmations factuelles, chiffrages, financements et sources cités
  README.md, bilan.csv      tableau par candidat : mesures chiffrées, chiffrage d'ensemble, affirmations sourcées
  <bloc>/<candidat>.md      fiche : affirmations (sourcées ou non), chiffrages relevés, mesures non chiffrées, avec liens
  <bloc>/<candidat>.affirmations.jsonl / .chiffrages.jsonl / .mesures.jsonl   les données (une ligne par élément)
  priorites/                sondages.csv, enjeux.csv (Ifop), poids.md, file.csv : ordre de priorité des vérifications
  faits/                    confrontation à la réalité : README.md (bilan), <bloc>/<candidat>.md, CONSIGNES.md
  chiffrage/                ce que les programmes ne chiffrent pas : estimations sourcées et budget complété par candidat
candidats/                  une fiche par candidat, tableau d'ensemble (README.md) et index.json pour les agents (outils/fiches.py)
site/                       site public généré par outils/publier_site.py (non suivi par git)
outils/
  manifest.tsv              liste de tout ce qui est téléchargé (dossier, nom, type, URL)
  telecharger.sh            télécharge ce qui manque dans le manifeste
  html2txt.py               texte d'une page web (garde les accordéons repliés)
  ocr.swift, bin/ocr        OCR français via le framework Vision de macOS
  construire_corpus.py      programmes/ -> corpus/
  valider_mesures.py        vérifie un .jsonl (format, catégories, pages, citation retrouvée dans le corpus)
  rendre_mesures.py         .jsonl -> fiches .md + toutes-les-mesures.csv
  extraire.py               lance les agents d'extraction (claude -p, Sonnet, sur l'abonnement)
  comparer.py               relie les mesures à des sujets et résume la position de chaque candidat (mêmes agents)
  verifier.py               relève chiffrages, sources et affirmations ; signale ce qui n'est ni chiffré ni sourcé
  valider_verification.py   vérifie ces relevés (format, mesures existantes, citation retrouvée dans le corpus)
  prioriser.py              file de priorité : poids du candidat (sondages) x poids du thème (enjeux des Français)
  verifier_faits.py         confronte chaque élément à la réalité (agents avec recherche web), dans l'ordre de la file
  valider_faits.py, controler_extraits.py   format des vérifications ; extraits des sources retrouvés dans les pages
  agents.py                 lancement des agents claude -p sur l'abonnement (partagé)
  sources.py                niveau de preuve d'une source (officielle, institut, presse) d'après son URL
  chiffrer_manques.py       chiffre avec des sources les mesures non chiffrées ; budget complété par candidat
  valider_chiffrage.py      vérifie ces estimations (montants, méthode, sources officielles ou d'institut)
  publier_site.py           génère le site public (site/) : une page par thème, question, candidat et candidat x thème, plus l'index de recherche
  gabarit_site/             feuille de style et script du site (recherche, choix des candidats comparés)
  fiches.py                 fiches par candidat, tableau d'ensemble et index.json (candidats/), sans agent
  contribuer.py             contributions bénévoles : prend une unité libre, la fait tourner, la propose en pull request
  verifier_contribution.py  contrôle automatique d'une pull request de contribution (.github/workflows/controle-contribution.yml)
  mainteneurs.txt           comptes GitHub dont le travail est publié sans seconde vérification
```

Texte du corpus : pdftotext en ordre de lecture (qui suit les colonnes), auquel s'ajoutent, sous `[texte en image, OCR]`, les lignes OCR dont la majorité des mots manquent au texte intégré (infographies, pages scannées). Une page sans texte intégré est donc entièrement en OCR.

Les blocs suivent le classement de franceinfo. De Villepin, absent de cette liste, est classé dans `6-divers`.
Un nom de fichier contenant `REFERENCE-pas-2027` désigne un document antérieur, gardé pour comparaison.

## Mettre à jour

Ajouter une ligne dans `outils/manifest.tsv`, puis lancer `outils/telecharger.sh`. Seul ce qui manque est téléchargé.
Pour une page modifiée, déplacer d'abord l'ancienne version dans `programmes/<dossier>/_versions/<date>/` (hors du journal, donc hors du corpus), puis relancer le téléchargement et `outils/construire_corpus.py <filtre>`.
Pour intégrer les nouveaux documents d'un candidat déjà analysé sans changer les id existants, dans l'ordre :
`extraire.py <candidat> --ajout <date>`, `verifier.py <candidat> --ajout <date>`, `comparer.py --maj`, `prioriser.py`, puis
`verifier_faits.py --unites …` (une unité finie est rouverte pour ses seuls éléments nouveaux), `chiffrer_manques.py --candidats …`.
Les types de ligne :
- `pdf` : fichier PDF direct.
- `web` : page rendue par Chrome headless, enregistrée en capture PDF + HTML + texte.
- `dom` : comme `web` mais sans capture, pour les pages de détail (une mesure par page).

## Extraire les mesures

`python3 -I outils/extraire.py [candidat ...] [--jobs 6]` : sans argument, traite tous les candidats qui n'ont pas encore de `mesures/<bloc>/<candidat>.jsonl`.
- Le corpus de chaque candidat est découpé en parties d'au plus 45 000 mots ; un agent Claude Sonnet (`claude -p`) par partie suit `mesures/CONSIGNES.md` et valide son travail.
- Un dernier agent repère les doublons entre parties ; le script les fusionne (sources réunies), renumérote et valide le fichier final, puis régénère les fiches.
- Les agents tournent sur l'abonnement Claude : ils sont lancés avec `--setting-sources project,local`, car `~/.claude/settings.json` définit `ANTHROPIC_API_KEY` dans `env` et Claude Code l'applique lui-même (retirer la variable de l'environnement ne suffit pas). Un garde-fou arrête tout si un agent démarre avec une clé (`apiKeySource` autre que `none`). Du 19 au 24/11, avant ce correctif, les agents ont tourné sur cette clé API (environ 529 $ au prix public), pas sur l'abonnement. Ils ne peuvent écrire que dans leur dossier de `mesures/_travail/` et ne lancent que le validateur.
- Reprise : relancer la même commande. Quand la limite d'usage est atteinte, le script attend et reprend.
- Pour refaire un candidat, supprimer son `.jsonl` final et son dossier `mesures/_travail/<bloc>/<candidat>/`.

État au 19/11/2026 : **9 372 mesures pour 35 candidats**, toutes validées (0 erreur), extraites par Sonnet en 1 h 20 avec 6 agents en parallèle. Toutes les mesures, y compris celles de Philippe, viennent de la même chaîne Sonnet ; la première version Opus de Philippe est gardée dans `_essais/opus/`.
Le nombre de mesures dépend aussi du découpage : une proposition qui regroupe plusieurs actions donne plusieurs lignes. Pour comparer les candidats, mieux vaut raisonner par catégorie et par contenu que par nombre brut.

## Comparer les candidats

`python3 -I outils/comparer.py [thème ...] [--jobs 6]` : sans argument, traite tous les thèmes qui n'ont pas encore de `comparaison/<thème>.jsonl`. Un thème = une catégorie de `mesures/CONSIGNES.md`.
- **Sujets** : un agent lit toutes les mesures du thème (catégorie principale ou secondaire), le découpe en sujets, c'est-à-dire en questions précises et neutres (« Quel âge de départ à la retraite ? »), et range chaque mesure dans son ou ses sujets. Une mesure dont le thème n'est que secondaire peut être écartée si elle n'apporte rien à la comparaison.
- **Positions** : pour chaque sujet et chaque candidat qui a des mesures dessus, un agent écrit une valeur courte, la même pour les candidats qui donnent la même réponse de fond (« 60 ans »), puis une ou deux phrases fidèles aux mesures, avec leurs id. Un candidat sans mesure sur un sujet est noté « sans mesure », ce qui ne veut pas dire qu'il s'y oppose.
- Le script vérifie chaque réponse : toutes les mesures rangées, une position par candidat concerné, uniquement des mesures existantes. En cas d'erreur, l'agent recommence avec la liste des erreurs. Mêmes règles d'abonnement et de reprise que pour l'extraction. Pour refaire un thème, supprimer `comparaison/_travail/<thème>/` et `comparaison/<thème>.*`.
- `--rendre` refait seulement les `.md`, les `.csv` et le sommaire.

Les valeurs courtes servent à regrouper les candidats (ligne « En bref ») ; c'est un repère approximatif, le détail est dans la phrase et dans les mesures citées.

État au 20/11/2026 : **1 053 sujets et 9 105 positions** sur 25 thèmes ; les 9 372 mesures sont toutes reliées à au moins un sujet. Fait par Sonnet en 47 min (94 appels, 44 $ au prix public de l'API, facturés sur la clé API, voir plus haut). Après relecture, 26 valeurs synonymes ont été fusionnées, en 13 groupes. Les valeurs voisines qui restent séparées diffèrent sur le fond (« 1 600 € net » et « 1 700 € net »).

## Vérifier ce qui étaye les programmes

`python3 -I outils/verifier.py [candidat ...] [--jobs 6]` : sans argument, traite tous les candidats qui n'ont pas encore de `verification/<bloc>/<candidat>.mesures.jsonl`.
- Un agent par partie du corpus relit les documents avec la liste des mesures du candidat et relève, selon `verification/CONSIGNES.md` :
  - les **affirmations factuelles** : constats, prévisions de ses propres mesures, chiffrage d'ensemble du programme ;
  - les **chiffrages** des mesures (coût, économie, recette), leurs **financements** et les **sources citées**.
  Chaque élément a une citation retrouvée dans le corpus et un lien vers le document original (page du PDF).
- Un agent estime l'**incidence budgétaire** de chaque mesure d'après sa nature : dépense, baisse ou hausse de recettes, économie, ou sans incidence. Seules les mesures à incidence budgétaire peuvent être signalées « non chiffrées ».
- Drapeaux :
  - mesure « non chiffrée » ou « non sourcée » ;
  - affirmation « chiffrée sans source » ou « sans chiffre ni source ».
  Pour chaque programme : publie-t-il un chiffrage d'ensemble ?
- On relève ce que le candidat fournit, sans juger si c'est vrai. Vérifier les chiffres eux-mêmes (INSEE, Cour des comptes…) serait une étape suivante.

## Confronter les programmes à la réalité

1. `python3 -I outils/prioriser.py` : chaque unité (un candidat x un thème, ou son budget d'ensemble) reçoit une priorité, qui est le produit de :
   - la moyenne de ses intentions de vote (`verification/priorites/sondages.csv`, france-vote.fr) ;
   - la part de Français citant le thème parmi les 3 enjeux à régler en urgence (`enjeux.csv`, Ifop du 9-12 novembre 2026).
2. `python3 -I outils/verifier_faits.py --part 75` vérifie les unités dans l'ordre jusqu'à 75 % de la priorité totale. Pour chaque élément (affirmation, chiffrage, budget), un agent avec recherche web établit, selon `verification/faits/CONSIGNES.md` :
   - si la source citée dit bien cela ;
   - si le calcul tient ;
   - ce que disent les données officielles ;
   - les incohérences et omissions du candidat.
3. Contrôles :
   - format validé ;
   - extraits des sources retrouvés automatiquement dans les pages (`controler_extraits.py`). Une page refusée (codes HTTP 401, 403, 407, 429), un site en panne (5xx) ou une page de blocage des robots comptent comme « page illisible », pas comme « extrait absent » ; une page introuvable (404) compte comme absente. Correction du 7/12/2026 : 52 pages de blocage Cloudflare et des pages compressées mal décodées comptaient à tort comme absentes ; après retéléchargement, 269 extraits absents sur 6 284 au lieu de 354 ;
   - niveau de preuve de chaque verdict : officielle, institut ou presse.
4. Pour couvrir davantage, relancer avec `--part 90` ou `--part 100`. Ce qui est fait n'est pas refait.

État au 20/11/2026 : 90 unités (75 % de la priorité), 1 242 éléments vérifiés, 54 $ au prix public de l'API (facturés sur la clé API, voir « Extraire les mesures »), environ 50 minutes.

## Chiffrer ce que les programmes ne chiffrent pas

`python3 -I outils/chiffrer_manques.py [--part 75] [--candidats le-pen-rn ...]` traite, dans l'ordre de la file de priorité, les mesures à incidence budgétaire que le candidat ne chiffre pas. Règles (`verification/chiffrage/CONSIGNES.md`) :
- **Ordre des méthodes** : d'abord une estimation officielle, puis une estimation indépendante, sinon un calcul fait à partir de données officielles.
- **Fourchette** en Md€ par an, avec la méthode, les hypothèses et les sources ; **effet net** de ce que la mesure remplace ; une dépense ponctuelle est lissée sur sa durée.
- **Mesures chiffrées en partie** : un agent relit les mesures que le candidat chiffre (une à une ou dans une enveloppe) et repère celles dont le chiffrage ne couvre qu'une partie (par exemple l'abrogation de la réforme de 2023 chiffrée, mais pas le retour à 60 ans promis). Seule la partie non couverte est estimée (`partiels.json` par unité).
- **Ce qu'on ne compte pas** :
  - ce que le candidat chiffre déjà (pas de double compte) ;
  - les objectifs d'ensemble ;
  - les dépenses des entreprises publiques hors budget ;
  - les opérations financières (achat de titres, prêts) : elles creusent la dette, pas le déficit, et sont montrées à part.
- `--revoir` relit une fois les unités déjà finies et fait refaire les lignes qui enfreignent ces règles.

Le rendu met côte à côte, pour chaque candidat, le budget annoncé et ce qui manque : ce qui creuse le déficit, ce qui le réduit.

## Faisabilité juridique et politique, précédents à l'étranger

`python3 -I outils/verifier_faisabilite.py [--part 75] [--unites cand/theme ...]` examine, dans l'ordre de la file de priorité, chaque position d'un candidat sur un sujet de la comparaison (`verification/faisabilite/CONSIGNES.md`) :
- **droit** : le texte à adopter (décret, loi, loi organique, révision constitutionnelle, droit européen, traité) et ce qui bloque, avec la décision précise (Conseil constitutionnel, CJUE, CEDH) ; verdict possible, sous conditions, bloqué en l'état, incertain ;
- **politique** : qui doit dire oui (Assemblée, Sénat, Congrès, référendum, Conseil de l'UE, partenaires sociaux…) et leurs positions datées ; verdict une majorité suffit, il faut d'autres acteurs, opposition déclarée ;
- **précédents** : jusqu'à trois pays (ou la France par le passé), quand, et le résultat mesuré d'après une évaluation officielle ou une étude publiée.

Les précédents trouvés pour un sujet sont proposés aux autres candidats sur le même sujet. La file part de celle des faits, complétée des couples candidat x thème qui ont des positions dans la comparaison sans élément à vérifier (même calcul de priorité) : toutes les positions de la comparaison sont donc couvertes. Rendu : `verification/faisabilite/<bloc>/<candidat>.md`, `README.md`, `bilan.csv`.

## Site public

`python3 -I outils/publier_site.py` régénère tout le site dans `site/` à partir des fichiers du dépôt, sans agent (quelques secondes). Chaque thème, question, candidat et couple candidat x thème a sa page, lisible sans JavaScript ; le script ajoute la recherche (index `site/data/recherche.json`) et le choix des candidats comparés. Aucune ressource tierce : polices du système, ni cookie ni mesure d'audience. Déploiement sur Cloudflare Pages : `npx wrangler pages deploy site --project-name presidentielle-2027`, lancé hors du dépôt (wrangler écrit ses fichiers de travail dans le dossier courant).

Le générateur écrit aussi :
- `site/api/` : les données en JSON (une question, un thème, un candidat, un candidat x thème en trois sections), `openapi.json`, et deux index pour la recherche côté serveur (`index-recherche.json`, `mesures-liste.json`) ;
- `site/_worker.js` (copie de `outils/gabarit_site/_worker.js`) : la seule partie dynamique, appelée pour `/mcp` et `/api/*` d'après `_routes.json`. Elle sert le serveur MCP (HTTP « streamable », sans état, réponses JSON), la recherche, les noms approchés de candidats et de thèmes, et découpe les réponses longues (80 000 caractères pour l'API, 40 000 pour un outil MCP). Elle lit les fichiers JSON publiés, sans stockage ni clé ;
- `site/assistant/` et `assistant.js` : la page « Poser une question ». Le navigateur appelle l'API d'Anthropic avec la clé du visiteur, gardée dans le `sessionStorage` de l'onglet, et Claude (Opus 5.5, réflexion adaptative, effort moyen) lit les données par le serveur MCP du site (connecteur MCP de l'API). La bibliothèque d'Anthropic (`@anthropic-ai/sdk`, Apache 2.0) est copiée dans `outils/gabarit_site/vendor/`, regroupée avec esbuild (commande en tête du fichier) ;
- `site/llms.txt` et `site/confidentialite/`.

## Contributions bénévoles et publication automatique

Des bénévoles peuvent faire tourner des unités avec leurs propres jetons ([CONTRIBUTING.md](../CONTRIBUTING.md)) :

- `outils/contribuer.py` prend l'unité libre la plus prioritaire, toutes étapes confondues (une unité déjà prise par une pull request ouverte est sautée). Il la réserve en ouvrant une pull request en brouillon, puis fait tourner les mêmes fonctions que les scripts de chaque étape. Il écrit `provenance.json` dans le dossier de l'unité (compte GitHub, modèle, version de Claude Code, coût au prix de l'API, commit de départ) et propose ce seul dossier.
- Paiement : sur l'abonnement de la personne par défaut ; `--payer cle-api` (variable `P27_PAYER`) fait payer sa clé `ANTHROPIC_API_KEY`. Dans les deux cas, `agents.py` arrête tout si un agent ne paie pas comme prévu.
- Contrôle de la pull request (`verifier_contribution.py`, sans secret, code du dépôt principal) : une seule unité, rien de supprimé, auteur conforme à `provenance.json`, validateur de l'étape. Pour les faits, s'y ajoute le contrôle des extraits : échec si le nombre d'extraits absents a moins d'une chance sur mille d'arriver au taux habituel du projet (loi binomiale sur `extraits.csv`). La fusion reste manuelle.
- Verdicts sévères : un `faux` ou `trompeur` venu d'une contribution (hors `outils/mainteneurs.txt`) est publié `a-confirmer`, sans explication, jusqu'à une seconde vérification par une autre personne (`contribuer.py --confirmer`). Celle-ci refait les verdicts sévères et, en témoin, autant d'autres verdicts tirés au hasard, dans le sous-dossier `confirmation/`. Même classe de verdict (sévère, nuancé, exact, invérifiable) : publié, au moins sévère des deux en cas de `faux` contre `trompeur`. Sinon : `a-confirmer`, à trancher par un mainteneur.
- Le dédoublonnage des incohérences, commun à tout un candidat, n'est pas fait par les contributions : les groupes déjà connus restent appliqués, et les incohérences de l'unité ajoutée restent seules tant qu'un mainteneur n'a pas relancé `verifier_faits.py --rendre` (avec agent).
- Publication (`.github/workflows/publier.yml`, à chaque mise à jour de `main`) : rendu sans agent (`verifier_faits.py --rendre --sans-agent`, qui ne contrôle que les extraits nouveaux ; `chiffrer_manques.py --rendre` ; `verifier_faisabilite.py --rendre` ; `fiches.py`), enregistrement du rendu s'il a changé, génération du site et déploiement sur Cloudflare Pages. Secrets du dépôt : `CLOUDFLARE_API_TOKEN` (jeton limité à Cloudflare Pages) et `CLOUDFLARE_ACCOUNT_ID`.

## Points à surveiller

- **Tondelier** : les adhérents votent du 10 au 13 décembre entre sa candidature et un ralliement. Elle s'est dite prête à se ranger derrière Mélenchon, et Batho appelle les écologistes à la rejoindre.
- **Le Pen** : la Cour de cassation doit statuer d'ici début avril 2027 ; Bardella est le remplaçant possible.
- **Attal, Philippe, Retailleau, Mikolajczak, Kazib, Asselineau** : un programme complet est annoncé.
- **Zemmour** : meeting de lancement le 21 novembre à Toulon ; le programme est en cours de construction sur la plateforme participative de Sarah Knafo.
- **Bertrand, Riner, Platret** : pas encore de site de campagne ni de programme.
