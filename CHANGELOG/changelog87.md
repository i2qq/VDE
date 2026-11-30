# Changelog 87 — Crossings v3: Maximal Full-OS Settings Hub (16 Real System Pages)

## Summary
Upgraded Crossings from a minimal settings panel into a full Windows 11-depth OS Settings Hub covering every major Linux desktop subsystem, backed by real system utilities and persistent VDE preferences.

## Changes

### 1. Expanded Preferences Schema (`vde_ui/prefs.py`)
- Added persistent keys for compositor engine (`compositor`, `blur_strength`, `corner_radius`, `vsync`), display/appearance (`wallpaper_mode`, `font_scale`, `taskbar_autohide`, `clock_show_date`), input (`mouse_speed`, `natural_scroll`, `tap_to_click`, `left_handed`, `cursor_size`, `kb_layout`, `kb_repeat_delay`, `kb_repeat_rate`, `caps_behavior`), power (`suspend_timeout`, `lid_action`), audio (`notification_sounds`), and network/region (`dns_preset`, `first_day_of_week`, `temp_unit`).
- Aliased `PREFS_FILE = PREFS_PATH` for seamless GTK4 taskbar live-reloading.

### 2. Modular Linux System Backend (`apps/crossings/sys_backend.py`, `install.sh`)
- Added timeout-guarded system inspection and control helpers for `wlr-randr`, `brightnessctl`, `pactl` (output + microphone sinks/sources), `nmcli` (Wi-Fi radio + live SSID scan/connect), `bluetoothctl` (power/scan/connect), `powerprofilesctl`, `df`/Trash/cache cleanup, live `wayfire.ini`/`hyprland.conf` config sync, `.desktop` installed apps & `~/.config/autostart` manager, `timedatectl`, `hostnamectl`, `ufw`, and `systemctl`.
- Registered `apps/crossings/sys_backend.py` in `install.sh` `CORE_COMPONENTS`.

### 3. Maximal Crossings v3 Settings UI (`apps/crossings/crossings_gui.py`)
- Expanded Settings to **16 full pages** with keyword-indexed live search across every setting and 100% guaranteed `-symbolic` Adwaita sidebar icons:
  - **Overview:** Home Bento overview
  - **System:** Display (monitor/mode/refresh/rotation/scale/brightness/Night Light), Sound & Audio (output + mic volume/mute/device selectors), Power & Battery, Storage (live disk usage bars + Trash & thumbnail cleanup), Compositor & Glass (Wayfire/Hyprland/Labwc selector, GPU Kawase blur strength, corner radius, VSync)
  - **Devices & Input:** Bluetooth & Devices, Mouse & Touchpad, Keyboard & Typing
  - **Network:** Wi-Fi & Network (radio toggle, live SSID list + Connect, DNS presets, local IP)
  - **Appearance:** Personalization (Mica/Frosted/Solid, accent, text scale, wallpaper fit + gallery + custom picker), Taskbar & Desktop
  - **Apps & System:** Apps & Startup (default apps via `xdg-mime`, `~/.config/autostart` toggles, installed app launcher), Time & Language (NTP, timezone, locale, week start, °C/°F), Accounts & Security (hostname rename, UFW firewall, SSH status, privacy), Updates & About (one-click VDE update + full CPU/GPU/RAM/Kernel specs)
