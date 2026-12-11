# Secure Python-Based Stock Management System

A standard-library-only, JSON-backed stock inventory application for local
terminal use. It demonstrates secure input validation, atomic persistence,
unique record IDs, CRUD operations, and safe recovery from missing or damaged
data.

## Project structure

```text
stock_manager/
  main.py
  models.py
  services.py
  storage.py
  validators.py
  data/
    stock.json
  tests/
    test_services.py
    test_storage.py
    test_validators.py
  README.md
  SECURITY.md
```

## Requirements

- Python 3.10 or newer
- No third-party dependencies

## Run the application

From the project directory:

```powershell
cd C:\path\to\Project-Python-based-records-manager
python -m stock_manager.main
```

Use the numbered menu to add, display, search, update, or delete stock. Deleting
an item requires typing `yes`.

## Run tests

From the project directory:

```powershell
python -m unittest discover -s stock_manager\tests -t .
```

## JSON storage

The default data file is `stock_manager/data/stock.json`. The application:

- creates a missing file as `[]`;
- validates all loaded records;
- saves through a temporary file and atomic replace;
- backs up corrupt or invalid JSON to a timestamped `.corrupt-*` file;
- resets corrupted data to an empty valid JSON array after preserving the backup.

## Fictional demonstration data

The initial data contains only fictional examples:

- Fictional Blue Notebook - price 4.50 - quantity 120
- Example USB Cable - price 7.25 - quantity 75
