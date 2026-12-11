"""Unit tests for JSON persistence."""

import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from stock_manager.models import StockItem
from stock_manager.storage import JsonStorage, StorageError


class JsonStorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.directory = Path(self.temporary_directory.name)
        self.file_path = self.directory / "stock.json"

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_missing_file_creates_empty_json_array(self) -> None:
        storage = JsonStorage(self.file_path)
        self.assertEqual(storage.load(), [])
        self.assertEqual(json.loads(self.file_path.read_text(encoding="utf-8")), [])

    def test_save_and_load_round_trip(self) -> None:
        storage = JsonStorage(self.file_path)
        item = StockItem("record-1", "Fictional Widget", Decimal("9.75"), 12)
        storage.save([item])
        loaded = storage.load()
        self.assertEqual(loaded, [item])

    def test_save_is_atomic_for_complete_record_data(self) -> None:
        storage = JsonStorage(self.file_path)
        storage.save([StockItem("record-1", "Fictional Widget", Decimal("9.75"), 12)])
        raw = json.loads(self.file_path.read_text(encoding="utf-8"))
        self.assertEqual(raw[0]["price"], "9.75")
        self.assertFalse(list(self.directory.glob("*.tmp")))

    def test_corrupt_json_is_backed_up_and_reset(self) -> None:
        self.file_path.write_text("{ broken", encoding="utf-8")
        storage = JsonStorage(self.file_path)
        with self.assertRaises(StorageError) as context:
            storage.load()
        self.assertIn("backup", str(context.exception).casefold())
        backups = list(self.directory.glob("stock.json.corrupt-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(json.loads(self.file_path.read_text(encoding="utf-8")), [])

    def test_invalid_record_shape_is_recovered(self) -> None:
        self.file_path.write_text('[{"id":"x","name":"Demo"}]', encoding="utf-8")
        storage = JsonStorage(self.file_path)
        with self.assertRaises(StorageError):
            storage.load()
        self.assertEqual(json.loads(self.file_path.read_text(encoding="utf-8")), [])


if __name__ == "__main__":
    unittest.main()
