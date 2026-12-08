"""Input and credential helpers used by the app."""
import hashlib
from datetime import datetime


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def parse_datetime(trip_date, trip_time):
    return datetime.strptime(f"{trip_date} {trip_time}", "%Y-%m-%d %H:%M")
