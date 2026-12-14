from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import pytest
import seaborn as sns

from project_data.utils import DatasetExplorer


@pytest.fixture(scope="module")
def penguins() -> pd.DataFrame:
    return sns.load_dataset("penguins")


@pytest.fixture
def explorer(penguins: pd.DataFrame) -> DatasetExplorer:
    return DatasetExplorer(penguins)


def test_empty_dataframe_raises_value_error() -> None:
    with pytest.raises(ValueError):
        DatasetExplorer(pd.DataFrame())


def test_numeric_columns_lists_penguins_numeric_columns(
    explorer: DatasetExplorer,
) -> None:
    assert explorer.numeric_columns.tolist() == [
        "bill_length_mm",
        "bill_depth_mm",
        "flipper_length_mm",
        "body_mass_g",
    ]


def test_missing_report_contains_only_columns_with_missing_values(
    explorer: DatasetExplorer,
    penguins: pd.DataFrame,
) -> None:
    report = explorer.missing_report()
    print("DEBUG ----")
    print(report)
    print(report.index.tolist())

    assert report.index.tolist() == [
        "bill_length_mm",
        "bill_depth_mm",
        "flipper_length_mm",
        "body_mass_g",
        "sex",
    ]
    assert report.columns.tolist() == ["missing_count", "missing_purcentage"]
    assert report["missing_count"].to_dict() == {
        "bill_length_mm": 2,
        "bill_depth_mm": 2,
        "flipper_length_mm": 2,
        "body_mass_g": 2,
        "sex": 11,
    }
    assert report["missing_purcentage"].to_dict() == pytest.approx(
        {
            "bill_length_mm": 2 / len(penguins) * 100,
            "bill_depth_mm": 2 / len(penguins) * 100,
            "flipper_length_mm": 2 / len(penguins) * 100,
            "body_mass_g": 2 / len(penguins) * 100,
            "sex": 11 / len(penguins) * 100,
        }
    )


def test_outlier_bounds_returns_the_1_5_iqr_bounds() -> None:
    explorer = DatasetExplorer(pd.DataFrame({"value": [1, 2, 3, 4, 100]}))

    assert explorer.outlier_bounds("value") == (-1.0, 7.0)


def test_outlier_bounds_raises_key_error_for_unknown_column(
    explorer: DatasetExplorer,
) -> None:
    with pytest.raises(KeyError):
        explorer.outlier_bounds("unknown")


def test_summary_by_returns_penguins_statistics_by_species(
    explorer: DatasetExplorer,
) -> None:
    summary = explorer.summary_by("species", "bill_length_mm")

    assert summary.columns.tolist() == ["count", "mean", "median", "std"]
    assert summary.index.tolist() == ["Adelie", "Chinstrap", "Gentoo"]
    assert summary["count"].to_dict() == {
        "Adelie": 151,
        "Chinstrap": 68,
        "Gentoo": 123,
    }
    assert summary.loc["Adelie", "mean"] == pytest.approx(38.791391)
    assert summary.loc["Chinstrap", "median"] == pytest.approx(49.55)
    assert summary.loc["Gentoo", "std"] == pytest.approx(3.081857)


# def test_correlation_heatmap_saves_annotated_numeric_correlations(
#     explorer: DatasetExplorer,
#     monkeypatch: pytest.MonkeyPatch,
#     tmp_path: Path,
# ) -> None:
#     output_path = tmp_path / "correlations.png"
#     original_heatmap = sns.heatmap
#     captured: dict[str, object] = {}

#     def recording_heatmap(*args, **kwargs):
#         captured["data"] = args[0] if args else kwargs["data"]
#         captured["annot"] = kwargs.get("annot")
#         return original_heatmap(*args, **kwargs)

#     monkeypatch.setattr(sns, "heatmap", recording_heatmap)
#     try:
#         explorer.correlation_heatmap(str(output_path))
#     finally:
#         plt.close("all")

#     assert output_path.is_file()
#     assert output_path.stat().st_size > 0
#     assert captured["annot"] is True
#     correlations = captured["data"]
#     assert isinstance(correlations, pd.DataFrame)
#     assert correlations.columns.tolist() == explorer.numeric_columns
