"""Modèles SQLModel pour le projet capstone SQL Murder Mystery.

Objectif :
    Traduire les 9 tables de ``sql-murder-mystery.db`` en classes ``SQLModel``
    typées et reliées entre elles.

Points de vigilance SQLite (Module 1.3) :
    1. **Tables sans clé primaire explicite (5 tables)** :
       ``crime_scene_report``, ``interview``, ``get_fit_now_check_in``,
       ``facebook_event_checkin`` et ``solution``.
       SQLModel exige une clé primaire sur chaque modèle ``table=True`` :
       mappez la colonne cachée ``rowid`` de SQLite (voir ``CrimeSceneReport``).
    2. **Dates entières (AAAAMMJJ)** :
       Les dates sont stockées comme des ``int`` (ex. ``20180115``), pas ``str``.
    3. **Clés étrangères manquantes ou orphelines sur ``person``** :
       Certaines lignes de ``person`` n'ont pas de correspondance valide dans
       ``income`` ou ``drivers_license``. Pensez à typer ces clés étrangères et
       relations en optionnel (``| None``) et à utiliser ``.join(..., isouter=True)``.
    4. **Sécurité de la base source** :
       N'exécutez JAMAIS ``SQLModel.metadata.create_all(engine)`` sur
       ``sql-murder-mystery.db`` : ouvrez toujours la base en lecture seule.

Piste d'exploration :
    Inspectez d'abord ``sql-murder-mystery.svg`` ou appelez
    ``explorer.table_info("<nom_table>")`` pour relever les colonnes exactes.
"""

from sqlmodel import Field, Relationship, SQLModel

# TODO: Importer `Relationship` depuis `sqlmodel` dès que vous ajoutez des liens
#       entre vos tables (`from sqlmodel import Field, Relationship, SQLModel`).


# ---------------------------------------------------------------------------
# Exemple de départ (1/9) : table sans clé primaire mappée sur `rowid`
# ---------------------------------------------------------------------------
class CrimeSceneReport(SQLModel, table=True):
    """Rapports de scènes de crime (table sans PK explicite -> ``rowid``)."""

    __tablename__ = "crime_scene_report"

    rowid: int | None = Field(default=None, primary_key=True)
    # Date entière au format AAAAMMJJ (ex. 20180115)
    date: int
    type: str
    description: str
    city: str


# ---------------------------------------------------------------------------
# TODO (2/9 et 3/9) : Tables de référence liées à `person`
# ---------------------------------------------------------------------------
# 1. `DriversLicense` (`__tablename__ = "drivers_license"`)
#    - Clé primaire entière `id` (`int | None = Field(default=None, primary_key=True)`).
#    - Colonnes physiques / véhicule à retrouver via `table_info("drivers_license")`.
#    - Question : SQLite ne garantit pas l'unicité de `person.license_id`.
#      Pourquoi la relation inverse `persons` doit-elle être typée `list["Person"]`
#      (1-N) plutôt que `"Person" | None` ?
#
# 2. `Income` (`__tablename__ = "income"`)
#    - Attention : la clé primaire `ssn` est une chaîne (`str = Field(primary_key=True)`).
#    - Relation inverse : `persons: list["Person"] = Relationship(back_populates="income")`.

class DriversLicense(SQLModel, table= True):
    
    __tablename__ = "drivers_license"
    
    id: int | None = Field(default=None, primary_key=True)
    age: int
    height: int
    eye_color: str
    hair_color: str
    gender: str
    plate_number: str
    car_make: str
    car_model: str
    
    persons: list[Person] = Relationship(back_populates="license")


class Income(SQLModel, table= True):
    
    __tablename__ = "income"
    
    ssn: str = Field(primary_key=True)
    annual_income: str
        
    persons: list[Person] = Relationship(back_populates="income")
    
# ---------------------------------------------------------------------------
# TODO (4/9) : Table centrale `Person` (`__tablename__ = "person"`)
# ---------------------------------------------------------------------------
# - Clé primaire entière `id`.
# - Clés étrangères `license_id` (`drivers_license.id`) et `ssn` (`income.ssn`) :
#   Question : Que se passe-t-il si une personne n'a pas de permis ou a un
#   `license_id` / `ssn` absent de la table cible ? Pensez à `| None = Field(default=None, ...)`.
# - Relations 0..1 : `license: DriversLicense | None`, `income: Income | None`.
# - Relations 1-N (`list[...]`) vers `Interview`, `GetFitNowMember`, `FacebookEventCheckin`.

class Person(SQLModel, table= True):
    
    __tablename__ = "person"
    
    id: int | None = Field(default=None, primary_key=True)
    name: str
    license_id: int | None = Field(default=None, foreign_key="drivers_license.id")
    address_number: str
    address_street_name: str
    ssn: str | None = Field(default=None, foreign_key="income.ssn")
    
    license: DriversLicense | None = Relationship(back_populates="persons")
    income: Income | None = Relationship(back_populates="persons")
    
    interviews: list[Interview] = Relationship(back_populates="person")
    get_fit_now_members: list[GetFitNowMember] = Relationship(back_populates="person")
    facebook_event_checkins: list[FacebookEventCheckin] = Relationship(back_populates="person")


# ---------------------------------------------------------------------------
# TODO (5/9 à 8/9) : Abonnements et tables d'événements / indices
# ---------------------------------------------------------------------------
# 5. `GetFitNowMember` (`__tablename__ = "get_fit_now_member"`)
#    - Attention au type de sa clé primaire `id` (alphanumérique -> `str`).
#    - `person_id` référence `person.id` ; date entière `membership_start_date`.
#    - Relations : `person` (vers `Person`) et `check_ins` (1-N vers `GetFitNowCheckIn`).
#
# 6. `Interview` (`__tablename__ = "interview"`) -> sans PK -> mapper `rowid`.
#    - `person_id` référence `person.id`.
#
# 7. `GetFitNowCheckIn` (`__tablename__ = "get_fit_now_check_in"`) -> sans PK -> `rowid`.
#    - `membership_id` (`str`) référence `get_fit_now_member.id`.
#
# 8. `FacebookEventCheckin` (`__tablename__ = "facebook_event_checkin"`) -> sans PK -> `rowid`.
#    - `person_id` référence `person.id` ; `date` entière (AAAAMMJJ).

class GetFitNowMember(SQLModel, table= True):
    
    __tablename__ = "get_fit_now_member"
     
    id: str | None = Field(default=None, primary_key=True)
    person_id: int | None = Field(default=None, foreign_key="person.id")
    name: str
    membership_start_date: int
    membership_status: str
    
    person: Person | None = Relationship(back_populates="get_fit_now_members")
    check_ins: list[GetFitNowCheckIn] = Relationship(back_populates="membership")
    
class Interview(SQLModel, table= True):
    
    __tablename__ = "interview"
     
    rowid: int | None = Field(default=None, primary_key=True)
    person_id: int | None = Field(default=None, foreign_key="person.id")
    transcript: str
    
    person: Person | None = Relationship(back_populates="interviews")
    
class GetFitNowCheckIn(SQLModel, table= True):
    
    __tablename__ = "get_fit_now_check_in"
    
    rowid: int | None = Field(default=None, primary_key=True)
    membership_id: str | None = Field(default=None, foreign_key="get_fit_now_member.id")
    check_in_date: int
    check_in_time: int
    check_out_time: int
    
    membership: GetFitNowMember = Relationship(back_populates="check_ins")
    
class FacebookEventCheckin(SQLModel, table= True):
    
    __tablename__ = "facebook_event_checkin"
    
    rowid: int | None = Field(default=None, primary_key=True)
    person_id: int | None = Field(default=None, foreign_key="person.id")
    event_id: int
    event_name: str
    date: int
    
    person: Person | None = Relationship(back_populates="facebook_event_checkins")
    

# ---------------------------------------------------------------------------
# TODO (9/9) : Table spéciale de validation `Solution` (`__tablename__ = "solution"`)
# ---------------------------------------------------------------------------
# - Sans PK explicite -> mapper `rowid` + colonnes `user: int` et `value: str`.
# - Rappel : ne jamais écrire dedans sur le fichier `.db` d'origine (utiliser
#   `check_solution()` sur copie `:memory:` ou une base de test isolée).
class Solution(SQLModel, table= True):
    
    __tablename__ = "solution"
    
    rowid: int | None = Field(default=None, primary_key=True)
    user: int
    value: str
