# Changelog 74: Custom VDE Boot & Shutdown Splash (Plymouth Theme + In-Session Power Overlay)

1. **Custom VDE Plymouth Boot & Shutdown Theme (`plymouth/vde/`)**:
   - Created `plymouth/vde/vde.plymouth`, `plymouth/vde/vde.script`, and anti-aliased cyan spinner `plymouth/vde/spinner.png`.
   - Replaces stock Ubuntu/distro orange boot & shutdown splashes with a deep dark Mica navy backdrop (`#0b0d14` → `#101522`), centered VDE logo, smooth 60fps rotating cyan-blue spinner, mode-aware status text (`Starting VDE...`, `Shutting down...`, `Restarting...`), and subtle `Victorious Desktop Environment` footer wordmark.

2. **In-Session VDE Shutdown & Restart Splash (`vde_shell/daemon.py`)**:
   - Added `trigger_power_splash()` full-screen `Layer.OVERLAY` splash matching the Plymouth theme (`#0c0e14`, VDE logo, spinner, status text) that fades in seamlessly when clicking **Shut Down** or **Restart** before handing off to `systemctl poweroff` / `systemctl reboot`.
   - Added `vde-power-splash` to `compositor/rc.xml` `<windowRules>` (`serverDecoration="no"`).

3. **Automatic Installer Deployment (`install.sh`)**:
   - Added `plymouth/vde/*` to verified `CORE_COMPONENTS`.
   - Installs the theme to `/usr/share/plymouth/themes/vde/`, activates it via `update-alternatives` and `plymouth-set-default-theme vde`, and updates initramfs on persistent installs.
