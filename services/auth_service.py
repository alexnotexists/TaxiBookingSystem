"""Authentication and account management."""
import hmac
import re

from user import Administrator, Customer, Driver
from utils.helpers import hash_password


class AuthService:
    def __init__(self, db):
        self.db = db

    def login(self, email, password, role=None):
        row = self.db.fetch_one(
            "SELECT * FROM users WHERE lower(email) = ?",
            (email.strip().lower(),),
        )
        if row is None or not password:
            return None
        password = str(password)
        stored_password = str(row["password"] or "")
        hashed_password = hash_password(password)
        stored_bytes = stored_password.encode("utf-8")
        if hmac.compare_digest(stored_bytes, hashed_password.encode("utf-8")):
            pass
        elif hmac.compare_digest(stored_bytes, password.encode("utf-8")):
            # Accept old accounts that stored passwords directly, then upgrade
            # them to the current hash after the owner proves the password.
            try:
                self.db.execute("UPDATE users SET password = ? WHERE id = ?", (hashed_password, row["id"]))
            except Exception:
                # A valid legacy account must still be able to sign in if this
                # database user can read accounts but cannot update passwords.
                pass
        else:
            return None
        row["role"] = str(row["role"]).strip().lower()
        if role and row["role"] != str(role).strip().lower():
            return None
        return self._make_user(row)

    @staticmethod
    def _make_user(row):
        user_class = {"customer": Customer, "driver": Driver, "admin": Administrator}.get(row["role"])
        if user_class is None:
            return None
        return user_class(row["id"], row["name"], row["email"], row["address"], row["phone"])

    def get_drivers(self):
        rows = self.db.fetch_all("SELECT * FROM users WHERE role = 'driver' ORDER BY name")
        return [self._make_user(row) for row in rows]

    def remove_driver(self, driver_id):
        driver = self.db.fetch_one(
            "SELECT id FROM users WHERE id = ? AND role = 'driver'", (driver_id,)
        )
        if driver is None:
            raise ValueError("That driver account could not be found.")

        rowcounts = self.db.execute_transaction([
            (
                "UPDATE bookings SET driver_id = NULL, status = 'Pending' "
                "WHERE driver_id = ? AND status = 'Assigned'",
                (driver_id,),
            ),
            ("DELETE FROM users WHERE id = ? AND role = 'driver'", (driver_id,)),
        ], expected_last_rowcount=1)
        if not rowcounts or rowcounts[-1] != 1:
            raise ValueError("The driver account could not be removed. Refresh and try again.")
        return rowcounts[0]

    def register_customer(self, name, address, phone, email, password):
        return self.register_account("customer", name, address, phone, email, password)

    def register_driver(self, name, address, phone, email, password):
        return self.register_account("driver", name, address, phone, email, password)

    def register_account(self, role, name, address, phone, email, password):
        role = role.strip().lower()
        if role not in ("customer", "driver"):
            raise ValueError("Choose Customer or Driver as the account type.")
        name, address, phone, email = (value.strip() for value in (name, address, phone, email))
        email = email.lower()
        if not all((name, address, phone, email, password)):
            raise ValueError("Please complete every field.")
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise ValueError("Enter a valid email address.")
        if len(password) < 8:
            raise ValueError("Use a password with at least 8 characters.")
        try:
            existing = self.db.fetch_one("SELECT id FROM users WHERE lower(email) = ?", (email,))
            if existing:
                raise ValueError("An account already exists for that email.")
            result = self.db.execute(
                "INSERT INTO users (role, name, address, phone, email, password) VALUES (?, ?, ?, ?, ?, ?)",
                (role, name, address, phone, email, hash_password(password)),
            )
            if result.rowcount != 1:
                raise RuntimeError("The database did not confirm that the account was inserted.")
            saved = self.db.fetch_one(
                "SELECT id, role, name, email, address, phone FROM users WHERE lower(email) = ?",
                (email,),
            )
            if saved is None:
                raise RuntimeError("The account was not found after saving.")
        except ValueError:
            raise
        except Exception as error:
            raise RuntimeError(f"The account could not be saved to the MySQL users table: {error}") from error
        return self._make_user(saved)
