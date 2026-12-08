"""New customer registration."""
import tkinter as tk
from tkinter import ttk, messagebox

from gui_styles import LOGIN_BLUE, YELLOW


class RegisterFrame(ttk.Frame):
    FIELDS = ("Name", "Address", "Phone", "Email", "Password")

    def __init__(self, parent, app):
        super().__init__(parent, style="App.TFrame")
        self.app = app
        self.columnconfigure(0, weight=5, uniform="register")
        self.columnconfigure(1, weight=6, uniform="register")
        self.rowconfigure(0, weight=1)

        hero = ttk.Frame(self, style="DarkPanel.TFrame", padding=(30, 30))
        hero.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        ttk.Label(hero, text="CITYRIDE", style="Brand.TLabel").pack(anchor="w")
        illustration = tk.Canvas(hero, width=300, height=220, bg=LOGIN_BLUE,
                                 highlightthickness=0, bd=0)
        illustration.pack(anchor="center", pady=(38, 10))
        self._draw_taxi_background(illustration)
        ttk.Label(hero, text="Your next trip\nstarts here.", style="Hero.TLabel",
                  justify="left").pack(anchor="w", pady=(12, 14))
        ttk.Label(hero, text="Create an account to book rides and keep\nyour journey details in one place.",
                  style="HeroBody.TLabel", justify="left").pack(anchor="w")
        ttk.Label(hero, text="QUICK  ·  COMFORTABLE  ·  RELIABLE", style="HeroSmall.TLabel").pack(
            anchor="w", side="bottom", pady=(20, 0))

        card = ttk.Frame(self, style="Card.TFrame", padding=(34, 25))
        card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        card.columnconfigure(0, weight=1)
        ttk.Label(card, text="Create your account", style="CardTitle.TLabel").grid(
            row=0, column=0, sticky="w")
        ttk.Label(card, text="A few details and you’ll be ready to book.", style="Muted.TLabel").grid(
            row=1, column=0, sticky="w", pady=(6, 14))

        ttk.Label(card, text="ACCOUNT TYPE", style="Field.TLabel").grid(
            row=2, column=0, sticky="w", pady=(0, 5))
        self.account_type = tk.StringVar(value="Customer")
        ttk.Combobox(card, textvariable=self.account_type, values=("Customer", "Driver"),
                     state="readonly").grid(row=3, column=0, sticky="ew", pady=(0, 7))

        self.entries = {}
        for row, field in enumerate(self.FIELDS, start=2):
            ttk.Label(card, text=field.upper(), style="Field.TLabel").grid(
                row=row * 2, column=0, sticky="w", pady=(6, 4))
            entry = ttk.Entry(card, width=38, show="•" if field == "Password" else "")
            entry.grid(row=row * 2 + 1, column=0, sticky="ew")
            self.entries[field] = entry

        self.show_password = tk.BooleanVar(value=False)
        ttk.Checkbutton(card, text="Show password", variable=self.show_password,
                        command=self.toggle_password, style="Card.TCheckbutton").grid(
            row=14, column=0, sticky="w", pady=(7, 0))
        self.entries["Password"].bind("<Return>", lambda _event: self.register())
        actions = ttk.Frame(card, style="Card.TFrame")
        actions.grid(row=15, column=0, sticky="ew", pady=(15, 0))
        ttk.Button(actions, text="Create account", style="Primary.TButton", command=self.register).pack(side="left")
        ttk.Button(actions, text="Back to sign in", command=app.show_login).pack(side="left", padx=(9, 0))
        self.entries["Name"].focus_set()

    @staticmethod
    def _draw_taxi_background(canvas):
        # Soft route shapes sit behind the illustrated cab to make this feel
        # like a branded registration panel rather than a plain form page.
        canvas.create_oval(48, 12, 252, 216, outline="#274D7D", width=3)
        canvas.create_line(8, 177, 57, 177, 84, 153, 131, 153, 165, 124, 292, 124,
                          fill="#70A1F2", width=4, dash=(6, 6), smooth=True)
        canvas.create_oval(24, 168, 42, 186, fill=YELLOW, outline=YELLOW)
        canvas.create_oval(265, 115, 283, 133, fill=YELLOW, outline=YELLOW)

        canvas.create_rectangle(128, 48, 173, 73, fill=YELLOW, outline=YELLOW)
        canvas.create_text(150.5, 60.5, text="TAXI", fill=LOGIN_BLUE, font=("Arial", 10, "bold"))
        canvas.create_polygon(65, 120, 89, 82, 207, 82, 232, 120,
                              fill=YELLOW, outline=YELLOW, smooth=True)
        canvas.create_polygon(99, 89, 143, 89, 143, 114, 82, 114,
                              fill=LOGIN_BLUE, outline=LOGIN_BLUE)
        canvas.create_polygon(153, 89, 196, 89, 216, 114, 153, 114,
                              fill=LOGIN_BLUE, outline=LOGIN_BLUE)
        canvas.create_rectangle(59, 117, 239, 163, fill=YELLOW, outline=YELLOW)
        canvas.create_rectangle(60, 135, 238, 141, fill="#F7BD2C", outline="#F7BD2C")
        canvas.create_rectangle(72, 146, 91, 154, fill=LOGIN_BLUE, outline=LOGIN_BLUE)
        canvas.create_oval(78, 151, 113, 186, fill=LOGIN_BLUE, outline=LOGIN_BLUE)
        canvas.create_oval(185, 151, 220, 186, fill=LOGIN_BLUE, outline=LOGIN_BLUE)
        canvas.create_oval(89, 162, 102, 175, fill=YELLOW, outline=YELLOW)
        canvas.create_oval(196, 162, 209, 175, fill=YELLOW, outline=YELLOW)

    def toggle_password(self):
        self.entries["Password"].configure(show="" if self.show_password.get() else "•")

    def register(self):
        data = {field: entry.get() for field, entry in self.entries.items()}
        role = self.account_type.get().lower()
        try:
            self.app.auth.register_account(role, data["Name"], data["Address"], data["Phone"],
                                           data["Email"], data["Password"])
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("Could not create account", str(error), parent=self)
            return
        messagebox.showinfo("Account created", f"Your {role} account is saved. Sign in to continue.", parent=self)
        self.app.show_login(role)
