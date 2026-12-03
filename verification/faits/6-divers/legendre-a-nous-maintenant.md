# Jean-François Legendre : confrontation à la réalité

37 éléments vérifiés dans 5 unités sur 19 (59 % de la priorité du candidat). Méthode : `verification/faits/CONSIGNES.md`. Vérifications faites par un modèle (Sonnet) avec recherche web : chaque verdict cite ses sources, à contrôler. Après chaque source : ✓ extrait retrouvé mot pour mot dans la page, ≈ retrouvé presque entier ou reformulé avec tous ses chiffres présents, ✗ absent de la page, ? page illisible automatiquement (blocage des robots, JavaScript) ; contrôle fait par `outils/controler_extraits.py`.

| Verdict | Nombre |
|---|---|
| faux | 3 |
| trompeur | 6 |
| sous-estime | 1 |
| approximatif | 14 |
| exact | 4 |
| invérifiable | 9 |
| source citée déformée ou introuvable | 2 |
| erreur de calcul | 1 |
| incohérences / omissions | 7 |

## Incohérences et omissions (7)

- **incoherence** : Le manifeste additionne 250 000 « policiers + gendarmes » et 20 000 « gendarmes mobiles (CRS) », puis place les 300 000 agents « sous l'autorité du ministre de l'Intérieur ». Les gendarmes mobiles appartiennent à la gendarmerie, déjà comprise dans les 250 000 ; les CRS sont de la police nationale ; les policiers municipaux relèvent des maires. Le total de près de 300 000 repose donc sur un double compte probable et sur une autorité attribuée à tort aux policiers municipaux. — éléments : `legendre-a-nous-maintenant-a062`
- **incoherence** : Le document présente le système de santé comme un reste à charge de 0 € à préserver (« il faut préserver ce système »), puis propose « moins de remboursements pour les actes médicaux et les médicaments » dans le cadre d'une baisse de 10 % des prestations. Réduire les remboursements augmente le reste à charge : les deux passages ne sont pas compatibles sans précision sur les soins concernés. — éléments : `legendre-a-nous-maintenant-a015`, `legendre-a-nous-maintenant-c004`
- **omission** : La baisse de 10 % des prestations de Sécurité sociale (de l'ordre de 68 Md€ sur 680 Md€) est présentée sans montant d'économie en euros ni répartition entre santé, chômage et prestations sociales ; aucun chiffrage ne permet de la rapprocher du déficit évalué à 23 Md€ pour 2025. — éléments : `legendre-a-nous-maintenant-c004`
- **incoherence** : Le document évoque un système éducatif gratuit « de la maternelle à l'Université », puis un « coût global de 65 milliards d'euros » pour ce système. Or 65 Md€ correspond au budget de l'État pour l'enseignement scolaire hors pensions (64,49 Md€ en PLF 2026) et n'inclut pas l'enseignement supérieur ; la dépense intérieure d'éducation tous niveaux est de 197,1 Md€ en 2024 (Insee/DEPP). Le périmètre du coût n'est donc pas celui du système décrit. — éléments : `legendre-a-nous-maintenant-a017`, `legendre-a-nous-maintenant-a079`
- **incoherence** : Le même manifeste donne une dette de 3 500 Md€ (p. 14) puis de 3 000 Md€ (p. 26) ; la donnée Insee fin 2025 est de 3 460,5 Md€. — éléments : `legendre-a-nous-maintenant-a009`, `legendre-a-nous-maintenant-a045`
- **incoherence** : Le manifeste annonce que les efforts ne seront pas des taxes supplémentaires (c001), puis que l'augmentation des impôts concernera les hauts revenus et que la finance internationale sera taxée (c002, c005) : l'engagement d'absence de taxes nouvelles est contredit. — éléments : `legendre-a-nous-maintenant-c001`, `legendre-a-nous-maintenant-c002`
- **omission** : Le déficit annoncé de 150 Md€ n'est accompagné d'aucun montant d'économies ou de recettes par mesure : aucun chiffrage ne permet de vérifier le retour à l'équilibre. — éléments : `legendre-a-nous-maintenant-c001`, `legendre-a-nous-maintenant-c002`, `legendre-a-nous-maintenant-c005`

## faux (3)

- **Quel que soit le problème de santé, la prise en charge est intégrale avec la carte Vitale : reste à charge de 0 €** (`legendre-a-nous-maintenant-a015`, sante ; preuve : officielle)
  - Réalité : En 2024, le reste à charge des ménages sur la consommation de soins et de biens médicaux (CSBM) est d'environ 20 Md€, soit 292 € par habitant et 7,8 % de la CSBM (DREES, comptes de la santé 2024, publiés en septembre 2025 ; France entière).
  - Le reste à charge moyen n'est pas nul : il représente 7,8 % de la CSBM et a augmenté de 0,1 point en 2024 (doublement des franchises et participations forfaitaires). Il est plus faible pour les soins hospitaliers et les affections de longue durée, mais l'affirmation d'une prise en charge intégrale « quel que soit le problème de santé » est contredite par les données officielles.
  - Sources : [DREES, 2025-09](https://drees.solidarites-sante.gouv.fr/publications-communique-de-presse-infographie-documents-de-reference/250930-Panorama-d%C3%A9penses-de-sant%C3%A9) ✓ ; [Insee, 2024](https://www.insee.fr/fr/statistiques/8612570?sommaire=8612596) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 15 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Réduire de 10 % les prestations de Sécurité sociale (680 Md€ en 2025), soit le pourcentage du déficit** (`legendre-a-nous-maintenant-c004`, sante ; preuve : officielle)
  - Réalité : Le déficit de la Sécurité sociale en 2025 est évalué à 23 Md€ dans le PLFSS 2026 (prévision rectifiée, pour 22,1 Md€ prévus) ; une estimation plus récente du rapport à la commission des comptes de la Sécurité sociale (mai 2026), non relue sur la page, donne 21,6 Md€. Rapporté à 680 Md€ de dépenses, un déficit de 23 Md€ représente environ 3,4 %, pas 10 %.
  - Le texte affirme un déficit de 10 % sur 680 Md€ (soit 68 Md€) alors que les chiffres officiels donnent environ 21 à 23 Md€. Une baisse de 10 % des prestations représenterait de l'ordre de 68 Md€ (10 % de 680 Md€), soit environ trois fois le déficit. Le total de 680 Md€ n'a pas été retrouvé ; une source consultée donne environ 666 Md€ de dépenses pour un périmètre voisin (rapport de juin 2025, non relu). Aucun montant d'économies n'est donné par le candidat.
  - **Erreur de calcul**
  - Sources : [Sénat, 2025-11](https://www.senat.fr/rap/l25-131-1/l25-131-1.html) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 16 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **De la maternelle à l'Université, aucun frais d'éducation en France, ce qui n'existe dans aucun autre pays** (`legendre-a-nous-maintenant-a017`, ecole ; preuve : officielle)
  - Réalité : En France, les droits d'inscription nationaux à l'université sont de 178 € en licence et 254 € en master (année 2025-2026, arrêté en vigueur cité par le Sénat). À l'inverse, en Allemagne, selon Eurydice (données 2023/24), il n'y a pas de frais de scolarité dans les cycles 1 et 2 dans aucun Land.
  - Les deux volets sont contredits : la France fait payer des droits d'inscription à l'université (hors CVEC, contribution distincte, et hors frais annexes comme la cantine dans le scolaire), et d'autres pays (Allemagne, et d'après Eurydice le Danemark, la Finlande pour les étudiants nationaux, l'Estonie pour les cursus en estonien) ne font pas payer de frais de scolarité aux étudiants nationaux. L'idée d'un enseignement scolaire public gratuit tient pour l'enseignement obligatoire, mais n'est pas propre à la France.
  - Sources : [Sénat, 2025-11](https://www.senat.fr/rap/l25-139-323/l25-139-32317.html) ✓ ; [Eurydice (Commission européenne), 2024-02](https://eurydice.eacea.ec.europa.eu/countries/germany/national-student-fee) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 15 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)

## trompeur (6)

- **Le temps de travail a diminué et les Français sont ceux qui travaillent le moins** (`legendre-a-nous-maintenant-a033`, travail-salaires ; preuve : officielle)
  - Réalité : La durée annuelle effective par travailleur a baissé de 350 heures (-17 %) entre 1975 et 2003 en France métropolitaine, puis s'est stabilisée. En 2024, les salariés français à temps complet travaillent 1 664 h contre 1 785 h en Allemagne et 1 784 h en moyenne européenne (Eurostat, via Rexecode), mais, tous salariés confondus, la France (1 545 h) est au-dessus de l'Allemagne (1 518 h).
  - La baisse du temps de travail est exacte pour 1975-2003. « Ceux qui travaillent le moins » dépend de l'indicateur : à temps complet, la France est sous la moyenne européenne ; par personne en emploi ou pour l'ensemble des salariés, elle ne l'est pas toujours (elle dépasse l'Allemagne), et l'indicateur OCDE par habitant (666 h en 2024 contre 776 h pour l'UE) intègre aussi le taux d'emploi. « Les plus bas de tous » n'est pas établi : l'énoncé est vrai pour une définition et faux pour d'autres.
  - Sources : [Rexecode, 2025-12](https://www.rexecode.fr/competitivite-croissance/documents-de-travail/la-duree-effective-du-travail-et-sa-quantite-en-france-et-en-europe-en-2024) ✓ ; [Insee, 2019-11](https://www.insee.fr/fr/statistiques/4238439?sommaire=4238781) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 23 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Les peuples ont vu stagner leur pouvoir d'achat depuis la mondialisation** (`legendre-a-nous-maintenant-a044`, travail-salaires ; preuve : officielle)
  - Réalité : En France, le pouvoir d'achat du revenu disponible brut par unité de consommation a augmenté en moyenne de 0,5 % par an depuis 2010 (Insee, portrait social) ; sur 2020-2025 il évolue de -0,3 %, +2,8 %, -0,3 %, +0,4 %, +2,2 % puis -0,7 % en 2025 (Insee). Les indices Insee de long terme indiquent une hausse cumulée d'environ 23 % entre 2000 et 2024 (calcul fait d'après les indices de la recherche, non rouvert sur la page).
  - La croissance est lente et irrégulière depuis 2010 (environ +7 % cumulés sur 14 ans), mais pas nulle ; sur une période plus longue depuis 2000, elle est plus nette. « Stagner » vaut pour une partie de la période récente seulement. L'énoncé vise « les peuples » sans pays ni période : seule la France a été vérifiée.
  - Sources : [Insee, 2025-11](https://www.insee.fr/fr/statistiques/8612564?sommaire=8612596) ✓ ; [Insee, 2025](https://www.insee.fr/fr/statistiques/2830244) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 26 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Le nombre d'heures travaillées par an n'a fait que décroître depuis 60 ans** (`legendre-a-nous-maintenant-a060`, travail-salaires ; preuve : officielle)
  - Réalité : La durée annuelle effective du travail a baissé de 350 heures (-17 %) entre 1975 et 2003 en France métropolitaine, avec une baisse de 210 heures entre 1991 et 2003, et « n'évolue plus depuis » (Insee). Rexecode note qu'elle fluctue depuis 2005 autour de 1 670 h pour les salariés à temps complet (1 664 h en 2024).
  - La baisse sur longue période est réelle, mais elle s'arrête vers 2003 : « n'a fait que décroître depuis 60 ans » ignore vingt ans de stabilité. L'énoncé porte sur la durée par personne ; le volume total d'heures travaillées dépend aussi du nombre d'emplois, non examiné ici. La suite (« augmentation permanente des taux » de prélèvement) n'a pas été vérifiée.
  - Sources : [Insee, 2019-11](https://www.insee.fr/fr/statistiques/4238439?sommaire=4238781) ✓ ; [Rexecode, 2025-12](https://www.rexecode.fr/competitivite-croissance/documents-de-travail/la-duree-effective-du-travail-et-sa-quantite-en-france-et-en-europe-en-2024) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 31 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **La criminalité, sous toutes ses formes, augmente de façon quasi constante depuis 2008** (`legendre-a-nous-maintenant-a063`, securite-justice ; preuve : officielle)
  - Réalité : Les indicateurs divergent. Selon l'Insee (Sécurité et société, 2021), les vols enregistrés diminuent sur 2010-2019 (dont les vols avec violence) alors que les violences sexuelles enregistrées sont 2,4 fois plus nombreuses en 2019 qu'en 2010 ; les homicides, eux, ont baissé de 1 400 à 800 par an entre 2002 et 2009 puis sont à peu près stables (980 en 2024 selon le ministère de l'Intérieur). Aucune série SSMSI complète depuis 2008 n'a pu être ouverte.
  - La hausse des violences et des escroqueries enregistrées est réelle, mais « sous toutes ses formes » et « quasi constante » ne tiennent pas : les vols avec violence et d'autres vols ont reculé sur la période, les homicides sont stables, et les enquêtes de victimation montrent moins de violences physiques déclarées. Une partie de la hausse enregistrée tient à de meilleurs dépôts de plainte et à des changements de définition. Les statistiques 2008-2009 n'ont pas été comparées indicateur par indicateur.
  - Sources : [Insee, 2021-12](https://www.insee.fr/fr/statistiques/5763625?sommaire=5763633) ✓ ; [ICI (France Bleu), 2025](https://www.ici.fr/infos/societe/narcotrafic-110-morts-et-341-blesses-dans-des-violences-liees-au-trafic-de-drogue-en-france-en-2024-6210523) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 31 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **13 000 millionnaires français ont payé zéro impôt en 2025, a priori rien d'illégal** (`legendre-a-nous-maintenant-a011`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Une note du Sénat, fondée sur des données de Bercy (révélée en février 2026), compte 13 335 foyers redevables de l'IFI (patrimoine immobilier supérieur à 1,3 M€) dont l'impôt sur le revenu est nul ou négatif.
  - Le chiffre de l'ordre de 13 000 est juste, mais il concerne l'impôt sur le revenu seul (ces foyers paient d'autres impôts, dont l'IFI), le critère est un patrimoine immobilier de plus de 1,3 M€ et non un patrimoine total de 1 M€, et l'année de référence est 2024 (imposition des revenus 2024, selon le rapport du Sénat) et non 2025. « Zéro impôt » est donc une présentation excessive.
  - Sources : [Sénat, 2026](https://www.senat.fr/rap/r25-760/r25-7603.html) ✓ ; [franceinfo, 2026-02](https://www.franceinfo.fr/economie/impots/comment-expliquer-que-13-000-foyers-fiscaux-fortunes-ne-paient-aucun-impot-sur-le-revenu_7816325.html) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 14 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **À force de voter des budgets déficitaires depuis 45 ans, la mise sous tutelle du FMI apparaît comme une possibilité crédible, comme en Grèce** (`legendre-a-nous-maintenant-a087`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Le FMI conduit pour la France une mission de surveillance au titre de l'article IV (mai 2025), sans programme ni tutelle ; il note que la dette publique continuerait d'augmenter jusqu'en 2030 sans ajustement et recommande un ajustement budgétaire.
  - Le diagnostic d'une dette croissante est confirmé par le FMI, mais ses conclusions ne mentionnent ni programme ni tutelle : la comparaison avec la Grèce et le caractère « crédible » de la tutelle ne s'appuient sur aucun document officiel. Le chiffre de 45 ans est cohérent (déficits depuis 1975).
  - Sources : [FMI, 2025-05](https://www.imf.org/fr/news/articles/2025/05/22/cs-france-2025) ?
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 8 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)

## sous-estime (1)

- **Le système éducatif a un coût global de 65 milliards d'euros** (`legendre-a-nous-maintenant-a079`, ecole ; preuve : officielle)
  - Réalité : La mission budgétaire « Enseignement scolaire » représente 64,49 Md€ de crédits de paiement hors pensions (PLF 2026), et 89,64 Md€ avec pensions. La dépense intérieure d'éducation, tous financeurs et tous niveaux, est estimée à 197,1 Md€ en 2024.
  - Le chiffre de 65 Md€ correspond au budget de l'État pour l'enseignement scolaire hors pensions, pas au coût global du système éducatif : il exclut les pensions, l'enseignement supérieur, les collectivités territoriales (45,4 Md€) et les ménages. Au sens de « coût global », l'écart est d'environ 132 Md€ avec la DIE. Lu comme budget de la seule mission scolaire hors pensions, il est exact.
  - Sources : [Sénat, 2025-11](https://www.senat.fr/rap/l25-139-313/l25-139-313_mono.html) ✓ ; [Insee, 2025-11](https://www.insee.fr/fr/statistiques/8612572?sommaire=8612596) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 36 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)

## approximatif (14)

- **Avec un taux de chômage de 8 %, la France dispose déjà de 2 millions de personnes en recherche d'un emploi** (`legendre-a-nous-maintenant-a073`, travail-salaires ; preuve : officielle)
  - Réalité : Au troisième trimestre 2026, le taux de chômage au sens du BIT est de 8,2 % (Insee, publié le 10/11/2026), soit environ 2,63 millions de chômeurs selon la presse reprenant l'Insee, ce qui correspond à une population active d'environ 32 millions.
  - Le taux de 8 % est exact à l'arrondi près. Le nombre de 2 millions est inférieur d'environ 0,6 million à l'estimation de 2,63 millions : 2 millions correspondrait à 8 % d'environ 25 millions d'actifs. Il est juste comme minimum (« déjà »), pas comme effectif. Le nombre de chômeurs n'a pas été relu sur la page Insee ; seul le taux l'a été.
  - Sources : [Insee, 2026-11](https://www.insee.fr/fr/statistiques/2532173) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 34 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **La France compte près de 300 000 fonctionnaires des forces de l'ordre : 250 000 policiers et gendarmes, 25 000 policiers municipaux, 20 000 gendarmes mobiles (CRS)** (`legendre-a-nous-maintenant-a062`, securite-justice ; preuve : officielle)
  - Réalité : Le plafond d'emplois 2024 est de 151 959 ETPT pour la police nationale et 102 626 ETPT pour la gendarmerie nationale (soit environ 254 600 ETPT, PLF 2024). Les policiers municipaux sont environ 28 800 fin 2024 (28 846 selon La Gazette des communes d'après le ministère de l'Intérieur, page non ouverte : accès refusé). Le Sénat ne donne pas d'effectif chiffré des CRS ni des gendarmes mobiles.
  - 250 000 + 25 000 + 20 000 = 295 000 : l'addition est juste et l'ordre de grandeur de 250 000 policiers et gendarmes correspond au plafond d'emplois 2024 (environ 254 600). Trois réserves : les gendarmes mobiles font partie de la gendarmerie nationale, donc déjà comptés dans les 250 000 (double compte probable) ; les CRS relèvent de la police nationale, pas de la gendarmerie mobile ; les policiers municipaux sont des agents des communes, sous l'autorité du maire, et non du ministre de l'Intérieur. Sans le double compte, le total serait plutôt de l'ordre de 280 000 à 285 000. Chiffres non daté dans le manifeste ; l'effectif des gendarmes mobiles (20 000) n'a pas pu être confirmé en ligne.
  - Sources : [Sénat, 2023-11](https://www.senat.fr/rap/l23-128-329-1/l23-128-329-1_mono.html) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 31 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Le trafic de drogue est responsable d'une partie importante des délits et des violences constatés** (`legendre-a-nous-maintenant-a064`, securite-justice ; preuve : presse ou autre)
  - Réalité : Selon le ministère de l'Intérieur, les violences liées au narcotrafic ont fait 110 morts et 341 blessés en 2024, pour 980 homicides au total en France (environ 11 %). L'OCLCO estime que 80 à 90 % des règlements de comptes entre délinquants sont liés aux stupéfiants (déclaration rapportée par la presse, non vérifiée à la source).
  - L'affirmation est vague et sans chiffre. Elle est plausible pour les règlements de comptes et les homicides entre délinquants, mais le trafic ne représente qu'environ 11 % de l'ensemble des homicides et aucune donnée officielle ouverte ne mesure sa part dans l'ensemble des délits et violences constatés. Les infractions à la législation sur les stupéfiants sont en outre elles-mêmes des délits enregistrés.
  - Sources : [ICI (France Bleu), 2025](https://www.ici.fr/infos/societe/narcotrafic-110-morts-et-341-blesses-dans-des-violences-liees-au-trafic-de-drogue-en-france-en-2024-6210523) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 31 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Une prise en charge de la santé à reste à charge nul n'existe que dans de très rares pays** (`legendre-a-nous-maintenant-a016`, sante ; preuve : officielle)
  - Réalité : Dans l'Union européenne, le reste à charge est en moyenne de 14,8 % de la dépense courante de santé au sens international (DCSi) ; la France, à 10,2 % de la DCSi en 2024, est parmi les pays au plus faible reste à charge, derrière le Luxembourg et la Croatie (DREES, 2025).
  - Le constat qu'un reste à charge nul est rare est cohérent avec les données : aucun pays de l'UE n'est à 0 % dans la comparaison de la DREES, et la France n'y est pas non plus (cf. a015). La formule « très rares pays » n'est pas chiffrée ; je n'ai pas trouvé de liste officielle de pays à reste à charge nul, ni pour ni contre.
  - Sources : [DREES, 2025-09](https://drees.solidarites-sante.gouv.fr/publications-communique-de-presse-infographie-documents-de-reference/250930-Panorama-d%C3%A9penses-de-sant%C3%A9) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 15 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Neuf millions d'arrêts en 2025 représentent une charge de 14 milliards pour l'assurance maladie** (`legendre-a-nous-maintenant-a031`, sante ; preuve : officielle)
  - Réalité : Selon les sources consultées, les IJ maladie du régime général atteignent près de 11,3 Md€ en 2025 (Direction de la Sécurité sociale) ; un rapport commandé par le gouvernement donne 12,1 Md€ en 2025 contre 7,7 Md€ en 2016. Un chiffre de 17,9 Md€ (IJ hors fonction publique, maladie et AT-MP) est cité dans un dossier de presse du ministère de la Santé d'avril 2026 que je n'ai pas pu ouvrir.
  - Le chiffre de 14 Md€ se situe entre les montants de 11,3 à 12,1 Md€ (arrêts maladie seuls) et 17,9 Md€ (périmètre plus large) selon le périmètre retenu ; je n'ai trouvé aucune source qui donne exactement 14 Md€. Le nombre de 9 millions d'arrêts correspond à 9,1 millions d'arrêts indemnisés en 2024 d'après un dossier du ministère non ouvert ; je n'ai pas de chiffre 2025 vérifié. Bon ordre de grandeur, périmètre non précisé.
  - Sources : [Direction de la Sécurité sociale (évaluation), 2025](https://evaluation.securite-sociale.fr/home/maladie/2121-dynamique-des-indemnites-jo.html) ✓ ; [Echos Plus (rapport commandé par le gouvernement), 2026-09](https://echosplus.com/2026/09/24/arrets-maladie-un-rapport-propose-de-redistribuer-la-facture-entre-secu-et-employeurs/) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 22 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **1.200.000 personnes (820 000 enseignants et 380 000 personnels administratifs) sont rémunérées par l'État pour faire fonctionner le système éducatif** (`legendre-a-nous-maintenant-a078`, ecole ; preuve : officielle)
  - Réalité : Rentrée 2024, 1,2 million de personnes sont rémunérées par le ministère de l'Éducation nationale au titre de l'enseignement scolaire ; 712 806 enseignants du public et 139 946 du privé sous contrat, soit environ 852 750 enseignants, et environ 70 % des personnels (Sénat, PLF 2026, d'après la DEPP).
  - Le total de 1,2 million est conforme. La répartition diffère : environ 853 000 enseignants (public et privé) contre 820 000 annoncés, et donc environ 350 000 autres personnels contre 380 000. Les 820 000 + 380 000 additionnent bien 1,2 million. Le chiffre ne couvre pas l'enseignement supérieur. Je n'ai pas pu lire le détail des personnels non enseignants dans le Panorama DEPP (PDF illisible), la répartition fine reste donc déduite par différence.
  - Sources : [Sénat, 2025-11](https://www.senat.fr/rap/l25-139-313/l25-139-313_mono.html) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 36 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **La France a dégringolé à la 24ème place dans les différents classements mondiaux, dominés désormais par les pays asiatiques** (`legendre-a-nous-maintenant-a080`, ecole ; preuve : presse ou autre)
  - Réalité : Dans PISA 2022 (81 pays et économies), la France est 26e en mathématiques, 28e en compréhension de l'écrit et 26e en sciences ; ses scores sont proches de la moyenne OCDE mais les plus bas qu'elle ait mesurés (OCDE).
  - Aucun classement consulté ne place la France 24e : les rangs PISA 2022 sont 26e, 28e et 26e, soit un ordre de grandeur voisin. La baisse des scores est avérée, notamment en mathématiques depuis 2018. Les « différents classements » ne sont pas précisés, d'autres enquêtes (PIRLS 2021 : score stable à 514, sous la moyenne européenne de 527) donnent d'autres résultats. Le rang n'est pas un indicateur statistiquement précis (l'OCDE donne des fourchettes). La source primaire OCDE n'a pas pu être ouverte (403 et PDF illisible) ; l'extrait vient d'une analyse de Telos.
  - Sources : [Telos, 2023-12](https://www.telos-eu.com/fr/societe/pisa-2022-ou-en-est-la-france.html) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 36 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Le Baccalauréat est réussi par 96 % des élèves et n'est donc plus significatif** (`legendre-a-nous-maintenant-a081`, ecole ; preuve : presse ou autre)
  - Réalité : Session 2025 : taux de réussite définitif de 91,6 % tous baccalauréats confondus (682 000 admis). Par voie : 96,2 % en général, 90,9 % en technologique, 83,9 % en professionnel (DEPP, note 26.05).
  - Le chiffre de 96 % ne correspond qu'au bac général (96,2 %) ; tous baccalauréats, le taux est de 91,6 %, ce qui laisse penser à une présentation favorable à la thèse. Verdict limité à « approximatif » car les notes DEPP (education.gouv.fr) n'ont pu être ouvertes (403 ou PDF illisible) ; les chiffres viennent d'une dépêche qui les reprend. La conclusion (« plus significatif ») est une appréciation, qui n'est pas vérifiable par les données.
  - Sources : [AEF info, 2026-02](https://www.aefinfo.fr/depeche/746433-une-legere-hausse-de-la-reussite-au-baccalaureat-2025-une-quasi-stabilite-pour-le-dnb-resultats-definitifs-depp) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 36 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Nous dépensons annuellement 150 milliards de plus que ce que nous générons, somme empruntée sur les marchés** (`legendre-a-nous-maintenant-a008`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Le déficit public 2025 est de 152,5 Md€ (5,1 % du PIB, Insee, mai 2026, France entière, administrations publiques).
  - Le montant correspond au déficit. La formulation « de plus que ce que nous générons comme richesse » est imprécise : le déficit est l'écart entre dépenses et recettes publiques, pas entre dépenses et PIB (les dépenses publiques représentent environ 57 % du PIB).
  - Sources : [Insee, 2026-05](https://www.insee.fr/fr/statistiques/8997691) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 14 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Les intérêts de la dette représentent 80 milliards d'euros par an** (`legendre-a-nous-maintenant-a010`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : La charge d'intérêts des administrations publiques est d'environ 65 Md€ en 2025 selon l'Insee (+6,5 Md€, +11,2 % sur 2024) ; elle est prévue à environ 79 Md€ en 2026 (PLF 2027, d'après un site spécialisé).
  - 80 Md€ correspond à la prévision 2026 et non au dernier chiffre constaté (2025, environ 65 Md€) : le chiffre est exact pour 2026 mais arrondi au-dessus du constaté. Le périmètre est celui des administrations publiques ; pour l'État seul, la charge budgétaire 2026 est de 58 Md€.
  - Sources : [Insee, 2026-05](https://www.insee.fr/fr/statistiques/8997691) ✓ ; [Renseignement Économique, 2026](https://renseignementeconomique.fr/la-charge-d-interets-de-la-dette-francaise-depassera-100-milliards-des-2028-selon-le-plf-2027) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 14 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **La plupart des aides d'État ne font l'objet d'aucune étude d'impact** (`legendre-a-nous-maintenant-a012`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Le rapport de la commission d'enquête du Sénat (juillet 2025) constate un suivi et une évaluation des aides aux entreprises encore insuffisants : les dépenses fiscales en faveur des entreprises ne font pas l'objet d'une évaluation systématique.
  - Le constat d'une évaluation lacunaire tient, mais « aucune étude d'impact » est plus absolu que « pas d'évaluation systématique » : certaines aides sont évaluées (l'aide à l'apprentissage l'a été par la Cour des comptes en 2023). Le champ du rapport est celui des aides aux entreprises, pas de toutes les aides d'État.
  - Sources : [Sénat, 2025-07](https://www.senat.fr/rap/r24-808-1/r24-808-1.html) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 14 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Le contrôle de l'efficacité des aides est la recommandation conjointe de la Cour des Comptes et du Sénat** (`legendre-a-nous-maintenant-a013`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Le Sénat (commission d'enquête, juillet 2025) recommande des évaluations et une étude d'impact des aides aux entreprises ; la Cour des comptes a de son côté évalué certaines aides (apprentissage, 2023). Aucun document commun aux deux institutions n'a été trouvé.
  - Les deux institutions vont dans le même sens, mais il s'agit de travaux distincts et non d'une recommandation conjointe ; la source citée est donc déformée.
  - Source citée par le candidat : **deformee**
  - Sources : [Sénat, 2025-07](https://www.senat.fr/rap/r24-808-1/r24-808-1.html) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 15 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Les finances françaises ont accumulé une dette de 3000 milliards d'euros** (`legendre-a-nous-maintenant-a045`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : La dette publique est de 3 460,5 Md€ fin 2025 (Insee, mai 2026), contre 3 306,1 Md€ fin 2024.
  - 3 000 Md€ sous-estime d'environ 13 % le niveau actuel ; ce chiffre correspond à un niveau plus ancien. Il diffère aussi des 3 500 Md€ donnés par le même document (a009).
  - Sources : [Insee, 2026-05](https://www.insee.fr/fr/statistiques/8997691) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 26 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Cour des Comptes et Sénat : recommandation conjointe de s'assurer de l'efficacité des aides d'État** (`legendre-a-nous-maintenant-c003`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : La commission d'enquête du Sénat (juillet 2025) recommande une étude d'impact et des évaluations des aides aux entreprises ; la Cour des comptes a évalué certaines aides, sans document commun aux deux institutions.
  - Même orientation, mais deux travaux séparés et non une recommandation conjointe ; la formule « aucune étude d'impact » est plus forte que « pas d'évaluation systématique » (voir a012).
  - Source citée par le candidat : **deformee**
  - Sources : [Sénat, 2025-07](https://www.senat.fr/rap/r24-808-1/r24-808-1.html) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 15 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)

## exact (4)

- **Sur les 45 dernières années, tous les budgets annuels ont été votés déficitaires** (`legendre-a-nous-maintenant-a007`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Le budget de l'État est en déficit chaque année depuis 1975 (dernier équilibre en 1974), soit 51 exercices consécutifs ; l'Insee donne aussi un déficit des administrations publiques de 5,1 % du PIB en 2025.
  - La période de 45 ans est incluse dans la série réelle, plus longue (depuis 1975). Le constat est donc juste, et même prudent. Périmètre : budget de l'État (lois de finances) ; pour l'ensemble des administrations publiques la série est aussi déficitaire sur cette période hors cas isolés de la comptabilité nationale.
  - Sources : [Ingefii, 2025](https://ingefii.fr/1974-le-dernier-budget-a-l-equilibre-de-la-france/) ✓ ; [Insee, 2026-05](https://www.insee.fr/fr/statistiques/8997691) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 13 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf) ; corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 8 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **La dette globale est de 3500 milliards d'euros** (`legendre-a-nous-maintenant-a009`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : La dette publique au sens de Maastricht est de 3 460,5 Md€ fin 2025, soit 115,7 % du PIB (Insee, mai 2026).
  - 3 500 est un arrondi à 1 % près de 3 460,5. Périmètre : dette brute des administrations publiques.
  - Sources : [Insee, 2026-05](https://www.insee.fr/fr/statistiques/8997691) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 14 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **L'économie française produit annuellement une richesse évaluée à 3 000 milliards d'euros (PIB)** (`legendre-a-nous-maintenant-a026`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Le PIB 2025 est de 2 991,1 Md€ courants (Insee, mai 2026).
  - Arrondi à moins de 0,5 %.
  - Sources : [Insee, 2026-05](https://www.insee.fr/fr/statistiques/8996855) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 19 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Le déficit, à fin 2025, s'établit à 5 % du PIB, soit environ 150 milliards** (`legendre-a-nous-maintenant-a027`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Déficit public 2025 : 152,5 Md€, soit 5,1 % du PIB (Insee, mai 2026).
  - 5 % de 3 000 Md€ = 150 Md€, cohérent avec le chiffre officiel aux arrondis près.
  - Sources : [Insee, 2026-05](https://www.insee.fr/fr/statistiques/8997691) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 19 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)

## invérifiable (9)

- **Les arrêts maladie ont augmenté de 30 % sur les dix dernières années** (`legendre-a-nous-maintenant-a030`, sante ; preuve : officielle)
  - Réalité : Je n'ai pas trouvé de série officielle du nombre d'arrêts maladie sur dix ans. Les dépenses d'indemnités journalières (IJ) maladie du régime général sont passées de 6,8 Md€ en 2014 à 11,3 Md€ en 2025 (Sécurité sociale, évaluation), soit une hausse de montant d'environ 66 %, qui mêle volume, salaires et prix.
  - Le candidat parle d'arrêts sans préciser s'il s'agit du nombre ou des dépenses ; le pourcentage de 30 % ne correspond à aucune série trouvée. La hausse de montant des IJ est supérieure à 30 % sur la période, mais elle n'est pas comparable à une hausse du nombre d'arrêts. Une hausse du nombre d'arrêts de 10 % entre 2019 et 2024 apparaît dans un dossier du ministère de la Santé que je n'ai pas pu ouvrir (page inaccessible) : non utilisée comme preuve.
  - Sources : [Direction de la Sécurité sociale (évaluation), 2025](https://evaluation.securite-sociale.fr/home/maladie/2121-dynamique-des-indemnites-jo.html) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 22 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Les Français(es) sont les plus gros consommateurs de médicaments en Europe** (`legendre-a-nous-maintenant-a032`, sante ; preuve : aucune)
  - Réalité : Je n'ai pas pu ouvrir de page officielle récente comparant la consommation de médicaments entre pays européens (les pages de l'OCDE ont renvoyé une erreur 403 ou un PDF illisible). Les résultats de recherche indiquent que la France serait au-dessus de la moyenne de l'UE en dépense de pharmacie de ville (environ 560 € contre 510 € par habitant en 2023, profil de santé OCDE), mais ce passage n'a pas pu être relu.
  - Le critère n'est pas précisé (volume, valeur, classes de médicaments) et aucune source ouverte ne permet de classer la France. Aucun extrait n'a pu être recopié : le verdict reste invérifiable plutôt que d'être fondé sur un résumé de recherche.
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 23 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Il n'y a pas besoin de 15 années pour apprendre à lire et à écrire, les techniques d'apprentissage ayant énormément progressé** (`legendre-a-nous-maintenant-a082`, ecole ; preuve : aucune)
  - Réalité : Aucune donnée officielle ne fixe une durée nécessaire pour apprendre à lire et à écrire ni ne mesure un progrès global des techniques d'apprentissage. Les évaluations disponibles (PIRLS 2021 : 514 points pour la France, contre 527 pour la moyenne européenne) mesurent les acquis, pas la durée nécessaire.
  - L'affirmation relève d'un jugement sur la pédagogie. Recherche effectuée : évaluations internationales et nationales de lecture (PIRLS, DEPP) ; aucune ne permet de trancher sur la durée nécessaire.
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 36 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **La seule activité capable de procurer des montants suffisants pour équilibrer l'État Providence est la finance internationale** (`legendre-a-nous-maintenant-a061`, finances-publiques-fiscalite ; preuve : aucune)
  - Réalité : Aucune donnée officielle ne désigne la finance internationale comme seule base fiscale capable de couvrir le déficit (152,5 Md€ en 2025).
  - Affirmation d'ordre qualitatif et comparative (« seule activité ») sans montant ni source ; aucune étude de rendement d'une taxation de la finance internationale n'a été trouvée pour la trancher.
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 31 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Le modèle de gouvernance d'À Nous Maintenant garantira la justesse et l'équité des efforts demandés** (`legendre-a-nous-maintenant-a092`, finances-publiques-fiscalite ; preuve : aucune)
  - Réalité : Prévision sur l'effet d'un dispositif de gouvernance non encore appliqué ; aucune donnée ni évaluation indépendante n'existe.
  - Une garantie d'équité ne peut être établie ni infirmée par des données ; elle dépend du modèle décrit et de sa mise en œuvre.
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 17 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **La très faible croissance actuelle repose sur l'augmentation de la dette, qui permet aussi de la rembourser** (`legendre-a-nous-maintenant-a093`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Le PIB a progressé de 0,8 % en volume en 2025 pour un déficit public de 5,1 % du PIB et une dette en hausse de 154,4 Md€ (Insee).
  - La croissance est faible et la dette augmente, mais le lien causal (la croissance « repose » sur la dette, qui permettrait de la rembourser) n'est pas mesuré par les sources officielles trouvées ; l'ordre de grandeur des données est cohérent avec l'idée d'un soutien par le déficit, sans le démontrer.
  - Sources : [Insee, 2026-05](https://www.insee.fr/fr/statistiques/8996855) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 20 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Équilibre par des réductions de versements de l'État (santé, chômage, social, niches, aides aux entreprises), sans taxes supplémentaires** (`legendre-a-nous-maintenant-c001`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Le déficit à résorber est de 152,5 Md€ (5,1 % du PIB) en 2025 (Insee) ; le programme ne chiffre aucune des réductions.
  - Sans montant par mesure, ni l'ordre de grandeur ni la couverture du déficit ne peuvent être établis. Le « sans taxes supplémentaires » est contredit par c002 (hausse d'impôts sur les hauts revenus).
  - Sources : [Insee, 2026-05](https://www.insee.fr/fr/statistiques/8997691) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 14 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Hausse d'impôts limitée aux hauts revenus et forte réduction de l'optimisation fiscale et de l'évasion** (`legendre-a-nous-maintenant-c002`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Aucun montant de recettes n'est annoncé ; l'écart à combler est de 152,5 Md€ en 2025 (Insee).
  - Pas de taux, d'assiette ni de rendement : impossible d'estimer même l'ordre de grandeur. La mesure s'oppose à l'engagement de c001 de ne pas créer de taxes supplémentaires.
  - Sources : [Insee, 2026-05](https://www.insee.fr/fr/statistiques/8997691) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 14 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)
- **Taxation de la finance internationale et limitation des montants perdus dans les paradis fiscaux** (`legendre-a-nous-maintenant-c005`, finances-publiques-fiscalite ; preuve : officielle)
  - Réalité : Aucun montant ni taux n'est donné ; le déficit à couvrir est de 152,5 Md€ en 2025 (Insee).
  - Sans assiette ni taux, le rendement ne peut pas être calculé, même en ordre de grandeur.
  - Sources : [Insee, 2026-05](https://www.insee.fr/fr/statistiques/8997691) ✓
  - Programme : corpus/6-divers/legendre-a-nous-maintenant/manifeste-64-pourcent.md, p. 31 (https://docs.google.com/document/d/1G4dUZaI20umZghEgSgRGCQeiWDJ2fiwhLZvtUK7hofc/export?format=pdf)

