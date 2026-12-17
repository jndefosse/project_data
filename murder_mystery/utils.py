"""Utilitaires d'accès en lecture seule pour le capstone SQL Murder Mystery.

Ce module sert de pont entre ``SQLModel`` et ``pandas`` tout en garantissant que
``sql-murder-mystery.db`` ne soit jamais modifié par erreur.

Recommandations Module 1.3 :
    - Ouvrez ``SQLModel`` avec ``?mode=ro&uri=true`` et ``connect_args={"uri": True}``.
    - Passez vos requêtes sous forme de statements ``SQLModel`` (``select(...)``)
      à ``pd.read_sql_query(statement, conn)`` (jamais de SQL brut construit par f-string).
    - Inspectez le schéma via ``sqlalchemy.inspect(self.get_engine())``
      (``get_table_names()`` et ``get_columns(table_name)`` après liste blanche).
    - Pour tester une réponse via le trigger ``solution``, clonez d'abord la base
      lecture seule vers ``:memory:`` avec ``sqlite3.Connection.backup()`` dans
      ``check_solution()`` uniquement.
"""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
from sqlalchemy.engine import Engine
from sqlalchemy.sql.base import Executable
from sqlmodel import create_engine, inspect

_LOCAL_DB_PATH = Path(__file__).resolve().parent / "sql-murder-mystery.db"
DEFAULT_DB_PATH = (
    _LOCAL_DB_PATH
    if _LOCAL_DB_PATH.is_file()
    else Path(__file__).resolve().parent.parent / "sql-murder-mystery.db"
)


class MurderMysteryExplorer:
    """Explorateur minimaliste en lecture seule pour ``sql-murder-mystery.db``."""

    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH) -> None:
        """Initialise l'explorateur sur un fichier SQLite existant."""
        self.db_path = Path(db_path).resolve()
        if not self.db_path.is_file():
            raise FileNotFoundError(f"Base SQLite introuvable : {self.db_path}")

    # Exemple fourni : URL SQLite lecture seule pour `SQLModel.create_engine`
    @property
    def sqlmodel_url(self) -> str:
        """URL SQLite lecture seule pour ``SQLModel.create_engine``."""
        return f"sqlite:///{self.db_path.as_uri()}?mode=ro&uri=true"

    def get_engine(self) -> Engine:
        """Retourne un ``Engine`` SQLModel configuré en lecture seule."""
        return create_engine(self.sqlmodel_url, connect_args={"uri": True})

    def query_df(self, statement: Executable) -> pd.DataFrame:
        """Exécute un statement ``SQLModel`` (``select(...)``) et retourne un ``DataFrame``."""
        with self.get_engine().connect() as conn:
            result = pd.read_sql_query(statement, conn)
        return result

    def list_tables(self) -> list[str]:
        """Liste les tables métier de la base (hors tables internes ``sqlite_%``)."""
        return inspect(self.get_engine()).get_table_names()

    def table_info(self, table_name: str) -> pd.DataFrame:
        """Retourne les colonnes d'une table après validation par liste blanche."""
        if table_name not in self.list_tables(): raise ValueError("Table not exist")
        df = pd.DataFrame(inspect(self.get_engine()).get_columns(table_name))
        return df.drop(columns=["default"])
    

def check_solution(
    suspect_name: str,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> str | None :
    """Teste un suspect via le trigger ``check_solution`` sur une copie en mémoire.

    La base source doit être ouverte en lecture seule, clonée vers ``:memory:``
    via ``src_conn.backup(mem_conn)``, puis interrogée après un ``INSERT`` paramétré
    dans ``solution`` afin de ne jamais modifier le fichier ``.db`` sur disque.
    """
    
    db_path = Path(db_path).resolve()
    if not db_path.is_file():
        raise FileNotFoundError(f"Base SQLite introuvable : {db_path}")
    with closing(sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)) as src_conn:
        with closing(sqlite3.connect(":memory:")) as mem_conn:
            src_conn.backup(mem_conn)
            cursor = mem_conn.cursor()
            cursor.execute(
                "INSERT INTO solution (user, value) VALUES (1, ?)",
                (suspect_name,),
            )
            cursor.execute("SELECT value FROM solution")
            result = cursor.fetchone()

    return result[0] if result else None
