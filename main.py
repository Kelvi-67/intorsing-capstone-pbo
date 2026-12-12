"""Entry point and interactive/scripted demo for Intorsing System."""

from __future__ import annotations

from pathlib import Path

from exceptions.custom_exceptions import (
    InsufficientStockError,
    IntorsingError,
    InvalidProductDataError,
    PaymentFailedError,
)
from models.domain import CreditCardPayment, EWalletPayment
from models.services import IntorsingService
from storage.persistence import JsonStorage


def run_demo(data_file: Path = Path("data/app_data.json"), reset_first: bool = True) -> None:
    """Run normal flow and exception handling scenarios for Intorsing System."""
    if reset_first and data_file.exists():
        data_file.unlink()

    service = IntorsingService(JsonStorage(data_file))

    print("=== 1. REGISTRASI PRODUK & PELANGGAN ===")
    try:
        service.add_product("SKU-01", "Keyboard Mechanical", 250000, 10, auto_save=False)
        service.add_product("SKU-02", "Mouse Wireless", 150000, 3, auto_save=False)
        service.register_customer("CUST-01", "Kelvi", "kelvi@example.com", auto_save=False)
        service.register_customer("CUST-02", "Bradlee", "bradlee@example.com", auto_save=False)
        service.save_to_storage()
    except IntorsingError as exc:
        print(f"Gagal mendaftarkan data awal: {exc}")
    else:
        print("Produk dan pelanggan berhasil didaftarkan ke penyimpanan.")
    finally:
        print(f"Jumlah produk aktif: {len(service.products)} | Pelanggan: {len(service.customers)}")

    print("\n=== 2. ALUR CHECKOUT SUKSES (E-WALLET) ===")
    try:
        order_ok = service.create_order("ORD-001", "CUST-01", [("SKU-01", 2)])
        wallet = EWalletPayment("GoPay", "08123456789", 1000000)
        service.process_order_checkout("ORD-001", wallet)
    except IntorsingError as exc:
        print(f"Checkout gagal: {exc}")
    else:
        print(
            f"Order {order_ok.order_id} sukses ({order_ok.status}), "
            f"Total: {order_ok.calculate_total():.0f}, "
            f"Sisa stok SKU-01: {service.get_product('SKU-01').stock}, "
            f"Sisa saldo GoPay: {wallet.balance:.0f}"
        )
    finally:
        print("Tahap checkout e-wallet selesai diproses.")

    print("\n=== 3. SKENARIO GAGAL: STOK TIDAK MENCUKUPI ===")
    try:
        service.create_order("ORD-002", "CUST-02", [("SKU-02", 10)])
    except InsufficientStockError as exc:
        print(f"Tertangkap InsufficientStockError: {exc}")
    else:
        print("Seharusnya gagal karena stok tidak cukup.")
    finally:
        print(f"Stok SKU-02 tetap aman: {service.get_product('SKU-02').stock}")

    print("\n=== 4. SKENARIO GAGAL: LIMIT KARTU KREDIT KURANG ===")
    try:
        service.create_order("ORD-003", "CUST-02", [("SKU-02", 2)])
        card = CreditCardPayment("Visa", "4242", 100000)
        service.process_order_checkout("ORD-003", card)
    except PaymentFailedError as exc:
        print(f"Tertangkap PaymentFailedError: {exc}")
    else:
        print("Seharusnya gagal karena limit kartu kurang.")
    finally:
        print(f"Status ORD-003: {service.orders['ORD-003'].status}")

    print("\n=== 5. SKENARIO GAGAL: DATA PRODUK TIDAK VALID ===")
    try:
        service.add_product("BAD", "Produk Invalid", -10000, 5)
    except InvalidProductDataError as exc:
        print(f"Tertangkap InvalidProductDataError: {exc}")
    else:
        print("Seharusnya gagal karena data produk tidak valid.")
    finally:
        print(f"File data tersimpan di: {data_file}")


if __name__ == "__main__":
    run_demo()