"""Sign-in screen for customers, drivers, and administrators."""
import tkinter as tk
from tkinter import ttk, messagebox

from gui_styles import LOGIN_BLUE, YELLOW


class LoginFrame(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, style="App.TFrame")
        self.app = app
        self.columnconfigure(0, weight=5, uniform="login")
        self.columnconfigure(1, weight=6, uniform="login")
        self.rowconfigure(0, weight=1)

        hero = ttk.Frame(self, style="DarkPanel.TFrame", padding=(42, 38))
        hero.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        brand_row = ttk.Frame(hero, style="DarkPanel.TFrame")
        brand_row.pack(anchor="w")
        logo = tk.Canvas(brand_row, width=82, height=66, bg=LOGIN_BLUE, highlightthickness=0)
        logo.pack(side="left", padx=(0, 12))
        self._draw_taxi_logo(logo)
        ttk.Label(brand_row, text="CITYRIDE", style="Brand.TLabel").pack(side="left")
        ttk.Label(hero, text="Your ride,\nright on time.", style="Hero.TLabel", justify="left").pack(
            anchor="w", pady=(90, 18))
        ttk.Label(hero, text="A simpler way to plan every journey.", style="HeroBody.TLabel").pack(anchor="w")
        ttk.Frame(hero, style="DarkPanel.TFrame", height=1).pack(fill="x", pady=(34, 24))
        ttk.Label(hero, text="BOOK  ·  TRACK  ·  ARRIVE", style="HeroSmall.TLabel").pack(anchor="w")
        ttk.Label(hero, text="Plan a pickup, keep your trip details together,\nand get where you need to go with ease.",
                  style="HeroBody.TLabel", justify="left").pack(anchor="w", pady=(12, 0))

        card = ttk.Frame(self, style="Card.TFrame", padding=(48, 46))
        card.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        card.columnconfigure(0, weight=1)
        ttk.Label(card, text="Welcome back", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(card, text="Choose your account type, then enter your sign-in details.", style="Muted.TLabel").grid(
            row=1, column=0, sticky="w", pady=(7, 25))

        self.role_var = tk.StringVar(value="customer")
        ttk.Label(card, text="ACCOUNT TYPE", style="Field.TLabel").grid(row=2, column=0, sticky="w", pady=(0, 6))
        roles = ttk.Frame(card, style="Card.TFrame")
        roles.grid(row=3, column=0, sticky="ew", pady=(0, 17))
        self.role_buttons = {}
        role_options = (("customer", "Customer"), ("driver", "Driver"), ("admin", "Admin"))
        for column, (role, label) in enumerate(role_options):
            roles.columnconfigure(column, weight=1, uniform="rolebuttons")
            button = ttk.Button(
                roles,
                text=label,
                style="RoleSelected.TButton" if role == self.role_var.get() else "RoleChoice.TButton",
                command=lambda selected_role=role: self.select_role(selected_role),
            )
            button.grid(row=0, column=column, sticky="ew", padx=(0, 8 if column < 2 else 0))
            self.role_buttons[role] = button

        self.email_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.show_password = tk.BooleanVar(value=False)
        ttk.Label(card, text="EMAIL ADDRESS", style="Field.TLabel").grid(row=4, column=0, sticky="w", pady=(0, 6))
        self.email = ttk.Entry(card, textvariable=self.email_var)
        self.email.grid(row=5, column=0, sticky="ew", pady=(0, 17))
        ttk.Label(card, text="PASSWORD", style="Field.TLabel").grid(row=6, column=0, sticky="w", pady=(0, 6))
        self.password = ttk.Entry(card, textvariable=self.password_var, show="•")
        self.password.grid(row=7, column=0, sticky="ew")
        self.password.bind("<Return>", lambda _event: self.login())
        self.email.bind("<Return>", lambda _event: self.password.focus_set())
        ttk.Checkbutton(card, text="Show password", variable=self.show_password,
                        command=self.toggle_password, style="Card.TCheckbutton").grid(
            row=8, column=0, sticky="w", pady=(8, 0))
        ttk.Button(card, text="Sign in", style="Primary.TButton", command=self.login).grid(
            row=9, column=0, sticky="ew", pady=(20, 17))

        signup = ttk.Frame(card, style="Card.TFrame")
        signup.grid(row=10, column=0, sticky="w")
        ttk.Label(signup, text="New to CityRide?", style="Muted.TLabel").pack(side="left")
        ttk.Button(signup, text="Create an account", command=app.show_register).pack(side="left", padx=(5, 0))
        self.email.focus_set()

    def toggle_password(self):
        self.password.configure(show="" if self.show_password.get() else "•")

    def select_role(self, role):
        self.role_var.set(role)
        for button_role, button in self.role_buttons.items():
            style = "RoleSelected.TButton" if button_role == role else "RoleChoice.TButton"
            button.configure(style=style)

    @staticmethod
    def _draw_taxi_logo(canvas):
        canvas.create_rectangle(39, 5, 56, 16, fill=YELLOW, outline=YELLOW)
        canvas.create_text(47.5, 10.5, text="TAXI", fill=LOGIN_BLUE, font=("Arial", 5, "bold"))
        canvas.create_polygon(24, 30, 31, 16, 62, 16, 70, 30,
                              fill=YELLOW, outline=YELLOW, smooth=True)
        canvas.create_polygon(32, 19, 43, 19, 43, 27, 28, 27,
                              fill=LOGIN_BLUE, outline=LOGIN_BLUE)
        canvas.create_polygon(47, 19, 59, 19, 65, 27, 47, 27,
                              fill=LOGIN_BLUE, outline=LOGIN_BLUE)
        canvas.create_rectangle(11, 29, 80, 47, fill=YELLOW, outline=YELLOW)
        canvas.create_rectangle(12, 35, 79, 39, fill="#F7BD2C", outline="#F7BD2C")
        canvas.create_oval(20, 42, 37, 59, fill=LOGIN_BLUE, outline=LOGIN_BLUE)
        canvas.create_oval(58, 42, 75, 59, fill=LOGIN_BLUE, outline=LOGIN_BLUE)
        canvas.create_oval(25, 47, 32, 54, fill=YELLOW, outline=YELLOW)
        canvas.create_oval(63, 47, 70, 54, fill=YELLOW, outline=YELLOW)

    def login(self):
        user = self.app.auth.login(self.email_var.get(), self.password_var.get(), self.role_var.get())
        if user is None:
            messagebox.showerror(
                "Sign-in failed",
                "Check the email, password, and selected account type saved in your account.",
                parent=self,
            )
        else:
            self.app.show_dashboard(user)
