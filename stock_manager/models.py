"""Domain models for the stock manager."""

from dataclasses import asdict, dataclass
from decimal import Decimal
from typing import Any


@dataclass(frozen=True, slots=True)
class StockItem:
    """A stock item with a unique identifier."""

    id: str
    name: str
    price: Decimal
    quantity: int

    def to_dict(self) -> dict[str, str | int]:
        """Convert the item to a JSON-compatible dictionary."""
        data = asdict(self)
        data["price"] = format(self.price, ".2f")
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "StockItem":
        """Create an item from a persisted JSON dictionary."""
        if not isinstance(data, dict):
            raise ValueError("A stock record must be a JSON object")
        try:
            item_id = data["id"]
            name = data["name"]
            price = data["price"]
            quantity = data["quantity"]
        except KeyError as exc:
            raise ValueError(f"Missing stock record field: {exc.args[0]}") from exc

        if not isinstance(item_id, str) or not isinstance(name, str):
            raise ValueError("Stock ID and name must be strings")
        if isinstance(quantity, bool) or not isinstance(quantity, int):
            raise ValueError("Stock quantity must be an integer")

        try:
            decimal_price = Decimal(str(price))
        except Exception as exc:
            raise ValueError("Stock price must be a decimal number") from exc
        if not decimal_price.is_finite():
            raise ValueError("Stock price must be finite")

        return cls(id=item_id, name=name, price=decimal_price, quantity=quantity)

