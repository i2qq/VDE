# Changelog 77: Modern SVG Quick Settings Control Center & Separate Calendar Flyout

1. **Redesigned Quick Settings Control Center (`vde_shell/daemon.py`)**:
   - Eliminated all cartoon color emojis (📡🌙🔇✂️⚙️🔒☀️) in favor of crisp monochrome SVG icons (`wifi`, `bluetooth`, `theme-switch`, `volume`, `applets-screenshooter`, `all-apps`, `settings`, `tray-lock`).
   - Built a sleek 3×2 toggle pill grid with labels cleanly below each pill, refined thin cyan Volume & Brightness sliders with live percentage readouts, and a compact footer bar with Settings and Lock shortcuts — all rendered on the active Mica / Frosted Glass surface.

2. **Dedicated Calendar & Date Flyout (`vde_shell/daemon.py`, `compositor/rc.xml`)**:
   - Split the Calendar into its own `CalendarOverlay` triggered by clicking the taskbar clock, keeping Quick Settings compact and focused.
   - Added `vde-calendar` to `compositor/rc.xml` `<windowRules>` (`serverDecoration="no"`).

3. **Retired Legacy Emoji Quick Settings (`astal-shell/vde_quicksettings.py`)**:
   - Replaced the old standalone cartoon-emoji window with a clean IPC shim delegating to `vde_shell/ctl.py toggle-quicksettings`.
