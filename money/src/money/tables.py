"""Functions for generating tables"""

from rich.table import Table
from rich.markup import escape
from money.db_connector import Category, Operation


def create_categories_table(ops: list[tuple[Category, int]]) -> Table:
    """
    Creates and returns a table to display categories and their total number of operations.
    """

    table = Table(title="Toutes les catégories")
    table.add_column("Catégorie")
    table.add_column("Nombre d'opérations")
    table.add_column("Etat")

    for cat, total in ops:
        if cat.locked:
            state = "[yellow]Verrouillée[/yellow]"
        else:
            state = "[cyan]Non verrouillée[/cyan]"

        table.add_row(cat.name, f"{total}", state)

    return table


def create_monthly_table(ops: list[Operation], year: int, month: int) -> Table:
    """Creates and returns a table with monthly incomes and expenses"""

    table = Table(title=f"Opérations {month:02d}/{year}")
    table.add_column("Catégorie", style="bold")
    table.add_column("Montant", justify="right")
    table.add_column("Commentaire", overflow="fold")
    table.add_column("N°")

    grand_total = sum(o.amount for o in ops)

    for op in ops:
        style = "green" if op.amount > 0 else "red"
        table.add_row(
            escape(op.category or ""),
            f"[{style}]{op.amount:.2f}[/{style}]",
            escape(op.comment or ""),
            f"{op.op_id}",
        )

    table.add_row(*["" for _ in range(1, 4)])
    table.add_row("Total", f"{grand_total:.2f}")

    return table


def create_annual_table(ops: dict[str, dict[int, float]], title: str) -> Table:
    """Creates and returns a table with annual incomes and expenses"""

    grand_total = sum(sum(months.values()) for months in ops.values())

    table = Table(title=title)
    table.add_column("Catégorie", style="bold")

    for m in range(1, 13):
        table.add_column(str(m), justify="right")
    table.add_column("Total", justify="right", style="cyan")  # total in €
    table.add_column("Total", justify="right", style="yellow")  # total in %

    for category in sorted(ops):
        months = ops[category]
        cells = [f"{months[m]:.2f}" if m in months else "0" for m in range(1, 13)]
        total = sum(months.values())
        pct = sum(months.values()) / grand_total * 100 if grand_total else 0
        table.add_row(category, *cells, f"{total:.2f}", f"{pct:.2f} %")

    table.add_row(*["" for _ in range(1, 16)])
    table.add_row("Total", *["" for _ in range(1, 13)], f"{grand_total:.2f}", "100 %")

    return table


def create_average_table(ops: list[tuple[str, float]], title: str) -> Table:
    """Creates and returns a table for categories and their average expense amount."""

    table = Table(title=title)
    table.add_column("Catégorie", style="bold")
    table.add_column("Total en €", justify="right", style="cyan")

    for category, average in ops:
        # average: converting to a positive number + round
        table.add_row(category, f"{-average:.2f}")

    return table
