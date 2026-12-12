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


class Customer:
    """Represents a buyer in Intorsing System."""

    def __init__(self, customer_id: str, name: str, email: str) -> None:
        if not customer_id or not customer_id.strip():
            raise ValueError("Customer ID cannot be empty.")
        if not name or not name.strip():
            raise ValueError("Customer name cannot be empty.")
        cleaned_email = email.strip() if isinstance(email, str) else ""
        if "@" not in cleaned_email or "." not in cleaned_email.split("@")[-1]:
            raise ValueError("Invalid customer email address.")
        self.customer_id = customer_id.strip()
        self.name = name.strip()
        self.email = cleaned_email

    def to_dict(self) -> dict:
        return {
            "customer_id": self.customer_id,
            "name": self.name,
            "email": self.email,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Customer":
        return cls(
            customer_id=data["customer_id"],
            name=data["name"],
            email=data["email"],
        )


class OrderItem:
    """Represents a line item inside an order."""

    def __init__(self, product: Product, quantity: int) -> None:
        if not isinstance(product, Product):
            raise InvalidProductDataError("OrderItem requires a valid Product instance.")
        if quantity is None or isinstance(quantity, bool) or int(quantity) <= 0:
            raise InvalidProductDataError("Order item quantity must be greater than zero.")
        qty = int(quantity)
        if qty > product.stock:
            raise InsufficientStockError(
                sku=product.sku,
                requested=qty,
                available=product.stock,
            )
        self.product = product
        self.quantity = qty

    @property
    def subtotal(self) -> float:
        return round(self.product.price * self.quantity, 2)

    def to_dict(self) -> dict:
        return {
            "sku": self.product.sku,
            "name": self.product.name,
            "unit_price": self.product.price,
            "quantity": self.quantity,
            "subtotal": self.subtotal,
        }


class Order:
    """Represents a customer order and handles payment and stock deduction."""

    def __init__(
        self,
        order_id: str,
        customer: Customer,
        items: list[OrderItem] | None = None,
        status: str = "PENDING",
    ) -> None:
        if not order_id or not order_id.strip():
            raise ValueError("Order ID cannot be empty.")
        if not isinstance(customer, Customer):
            raise ValueError("Order requires a valid Customer instance.")
        self.order_id = order_id.strip()
        self.customer = customer
        self.items: list[OrderItem] = []
        self.status = status
        if items:
            for item in items:
                self.add_item(item)

    def add_item(self, item: OrderItem) -> None:
        if not isinstance(item, OrderItem):
            raise InvalidProductDataError("Only OrderItem instances can be added.")
        for existing in self.items:
            if existing.product.sku == item.product.sku:
                combined_qty = existing.quantity + item.quantity
                if combined_qty > existing.product.stock:
                    raise InsufficientStockError(
                        sku=existing.product.sku,
                        requested=combined_qty,
                        available=existing.product.stock,
                    )
                existing.quantity = combined_qty
                return
        self.items.append(item)

    def calculate_total(self) -> float:
        return round(sum(item.subtotal for item in self.items), 2)

    def checkout(self, payment_gateway: PaymentGateway) -> bool:
        if not self.items:
            raise ValueError("Cannot checkout an empty order.")
        if not isinstance(payment_gateway, PaymentGateway):
            raise TypeError("payment_gateway must be an instance of PaymentGateway.")

        for item in self.items:
            if item.quantity > item.product.stock:
                raise InsufficientStockError(
                    sku=item.product.sku,
                    requested=item.quantity,
                    available=item.product.stock,
                )

        total_amount = self.calculate_total()
        payment_gateway.process_payment(total_amount)

        for item in self.items:
            item.product.decrease_stock(item.quantity)

        self.status = "PAID"
        return True

    def to_dict(self) -> dict:
        return {
            "order_id": self.order_id,
            "customer": self.customer.to_dict(),
            "items": [item.to_dict() for item in self.items],
            "total": self.calculate_total(),
            "status": self.status,
        }