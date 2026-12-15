from pathlib import Path

import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def text_to_number(serie: pd.Series) -> pd.Series:
    """Extrait le premier nombre d'une colonne de texte.

    Exemples : "15 min" -> 15.0, "120.5€" -> 120.5, "abc" -> NaN.

    Args:
        serie: colonne de texte.

    Returns:
        Une Series de nombres décimaux (NaN quand aucun nombre n'est trouvé).
    """
    # Expression régulière : des chiffres, éventuellement suivis de .chiffres
    nombres = serie.astype(str).str.extract(r"(\d+(?:\.\d+)?)")[0]
    return pd.to_numeric(nombres, errors="coerce")


def check_columns(data: pd.DataFrame, columns: list[str]) -> None:
    """Vérifie que toutes les colonnes demandées existent.

    Args:
        data: le DataFrame à contrôler.
        columns: les noms de colonnes attendus.

    Raises:
        KeyError: si au moins une colonne est absente.
    """
    missing = [col for col in columns if col not in data.columns]
    if missing:
        raise KeyError(f"Colonnes manquantes : {missing}")


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    return df.drop_duplicates().dropna()


def normalize_txt(serie: pd.Series) -> pd.Series:
    return serie.str.lower().str.strip()


def detect_outliers_iqr(arr: np.ndarray, as_value: bool = False) -> np.ndarray:
    q_data = pd.Series(arr)
    q1 = q_data.quantile(0.25)
    q3 = q_data.quantile(0.75)
    iqr = q3 - q1
    lower_band = q1 - 1.5 * iqr
    upper_band = q3 + 1.5 * iqr
    if as_value:
        return np.array([lower_band, upper_band])
    return (arr < lower_band) | (arr > upper_band)


def calculate_zscore(serie: pd.Series) -> pd.Series:
    return (serie - serie.mean()) / serie.std()


def summary_by(group_col: pd.Series, target_col: pd.Series) -> pd.DataFrame:
    data = pd.DataFrame({"group": group_col, "target": target_col})
    return data.groupby("group")["target"].agg(["count", "mean", "median", "std"])


class DatasetExplorer:
    def __init__(self, raw_data: pd.DataFrame = None, filename: str | None = None):
        if raw_data is None:
            if filename is None:
                raise ValueError("Bad init, no parameter entered")
            else:
                self._raw_data = pd.read_csv(filename)

                if self._raw_data.empty:
                    raise ValueError("raw_data is an emptu DataFrame")
        else:
            self._raw_data = raw_data

            if self._raw_data.empty:
                raise ValueError("raw_data is an emptu DataFrame")

    @property
    def raw_data(self) -> pd.DataFrame:
        return self._raw_data

    @property
    def numeric_columns(self) -> pd.DataFrame:
        return self._raw_data.select_dtypes("number").columns

    def missing_report(self) -> pd.DataFrame:
        missing_data = pd.DataFrame(
            {
                "col_name": self._raw_data.isna().sum().index.tolist(),
                "missing_count": self._raw_data.isna().sum().tolist(),
            }
        )

        missing_data["missing_purcentage"] = (
            missing_data["missing_count"] / self._raw_data.shape[0]
        ) * 100
        missing_data = missing_data.set_index(["col_name"])
        missing_data = missing_data.query("missing_count > 0")

        print(missing_data)

        return missing_data

    def outlier_bounds(self, col: str) -> tuple[float, float]:
        outlier_bounds = detect_outliers_iqr(
            self._raw_data[col].to_numpy(), as_value=True
        )
        return (outlier_bounds[0], outlier_bounds[1])

    def remove_outliers_bounds(self, col: str):
        mask = detect_outliers_iqr(self._raw_data[col].to_numpy())
        print(mask)
        self._raw_data = self._raw_data[~mask]

    def summary_by(self, group_col: str, target_col: str) -> pd.DataFrame:
        return summary_by(self._raw_data[group_col], self._raw_data[target_col])

    def correlation_heatmap(self, output_path: str) -> None:
        print("")

    def group_by(self, col: str) -> pd.DataFrame:
        return self._raw_data.groupby(col)

    def clean_dataframe(self) -> None:
        self._raw_data = clean_dataframe(self._raw_data)

    # --- Préparation ---

    def set_category_order(self, col: str, order: list[str]) -> None:
        """Donne un ordre fixe aux valeurs d'une colonne texte.

        Utile quand l'ordre alphabétique est faux ("15 min" avant "1 min").

        Args:
            col: la colonne à ordonner.
            order: les valeurs dans l'ordre voulu.
        """
        check_columns(self._raw_data, [col])
        self._raw_data[col] = pd.Categorical(
            self._raw_data[col], categories=order, ordered=True
        )

    def add_numeric_column(self, col: str, new_col: str) -> None:
        """Ajoute une version numérique d'une colonne texte ("15 min" -> 15).

        Args:
            col: la colonne texte d'origine.
            new_col: le nom de la nouvelle colonne numérique.
        """
        check_columns(self._raw_data, [col])
        self._raw_data[new_col] = text_to_number(self._raw_data[col])

    # --- Résumés ---
    def key_figures(self, target: str, id_col: str | None = None) -> pd.DataFrame:
        return self.key_figures_data(self.raw_data, target=target, id_col=id_col)

    def key_figures_data(
        self, data: pd.DataFrame, target: str, id_col: str | None = None
    ) -> pd.DataFrame:
        """Résume le jeu de données et une colonne numérique dans un tableau.

        Args:
            target: la colonne numérique à décrire.
            id_col: une colonne d'identifiants pour compter les individus (optionnel).

        Returns:
            Un DataFrame à deux colonnes : "Indicateur" et "Valeur".
        """
        check_columns(data, [target])
        values = data[target]
        nb_rows, nb_cols = data.shape

        indicators = ["Lignes x colonnes", "Valeurs manquantes"]
        results = [f"{nb_rows} x {nb_cols}", int(self.raw_data.isna().sum().sum())]

        # On ajoute le nombre d'individus seulement si on connaît la colonne
        if id_col is not None:
            check_columns(data, [id_col])
            indicators.append("Individus distincts")
            results.append(data[id_col].nunique())

        indicators += [
            f"{target} : moyenne",
            f"{target} : médiane",
            f"{target} : min / max",
        ]
        results += [
            f"{values.mean():.1f} (écart-type {values.std():.1f})",
            f"{values.median():.1f}",
            f"{values.min()} / {values.max()}",
        ]
        return pd.DataFrame({"Indicateur": indicators, "Valeur": results})

    def mean_table(self, rows: str | list[str], cols: str, target: str) -> pd.DataFrame:
        """Tableau croisé des moyennes de `target`.

        Args:
            rows: la ou les colonnes à mettre en lignes.
            cols: la colonne à mettre en colonnes.
            target: la colonne numérique dont on calcule la moyenne.

        Returns:
            Un DataFrame de moyennes arrondies à 0,1.
        """
        table = self._raw_data.pivot_table(
            index=rows, columns=cols, values=target, aggfunc="mean", observed=True
        )
        return table.round(1)

    def gap_between(
        self, rows: str | list[str], col: str, target: str, first: str, second: str
    ) -> pd.DataFrame:
        """Compare deux valeurs d'une colonne (ex. deux régimes, deux groupes).

        Args:
            rows: la ou les colonnes à mettre en lignes.
            col: la colonne qui contient les deux valeurs à comparer.
            target: la colonne numérique comparée.
            first: la valeur de référence.
            second: la valeur comparée à la référence.

        Returns:
            Le tableau des moyennes avec une colonne "ecart" (second - first).
        """
        table = self.mean_table(rows=rows, cols=col, target=target)
        table["ecart"] = (table[second] - table[first]).round(1)
        return table

    def variation_by_id(
        self,
        id_col: str,
        time_col: str,
        target: str,
        start: str,
        end: str,
        keep_cols: list[str] | None = None,
    ) -> pd.DataFrame:
        """Calcule, pour chaque individu, la variation de `target` entre deux moments.

        Args:
            id_col: la colonne d'identifiants (une ligne par individu en sortie).
            time_col: la colonne des moments de mesure.
            target: la colonne numérique mesurée.
            start: le moment de départ (ex. "1 min").
            end: le moment d'arrivée (ex. "30 min").
            keep_cols: des colonnes descriptives à garder (ex. le groupe).

        Returns:
            Une ligne par individu : ses colonnes gardées, une colonne par
            moment et la colonne "variation" (end - start).
        """
        # 1. Une ligne par individu, une colonne par moment
        by_time = self._raw_data.pivot_table(
            index=id_col, columns=time_col, values=target, observed=True
        )
        # Les noms de colonnes deviennent du simple texte
        by_time.columns = by_time.columns.astype(str)

        # 2. Variation entre les deux moments
        by_time["variation"] = by_time[end] - by_time[start]

        # 3. Pas de colonne à garder : on s'arrête là
        if not keep_cols:
            return by_time

        # 4. Sinon, on récupère la 1re valeur de chaque colonne gardée et on joint
        infos = self._raw_data.groupby(id_col, observed=True)[keep_cols].first()
        return infos.join(by_time)

    # --- Filtres ---

    def rows_where(self, col: str, value) -> pd.DataFrame:
        """Renvoie les lignes où `col` vaut `value`.

        Args:
            col: la colonne à filtrer.
            value: la valeur recherchée.

        Returns:
            Les lignes correspondantes (copie de travail).
        """
        check_columns(self._raw_data, [col])
        return self._raw_data[self._raw_data[col] == value]

    def rows_out_of_bounds(self, col: str) -> pd.DataFrame:
        """Renvoie les lignes hors des bornes 1,5 x IQR de la colonne `col`.

        Args:
            col: la colonne numérique à contrôler.

        Returns:
            Les lignes trop basses ou trop hautes.
        """
        # outlier_bounds vient de la classe parente DatasetExplorer
        low, high = self.outlier_bounds(col)
        mask = (self._raw_data[col] < low) | (self._raw_data[col] > high)
        return self._raw_data[mask]

    # --- Corrélations ---

    def add_category_codes(self, col: str, new_col: str) -> None:
        """Ajoute une version numérique d'une colonne catégorielle ordonnée.

        Chaque catégorie reçoit son rang dans l'ordre choisi avec
        `set_category_order` (0, 1, 2...). Exemple : rest=0, walking=1, running=2.

        Args:
            col: la colonne catégorielle (déjà ordonnée).
            new_col: le nom de la nouvelle colonne numérique.

        Raises:
            TypeError: si la colonne n'est pas catégorielle.
        """
        check_columns(self._raw_data, [col])
        if not isinstance(self._raw_data[col].dtype, pd.CategoricalDtype):
            raise TypeError(
                f"{col} n'est pas catégorielle : appelez d'abord set_category_order"
            )
        self._raw_data[new_col] = self._raw_data[col].cat.codes

    def correlation_matrix(self, cols: list[str] | None = None) -> pd.DataFrame:
        """Calcule la matrice de corrélation de Pearson.

        Args:
            cols: les colonnes numériques à comparer. Par défaut, toutes les
                colonnes numériques de la copie de travail.

        Returns:
            Un DataFrame carré de corrélations entre -1 et 1, arrondies à 0,01.
        """
        if cols is None:
            cols = self._raw_data.select_dtypes("number").columns.tolist()
        check_columns(self._raw_data, cols)
        # + 0.0 transforme les « -0.00 » d'arrondi en 0.00, plus lisible
        return self._raw_data[cols].corr().round(2) + 0.0


# --- Fonctions de comparaison ---------------------------------------------------


def rows_with_drop(table: pd.DataFrame, before: str, after: str) -> pd.DataFrame:
    """Garde les lignes où la valeur baisse entre deux colonnes.

    Args:
        table: un tableau avec les colonnes `before` et `after`.
        before: la colonne du premier moment.
        after: la colonne du moment suivant.

    Returns:
        Les lignes où `before` est plus grand que `after`.
    """
    return table[table[before] > table[after]]


# --- Graphiques -----------------------------------------------------------------


def line_by_group(
    data: pd.DataFrame, x: str, y: str, hue: str, title: str, xlabel: str, ylabel: str
):
    """Courbe de la moyenne de `y` selon `x`, une couleur par groupe `hue`.

    Args:
        data: le DataFrame à tracer.
        x: colonne de l'axe horizontal (numérique de préférence).
        y: colonne numérique moyennée.
        hue: colonne des groupes (une couleur chacun).
        title: titre du graphique.
        xlabel: nom de l'axe horizontal.
        ylabel: nom de l'axe vertical.

    Returns:
        L'objet Axes créé par seaborn.
    """
    # errorbar=None : on affiche seulement la moyenne, sans intervalle
    ax = sns.lineplot(data=data, x=x, y=y, hue=hue, marker="o", errorbar=None)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    return ax


def points_by_panel(
    data: pd.DataFrame,
    x: str,
    y: str,
    hue: str,
    col: str,
    title: str,
    xlabel: str,
    ylabel: str,
):
    """Un petit graphique par valeur de `col`, une couleur par groupe `hue`.

    Args:
        data: le DataFrame à tracer.
        x: colonne de l'axe horizontal.
        y: colonne numérique moyennée.
        hue: colonne des groupes (une couleur chacun).
        col: colonne qui crée un panneau par valeur.
        title: titre général.
        xlabel: nom de l'axe horizontal.
        ylabel: nom de l'axe vertical.

    Returns:
        L'objet FacetGrid créé par seaborn.
    """
    grid = sns.catplot(
        data=data, x=x, y=y, hue=hue, col=col, kind="point", errorbar=None
    )
    grid.set_axis_labels(xlabel, ylabel)
    grid.set_titles("{col_name}")
    grid.figure.suptitle(title, y=1.05)
    return grid


def scatter(
    data: pd.DataFrame,
    x: str,
    y: str,
    hue: str,
    title: str,
    xlabel: str,
    ylabel: str,
):
    """Un petit graphique par valeur de `col`, une couleur par groupe `hue`.

    Args:
        data: le DataFrame à tracer.
        x: colonne de l'axe horizontal.
        y: colonne numérique moyennée.
        hue: colonne des groupes (une couleur chacun).
        col: colonne qui crée un panneau par valeur.
        title: titre général.
        xlabel: nom de l'axe horizontal.
        ylabel: nom de l'axe vertical.

    Returns:
        L'objet FacetGrid créé par seaborn.
    """
    grid = sns.scatterplot(data=data, x=x, y=y, hue=hue)
    # grid.set_axis_labels(xlabel, ylabel)
    # grid.set_titles("{col_name}")
    grid.figure.suptitle(title, y=1.05)
    return grid


def horizontal_bars(
    table: pd.DataFrame, value: str, hue: str, title: str, xlabel: str, ylabel: str
):
    """Barres horizontales : une barre par ligne de l'index de `table`.

    Args:
        table: un tableau dont l'index identifie chaque barre (ex. un identifiant).
        value: la colonne numérique à représenter.
        hue: la colonne qui donne la couleur.
        title: titre du graphique.
        xlabel: nom de l'axe horizontal.
        ylabel: nom de l'axe vertical.

    Returns:
        L'objet Axes créé par seaborn.
    """
    # reset_index() : l'index redevient une colonne utilisable par seaborn
    to_plot = table.reset_index()
    label_col = to_plot.columns[0]
    # astype(str) : seaborn traite alors les identifiants comme des étiquettes
    to_plot[label_col] = to_plot[label_col].astype(str)

    ax = sns.barplot(
        data=to_plot, x=value, y=label_col, hue=hue, orient="h", dodge=False
    )
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    return ax


def grouped_bars(
    data: pd.DataFrame,
    x: str,
    y: str,
    hue: str | None,
    title: str,
    xlabel: str,
    ylabel: str,
    col: str | None = None,
):
    """Barres groupées : pour chaque valeur de `x`, une barre par valeur de `hue`.

    Exemple : x = un identifiant, hue = un moment de mesure, y = la mesure.
    Avec `col`, on obtient un panneau par valeur de `col` (plus lisible
    quand il y a beaucoup de valeurs de `x`).

    Args:
        data: le DataFrame à tracer.
        x: colonne de l'axe horizontal (un groupe de barres par valeur).
        y: colonne numérique représentée par la hauteur des barres.
        hue: colonne qui donne une barre (et une couleur) par valeur.
        title: titre général.
        xlabel: nom de l'axe horizontal.
        ylabel: nom de l'axe vertical.
        col: colonne qui crée un panneau par valeur (optionnel).

    Returns:
        L'objet FacetGrid créé par seaborn.
    """
    # Les identifiants deviennent du texte : seaborn les traite comme des étiquettes
    to_plot = data.copy()
    to_plot[x] = to_plot[x].astype(str)

    grid = sns.catplot(
        data=to_plot,
        x=x,
        y=y,
        hue=hue,
        col=col,
        kind="bar",
        errorbar=None,
        sharex=False,  # chaque panneau n'affiche que ses propres valeurs de x
        height=4,
        aspect=1.3,
    )
    grid.set_axis_labels(xlabel, ylabel)
    if col is not None:
        grid.set_titles("{col_name}")
    grid.figure.suptitle(title, y=1.05)
    return grid


def correlation_heatmap(corr: pd.DataFrame, title: str):
    """Affiche une matrice de corrélation sous forme de heatmap.

    Args:
        corr: matrice carrée, par exemple `DatasetExplorerV2.correlation_matrix()`.
        title: titre du graphique.

    Returns:
        L'objet Axes créé par seaborn.
    """
    ax = sns.heatmap(
        corr,
        annot=True,  # écrit la valeur dans chaque case
        fmt=".2f",  # 2 chiffres après la virgule
        cmap="coolwarm",  # bleu = négatif, rouge = positif
        vmin=-1,
        vmax=1,  # échelle fixe : les couleurs restent comparables
        square=True,
    )
    ax.set_title(title)
    return ax
