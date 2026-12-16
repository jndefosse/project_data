from contextlib import closing
from pathlib import Path
import sqlite3
import pandas as pd


class SQLiteExplorer:
    def __init__(self, db_path: str | Path):
        try:
            if isinstance(db_path, Path):
                path = db_path
            else:
                path = Path(db_path)

            if path.exists():
                self._uri = f"{(path).resolve().as_uri()}?mode=ro"
            else:
                raise (OSError("File not found"))
        except (OSError, RuntimeError) as err:
            print(err)

    def list_tables(self) -> list[str]:
        my_query = """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
                AND name NOT LIKE 'BATCH_%'
                AND name != 'sqlite_sequence'
        """

        with closing(sqlite3.connect(self._uri, uri=True)) as conn:
            tables = conn.execute(my_query).fetchall()

        return tables

    def table_info(self, table_name: str) -> pd.DataFrame:
        if (table_name,) in self.list_tables():
            my_query = f"PRAGMA table_info({table_name})"

            with closing(sqlite3.connect(self._uri, uri=True)) as conn:
                info_table = pd.read_sql_query(
                    my_query,
                    conn,
                )
            return info_table
        else:
            raise ValueError("Cette table n'existe pas")

    def query_df(self, query: str, params: tuple | dict | None = None) -> pd.DataFrame:
        with closing(sqlite3.connect(self._uri, uri=True)) as conn:
            result = pd.read_sql_query(
                query,
                conn,
                params=params,
            )
        return result

    def grouped_summary(self, df, group_col, target_col) -> pd.DataFrame:
        return df.groupby(group_col)[target_col].agg(
            ["count", "sum", "mean", "median", "std"]
        )


def missing_report(df: pd.DataFrame) -> pd.DataFrame:
    missing_data = pd.DataFrame(
        {
            "col_name": df.isna().sum().index.tolist(),
            "missing_count": df.isna().sum().tolist(),
        }
    )
    missing_data["missing_purcentage"] = (
        missing_data["missing_count"] / df.shape[0]
    ) * 100
    missing_data = missing_data.set_index(["col_name"])
    missing_data = missing_data.query("missing_count > 0")

    return missing_data.sort_values(["missing_count"], ascending=False)


def enrich_tracks(df_tracks: pd.DataFrame) -> pd.DataFrame:
    df_tracks["duration_min"] = df_tracks["Milliseconds"] / 60000
    df_tracks["media_category"] = df_tracks["MediaTypeId"].map(
        lambda x: "Video" if x == 1 else "Audio"
    )
    return df_tracks


def get_playlist_summary(explorer: SQLiteExplorer) -> pd.DataFrame:
    query = """
        SELECT
            p.PlaylistId,
            COUNT(pt.TrackId) AS track_count,
            COALESCE(SUM(t.Milliseconds), 0) AS duration_ms
        FROM Playlist p
        LEFT JOIN PlaylistTrack pt ON pt.PlaylistId = p.PlaylistId
        LEFT JOIN Track t ON t.TrackId = pt.TrackId
        GROUP BY p.PlaylistId
    """

    return explorer.query_df(query)