# Changelog 72: Fix Ubuntu `gir1.2-gtklayershell-0.1` Package Name & Polish Start Menu Icons/Spacing

1. **Fix Wayland Layer-Shell Package Name (`install.sh`)**:
   - Corrected `gir1.2-gtk-layer-shell-0.1` → `gir1.2-gtklayershell-0.1` (Ubuntu/Debian's actual package name) and added `python3-gi-cairo` to the primary package list.
   - Verified live on `vmvde2`: Taskbar locks cleanly to the bottom edge (`y=752..800`), Desktop Icons flow in crisp vertical columns down the left edge, and Start Menu opens smoothly above the taskbar with real wallpaper-sampled Mica blur and zero titlebar.

2. **Start Menu Visual Polish (`vde_shell/daemon.py`)**:
   - Replaced remaining footer Unicode emojis (`👤`, `🔄`, `🔒`, `⏻`) with crisp SVG/theme icons (`avatar-default`, `tray-lock`, `view-refresh`, `system-shutdown`) so zero missing-glyph boxes appear.
   - Top-aligned the Start Menu pinned `FlowBox` (`set_valign(Gtk.Align.START)`) for tight, even Windows 11 row spacing.
