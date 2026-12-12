# Intorsing System

Sistem manajemen inventori dan pemrosesan pesanan e-commerce berbasis **Python 3.12** yang dikembangkan sebagai **Capstone Project 2 Pemrograman Berorientasi Objek (CSP2171 — Opsi B)**.

## Fitur & Konsep Utama

- **Abstraksi & Polimorfisme Pembayaran:**
    Kelas abstrak `PaymentGateway` dengan implementasi `CreditCardPayment` dan `EWalletPayment`.
- **Pemodelan Domain & Enkapsulasi:**
    Entitas `Product`, `Customer`, `OrderItem`, dan `Order` dengan proteksi atribut harga dan stok (`__price`, `__stock`) menggunakan properti/setter, validasi SKU (`@staticmethod`), serta serialisasi `to_dict()` dan `from_dict()`.
- **Layanan Bisnis Terpusat:**
    `IntorsingService` di `models/services.py` untuk mengelola produk, pelanggan, pembuatan pesanan, proses *checkout*, dan sinkronisasi data.
- **Persistensi JSON:**
    `JsonStorage` di `storage/persistence.py` menggunakan `pathlib.Path` dan `json` untuk menyimpan serta memuat ulang status sistem ke berkas JSON (`data/app_data.json`).
- **Custom Exceptions & Error Handling:**
    Hirarki eksepsi (`IntorsingError`, `InvalidProductDataError`, `InsufficientStockError`, `PaymentFailedError`) yang ditangani menggunakan blok `try-except-else-finally` pada `main.py`.

## Struktur Proyek
'''
capstone_project/
├── data/
│   ├── .gitkeep
│   └── app_data.json              # Berkas penyimpanan status data (JSON)
├── docs/
│   └── class_diagram.md           # Diagram kelas sistem
├── exceptions/
│   ├── .gitkeep
│   └── custom_exceptions.py       # Hirarki custom exception
├── models/
│   ├── .gitkeep
│   ├── base.py                    # Abstract base class (PaymentGateway)
│   ├── domain.py                  # Kelas domain & metode pembayaran
│   └── services.py                # Layanan bisnis (IntorsingService)
├── storage/
│   ├── .gitkeep
│   └── persistence.py             # Modul baca/tulis JSON (JsonStorage)
├── .gitignore
├── main.py                        # Titik masuk & skenario demo alur sukses/gagal
└── README.md'''