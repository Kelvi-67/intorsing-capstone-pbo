# Rancangan Awal Kelas - Intorsing System

## Komponen Utama
- PaymentGateway (ABC) di models/base.py: kontrak metode pembayaran process_payment(amount: float) -> bool
- CreditCardPayment dan EWalletPayment di models/domain.py: implementasi metode pembayaran turunan PaymentGateway
- Product di models/domain.py: pengelolaan produk beserta atribut privat dan validasi nilai
- Customer, OrderItem, dan Order di models/domain.py: pengelolaan pelanggan, item pesanan, dan transaksi pesanan
- OrderService di models/services.py: alur pemrosesan pesanan, pengurangan stok, pembayaran, dan penyimpanan data
- JsonStorageManager di storage/persistence.py: baca/tulis data menggunakan pathlib.Path dan json
- Hirarki exception di exceptions/custom_exceptions.py: penanganan error domain aplikasi
