"""MySQL connection, schema creation, and query helpers."""
import os
import re
from types import SimpleNamespace

from utils.helpers import hash_password

try:
    import mysql.connector
except ImportError:  # Keep the application importable until its dependency is installed.
    mysql = None


class DatabaseManager:
    def __init__(self, db_name=None):
        if mysql is None:
            raise RuntimeError(
                "MySQL support is not installed. Run 'python -m pip install -r requirements.txt'."
            )

        self.db_name = db_name or os.getenv("TAXI_DB_NAME", "taxi")
        if not re.fullmatch(r"[A-Za-z0-9_]+", self.db_name):
            raise ValueError("TAXI_DB_NAME may contain only letters, numbers, and underscores.")

        self.connection_options = {
            "host": os.getenv("TAXI_DB_HOST", "127.0.0.1"),
            "port": int(os.getenv("TAXI_DB_PORT", "3306")),
            "user": os.getenv("TAXI_DB_USER", "root"),
            "password": os.getenv("TAXI_DB_PASSWORD", "Saylex27#"),
            "charset": "utf8mb4",
        }
        self._ensure_database()
        self.conn = mysql.connector.connect(**self.connection_options, database=self.db_name)
        self._create_tables()
        self._seed_defaults()

    def _ensure_database(self):
        connection = mysql.connector.connect(**self.connection_options)
        cursor = connection.cursor()
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{self.db_name}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        connection.commit()
        cursor.close()
        connection.close()

    def _create_tables(self):
        statements = (
            """CREATE TABLE IF NOT EXISTS users (
                id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
                role VARCHAR(20) NOT NULL,
                name VARCHAR(150) NOT NULL,
                address VARCHAR(255) NOT NULL DEFAULT '',
                phone VARCHAR(40) NOT NULL DEFAULT '',
                email VARCHAR(254) NOT NULL,
                password VARCHAR(255) NOT NULL,
                UNIQUE KEY uq_users_email (email)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
            """CREATE TABLE IF NOT EXISTS bookings (
                id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
                customer_id INT UNSIGNED NOT NULL,
                driver_id INT UNSIGNED NULL,
                pickup VARCHAR(255) NOT NULL,
                dropoff VARCHAR(255) NOT NULL,
                trip_date DATE NOT NULL,
                trip_time TIME NOT NULL,
                status VARCHAR(20) NOT NULL DEFAULT 'Pending',
                KEY idx_bookings_customer_date (customer_id, trip_date),
                KEY idx_bookings_driver_status (driver_id, status),
                CONSTRAINT fk_bookings_customer FOREIGN KEY (customer_id)
                    REFERENCES users(id) ON UPDATE CASCADE ON DELETE RESTRICT,
                CONSTRAINT fk_bookings_driver FOREIGN KEY (driver_id)
                    REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
        )
        cursor = self.conn.cursor()
        for statement in statements:
            cursor.execute(statement)
        self.conn.commit()
        cursor.close()

    def _seed_defaults(self):
        """Add each built-in account only when its email is not already present."""
        defaults = (
            ("admin", "Administrator", "admin@gmail.com", "admin123"),
            ("driver", "John Driver", "driver1@gmail.com", "driver123"),
            ("driver", "Bull Driver", "driver2@taxi.com", "driver123"),
        )
        for role, name, email, password in defaults:
            existing = self.fetch_one(
                "SELECT id FROM users WHERE lower(email) = ?",
                (email.lower(),),
            )
            if existing:
                continue
            self.execute(
                "INSERT INTO users (role, name, email, password) VALUES (?, ?, ?, ?)",
                (role, name, email, hash_password(password)),
            )

    @staticmethod
    def _mysql_query(query):
        """Translate the app's portable question-mark parameters for mysql-connector."""
        return query.replace("?", "%s")

    def execute(self, query, params=()):
        cursor = self.conn.cursor()
        try:
            cursor.execute(self._mysql_query(query), params)
            self.conn.commit()
            return SimpleNamespace(rowcount=cursor.rowcount)
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cursor.close()

    def execute_transaction(self, statements, expected_last_rowcount=None):
        """Run several SQL statements together and commit them as one change."""
        cursor = self.conn.cursor()
        try:
            rowcounts = []
            for query, params in statements:
                cursor.execute(self._mysql_query(query), params)
                rowcounts.append(cursor.rowcount)

            if expected_last_rowcount is not None and (
                not rowcounts or rowcounts[-1] != expected_last_rowcount
            ):
                self.conn.rollback()
                return rowcounts

            self.conn.commit()
            return rowcounts
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cursor.close()

    def fetch_all(self, query, params=()):
        cursor = self.conn.cursor(dictionary=True)
        try:
            cursor.execute(self._mysql_query(query), params)
            return cursor.fetchall()
        finally:
            cursor.close()

    def fetch_one(self, query, params=()):
        cursor = self.conn.cursor(dictionary=True)
        try:
            cursor.execute(self._mysql_query(query), params)
            return cursor.fetchone()
        finally:
            cursor.close()

    def close(self):
        self.conn.close()
