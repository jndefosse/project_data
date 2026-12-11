import pytest

from PulseDatasetExplorer import PulseDatasetExplorer


def test_pulse_evolution_by_activity_returns_ordered_means() -> None:
    evolution = PulseDatasetExplorer().pulse_evolution_by_activity()

    assert evolution.index.tolist() == ["rest", "walking", "running"]
    assert evolution.columns.tolist() == ["1 min", "15 min", "30 min"]
    assert evolution.loc["rest"].tolist() == pytest.approx([90.2, 90.9, 91.4])
    assert evolution.loc["walking"].tolist() == pytest.approx([93.1, 96.6, 95.9])
    assert evolution.loc["running"].tolist() == pytest.approx([96.1, 117.1, 126.0])


def test_mean_pulse_by_diet_compares_each_activity_and_duration() -> None:
    comparison = PulseDatasetExplorer().mean_pulse_by_diet()

    assert comparison.index.names == ["activity_type", "duration"]
    assert comparison.columns.tolist() == ["low fat", "no fat"]
    assert comparison.values.flatten().tolist() == pytest.approx(
        [
            88.6,
            91.8,
            89.6,
            92.2,
            89.8,
            93.0,
            90.6,
            95.6,
            94.6,
            98.6,
            95.2,
            96.6,
            94.0,
            98.2,
            109.8,
            124.4,
            111.4,
            140.6,
        ]
    )


def test_running_response_by_participant_reports_individual_changes() -> None:
    profiles = PulseDatasetExplorer().running_response_by_participant()

    assert profiles.index.name == "participant_id"
    assert profiles.index.tolist() == [30, 26, 27, 28, 29, 24, 25, 21, 22, 23]
    assert profiles.columns.tolist() == [
        "pulse_1_min",
        "pulse_15_min",
        "pulse_30_min",
        "change_1_to_15",
        "change_15_to_30",
        "change_1_to_30",
    ]
    assert profiles.loc[30, "change_1_to_30"] == 51
    assert profiles.loc[24, "change_15_to_30"] == -12
    assert profiles.loc[23, "change_1_to_30"] == 1
