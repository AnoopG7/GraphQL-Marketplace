"""
Seed script to populate the Online Marketplace database with test data.

Run:  python seed_data.py
"""

from datetime import datetime
from database import init_db, SessionLocal
from models import (
    Seller, Product, Customer, Order, OrderItem, Payment,
    ProductCategory, OrderStatus, PaymentStatus,
)


def seed():
    init_db()
    db = SessionLocal()

    try:
        # ── Check if data already exists ──────────────────
        if db.query(Seller).count() > 0:
            print("Database already seeded. Skipping.")
            return

        # ══════════════════════════════════════════════════
        #  SELLERS
        # ══════════════════════════════════════════════════
        sellers = [
            Seller(name="TechGadgets Inc.", email="sales@techgadgets.com", rating=4.7),
            Seller(name="BookWorm Store", email="contact@bookworm.com", rating=4.9),
            Seller(name="FashionHub", email="support@fashionhub.com", rating=4.3),
            Seller(name="HomeEssentials", email="info@homeessentials.com", rating=4.5),
        ]
        db.add_all(sellers)
        db.flush()

        # ══════════════════════════════════════════════════
        #  PRODUCTS
        # ══════════════════════════════════════════════════
        products = [
            # TechGadgets Inc.
            Product(seller_id=sellers[0].id, name="Wireless Mouse", category=ProductCategory.ELECTRONICS, price=29.99, stock=50),
            Product(seller_id=sellers[0].id, name="Mechanical Keyboard", category=ProductCategory.ELECTRONICS, price=89.99, stock=30),
            Product(seller_id=sellers[0].id, name="USB-C Hub", category=ProductCategory.ELECTRONICS, price=45.00, stock=25),
            # BookWorm Store
            Product(seller_id=sellers[1].id, name="Python Crash Course", category=ProductCategory.BOOKS, price=35.99, stock=100),
            Product(seller_id=sellers[1].id, name="Clean Code", category=ProductCategory.BOOKS, price=42.50, stock=60),
            Product(seller_id=sellers[1].id, name="Design Patterns", category=ProductCategory.BOOKS, price=55.00, stock=40),
            # FashionHub
            Product(seller_id=sellers[2].id, name="Cotton T-Shirt", category=ProductCategory.CLOTHING, price=19.99, stock=200),
            Product(seller_id=sellers[2].id, name="Denim Jacket", category=ProductCategory.CLOTHING, price=79.99, stock=15),
            Product(seller_id=sellers[2].id, name="Running Shoes", category=ProductCategory.SPORTS, price=120.00, stock=0),  # out of stock!
            # HomeEssentials
            Product(seller_id=sellers[3].id, name="Coffee Maker", category=ProductCategory.HOME, price=65.00, stock=20),
            Product(seller_id=sellers[3].id, name="Desk Lamp", category=ProductCategory.HOME, price=34.99, stock=45),
        ]
        db.add_all(products)
        db.flush()

        # ══════════════════════════════════════════════════
        #  CUSTOMERS
        # ══════════════════════════════════════════════════
        customers = [
            Customer(name="Alice Johnson", email="alice@example.com"),
            Customer(name="Bob Smith", email="bob@example.com"),
            Customer(name="Carol Williams", email="carol@example.com"),
        ]
        db.add_all(customers)
        db.flush()

        # ══════════════════════════════════════════════════
        #  ORDERS (with items and payments)
        # ══════════════════════════════════════════════════

        # Order 1: Alice buys a Wireless Mouse + Python Crash Course
        order1 = Order(
            customer_id=customers[0].id,
            status=OrderStatus.DELIVERED,
            total_amount=29.99 + 35.99,
        )
        db.add(order1)
        db.flush()

        order1_items = [
            OrderItem(order_id=order1.id, product_id=products[0].id, quantity=1, price_at_purchase=29.99),
            OrderItem(order_id=order1.id, product_id=products[3].id, quantity=1, price_at_purchase=35.99),
        ]
        db.add_all(order1_items)

        payment1 = Payment(order_id=order1.id, amount=65.98, status=PaymentStatus.PAID, paid_at=datetime(2026, 2, 15))
        db.add(payment1)

        # Deduct stock
        products[0].stock -= 1  # Wireless Mouse: 50 -> 49
        products[3].stock -= 1  # Python Crash Course: 100 -> 99

        # Order 2: Bob buys 2x Cotton T-Shirts + Desk Lamp
        order2 = Order(
            customer_id=customers[1].id,
            status=OrderStatus.SHIPPED,
            total_amount=(19.99 * 2) + 34.99,
        )
        db.add(order2)
        db.flush()

        order2_items = [
            OrderItem(order_id=order2.id, product_id=products[6].id, quantity=2, price_at_purchase=19.99),
            OrderItem(order_id=order2.id, product_id=products[10].id, quantity=1, price_at_purchase=34.99),
        ]
        db.add_all(order2_items)

        payment2 = Payment(order_id=order2.id, amount=74.97, status=PaymentStatus.PAID, paid_at=datetime(2026, 2, 20))
        db.add(payment2)

        # Deduct stock
        products[6].stock -= 2   # Cotton T-Shirt: 200 -> 198
        products[10].stock -= 1  # Desk Lamp: 45 -> 44

        # Order 3: Alice buys a Mechanical Keyboard (placed, not yet paid)
        order3 = Order(
            customer_id=customers[0].id,
            status=OrderStatus.PLACED,
            total_amount=89.99,
        )
        db.add(order3)
        db.flush()

        order3_items = [
            OrderItem(order_id=order3.id, product_id=products[1].id, quantity=1, price_at_purchase=89.99),
        ]
        db.add_all(order3_items)

        payment3 = Payment(order_id=order3.id, amount=89.99, status=PaymentStatus.PENDING)
        db.add(payment3)

        # Deduct stock
        products[1].stock -= 1  # Mechanical Keyboard: 30 -> 29

        db.commit()
        print("✓ Database seeded successfully!")
        print(f"  - {db.query(Seller).count()} sellers")
        print(f"  - {db.query(Product).count()} products")
        print(f"  - {db.query(Customer).count()} customers")
        print(f"  - {db.query(Order).count()} orders")
        print(f"  - {db.query(OrderItem).count()} order items")
        print(f"  - {db.query(Payment).count()} payments")

    except Exception as e:
        db.rollback()
        print(f"✗ Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
