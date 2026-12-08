"""Driver dashboard for available and assigned trips."""
from tkinter import ttk, messagebox

from widget import BookingTable, stat_card


class DriverFrame(ttk.Frame):
    def __init__(self, parent, app, user):
        super().__init__(parent, style="App.TFrame", padding=(4, 0, 4, 4))
        self.app, self.user = app, user
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        header = ttk.Frame(self, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Driver dashboard", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(header, text=f"Welcome, {user.name} · Browse requests and manage your trips",
                  foreground="#718096").grid(row=1, column=0, sticky="w", pady=(3, 0))
        ttk.Button(header, text="Sign out", command=app.show_login).grid(row=0, column=1, rowspan=2, sticky="e")

        self.summary = ttk.Frame(self, style="App.TFrame")
        self.summary.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        for column in range(3):
            self.summary.columnconfigure(column, weight=1, uniform="driverstats")

        tools = ttk.Frame(self, style="App.TFrame")
        tools.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        ttk.Label(tools, text="Ride requests and trips", style="AppSection.TLabel").pack(side="left")
        self.note = ttk.Label(tools, text="", foreground="#16805D")
        self.note.pack(side="right")

        self.tabs = ttk.Notebook(self)
        self.tabs.grid(row=3, column=0, sticky="nsew")
        available_tab = ttk.Frame(self.tabs, style="App.TFrame", padding=(0, 7, 0, 0))
        assigned_tab = ttk.Frame(self.tabs, style="App.TFrame", padding=(0, 7, 0, 0))
        available_tab.columnconfigure(0, weight=1)
        available_tab.rowconfigure(1, weight=1)
        assigned_tab.columnconfigure(0, weight=1)
        assigned_tab.rowconfigure(1, weight=1)
        ttk.Label(available_tab, text="Pending customer requests are available for any driver to accept.",
                  style="Muted.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 7))
        ttk.Label(assigned_tab, text="Trips accepted by you, including completed rides.",
                  style="Muted.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 7))
        self.available_table = BookingTable(available_tab)
        self.available_table.grid(row=1, column=0, sticky="nsew")
        self.assigned_table = BookingTable(assigned_tab)
        self.assigned_table.grid(row=1, column=0, sticky="nsew")
        self.tabs.add(available_tab, text="Available requests")
        self.tabs.add(assigned_tab, text="My trips")

        footer = ttk.Frame(self, style="App.TFrame")
        footer.grid(row=4, column=0, sticky="ew", pady=(12, 0))
        ttk.Button(footer, text="Accept selected request", style="Primary.TButton",
                   command=self.accept).pack(side="left")
        ttk.Button(footer, text="Mark selected trip complete", command=self.complete).pack(side="left", padx=(8, 0))
        ttk.Button(footer, text="Refresh", command=self.refresh).pack(side="right")
        self.refresh()

    def refresh(self):
        available = self.app.bookings.get_available_bookings()
        bookings = self.app.bookings.get_driver_bookings(self.user.id)
        self.available_table.load(available)
        self.assigned_table.load(bookings)
        active = sum(booking.status == "Assigned" for booking in bookings)
        completed = sum(booking.status == "Completed" for booking in bookings)
        for child in self.summary.winfo_children():
            child.destroy()
        cards = (
            stat_card(self.summary, "Available requests", len(available), "Pending rides you can accept"),
            stat_card(self.summary, "My active trips", active, "Trips assigned to you"),
            stat_card(self.summary, "Completed", completed, "Trips finished"),
        )
        for column, card in enumerate(cards):
            card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 7, 7 if column < 2 else 0))

    def accept(self):
        booking_id = self.available_table.selected_id()
        if booking_id is None:
            self.note.configure(text="Select a pending request first")
            return
        try:
            self.app.bookings.accept_booking(booking_id, self.user.id)
        except ValueError as error:
            messagebox.showerror("Could not accept ride", str(error), parent=self)
            self.refresh()
            return
        self.note.configure(text="Ride accepted and added to My trips")
        self.refresh()
        self.tabs.select(1)

    def complete(self):
        booking_id = self.assigned_table.selected_id()
        if booking_id is None:
            self.note.configure(text="Select an assigned trip first")
            return
        try:
            self.app.bookings.complete_booking(booking_id, self.user.id)
        except ValueError as error:
            messagebox.showerror("Could not complete trip", str(error), parent=self)
            self.refresh()
            return
        self.note.configure(text="Trip marked complete")
        self.refresh()
