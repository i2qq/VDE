# Changelog 68: VDE v2 Phase 1 — Shared Mica Visual Engine (`vde_ui`) & Unified Shell Daemon (`vde_shell`)

1. **Shared Visual & Mica Engine (`vde_ui/`)**:
   - `vde_ui/mica.py`: Implemented a fast, zero-dependency wallpaper-sampled Mica backdrop engine (`MicaBackdrop`, `attach_mica`) that pre-blurs the active desktop wallpaper and composites screen-aligned blurred slices + dark acrylic tint + crisp 1px glass borders via Cairo.
   - `vde_ui/theme.py`: Centralized Fluent CSS, 32-bit RGBA visual setup, `GtkLayerShell` anchoring helpers, and `GdkPixbuf`-scaled SVG/PNG icon loading.
   - `vde_ui/anim.py`: Added 60fps cubic-eased opacity fade and `GtkLayerShell` margin slide animations (`animate_opacity`, `animate_layer_margin`).

2. **Unified Single-Process Shell Daemon (`vde_shell/`)**:
   - `vde_shell/daemon.py`: Consolidated the Taskbar, Start Menu, and Quick Settings into a single lightweight GTK3 daemon sharing one cached Mica backdrop.
   - `vde_shell/ctl.py`: Added instant `<5ms` Unix-socket IPC (`~/.cache/vde/shell.sock`) supporting `toggle-start`, `toggle-quicksettings`, `reload-mica`, and `quit` — eliminating cold-boot lag when opening Start or Quick Settings.

3. **Entrypoint & Installer Integration (`astal-shell/vde-bar`, `qt-launcher/vde-launcher`, `compositor/autostart`, `compositor/menu.xml`, `install.sh`)**:
   - Wired `vde-bar` to run `vde_shell/daemon.py` as the primary shell engine with crash-count backoff fallback.
   - Wired `vde-launcher` and `vde-quicksettings` to toggle overlays instantaneously via `vde_shell/ctl.py`.
   - Added `vde_ui/` and `vde_shell/` to `install.sh` verification and deployment, plus `/usr/local/bin/vde-shell-ctl`.
