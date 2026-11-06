# Money App ![icon](./money/assets/icon.png)

## Où est la base de données ?

Linux : `~/.local/share/money`

Windows : `AppData\Local\money`

## Commandes

Légendes :

```
[argument]  : argument obligatoire
<argument>  : argument optionnel
--flag      : flag (optionnel)
```

### Ajouter une opération

`add [amount] [category] <month> <year> <comment>`

Si `month` et `year` ne sont pas précisés, utilise le jour actuel.

### Supprimer une opération

`delete [number]`

`number` est obtenu via la commande `show-month`

### Gérer les catégories

Ajouter une catégorie (ou voir une catégorie existante) : `cat [name] --show-all`

`--show-all` affiche toutes les catégories à la place

Supprimer une catégorie : `cat-delete [name]`

Modifier une catégorie : `cat-edit [name] --change-lock`

Voir toutes les catégories : `all-cat`

### Consulter les opérations d'un mois

`show-month <month> <year>`

Si `month` et `year` ne sont pas précisés, utilise le jour actuel.

### Consulter les opérations d'une année

`show-year <year>`

Si `year` n'est pas précisée, utilise l'année actuelle.

### Consulter les dépenses moyennes d'une année

`show-average <year>`

Si `year` n'est pas précisée, utilise l'année actuelle.

## Développement local

Bibliothèques utilisées :
- `Typer`
- `questionary`

Créer `money/.env` avec `MONEY_ENV=development`.

```bash
# Depuis money/
uv sync
uv run pytest
uv run --env-file .env python src/money/cli.py <ARGS> 

# Build
uv run pyinstaller --onefile --name money --paths src src/money/cli.py --icon assets/icon.ico
```
