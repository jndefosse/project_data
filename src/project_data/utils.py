from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    return df.drop_duplicates().dropna()


def normalize_txt(serie: pd.Series) -> pd.Series:
    return serie.str.lower().str.strip()


def detect_outliers_iqr(arr: np.ndarray) -> np.ndarray:
    q_data = pd.Series(arr)
    q1 = q_data.quantile(0.25)
    q3 = q_data.quantile(0.75)
    iqr = q3 - q1
    lower_band = q1 - 1.5 * iqr
    upper_band = q3 + 1.5 * iqr
    return (arr < lower_band) | (arr > upper_band)


def calculate_zscore(serie: pd.Series) -> pd.Series:
    return (serie - serie.mean()) / serie.std()


def summary_by(group_col: pd.Series, target_col: pd.Series) -> pd.DataFrame:
    data = pd.DataFrame({"group": group_col, "target": target_col})
    return data.groupby("group")["target"].agg(["count", "mean", "median", "std"])
