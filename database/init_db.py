import sqlite3
import json
from datetime import datetime, timedelta
import random

def init_database():
    """Initialize the SQLite database with mock data"""
    conn = sqlite3.connect('shopassist.db')
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT,
            image_url TEXT,
            stock_quantity INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT UNIQUE NOT NULL,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            total_amount REAL NOT NULL,
            status TEXT NOT NULL,
            shipping_address TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (order_id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            payment_id TEXT UNIQUE NOT NULL,
            order_id TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            transaction_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_id) REFERENCES orders (order_id)
        )
    ''')
    
    # Insert mock products
    products = [
        ("MacBook Pro 16-inch", "Laptops", 2499.99, "Powerful laptop for professionals", "https://example.com/macbook.jpg", 50),
        ("Dell XPS 13", "Laptops", 1299.99, "Ultrabook with great performance", "https://example.com/dell-xps.jpg", 30),
        ("Laptop Bag", "Accessories", 79.99, "Premium laptop carrying case", "https://example.com/laptop-bag.jpg", 100),
        ("Cooling Pad", "Accessories", 49.99, "USB-powered laptop cooling pad", "https://example.com/cooling-pad.jpg", 75),
        ("Wireless Mouse", "Accessories", 39.99, "Ergonomic wireless mouse", "https://example.com/mouse.jpg", 200),
        ("Mechanical Keyboard", "Accessories", 149.99, "RGB mechanical keyboard", "https://example.com/keyboard.jpg", 60),
        ("Monitor 27-inch", "Monitors", 399.99, "4K Ultra HD monitor", "https://example.com/monitor.jpg", 40),
        ("Gaming Headset", "Audio", 199.99, "High-quality gaming headset", "https://example.com/headset.jpg", 80),
        ("Webcam HD", "Accessories", 89.99, "1080p HD webcam", "https://example.com/webcam.jpg", 90),
        ("USB-C Hub", "Accessories", 69.99, "Multi-port USB-C hub", "https://example.com/usb-hub.jpg", 120)
    ]
    
    cursor.executemany('''
        INSERT OR REPLACE INTO products (name, category, price, description, image_url, stock_quantity)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', products)
    
    # Insert mock orders
    orders = [
        ("ORD-001", "John Doe", "john@example.com", 2579.98, "delivered", "123 Main St, City, State 12345"),
        ("ORD-002", "Jane Smith", "jane@example.com", 1349.98, "in_transit", "456 Oak Ave, City, State 12345"),
        ("ORD-003", "Bob Johnson", "bob@example.com", 289.98, "out_for_delivery", "789 Pine St, City, State 12345"),
        ("ORD-004", "Alice Brown", "alice@example.com", 199.99, "processing", "321 Elm St, City, State 12345"),
        ("ORD-005", "Charlie Wilson", "charlie@example.com", 149.99, "delivered", "654 Maple Ave, City, State 12345")
    ]
    
    cursor.executemany('''
        INSERT OR REPLACE INTO orders (order_id, customer_name, customer_email, total_amount, status, shipping_address)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', orders)
    
    # Insert mock order items
    order_items = [
        ("ORD-001", 1, 1, 2499.99),  # MacBook Pro
        ("ORD-001", 3, 1, 79.99),    # Laptop Bag
        ("ORD-002", 2, 1, 1299.99),  # Dell XPS
        ("ORD-002", 4, 1, 49.99),    # Cooling Pad
        ("ORD-003", 5, 2, 39.99),    # Wireless Mouse (2x)
        ("ORD-003", 6, 1, 149.99),   # Mechanical Keyboard
        ("ORD-003", 7, 1, 399.99),   # Monitor
        ("ORD-004", 8, 1, 199.99),   # Gaming Headset
        ("ORD-005", 9, 1, 89.99),    # Webcam
        ("ORD-005", 10, 1, 69.99)    # USB-C Hub
    ]
    
    cursor.executemany('''
        INSERT OR REPLACE INTO order_items (order_id, product_id, quantity, price)
        VALUES (?, ?, ?, ?)
    ''', order_items)
    
    # Insert mock payments
    payments = [
        ("PAY-001", "ORD-001", 2579.98, "success", "credit_card", "TXN-001"),
        ("PAY-002", "ORD-002", 1349.98, "success", "paypal", "TXN-002"),
        ("PAY-003", "ORD-003", 289.98, "success", "credit_card", "TXN-003"),
        ("PAY-004", "ORD-004", 199.99, "pending", "bank_transfer", None),
        ("PAY-005", "ORD-005", 149.99, "success", "credit_card", "TXN-005")
    ]
    
    cursor.executemany('''
        INSERT OR REPLACE INTO payments (payment_id, order_id, amount, status, payment_method, transaction_id)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', payments)
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == "__main__":
    init_database()
