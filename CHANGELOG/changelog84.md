# Changelog 84 — Fix VDE v3 Package Install Loop & Wayfire VM Launch Resilience

## Summary
Fixed two issues that prevented VDE v3 from installing Wayfire/GTK4 packages and launching cleanly on Ubuntu 26.04 VMs.

## Changes
- **Individual Package Installation (`install.sh`):** Split optional VDE v3 packages (`wayfire`, `gir1.2-gtk-4.0`, `libgtk4-layer-shell0`, `gir1.2-gtk4layershell-1.0`, `gir1.2-gtk4-layer-shell-1.0`, `gir1.2-gtklayershell-0.1`, `libgtk-layer-shell0`, `python3-gi-cairo`) into an individual per-package `apt_run` loop so one unavailable package alias on a distro never aborts installing the rest.
- **Wayfire Plugin Compatibility (`compositor/wayfire.ini`):** Removed `foreign-toplevel` from `[core] plugins` to avoid startup failure on Wayfire builds that don't expose it as a loadable plugin.
- **Compositor Startup Logging & Automatic Fallback (`compositor/vde-session`):** Logged Wayfire stderr to `/tmp/vde_compositor.log`, detected instant exits (`<2s`) in addition to non-zero exit codes, retried with `LIBGL_ALWAYS_SOFTWARE=1`, and fell back cleanly to `labwc` with Pixman if Wayfire cannot initialize on a VM GPU.
