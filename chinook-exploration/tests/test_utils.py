import sqlite3
from pathlib import Path

import pandas as pd
import pytest

from chinook_exploration.utils import (
    SQLiteExplorer,
    enrich_tracks,
    export_tables_to_sqlite,
    get_playlist_summary,
    missing_report,
)


@pytest.fixture
def sqlite_db(tmp_path: Path) -> Path:
    db_path = tmp_path / "test.sqlite"
    with sqlite3.connect(db_path) as connection:
        connection.executescript(
            """
            CREATE TABLE Playlist (
                PlaylistId INTEGER PRIMARY KEY,
                Name TEXT
            );
            CREATE TABLE PlaylistTrack (
                PlaylistId INTEGER,
                TrackId INTEGER
            );
            CREATE TABLE Track (
                TrackId INTEGER PRIMARY KEY,
                Milliseconds INTEGER
            );
            CREATE TABLE BATCH_temp (id INTEGER);
            CREATE TABLE SequenceTest (
                id INTEGER PRIMARY KEY AUTOINCREMENT
            );

            INSERT INTO Playlist VALUES (1, 'Mixed'), (2, 'Mixed'), (3, 'Empty');
            INSERT INTO PlaylistTrack VALUES (1, 101), (1, 102), (2, 102);
            INSERT INTO Track VALUES (101, 60000), (102, 90000);
            """
        )
    return db_path


def test_list_tables_excludes_batch_and_sqlite_internal_tables(sqlite_db: Path) -> None:
    tables = SQLiteExplorer(sqlite_db).list_tables()

    assert {table[0] for table in tables} == {
        "Playlist",
        "PlaylistTrack",
        "Track",
        "SequenceTest",
    }


def test_table_info_returns_columns_for_existing_table(sqlite_db: Path) -> None:
    explorer = SQLiteExplorer(sqlite_db)

    info = explorer.table_info("Playlist")

    assert info["name"].tolist() == ["PlaylistId", "Name"]


def test_table_info_raises_for_missing_table(sqlite_db: Path) -> None:
    with pytest.raises(ValueError, match="Cette table n'existe pas"):
        SQLiteExplorer(sqlite_db).table_info("Missing")


def test_query_df_accepts_query_parameters(sqlite_db: Path) -> None:
    result = SQLiteExplorer(sqlite_db).query_df(
        "SELECT Name FROM Playlist WHERE PlaylistId = ?",
        (2,),
    )

    assert result["Name"].tolist() == ["Mixed"]


def test_query_df_accepts_named_query_parameters(sqlite_db: Path) -> None:
    result = SQLiteExplorer(sqlite_db).query_df(
        "SELECT Name FROM Playlist WHERE PlaylistId = :playlist_id",
        {"playlist_id": 2},
    )

    assert result["Name"].tolist() == ["Mixed"]


def test_grouped_summary_aggregates_target_values(sqlite_db: Path) -> None:
    df = pd.DataFrame({"category": ["a", "a", "b"], "value": [1, 3, 7]})

    summary = SQLiteExplorer(sqlite_db).grouped_summary(df, "category", "value")

    assert summary.loc["a", ["count", "sum"]].to_dict() == {
        "count": 2.0,
        "sum": 4.0,
    }
    assert summary.loc["b", ["count", "sum"]].to_dict() == {
        "count": 1.0,
        "sum": 7.0,
    }


def test_grouped_summary_accepts_empty_dataframe(sqlite_db: Path) -> None:
    df = pd.DataFrame({"category": pd.Series(dtype=str), "value": pd.Series(dtype=int)})

    summary = SQLiteExplorer(sqlite_db).grouped_summary(df, "category", "value")

    assert summary.empty
    assert summary.columns.tolist() == ["count", "sum", "mean", "median", "std"]


def test_grouped_summary_raises_for_missing_column(sqlite_db: Path) -> None:
    df = pd.DataFrame({"category": ["a"], "value": [1]})

    with pytest.raises(KeyError):
        SQLiteExplorer(sqlite_db).grouped_summary(df, "missing", "value")


def test_missing_report_counts_and_sorts_missing_values() -> None:
    df = pd.DataFrame(
        {
            "many": [None, None, 1, 2],
            "one": [1, None, 2, 3],
            "complete": [1, 2, 3, 4],
        }
    )

    report = missing_report(df)

    assert report.index.tolist() == ["many", "one"]
    assert report["missing_count"].tolist() == [2, 1]
    assert report["missing_purcentage"].tolist() == [50.0, 25.0]


def test_enrich_tracks_adds_duration_and_media_category() -> None:
    tracks = pd.DataFrame({"Milliseconds": [60000, 90000], "MediaTypeId": [3, 2]})

    result = enrich_tracks(tracks)

    assert result is tracks
    assert result["duration_min"].tolist() == [1.0, 1.5]
    assert result["media_category"].tolist() == ["Video", "Audio"]


def test_get_playlist_summary_counts_duration_and_keeps_empty_playlists(
    sqlite_db: Path,
) -> None:
    summary = get_playlist_summary(SQLiteExplorer(sqlite_db)).set_index("PlaylistId")

    assert summary.index.tolist() == [1, 2, 3]
    assert summary.loc[1, ["track_count", "duration_ms"]].to_dict() == {
        "track_count": 2,
        "duration_ms": 150000,
    }
    assert summary.loc[2, ["track_count", "duration_ms"]].to_dict() == {
        "track_count": 1,
        "duration_ms": 90000,
    }
    assert summary.loc[3, ["track_count", "duration_ms"]].to_dict() == {
        "track_count": 0,
        "duration_ms": 0,
    }


def test_export_tables_refuses_to_overwrite_source(sqlite_db: Path) -> None:
    with pytest.raises(ValueError, match="source ne peut pas être écrasé"):
        export_tables_to_sqlite(SQLiteExplorer(sqlite_db), sqlite_db)


def test_export_tables_can_be_read_without_index_column(
    sqlite_db: Path, tmp_path: Path
) -> None:
    output_path = tmp_path / "export.sqlite"
    export_tables_to_sqlite(SQLiteExplorer(sqlite_db), output_path)

    exported = SQLiteExplorer(output_path).query_df("SELECT * FROM Playlist")

    assert exported.columns.tolist() == ["PlaylistId", "Name"]
    assert exported["PlaylistId"].tolist() == [1, 2, 3]
    assert exported["Name"].tolist() == ["Mixed", "Mixed", "Empty"]


def test_chinook_database_read_only_contract() -> None:
    db_path = Path(__file__).parents[1] / "data" / "Chinook_Sqlite.sqlite"
    explorer = SQLiteExplorer(db_path)
    counts = explorer.query_df(
        """
        SELECT
            (SELECT COUNT(*) FROM Track) AS tracks,
            (SELECT COUNT(*) FROM Invoice) AS invoices,
            (SELECT COUNT(*) FROM Playlist) AS playlists
        """
    ).iloc[0]

    assert counts.to_dict() == {"tracks": 3503, "invoices": 412, "playlists": 18}
    with pytest.raises(pd.errors.DatabaseError, match="readonly"):
        explorer.query_df("DELETE FROM Playlist")
