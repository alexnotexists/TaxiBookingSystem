"""Customer dashboard and ride request form."""
from datetime import datetime, timedelta
from tkinter import ttk, messagebox

from widget import BookingTable, stat_card


class CustomerFrame(ttk.Frame):
    def __init__(self, parent, app, user):
        super().__init__(parent, style="App.TFrame", padding=(4, 0, 4, 4))
        self.app, self.user = app, user
        self.columnconfigure(0, weight=1)
        self.rowconfigure(4, weight=1)

        header = ttk.Frame(self, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Your rides", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(header, text=f"Good to see you, {user.name}", foreground="#718096").grid(
            row=1, column=0, sticky="w", pady=(3, 0))
        ttk.Button(header, text="Sign out", command=app.show_login).grid(row=0, column=1, rowspan=2, sticky="e")

        self.stats = ttk.Frame(self, style="App.TFrame")
        self.stats.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        for column in range(3):
            self.stats.columnconfigure(column, weight=1, uniform="stats")

        form = ttk.Frame(self, style="Card.TFrame", padding=(20, 17))
        form.grid(row=2, column=0, sticky="ew", pady=(0, 16))
        for column in range(4):
            form.columnconfigure(column, weight=1)
        ttk.Label(form, text="Plan a ride", style="Section.TLabel").grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 13))
        self.entries = {}
        for column, (key, caption, width) in enumerate((
            ("Pickup", "PICKUP LOCATION", 24), ("Drop-off", "DROP-OFF LOCATION", 24),
            ("Date", "DATE · YYYY-MM-DD", 16), ("Time", "TIME · HH:MM", 12),
        )):
            ttk.Label(form, text=caption, style="Field.TLabel").grid(row=1, column=column, sticky="w", padx=(0, 10), pady=(0, 5))
            entry = ttk.Entry(form, width=width)
            entry.grid(row=2, column=column, sticky="ew", padx=(0, 10))
            self.entries[key] = entry
        self._set_default_pickup()

        action_row = ttk.Frame(form, style="Card.TFrame")
        action_row.grid(row=3, column=0, columnspan=4, sticky="ew", pady=(14, 0))
        ttk.Button(action_row, text="Request a ride", style="Primary.TButton", command=self.book).pack(side="left")
        ttk.Button(action_row, text="Update selected", command=self.update).pack(side="left", padx=(8, 0))
        ttk.Button(action_row, text="Cancel selected", style="Danger.TButton", command=self.cancel).pack(side="left", padx=(8, 0))
        ttk.Label(action_row, text="Select a ride below to edit its details.", style="Muted.TLabel").pack(side="right")

        table_header = ttk.Frame(self, style="App.TFrame")
        table_header.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        table_header.columnconfigure(0, weight=1)
        ttk.Label(table_header, text="Recent bookings", style="AppSection.TLabel").grid(row=0, column=0, sticky="w")
        self.status_note = ttk.Label(table_header, text="", foreground="#16805D")
        self.status_note.grid(row=0, column=1, sticky="e")
        self.table = BookingTable(self, on_select=self.fill_form)
        self.table.grid(row=4, column=0, sticky="nsew")
        self.refresh()

    def _values(self):
        return [self.entries[key].get() for key in ("Pickup", "Drop-off", "Date", "Time")]

    def _set_default_pickup(self):
        pickup_time = (datetime.now() + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
        self.entries["Date"].delete(0, "end")
        self.entries["Date"].insert(0, pickup_time.date().isoformat())
        self.entries["Time"].delete(0, "end")
        self.entries["Time"].insert(0, pickup_time.strftime("%H:%M"))

    def refresh(self):
        bookings = self.app.bookings.get_customer_bookings(self.user.id)
        self.table.load(bookings)
        pending = sum(booking.status == "Pending" for booking in bookings)
        assigned = sum(booking.status == "Assigned" for booking in bookings)
        active = pending + assigned
        for child in self.stats.winfo_children():
            child.destroy()
        for column, card in enumerate((
            stat_card(self.stats, "Active rides", active, "Trips in progress or awaiting a driver"),
            stat_card(self.stats, "Awaiting driver", pending, "Requests being prepared"),
            stat_card(self.stats, "Driver assigned", assigned, "Your pickup is scheduled"),
        )):
            card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 7, 7 if column < 2 else 0))

    def fill_form(self):
        values = self.table.selected_values()
        if values:
            for key, value in zip(("Pickup", "Drop-off", "Date", "Time"), values[2:6]):
                self.entries[key].delete(0, "end")
                self.entries[key].insert(0, value)

    def _run(self, action, success_message):
        try:
            action()
        except ValueError as error:
            messagebox.showerror("Could not update ride", str(error), parent=self)
            return False
        self.status_note.configure(text=success_message)
        self.refresh()
        return True

    def book(self):
        if self._run(lambda: self.app.bookings.create_booking(self.user.id, *self._values()),
                      "Ride requested"):
            self.entries["Pickup"].delete(0, "end")
            self.entries["Drop-off"].delete(0, "end")
            self._set_default_pickup()

    def update(self):
        booking_id = self.table.selected_id()
        if booking_id is None:
            self.status_note.configure(text="Select a ride to update")
            return
        self._run(lambda: self.app.bookings.update_booking(booking_id, self.user.id, *self._values()),
                  "Ride details updated")

    def cancel(self):
        booking_id = self.table.selected_id()
        if booking_id is None:
            self.status_note.configure(text="Select a ride to cancel")
            return
        if messagebox.askyesno("Cancel ride", "Cancel this ride request?", parent=self):
            self._run(lambda: self.app.bookings.cancel_booking(booking_id, self.user.id), "Ride cancelled")
