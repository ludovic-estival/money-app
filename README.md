# Money App

## Commandes

Légendes :

```
[argument]  : argument obligatoire
<argument>  : argument optionnel
--flag      : flag (optionnel)
```

### Ajouter une opération

`add [amount] [category] <month> <year> <comment>`

### Gérer les catégories

Ajouter une catégorie (ou voir une catégorie existante) : `cat [name]`

Supprimer une catégorie : `cat-delete [name]`

Modifier une catégorie : `cat-edit [name] --change-lock`



### Consulter les opérations d'un mois

`show-month <month> <year> --export`

### Consulter les opérations d'une année

`show-year <year> --export`

### Importer depuis un CSV

`csv [file]`



## Développement local

Bibliothèques utilisées :
- `Typer`
- `questionary`

```bash
# Depuis money/
uv sync
uv run pytest
uv run python src/money/cli.py <ARGS>
```
