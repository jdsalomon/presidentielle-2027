# Selma Labib : confrontation à la réalité

10 éléments vérifiés dans 2 unités sur 10 (61 % de la priorité du candidat). Méthode : `verification/faits/CONSIGNES.md`. Vérifications faites par un modèle (Sonnet) avec recherche web : chaque verdict cite ses sources, à contrôler. Après chaque source : ✓ extrait retrouvé mot pour mot dans la page, ≈ retrouvé presque entier ou reformulé avec tous ses chiffres présents, ✗ absent de la page, ? page illisible automatiquement (blocage des robots, JavaScript) ; contrôle fait par `outils/controler_extraits.py`.

| Verdict | Nombre |
|---|---|
| trompeur | 1 |
| approximatif | 4 |
| exact | 1 |
| invérifiable | 4 |
| source citée déformée ou introuvable | 0 |
| erreur de calcul | 0 |
| incohérences / omissions | 2 |

## Incohérences et omissions (2)

- **incoherence** : Le tract affirme qu'on ne peut pas vivre décemment avec moins de 2 200 € net par mois, mais propose 400 à 500 € d'augmentation : appliquée au Smic net (1 443,11 € au 1er janvier 2026), elle donne 1 843 à 1 943 €, en dessous de ce seuil. Le texte ne précise pas si le seuil de 2 200 € doit être atteint par une autre mesure. — éléments : `labib-npa-revolutionnaires-a015`, `labib-npa-revolutionnaires-c001`
- **omission** : La hausse de 400 à 500 € des salaires, pensions et allocations, l'indexation sur les prix, l'interdiction des licenciements et les embauches massives ne sont chiffrées dans aucun montant. L'ordre de grandeur de la seule hausse de 400 € pour les salariés (environ 100 à 130 Md€ nets par an) n'apparaît pas dans le document. — éléments : `labib-npa-revolutionnaires-c001`, `labib-npa-revolutionnaires-c002`

## trompeur (1)

- **Il faut débourser un mois de salaire par an pour faire ses pleins d'essence** (`labib-npa-revolutionnaires-a008`, travail-salaires ; preuve : officielle)
  - Réalité : Les ménages ont dépensé en moyenne 1 673 € en carburants en 2024 (SDES, tous ménages), contre un salaire net médian de 2 190 € par mois dans le privé en 2024 (Insee, EQTP). Selon l'Insee, 10,6 % des ménages propriétaires d'une voiture (2,2 millions) ont dépensé plus d'un mois de revenus disponibles en carburant ; la moitié des ménages avec voiture dépensent moins de 1 380 €.
  - Un mois de salaire par an n'est vrai que pour une minorité de ménages motorisés (10,6 % dans l'étude Insee), pas pour la moyenne : 1 673 € représentent environ 0,76 mois du salaire net médian privé, et la moyenne SDES inclut les ménages sans voiture. Le mois de revenus de l'Insee est un revenu disponible de ménage, non un salaire individuel. Les prix des produits pétroliers ont augmenté de 38,5 % sur un an en octobre 2026 (Insee), ce qui a pu accroître la part de ménages concernés (l'Insee en évalue 22,4 % dans un scénario de prix du printemps 2026), mais aucune dépense moyenne 2026 n'a été trouvée.
  - Sources : [SDES (ministère de la Transition écologique), 2024](https://www.statistiques.developpement-durable.gouv.fr/edition-numerique/chiffres-cles-energie/4-depenses-en-energie) ✓ ; [Insee, 2026](https://www.insee.fr/fr/statistiques/9037833) ✓ ; [Insee, 2025-10](https://www.insee.fr/fr/statistiques/8657156) ✓
  - Programme : corpus/1-extreme-gauche/labib-npa-revolutionnaires/2026-09-tract-4p-campagne.md, p. 1 (https://npa-revolutionnaires.org/wp-content/uploads/2026/09/260919_4p-campagne-A4.pdf)

## approximatif (4)

- **Des millions de salariés gagnent toujours moins ou sont livrés à la précarité et au chômage** (`labib-npa-revolutionnaires-a011`, travail-salaires ; preuve : officielle)
  - Réalité : Au 2e trimestre 2026, le taux de chômage BIT est de 8,3 %, soit 2,7 millions de chômeurs (Insee) ; 1,9 million de personnes sont dans le halo autour du chômage en 2025. Sur les salaires, le net moyen du privé a reculé de 0,8 % en euros constants en 2023 et le titre de l'Insee pour 2024 indique un pouvoir d'achat des salaires qui progresse à nouveau.
  - Le nombre de personnes au chômage ou dans son halo dépasse bien le million. « Gagner toujours moins » est exact pour 2022-2023 en euros constants mais pas pour 2024, où le pouvoir d'achat des salaires du privé a progressé selon l'Insee ; aucun chiffre du nombre de salariés précaires n'a été recueilli ici. Le constat est donc fondé sur le chômage, partiellement sur les salaires.
  - Sources : [Insee, 2026-T2](https://www.insee.fr/fr/statistiques/4805248) ✓ ; [Insee, 2024-10](https://www.insee.fr/fr/statistiques/8270416) ✓
  - Programme : corpus/1-extreme-gauche/labib-npa-revolutionnaires/2026-09-tract-4p-campagne.md, p. 2 (https://npa-revolutionnaires.org/wp-content/uploads/2026/09/260919_4p-campagne-A4.pdf)
- **Carburant, alimentation, gaz, électricité : tout augmente** (`labib-npa-revolutionnaires-a014`, travail-salaires ; preuve : officielle)
  - Réalité : En octobre 2026, sur un an (Insee, IPC) : produits pétroliers +38,5 %, gaz +27,1 %, électricité +2,7 %, alimentation +1,2 %.
  - Les quatre postes sont bien en hausse sur un an, mais l'ampleur diffère fortement : forte pour carburants et gaz, faible pour l'électricité (tarif réglementé révisé une fois par an) et l'alimentation (+1,2 %, inférieure à l'inflation d'ensemble de 3,4 %). « Tout augmente » est exact dans le sens, pas dans l'intensité.
  - Sources : [Insee, 2026-10](https://www.insee.fr/fr/statistiques/9131332) ✓ ; [Insee, 2026-10](https://www.insee.fr/fr/statistiques/9131332) ✓
  - Programme : corpus/1-extreme-gauche/labib-npa-revolutionnaires/2026-09-tract-4p-campagne.md, p. 2 (https://npa-revolutionnaires.org/wp-content/uploads/2026/09/260919_4p-campagne-A4.pdf)
- **En 1936, c'est la grève générale et pas le gouvernement du Front populaire qui a permis de faire reculer le patronat et l'extrême droite** (`labib-npa-revolutionnaires-a033`, travail-salaires ; preuve : officielle)
  - Réalité : Selon l'Assemblée nationale, les grèves avec occupation d'usines commencent le 11 mai 1936 et le patronat accepte de négocier avec les syndicats à Matignon le 7 juin, accords prévoyant une hausse de salaires d'environ 7 %. Les lois des 20 et 21 juin 1936 ont instauré les congés payés (15 jours) et la semaine de 40 heures, mesures non prévues par Matignon. Le 19 juin 1936, Léon Blum, président du Conseil, a décidé la dissolution de quatre ligues d'extrême droite (Croix de Feu, Jeunesses patriotes, Solidarité française, Parti franciste).
  - Source primaire trouvée (Assemblée nationale). Elle confirme que la vague de grèves a précédé et provoqué la négociation patronale de Matignon. Mais les lois sociales (congés payés, 40 heures) et la dissolution des ligues d'extrême droite sont des décisions du gouvernement Blum : l'opposition « grève générale et pas gouvernement » est une interprétation historique que ces sources ne tranchent pas, et le mouvement n'était pas une grève générale formellement décrétée mais une vague de grèves avec occupations. Une première version citait 7 à 15 % de hausse de salaires ; la page de l'Assemblée indique environ 7 %. Appréciation historique, non tranchée par des données chiffrées.
  - Sources : [Assemblée nationale, 2026](https://www.assemblee-nationale.fr/dyn/histoire/il-y-a-90-ans-le-front-populaire-et-les-lois-sociales-de-la-republique) ✓ ; [Assemblée nationale, 1999](https://www.assemblee-nationale.fr/11/dossiers/dps/r1622p03.asp) ✓ ; [Wikipédia, 1936](https://fr.wikipedia.org/wiki/Accords_de_Matignon_(1936)) ✓
  - Programme : corpus/1-extreme-gauche/labib-npa-revolutionnaires/2026-09-tract-4p-campagne.md, p. 3 (https://npa-revolutionnaires.org/wp-content/uploads/2026/09/260919_4p-campagne-A4.pdf)
- **Des centaines de milliards de subventions sont accordées au patronat et aux plus riches, au détriment des salaires, retraites, chômage, emploi et services publics** (`labib-npa-revolutionnaires-a001`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Selon la commission d'enquête du Sénat (rapport déposé le 1er juillet 2025), les aides publiques aux entreprises atteignent au moins 211 Md€ en 2023 au sens large, et 108 Md€ après retraitement du périmètre. Le Haut-commissariat à la stratégie et au plan en compte près de 112 Md€ pour 2023 sur son périmètre.
  - L'ordre de grandeur « centaines de milliards » correspond au périmètre le plus large (211 Md€, qui inclut dépenses fiscales et allègements de cotisations) mais pas aux périmètres plus restreints (108 à 112 Md€, soit environ une centaine). Ces aides vont aux entreprises en général (dont TPE, PME, associations, secteurs divers), pas seulement au « patronat et aux plus riches » : cette part de la phrase ne se mesure pas avec les données officielles. Le lien de causalité (« sacrifiés au profit de ») est une interprétation non chiffrée ; aucune source ne permet de le trancher.
  - Sources : [Sénat, commission d'enquête, 2025-07](https://www.senat.fr/rap/r24-808-1/r24-808-18.html) ✓ ; [Haut-commissariat à la stratégie et au plan, 2026-01](https://www.strategie-plan.gouv.fr/publications/les-aides-aux-entreprises-en-france-de-quoi-parle-t) ✓
  - Programme : corpus/1-extreme-gauche/labib-npa-revolutionnaires/2026-06-communique-candidature.md, p. 1 (https://npa-revolutionnaires.org/wp-content/uploads/2026/06/260616_Communique-candidature-pour-site.pdf)

## exact (1)

- **Chaque mois, presque chaque semaine, de nouveaux licenciements collectifs sont annoncés** (`labib-npa-revolutionnaires-a017`, travail-salaires ; preuve : officielle)
  - Réalité : Au 2e trimestre 2026, 177 PSE ont été validés ou homologués (+5,4 % sur le trimestre), prévoyant 12 900 ruptures de contrats (Dares, données provisoires).
  - 177 procédures par trimestre représentent environ 14 par semaine, donc des licenciements collectifs sont engagés chaque semaine. Le chiffre Dares compte les PSE validés (grandes procédures) ; la page Dares n'a pas pu être ouverte (vérification anti-robot), l'extrait provient du résultat de recherche. Le nombre de PSE baisse de 3,3 % sur un an.
  - Sources : [Dares, 2026-T2](https://dares.travail-emploi.gouv.fr/donnees/les-dispositifs-publics-daccompagnement-des-restructurations) ?
  - Programme : corpus/1-extreme-gauche/labib-npa-revolutionnaires/2026-09-tract-4p-campagne.md, p. 2 (https://npa-revolutionnaires.org/wp-content/uploads/2026/09/260919_4p-campagne-A4.pdf)

## invérifiable (4)

- **On ne peut pas vivre décemment aujourd'hui avec moins de 2 200 euros net par mois** (`labib-npa-revolutionnaires-a015`, travail-salaires ; preuve : officielle)
  - Réalité : Le salaire net médian du privé est de 2 190 € par mois en EQTP en 2024 (Insee) ; le Smic net mensuel est de 1 443,11 € au 1er janvier 2026 (service-public, cité par recherche). Les budgets de référence de l'ONPES pour une personne seule étaient de 1 424 € en 2014 et de 1 634 € dans l'actualisation de l'IRES (1er semestre 2022).
  - « Vivre décemment » n'a pas de seuil statistique officiel unique. Les budgets de référence disponibles (non ouverts directement : page ONPES en erreur) sont inférieurs à 2 200 €, mais ils dépendent du type de ménage et du logement. Le montant de 2 200 € est voisin du salaire médian du privé : environ la moitié des salariés du privé en EQTP gagne moins. Aucune donnée ne permet de trancher le seuil.
  - Sources : [Insee, 2025-10](https://www.insee.fr/fr/statistiques/8657156) ✓
  - Programme : corpus/1-extreme-gauche/labib-npa-revolutionnaires/2026-09-tract-4p-campagne.md, p. 2 (https://npa-revolutionnaires.org/wp-content/uploads/2026/09/260919_4p-campagne-A4.pdf)
- **Interdire les licenciements, arrêter les suppressions d'emplois et baisser le temps de travail sans perte de salaire est la seule manière de mettre fin au chômage de masse** (`labib-npa-revolutionnaires-a016`, travail-salaires ; preuve : officielle)
  - Réalité : Le chômage BIT est de 8,3 % au 2e trimestre 2026, soit 2,7 millions de personnes (Insee). Aucune évaluation d'institut trouvée dans mes recherches ne chiffre l'effet de l'ensemble de ces mesures sur le chômage ni ne conclut à leur caractère exclusif.
  - Affirmation d'exclusivité (« seule manière ») sur l'effet futur d'un ensemble de mesures : aucune donnée de référence ne permet de la confirmer ou de la contredire. Je n'ai pas mené de recherche spécifique sur les évaluations de la baisse du temps de travail.
  - Sources : [Insee, 2026-T2](https://www.insee.fr/fr/statistiques/4805248) ✓
  - Programme : corpus/1-extreme-gauche/labib-npa-revolutionnaires/2026-09-tract-4p-campagne.md, p. 2 (https://npa-revolutionnaires.org/wp-content/uploads/2026/09/260919_4p-campagne-A4.pdf)
- **Financement des hausses de salaires, de l'interdiction des licenciements, de la baisse du temps de travail et des embauches en prenant sur les profits des multinationales, sans montant** (`labib-npa-revolutionnaires-c001`, travail-salaires ; preuve : officielle)
  - Réalité : Calcul indicatif : 27,0 millions de salariés (Insee, 2e trimestre 2026) x 400 € x 12 mois = environ 130 Md€ par an de hausse nette, hors cotisations, pensions et allocations ; sur les seuls 20,96 millions de salariés du privé, environ 100 Md€. Je n'ai pas trouvé les profits des multinationales de référence pour comparer.
  - Le document ne chiffre ni le coût des mesures ni la ressource attendue. L'ordre de grandeur de la seule hausse de 400 € (100 à 130 Md€ nets par an) a été calculé, mais sans donnée sur les profits des multinationales, la suffisance du financement ne peut être établie. La baisse du temps de travail sans perte de salaire, l'interdiction des licenciements et les embauches ne sont pas chiffrées non plus.
  - Sources : [Insee, 2026-T2](https://www.insee.fr/fr/statistiques/9039152) ✓
  - Programme : corpus/1-extreme-gauche/labib-npa-revolutionnaires/2026-09-tract-4p-campagne.md, p. 2 (https://npa-revolutionnaires.org/wp-content/uploads/2026/09/260919_4p-campagne-A4.pdf)
- **Faire payer les actionnaires et les milliardaires pour assurer la survie de la majorité la plus pauvre de l'humanité, sans montant chiffré** (`labib-npa-revolutionnaires-c002`, finances-publiques-fiscalite ; preuve : aucune)
  - Réalité : Le tract (p. 2) n'indique ni assiette, ni taux, ni montant, ni nombre de bénéficiaires : la mesure est formulée comme ce que feraient « les travailleurs au pouvoir ».
  - Sans montant ni mécanisme, aucun calcul n'est possible et aucune estimation indépendante ne peut être rapprochée ; même l'ordre de grandeur ne peut être établi. L'objectif (survie de la majorité la plus pauvre de l'humanité) est mondial et non défini dans le texte.
  - Programme : corpus/1-extreme-gauche/labib-npa-revolutionnaires/2026-09-tract-4p-campagne.md, p. 2 (https://npa-revolutionnaires.org/wp-content/uploads/2026/09/260919_4p-campagne-A4.pdf)

