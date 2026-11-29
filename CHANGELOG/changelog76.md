# Changelog 76: Complete Crossings Settings v2 Redesign (OpenClaw Row-Card & Home Bento Architecture)

1. **OpenClaw-Inspired Grouped Sidebar & Header (`apps/crossings/crossings_gui.py`)**:
   - Replaced bulky emoji tabs with a clean 228px matte dark sidebar (`#15171c`) organized under subtle category headers (**Overview**, **Device**, **Connectivity**, **Appearance**, **System**) with crisp SVG icons and a user profile footer.
   - Centered the `Find a setting...` search bar cleanly inside the headerbar with live sidebar filtering.

2. **Home Bento Overview Page**:
   - Added a device banner showing a live wallpaper thumbnail, hostname, and real-time RAM usage (`/proc/meminfo`).
   - Built a 2-column Bento grid with **Recommended settings** chevron links and a **Personalize your device** card featuring a 3×2 visual wallpaper thumbnail picker and live **Surface Material** dropdown (`Mica` / `Frosted Glass` / `Solid Dark`).

3. **Sleek Horizontal Setting Row Cards**:
   - Rebuilt all pages (**Display**, **Sound & Audio**, **Power & Battery**, **Network & Bluetooth**, **Personalization**, **Privacy & Security**, **About VDE**) using compact `#22252c` horizontal row cards (title + muted subtitle on the left, clean emerald `Gtk.Switch`, dropdown, slider, or compact action button on the right).
   - Wired every control to real system backends (`wlr-randr`, `brightnessctl`, `wlsunset`, `pactl`/`wpctl`, `nmcli`, `bluetoothctl`, `swaybg`, `vde-shell-ctl reload-mica`, `/proc/cpuinfo`, `/proc/meminfo`).
