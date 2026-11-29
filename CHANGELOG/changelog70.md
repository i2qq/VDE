# Changelog 70: Fix Live Visual Bugs — Layer-Shell Anchoring, Mica Surface Draw, Vertical Desktop Icons & Crisp Taskbar Icons

1. **Fix Floating Middle-of-Screen Taskbar (`vde_ui/theme.py`, `install.sh`)**:
   - Preloaded `libgtk-layer-shell.so.0` via `ctypes.CDLL(..., RTLD_GLOBAL)` before `import gi` so Wayland `GtkLayerShell` anchoring works reliably in Python (locking the Taskbar to the bottom edge, Desktop to `Layer.BACKGROUND`, and Start Menu / Quick Settings to `Layer.OVERLAY`).
   - Added a dedicated install step for `gir1.2-gtk-layer-shell-0.1` and `libgtk-layer-shell0` in `install.sh` so fallback apt runs never skip it.

2. **Fix Invisible/Transparent Mica Bar (`vde_ui/mica.py`, `vde_ui/theme.py`)**:
   - Updated `attach_mica()` to propagate draw to child widgets and return `True` so GTK3's default CSS window renderer no longer overwrites the blurred Mica backdrop with transparent.
   - Elevated VDE Shell CSS to `GTK_STYLE_PROVIDER_PRIORITY_USER` so global `/etc/gtk-3.0/gtk.css` button styles never bloat taskbar or desktop buttons.

3. **Fix Desktop Icon Layout & Duplicates (`vde_shell/desktop.py`)**:
   - Replaced `FlowBox` with a deterministic vertical-column `Gtk.Grid` (6 icons per column down the left side like Windows).
   - Removed idle gray button boxes so desktop icons float cleanly with crisp shadowed labels.
   - Deduplicated built-in icons against `~/Desktop/*.desktop` and hid `Launch VDE` while inside VDE.

4. **Crisp Taskbar Icons & Start Logo (`vde_shell/daemon.py`)**:
   - Replaced missing-glyph Unicode emojis (`🌐` tofu box) with crisp SVG icons (`wifi`, `volume`, `battery`).
   - Replaced the squished Start wordmark with a razor-sharp Cairo-drawn 4-pane Fluent cyan-blue Start logo.
   - Fixed the Show Desktop strip width (`6px`) so it no longer renders as a wide empty box.
