"""Input validation helpers."""

from decimal import Decimal, InvalidOperation


class ValidationError(ValueError):
    """Raised when user or persisted input is invalid."""


MAX_NAME_LENGTH = 100
MAX_PRICE = Decimal("9999999.99")
MAX_QUANTITY = 1_000_000_000


def validate_name(value: object) -> str:
    """Validate and normalize a stock item name."""
    if not isinstance(value, str):
        raise ValidationError("Name must be text.")
    name = value.strip()
    if not 2 <= len(name) <= MAX_NAME_LENGTH:
        raise ValidationError(
            f"Name must contain between 2 and {MAX_NAME_LENGTH} characters."
        )
    if any(ord(character) < 32 or ord(character) == 127 for character in name):
        raise ValidationError("Name contains invalid control characters.")
    return name


def validate_price(value: object) -> Decimal:
    """Validate a price and enforce a maximum of two decimal places."""
    if isinstance(value, bool):
        raise ValidationError("Price must be a number.")
    if isinstance(value, Decimal):
        price = value
    elif isinstance(value, (int, float, str)):
        try:
            price = Decimal(str(value).strip())
        except (InvalidOperation, AttributeError):
            raise ValidationError("Price must be a valid number.") from None
    else:
        raise ValidationError("Price must be a valid number.")

    if not price.is_finite():
        raise ValidationError("Price must be finite.")
    if price < 0:
        raise ValidationError("Price cannot be negative.")
    if price > MAX_PRICE:
        raise ValidationError(f"Price cannot exceed {MAX_PRICE:.2f}.")
    if price.as_tuple().exponent < -2:
        raise ValidationError("Price cannot have more than two decimal places.")
    return price.quantize(Decimal("0.01"))


def validate_quantity(value: object) -> int:
    """Validate a stock quantity."""
    if isinstance(value, bool):
        raise ValidationError("Quantity must be a whole number.")
    if isinstance(value, int):
        quantity = value
    elif isinstance(value, str):
        try:
            quantity = int(value.strip())
        except ValueError:
            raise ValidationError("Quantity must be a whole number.") from None
    else:
        raise ValidationError("Quantity must be a whole number.")

    if quantity < 0:
        raise ValidationError("Quantity cannot be negative.")
    if quantity > MAX_QUANTITY:
        raise ValidationError(
            f"Quantity cannot exceed {MAX_QUANTITY:,}."
        )
    return quantity


def validate_record_id(value: object) -> str:
    """Validate a record ID supplied by a caller."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError("Record ID is required.")
    return value.strip()

