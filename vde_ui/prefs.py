"""
VDE Live Preferences Store (~/.config/vde/prefs.json).
Shared by Crossings Settings, vde-session, and vde_shell so every setting
actually changes desktop behavior immediately and persists across reboots.
"""

import json
import os

PREFS_PATH = os.path.expanduser("~/.config/vde/prefs.json")
PREFS_FILE = PREFS_PATH

DEFAULTS = {
    # Appearance & Glass
    "material": "mica",             # 'mica' | 'frosted' | 'solid'
    "accent": "#38bdf8",            # Hex accent color
    "wallpaper_mode": "fill",       # 'fill' | 'fit' | 'center' | 'stretch'
    "font_scale": 100,              # 90 | 100 | 110 | 125
    # Compositor & Graphics
    "compositor": "auto",           # 'auto' | 'wayfire' | 'hyprland' | 'labwc'
    "blur_strength": "standard",    # 'off' | 'subtle' | 'standard' | 'heavy'
    "corner_radius": 12,            # 0 | 8 | 12 | 16
    "animations": False,            # False (instant snappy) | True
    "vsync": True,                  # True | False
    # Taskbar & Desktop
    "taskbar_align": "center",      # 'center' | 'left'
    "taskbar_height": 48,           # 40 | 48 | 56
    "taskbar_autohide": False,      # False | True
    "show_desktop_icons": True,     # True | False
    "clock_24h": False,             # False (12h) | True (24h)
    "clock_seconds": False,         # False | True
    "clock_show_date": True,        # True | False
    # Display & Sound
    "night_light_temp": 4000,       # 2700 | 3500 | 4000 | 4500 | 5000
    "notification_sounds": True,    # True | False
    # Power
    "power_profile": "balanced",    # 'power-saver' | 'balanced' | 'performance'
    "screen_timeout": 15,           # minutes (0 = Never)
    "suspend_timeout": 30,          # minutes (0 = Never)
    "lid_action": "suspend",        # 'suspend' | 'lock' | 'nothing'
    # Input (Mouse, Touchpad, Keyboard)
    "mouse_speed": 0.0,             # -1.0 to 1.0
    "natural_scroll": False,        # False | True
    "tap_to_click": True,           # True | False
    "left_handed": False,           # False | True
    "cursor_size": 24,              # 24 | 32 | 48
    "kb_layout": "us",              # 'us' | 'gb' | 'de' | 'fr' | 'es' | 'ru' | 'jp'
    "kb_repeat_delay": 400,         # ms
    "kb_repeat_rate": 30,           # chars/sec
    "caps_behavior": "default",     # 'default' | 'ctrl' | 'escape'
    # Network & Region
    "dns_preset": "auto",           # 'auto' | '1.1.1.1' | '9.9.9.9' | '8.8.8.8'
    "first_day_of_week": "sunday",  # 'sunday' | 'monday'
    "temp_unit": "C",               # 'C' | 'F'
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
    if "material" in updates:
        try:
            with open(os.path.expanduser("~/.config/vde/material.conf"), "w", encoding="utf-8") as mf:
                mf.write(str(updates["material"]) + "\n")
        except OSError:
            pass
    return prefs


def get_pref(key, default=None):
    return load_prefs().get(key, DEFAULTS.get(key, default))
