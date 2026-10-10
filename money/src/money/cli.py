"""Money App entry point"""

import datetime
import sqlite3
from pathlib import Path
from typing import Annotated, Optional
from rich.console import Console
from rich.table import Table
import typer
from money.db_connector import get_connection, Operation
import money.db_api as db


app = typer.Typer()
console = Console()

CURRENT_DATE = datetime.datetime.now()
CURRENT_MONTH = CURRENT_DATE.month
CURRENT_YEAR = CURRENT_DATE.year
DB_PATH = "money.db"


def check_month(month: int):
    """Checks if a month is correct. Raises an exception otherwise."""
    if month < 0 or month > 12:
        console.print("[red]Erreur: mois non valide.[/red]")
        raise typer.Exit()


def check_year(year: int):
    """Checks if a year is correct. Raises an exception otherwise."""
    if year < 0:
        console.print("[red]Erreur: année non valide.[/red]")
        raise typer.Exit()


@app.command()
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
            db.edit_category(conn, name, change_lock)
            console.print("Catégorie modifiée", style="green")
        except (ValueError, sqlite3.Error) as e:
            console.print(f"Erreur : {e}", style="red")
            raise typer.Exit(1) from e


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
        db.add_category(conn, name)
        console.print(f"Catégorie {name} ajoutée", style="green")


@app.command()
def show_month(
    month: Annotated[Optional[int], typer.Option(help="Mois")] = CURRENT_MONTH,
    year: Annotated[Optional[int], typer.Option(help="Année")] = CURRENT_YEAR,
    export: Annotated[Optional[bool], typer.Option(help="Exporter en PNG")] = False,
):
    """Affiche les statistiques d'un mois. Utilise le mois et l'année actuel si non fournis."""

    # dépenses et gains du mois en € par catégories


@app.command()
def show_year(
    year: Annotated[Optional[int], typer.Option(help="Année")] = CURRENT_YEAR,
    export: Annotated[Optional[bool], typer.Option(help="Exporter en PNG")] = False,
):
    """Affiche les statistiques d'une année. Utilise l'année actuelle si non fournie."""

    # dépenses et gains annuels par catégories : tableau en € et % plus graphique si possible
    # dépenses et gains de tous les mois en € par catégories


@app.command()
def csv(file: Annotated[Path, typer.Argument(help="Chemin du fichier CSV")]):
    """Importe les opérations depuis un fichier CSV. Les catégories sont ajoutées automatiquement."""

    # créer une catégorie si elle n'existe pas


if __name__ == "__main__":
    app()
