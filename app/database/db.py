import sqlite3
import os
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional


class BusinessDatabase:
    """
    Database interface for business operational records (Customers, Orders, Inventory, Transactions).
    Runs on SQLite for zero-setup portability.
    """

    def __init__(self, db_path: str = "business_ops.db"):
        self.db_path = db_path
        self._initialize_database()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize_database(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Create Customers table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                tier TEXT NOT NULL,
                lifetime_spend REAL NOT NULL,
                account_status TEXT DEFAULT 'ACTIVE'
            )
            """)

            # Create Orders table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                amount REAL NOT NULL,
                status TEXT NOT NULL,
                delivered_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            )
            """)

            # Create Inventory table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS inventory (
                product_id TEXT PRIMARY KEY,
                product_name TEXT NOT NULL,
                stock_quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL
            )
            """)

            # Create Transactions table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id TEXT PRIMARY KEY,
                order_id TEXT NOT NULL,
                customer_id TEXT NOT NULL,
                type TEXT NOT NULL,
                amount REAL NOT NULL,
                status TEXT NOT NULL,
                idempotency_key TEXT UNIQUE,
                reason TEXT,
                created_at TEXT NOT NULL
            )
            """)

            conn.commit()

        self._seed_default_data()

    def _seed_default_data(self):
        """Seed realistic enterprise records if database is empty."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM customers")
            if cursor.fetchone()[0] > 0:
                return  # Already seeded

            now = datetime.now()
            yesterday = (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
            two_days_ago = (now - timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")
            forty_days_ago = (now - timedelta(days=40)).strftime("%Y-%m-%d %H:%M:%S")

            # Seed Customers
            customers = [
                ("4928", "Sarah Connor", "sarah.connor@example.com", "Gold VIP", 1450.00, "ACTIVE"),
                ("1002", "John Doe", "john.doe@example.com", "Standard", 120.00, "ACTIVE"),
                ("7781", "Elena Vance", "elena.vance@example.com", "Platinum VIP", 6800.00, "ACTIVE"),
                ("9999", "Suspicious User", "fraud@tempmail.com", "Standard", 35.00, "FLAGGED")
            ]
            cursor.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?)", customers)

            # Seed Orders
            orders = [
                ("1082", "4928", "UltraSound Wireless Headphones", 89.50, "DELIVERED", yesterday, two_days_ago),
                ("1083", "4928", "Ergonomic Mechanical Keyboard", 249.00, "DELIVERED", yesterday, two_days_ago),
                ("2005", "1002", "USB-C Fast Charging Hub", 35.00, "DELIVERED", forty_days_ago, forty_days_ago),
                ("3010", "7781", "4K Quantum Gaming Monitor", 499.00, "DELIVERED", yesterday, two_days_ago)
            ]
            cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)", orders)

            # Seed Inventory
            inventory = [
                ("PROD-01", "UltraSound Wireless Headphones", 45, 89.50),
                ("PROD-02", "Ergonomic Mechanical Keyboard", 12, 249.00),
                ("PROD-03", "USB-C Fast Charging Hub", 0, 35.00),
                ("PROD-04", "4K Quantum Gaming Monitor", 5, 499.00)
            ]
            cursor.executemany("INSERT INTO inventory VALUES (?, ?, ?, ?)", inventory)

            conn.commit()

    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_customer(self, customer_id: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_order_with_customer(self, order_id: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT o.*, c.name as customer_name, c.email as customer_email, 
                   c.tier as customer_tier, c.account_status, c.lifetime_spend
            FROM orders o
            JOIN customers c ON o.customer_id = c.customer_id
            WHERE o.order_id = ?
            """, (order_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def record_transaction(self, tx_id: str, order_id: str, customer_id: str,
                           tx_type: str, amount: float, status: str,
                           idempotency_key: str, reason: str) -> Dict[str, Any]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("""
            INSERT INTO transactions (transaction_id, order_id, customer_id, type, amount, status, idempotency_key, reason, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (tx_id, order_id, customer_id, tx_type, amount, status, idempotency_key, reason, now))
            conn.commit()
            return {
                "transaction_id": tx_id,
                "order_id": order_id,
                "amount": amount,
                "status": status,
                "idempotency_key": idempotency_key,
                "timestamp": now
            }


# Global singleton instance
db_engine = BusinessDatabase()
