# Changelog 83 — VDE v3 Phase 1 & 2: Wayfire Acrylic Blur, Hyprland Mode & Hyper-Clean GTK4 Taskbar

## Summary
Upgraded VDE's core architecture to VDE v3: migrated the default compositor to **Wayfire** with a high-saturation GPU Kawase Acrylic blur pipeline, added an optional **Hyprland Mode** (`vde --hyprland`), introduced global **GTK4** slim `─ □ ✕` Fluent styling, retired legacy `astal-shell`/Waybar runner dependencies, and built the **hyper-clean GTK4 frosted-glass taskbar**.

## Changes

### 1. Wayfire Compositor & VDE Acrylic Blur (`compositor/wayfire.ini`)
- Configured floating-first Wayfire with multi-pass GPU Kawase blur (`kawase_iterations = 3`, `saturation = 1.45`) applied to toplevels and VDE shell surfaces (`vde-taskbar`, `vde-shell`).
- Enabled snappy 180ms GPU open/close animations, drag-to-edge Snap Layouts (`grid` + `move`), Alt+Tab switcher, `❖+Tab` Expo Task View, and slim 28px server-side fallback titlebars with `minimize maximize close`.

### 2. Optional Hyprland Mode (`compositor/hyprland.conf`)
- Added ready-to-use floating Windows 11 style Hyprland config (`vde --hyprland` or `"compositor": "hyprland"` in `~/.config/vde/prefs.json`) with glowing cyan/teal borders, Kawase blur + micro-noise (`noise = 0.016`, `vibrancy = 0.35`), layer-shell blur rules, bezier spring animations, and full GTK4 `─ □ ✕` window controls.

### 3. Global GTK4 Fluent Chrome (`compositor/gtk4.css`, `install.sh`)
- Configured `/etc/gtk-4.0/settings.ini` and `~/.config/gtk-4.0/settings.ini` with `gtk-decoration-layout = :minimize,maximize,close` so GTK4 windows display compact Windows 11 `─ □ ✕` controls.
- Added `compositor/gtk4.css` with 30px slim titlebars, 28×24px window buttons (red hover on Close), and Iced-style frosted translucent cards (`.vde-card`).

### 4. Hyper-Clean GTK4 Frosted-Glass Taskbar (`vde_shell/taskbar_gtk4.py`, `vde_shell/vde-bar`, `vde_shell/daemon.py`)
- Built native GTK4 + `Gtk4LayerShell` bottom taskbar (`vde_shell/taskbar_gtk4.py`) with zero boxes behind idle icons, subtle translucent glass tile + bottom accent pill for running apps, bare system tray (live Network, Volume/Mute with scroll-wheel control, Battery), and bare right-aligned 2-line clock.
- Live-reloads `~/.config/vde/prefs.json` automatically for taskbar alignment, height, clock format, accent color, and surface material.
- Replaced legacy `astal-shell/vde-bar` + Waybar fallback with `vde_shell/vde-bar` and added `--no-taskbar` support to `vde_shell/daemon.py` for seamless coexistence until Phase 3 migrates Start Menu & Quick Settings to GTK4.

### 5. Session & Installer Updates (`compositor/vde-session`, `compositor/autostart`, `install.sh`)
- Updated `compositor/vde-session` to auto-select `wayfire` → `Hyprland` → `labwc` (with `--wayfire`, `--hyprland`, `--labwc` CLI overrides and automatic software-GL fallback).
- Updated `install.sh` to install `wayfire`, `gir1.2-gtk-4.0`, `libgtk4-layer-shell0`, and `gir1.2-gtk4layershell-1.0`, deploy all Wayfire/Hyprland/GTK4 configs, and remove legacy `astal-shell/` Waybar entries from `CORE_COMPONENTS`.
