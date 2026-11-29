# Changelog 79: Clean Icon-Only Taskbar System Tray (No "Online" Text) & Working Click Handlers

1. **Icon-Only System Tray in Waybar Fallback (`astal-shell/waybar_config.jsonc`, `astal-shell/waybar_safe_config.jsonc`)**:
   - Removed `"Online"`, `"Offline"`, and `"{volume}%"` text labels so the taskbar tray shows only crisp icons (matching modern clean taskbar proportions).
   - Removed the duplicate left-side `custom/vde_pill` from Waybar configs as well.
   - Fixed `on-click` handlers on network, audio, and clock to toggle `vde_shell` overlays or open `crossings` Settings cleanly if running in fallback mode.

2. **Tray Chevron Polish (`vde_shell/daemon.py`)**:
   - Added a subtle monochrome `^` tray chevron (`pan-up-symbolic`) alongside the icon-only Wi-Fi / Volume / Battery cluster and 2-line clock.
