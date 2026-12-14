"""
Ce module réutilise `DatasetExplorer` (fichier utils.py) et ajoute :
- `PulseDatasetExplorer`, une classe qui hérite de `DatasetExplorer` ;
- des fonctions de graphiques seaborn génériques.

Aucun nom de colonne n'est écrit en dur : on les passe toujours en paramètre.
Exemple :

    explorer = DatasetExplorerV2(filename="mes_donnees.csv")
    explorer.set_category_order("taille", ["S", "M", "L"])
    explorer.mean_table(rows="groupe", cols="taille", target="prix")
"""

from pathlib import Path

import pandas as pd

from project_data.utils import DatasetExplorer

# --- Constantes propres à ce projet ---
CHEMIN_CSV = "exercise.csv"


class PulseDatasetExplorer(DatasetExplorer):
    """Explorateur de données générique, version 2.

    Hérite de `DatasetExplorer` : il garde `raw_data`, `missing_report`,
    `outlier_bounds`, `summary_by`, `clean_dataframe`... Les nouvelles
    méthodes travaillent sur une copie de travail, `data`, pour ne jamais
    modifier les données brutes.

    Attributes:
        data: copie de travail des données, enrichie au fil des préparations.
    """

    def __init__(
        self,
        raw_data: pd.DataFrame | None = None,
        filename: str | Path | None = None,
    ) -> None:
        """Charge les données (via la classe parente) et crée la copie de travail.

        Args:
            raw_data: un DataFrame déjà chargé (optionnel).
            filename: le chemin d'un CSV à lire (optionnel).
        """
        # super() appelle le __init__ de DatasetExplorer (chargement + vérifications)
        super().__init__(raw_data=raw_data, filename=CHEMIN_CSV)
