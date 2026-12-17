"""Tests pytest pour le projet capstone SQL Murder Mystery (squelette étudiant).

Objectif :
    Valider vos modèles ``SQLModel`` et vos utilitaires ``MurderMysteryExplorer`` /
    ``check_solution`` de façon isolée (``:memory:`` et ``tmp_path``), sans jamais
    modifier ``sql-murder-mystery.db``.

Lancement :
    uv run pytest students/tests/test_mystery.py
"""

import sqlite3
import sys
from pathlib import Path

import pytest

# Permet d'importer `students` que pytest soit lancé depuis `murder-mystery/` ou la racine
PROJECT_DIR = Path(__file__).resolve().parents[2]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

# TODO: Importer progressivement vos modules et outils de test selon les besoins :
#   from sqlalchemy import case
#   from sqlalchemy.exc import OperationalError
#   from sqlalchemy.orm import selectinload
#   from sqlmodel import Session, SQLModel, StaticPool, col, create_engine, delete, func, select
#   from students.models import (...)
#   from students.utils import DEFAULT_DB_PATH, MurderMysteryExplorer, check_solution


@pytest.fixture
def mini_db_path(tmp_path: Path) -> Path:
    """Crée une mini-base SQLite isolée (données fictives) avec trigger ``solution``."""
    db_path = tmp_path / "mini_mystery.db"
    with sqlite3.connect(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE crime_scene_report (
                date integer, type text, description text, city text
            );
            CREATE TABLE person (
                id integer PRIMARY KEY, name text, license_id integer,
                address_number integer, address_street_name text, ssn CHAR
            );
            CREATE TABLE solution (user integer, value text);
            CREATE TRIGGER check_solution AFTER INSERT ON solution
            WHEN new.user == 1
            BEGIN
                DELETE FROM solution;
                INSERT INTO solution VALUES (
                    0,
                    CASE WHEN new.value == 'Alice' THEN 'OK' ELSE 'NOPE' END
                );
            END;

            INSERT INTO crime_scene_report VALUES (
                20180115, 'murder', 'Rapport fictif de test', 'SQL City'
            );
            INSERT INTO person VALUES (1, 'Alice', NULL, 100, 'Maple Ave', NULL);
            """
        )
    return db_path


def test_sqlmodel_in_memory_relationships() -> None:
    """Vérifie vos 9 modèles SQLModel (y compris `rowid`) sur base `:memory:`."""
    # TODO:
    # 1. Créer un moteur `:memory:` partageable entre `create_all` et `Session` :
    #    `create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)`
    #    Question : Pourquoi `StaticPool` est-il indispensable ici ?
    # 2. Exécuter `SQLModel.metadata.create_all(engine)` (uniquement sur `:memory:` !).
    # 3. Insérer des données fictives cohérentes pour les 9 tables et commit.
    # 4. Relire `Person` avec `selectinload(...)` sur les relations 1-N et vérifier
    #    vos relations 0..1 (`| None`) ainsi que le mapping `rowid`.
    pytest.skip("TODO: implémenter `test_sqlmodel_in_memory_relationships`")


def test_explorer_read_only_and_allowlist(mini_db_path: Path) -> None:
    """Vérifie `MurderMysteryExplorer`, l'anti-injection et le blocage d'écriture."""
    # TODO:
    # 1. Instancier `MurderMysteryExplorer(mini_db_path)`.
    # 2. Vérifier `list_tables()` et `table_info("person")`.
    # 3. Vérifier qu'une injection comme `"person; DROP TABLE person;"` lève `ValueError`.
    # 4. Vérifier `query_df(select(Person.name).where(Person.address_street_name == "Maple Ave"))`.
    # 5. Vérifier que toute écriture échoue en mode lecture seule :
    #    - `session.add(...)` + `session.commit()` via `get_engine()` ->
    #      `pytest.raises(OperationalError, match="readonly")` puis `session.rollback()`.
    #    - `with explorer.get_engine().begin() as conn: conn.execute(delete(Person))` ->
    #      `pytest.raises(OperationalError, match="readonly")`.
    pytest.skip("TODO: implémenter `test_explorer_read_only_and_allowlist`")


def test_check_solution_does_not_mutate_source(mini_db_path: Path) -> None:
    """Vérifie `check_solution()` sur `mini_db_path` et l'absence d'écriture disque."""
    # TODO:
    # 1. Vérifier `check_solution("Alice", mini_db_path) == "OK"`.
    # 2. Vérifier `check_solution("Bob", mini_db_path) == "NOPE"`.
    # 3. Vérifier que `explorer.query_df(select(Solution))` sur `mini_db_path` reste vide.
    pytest.skip("TODO: implémenter `test_check_solution_does_not_mutate_source`")


def test_missing_db_raises_file_not_found(tmp_path: Path) -> None:
    """Une base inexistante doit lever `FileNotFoundError`."""
    # TODO: Vérifier `with pytest.raises(FileNotFoundError): MurderMysteryExplorer(tmp_path / "absent.db")`.
    pytest.skip("TODO: implémenter `test_missing_db_raises_file_not_found`")


def test_official_database_read_only_contract() -> None:
    """Test de contrat en lecture seule sur `sql-murder-mystery.db`."""
    # TODO:
    # 1. Vérifier que `MurderMysteryExplorer(DEFAULT_DB_PATH).list_tables()`
    #    retourne bien les 9 tables attendues du schéma.
    # 2. Vérifier la lecture de `CrimeSceneReport` (`20180115`, `murder`, `SQL City`)
    #    via `get_engine()` et contrôler que `report.rowid is not None`.
    # 3. Une fois l'enquête résolue, ajoutez ici vos assertions finales sur
    #    `check_solution(...)` et vérifiez que `solution` contient toujours 0 ligne.
    pytest.skip("TODO: implémenter `test_official_database_read_only_contract`")
