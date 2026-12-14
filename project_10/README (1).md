# Le quartet d'Anscombe : limites des statistiques résumées

## Objectif

Comparer quatre sous-ensembles de données (`dataset` `I`, `II`, `III`, `IV`) qui partagent des statistiques descriptives quasi identiques (moyenne, variance, corrélation), mais révèlent des structures visuelles totalement différentes.

## Jeu de données

- **Fichier :** `anscombe.csv`
- **Dimensions :** 44 lignes × 3 colonnes

| Colonne     | Type      | Description                                                                       |
| :---------- | :-------- | :-------------------------------------------------------------------------------- |
| `dataset` | `str`   | Identifiant du sous-ensemble (`I`, `II`, `III` ou `IV`, 11 points chacun) |
| `x`       | `float` | Coordonnée horizontale (variable explicative)                                    |
| `y`       | `float` | Coordonnée verticale (variable mesurée)                                         |

## Posture de Data Scientist & Exploration libre

Vous êtes dans la peau d'un(e) **Data Scientist**. Il n'y a **ni bonne ni mauvaise réponse** : vous êtes libre d'explorer ce jeu de données comme vous le souhaitez pour en extraire des *insights* pertinents (statistiques descriptives, regroupements `groupby`, régressions, visualisations).

## Architecture logicielle & Livrables attendus

1. **Module réutilisable (`utils.py`) :**

   - Définissez des **constantes** utiles (chemins, noms des sous-ensembles).
   - Écrivez des **fonctions générales** réutilisables (calcul de moyenne, écart-type, corrélation, régression linéaire simple, détection d'écarts, jointures/`merge` si pertinent).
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

- Vérifiez numériquement (via `groupby("dataset")`) que les moyennes, variances et corrélations de `x` et `y` sont quasiment identiques pour les 4 groupes.
- Tracez les 4 nuages de points avec leur droite de régression : que révèle chaque groupe (`I`, `II`, `III`, `IV`) ?
- Que se passe-t-il si l'on retire la valeur atypique du groupe `III` ou `IV` ?
