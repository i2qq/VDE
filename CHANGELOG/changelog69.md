# Changelog 69: Interactive Windows 11 Desktop / Home Screen Layer (`vde_shell/desktop.py`)

1. **Interactive Desktop / Home Screen (`vde_shell/desktop.py`)**:
   - Added a `Layer.BACKGROUND` desktop surface (with X11 `DESKTOP` window fallback) hosted inside `vde_shell/daemon.py`.
   - Renders the cover-scaled wallpaper directly via Cairo (so the home screen always renders cleanly even if `swaybg` is absent).
   - Displays Windows-style interactive Desktop Icons (**This PC**, **Recycle Bin**, **Terminal**) plus live auto-refreshing files, folders, and `.desktop` shortcuts from `~/Desktop` with single-click selection and double-click launch.
   - Added a Fluent Dark Mica right-click desktop menu (**New Folder**, **New Text Document**, **Open in Terminal**, **Personalize**, **Refresh Desktop**).

2. **Daemon, Compositor & Installer Wiring (`vde_shell/daemon.py`, `compositor/rc.xml`, `install.sh`)**:
   - Mounted `DesktopWindow` in `VDEShellDaemon` alongside Taskbar, Start Menu, and Quick Settings, with `refresh-desktop` and `reload-mica` IPC support.
   - Added `vde-desktop` to `compositor/rc.xml` `<windowRules>` (`serverDecoration="no"`).
   - Added `vde_shell/desktop.py` to `install.sh` `CORE_COMPONENTS`.
