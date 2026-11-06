"""Money App entry point"""

import os
import datetime
import sqlite3
from pathlib import Path
from typing import Annotated, Optional
from rich.console import Console
from platformdirs import user_data_dir
import typer
import questionary
import money.db_api as db
import money.tables as tables
from money.db_connector import get_connection, Operation

app = typer.Typer()
console = Console()

env = os.getenv("MONEY_ENV", "production").lower()

if env in ("dev", "development"):
    db_name = "money_dev.db"
else:
    db_name = "money.db"

CURRENT_DATE = datetime.datetime.now()
CURRENT_MONTH = CURRENT_DATE.month
CURRENT_YEAR = CURRENT_DATE.year

# Linux: ~/.local/share/money
# Windows: AppData\Local\money
DB_DIR = Path(user_data_dir("money"))
DB_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DB_DIR / db_name


def check_month(month: int):
    """Checks if a month is correct. Raises an exception otherwise."""
    if month < 0 or month > 12:
        console.print("Erreur: mois non valide.", style="red")
        raise typer.Exit()


def check_year(year: int):
    """Checks if a year is correct. Raises an exception otherwise."""
    if year < 0:
        console.print("Erreur: année non valide.", style="red")
        raise typer.Exit()


# Without changing the context, negative numbers are interpreted
# as options
@app.command(context_settings={"ignore_unknown_options": True})
def add(
    amount: Annotated[float, typer.Argument(help="Montant de l'opération")],
    category: Annotated[str, typer.Argument(help="Catégorie")],
    month: Annotated[Optional[int], typer.Option(help="Mois")] = CURRENT_MONTH,
    year: Annotated[Optional[int], typer.Option(help="Année")] = CURRENT_YEAR,
    comment: Annotated[Optional[str], typer.Option(help="Description")] = None,
):
    """Ajoute une opération. Utilise le mois et l'année actuel si non fournis."""

    check_year(year)
    check_month(month)

    op = Operation(amount, category, month, year, comment)

    with get_connection(DB_PATH) as conn:
        try:
            db.add_operation(conn, op)
            console.print("Opération ajoutée", style="green")
        except (sqlite3.Error, ValueError) as e:
            console.print(f"Erreur : {e}", style="red")
            raise typer.Exit(1) from e


@app.command()
def cat_delete(name: Annotated[str, typer.Argument(help="Nom")]):
    """Supprime une catégorie."""

    with get_connection(DB_PATH) as conn:
        try:
            if questionary.confirm("Confirmer la suppression").ask():
                ops = db.get_operations_from_category(conn, name)

                if len(ops) > 0:
                    console.print(
                        f"Cette catégorie contient {len(ops)} opérations !", style="red"
                    )

                    if questionary.confirm("Confirmer la suppression").ask():
                        db.delete_category(conn, name)
                        console.print("Catégorie supprimée", style="green")
        except ValueError as e:
            console.print(f"Erreur : {e}", style="red")


@app.command()
def cat_edit(
    name: Annotated[str, typer.Argument(help="Nom")],
    change_lock: Annotated[
        Optional[bool], typer.Option(help="Inverser le verrou")
    ] = False,
):
    """Modifie une catégorie."""

    with get_connection(DB_PATH) as conn:
        try:
            if questionary.confirm("Confirmer la modification").ask():
                db.edit_category(conn, name, change_lock)
                console.print("Catégorie modifiée", style="green")
        except (ValueError, sqlite3.Error) as e:
            console.print(f"Erreur : {e}", style="red")
            raise typer.Exit(1) from e


@app.command()
def all_cat():
    """Affiche toutes les catégories."""

    with get_connection(DB_PATH) as conn:
        categories = db.get_categories(conn)
        table = tables.create_categories_table(categories)
        console.print(table)


@app.command()
def cat(name: Annotated[str, typer.Argument(help="Nom")]):
    """Ajoute une nouvelle catégorie. Affiche la catégorie si elle existe déjà."""

    with get_connection(DB_PATH) as conn:
        category = db.get_category(conn, name)

        # Category already exists
        if category:
            if category.locked:
                console.print("Cette catégorie existe ([yellow]verrouillée[/yellow])")
            else:
                console.print("Cette catégorie existe ([blue]non verrouillée[/blue])")
            raise typer.Exit()

        # Category does not exist
        if questionary.confirm("Confirmer l'ajout").ask():
            db.add_category(conn, name)
            console.print(f"Catégorie {name} ajoutée", style="green")


@app.command()
def show_month(
    month: Annotated[Optional[int], typer.Option(help="Mois")] = CURRENT_MONTH,
    year: Annotated[Optional[int], typer.Option(help="Année")] = CURRENT_YEAR,
):
    """Affiche les statistiques d'un mois. Utilise le mois et l'année actuel si non fournis."""

    with get_connection(DB_PATH) as conn:
        ops = db.get_operations_from_date(conn, month, year)
        table = tables.create_monthly_table(ops, year, month)
        console.print(table)


@app.command()
def show_year(
    year: Annotated[Optional[int], typer.Option(help="Année")] = CURRENT_YEAR,
):
    """Affiche les statistiques d'une année. Utilise l'année actuelle si non fournie."""

    with get_connection(DB_PATH) as conn:
        for condition, title in (
            ("> 0", f"Revenus {year}"),
            ("< 0", f"Dépenses {year}"),
        ):
            ops = db.get_total_by_category_by_month(conn, year, condition)
            table = tables.create_annual_table(ops, title)
            console.print(table)


@app.command()
def delete(op: Annotated[int, typer.Argument(help="Numéro de l'opération")]):
    """Supprime une opération"""

    with get_connection(DB_PATH) as conn:
        o = db.get_operation_from_id(conn, op)

        if not o:
            console.print("Erreur: opération non trouvée.", style="red")
            raise typer.Exit()

        console.print(
            f"Opération trouvée: {o.amount} - {o.category} - {o.month}/{o.year}"
        )

        if questionary.confirm("Confirmer la suppression ?").ask():
            db.delete_operation(conn, op)
            console.print("Opération supprimée", style="green")


@app.command()
def show_average(
    year: Annotated[Optional[int], typer.Option(help="Année")] = CURRENT_YEAR,
):
    """
    Affiche la moyenne des dépenses par catégories pour une année.
    Utilise l'année actuelle si non fournie.
    """

    with get_connection(DB_PATH) as conn:
        averages = db.get_yearly_average_expenses(conn, year)
        table = tables.create_average_table(averages, f"Dépenses moyennes de {year}")
        console.print(table)


if __name__ == "__main__":
    app()
