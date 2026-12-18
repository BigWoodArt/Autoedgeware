"""Popup for editing one built-in intensity preset (opened by right-clicking its button on the Main tab).
Cancel closes without changing anything. Save hands back only the values that differ from the built-in preset.
Reset puts every value back to the built-in one."""
import tkinter as tk
from tkinter import messagebox

from core import preset_overrides
from gui.style import center_on_screen, FlatButton, FlatEntry, Toggle


class IntensityEditorDialog(tk.Toplevel):
    def __init__(self, parent, palette, name, base_bundle, overrides, on_save):
        super().__init__(parent)
        self.pal = palette
        self.name = name
        self.base = dict(base_bundle)
        self.on_save = on_save          # called with {key: value} of changed values (empty = back to built-in)
        self.vars = {}

        self.title(f"Edit: {name}")
        self.configure(bg=palette["bg"])
        center_on_screen(self, 460, 560)
        self.transient(parent)
        self.resizable(False, False)

        tk.Label(self, text=name.upper(), bg=palette["bg"], fg=palette["white"],
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=16, pady=(14, 2))
        tk.Label(self, text="Changes apply to this preset only.", bg=palette["bg"], fg=palette["muted"],
                 font=("Segoe UI", 8)).pack(anchor="w", padx=16, pady=(0, 8))

        grid = tk.Frame(self, bg=palette["panel"], highlightthickness=1, highlightbackground=palette["border"])
        grid.pack(fill="x", padx=16)
        grid.grid_columnconfigure(0, weight=1)
        self._grid = grid
        self._build_fields(preset_overrides.display_values(self.base, overrides))

        btns = tk.Frame(self, bg=palette["bg"])
        btns.pack(fill="x", padx=16, pady=14, side="bottom")
        FlatButton(btns, text="Cancel", command=self.destroy, bg=palette["panel3"], fg=palette["white"],
                   activeforeground=palette["white"]).pack(side="left")
        FlatButton(btns, text="Reset", command=self._reset, bg=palette["panel3"], fg=palette["white"],
                   activeforeground=palette["white"]).pack(side="left", padx=(8, 0))
        FlatButton(btns, text="Save", command=self._save, bg=palette["accent"], fg=palette["white"],
                   activeforeground=palette["white"]).pack(side="right")

        self.bind("<Escape>", lambda _e: self.destroy())
        self.bind("<Return>", lambda _e: self._save())
        self.after(50, self._take_focus)

    def _take_focus(self):
        try:
            self.grab_set()
            self.focus_force()
        except tk.TclError:
            pass

    def _build_fields(self, shown):
        pal = self.pal
        for row, (key, label, kind, _lo, _hi) in enumerate(preset_overrides.FIELDS):
            if kind == "bool":
                var = tk.BooleanVar(value=bool(shown[key]))
                Toggle(self._grid, text=label, variable=var, bg=pal["panel"], fg=pal["white"],
                       font=("Segoe UI", 9)).grid(row=row, column=0, columnspan=2, sticky="w", padx=12, pady=3)
            else:
                var = tk.StringVar(value=str(shown[key]))
                tk.Label(self._grid, text=label, bg=pal["panel"], fg=pal["white"],
                         font=("Segoe UI", 9, "bold")).grid(row=row, column=0, sticky="w", padx=12, pady=3)
                FlatEntry(self._grid, textvariable=var, width=10).grid(row=row, column=1, sticky="e", padx=12, pady=3)
            self.vars[key] = var

    def _reset(self):
        shown = preset_overrides.display_values(self.base, {})
        for key, var in self.vars.items():
            var.set(bool(shown[key]) if isinstance(var, tk.BooleanVar) else str(shown[key]))

    def _save(self):
        raw = {k: v.get() for k, v in self.vars.items()}
        overrides, errors = preset_overrides.parse(self.base, raw)
        if errors:
            messagebox.showinfo("Autoedgeware", "Please fix:\n\n" + "\n".join(errors), parent=self)
            return
        self.destroy()
        self.on_save(overrides)
