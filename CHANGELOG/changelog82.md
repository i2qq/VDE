# Changelog 82 — Crossminal Launch Fix, Snappy Zero-Lag Shell & Stateful Crossings Settings

## Summary
Resolved Crossminal failing to launch, removed sluggish software-rendered animation lag from VDE shell popups, and rebuilt Crossings Settings to control real persistent desktop preferences instead of one-off session actions.

## Changes

### 1. Crossminal Launch Reliability (`apps/crossminal/crossminal.py`)
- Added missing `import shutil` that caused a `NameError` when resolving shell/terminal fallback executables.
- Added a `TypeError` fallback from `vte.spawn_async(...)` to `vte.spawn_sync(...)` to maintain compatibility across VTE 2.91 GI binding signatures (including Ubuntu 26.04).
- Moved `GLib.set_prgname` after the GTK/VTE availability guard and wrapped `CrossminalWindow()` initialization in a `try/except` that transparently falls back to `_exec_fallback_terminal()` (`vde-terminal` → `foot` → `xterm` → `gnome-terminal` → `x-terminal-emulator`).

### 2. Persistent Live Preferences Engine (`vde_ui/prefs.py`, `vde_ui/__init__.py`, `install.sh`)
- Added `vde_ui/prefs.py` backed by `~/.config/vde/prefs.json` storing `material`, `accent`, `taskbar_align`, `taskbar_height`, `show_desktop_icons`, `clock_24h`, `clock_seconds`, `animations`, `night_light_temp`, `power_profile`, and `screen_timeout`.
- Exported `load_prefs`, `save_prefs`, and `get_pref` from `vde_ui/__init__.py` and added `vde_ui/prefs.py` to `CORE_COMPONENTS` in `install.sh`.

### 3. Instant Snappy Shell Popups & Live Reload (`vde_shell/daemon.py`)
- Disabled 16ms software-rendered fade/slide loops by default (`animations: False`) so Start Menu, Quick Settings, and Calendar open and close instantaneously without sluggishness.
- Wired `VDEShellDaemon`, `TaskbarWindow`, `StartMenuOverlay`, `QuickSettingsOverlay`, and `CalendarOverlay` to read and apply live preferences:
  - Taskbar alignment (`center` / `left`) and height (`40` / `48` / `56` px)
  - Desktop icons visibility toggle
  - 24-hour clock & seconds display
  - Live dynamic accent color CSS provider
  - `reload-prefs` IPC command for immediate updates from Settings without restarting the shell

### 4. Stateful Crossings Settings (`apps/crossings/crossings_gui.py`)
- Removed one-off session action buttons (`Lock`, `Restart`, `Shut down`, `Project displays`) from Settings so every page focuses strictly on persistent configuration.
- Added **Taskbar & Desktop** page (alignment, height, desktop icons, 24h clock, seconds, animations toggle).
- Added live **Accent color** selector (`Cyan`, `Indigo`, `Emerald`, `Rose`, `Amber`) in Personalization.
- Upgraded **Sound & Audio** to read real current volume/mute state and list active PipeWire/PulseAudio output sinks (`pactl list short sinks`).
- Added Night Light warmth temperature (`3500K` / `4000K` / `4500K`) in **Display**.
- Upgraded **Power & Battery** to configure real `powerprofilesctl` profiles and screen idle timeout.
