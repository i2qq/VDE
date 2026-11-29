# Changelog 78: Fix Wayland Compositor Startup Race & Legacy Transparent Fallback

1. **Prevent Wayland Startup Race Falling Back to Waybar (`astal-shell/vde-bar`, `vde_shell/daemon.py`)**:
   - Added a Wayland socket readiness check (`$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY`) and explicit `GDK_BACKEND=wayland` when `LD_PRELOAD` is active in `astal-shell/vde-bar`.
   - Added a `Gtk.init_check()` retry loop in `vde_shell/daemon.py` so transient Pixman compositor startup timing never causes `vde_shell` to abort and fall back to Waybar.

2. **Fix Invisible/See-Through Legacy Start Menu Fallback (`astal-shell/vde_startmenu.py`)**:
   - Removed `set_app_paintable(True)` (which had no Cairo draw handler, making the legacy fallback Start Menu 100% transparent over the wallpaper).
