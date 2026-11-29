# Changelog 67: Comprehensive Codebase Bug Audit & Stability Fixes

1. **Labwc Keybinds, Window Rules & Menu Syntax (`compositor/rc.xml`)**:
   - Added `onRelease="yes"` to `Super_L` and `Super_R` keybinds so `Win+<Key>` combos (`Win+Return`, `Win+E`, `Win+I`, `Win+L`, `Win+Left/Right`) no longer get swallowed by the Start Menu on key press.
   - Added `vde-startmenu` and `vde-taskbar` to `<windowRules>` with `serverDecoration="no"` so Labwc stops drawing white titlebars on the Start Menu and taskbar.
   - Fixed middle-click desktop binding from invalid attribute `command="..."` to `<command>...</command>`.

2. **Safe Session Launcher (`compositor/vde`, `compositor/vde-session`)**:
   - Eliminated duplicate display-manager kills and double `sleep 1` calls between `vde` and `vde-session`.
   - Fixed non-root Polkit hangs and accidental self-kill black screens: detects active graphical sessions (launching nested safely unless `--force-drm` is passed) and only invokes `systemctl --no-ask-password stop` when running as root on a Linux TTY.

3. **GTK3 Taskbar, Start Menu & Quick Settings Fixes (`astal-shell/vde_taskbar.py`, `vde_startmenu.py`, `vde_quicksettings.py`, `vde-bar`)**:
   - Fixed critical GTK3 SVG scaling bug (`new_from_file` ignoring `set_pixel_size`) by loading assets via `GdkPixbuf.Pixbuf.new_from_file_at_scale()`.
   - Removed invalid GTK3 CSS properties (`max-width`, `max-height`) and added `min-width: 0; min-height: 0;` to compact taskbar buttons.
   - Enabled RGBA visuals (`get_rgba_visual()`) across taskbar, Start Menu, and Quick Settings for proper acrylic translucency.
   - Added `GtkLayerShell` anchoring (`Layer.OVERLAY`) to Start Menu and Quick Settings so they position accurately on Wayland instead of ignoring `move()`.
   - Added `GLib.set_prgname("vde-quicksettings")` and `SIGTERM`/`SIGINT` PID cleanup handlers.
   - Replaced `pgrep` subprocess polling in `vde_taskbar.py` with zero-overhead `/proc/*/cmdline` scanning.
   - Added crash-count backoff in `vde-bar` so repeated Python taskbar failures cleanly fall back to `waybar` instead of spinning forever.

4. **Global GTK Button Sizing, Dark Labwc Theme & Installer Fixes (`compositor/gtk.css`, `compositor/themerc`, `install.sh`)**:
   - Fixed oversized global button padding in `compositor/gtk.css` and added compact rules for `.flat`, `.image-button`, and `.tab-close-btn`.
   - Deployed `VDE-Dark` Labwc theme properly to `/usr/share/themes/VDE-Dark/openbox-3/themerc` and `/etc/xdg/labwc/themerc-override` (previously placed at an ignored path), and added dark Fluent colors for the right-click desktop menu.
   - Changed GTK icon theme from `hicolor` to `Adwaita` so standard UI icons work alongside VDE's custom icons.

5. **Unix LF Line Endings (`.gitattributes`, `compositor/vde-terminal`, `compositor/vde-display-toggle`)**:
   - Converted CRLF shell scripts to LF so Linux `#!/usr/bin/env bash` shebangs execute without `bad interpreter` errors, and enforced LF via `.gitattributes`.
