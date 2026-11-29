"""
VDE Live Preferences Store (~/.config/vde/prefs.json).
Shared by Crossings Settings and vde_shell so every setting actually changes
desktop behavior immediately and persists across reboots.
"""

import json
import os

PREFS_PATH = os.path.expanduser("~/.config/vde/prefs.json")

DEFAULTS = {
    "material": "mica",          # 'mica' | 'frosted' | 'solid'
    "accent": "#38bdf8",         # Hex accent color
    "taskbar_align": "center",   # 'center' | 'left'
    "taskbar_height": 48,        # 40 | 48 | 56
    "show_desktop_icons": True,  # True | False
    "clock_24h": False,          # False (12h) | True (24h)
    "clock_seconds": False,      # False | True
    "animations": False,         # False (instant snappy) | True (fade/slide)
    "night_light_temp": 4000,    # 3500 | 4000 | 4500
    "power_profile": "balanced", # 'power-saver' | 'balanced' | 'performance'
    "screen_timeout": 15,        # minutes (0 = Never)
}


def load_prefs():
    prefs = dict(DEFAULTS)
    try:
        if os.path.isfile(PREFS_PATH):
            with open(PREFS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                prefs.update(data)
    except Exception:
        pass
    return prefs


def save_prefs(updates):
    prefs = load_prefs()
    prefs.update(updates)
    os.makedirs(os.path.dirname(PREFS_PATH), exist_ok=True)
    with open(PREFS_PATH, "w", encoding="utf-8") as f:
        json.dump(prefs, f, indent=2)
    # Keep legacy material.conf in sync for mica.py
    if "material" in updates:
        try:
            with open(os.path.expanduser("~/.config/vde/material.conf"), "w", encoding="utf-8") as mf:
                mf.write(str(updates["material"]) + "\n")
        except OSError:
            pass
    return prefs


def get_pref(key, default=None):
    return load_prefs().get(key, DEFAULTS.get(key, default))
