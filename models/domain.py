"""Domain models - Intorsing System."""

from exceptions.custom_exceptions import (
    InsufficientStockError,
    InvalidProductDataError,
    PaymentFailedError,
)
from models.base import PaymentGateway


class CreditCardPayment(PaymentGateway):
    """Payment method using a credit card within a transaction limit."""

    def __init__(
        self,
        gateway_name: str,
        card_last4: str,
        credit_limit: float,
    ) -> None:
        super().__init__(gateway_name)
        cleaned_last4 = card_last4.strip()
        if len(cleaned_last4) != 4 or not cleaned_last4.isdigit():
            raise ValueError("Card last4 must be 4 digits.")
        if credit_limit <= 0:
            raise ValueError("Credit limit must be greater than zero.")
        self.card_last4 = cleaned_last4
        self.credit_limit = float(credit_limit)

    def process_payment(self, amount: float) -> bool:
        if amount <= 0:
            raise PaymentFailedError("Payment amount must be greater than zero.")
        if amount > self.credit_limit:
            raise PaymentFailedError(
                f"Amount {amount:.2f} exceeds credit limit {self.credit_limit:.2f} on card ending {self.card_last4}."
            )
        return True


class EWalletPayment(PaymentGateway):
    """Payment method using an e-wallet balance."""

    def __init__(
        self,
        gateway_name: str,
        account_id: str,
        balance: float,
    ) -> None:
        super().__init__(gateway_name)
        if not account_id or not account_id.strip():
            raise ValueError("Account ID cannot be empty.")
        if balance < 0:
            raise ValueError("Balance cannot be negative.")
        self.account_id = account_id.strip()
        self.balance = float(balance)

    def process_payment(self, amount: float) -> bool:
        if amount <= 0:
            raise PaymentFailedError("Payment amount must be greater than zero.")
        if amount > self.balance:
            raise PaymentFailedError(
                f"Insufficient e-wallet balance for account '{self.account_id}'."
            )
        self.balance -= float(amount)
        return True


class Product:
    """Represents a sellable item in Intorsing inventory."""

    def __init__(self, sku: str, name: str, price: float, stock: int = 0) -> None:
        if not self.is_valid_sku(sku):
            raise InvalidProductDataError(f"Invalid SKU format: '{sku}'.")
        if not name or not name.strip():
            raise InvalidProductDataError("Product name cannot be empty.")
        self.sku = sku.strip().upper()
        self.name = name.strip()
        self.price = price
        self.stock = stock

    @property
    def price(self) -> float:
        return self.__price

    @price.setter
    def price(self, value: float) -> None:
        if value is None or isinstance(value, bool) or float(value) <= 0:
            raise InvalidProductDataError("Product price must be greater than zero.")
        self.__price = float(value)

    @property
    def stock(self) -> int:
        return self.__stock

    @stock.setter
    def stock(self, value: int) -> None:
        if value is None or isinstance(value, bool) or int(value) < 0:
            raise InvalidProductDataError("Product stock cannot be negative.")
        self.__stock = int(value)

    def increase_stock(self, quantity: int) -> None:
        if quantity <= 0:
            raise InvalidProductDataError("Quantity to add must be greater than zero.")
        self.stock = self.stock + int(quantity)

    def decrease_stock(self, quantity: int) -> None:
        if quantity <= 0:
            raise InvalidProductDataError("Quantity to deduct must be greater than zero.")
        if int(quantity) > self.stock:
            raise InsufficientStockError(
                sku=self.sku,
                requested=int(quantity),
                available=self.stock,
            )
        self.stock = self.stock - int(quantity)

    def to_dict(self) -> dict:
        return {
            "sku": self.sku,
            "name": self.name,
            "price": self.price,
            "stock": self.stock,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Product":
        return cls(
            sku=data["sku"],
            name=data["name"],
            price=data["price"],
            stock=data.get("stock", 0),
        )

    @staticmethod
    def is_valid_sku(sku: str) -> bool:
        if not isinstance(sku, str):
            return False
        cleaned = sku.strip()
        return len(cleaned) >= 3 and cleaned.replace("-", "").replace("_", "").isalnum()