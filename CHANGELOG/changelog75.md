# Changelog 75: Tight Taskbar Spacing, Full Mica & Frosted Glass Themes, Clean Single Start Button & Top-Bar Crossnip

1. **Tight 10px Popup Spacing & Single Start Button (`vde_shell/daemon.py`)**:
   - Reduced Start Menu & Quick Settings Layer-Shell bottom margin from `56px` (which doubled on top of the taskbar's 48px exclusive zone) to a crisp **`10px`** gap right above the taskbar.
   - Removed the redundant left-side `❖ VDE` pill button that duplicated the center Start button.

2. **Full Mica & Frosted Glass Material Engine (`vde_ui/mica.py`, `apps/crossings/crossings_gui.py`)**:
   - Added selectable surface material profiles persisted in `~/.config/vde/material.conf`:
     - **Mica**: Wallpaper-tinted dark surface with deep blur, subtle top specular sheen, and 1px glass rim.
     - **Frosted Glass (Acrylic)**: High-translucency frosted blur with luminous top sheen gradient and brighter glass border.
     - **Solid Dark**: Minimal high-contrast dark mode.
   - Added one-click **Surface Material & Glass Theme** selector in **Crossings → Personalization** with instant live reload across Taskbar, Start Menu, and Quick Settings via `vde-shell-ctl reload-mica`.

3. **Sleek Top-Center Floating Snipping Bar (`apps/crossnip/crossnip.py`, `compositor/rc.xml`)**:
   - Redesigned Crossnip into a compact frosted-glass top-center floating overlay bar (`Rectangle`, `Fullscreen`, `3s Delay`, `Close`) with crisp `#38bdf8` cyan selection borders, instant `wl-copy` clipboard copy, auto-save to `~/Pictures/Screenshots`, and `serverDecoration="no"` in `rc.xml`.
