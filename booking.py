"""Booking class - stores only the essential trip data (abstraction)."""
from utils.helpers import parse_datetime


class Booking:
    def __init__(self, booking_id, customer_id, pickup, dropoff,
                 trip_date, trip_time, status="Pending",
                 driver_id=None, customer_name="", driver_name=""):
        self.id = booking_id
        self.customer_id = customer_id
        self.pickup = pickup
        self.dropoff = dropoff
        self.trip_date = trip_date
        self.trip_time = trip_time
        self.status = status
        self.driver_id = driver_id
        self.customer_name = customer_name
        self.driver_name = driver_name

    def start_datetime(self):
        return parse_datetime(self.trip_date, self.trip_time)

    def as_row(self):
        """Tuple used by the GUI table and the text menu."""
        return (self.id, self.customer_name, self.pickup, self.dropoff,
                self.trip_date, self.trip_time, self.status,
                self.driver_name or "-")