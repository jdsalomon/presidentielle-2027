# Serge Tinland : confrontation à la réalité

29 éléments vérifiés dans 3 unités sur 24 (39 % de la priorité du candidat). Méthode : `verification/faits/CONSIGNES.md`. Vérifications faites par un modèle (Sonnet) avec recherche web : chaque verdict cite ses sources, à contrôler. Après chaque source : ✓ extrait retrouvé mot pour mot dans la page, ≈ retrouvé presque entier ou reformulé avec tous ses chiffres présents, ✗ absent de la page, ? page illisible automatiquement (blocage des robots, JavaScript) ; contrôle fait par `outils/controler_extraits.py`.

| Verdict | Nombre |
|---|---|
| faux | 1 |
| trompeur | 1 |
| approximatif | 8 |
| exact | 2 |
| invérifiable | 17 |
| source citée déformée ou introuvable | 4 |
| erreur de calcul | 0 |
| incohérences / omissions | 5 |

## Incohérences et omissions (5)

- **omission** : Le programme propose un passage à 32 heures et un SMIC à 1 600 € net (environ +10,9 % par rapport aux 1 443,11 € de janvier 2026, calcul fait ici), mais les pages examinées ne chiffrent ni le coût pour les employeurs, ni l'effet sur les finances publiques, ni la compensation salariale de la réduction du temps de travail. — éléments : `tinland-republique-citoyenne-a023`, `tinland-republique-citoyenne-a115`
- **incoherence** : Dans la page « social », deux moyens de financement portent le numéro 10 : l'utilisation sociale des biens confisqués et la baisse de l'impôt sur le revenu financée par l'annulation des intérêts de la dette. La liste est donc ambiguë sur le nombre et l'ordre des moyens, et aucun des deux n'est chiffré dans le document ; le rendement des confiscations (255,1 M€ en 2024 selon le Sénat) ne peut pas être rapproché d'un montant annoncé. — éléments : `tinland-republique-citoyenne-c025`
- **incoherence** : Le recettes attendues du cannabis sont chiffrées « entre un et deux milliards € par an » sur la page santé, mais « plus de 2 Md€ par an » sur la page social et dans la mesure 341. — éléments : `tinland-republique-citoyenne-a091`, `tinland-republique-citoyenne-c024`, `tinland-republique-citoyenne-341`
- **incoherence** : La mesure prévoit une dépénalisation « à des fins thérapeutiques », mais les recettes fiscales chiffrées supposent une légalisation d'un marché régulé, plus large. — éléments : `tinland-republique-citoyenne-341`, `tinland-republique-citoyenne-a091`
- **omission** : Le programme prévoit le remboursement total de la dette de la Sécurité sociale (environ 157,5 Md€ fin 2024 selon la Cour des comptes reprise par le Sénat), mais ne chiffre que 2 Md€ de recettes (laboratoires) et un à deux Md€ (cannabis) ; aucun financement du remboursement total n'est indiqué. — éléments : `tinland-republique-citoyenne-c018`, `tinland-republique-citoyenne-298`

## faux (1)

- **La loi Touraine de 2016 a pour seul but de parachever la privatisation de la sécurité sociale et de mettre les médecins sous tutelle des laboratoires** (`tinland-republique-citoyenne-a086`, sante ; preuve : officielle)
  - Réalité : La loi n° 2016-41 du 26 janvier 2016 de modernisation de notre système de santé compte 227 articles répartis en titres consacrés à la prévention et à la promotion de la santé, aux parcours de santé, à l'innovation, à la démocratie sanitaire et à la simplification ; elle généralise notamment le tiers payant sur la part obligatoire (art. 83). Aucun de ses titres ne porte sur une privatisation de la Sécurité sociale ou sur un contrôle des prescriptions par les laboratoires.
  - Le texte de la loi contredit l'idée d'un « seul et unique but » : son contenu est large. Les intentions prêtées au législateur ne se vérifient pas, mais l'affirmation sur son objet exclusif ne correspond pas au texte.
  - Sources : [Légifrance, 2016-01-26](https://www.legifrance.gouv.fr/loda/id/JORFTEXT000031912641) ?
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)

## trompeur (1)

- **Les cancers sont passés de 150 000 nouveaux cas par an dans les années 1980 à 355 000 en 2012, en partie à cause des polluants industriels** (`tinland-republique-citoyenne-a054`, sante ; preuve : officielle)
  - Réalité : Santé publique France estime à 355 000 les nouveaux cas de cancer en France métropolitaine en 2012 ; le nombre de cas en 1980 est estimé à 170 000 (et non 150 000), soit +109 %. Cette hausse du nombre de cas s'explique à environ 56 à 65 % par la croissance et le vieillissement de la population, le reste tenant à l'évolution des taux d'incidence par âge ; le taux standardisé a baissé de 1,3 % par an chez les hommes entre 2005 et 2012.
  - Le chiffre de 2012 est exact. Celui des années 1980 est sous-estimé (170 000 selon l'estimation Francim/Santé publique France), ce qui accentue la hausse. Surtout, comparer des nombres bruts de cas sans tenir compte de la croissance et du vieillissement de la population laisse croire à une progression due à l'environnement ; l'estimation nationale n'attribue aucune part aux polluants industriels, et le candidat ne cite aucune source pour cette part.
  - Sources : [Santé publique France, 2013](https://www.santepubliquefrance.fr/docs/rapportsynthese/estimation-nationale-de-lincidence-et-de-la-mortalite-par-cancer-en-france-entre-1980-et-2012-etude) ✓ ; [La Revue du Praticien (reprise des données Francim/Santé publique France), 2012](https://www.larevuedupraticien.fr/article/incidence-mortalite-et-prevalence-des-cancers-en-france-metropolitaine) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/environnement.md (https://www.sergetinland2027.fr/environnement/)

## approximatif (8)

- **Le passage de 35 à 32 heures améliore la performance des sociétés tout en permettant embauches et repos de l'ensemble des actifs** (`tinland-republique-citoyenne-a023`, travail-salaires ; preuve : officielle)
  - Réalité : Pour la réduction à 35 heures (lois Aubry, 1998-2002), l'Insee (Économie et Statistique n° 376-377, 2004) conclut à « un certain succès en termes d'emploi » à court terme, avec la création de l'ordre de 350 000 postes. Aucune évaluation officielle d'un passage général à 32 heures n'a été trouvée. Pour la MACIF, une source de presse économique (Manpower) indique un retour aux 35 heures après un coût financier nettement supérieur ; aucune source primaire n'a été trouvée sur la MACIF ni sur Mamie Nova.
  - Un effet positif sur l'emploi d'une réduction du temps de travail est documenté par l'Insee pour 1998-2002 (ordre de 350 000 postes, créations attribuées à la baisse du temps de travail et aux allégements de cotisations), mais pas une amélioration de la performance des sociétés ni un effet sur « l'ensemble des actifs » pour 32 heures. Les deux exemples cités sont des cas d'entreprises : la MACIF est décrite par la seule source trouvée (presse économique) comme un contre-exemple, et aucune source n'a été trouvée sur Mamie Nova. Recherches limitées aux domaines officiels : insee.fr, dares.travail-emploi.gouv.fr, senat.fr, assemblee-nationale.fr, ccomptes.fr, vie-publique.fr, legifrance.gouv.fr, avec les mots-clés « Mamie Nova 32 heures », « MACIF 31 heures 30 loi Aubry », « 35 heures emplois créés ». L'affirmation généralise des cas isolés à une prévision sur 32 heures que les évaluations de 1998-2002 (35 heures) ne permettent pas de trancher.
  - Source citée par le candidat : **deformee**
  - Sources : [Insee (Économie et Statistique n° 376-377), 2004](https://www.insee.fr/fr/statistiques/1376472?sommaire=1376476) ✓ ; [ENSAE (Variances), 2013](https://www.ensae.org/fr/variances/article/evaluer-les-effets-des-35-heures-sur-l-emploi/474) ✓ ; [ManpowerGroup France, non datée](https://www.manpowergroup.fr/la-semaine-de-32-heures-pour-ou-contre/) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/economie.md (https://www.sergetinland2027.fr/economie/)
- **Faire la guerre crée de l'injustice, du rejet et du terrorisme ; les interventions actuelles de l'armée française relèvent d'un cadre économique et non humanitaire** (`tinland-republique-citoyenne-a094`, securite-justice ; preuve : presse ou autre)
  - Réalité : Le Global Terrorism Index 2025 (Institute for Economics & Peace, données 2024) place le Sahel, théâtre d'interventions françaises depuis 2012, au premier rang des décès par terrorisme, et note que ces interventions ont eu un succès limité et que le sentiment envers la France a changé. Aucune donnée officielle ne qualifie les interventions françaises actuelles de motivées par l'économie plutôt que par l'humanitaire ; leurs objectifs officiels sont la lutte antiterroriste et la sécurité des partenaires.
  - Un lien entre conflits, instabilité et terrorisme est documenté par les instituts, et l'échec relatif des interventions au Sahel aussi. Mais l'affirmation d'une cause unique (la guerre « crée » le terrorisme) est une généralisation : les causes relevées dans la littérature sont multiples (gouvernance, tensions ethniques, abus des forces de sécurité, idéologie). La qualification « cadre économique et non humanitaire » est un jugement de motivation que les données ne permettent ni de confirmer ni d'infirmer.
  - Sources : [Institute for Economics & Peace (Vision of Humanity), 2025-03](https://www.visionofhumanity.org/shifting-sands-in-security-foreign-counterterrorism-influences-in-the-sahel/) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/securite-interieure.md (https://www.sergetinland2027.fr/securite-interieure/)
- **Utilisation sociale de la totalité des biens confisqués à la criminalité organisée comme moyen de financement des mesures sociales** (`tinland-republique-citoyenne-c025`, securite-justice ; preuve : officielle)
  - Réalité : Le produit total des confiscations gérées par l'AGRASC a été de 255,1 M€ en 2024, dont 160,2 M€ revenant au budget général de l'État ; l'agence a aussi reversé 51 M€ à la MILDECA (lutte contre les drogues). Le candidat ne chiffre pas ce moyen de financement.
  - Le mécanisme existe déjà en partie (affectation à l'État, à la MILDECA, aux victimes). Son rendement est de l'ordre de 0,25 Md€ par an, ce qui est faible face aux mesures sociales du programme (relèvement des minima sociaux, SMIC à 1 600 € net) qui se comptent en milliards d'euros. Le moyen est réel mais son ordre de grandeur est limité ; il ne peut financer qu'une petite part de ces mesures.
  - Sources : [Sénat, 2025-10](https://www.senat.fr/rap/r25-003/r25-003_mono.html) ✓ ; [LCB-FT.fr, 2025-07](https://www.lcb-ft.fr/news/rapport-annuel-agrasc-2025) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/social.md (https://www.sergetinland2027.fr/social/)
- **La T2A est issue du plan Hôpital 2007 et codifie financièrement la maladie au détriment du malade** (`tinland-republique-citoyenne-a087`, sante ; preuve : officielle)
  - Réalité : La tarification à l'activité a été instaurée par la loi de financement de la sécurité sociale pour 2004 (loi du 18 décembre 2003), dans le cadre du plan Hôpital 2007 ; elle s'appuie sur le PMSI (programme de médicalisation du système d'information) et remplace la dotation globale par des tarifs par séjour.
  - L'origine (plan Hôpital 2007, 2004) et le lien avec la médicalisation du système d'information sont exacts. L'effet « au détriment total du malade » est un jugement que les sources consultées ne tranchent pas.
  - Sources : [Sénat, 2003](https://www.senat.fr/rap/l03-059-1/l03-059-122.html) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)
- **Les dépistages systématiques (sein, peau, prostate, côlon) sont souvent inutiles car la mortalité reste presque inchangée ; les mammographies sont à reconsidérer depuis 1992 et les tests PSA depuis six ans** (`tinland-republique-citoyenne-a088`, sante ; preuve : officielle)
  - Réalité : Pour le PSA, la HAS indique en 2013 que la mise en place d'un programme de dépistage par dosage du PSA n'est pas recommandée, en population générale comme chez les hommes à haut risque. Pour le sein, une revue européenne coécrite par Duffy et Paci (Puliti et al., 2012) conclut, selon son résumé relevé en recherche, que les décès évités dépassent les cas de surdiagnostic ; l'ensemble des dépistages cités (peau, côlon) n'a pas été examiné.
  - La réserve sur le PSA correspond à la position de la HAS, qui date de 2013 et non de « six ans » avant 2020. En revanche, la source citée (Duffy, Paci), dont le document précis n'est pas identifié, ne conclut pas à l'inutilité des dépistages ; l'inférence « mortalité inchangée donc tests inutiles » n'est pas démontrée et le dépistage du sein et du côlon fait l'objet de programmes organisés.
  - Source citée par le candidat : **introuvable**
  - Sources : [Haute Autorité de Santé, 2013-10](https://www.has-sante.fr/jcms/c_1623737/fr/detection-precoce-du-cancer-de-la-prostate) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)
- **La dépénalisation du cannabis apporterait un à deux milliards d'euros par an de rentrées fiscales** (`tinland-republique-citoyenne-a091`, sante ; preuve : officielle)
  - Réalité : Le Conseil d'analyse économique (note de juin 2019) estime les recettes fiscales annuelles d'une légalisation encadrée à 2 à 2,8 milliards d'euros, sur l'hypothèse d'une consommation de 500 à 700 tonnes par an et d'un prix final de 9 euros le gramme.
  - Le même ordre de grandeur, mais la fourchette du candidat (1 à 2 Md€) est inférieure à celle du CAE. Ces recettes supposent une légalisation complète d'un marché régulé (monopole public), non une simple dépénalisation, ni un usage seulement thérapeutique comme l'écrit la mesure.
  - Sources : [Public Sénat (note du Conseil d'analyse économique), 2019-06](https://www.publicsenat.fr/actualites/politique/cannabis-des-economistes-conseillant-matignon-pronent-une-legalisation-142257) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)
- **La légalisation du cannabis apporterait plus de 2 Md€ par an dans les caisses de l'État** (`tinland-republique-citoyenne-c024`, sante ; preuve : officielle)
  - Réalité : Le Conseil d'analyse économique (juin 2019) estime les recettes fiscales annuelles d'une légalisation encadrée à 2 à 2,8 Md€, sur 500 à 700 tonnes consommées par an.
  - Le « plus de 2 Md€ » est compatible avec la borne basse du CAE. Il contredit toutefois la fourchette d'un à deux milliards donnée ailleurs sur le site, et suppose un marché légal régulé, non une dépénalisation à fins thérapeutiques seulement.
  - Sources : [Public Sénat (note du Conseil d'analyse économique), 2019-06](https://www.publicsenat.fr/actualites/politique/cannabis-des-economistes-conseillant-matignon-pronent-une-legalisation-142257) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/social.md (https://www.sergetinland2027.fr/social/)
- **Dépénalisation totale du cannabis à fins thérapeutiques et légalisation régulée, rapportant plus de 2 Md€ par an** (`tinland-republique-citoyenne-341`, sante ; preuve : officielle)
  - Réalité : Le CAE (juin 2019) estime les recettes d'une légalisation à 2 à 2,8 Md€ par an, avec un monopole public de production et de distribution, pour 500 à 700 tonnes consommées.
  - Le chiffre est dans l'ordre de grandeur du CAE, mais il dépend d'une légalisation de l'usage non thérapeutique, alors que la mesure est formulée « à des fins thérapeutiques ». La page santé donne par ailleurs un à deux milliards.
  - Sources : [Public Sénat (note du Conseil d'analyse économique), 2019-06](https://www.publicsenat.fr/actualites/politique/cannabis-des-economistes-conseillant-matignon-pronent-une-legalisation-142257) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/) ; corpus/6-divers/tinland-republique-citoyenne/pages/social.md (https://www.sergetinland2027.fr/social/)

## exact (2)

- **Plus de 3 400 lits ont été supprimés à l'hôpital rien qu'en 2019** (`tinland-republique-citoyenne-a085`, sante ; preuve : presse ou autre)
  - Réalité : D'après l'étude de la DREES publiée en septembre 2020, le nombre de lits d'hospitalisation complète a diminué de 0,9 % en 2019, soit environ 3 400 lits (France, établissements de santé publics et privés), pour 392 000 lits fin 2019 ; les places d'hospitalisation partielle ont augmenté de 1,9 %.
  - Le chiffre correspond. Il concerne l'hospitalisation complète ; il est compensé en partie par des places d'ambulatoire, ce que le candidat ne mentionne pas. La page DREES elle-même n'a pas pu être ouverte (erreur 404) ; l'extrait vient du Quotidien du Médecin qui la cite.
  - Sources : [Le Quotidien du Médecin (d'après une étude de la DREES), 2020-09](https://www.lequotidiendumedecin.fr/hopital/politique-hospitaliere/hopitaux-cliniques-3-400-lits-supprimes-en-2019-lambulatoire-poursuit-sa-hausse) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)
- **La Leche League France est une association de soutien à l'allaitement maternel** (`tinland-republique-citoyenne-c016`, sante ; preuve : presse ou autre)
  - Réalité : La Leche League France est une association (loi de 1901, créée en 1979) qui soutient l'allaitement par l'aide de mère à mère.
  - La référence citée existe et correspond à la description donnée ; elle ne chiffre aucune mesure.
  - Sources : [La Leche League France, 2025](https://www.lllfrance.org/nous-connaitre/la-leche-league-france) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)

## invérifiable (17)

- **La réduction du temps de travail permettra d'offrir un emploi aux jeunes qui arrivent en masse sur le marché de l'emploi** (`tinland-republique-citoyenne-a024`, travail-salaires ; preuve : presse ou autre)
  - Réalité : Aucune étude ni projection officielle trouvée sur l'effet d'une réduction à 32 heures sur l'emploi des jeunes. L'évaluation de la réduction à 35 heures estime environ 300 000 emplois créés sur 1998-2001, sans ventilation par âge trouvée.
  - La prévision repose sur une hypothèse (hausse de la qualité et des moyens de production compensant la baisse de durée) non chiffrée. L'effet constaté en 1998-2001 sur l'emploi total ne permet pas de conclure sur l'emploi des jeunes ni sur une arrivée 'en masse' de jeunes, non documentée ici.
  - Sources : [ENSAE (Variances), 2013](https://www.ensae.org/fr/variances/article/evaluer-les-effets-des-35-heures-sur-l-emploi/474) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/economie.md (https://www.sergetinland2027.fr/economie/)
- **La garantie à l'emploi permettra de passer avec plus d'efficacité au revenu universel de base tout en préparant la transition écologique** (`tinland-republique-citoyenne-a104`, travail-salaires ; preuve : presse ou autre)
  - Réalité : Aucune évaluation d'un enchaînement garantie d'emploi puis revenu universel n'a été trouvée. L'expérimentation Territoires zéro chômeur de longue durée, la plus proche d'un dispositif de garantie d'emploi en France, est évaluée (rapport final, septembre 2025) avec un coût net de 40 à 50 % de la dépense, supérieur aux 25 % annoncés.
  - L'affirmation porte sur un effet d'articulation entre deux dispositifs et un effet écologique non chiffrés. L'évaluation disponible concerne un autre dispositif, localisé, de garantie d'emploi pour chômeurs de longue durée, et ne se prononce pas sur le revenu universel. Aucune donnée ne permet de trancher.
  - Sources : [Clés du social (reprenant le rapport du comité scientifique, Dares), 2025-09](https://www.clesdusocial.com/rapport-final-sur-l-experience-territoire-zero-chomeur-de-longue-duree) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/social.md (https://www.sergetinland2027.fr/social/)
- **Le SMIC détermine le salaire minimum légal pour un minimum de 3,6 millions de personnes fin 2020** (`tinland-republique-citoyenne-a114`, travail-salaires ; preuve : officielle)
  - Réalité : Les chiffres officiels disponibles comptent les bénéficiaires de la revalorisation du SMIC dans le secteur privé : 2,25 millions de salariés (13 %) en janvier 2020, 2,04 millions (12,0 %) en janvier 2021, hors apprentis, intérimaires, stagiaires, agriculture et fonction publique. Aucun chiffre de 3,6 millions pour 2020 n'a été trouvé.
  - Le chiffre de 3,6 millions est supérieur de plus de 1,3 million à celui de la Dares pour le secteur privé, mais le périmètre du candidat (fonction publique, autres statuts ?) n'est pas précisé et aucune source de même périmètre n'a été trouvée. Le seul 3,6 millions rencontré date d'environ 2006. Le chiffre n'est ni confirmé ni infirmé sur son périmètre propre. Les dernières données (Insee, revalorisation de janvier 2024) donnent 2,7 millions de bénéficiaires, soit 14,6 % des salariés du champ.
  - Sources : [Clés du social (d'après la Dares), 2020](https://www.clesdusocial.com/qui-ont-ete-les-beneficiaires-du-smic-en-2020) ✓ ; [Insee, 2024-01](https://www.insee.fr/fr/statistiques/8376870?sommaire=8376908) ≈
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/social.md (https://www.sergetinland2027.fr/social/)
- **Un SMIC à 1600 € mensuels net permettrait de commencer à éliminer la pauvreté et une relance naturelle de l'économie** (`tinland-republique-citoyenne-a115`, travail-salaires ; preuve : officielle)
  - Réalité : Au 1er janvier 2026, le SMIC net mensuel pour 35 heures est de 1 443,11 € (brut 1 823,03 €). Un SMIC à 1 600 € net représente environ +10,9 % (1 600 / 1 443,11 = 1,109), soit +156,89 € par mois.
  - Le chiffre de 1 600 € est un objectif, et l'écart avec le SMIC en vigueur est de l'ordre de 11 % (calcul fait ici). Les effets annoncés (réduction de la pauvreté, relance) ne sont appuyés par aucune estimation indépendante trouvée. Le montant du SMIC a depuis fait l'objet d'une revalorisation au 1er juin 2026 selon des résultats de recherche non confirmés par une page officielle accessible.
  - Sources : [Service-public.fr, 2026-01](https://www.service-public.gouv.fr/particuliers/actualites/A17008?lang=en) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/social.md (https://www.sergetinland2027.fr/social/)
- **MACIF et Mamie Nova : exemples cités à l'appui du passage à 32 heures** (`tinland-republique-citoyenne-c005`, travail-salaires ; preuve : presse ou autre)
  - Réalité : Selon une source de presse économique, la MACIF, passée de 35 h à 31 h 30 lors de la loi Aubry, est revenue aux 35 heures après un coût nettement supérieur. Pour Mamie Nova, des articles de presse (2021-2023) rapportent une réduction de la durée du travail avec 120 CDI créés et sans baisse de salaire ; aucune source primaire n'a été trouvée pour l'une ni l'autre.
  - Source primaire introuvable. Recherches limitées aux domaines officiels (gouv.fr, senat.fr, assemblee-nationale.fr, insee.fr, ec.europa.eu, dares.travail-emploi.gouv.fr, strategie.gouv.fr, anact.fr, vie-publique.fr, ccomptes.fr, legifrance.gouv.fr) avec les mots-clés « Mamie Nova 32 heures 120 CDI », « Mamie Nova semaine réduction temps de travail », « MACIF 31 heures 30 loi Aubry retour 35 heures », « Macif temps de travail bilan » : aucun résultat sur ces deux entreprises. Les deux exemples sont des cas d'entreprises, non des évaluations d'ensemble. Le cas MACIF irait dans le sens inverse de l'exemple du candidat, d'après la seule source trouvée (presse), et le cas Mamie Nova repose sur des articles de presse. Faute de source officielle ou d'institut, le verdict est invérifiable : un jugement plus tranché ne peut reposer sur la presse seule.
  - Source citée par le candidat : **deformee**
  - Sources : [ManpowerGroup France, non datée](https://www.manpowergroup.fr/la-semaine-de-32-heures-pour-ou-contre/) ✓
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/economie.md (https://www.sergetinland2027.fr/economie/)
- **En cessant d'entrer en conflit sous couvert de fausses excuses, le terrorisme cessera** (`tinland-republique-citoyenne-a095`, securite-justice ; preuve : aucune)
  - Réalité : Recherché : Global Terrorism Index 2025 et 2026 (IEP), données sur la France. Ces publications recensent 9 attaques en France en 2024 et 12 en 2025 ; elles décrivent des menaces de plusieurs origines (projets liés à l'État islamique, attaques d'individus isolés) et ne chiffrent aucun effet d'un arrêt des interventions militaires sur le terrorisme.
  - C'est une prévision catégorique (« de suite le terrorisme cessera ») sans scénario comparable ni étude permettant de l'estimer. Les données disponibles ne permettent pas de trancher, et le terrorisme visant la France a aussi des causes sans lien avec les interventions militaires.
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/securite-interieure.md (https://www.sergetinland2027.fr/securite-interieure/)
- **Les laboratoires d'analyses médicales ont réalisé des bénéfices injustes justifiant un remboursement de 2 milliards d'euros à la CNAM** (`tinland-republique-citoyenne-a084`, sante ; preuve : aucune)
  - Réalité : Aucune source officielle consultée n'établit un montant de 2 milliards d'euros de bénéfices indus des laboratoires. Les recherches (Cour des comptes, IGAS 2025, DREES) ont renvoyé à des rapports sur les dépenses de biologie médicale et les baisses de tarifs négociées par protocoles ; les pages n'ont pas pu être ouvertes pour en recopier un extrait.
  - Le caractère « injuste » des bénéfices est un jugement, et le candidat ne cite ni calcul ni source. Aucun chiffre vérifié ne permet de confirmer ou d'infirmer les 2 milliards d'euros.
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)
- **Il y a toujours des conflits d'intérêts entre certains groupes pharmaceutiques et certaines campagnes de prévention (fin 2020)** (`tinland-republique-citoyenne-a089`, sante ; preuve : aucune)
  - Réalité : Aucune donnée officielle consultée ne recense des conflits d'intérêts entre groupes pharmaceutiques et campagnes de prévention en 2020. Les recherches ont seulement renvoyé à des analyses d'ONG sur l'EFSA (alimentation), sans lien avec les campagnes de prévention.
  - L'affirmation est vague (« certains », « certaines ») et sans exemple ; elle ne peut être confirmée ni infirmée.
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)
- **Les lobbies chimiques, par corruption notamment de l'EFSA, mettent la santé en péril ; plastiques, pesticides et cosmétiques sont très fortement soupçonnés de causer cancers, stérilité et troubles de croissance** (`tinland-republique-citoyenne-a090`, sante ; preuve : aucune)
  - Réalité : Corporate Europe Observatory (ONG) a documenté des conflits d'intérêts parmi les experts de l'EFSA (46 % des experts des panels en 2017, contre 59 % en 2013), mais il s'agit de conflits d'intérêts déclarés, non de faits de corruption établis. Aucune source officielle sur les effets de faibles doses n'a pu être ouverte.
  - Un conflit d'intérêts n'est pas de la corruption, et les données d'ONG ne suffisent pas pour un verdict. Le lien entre composés chimiques et cancers ou troubles de la fertilité est un sujet scientifique non tranché ici ; l'affirmation est trop générale pour être vérifiée.
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)
- **L'amélioration de la santé passe par la réduction de la mortalité prématurée, la lutte contre les inégalités de santé et la prise en compte des déterminants de la santé** (`tinland-republique-citoyenne-a093`, sante ; preuve : aucune)
  - Réalité : Il s'agit d'un principe d'orientation de politique de santé, sans chiffre ni fait daté. Les titres de la loi du 26 janvier 2016 mentionnent la prévention et la promotion de la santé comme axe de la politique de santé.
  - Aucune donnée ne permet de trancher : l'énoncé est normatif, non un constat chiffrable.
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)
- **Des traitements efficaces depuis plus de 40 ans, maîtrisés techniquement et financièrement, existent ; la médecine sert l'intérêt financier des groupes pharmaceutiques** (`tinland-republique-citoyenne-a106`, sante ; preuve : aucune)
  - Réalité : Le candidat ne désigne aucun traitement ni aucune pathologie ; aucune donnée ne peut être rapprochée de cette affirmation.
  - Sans traitement identifié, ni efficacité ni coût ne peuvent être vérifiés ; la seconde partie est un jugement.
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/social.md (https://www.sergetinland2027.fr/social/)
- **Le plan cancer 2014 et ceux à venir sont totalement inefficaces pour les patients et dramatiques pour la dette de la Sécurité sociale** (`tinland-republique-citoyenne-a107`, sante ; preuve : aucune)
  - Réalité : L'évaluation IGAS/IGESR du 3e plan cancer (2014-2019) relève, selon les résultats de recherche, 115 actions (55 %) aux jalons achevés et un coût de 1,5 à 1,8 Md€ sur cinq ans, à comparer à une dette sociale totale d'environ 157,5 Md€ fin 2024 (Cour des comptes, via le Sénat). Je n'ai pas pu ouvrir ces documents pour en recopier un extrait.
  - L'ordre de grandeur du coût (de l'ordre de 0,3 Md€ par an) semble très inférieur au déficit annuel de la Sécurité sociale, ce qui ne va pas dans le sens de « dramatique pour la dette », mais faute d'extraits vérifiés aucun verdict négatif n'est posé. L'efficacité « totale » ne peut pas être jugée sur ces éléments.
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/social.md (https://www.sergetinland2027.fr/social/)
- **Le système de santé de 1980 était le meilleur pour les patients et le financement de la Sécurité sociale ; les patients sont aujourd'hui des cobayes** (`tinland-republique-citoyenne-a112`, sante ; preuve : aucune)
  - Réalité : Aucun indicateur de comparaison n'a été retrouvé pour cette affirmation ; le candidat n'en propose pas.
  - Affirmation qualitative sans critère : « ce qui se faisait de mieux » et « cobayes » ne correspondent à aucun indicateur vérifiable.
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/social.md (https://www.sergetinland2027.fr/social/)
- **Remboursement de 2 milliards d'euros par les laboratoires d'analyses médicales à la CNAM** (`tinland-republique-citoyenne-c015`, sante ; preuve : aucune)
  - Réalité : Selon la Cour des comptes (résultats de recherche, page non rouvrable), les dépenses de l'assurance maladie en biologie de ville et en cliniques privées étaient d'environ 3,2 Md€ en 2019 ; l'IGAS chiffre à 15 % la baisse des prix nominaux entre 2013 et 2023. Aucun document ne donne de montant de bénéfices à rembourser.
  - Le candidat n'explique pas comment il obtient 2 Md€, soit environ 60 % d'une année de dépenses de biologie selon ce chiffre ; faute d'assiette ni de base légale indiquées, le chiffrage n'est pas vérifiable.
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)
- **Stephen W. Duffy et Eugenio Paci cités comme source des études sur les dépistages systématiques** (`tinland-republique-citoyenne-c017`, sante ; preuve : aucune)
  - Réalité : Le candidat ne cite que les noms des auteurs et une adresse électronique, sans titre ni année. Une revue européenne (Puliti, Duffy, Paci et al., 2012) conclut selon son résumé que les décès évités par le dépistage du sein dépassent les cas de surdiagnostic ; le document visé n'a pas pu être identifié.
  - Impossible de savoir quelle publication est visée, donc de comparer à ce qu'elle dit.
  - Source citée par le candidat : **introuvable**
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)
- **Remboursement total de la dette de la Sécurité sociale comme moyen de maîtriser les dépenses de santé** (`tinland-republique-citoyenne-c018`, sante ; preuve : aucune)
  - Réalité : La dette sociale totale est d'environ 157,5 Md€ fin 2024 selon la Cour des comptes reprise par le Sénat, dont environ 137,9 Md€ restent à amortir par la CADES (échéance fin 2033) ; le déficit 2024 de la Sécurité sociale (régimes de base et FSV) a été de 15,3 Md€. Ces chiffres viennent des résultats de recherche (documents non rouverts).
  - Le candidat ne donne ni montant, ni calendrier, ni financement du remboursement ; il renvoie à d'autres actions non précisées. Rembourser la dette ne maîtrise pas les dépenses de santé par elle-même.
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)
- **Remboursement immédiat de 2 milliards d'euros par les laboratoires à la CNAM** (`tinland-republique-citoyenne-298`, sante ; preuve : aucune)
  - Réalité : Aucun document consulté ne chiffre à 2 Md€ des bénéfices indus des laboratoires ; la Cour des comptes mentionne, selon la recherche, des dépenses d'environ 3,2 Md€ en 2019 et une économie d'environ 800 M€ possible par une baisse de tarifs six mois plus tôt.
  - Même chiffre et même mesure que a084 et c015 (cohérents entre eux). Le calendrier « immédiat » et la base juridique d'un remboursement ne sont pas précisés.
  - Programme : corpus/6-divers/tinland-republique-citoyenne/pages/sante.md (https://www.sergetinland2027.fr/sante/)

