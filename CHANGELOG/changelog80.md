# Changelog 80: Live Reactive SVG System Tray Icons (Network, Volume & Battery)

1. **Reactive Icon-Only System Tray (`vde_shell/daemon.py`)**:
   - Upgraded `TaskbarWindow._update_status()` so the taskbar tray icons dynamically swap SVG assets in real time based on live hardware state:
     - **Network**: Swaps between `wifi` and `wifi-off` by reading `/sys/class/net/*/carrier`.
     - **Volume**: Swaps between `volume` (≥40%), `volume-low` (<40%), and `audio-volume-muted` (muted/0%) via `pactl`.
     - **Battery**: Dynamically hides on desktops, swaps between `battery` and `battery-low` (<20%) on laptops.
   - Added a live hover tooltip showing the active interface, volume percentage / mute status, and battery level.
