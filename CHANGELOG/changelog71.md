# Changelog 71: Fix GTK Init & Cairo Foreign Struct Crash + Proper Layer-Shell LD_PRELOAD

1. **Fix `Gtk couldn't be initialized` & `cairo.Context` Foreign Struct Crash (`vde_ui/theme.py`, `vde_ui/mica.py`, `vde_shell/desktop.py`, `vde_shell/daemon.py`)**:
   - Removed in-process `ctypes.CDLL` preload hack in `vde_ui/theme.py` and moved official `LD_PRELOAD` for `libgtk-layer-shell.so.0` into `astal-shell/vde-bar` so GTK3 initializes cleanly with full Wayland Layer-Shell anchoring.
   - Added `HAS_GI_CAIRO` detection (`gi.require_foreign("cairo")`) so Cairo `draw` hooks gracefully skip when `python3-gi-cairo` is absent instead of crashing/spamming `TypeError: Couldn't find foreign struct converter for 'cairo.Context'`.
   - Added solid CSS Dark Mica backgrounds (`window.vde-taskbar-win`, `window.vde-popup-win`) and replaced the Cairo Start logo with a pure GTK3 CSS 4-pane Fluent logo (zero Cairo dependency).

2. **Fix Waybar Fallback CSS & Installer Dependencies (`astal-shell/waybar_style.css`, `install.sh`)**:
   - Removed invalid `text-align: center;` from `waybar_style.css` line 194.
   - Added `python3-gi-cairo` to `install.sh` alongside `gir1.2-gtk-layer-shell-0.1` and `libgtk-layer-shell0`.
