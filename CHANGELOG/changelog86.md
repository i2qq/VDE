# Changelog 86 — Fix GTK4 Taskbar Start Icon, Crossings Sidebar Icons & `─ □ ✕` Controls

## Summary
Fixed the visual bugs spotted in live VDE v3 VM testing on the GTK4 taskbar and Crossings Settings.

## Changes
- **GTK4 Taskbar Start Icon (`vde_shell/taskbar_gtk4.py`):** Pointed the Start button to `vde_logo` and searched both `assets/icons/glm/` and `assets/icons/` so the VDE logo renders sharply instead of a generic fallback document icon.
- **Crossings Sidebar Icons (`apps/crossings/crossings_gui.py`):** Switched all sidebar icon names to guaranteed Adwaita `-symbolic` icons (`go-home-symbolic`, `video-display-symbolic`, `audio-volume-high-symbolic`, `battery-good-symbolic`, `network-wireless-symbolic`, `applications-graphics-symbolic`, `view-grid-symbolic`, `security-high-symbolic`, `dialog-information-symbolic`) to eliminate missing blue-diamond icons.
- **Explicit `─ □ ✕` Window Controls & Live Compositor Detection (`apps/crossings/crossings_gui.py`):** Explicitly set `hb.set_decoration_layout(":minimize,maximize,close")` so GNOME defaults cannot hide minimize/maximize buttons, and updated `About VDE` to report `VDE v3` with live compositor detection (`Wayfire` / `Hyprland Mode` / `Labwc`).
