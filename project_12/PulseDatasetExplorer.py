from project_data.utils import DatasetExplorer, detect_outliers_iqr, calculate_zscore
from project_data.utils import PROJECT_ROOT
import pandas as pd
import numpy as np


class PulseDatasetExplorer(DatasetExplorer):
    PARTICIPANT_ID = "participant_id"
    DIET = "diet"
    PULSE = "pulse"
    DURATION = "duration"
    ACTIVITY_TYPE = "activity_type"

    durations = ["1 min", "15 min", "30 min"]
    types = ["rest", "walking", "running"]
    diets = ["low fat", "no fat"]

    def __init__(self, raw_data=None, filename=None):
        super().__init__(raw_data, filename="exercise.csv")

    def filter_by_durations(self) -> pd.DataFrame:
        return self._raw_data.filter(regex=f"{self.DURATION} in {self.durations}")

    def group_by_pulse(self):
        self.group_by(self.PULSE)

    def group_by_duration(self):
        self.group_by(self.DURATION)

    def pulse_evolution_by_activity(self) -> pd.DataFrame:
        """Return mean pulse by activity, with durations in chronological order."""
        summary = self.summary_by(
            self.ACTIVITY_TYPE,
            self.PULSE,
        )
        return summary["mean"]

    def clean_data(self):
        self.transform_duration()

    def transform_duration(self):
        self.raw_data[self.DURATION] = (
            self.raw_data[self.DURATION].str.replace("min", "").str.strip()
        )

    def remove_outlier_bounds(self):
        self.transform_duration()
        iqr_mask = detect_outliers_iqr(
            (
                self._raw_data["pulse"] * self._raw_data["duration"].astype(int)
            ).to_numpy()
        )
        z_scores = calculate_zscore(
            (
                self._raw_data["pulse"] * self._raw_data["duration"].astype(int)
            ).to_numpy()
        )
        z_score_mask = np.abs(z_scores) > 2.2
        outlier_mask = iqr_mask | z_score_mask
        self._raw_data = self._raw_data[~outlier_mask].copy()

    # def pulse_evolution_by_activity_chat(self) -> pd.DataFrame:
    #     pulse_by_activity = (
    #         self.filter_by_durations()
    #         .groupby([self.ACTIVITY_TYPE, self.DURATION])[self.PULSE]
    #         .mean()
    #         .unstack(self.DURATION)
    #     )
    #     return pulse_by_activity.reindex(index=self.types, columns=self.durations)

    # def mean_pulse_by_diet(self) -> pd.DataFrame:
    #     """Compare mean pulse by diet for each activity and duration."""
    #     data = self.filter_by_durations()
    #     data = data[data[self.DIET].isin(self.diets)]
    #     pulse_by_diet = (
    #         data.groupby([self.ACTIVITY_TYPE, self.DURATION, self.DIET])[self.PULSE]
    #         .mean()
    #         .unstack(self.DIET)
    #     )
    #     index = pd.MultiIndex.from_product(
    #         [self.types, self.durations],
    #         names=[self.ACTIVITY_TYPE, self.DURATION],
    #     )
    #     return pulse_by_diet.reindex(index=index, columns=self.diets)

    # def running_response_by_participant(self) -> pd.DataFrame:
    #     """Return each runner's pulse and changes across the three durations."""
    #     running = self.filter_by_durations()
    #     running = running[running[self.ACTIVITY_TYPE].eq("running")]
    #     profiles = running.pivot(
    #         index=self.PARTICIPANT_ID,
    #         columns=self.DURATION,
    #         values=self.PULSE,
    #     ).reindex(columns=self.durations)
    #     profiles.columns = [
    #         f"pulse_{duration.replace(' ', '_')}" for duration in self.durations
    #     ]
    #     profiles.columns.name = None
    #     profiles["change_1_to_15"] = profiles["pulse_15_min"] - profiles["pulse_1_min"]
    #     profiles["change_15_to_30"] = (
    #         profiles["pulse_30_min"] - profiles["pulse_15_min"]
    #     )
    #     profiles["change_1_to_30"] = profiles["pulse_30_min"] - profiles["pulse_1_min"]
    #     return profiles.sort_values("change_1_to_30", ascending=False)
