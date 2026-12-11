"""Safe JSON persistence for stock records."""

import json
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .models import StockItem
from .validators import ValidationError, validate_name, validate_price, validate_quantity


class StorageError(Exception):
    """Raised when stock data cannot be safely loaded or saved."""


class JsonStorage:
    """Read and atomically write stock records in a JSON file."""

    def __init__(self, file_path: str | os.PathLike[str]) -> None:
        self.file_path = Path(file_path)

    def load(self) -> list[StockItem]:
        """Load records, returning an empty list for a missing file.

        Corrupt or structurally invalid data is backed up and replaced with
        an empty, valid JSON array so existing data is never silently erased.
        """
        if not self.file_path.exists():
            self.save([])
            return []

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
            if not isinstance(raw_data, list):
                raise ValueError("The JSON root must be an array")
            items = [self._validate_record(record) for record in raw_data]
            return items
        except (json.JSONDecodeError, UnicodeDecodeError, OSError, ValueError) as exc:
            backup_path = self._backup_corrupt_file()
            self.save([])
            raise StorageError(
                f"Corrupted stock data was recovered safely. "
                f"A backup is at {backup_path}"
            ) from exc

    def save(self, items: Iterable[StockItem]) -> None:
        """Persist items atomically with a temporary file and replace."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        file_descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{self.file_path.name}.",
            suffix=".tmp",
            dir=str(self.file_path.parent),
        )
        try:
            with os.fdopen(file_descriptor, "w", encoding="utf-8") as file:
                json.dump(
                    [item.to_dict() for item in items],
                    file,
                    indent=2,
                    ensure_ascii=False,
                    sort_keys=True,
                )
                file.write("\n")
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary_name, self.file_path)
        except (OSError, TypeError, ValueError) as exc:
            try:
                os.unlink(temporary_name)
            except FileNotFoundError:
                pass
            raise StorageError(f"Could not save stock data: {exc}") from exc

    def _validate_record(self, record: object) -> StockItem:
        if not isinstance(record, dict):
            raise ValueError("A stock record must be an object")
        item = StockItem.from_dict(record)
        if not item.id or not item.id.strip():
            raise ValueError("Stock record ID cannot be empty")
        item_name = validate_name(item.name)
        item_price = validate_price(item.price)
        item_quantity = validate_quantity(item.quantity)
        return StockItem(
            id=item.id.strip(),
            name=item_name,
            price=item_price,
            quantity=item_quantity,
        )

    def _backup_corrupt_file(self) -> Path:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup_path = self.file_path.with_name(
            f"{self.file_path.name}.corrupt-{timestamp}"
        )
        try:
            shutil.copy2(self.file_path, backup_path)
        except OSError as exc:
            raise StorageError(
                f"Could not back up corrupted data at {self.file_path}: {exc}"
            ) from exc
        return backup_path
