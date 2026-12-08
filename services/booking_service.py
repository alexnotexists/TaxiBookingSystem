"""Booking creation and role-specific trip actions."""
from datetime import datetime, timedelta


class BookingService:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def _clean_trip(pickup, dropoff, trip_date, trip_time):
        pickup, dropoff = pickup.strip(), dropoff.strip()
        trip_date, trip_time = trip_date.strip(), trip_time.strip()
        if not all((pickup, dropoff, trip_date, trip_time)):
            raise ValueError("Enter both locations, a date, and a pickup time.")
        if pickup.casefold() == dropoff.casefold():
            raise ValueError("Pickup and drop-off must be different locations.")
        try:
            trip = datetime.strptime(f"{trip_date} {trip_time}", "%Y-%m-%d %H:%M")
        except ValueError as error:
            raise ValueError("Use date YYYY-MM-DD and time HH:MM (24-hour).") from error
        if trip < datetime.now().replace(second=0, microsecond=0):
            raise ValueError("Choose a pickup time in the future.")
        return pickup, dropoff, trip_date, trip_time

    def create_booking(self, customer_id, pickup, dropoff, trip_date, trip_time):
        values = self._clean_trip(pickup, dropoff, trip_date, trip_time)
        self.db.execute(
            "INSERT INTO bookings (customer_id, pickup, dropoff, trip_date, trip_time) VALUES (?, ?, ?, ?, ?)",
            (customer_id, *values),
        )

    def update_booking(self, booking_id, customer_id, pickup, dropoff, trip_date, trip_time):
        values = self._clean_trip(pickup, dropoff, trip_date, trip_time)
        row = self.db.fetch_one(
            "SELECT status FROM bookings WHERE id = ? AND customer_id = ?",
            (booking_id, customer_id),
        )
        if row is None:
            raise ValueError("This booking could not be found.")
        if row["status"] not in ("Pending", "Assigned"):
            raise ValueError("Only active bookings can be changed.")
        self.db.execute(
            "UPDATE bookings SET pickup = ?, dropoff = ?, trip_date = ?, trip_time = ?, driver_id = NULL, status = 'Pending' WHERE id = ? AND customer_id = ?",
            (*values, booking_id, customer_id),
        )

    def cancel_booking(self, booking_id, customer_id):
        row = self.db.fetch_one(
            "SELECT status FROM bookings WHERE id = ? AND customer_id = ?",
            (booking_id, customer_id),
        )
        if row is None:
            raise ValueError("This booking could not be found.")
        if row["status"] in ("Completed", "Cancelled"):
            raise ValueError("This booking is already closed.")
        self.db.execute("UPDATE bookings SET status = 'Cancelled' WHERE id = ? AND customer_id = ?",
                        (booking_id, customer_id))

    def get_customer_bookings(self, customer_id):
        return self._booking_rows("WHERE b.customer_id = ?", (customer_id,))

    def get_available_bookings(self):
        return self._booking_rows("WHERE b.status = 'Pending' AND b.driver_id IS NULL")

    def get_driver_bookings(self, driver_id):
        return self._booking_rows("WHERE b.driver_id = ? AND b.status IN ('Assigned', 'Completed')", (driver_id,))

    def get_all_bookings(self):
        return self._booking_rows()

    def _booking_rows(self, where="", params=()):
        rows = self.db.fetch_all(
            """SELECT b.*, c.name AS customer_name, d.name AS driver_name
               FROM bookings b
               JOIN users c ON c.id = b.customer_id
               LEFT JOIN users d ON d.id = b.driver_id
               """ + where + " ORDER BY b.trip_date DESC, b.trip_time DESC, b.id DESC",
            params,
        )
        from booking import Booking
        bookings = []
        for row in rows:
            trip_date = row["trip_date"]
            if hasattr(trip_date, "isoformat"):
                trip_date = trip_date.isoformat()
            trip_time = row["trip_time"]
            if isinstance(trip_time, timedelta):
                total_minutes = int(trip_time.total_seconds() // 60)
                hours, minutes = divmod(total_minutes, 60)
                trip_time = f"{hours:02d}:{minutes:02d}"
            elif hasattr(trip_time, "strftime"):
                trip_time = trip_time.strftime("%H:%M")
            else:
                trip_time = str(trip_time)[:5]
            bookings.append(Booking(row["id"], row["customer_id"], row["pickup"], row["dropoff"],
                                    trip_date, trip_time, row["status"], row["driver_id"],
                                    row["customer_name"], row["driver_name"] or ""))
        return bookings

    def assign_driver(self, booking_id, driver_id):
        driver = self.db.fetch_one("SELECT id FROM users WHERE id = ? AND role = 'driver'", (driver_id,))
        booking = self.db.fetch_one("SELECT status FROM bookings WHERE id = ?", (booking_id,))
        if not driver or not booking:
            raise ValueError("The selected booking or driver is no longer available.")
        if booking["status"] != "Pending":
            raise ValueError("Only pending bookings can be assigned.")
        self.db.execute("UPDATE bookings SET driver_id = ?, status = 'Assigned' WHERE id = ?",
                        (driver_id, booking_id))

    def accept_booking(self, booking_id, driver_id):
        driver = self.db.fetch_one("SELECT id FROM users WHERE id = ? AND role = 'driver'", (driver_id,))
        if not driver:
            raise ValueError("Only a registered driver can accept a ride.")
        result = self.db.execute(
            "UPDATE bookings SET driver_id = ?, status = 'Assigned' "
            "WHERE id = ? AND status = 'Pending' AND driver_id IS NULL",
            (driver_id, booking_id),
        )
        if result.rowcount != 1:
            raise ValueError("This ride was already accepted or is no longer available. Refresh the list.")

    def complete_booking(self, booking_id, driver_id):
        cursor = self.db.execute(
            "UPDATE bookings SET status = 'Completed' WHERE id = ? AND driver_id = ? AND status = 'Assigned'",
            (booking_id, driver_id),
        )
        if cursor.rowcount == 0:
            raise ValueError("This trip is no longer assigned to you.")
