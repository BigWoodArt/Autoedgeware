"""Edits to the four built-in intensity presets (right-click a preset to change it). No Tk, so it can be tested.

Only the values the user changed are stored, in settings['preset_overrides'][preset name]. A preset is always
the program's own bundle with those values on top, so a new version's other values still arrive."""
from core import custom_intensity

# The same fields as Custom intensity, minus the speed-up percent (that one is a global setting).
FIELDS = [f for f in custom_intensity.FIELDS if f[0] != "speedup_percent"]
KEYS = [f[0] for f in FIELDS]


def get(settings, name):
    """The saved edits for one preset (empty dict if none)."""
    stored = (settings.get("preset_overrides") or {}).get(name)
    return {k: v for k, v in stored.items() if k in KEYS} if isinstance(stored, dict) else {}


def merged(bundle, overrides):
    """The preset's bundle with the user's edits on top."""
    cfg = dict(bundle)
    cfg.update({k: v for k, v in (overrides or {}).items() if k in KEYS})
    return cfg


def display_values(bundle, overrides):
    """What the editor shows: {key: text-or-bool}."""
    cfg = merged(bundle, overrides)
    return {k: custom_intensity.to_display(k, cfg[k]) for k in KEYS}


def parse(bundle, raw):
    """raw: {key: text-or-bool as typed}. Returns (overrides, errors).

    overrides holds only the values that differ from the built-in preset, in stored units. A field left as the
    preset has it is not checked (a built-in value such as moving speed 0 is below the Custom minimum)."""
    overrides, errors = {}, []
    for key, label, kind, lo, hi in FIELDS:
        shown = custom_intensity.to_display(key, bundle[key])
        typed = raw.get(key, shown)
        if kind == "bool":
            value = 1 if typed else 0
            if value != int(bool(bundle[key])):
                overrides[key] = value
            continue
        if str(typed).strip() == str(shown):
            continue
        try:
            number = float(str(typed).strip()) if kind == "sec" else int(str(typed).strip())
        except ValueError:
            errors.append(f"{label}: type a number.")
            continue
        if not lo <= number <= hi:
            errors.append(f"{label}: use a number from {lo:g} to {hi:g}.")
            continue
        value = round(number * 1000) if kind == "sec" else number
        if value != bundle[key]:
            overrides[key] = value
    return overrides, errors
