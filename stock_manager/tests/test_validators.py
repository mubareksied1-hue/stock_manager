
import unittest
from decimal import Decimal

from stock_manager.validators import (
    ValidationError,
    validate_name,
    validate_price,
    validate_quantity,
    validate_record_id,
)


class ValidatorTests(unittest.TestCase):
    def test_name_is_trimmed_and_validated(self) -> None:
        self.assertEqual(validate_name("  Demo Item  "), "Demo Item")

    def test_name_rejects_short_or_control_value(self) -> None:
        with self.assertRaises(ValidationError):
            validate_name(" ")
        with self.assertRaises(ValidationError):
            validate_name("Bad\nName")

    def test_price_accepts_two_decimal_places(self) -> None:
        self.assertEqual(validate_price("12.50"), Decimal("12.50"))

    def test_price_rejects_negative_infinite_and_extra_places(self) -> None:
        for value in (-1, "Infinity", "1.001", None):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    validate_price(value)

    def test_quantity_accepts_nonnegative_integer(self) -> None:
        self.assertEqual(validate_quantity("42"), 42)
        self.assertEqual(validate_quantity(0), 0)

    def test_quantity_rejects_invalid_values(self) -> None:
        for value in (-1, "two", True, 1.5, None):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    validate_quantity(value)

    def test_record_id_must_be_nonempty_text(self) -> None:
        self.assertEqual(validate_record_id("  abc  "), "abc")
        for value in ("", "   ", None, 42):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    validate_record_id(value)


if __name__ == "__main__":
    unittest.main()
