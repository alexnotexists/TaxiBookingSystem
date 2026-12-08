"""Application entry point for the Taxi Booking System."""
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import os

from dbmanager import DatabaseManager
from services.auth_service import AuthService
from services.booking_service import BookingService
from gui_styles import BG, configure_styles
from login import LoginFrame
from reg import RegisterFrame
from customer import CustomerFrame
from driver import DriverFrame
from admin import AdminFrame


class TaxiApp(tk.Tk):
    def __init__(self, db):
        super().__init__()
        self.title("CityRide | Taxi Booking")
        self.geometry("1120x740")
        self.minsize(920, 640)
        self.configure(bg=BG)
        configure_styles(self)

        self.auth = AuthService(db)
        self.bookings = BookingService(db)
        self.container = ttk.Frame(self, style="App.TFrame", padding=24)
        self.container.pack(fill="both", expand=True)
        self.current = None
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.show_login()

    def _show(self, frame_class, *args):
        if self.current is not None:
            self.current.destroy()
        self.current = frame_class(self.container, self, *args)
        self.current.pack(fill="both", expand=True)

    def show_login(self, role=None):
        self._show(LoginFrame)

    def show_register(self):
        self._show(RegisterFrame)

    def show_dashboard(self, user):
        screens = {"customer": CustomerFrame, "driver": DriverFrame, "admin": AdminFrame}
        screen = screens.get(user.role)
        if screen is not None:
            self._show(screen, user)

    def close(self):
        if not messagebox.askyesno(
            "Exit CityRide",
            "Are you sure you want to exit?",
            parent=self,
        ):
            return
        self.auth.db.close()
        self.destroy()


def main():
    try:
        db = DatabaseManager()
    except Exception as error:
        if getattr(error, "errno", None) != 1045:
            raise

        prompt = tk.Tk()
        prompt.withdraw()
        username = simpledialog.askstring(
            "MySQL sign in",
            "MySQL username:",
            initialvalue=os.getenv("TAXI_DB_USER", "root"),
            parent=prompt,
        )
        if username is None:
            prompt.destroy()
            return
        password = simpledialog.askstring(
            "MySQL sign in",
            f"Password for {username}:",
            show="*",
            parent=prompt,
        )
        if password is None:
            prompt.destroy()
            return

        os.environ["TAXI_DB_USER"] = username.strip()
        os.environ["TAXI_DB_PASSWORD"] = password
        try:
            db = DatabaseManager()
        except Exception as retry_error:
            if getattr(retry_error, "errno", None) == 1045:
                messagebox.showerror(
                    "MySQL sign in failed",
                    "MySQL rejected those credentials. Check the username and password, then start the app again.",
                    parent=prompt,
                )
                prompt.destroy()
                return
            prompt.destroy()
            raise
        prompt.destroy()

    app = TaxiApp(db)
    app.mainloop()


if __name__ == "__main__":
    main()
