from pathlib import Path
from project_data.utils import DatasetExplorer
import pandas as pd

CHEMIN_CSV = "anscombe.csv"

class ExamDataSetExplorer(DatasetExplorer):
    def __init__ (self,raw_data : pd.DataFrame | None = None,
        filename : str | Path | None = None,
    )-> None : 
        super().__init__(raw_data=raw_data, filename = CHEMIN_CSV)
        copy = self.raw_data.copy()
        copy["index"] = copy.index 

        self.rd_melt = copy.melt(
            id_vars=["index","dataset"],
            value_vars=["x", "y"],
            var_name="examen",
            value_name="note"
        )
        
    def key_figures_data(self, target, id_col = None):
        return super().key_figures_data(data=self.rd_melt, target=target, id_col=id_col)

        
    