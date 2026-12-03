# Poids retenus pour prioriser les vérifications

Priorité d'une unité (un candidat x un thème) = moyenne des intentions de vote du candidat x poids du thème.

## Candidats

Moyenne des intentions de vote au premier tour : `sondages.csv` (source et date dans le fichier). Candidat absent des sondages : 0.5 (la plus petite moyenne observée).

| Candidat | Poids | Sondé |
|---|---|---|
| Marine Le Pen | 34.0 | oui |
| Jean-Luc Mélenchon | 17.3 | oui |
| Édouard Philippe | 14.6 | oui |
| Raphaël Glucksmann | 11.9 | oui |
| Gabriel Attal | 8.9 | oui |
| David Lisnard | 7.9 | oui |
| Bruno Retailleau | 7.3 | oui |
| Éric Zemmour | 3.7 | oui |
| Marine Tondelier | 3.0 | oui |
| Fabien Roussel | 2.2 | oui |
| Nicolas Dupont-Aignan | 2.1 | oui |
| Dominique de Villepin | 2.0 | oui |
| Natacha Polony | 1.5 | oui |
| Nathalie Arthaud | 0.8 | oui |
| Anasse Kazib | 0.5 | non |
| Selma Labib | 0.5 | non |
| Delphine Batho | 0.5 | non |
| Karim Bouamrane | 0.5 | oui |
| Bernard Cazeneuve | 0.5 | non |
| Antoine Mikolajczak | 0.5 | non |
| François Ruffin | 0.5 | non |
| Olivier Becht | 0.5 | non |
| Florian Philippot | 0.5 | non |
| François Asselineau | 0.5 | non |
| Juan Branco | 0.5 | non |
| Joël Chevé | 0.5 | non |
| Christian Collovati | 0.5 | non |
| Clara Egger | 0.5 | non |
| Francis Lalanne | 0.5 | non |
| Jean Lassalle | 0.5 | non |
| Jean-François Legendre | 0.5 | non |
| Mira Markovic | 0.5 | non |
| Benoît Mathieu | 0.5 | non |
| Manolo Mlekuz | 0.5 | non |
| Erwan Rohou | 0.5 | non |
| Serge Tinland | 0.5 | non |

## Thèmes

Somme des parts de Français citant les enjeux rattachés au thème parmi les 3 à régler le plus rapidement (Ifop, 9-12 novembre 2026, 2 006 personnes ; `enjeux.csv`, PDF dans `sources/`). Thème rattaché à aucun enjeu : 2.0 (le plus petit poids observé).

| Thème | Poids |
|---|---|
| travail-salaires | 58 |
| securite-justice | 36 |
| sante | 30 |
| finances-publiques-fiscalite | 23 |
| ecole | 23 |
| immigration | 22 |
| protection-sociale | 18 |
| retraites | 14 |
| energie-climat | 11 |
| environnement-biodiversite | 11 |
| egalite-droits-libertes | 11 |
| entreprises-industrie | 10 |
| institutions-democratie | 8 |
| logement | 7 |
| defense | 7 |
| etat-services-publics | 7 |
| agriculture-alimentation | 6 |
| europe-international | 3 |
| enseignement-superieur-recherche | 2 |
| famille-enfance | 2 |
| transports | 2 |
| numerique-ia | 2 |
| outre-mer | 2 |
| territoires-ruralite | 2 |
| culture-medias-sport | 2 |
| autre | 2 |

## File (637 unités)

Les 40 premières unités ; la liste complète est dans `file.csv`.

| Rang | Unité | Priorité | Éléments | Part cumulée |
|---|---|---|---|---|
| 1 | le-pen-rn/travail-salaires | 1972.0 | 17 | 4.9 % |
| 2 | le-pen-rn/securite-justice | 1224.0 | 3 | 8.0 % |
| 3 | le-pen-rn/sante | 1020.0 | 6 | 10.6 % |
| 4 | melenchon-lfi/travail-salaires | 1003.4 | 12 | 13.1 % |
| 5 | philippe-horizons/travail-salaires | 846.8 | 3 | 15.2 % |
| 6 | le-pen-rn/budget | 782.0 | 9 | 17.2 % |
| 7 | le-pen-rn/ecole | 782.0 | 2 | 19.1 % |
| 8 | le-pen-rn/finances-publiques-fiscalite | 782.0 | 43 | 21.1 % |
| 9 | le-pen-rn/immigration | 748.0 | 6 | 23.0 % |
| 10 | glucksmann-place-publique-ps/travail-salaires | 690.2 | 5 | 24.7 % |
| 11 | melenchon-lfi/securite-justice | 622.8 | 6 | 26.3 % |
| 12 | le-pen-rn/protection-sociale | 612.0 | 3 | 27.8 % |
| 13 | philippe-horizons/securite-justice | 525.6 | 8 | 29.1 % |
| 14 | melenchon-lfi/sante | 519.0 | 57 | 30.4 % |
| 15 | attal-renaissance/travail-salaires | 516.2 | 21 | 31.7 % |
| 16 | le-pen-rn/retraites | 476.0 | 7 | 32.9 % |
| 17 | lisnard-nouvelle-energie/travail-salaires | 458.2 | 12 | 34.0 % |
| 18 | philippe-horizons/sante | 438.0 | 1 | 35.1 % |
| 19 | glucksmann-place-publique-ps/securite-justice | 428.4 | 3 | 36.2 % |
| 20 | retailleau-les-republicains/travail-salaires | 423.4 | 72 | 37.3 % |
| 21 | melenchon-lfi/budget | 397.9 | 2 | 38.3 % |
| 22 | melenchon-lfi/ecole | 397.9 | 10 | 39.3 % |
| 23 | melenchon-lfi/finances-publiques-fiscalite | 397.9 | 57 | 40.3 % |
| 24 | melenchon-lfi/immigration | 380.6 | 1 | 41.2 % |
| 25 | le-pen-rn/energie-climat | 374.0 | 8 | 42.2 % |
| 26 | le-pen-rn/environnement-biodiversite | 374.0 | 3 | 43.1 % |
| 27 | glucksmann-place-publique-ps/sante | 357.0 | 4 | 44.0 % |
| 28 | le-pen-rn/entreprises-industrie | 340.0 | 24 | 44.9 % |
| 29 | philippe-horizons/budget | 335.8 | 3 | 45.7 % |
| 30 | philippe-horizons/ecole | 335.8 | 4 | 46.5 % |
| 31 | philippe-horizons/finances-publiques-fiscalite | 335.8 | 3 | 47.4 % |
| 32 | philippe-horizons/immigration | 321.2 | 5 | 48.2 % |
| 33 | attal-renaissance/securite-justice | 320.4 | 21 | 49.0 % |
| 34 | melenchon-lfi/protection-sociale | 311.4 | 31 | 49.8 % |
| 35 | lisnard-nouvelle-energie/securite-justice | 284.4 | 12 | 50.5 % |
| 36 | glucksmann-place-publique-ps/budget | 273.7 | 2 | 51.2 % |
| 37 | glucksmann-place-publique-ps/ecole | 273.7 | 1 | 51.9 % |
| 38 | glucksmann-place-publique-ps/finances-publiques-fiscalite | 273.7 | 11 | 52.5 % |
| 39 | le-pen-rn/institutions-democratie | 272.0 | 1 | 53.2 % |
| 40 | attal-renaissance/sante | 267.0 | 5 | 53.9 % |
