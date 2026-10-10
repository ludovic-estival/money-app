"""Functions for generating tables"""

from rich.table import Table
from rich.markup import escape


def create_monthly_table(
    ops: list[tuple[float, str, str]], year: int, month: int
) -> Table:
    """Creates and returns a table with monthly incomes and expenses"""

    table = Table(title=f"Opérations {month:02d}/{year}")
    table.add_column("Catégorie", style="bold")
    table.add_column("Montant", justify="right")
    table.add_column("Commentaire", overflow="fold")

    for amount, category, comment in ops:
        style = "green" if amount > 0 else "red"
        table.add_row(
            escape(category or ""),
            f"[{style}]{amount:.2f}[/{style}]",
            escape(comment or ""),
        )

    return table


def create_annual_table(ops: dict[str, dict[int, float]], title: str) -> Table:
    """Creates and returns a table with annual incomes and expenses"""

    grand_total = sum(sum(months.values()) for months in ops.values())

    table = Table(title=title)
    table.add_column("Catégorie", style="bold")

    for m in range(1, 13):
        table.add_column(str(m), justify="right")
    table.add_column("Total", justify="right", style="cyan")  # total in €
    table.add_column("Total", justify="right", style="cyan")  # total in %

    for category in sorted(ops):
        months = ops[category]
        cells = [f"{months[m]:.2f}" if m in months else "0" for m in range(1, 13)]
        total = sum(months.values())
        pct = sum(months.values()) / grand_total * 100 if grand_total else 0
        table.add_row(category, *cells, f"{total:.1f}", f"{pct:.1f} %")

    return table
