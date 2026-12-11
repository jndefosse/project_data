# Rythme cardiaque selon le régime et l'exercice

## Objectif

Examiner l'évolution de la fréquence cardiaque (`pulse`) selon le régime alimentaire (`diet`), le type d'activité physique (`activity_type`) et la durée d'effort (`duration`) sur un panel de participants (`participant_id`).

## Jeu de données

- **Fichier :** `exercise.csv`
- **Dimensions :** 90 lignes × 5 colonnes

| Colonne | Type | Description |
| :--- | :--- | :--- |
| `participant_id` | `int` | Identifiant unique du participant (30 participants suivis sur 3 durées) |
| `diet` | `str` | Régime alimentaire suivi (`low fat` = pauvre en graisses, `no fat` = sans graisses) |
| `pulse` | `int` | Fréquence cardiaque mesurée en battements par minute (bpm) |
| `duration` | `str` | Durée d'effort au moment de la mesure (`1 min`, `15 min`, `30 min`) |
| `activity_type` | `str` | Type d'activité physique (`rest` = repos, `walking` = marche, `running` = course) |

## Posture de Data Scientist & Exploration libre

Vous êtes dans la peau d'un(e) **Data Scientist**. Il n'y a **ni bonne ni mauvaise réponse** : vous êtes libre d'explorer ce jeu de données comme vous le souhaitez pour en extraire des *insights* pertinents (statistiques descriptives, regroupements `groupby`, comparaisons longitudinales, visualisations).

## Architecture logicielle & Livrables attendus

1. **Module réutilisable (`utils.py`) :**
   - Définissez des **constantes** utiles (chemins, catégories ordonnées de `duration` et `activity_type`).
   - Écrivez des **fonctions générales** réutilisables (calcul de variation de `pulse` par `participant_id`, filtrage, jointures/`merge` si pertinent).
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

- Comment évolue le pouls (`pulse`) entre `1 min`, `15 min` et `30 min` pour chaque type d'activité (`rest`, `walking`, `running`) ?
- Le régime alimentaire (`low fat` vs `no fat`) semble-t-il avoir un impact visible sur la fréquence cardiaque ?
- Observe-t-on des profils individuels (`participant_id`) qui réagissent différemment à la course à pied ?
