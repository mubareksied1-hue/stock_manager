from decimal import Decimal
from pathlib import Path
from typing import NoReturn

from .services import DuplicateStockError, StockNotFoundError, StockService
from .storage import JsonStorage, StorageError
from .validators import ValidationError


DATA_FILE = Path(__file__).resolve().parent / "data" / "stock.json"


def print_items(items: list) -> None:
    """Print stock items in a readable table."""
    if not items:
        print("No stock items found.")
        return
    print("\nID                                   Name                 Price       Qty")
    print("-" * 81)
    for item in items:
        print(
            f"{item.id:<36} {item.name:<20.20} "
            f"{item.price:>10.2f} {item.quantity:>8}"
        )


def prompt_optional(prompt: str) -> str:
    return input(prompt).strip()


def run_menu(service: StockService) -> NoReturn:
    while True:
        print(
            "\nStock Manager\n"
            "1. Add item\n"
            "2. Display all items\n"
            "3. Search items\n"
            "4. Update item\n"
            "5. Delete item\n"
            "6. Exit"
        )
        choice = input("Choose an option (1-6): ").strip()
        try:
            if choice == "1":
                name = prompt_optional("Name: ")
                price = prompt_optional("Price: ")
                quantity = prompt_optional("Quantity: ")
                item = service.add_item(name, price, quantity)
                print(f"Added '{item.name}' with ID {item.id}.")
            elif choice == "2":
                print_items(service.list_items())
            elif choice == "3":
                query = prompt_optional("Search name or ID: ")
                print_items(service.search(query))
            elif choice == "4":
                item_id = prompt_optional("Item ID: ")
                print("Leave a field blank to keep its current value.")
                name = prompt_optional("New name: ")
                price = prompt_optional("New price: ")
                quantity = prompt_optional("New quantity: ")
                item = service.update_item(
                    item_id,
                    name if name else None,
                    price if price else None,
                    quantity if quantity else None,
                )
                print(f"Updated '{item.name}'.")
            elif choice == "5":
                item_id = prompt_optional("Item ID: ")
                item = service.get_item(item_id)
                confirmation = prompt_optional(
                    f"Delete '{item.name}'? This cannot be undone (yes/no): "
                ).casefold()
                if confirmation == "yes":
                    service.delete_item(item_id)
                    print("Item deleted.")
                else:
                    print("Deletion cancelled.")
            elif choice == "6":
                print("Goodbye.")
                raise SystemExit(0)
            else:
                print("Invalid option. Enter a number from 1 to 6.")
        except (ValidationError, DuplicateStockError, StockNotFoundError) as exc:
            print(f"Error: {exc}")
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye.")
            raise SystemExit(0)


def main() -> int:
    try:
        service = StockService(JsonStorage(DATA_FILE))
    except StorageError as exc:
        print(f"Warning: {exc}")
        print("The application will continue with an empty stock list.")
        service = StockService(JsonStorage(DATA_FILE))
    run_menu(service)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (StorageError, KeyboardInterrupt):
        raise SystemExit(1)
