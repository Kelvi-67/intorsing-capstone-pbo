"""JSON persistence helpers for Intorsing System."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from models.domain import Customer, Order, OrderItem, Product


class JsonStorage:
    """Reads and writes Intorsing System state to a JSON file."""

    def __init__(self, file_path: str | Path = Path("data/app_data.json")) -> None:
        self.file_path = Path(file_path)

    def save_state(
        self,
        products: list[Product],
        customers: list[Customer],
        orders: list[Order],
    ) -> Path:
        """Persist products, customers, and orders to JSON."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        payload: dict[str, Any] = {
            "products": [product.to_dict() for product in products],
            "customers": [customer.to_dict() for customer in customers],
            "orders": [order.to_dict() for order in orders],
        }
        self.file_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return self.file_path

    def load_state(self) -> tuple[list[Product], list[Customer], list[Order]]:
        """Load products, customers, and orders from JSON if the file exists."""
        if not self.file_path.exists():
            return [], [], []

        raw_text = self.file_path.read_text(encoding="utf-8").strip()
        if not raw_text:
            return [], [], []

        data: dict[str, Any] = json.loads(raw_text)

        products = [
            Product.from_dict(item) for item in data.get("products", [])
        ]
        product_map: dict[str, Product] = {p.sku: p for p in products}

        customers = [
            Customer.from_dict(item) for item in data.get("customers", [])
        ]
        customer_map: dict[str, Customer] = {c.customer_id: c for c in customers}

        orders: list[Order] = []
        for raw_order in data.get("orders", []):
            customer_data = raw_order.get("customer", {})
            customer_id = customer_data.get("customer_id", "")
            customer = customer_map.get(customer_id)
            if customer is None and customer_data:
                customer = Customer.from_dict(customer_data)
            if customer is None:
                continue

            status = raw_order.get("status", "PENDING")
            items: list[OrderItem] = []
            for raw_item in raw_order.get("items", []):
                sku = str(raw_item.get("sku", "")).strip().upper()
                qty = int(raw_item.get("quantity", 0))
                product = product_map.get(sku)
                if product is None or qty <= 0:
                    continue

                if status == "PAID":
                    # Paid orders already deducted stock earlier; restore temporarily to rebuild OrderItem.
                    product.increase_stock(qty)
                    try:
                        items.append(OrderItem(product=product, quantity=qty))
                    finally:
                        product.decrease_stock(qty)
                else:
                    items.append(OrderItem(product=product, quantity=qty))

            orders.append(
                Order(
                    order_id=raw_order["order_id"],
                    customer=customer,
                    items=items,
                    status=status,
                )
            )

        return products, customers, orders
