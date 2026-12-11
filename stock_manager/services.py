"""Stock service and business operations."""

import uuid
from decimal import Decimal
from typing import Iterable

from .models import StockItem
from .storage import JsonStorage
from .validators import ValidationError, validate_name, validate_price, validate_quantity, validate_record_id


class StockNotFoundError(LookupError):
    """Raised when a stock record does not exist."""


class DuplicateStockError(ValueError):
    """Raised when a stock name is already in use."""


class StockService:
    """Coordinate validation, CRUD operations, and persistence."""

    def __init__(self, storage: JsonStorage) -> None:
        self.storage = storage
        self._items = storage.load()

    def list_items(self) -> list[StockItem]:
        """Return a copy of all stock items."""
        return list(self._items)

    def search(self, query: object) -> list[StockItem]:
        """Search names and IDs using a case-insensitive substring."""
        if not isinstance(query, str):
            raise ValidationError("Search text must be text.")
        needle = query.strip().casefold()
        if not needle:
            return self.list_items()
        return [
            item
            for item in self._items
            if needle in item.name.casefold() or needle in item.id.casefold()
        ]

    def add_item(
        self,
        name: object,
        price: object,
        quantity: object,
    ) -> StockItem:
        """Add and persist a validated stock item."""
        validated_name = validate_name(name)
        validated_price = validate_price(price)
        validated_quantity = validate_quantity(quantity)
        self._ensure_unique_name(validated_name)

        item_id = str(uuid.uuid4())
        while any(item.id == item_id for item in self._items):
            item_id = str(uuid.uuid4())
        item = StockItem(item_id, validated_name, validated_price, validated_quantity)
        updated = [*self._items, item]
        self.storage.save(updated)
        self._items = updated
        return item

    def get_item(self, item_id: object) -> StockItem:
        """Return one item by ID."""
        validated_id = validate_record_id(item_id)
        for item in self._items:
            if item.id == validated_id:
                return item
        raise StockNotFoundError(f"No stock item found with ID {validated_id}.")

    def update_item(
        self,
        item_id: object,
        name: object | None = None,
        price: object | None = None,
        quantity: object | None = None,
    ) -> StockItem:
        """Update selected fields and persist the replacement."""
        validated_id = validate_record_id(item_id)
        index = next(
            (index for index, item in enumerate(self._items) if item.id == validated_id),
            None,
        )
        if index is None:
            raise StockNotFoundError(f"No stock item found with ID {validated_id}.")

        current = self._items[index]
        new_name = validate_name(name) if name is not None else current.name
        new_price = validate_price(price) if price is not None else current.price
        new_quantity = (
            validate_quantity(quantity) if quantity is not None else current.quantity
        )
        self._ensure_unique_name(new_name, excluding_id=validated_id)
        replacement = StockItem(validated_id, new_name, new_price, new_quantity)
        updated = list(self._items)
        updated[index] = replacement
        self.storage.save(updated)
        self._items = updated
        return replacement

    def delete_item(self, item_id: object) -> StockItem:
        """Delete and persist removal of an item."""
        validated_id = validate_record_id(item_id)
        for index, item in enumerate(self._items):
            if item.id == validated_id:
                updated = list(self._items)
                del updated[index]
                self.storage.save(updated)
                self._items = updated
                return item
        raise StockNotFoundError(f"No stock item found with ID {validated_id}.")

    def _ensure_unique_name(
        self,
        name: str,
        excluding_id: str | None = None,
    ) -> None:
        normalized = name.casefold()
        for item in self._items:
            if item.id != excluding_id and item.name.casefold() == normalized:
                raise DuplicateStockError(
                    f"A stock item named '{item.name}' already exists."
                )
