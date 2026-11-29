"""
VDE Interactive Desktop / Home Screen Layer (Layer.BACKGROUND).
Renders the desktop wallpaper (cover-scaled), Windows-style vertical columns
of borderless Desktop Icons (This PC, Recycle Bin, plus ~/Desktop items),
and a Fluent Dark Mica right-click context menu.
"""

import os
import subprocess
import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gtk, Gdk, GdkPixbuf, GLib  # noqa: E402

from vde_ui import (  # noqa: E402
    ASSETS_DIR,
    HAS_GI_CAIRO,
    MicaBackdrop,
    enable_rgba,
    get_primary_geometry,
    load_icon,
    setup_layer_shell,
)

DESKTOP_CSS = b"""
window.vde-desktop {
    background-color: transparent;
}

button.desktop-icon {
    min-width: 78px;
    min-height: 78px;
    background-color: transparent;
    background-image: none;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 6px 4px;
    box-shadow: none;
    transition: all 0.12s ease;
}

button.desktop-icon:hover {
    background-color: rgba(255, 255, 255, 0.14);
    border-color: rgba(255, 255, 255, 0.24);
}

button.desktop-icon.selected {
    background-color: rgba(56, 189, 248, 0.28);
    border-color: rgba(56, 189, 248, 0.70);
}

.desktop-icon-label {
    font-size: 11px;
    font-weight: 500;
    color: #ffffff;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.95);
}

menu.vde-ctx-menu {
    background-color: rgba(26, 26, 32, 0.96);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 10px;
    padding: 6px;
}

menu.vde-ctx-menu menuitem {
    border-radius: 6px;
    padding: 6px 14px;
    color: #f4f4f5;
    font-size: 12px;
}

menu.vde-ctx-menu menuitem:hover {
    background-color: #0284c7;
    color: #ffffff;
}
"""

ICONS_PER_COLUMN = 6
HIDDEN_DESKTOP_NAMES = {"launch vde", "vde-launch", "vde"}


def _find_wallpaper():
    for path in (
        os.path.expanduser("~/.config/vde/wallpaper.png"),
        os.path.join(ASSETS_DIR, "wallpapers", "default.png"),
        os.path.join(ASSETS_DIR, "wallpapers", "vde_default.png"),
        os.path.join(ASSETS_DIR, "wallpapers", "vde_mica_dark.png"),
    ):
        if os.path.isfile(path):
            return path
    return None


def _parse_desktop_exec(path):
    name = os.path.splitext(os.path.basename(path))[0]
    icon = "application-x-executable"
    exec_cmd = None
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if line.startswith("Name=") and name == os.path.splitext(os.path.basename(path))[0]:
                    name = line.split("=", 1)[1].strip()
                elif line.startswith("Icon="):
                    icon = line.split("=", 1)[1].strip()
                elif line.startswith("Exec=") and not exec_cmd:
                    raw = line.split("=", 1)[1].strip()
                    exec_cmd = " ".join(p for p in raw.split() if not p.startswith("%"))
    except OSError:
        pass
    return name, icon, exec_cmd


class DesktopWindow(Gtk.Window):
    def __init__(self, shell):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.shell = shell
        self.set_title("vde-desktop")
        self.set_role("desktop")
        self.set_decorated(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.get_style_context().add_class("vde-desktop")

        enable_rgba(self)
        self._wp_surface = None
        self._wp_key = None
        self._selected_btn = None
        self._desktop_dir = os.path.expanduser("~/Desktop")
        os.makedirs(self._desktop_dir, exist_ok=True)
        self._last_snapshot = None

        layered = setup_layer_shell(
            self,
            layer="background",
            anchors=("top", "bottom", "left", "right"),
            exclusive=False,
            keyboard="none",
        )
        if not layered:
            self.set_type_hint(Gdk.WindowTypeHint.DESKTOP)
            self.set_keep_below(True)
            self._fit_screen()
            screen = Gdk.Screen.get_default()
            if screen:
                screen.connect("size-changed", lambda *_: self._fit_screen())

        if HAS_GI_CAIRO:
            self.connect("draw", self._on_draw_wallpaper)

        event_box = Gtk.EventBox()
        event_box.set_visible_window(False)
        event_box.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
        event_box.connect("button-press-event", self._on_bg_click)
        self.add(event_box)

        # Deterministic Windows-style vertical columns down the left edge
        self.icon_grid = Gtk.Grid()
        self.icon_grid.set_row_spacing(8)
        self.icon_grid.set_column_spacing(8)
        self.icon_grid.set_halign(Gtk.Align.START)
        self.icon_grid.set_valign(Gtk.Align.START)
        self.icon_grid.set_margin_top(16)
        self.icon_grid.set_margin_left(14)
        self.icon_grid.set_margin_bottom(64)
        event_box.add(self.icon_grid)

        self.refresh_icons(force=True)
        GLib.timeout_add_seconds(4, lambda: (self.refresh_icons(force=False), True)[1])

    def _fit_screen(self):
        x, y, w, h = get_primary_geometry()
        self.set_size_request(w, h)
        self.resize(w, h)
        self.move(x, y)

    def _get_wallpaper_surface(self, w, h):
        wp = _find_wallpaper()
        if not wp:
            return None
        try:
            mtime = os.path.getmtime(wp)
        except OSError:
            return None
        key = (wp, mtime, w, h)
        if self._wp_surface is not None and self._wp_key == key:
            return self._wp_surface
        try:
            pb = GdkPixbuf.Pixbuf.new_from_file(wp)
            iw, ih = pb.get_width(), pb.get_height()
            scale = max(w / float(iw), h / float(ih))
            nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
            scaled = pb.scale_simple(nw, nh, GdkPixbuf.InterpType.BILINEAR)
            ox = max(0, (nw - w) // 2)
            oy = max(0, (nh - h) // 2)
            cropped = scaled.new_subpixbuf(ox, oy, min(w, nw - ox), min(h, nh - oy))
            self._wp_surface = Gdk.cairo_surface_create_from_pixbuf(cropped, 1, None)
            self._wp_key = key
            return self._wp_surface
        except Exception:
            return None

    def _on_draw_wallpaper(self, widget, cr):
        alloc = widget.get_allocation()
        w, h = alloc.width, alloc.height
        if w <= 0 or h <= 0:
            return False
        cr.save()
        surf = self._get_wallpaper_surface(w, h)
        if surf is not None:
            cr.set_source_surface(surf, 0, 0)
            cr.paint()
        else:
            cr.set_source_rgb(0.09, 0.09, 0.11)
            cr.paint()
        cr.restore()

        child = widget.get_child()
        if child is not None:
            widget.propagate_draw(child, cr)
        return True

    def invalidate_wallpaper(self):
        self._wp_surface = None
        self._wp_key = None
        MicaBackdrop.shared().invalidate()
        self.queue_draw()

    def _clear_selection(self):
        if self._selected_btn is not None:
            self._selected_btn.get_style_context().remove_class("selected")
            self._selected_btn = None

    def _make_icon_button(self, label, icon_name, fallback_icon, on_open):
        btn = Gtk.Button()
        btn.get_style_context().add_class("desktop-icon")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.set_halign(Gtk.Align.CENTER)
        box.pack_start(load_icon(icon_name, 38, fallback_icon), False, False, 0)

        lbl = Gtk.Label(label=label)
        lbl.get_style_context().add_class("desktop-icon-label")
        lbl.set_ellipsize(3)
        lbl.set_max_width_chars(11)
        lbl.set_justify(Gtk.Justification.CENTER)
        box.pack_start(lbl, False, False, 0)
        btn.add(box)

        def _on_press(_w, event):
            if event.button == 1:
                self._clear_selection()
                btn.get_style_context().add_class("selected")
                self._selected_btn = btn
                if event.type == Gdk.EventType._2BUTTON_PRESS:
                    on_open()
                return True
            return False

        btn.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
        btn.connect("button-press-event", _on_press)
        return btn

    def refresh_icons(self, force=False):
        try:
            entries = sorted(
                e for e in os.listdir(self._desktop_dir) if not e.startswith(".")
            )
        except OSError:
            entries = []

        if not force and entries == self._last_snapshot:
            return
        self._last_snapshot = entries
        self._selected_btn = None

        for child in self.icon_grid.get_children():
            self.icon_grid.remove(child)

        items = [
            ("This PC", "crossmanager", "system-file-manager", lambda: self._spawn("/usr/local/bin/crossmanager")),
            ("Recycle Bin", "crossbin", "user-trash", lambda: self._spawn("/usr/local/bin/crossbin")),
            ("Terminal", "crossminal", "utilities-terminal", lambda: self._spawn("/usr/local/bin/crossminal")),
        ]
        seen = {"this pc", "recycle bin", "terminal", "crossbin", "crossminal", "crossmanager"}

        for entry in entries:
            full_path = os.path.join(self._desktop_dir, entry)
            if os.path.isdir(full_path):
                items.append((
                    entry,
                    "folder",
                    "app-files",
                    lambda p=full_path: subprocess.Popen(["/usr/local/bin/crossmanager", p], start_new_session=True),
                ))
            elif entry.endswith(".desktop"):
                name, icon, exec_cmd = _parse_desktop_exec(full_path)
                low = name.lower()
                if low in seen or low in HIDDEN_DESKTOP_NAMES or "launch vde" in low:
                    continue
                seen.add(low)
                cb = (lambda c=exec_cmd: subprocess.Popen(c, shell=True, start_new_session=True)) if exec_cmd else (lambda: None)
                items.append((name, icon, "application-x-executable", cb))
            else:
                icon = "text-x-generic" if entry.endswith((".txt", ".md", ".py", ".sh")) else "application-x-executable"
                items.append((
                    entry,
                    icon,
                    "text-editor",
                    lambda p=full_path: subprocess.Popen(["xdg-open", p], start_new_session=True),
                ))

        for idx, (label, icon, fb, cb) in enumerate(items):
            col = idx // ICONS_PER_COLUMN
            row = idx % ICONS_PER_COLUMN
            self.icon_grid.attach(self._make_icon_button(label, icon, fb, cb), col, row, 1, 1)

        self.icon_grid.show_all()

    def _spawn(self, cmd):
        try:
            subprocess.Popen(cmd.split(), start_new_session=True)
        except Exception:
            pass

    def _create_new_item(self, is_dir=False):
        base = "New Folder" if is_dir else "New Text Document"
        ext = "" if is_dir else ".txt"
        idx = 0
        while True:
            suffix = "" if idx == 0 else f" ({idx})"
            target = os.path.join(self._desktop_dir, f"{base}{suffix}{ext}")
            if not os.path.exists(target):
                break
            idx += 1
        try:
            if is_dir:
                os.makedirs(target, exist_ok=True)
            else:
                with open(target, "w", encoding="utf-8") as f:
                    f.write("")
        except OSError:
            pass
        self.refresh_icons(force=True)

    def _on_bg_click(self, _widget, event):
        if event.button == 1:
            self._clear_selection()
            self.shell.startmenu.hide_animated()
            self.shell.quicksettings.hide_animated()
            return False
        if event.button == 3:
            self._show_context_menu(event)
            return True
        return False

    def _show_context_menu(self, event):
        menu = Gtk.Menu()
        menu.get_style_context().add_class("vde-ctx-menu")
        items = [
            ("New Folder", lambda *_: self._create_new_item(is_dir=True)),
            ("New Text Document", lambda *_: self._create_new_item(is_dir=False)),
            (None, None),
            ("Open in Terminal", lambda *_: self._spawn("/usr/local/bin/crossminal")),
            ("Personalize (Crossings)", lambda *_: self._spawn("/usr/local/bin/crossings")),
            ("Refresh Desktop", lambda *_: (self.invalidate_wallpaper(), self.refresh_icons(force=True))),
        ]
        for label, cb in items:
            if label is None:
                menu.append(Gtk.SeparatorMenuItem())
            else:
                mi = Gtk.MenuItem(label=label)
                mi.connect("activate", cb)
                menu.append(mi)
        menu.show_all()
        menu.popup_at_pointer(event)
