"""Custom exceptions for Intorsing System."""


class IntorsingError(Exception):
    """Base exception for Intorsing System."""


class InvalidProductDataError(IntorsingError):
    """Raised when product or order item data is invalid."""


class InsufficientStockError(IntorsingError):
    """Raised when requested quantity exceeds available stock."""

    def __init__(self, sku: str, requested: int, available: int, message: str | None = None) -> None:
        self.sku = sku
        self.requested = requested
        self.available = available
        msg = message or (
            f"Insufficient stock for SKU '{sku}': requested {requested}, available {available}."
        )
        super().__init__(msg)


class PaymentFailedError(IntorsingError):
    """Raised when a payment cannot be processed."""
