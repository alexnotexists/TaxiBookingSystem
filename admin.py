"""Administrator dashboard for booking oversight and driver assignment."""
import tkinter as tk
from tkinter import ttk, messagebox

from widget import BookingTable, stat_card


class AdminFrame(ttk.Frame):
    def __init__(self, parent, app, user):
        super().__init__(parent, style="App.TFrame", padding=(4, 0, 4, 4))
        self.app, self.user = app, user
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        header = ttk.Frame(self, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Operations", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(header, text=f"Signed in as {user.name} · Manage rides and driver assignments",
                  foreground="#718096").grid(row=1, column=0, sticky="w", pady=(3, 0))
        ttk.Button(header, text="Sign out", command=app.show_login).grid(row=0, column=1, rowspan=2, sticky="e")

        self.summary = ttk.Frame(self, style="App.TFrame")
        self.summary.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        for column in range(3):
            self.summary.columnconfigure(column, weight=1, uniform="adminstats")

        controls = ttk.Frame(self, style="Card.TFrame", padding=(16, 13))
        controls.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        controls.columnconfigure(1, weight=1)
        ttk.Label(controls, text="Driver", style="Field.TLabel").grid(row=0, column=0, padx=(0, 10), sticky="w")
        self.drivers = self.app.auth.get_drivers()
        self.driver_choice = tk.StringVar()
        self.driver_box = ttk.Combobox(controls, textvariable=self.driver_choice, state="readonly",
                                       values=[f"{driver.id} · {driver.name}" for driver in self.drivers])
        self.driver_box.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        ttk.Button(controls, text="Assign to selected ride", style="Primary.TButton", command=self.assign).grid(row=0, column=2)
        ttk.Button(controls, text="Remove driver", style="Danger.TButton", command=self.remove_driver).grid(
            row=0, column=3, padx=(8, 0))
        self.note = ttk.Label(controls, text="", style="Muted.TLabel")
        self.note.grid(row=1, column=0, columnspan=4, sticky="w", pady=(7, 0))

        self.table = BookingTable(self)
        self.table.grid(row=3, column=0, sticky="nsew")
        footer = ttk.Frame(self, style="App.TFrame")
        footer.grid(row=4, column=0, sticky="ew", pady=(10, 0))
        ttk.Label(footer, text="Select a pending ride above, choose a driver, then assign.",
                  foreground="#718096").pack(side="left")
        ttk.Button(footer, text="Refresh", command=self.refresh).pack(side="right")
        self.refresh()

    def refresh(self):
        self.drivers = self.app.auth.get_drivers()
        driver_options = [f"{driver.id} · {driver.name}" for driver in self.drivers]
        self.driver_box.configure(values=driver_options)
        if self.driver_choice.get() not in driver_options:
            self.driver_choice.set("")

        bookings = self.app.bookings.get_all_bookings()
        self.table.load(bookings)
        counts = {status: sum(booking.status == status for booking in bookings)
                  for status in ("Pending", "Assigned", "Completed")}
        for child in self.summary.winfo_children():
            child.destroy()
        for column, card in enumerate((
            stat_card(self.summary, "Awaiting driver", counts["Pending"], "Ready for assignment"),
            stat_card(self.summary, "Assigned", counts["Assigned"], "Driver confirmed"),
            stat_card(self.summary, "Completed", counts["Completed"], "Trips finished"),
        )):
            card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 7, 7 if column < 2 else 0))

    def assign(self):
        booking_id = self.table.selected_id()
        if booking_id is None or not self.driver_choice.get():
            self.note.configure(text="Select a ride and a driver to continue.")
            return
        driver_id = int(self.driver_choice.get().split(" · ", 1)[0])
        try:
            self.app.bookings.assign_driver(booking_id, driver_id)
        except ValueError as error:
            messagebox.showerror("Could not assign driver", str(error), parent=self)
            return
        self.note.configure(text="Driver assigned successfully.")
        self.refresh()

    def remove_driver(self):
        choice = self.driver_choice.get()
        if not choice:
            self.note.configure(text="Choose a driver to remove.")
            return

        driver_id = int(choice.split(" · ", 1)[0])
        driver = next((item for item in self.drivers if item.id == driver_id), None)
        if driver is None:
            self.note.configure(text="That driver is no longer in the list. Refresh and try again.")
            self.refresh()
            return

        confirmed = messagebox.askyesno(
            "Remove driver",
            f"Remove {driver.name}'s account? Their active assigned rides will return to pending requests.",
            parent=self,
        )
        if not confirmed:
            return

        try:
            reopened = self.app.auth.remove_driver(driver_id)
        except ValueError as error:
            messagebox.showerror("Could not remove driver", str(error), parent=self)
            self.refresh()
            return

        ride_word = "ride" if reopened == 1 else "rides"
        self.note.configure(
            text=f"Driver account removed. {reopened} active {ride_word} returned to pending."
        )
        self.refresh()
