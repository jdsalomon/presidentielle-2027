# Consignes d'extraction des mesures

But : transformer les documents d'un candidat (`corpus/<bloc>/<candidat>/`) en **une liste exhaustive de ses mesures**, une par ligne, avec chiffres, source et catégories. Pas de comparaison ni de jugement à ce stade : on extrait fidèlement ce que dit le candidat.

## Fichier produit

`mesures/<bloc>/<candidat>.jsonl` : un objet JSON par ligne (UTF-8, pas de retour à la ligne à l'intérieur d'un objet). Le dossier et le nom reprennent ceux de `corpus/`, par exemple `mesures/3-centre/philippe-horizons.jsonl`.

```json
{"id": "philippe-horizons-001",
 "candidat": "Édouard Philippe",
 "categorie": "securite-justice",
 "categories_secondaires": ["numerique-ia"],
 "tags": ["narcotrafic", "reconnaissance faciale", "état d'exception"],
 "intitule": "Instaurer un « état d'urgence narco » dans les zones les plus touchées par le trafic",
 "detail": "Régime d'exception limité dans le temps et l'espace : interpellations de nuit à domicile, assignation à résidence, gardes à vue allongées, reconnaissance faciale ciblée, sous contrôle du juge.",
 "chiffres": [],
 "echeance": null,
 "instrument": null,
 "precision": "precise",
 "numero_officiel": "N°6",
 "citation": "Instaurer un « état d'urgence narco » dans les zones les plus touchées par le trafic.",
 "sources": [{"fichier": "corpus/3-centre/philippe-horizons/2026-11-livret-croire-en-nous-vol1.md", "page": 10}],
 "document_statut": "programme-2027"}
```

### Champs

| Champ | Contenu |
|---|---|
| `id` | `<dossier-candidat>-<numéro sur 3 chiffres>`, dans l'ordre de lecture |
| `candidat` | nom tel qu'il figure dans l'en-tête du corpus |
| `categorie` | **une** catégorie principale de la liste ci-dessous |
| `categories_secondaires` | 0 à 3 autres catégories de la liste |
| `tags` | 1 à 6 mots-clés libres, en minuscules, en français (ex. « smic », « nucléaire », « rsa », « droit du sol ») |
| `intitule` | la mesure en une phrase, au plus près des mots du candidat |
| `detail` | précisions utiles (modalités, publics, conditions), 1 à 3 phrases, sans rien ajouter qui ne soit dans la source ; chaîne vide `""` si la source n'ajoute rien à l'intitulé |
| `chiffres` | liste des chiffres de la mesure : `{"valeur": "30 000", "unite": "places de prison", "type": "cible", "objet": "places pour peines courtes"}`. `type` ∈ `cible`, `cout`, `economie`, `recette`, `montant`, `taux`, `effectif`, `duree`, `date`, `reference` (niveau actuel cité pour comparaison, « 18 mois aujourd'hui »), `autre`. Recopier la valeur telle qu'écrite (« 150 Md€ », « 2,5 % du PIB »). Une durée ou une date qui fait partie du contenu de la mesure (« contrôle tous les trois ans », « moratoire de cinq ans ») va ici ; le calendrier de mise en œuvre (« d'ici 2032 », « en 100 jours ») va dans `echeance` et n'est pas répété ici |
| `echeance` | calendrier annoncé (« dès 2027 », « en 100 jours », « sur le quinquennat », « d'ici 2032 »), sinon `null` |
| `instrument` | **seulement s'il est dit dans la source** : `constitution`, `referendum`, `loi`, `ordonnance`, `decret`, `budget`, `europe`, `negociation`, `autre` ; `null` sinon. S'il y en a plusieurs, prendre le premier de cette liste (une révision constitutionnelle par référendum : `constitution`) |
| `precision` | `chiffree` : au moins un chiffre ou montant (« 30 000 places de prison »). `precise` : action concrète identifiable sans chiffre (« supprimer le juge de l'application des peines », « lancer un plan IA pour les services publics »). `intention` : orientation sans action identifiable (« soutenir l'industrie automobile ») |
| `numero_officiel` | numéro donné par le candidat (« N°6 », « mesure 12 »), sinon `null`. Même mesure sous deux numéros : `"N°94, N°111"`. Mesure découpée en plusieurs lignes : chaque ligne garde le même numéro |
| `citation` | **extrait copié à l'identique** du fichier corpus (≤ 300 caractères), qui prouve la mesure. Ne pas reformuler. Les sauts de ligne peuvent être remplacés par des espaces. |
| `sources` | tous les endroits où la mesure apparaît, pages de synthèse comprises (priorités, sommaire) : `{"fichier": "corpus/…md", "page": N}`. `page` = numéro du marqueur `[page N]` du corpus (pas le numéro imprimé) ; `null` pour une page web |
| `document_statut` | `programme-2027`, ou `ancien` si le fichier source contient `REFERENCE-pas-2027` |

## Catégories (liste fermée)

| Slug | Couvre |
|---|---|
| `securite-justice` | police, délinquance, narcotrafic, terrorisme, justice, prisons, sécurité civile (pompiers, secours) |
| `immigration` | immigration, asile, nationalité, intégration, frontières |
| `finances-publiques-fiscalite` | dette, déficit, dépenses publiques, impôts, taxes, budget |
| `travail-salaires` | emploi, salaires, smic, temps de travail, droit du travail, pouvoir d'achat lié au salaire |
| `retraites` | âge, durée de cotisation, pensions, capitalisation |
| `protection-sociale` | chômage, RSA, minima sociaux, pauvreté, sécurité sociale, handicap, dépendance |
| `sante` | hôpital, médecine, accès aux soins, médicaments, prévention |
| `ecole` | école, collège, lycée, enseignants, programmes scolaires |
| `enseignement-superieur-recherche` | université, recherche, formation supérieure |
| `famille-enfance` | politique familiale, natalité, protection de l'enfance, jeunesse |
| `logement` | construction, loyers, propriété, hébergement |
| `entreprises-industrie` | entreprises, industrie, commerce, compétitivité, normes, réindustrialisation |
| `energie-climat` | énergie, nucléaire, renouvelables, électricité, climat, adaptation et risques climatiques (feux, inondations) |
| `environnement-biodiversite` | biodiversité, eau, pollution, déchets, condition animale |
| `agriculture-alimentation` | agriculture, pêche, alimentation, forêt |
| `transports` | transports, mobilités, routes, rail, automobile |
| `defense` | armées, service national, dissuasion, industrie de défense |
| `europe-international` | Union européenne, diplomatie, Ukraine, Proche-Orient, commerce international |
| `institutions-democratie` | Constitution, référendum, élections, Parlement, décentralisation institutionnelle |
| `etat-services-publics` | fonction publique, administration, simplification, opérateurs, services publics |
| `numerique-ia` | numérique, intelligence artificielle, plateformes, données |
| `outre-mer` | territoires ultramarins |
| `territoires-ruralite` | collectivités, maires, ruralité, aménagement du territoire, quartiers |
| `culture-medias-sport` | culture, patrimoine, médias, audiovisuel, sport |
| `egalite-droits-libertes` | discriminations, droits des femmes, LGBT, laïcité, libertés publiques, cultes |
| `autre` | ce qui ne rentre nulle part (à utiliser rarement) |

## Règles

1. **Lire en entier tous les fichiers** du candidat dans `corpus/<bloc>/<candidat>/` (sous-dossiers compris). Si un passage est illisible (OCR abîmé, tableau, graphique), ouvrir la page du PDF original (`fichier_original` dans l'en-tête) avec l'outil de lecture et lire l'image.
2. **Une mesure = une proposition distincte** que le candidat s'engage à mettre en œuvre, y compris les engagements de ne pas faire (« aucun nouvel impôt pendant cinq ans »). Ne pas extraire le diagnostic, les constats, les slogans ni la biographie. **Découpage** : une proposition (numérotée ou non) donne plusieurs lignes si elle regroupe des actions qui pourraient être adoptées séparément ; les modalités d'une même action restent ensemble dans `detail`.
3. **Doublons** : la même mesure présente dans plusieurs documents (livret + site, par exemple) donne **une seule** ligne, avec toutes ses sources.
4. **Fidélité** : n'ajouter aucune information absente des sources. Pas d'interprétation, pas d'évaluation. En cas de doute sur une catégorie, prendre la plus proche et ajouter les autres en secondaires.
5. **Exhaustivité** : mieux vaut une mesure de trop qu'une mesure oubliée. Quand le candidat numérote ses mesures, vérifier qu'aucun numéro ne manque (option `--numeros N` du validateur, N = dernier numéro).
6. **Ordre** : document principal d'abord, dans l'ordre de lecture ; une mesure venant d'un autre document se place après la section à laquelle elle se rattache. Les `id` se suivent dans l'ordre du fichier.
7. **Citation et OCR** : copier la citation depuis le fichier corpus, même s'il contient une faute d'OCR (corriger seulement dans `intitule` et `detail`, d'après le PDF). Un mot coupé en fin de ligne (« nue-» puis « propriété ») peut être recopié avec un espace.
8. **Documents anciens** (`REFERENCE-pas-2027`) : ne les extraire que si le candidat n'a rien publié pour 2027 sur le sujet, avec `document_statut: "ancien"`.
9. **Vérifier** avant de rendre : `python3 -I outils/valider_mesures.py mesures/<bloc>/<candidat>.jsonl [--numeros N]`. Le script contrôle le format, les catégories, les fichiers et pages cités, et retrouve chaque `citation` dans le corpus. Corriger jusqu'à zéro erreur.
