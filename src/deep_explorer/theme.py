from __future__ import annotations

import tkinter as tk
from tkinter import ttk


COLORS = {
    "window": "#1b1b1b",
    "panel": "#282828",
    "panel_alt": "#303030",
    "toolbar": "#242424",
    "header": "#202020",
    "field": "#1f1f1f",
    "border": "#151515",
    "border_dark": "#0f0f0f",
    "text": "#d8d8d8",
    "text_bright": "#f2f2f2",
    "muted": "#929292",
    "accent": "#e87d0d",
    "accent_dark": "#b85b08",
    "selection": "#3d6185",
    "highlight": "#414141",
    "lime": "#9fc950",
    "viewport_top": "#202225",
    "viewport_bottom": "#35383c",
}


def apply_theme(root: tk.Misc) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")
    root.option_add("*Font", ("Segoe UI", 9))
    root.option_add("*Menu.Font", ("Segoe UI", 9))
    root.option_add("*Menu.Background", COLORS["panel"])
    root.option_add("*Menu.Foreground", COLORS["text"])
    root.option_add("*Menu.ActiveBackground", COLORS["selection"])
    root.option_add("*Menu.ActiveForeground", COLORS["text_bright"])
    root.option_add("*Menu.SelectColor", COLORS["accent"])
    root.option_add("*Menu.BorderWidth", 0)

    style.configure(".", background=COLORS["window"], foreground=COLORS["text"], borderwidth=0,
                    darkcolor=COLORS["border_dark"], lightcolor=COLORS["border"],
                    troughcolor=COLORS["field"], focuscolor=COLORS["accent"])
    style.configure("TFrame", background=COLORS["window"])
    style.configure("Panel.TFrame", background=COLORS["panel"])
    style.configure("Toolbar.TFrame", background=COLORS["toolbar"], relief="flat")
    style.configure("Header.TFrame", background=COLORS["header"], relief="flat")
    style.configure("Workspace.TFrame", background=COLORS["header"], relief="flat")
    style.configure("TLabel", background=COLORS["window"], foreground=COLORS["text"])
    style.configure("Panel.TLabel", background=COLORS["panel"], foreground=COLORS["text"])
    style.configure("Toolbar.TLabel", background=COLORS["toolbar"], foreground=COLORS["text"])
    style.configure("Title.TLabel", background=COLORS["toolbar"], foreground=COLORS["text_bright"], font=("Segoe UI Semibold", 9))
    style.configure("Brand.TLabel", background=COLORS["header"], foreground=COLORS["text_bright"], font=("Segoe UI Semibold", 9))
    style.configure("Muted.TLabel", background=COLORS["toolbar"], foreground=COLORS["muted"])
    style.configure("PanelMuted.TLabel", background=COLORS["panel"], foreground=COLORS["muted"])
    style.configure("Status.TLabel", background=COLORS["header"], foreground=COLORS["muted"], padding=(7, 3))
    style.configure("AccentStatus.TLabel", background=COLORS["header"], foreground=COLORS["accent"], padding=(7, 3))

    style.configure("TButton", background=COLORS["panel_alt"], foreground=COLORS["text"],
                    bordercolor=COLORS["border"], padding=(8, 4), relief="flat")
    style.map("TButton", background=[("pressed", COLORS["accent_dark"]), ("active", COLORS["highlight"]), ("disabled", COLORS["panel"])],
              foreground=[("pressed", "#ffffff"), ("disabled", "#676767")], bordercolor=[("focus", COLORS["accent"])])
    style.configure("Tool.TButton", padding=(5, 3), relief="flat", background=COLORS["toolbar"], borderwidth=0, focuscolor="")
    style.map("Tool.TButton", background=[("pressed", COLORS["accent_dark"]), ("active", COLORS["highlight"]), ("selected", COLORS["selection"])],
              foreground=[("pressed", "#ffffff"), ("active", COLORS["text_bright"])])
    style.configure("Compact.TButton", padding=(7, 3), relief="flat", background=COLORS["panel_alt"])
    style.configure("Accent.TButton", padding=(10, 5), background=COLORS["accent"], foreground="white", font=("Segoe UI Semibold", 9))
    style.map("Accent.TButton", background=[("active", "#f28b1c"), ("pressed", COLORS["accent_dark"])])

    style.configure("Workspace.TRadiobutton", background=COLORS["header"], foreground=COLORS["muted"],
                    indicatorcolor=COLORS["header"], padding=(10, 6), focuscolor="")
    style.layout(
        "Workspace.TRadiobutton",
        [("Radiobutton.padding", {"sticky": "nswe", "children": [("Radiobutton.label", {"sticky": "nswe"})]})],
    )
    style.map("Workspace.TRadiobutton", background=[("selected", COLORS["panel_alt"]), ("active", COLORS["toolbar"])],
              foreground=[("selected", COLORS["text_bright"]), ("active", COLORS["text_bright"])],
              indicatorcolor=[("selected", COLORS["accent"])])

    style.configure("TNotebook", background=COLORS["panel"], bordercolor=COLORS["border"], tabmargins=(0, 0, 0, 0))
    style.configure("TNotebook.Tab", padding=(10, 5), background=COLORS["toolbar"], foreground=COLORS["muted"], borderwidth=0, font=("Segoe UI", 8))
    style.map("TNotebook.Tab", background=[("selected", COLORS["panel_alt"]), ("active", COLORS["highlight"])],
              foreground=[("selected", COLORS["text_bright"]), ("active", COLORS["text_bright"])])
    style.configure("Treeview", background=COLORS["panel"], fieldbackground=COLORS["panel"], foreground=COLORS["text"],
                    bordercolor=COLORS["border"], rowheight=24, font=("Segoe UI", 9))
    style.configure("Treeview.Heading", background=COLORS["toolbar"], foreground=COLORS["muted"],
                    bordercolor=COLORS["border"], font=("Segoe UI Semibold", 8), padding=(6, 4), relief="flat")
    style.map("Treeview", background=[("selected", COLORS["selection"])], foreground=[("selected", COLORS["text_bright"])])
    style.map("Treeview.Heading", background=[("active", COLORS["highlight"])])

    style.configure("TEntry", fieldbackground=COLORS["field"], foreground=COLORS["text"], insertcolor=COLORS["text"],
                    bordercolor=COLORS["border"], padding=(6, 4))
    style.map("TEntry", bordercolor=[("focus", COLORS["accent"])])
    style.configure("TCombobox", fieldbackground=COLORS["field"], background=COLORS["panel_alt"], foreground=COLORS["text"],
                    arrowcolor=COLORS["muted"], bordercolor=COLORS["border"], padding=(5, 3))
    style.map("TCombobox", fieldbackground=[("readonly", COLORS["field"])], foreground=[("readonly", COLORS["text"])],
              bordercolor=[("focus", COLORS["accent"])])
    root.option_add("*TCombobox*Listbox.background", COLORS["panel"])
    root.option_add("*TCombobox*Listbox.foreground", COLORS["text"])
    root.option_add("*TCombobox*Listbox.selectBackground", COLORS["selection"])

    style.configure("TCheckbutton", background=COLORS["panel"], foreground=COLORS["text"], indicatorcolor=COLORS["field"], padding=(2, 3))
    style.map("TCheckbutton", indicatorcolor=[("selected", COLORS["accent"]), ("active", COLORS["highlight"])])
    style.configure("TRadiobutton", background=COLORS["panel"], foreground=COLORS["text"], indicatorcolor=COLORS["field"])
    style.map("TRadiobutton", indicatorcolor=[("selected", COLORS["accent"])])
    style.configure("Horizontal.TScale", background=COLORS["panel"], troughcolor=COLORS["field"], sliderrelief="flat", sliderthickness=12)
    for orientation in ("Vertical", "Horizontal"):
        style.configure(f"{orientation}.TScrollbar", background=COLORS["panel_alt"], troughcolor=COLORS["field"],
                        arrowcolor=COLORS["muted"], bordercolor=COLORS["border"], width=12)
    style.configure("TPanedwindow", background=COLORS["border"], sashwidth=3)
    style.configure("TSeparator", background=COLORS["border"])
    style.configure("TLabelframe", background=COLORS["panel"], bordercolor=COLORS["border"], relief="solid")
    style.configure("TLabelframe.Label", background=COLORS["panel"], foreground=COLORS["text_bright"], font=("Segoe UI Semibold", 8))


class ToolTip:
    def __init__(self, widget: tk.Widget, text: str) -> None:
        self.widget = widget
        self.text = text
        self.window: tk.Toplevel | None = None
        widget.bind("<Enter>", self._show, add="+")
        widget.bind("<Leave>", self._hide, add="+")

    def _show(self, _event: tk.Event) -> None:
        if self.window or not self.text:
            return
        x = self.widget.winfo_rootx() + 8
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        self.window = tk.Toplevel(self.widget)
        self.window.wm_overrideredirect(True)
        self.window.wm_geometry(f"+{x}+{y}")
        tk.Label(self.window, text=self.text, background="#111111", foreground=COLORS["text_bright"],
                 relief="solid", borderwidth=1, highlightbackground=COLORS["border"],
                 padx=7, pady=4, font=("Segoe UI", 8)).pack()

    def _hide(self, _event: tk.Event | None = None) -> None:
        if self.window:
            self.window.destroy()
            self.window = None
