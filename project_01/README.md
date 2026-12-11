# Analyse biométrique des manchots de Palmer

## Objectif

Explorer les dimensions du bec (`bill_length_mm`, `bill_depth_mm`), la longueur des nageoires (`flipper_length_mm`) et la masse corporelle (`body_mass_g`) selon les espèces (`species`) et les îles (`island`), à l'aide de Pandas, Matplotlib et Seaborn.

## Jeu de données

- **Fichier :** `penguins.csv`
- **Dimensions :** 344 lignes × 7 colonnes

| Colonne | Type | Description |
| :--- | :--- | :--- |
| `species` | `str` | Espèce de manchot (`Adelie`, `Chinstrap`, `Gentoo`) |
| `island` | `str` | Île d'observation dans l'archipel Palmer (`Torgersen`, `Biscoe`, `Dream`) |
| `bill_length_mm` | `float` | Longueur du bec en millimètres (2 valeurs manquantes) |
| `bill_depth_mm` | `float` | Hauteur/profondeur du bec en millimètres (2 valeurs manquantes) |
| `flipper_length_mm` | `float` | Longueur des nageoires en millimètres (2 valeurs manquantes) |
| `body_mass_g` | `float` | Masse corporelle en grammes (2 valeurs manquantes) |
| `sex` | `str` | Sexe du manchot (`MALE`, `FEMALE` ; 11 valeurs manquantes) |

## Posture de Data Scientist & Exploration libre

Vous êtes dans la peau d'un(e) **Data Scientist**. Il n'y a **ni bonne ni mauvaise réponse** : vous êtes libre d'explorer ce jeu de données comme vous le souhaitez pour en extraire des *insights* pertinents (statistiques descriptives, regroupements `groupby`, corrélations, visualisations).

## Architecture logicielle & Livrables attendus

1. **Module réutilisable (`utils.py`) :**
   - Définissez des **constantes** utiles (chemins, colonnes numériques/catégorielles, seuils).
   - Écrivez des **fonctions générales** réutilisables (nettoyage, gestion des valeurs manquantes, calcul de métriques, filtrage, jointures/`merge` si pertinent).
   - Implémentez une classe **`DatasetExplorer`** qui encapsule le chargement du CSV, les statistiques descriptives, les regroupements (`groupby`) et la préparation des données.
   - *Astuce : concevez `utils.py` pour qu'il soit réutilisable sur d'autres projets.*

2. **Notebook Jupyter (`notebook.ipynb`) :**
   - **Importez** votre module `utils` et instanciez `DatasetExplorer`.
   - Gardez un notebook **propre et lisible** : il ne doit contenir que les appels à vos outils, vos **observations rédigées** (cellules Markdown) et vos **graphiques** (Matplotlib / Seaborn).
   - *Plusieurs projets peuvent être regroupés dans un même notebook grâce à `utils.py`.*

3. **Tests unitaires (`test_utils.py`) :**
   - Écrivez une suite de tests avec `pytest` pour valider vos fonctions et les méthodes de `DatasetExplorer` (gestion des `NaN`, résultats d'agrégation, types de retour, cas limites comme un `DataFrame` vide ou une colonne manquante).

4. **Bonnes pratiques :**
   - Code clair, conforme à la PEP 8, avec *docstrings* et *type hints*.
   - Structure Git propre avec des messages de commit explicites.

## Pistes d'exploration (exemples)

- Quelle espèce possède en moyenne les plus grandes nageoires (`flipper_length_mm`) ou la plus forte masse corporelle (`body_mass_g`) ?
- Existe-t-il un dimorphisme sexuel (`sex`) observable sur les dimensions du bec ou le poids ?
- Certaines espèces sont-elles exclusives à une île (`island`) ?
