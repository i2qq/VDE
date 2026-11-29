# Changelog 81: Fix Zombie `vde-bar` / Waybar Loop Blocking VDE v2 Shell Launch

1. **Clean Shell Lifecycle (`compositor/vde-session`, `compositor/autostart`)**:
   - Root cause: A lingering background `vde-bar` watchdog loop from an earlier session (stuck in its `waybar` fallback loop) caused `autostart`'s `pgrep` guard to skip launching the new `vde_shell/daemon.py`, keeping the old Waybar running instead of VDE v2.
   - `compositor/vde-session` now kills stale `vde_shell/daemon`, `vde-bar`, `vde_taskbar`, and `waybar` processes + cleans `~/.cache/vde/shell.sock` on both startup and `EXIT` trap.
   - `compositor/autostart` now unconditionally restarts a fresh `vde-bar` per Labwc session.
