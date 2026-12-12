"""Business service layer for Intorsing System."""

from __future__ import annotations

from exceptions.custom_exceptions import (
    InsufficientStockError,
    InvalidProductDataError,
    PaymentFailedError,
)
from models.base import PaymentGateway
from models.domain import Customer, Order, OrderItem, Product
from storage.persistence import JsonStorage


class IntorsingService:
    """Coordinates inventory, customers, orders, payment processing, and JSON persistence."""

    def __init__(self, storage: JsonStorage | None = None) -> None:
        self.storage = storage or JsonStorage()
        self.products: dict[str, Product] = {}
        self.customers: dict[str, Customer] = {}
        self.orders: dict[str, Order] = {}
        self.load_from_storage()

    def load_from_storage(self) -> None:
        """Load persisted state into service dictionaries."""
        loaded_products, loaded_customers, loaded_orders = self.storage.load_state()
        self.products = {p.sku: p for p in loaded_products}
        self.customers = {c.customer_id: c for c in loaded_customers}
        self.orders = {o.order_id: o for o in loaded_orders}

    def save_to_storage(self) -> None:
        """Persist current service state to JSON."""
        self.storage.save_state(
            products=list(self.products.values()),
            customers=list(self.customers.values()),
            orders=list(self.orders.values()),
        )

    def add_product(
        self,
        sku: str,
        name: str,
        price: float,
        stock: int = 0,
        auto_save: bool = True,
    ) -> Product:
        """Register a new product in inventory."""
        product = Product(sku=sku, name=name, price=price, stock=stock)
        if product.sku in self.products:
            raise InvalidProductDataError(f"Product with SKU '{product.sku}' already exists.")
        self.products[product.sku] = product
        if auto_save:
            self.save_to_storage()
        return product

    def restock_product(self, sku: str, quantity: int, auto_save: bool = True) -> Product:
        """Add stock to an existing product."""
        product = self.get_product(sku)
        product.increase_stock(quantity)
        if auto_save:
            self.save_to_storage()
        return product

    def get_product(self, sku: str) -> Product:
        """Retrieve a product by SKU."""
        normalized_sku = str(sku).strip().upper()
        product = self.products.get(normalized_sku)
        if product is None:
            raise InvalidProductDataError(f"Product with SKU '{normalized_sku}' not found.")
        return product

    def register_customer(
        self,
        customer_id: str,
        name: str,
        email: str,
        auto_save: bool = True,
    ) -> Customer:
        """Register a new customer."""
        customer = Customer(customer_id=customer_id, name=name, email=email)
        if customer.customer_id in self.customers:
            raise ValueError(f"Customer with ID '{customer.customer_id}' already exists.")
        self.customers[customer.customer_id] = customer
        if auto_save:
            self.save_to_storage()
        return customer

    def get_customer(self, customer_id: str) -> Customer:
        """Retrieve a customer by ID."""
        cleaned_id = str(customer_id).strip()
        customer = self.customers.get(cleaned_id)
        if customer is None:
            raise ValueError(f"Customer with ID '{cleaned_id}' not found.")
        return customer

    def create_order(
        self,
        order_id: str,
        customer_id: str,
        raw_items: list[tuple[str, int]],
        auto_save: bool = True,
    ) -> Order:
        """Create an order from (sku, quantity) pairs after validating stock."""
        cleaned_order_id = str(order_id).strip()
        if not cleaned_order_id:
            raise ValueError("Order ID cannot be empty.")
        if cleaned_order_id in self.orders:
            raise ValueError(f"Order with ID '{cleaned_order_id}' already exists.")

        customer = self.get_customer(customer_id)
        order = Order(order_id=cleaned_order_id, customer=customer)

        for sku, qty in raw_items:
            product = self.get_product(sku)
            if int(qty) > product.stock:
                raise InsufficientStockError(
                    sku=product.sku,
                    requested=int(qty),
                    available=product.stock,
                )
            order.add_item(OrderItem(product=product, quantity=int(qty)))

        self.orders[order.order_id] = order
        if auto_save:
            self.save_to_storage()
        return order

    def process_order_checkout(
        self,
        order_id: str,
        payment_gateway: PaymentGateway,
        auto_save: bool = True,
    ) -> bool:
        """Execute checkout on an existing order and save updated stock/order status."""
        cleaned_order_id = str(order_id).strip()
        order = self.orders.get(cleaned_order_id)
        if order is None:
            raise ValueError(f"Order with ID '{cleaned_order_id}' not found.")
        if order.status == "PAID":
            raise PaymentFailedError(f"Order '{order.order_id}' has already been paid.")

        result = order.checkout(payment_gateway)
        if result and auto_save:
            self.save_to_storage()
        return result
