"""User classes (inheritance + polymorphism)."""


class User:
    role = "user"

    def __init__(self, user_id, name, email, address="", phone=""):
        self.id = user_id
        self.name = name
        self.email = email
        self.address = address
        self.phone = phone

    def welcome_message(self):
        return f"Welcome, {self.name}"


class Customer(User):
    role = "customer"

    def welcome_message(self):
        return f"Welcome, {self.name} (Customer)"


class Driver(User):
    role = "driver"

    def welcome_message(self):
        return f"Welcome, {self.name} (Driver)"


class Administrator(User):
    role = "admin"

    def welcome_message(self):
        return f"Welcome, {self.name} (Administrator)"