from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def text_to_number(serie: pd.Series) -> pd.Series:
    """Extrait le premier nombre d'une colonne de texte.

    Exemples : "15 min" -> 15.0, "120.5€" -> 120.5, "abc" -> NaN.

    Args:
        serie: colonne de texte.

    Returns:
        Une Series de nombres décimaux (NaN quand aucun nombre n'est trouvé).
    """
    # Expression régulière : des chiffres, éventuellement suivis de .chiffres
    nombres = serie.astype(str).str.extract(r"(\d+(?:\.\d+)?)")[0]
    return pd.to_numeric(nombres, errors="coerce")


def check_columns(data: pd.DataFrame, columns: list[str]) -> None:
    """Vérifie que toutes les colonnes demandées existent.

    Args:
        data: le DataFrame à contrôler.
        columns: les noms de colonnes attendus.

    Raises:
        KeyError: si au moins une colonne est absente.
    """
    missing = [col for col in columns if col not in data.columns]
    if missing:
        raise KeyError(f"Colonnes manquantes : {missing}")


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    return df.drop_duplicates().dropna()


def normalize_txt(serie: pd.Series) -> pd.Series:
    return serie.str.lower().str.strip()


def detect_outliers_iqr(arr: np.ndarray, as_value: bool = False) -> np.ndarray:
    q_data = pd.Series(arr)
    q1 = q_data.quantile(0.25)
    q3 = q_data.quantile(0.75)
    iqr = q3 - q1
    lower_band = q1 - 1.5 * iqr
    upper_band = q3 + 1.5 * iqr
    if as_value:
        return np.array([lower_band, upper_band])
    return (arr < lower_band) | (arr > upper_band)


def calculate_zscore(serie: pd.Series) -> pd.Series:
    return (serie - serie.mean()) / serie.std()


def summary_by(group_col: pd.Series, target_col: pd.Series) -> pd.DataFrame:
    data = pd.DataFrame({"group": group_col, "target": target_col})
    return data.groupby("group")["target"].agg(["count", "mean", "median", "std"])


class DatasetExplorer:
    def __init__(self, raw_data: pd.DataFrame = None, filename: str | None = None):
        if raw_data is None:
            if filename is None:
                raise ValueError("Bad init, no parameter entered")
            else:
                self._raw_data = pd.read_csv(filename)

                if self._raw_data.empty:
                    raise ValueError("raw_data is an emptu DataFrame")
        else:
            self._raw_data = raw_data

            if self._raw_data.empty:
                raise ValueError("raw_data is an emptu DataFrame")

    @property
    def raw_data(self) -> pd.DataFrame:
        return self._raw_data

    @property
    def numeric_columns(self) -> pd.DataFrame:
        return self._raw_data.select_dtypes("number").columns

    def missing_report(self) -> pd.DataFrame:
        missing_data = pd.DataFrame(
            {
                "col_name": self._raw_data.isna().sum().index.tolist(),
                "missing_count": self._raw_data.isna().sum().tolist(),
            }
        )

        missing_data["missing_purcentage"] = (
            missing_data["missing_count"] / self._raw_data.shape[0]
        ) * 100
        missing_data = missing_data.set_index(["col_name"])
        missing_data = missing_data.query("missing_count > 0")

        print(missing_data)

        return missing_data

    def outlier_bounds(self, col: str) -> tuple[float, float]:
        outlier_bounds = detect_outliers_iqr(
            self._raw_data[col].to_numpy(), as_value=True
        )
        return (outlier_bounds[0], outlier_bounds[1])

    def remove_outliers_bounds(self, col: str):
        mask = detect_outliers_iqr(self._raw_data[col].to_numpy())
        print(mask)
        self._raw_data = self._raw_data[~mask]

    def summary_by(self, group_col: str, target_col: str) -> pd.DataFrame:
        return summary_by(self._raw_data[group_col], self._raw_data[target_col])

    def correlation_heatmap(self, output_path: str) -> None:
        print("")

    def group_by(self, col: str) -> pd.DataFrame:
        return self._raw_data.groupby(col)

    def clean_dataframe(self) -> None:
        self._raw_data = clean_dataframe(self._raw_data)
