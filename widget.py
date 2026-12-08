"""Reusable table and small dashboard components."""
from tkinter import ttk


COLUMNS = ("ID", "Customer", "Pickup", "Drop-off", "Date", "Time", "Status", "Driver")
COLUMN_WIDTHS = {"ID": 56, "Customer": 150, "Pickup": 180, "Drop-off": 180,
                 "Date": 112, "Time": 88, "Status": 105, "Driver": 145}


class BookingTable(ttk.Frame):
    def __init__(self, parent, on_select=None):
        super().__init__(parent, style="Card.TFrame")
        self.tree = ttk.Treeview(self, columns=COLUMNS, show="headings", height=7,
                                 selectmode="browse")
        for col in COLUMNS:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=COLUMN_WIDTHS[col], minwidth=52 if col == "ID" else 80,
                             stretch=col in ("Pickup", "Drop-off"), anchor="w")
        self.tree.tag_configure("Pending", foreground="#9A6800")
        self.tree.tag_configure("Assigned", foreground="#173B66")
        self.tree.tag_configure("Completed", foreground="#16805D")
        self.tree.tag_configure("Cancelled", foreground="#8491A1")
        y_scroll = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        if on_select:
            self.tree.bind("<<TreeviewSelect>>", lambda _event: on_select())

    def load(self, bookings):
        self.tree.delete(*self.tree.get_children())
        for booking in bookings:
            self.tree.insert("", "end", values=booking.as_row(), tags=(booking.status,))

    def selected_values(self):
        selection = self.tree.selection()
        return self.tree.item(selection[0], "values") if selection else None

    def selected_id(self):
        values = self.selected_values()
        return int(values[0]) if values else None


def stat_card(parent, label, value, note=""):
    card = ttk.Frame(parent, style="Card.TFrame")
    ttk.Frame(card, style="Accent.TFrame", width=4).pack(side="left", fill="y")
    content = ttk.Frame(card, style="Card.TFrame", padding=(16, 14))
    content.pack(side="left", fill="both", expand=True)
    ttk.Label(content, text=label.upper(), style="Muted.TLabel").pack(anchor="w")
    ttk.Label(content, text=str(value), style="CardValue.TLabel").pack(anchor="w", pady=(2, 0))
    if note:
        ttk.Label(content, text=note, style="Muted.TLabel").pack(anchor="w", pady=(2, 0))
    return card
