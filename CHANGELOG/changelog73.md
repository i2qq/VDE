# Changelog 73: Compact Start Menu Proportions & Independent VDE Branding

1. **Compact Start Menu Proportions (`vde_shell/daemon.py`)**:
   - Reduced Start Menu default height from `560x520` to `520x360` with top-aligned icon rows (`set_valign(Gtk.Align.START)`) so it sits cleanly above the taskbar without dominating the screen.

2. **Remove Windows / Win / W11 / W10 Branding Across VDE**:
   - Replaced all user-facing and code-comment references to `Windows 11`, `Windows 10`, `Win Key`, and `Win+<Key>` across `vde_shell/`, `vde_ui/`, `compositor/`, `astal-shell/`, and all 12 `apps/` with VDE's own identity (`VDE Fluent` and `❖` key notation such as `❖+L`, `❖+Space`, `❖+A`, `❖+N`, `❖+P`, `❖+Shift+S`).
   - Updated Start Menu search placeholder to `"Search apps, files, and settings..."` and session banner to `"Shell: VDE Mica Taskbar & App Launcher"`.
