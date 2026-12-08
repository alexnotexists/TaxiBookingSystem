"""Shared visual theme for the desktop application."""
import tkinter as tk
from tkinter import ttk


NAVY = "#102B4E"
NAVY_LIGHT = "#173B66"
BLUE = "#173B66"
BLUE_HOVER = "#102B4E"
LOGIN_BLUE = NAVY
YELLOW = "#FFC928"
BG = "#F1F5FA"
WHITE = "#FFFFFF"
TEXT = "#192B42"
MUTED = "#718096"
BORDER = "#E2E8F0"
GREEN = "#16805D"


def configure_styles(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure("App.TFrame", background=BG)
    style.configure("Accent.TFrame", background=YELLOW)
    style.configure("Card.TFrame", background=WHITE, relief="flat")
    style.configure("DarkPanel.TFrame", background=LOGIN_BLUE)
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=TEXT, font=("Arial", 10))
    style.configure("Title.TLabel", background=BG, foreground=NAVY, font=("Arial", 22, "bold"))
    style.configure("AppSection.TLabel", background=BG, foreground=NAVY, font=("Arial", 13, "bold"))
    style.configure("CardTitle.TLabel", background=WHITE, foreground=NAVY, font=("Arial", 22, "bold"))
    style.configure("Section.TLabel", background=WHITE, foreground=NAVY, font=("Arial", 13, "bold"))
    style.configure("Field.TLabel", background=WHITE, foreground="#53647A", font=("Arial", 9, "bold"))
    style.configure("Muted.TLabel", background=WHITE, foreground=MUTED, font=("Arial", 9))
    style.configure("Card.TCheckbutton", background=WHITE, foreground="#53647A", font=("Arial", 9))
    style.map("Card.TCheckbutton", background=[("active", WHITE)])
    style.configure("CardValue.TLabel", background=WHITE, foreground=NAVY, font=("Arial", 21, "bold"))
    style.configure("Brand.TLabel", background=LOGIN_BLUE, foreground=WHITE, font=("Arial", 12, "bold"))
    style.configure("Hero.TLabel", background=LOGIN_BLUE, foreground=WHITE, font=("Arial", 29, "bold"))
    style.configure("HeroBody.TLabel", background=LOGIN_BLUE, foreground="#E5EDFF", font=("Arial", 11))
    style.configure("HeroSmall.TLabel", background=LOGIN_BLUE, foreground=YELLOW, font=("Arial", 9, "bold"))

    style.configure("TButton", font=("Arial", 10), padding=(14, 9), background=WHITE,
                    foreground=TEXT, bordercolor=BORDER)
    style.map("TButton", background=[("active", "#EDF2F8")], foreground=[("disabled", MUTED)])
    style.configure("Primary.TButton", font=("Arial", 10, "bold"), padding=(16, 10),
                    background=YELLOW, foreground=NAVY, bordercolor=YELLOW)
    style.map("Primary.TButton", background=[("active", "#F0B900"), ("pressed", "#E5AE00")],
              foreground=[("disabled", "#718096")])
    style.configure("RoleChoice.TButton", font=("Arial", 10, "bold"), padding=(12, 10),
                    background="#EFF4FF", foreground=NAVY, bordercolor="#D8E5FF")
    style.map("RoleChoice.TButton", background=[("active", "#E3ECFF")])
    style.configure("RoleSelected.TButton", font=("Arial", 10, "bold"), padding=(12, 10),
                    background=YELLOW, foreground=NAVY, bordercolor=YELLOW)
    style.map("RoleSelected.TButton", background=[("active", "#F7BD2C")])
    style.configure("Dark.TButton", font=("Arial", 10, "bold"), padding=(13, 8),
                    background=NAVY_LIGHT, foreground=WHITE, bordercolor=NAVY_LIGHT)
    style.map("Dark.TButton", background=[("active", NAVY)], foreground=[("active", WHITE)])
    style.configure("Danger.TButton", font=("Arial", 10, "bold"), padding=(13, 8),
                    background="#FFF2F0", foreground="#B5473C", bordercolor="#F6D4D0")
    style.map("Danger.TButton", background=[("active", "#FFE6E2")])
    style.configure("TEntry", fieldbackground=WHITE, foreground=TEXT, padding=10,
                    bordercolor=BORDER, insertcolor=TEXT)
    style.map("TEntry", bordercolor=[("focus", YELLOW)])
    style.configure("TCombobox", fieldbackground=WHITE, foreground=TEXT, padding=9,
                    bordercolor=BORDER, arrowsize=14)
    style.map("TCombobox", fieldbackground=[("readonly", WHITE)],
              selectbackground=[("readonly", WHITE)], selectforeground=[("readonly", TEXT)],
              bordercolor=[("focus", YELLOW)])
    style.configure("Treeview", background=WHITE, fieldbackground=WHITE, foreground=TEXT,
                    rowheight=36, borderwidth=0, font=("Arial", 9))
    style.configure("Treeview.Heading", background=NAVY, foreground=YELLOW,
                    font=("Arial", 9, "bold"), relief="flat", padding=(9, 10))
    style.map("Treeview", background=[("selected", "#FFF1BF")],
              foreground=[("selected", NAVY)])
    style.configure("Vertical.TScrollbar", background="#EDF2F8", troughcolor=WHITE,
                    bordercolor=WHITE, arrowsize=12)

