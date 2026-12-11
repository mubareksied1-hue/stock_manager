"""Unit tests for stock service CRUD operations."""

import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from stock_manager.services import (
    DuplicateStockError,
    StockNotFoundError,
    StockService,
)
from stock_manager.storage import JsonStorage
from stock_manager.validators import ValidationError


class StockServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.file_path = Path(self.temporary_directory.name) / "stock.json"
        self.service = StockService(JsonStorage(self.file_path))

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_add_item_generates_unique_id_and_persists(self) -> None:
        first = self.service.add_item("Fictional Pen", "1.25", "10")
        second = self.service.add_item("Example Eraser", "0.75", 5)
        self.assertNotEqual(first.id, second.id)
        self.assertEqual(first.price, Decimal("1.25"))
        reloaded = StockService(JsonStorage(self.file_path))
        self.assertEqual(reloaded.list_items(), [first, second])

    def test_list_items_returns_copy(self) -> None:
        item = self.service.add_item("Fictional Pen", "1.25", "10")
        items = self.service.list_items()
        items.clear()
        self.assertEqual(self.service.list_items(), [item])

    def test_search_matches_name_and_id(self) -> None:
        item = self.service.add_item("Fictional Blue Pen", "1.25", "10")
        self.assertEqual(self.service.search("blue"), [item])
        self.assertEqual(self.service.search(item.id[:8]), [item])
        self.assertEqual(self.service.search(" "), [item])

    def test_update_item_changes_only_selected_fields(self) -> None:
        item = self.service.add_item("Fictional Pen", "1.25", "10")
        updated = self.service.update_item(item.id, quantity=25)
        self.assertEqual(updated.name, "Fictional Pen")
        self.assertEqual(updated.price, Decimal("1.25"))
        self.assertEqual(updated.quantity, 25)

    def test_delete_item_removes_and_persists(self) -> None:
        item = self.service.add_item("Fictional Pen", "1.25", "10")
        deleted = self.service.delete_item(item.id)
        self.assertEqual(deleted, item)
        self.assertEqual(self.service.list_items(), [])
        reloaded = StockService(JsonStorage(self.file_path))
        self.assertEqual(reloaded.list_items(), [])

    def test_unknown_item_raises_not_found(self) -> None:
        with self.assertRaises(StockNotFoundError):
            self.service.get_item("missing-id")
        with self.assertRaises(StockNotFoundError):
            self.service.update_item("missing-id", name="New")
        with self.assertRaises(StockNotFoundError):
            self.service.delete_item("missing-id")

    def test_duplicate_name_is_rejected(self) -> None:
        self.service.add_item("Fictional Pen", "1.25", "10")
        with self.assertRaises(DuplicateStockError):
            self.service.add_item("fictional pen", "2.00", "10")

    def test_invalid_add_values_do_not_change_data(self) -> None:
        with self.assertRaises(ValidationError):
            self.service.add_item("", "-1", "-2")
        self.assertEqual(self.service.list_items(), [])


if __name__ == "__main__":
    unittest.main()
