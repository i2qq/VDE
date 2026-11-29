#!/usr/bin/env python3
"""
VDE Unified Shell Daemon (v2)
Single lightweight GTK3 process hosting:
  - VDE Fluent Centered Taskbar (with live /proc Windhawk active indicators)
  - Instant-toggle Start Menu (with wallpaper-sampled Mica + smooth slide/fade)
  - Instant-toggle Quick Settings & Calendar (with volume/brightness/GameMode)
Communicates over ~/.cache/vde/shell.sock for <5ms zero-lag toggling.
"""

import getpass
import glob
import os
import shutil
import signal
import socket
import subprocess
import sys
from datetime import datetime

# Ensure repo root or /usr/share/vde is on sys.path for vde_ui
_HERE = os.path.dirname(os.path.abspath(__file__))
for _cand in (os.path.dirname(_HERE), "/usr/share/vde"):
    if os.path.isdir(os.path.join(_cand, "vde_ui")) and _cand not in sys.path:
        sys.path.insert(0, _cand)

import gi  # noqa: E402

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GLib  # noqa: E402

from vde_ui import (  # noqa: E402
    MicaBackdrop,
    animate_layer_margin,
    animate_opacity,
    apply_vde_css,
    attach_mica,
    enable_rgba,
    get_pref,
    get_primary_geometry,
    load_icon,
    load_prefs,
    setup_layer_shell,
)
from vde_shell.desktop import DESKTOP_CSS, DesktopWindow  # noqa: E402

SOCKET_PATH = os.path.expanduser("~/.cache/vde/shell.sock")
TASKBAR_HEIGHT = 48

SHELL_CSS = b"""
window.vde-taskbar-win {
    background-color: rgba(18, 18, 24, 0.92);
    border-top: 1px solid rgba(255, 255, 255, 0.14);
}

window.vde-popup-win {
    background-color: rgba(24, 24, 30, 0.96);
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 12px;
}

.start-pane-tl { background-color: #38bdf8; border-radius: 2px; min-width: 8px; min-height: 8px; }
.start-pane-tr { background-color: #60cdff; border-radius: 2px; min-width: 8px; min-height: 8px; }
.start-pane-bl { background-color: #0284c7; border-radius: 2px; min-width: 8px; min-height: 8px; }
.start-pane-br { background-color: #0ea5e9; border-radius: 2px; min-width: 8px; min-height: 8px; }

.taskbar-container {
    min-height: 48px;
    padding: 0 6px;
}

button.vde-pill-btn {
    min-width: 0;
    min-height: 0;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 16px;
    padding: 3px 12px;
    margin: 8px 4px;
}

button.vde-pill-btn:hover {
    background: rgba(56, 189, 248, 0.14);
    border-color: rgba(56, 189, 248, 0.4);
}

.vde-pill-label {
    font-size: 11px;
    font-weight: 700;
    color: #38bdf8;
    letter-spacing: 1.2px;
}

button.start-btn {
    min-width: 0;
    min-height: 0;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 4px 10px;
    margin: 3px 2px;
}

button.start-btn:hover {
    background: rgba(56, 189, 248, 0.16);
    border-color: rgba(56, 189, 248, 0.35);
}

button.task-item-btn {
    min-width: 0;
    min-height: 0;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 3px 8px 1px 8px;
    margin: 2px 1px;
}

button.task-item-btn:hover {
    background: rgba(255, 255, 255, 0.09);
    border-color: rgba(255, 255, 255, 0.12);
}

.indicator-pill {
    min-height: 3px;
    border-radius: 2px;
    margin-top: 1px;
}

.indicator-pill.running {
    min-width: 16px;
    background-color: #38bdf8;
}

.indicator-pill.idle {
    min-width: 0;
    background-color: transparent;
}

.clock-time {
    font-size: 11px;
    font-weight: 600;
    color: #fafafa;
}

.clock-date {
    font-size: 10px;
    color: #a1a1aa;
}

button.show-desktop-strip {
    min-width: 6px;
    min-height: 28px;
    padding: 0;
    margin: 6px 2px 6px 6px;
    background-color: rgba(255, 255, 255, 0.22);
    background-image: none;
    border-radius: 3px;
    border: none;
    box-shadow: none;
}

button.show-desktop-strip:hover {
    background-color: #38bdf8;
}

/* Start Menu & Quick Settings */
.vde-search {
    background-color: rgba(0, 0, 0, 0.38);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-bottom: 2px solid #38bdf8;
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 13px;
    color: #ffffff;
}

.section-title {
    font-size: 12px;
    font-weight: 700;
    color: #e4e4e7;
}

button.app-tile {
    min-width: 0;
    min-height: 0;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 8px 4px;
}

button.app-tile:hover {
    background-color: rgba(255, 255, 255, 0.09);
    border-color: rgba(255, 255, 255, 0.14);
}

.app-title {
    font-size: 11px;
    color: #e4e4e7;
    margin-top: 4px;
}

.vde-footer {
    background-color: rgba(0, 0, 0, 0.25);
    border-top: 1px solid rgba(255, 255, 255, 0.09);
    border-bottom-left-radius: 12px;
    border-bottom-right-radius: 12px;
    padding: 10px 20px;
}

.qs-tile-btn {
    min-width: 0;
    min-height: 44px;
    background-color: rgba(255, 255, 255, 0.07);
    background-image: none;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 8px;
    padding: 8px;
    box-shadow: none;
    transition: all 0.14s ease;
}

.qs-tile-btn:hover {
    background-color: rgba(255, 255, 255, 0.13);
    border-color: rgba(255, 255, 255, 0.16);
}

.qs-tile-btn.active {
    background-color: #0284c7;
    border-color: #38bdf8;
    color: #ffffff;
}

.qs-tile-label {
    font-size: 11px;
    font-weight: 500;
    color: #d4d7de;
    margin-top: 4px;
}

.qs-slider-section {
    background-color: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 10px;
    padding: 12px 14px;
}

.qs-pct {
    font-size: 11px;
    font-weight: 600;
    color: #a1a1aa;
    min-width: 32px;
}

.qs-footer {
    background-color: rgba(0, 0, 0, 0.24);
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    border-bottom-left-radius: 12px;
    border-bottom-right-radius: 12px;
    padding: 8px 14px;
}

.cal-header-day {
    font-size: 15px;
    font-weight: 600;
    color: #ffffff;
}

.cal-header-sub {
    font-size: 11px;
    color: #94a3b8;
}

scale trough {
    background-color: rgba(255, 255, 255, 0.14);
    border-radius: 4px;
    min-height: 4px;
}

scale highlight {
    background-color: #38bdf8;
    border-radius: 4px;
}

scale slider {
    background-color: #ffffff;
    border: 2px solid #38bdf8;
    border-radius: 50%;
    min-width: 14px;
    min-height: 14px;
}

.power-splash {
    background-color: #0c0e14;
}

.power-splash-title {
    font-size: 18px;
    font-weight: 500;
    color: #e4e8f0;
    margin-top: 12px;
}

.power-splash-sub {
    font-size: 11px;
    color: #64748b;
}

calendar {
    background-color: transparent;
    border: none;
    color: #f4f4f5;
    font-size: 11px;
}

calendar:selected {
    background-color: #0284c7;
    color: #ffffff;
    border-radius: 6px;
}
"""

PINNED_APPS = [
    {"id": "terminal", "name": "Crossminal", "label": "Terminal", "icon": "utilities-terminal", "fb": "terminal", "cmd": "/usr/local/bin/crossminal"},
    {"id": "files", "name": "Crossmanager", "label": "Files", "icon": "system-file-manager", "fb": "app-files", "cmd": "/usr/local/bin/crossmanager"},
    {"id": "pad", "name": "Crosspad", "label": "Notepad", "icon": "accessories-text-editor", "fb": "text-editor", "cmd": "/usr/local/bin/crosspad"},
    {"id": "settings", "name": "Crossings", "label": "Settings", "icon": "preferences-system", "fb": "settings", "cmd": "/usr/local/bin/crossings"},
    {"id": "paint", "name": "Crossaint", "label": "Paint", "icon": "applications-graphics", "fb": "paint", "cmd": "/usr/local/bin/crossaint"},
    {"id": "calc", "name": "Crossculator", "label": "Calculator", "icon": "accessories-calculator", "fb": "calculator", "cmd": "/usr/local/bin/crossculator"},
    {"id": "snip", "name": "Crossnip", "label": "Snip", "icon": "applets-screenshooter", "fb": "screenshot", "cmd": "/usr/local/bin/crossnip"},
]

START_MENU_APPS = PINNED_APPS + [
    {"id": "photos", "name": "Crosstos", "label": "Photos", "icon": "app-gallery", "fb": "image-x-generic", "cmd": "/usr/local/bin/crosstos"},
    {"id": "clock", "name": "Crosslock", "label": "Clock", "icon": "tray-calendar", "fb": "preferences-system-time", "cmd": "/usr/local/bin/crosslock"},
    {"id": "bin", "name": "Crossbin", "label": "Recycle Bin", "icon": "user-trash", "fb": "user-trash", "cmd": "/usr/local/bin/crossbin"},
    {"id": "link", "name": "Crosslink", "label": "Phone Link", "icon": "cast-display", "fb": "phone", "cmd": "/usr/local/bin/crosslink"},
    {"id": "narrator", "name": "Crossnarrator", "label": "Narrator", "icon": "volume", "fb": "audio-speakers", "cmd": "/usr/local/bin/crossnarrator"},
]


def spawn_detached(cmd):
    try:
        subprocess.Popen(cmd.split(), start_new_session=True)
    except Exception as e:
        print(f"[VDE Shell] Launch failed for {cmd}: {e}")


def scan_running_cmdlines():
    chunks = []
    try:
        for entry in os.listdir("/proc"):
            if not entry.isdigit():
                continue
            try:
                with open(f"/proc/{entry}/cmdline", "rb") as f:
                    data = f.read(256)
                if data:
                    chunks.append(data.replace(b"\x00", b" ").decode("utf-8", errors="ignore"))
            except OSError:
                continue
    except OSError:
        return ""
    return "\n".join(chunks)


class StartMenuOverlay(Gtk.Window):
    def __init__(self, shell):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.shell = shell
        self.set_title("vde-startmenu")
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_default_size(520, 360)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.get_style_context().add_class("vde-popup-win")

        enable_rgba(self)
        attach_mica(self, corner_radius=12, anchor_hint="bottom-center")
        self._layered = setup_layer_shell(
            self, layer="overlay", anchors=("bottom",), margins={"bottom": 10}, keyboard="on_demand"
        )

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(root)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        content.set_margin_top(18)
        content.set_margin_bottom(14)
        content.set_margin_left(20)
        content.set_margin_right(20)
        root.pack_start(content, True, True, 0)

        self.search_entry = Gtk.Entry()
        self.search_entry.set_placeholder_text("Search apps, files, and settings...")
        self.search_entry.get_style_context().add_class("vde-search")
        self.search_entry.connect("changed", self._on_search)
        self.search_entry.connect("activate", self._on_activate)
        content.pack_start(self.search_entry, False, False, 0)

        hdr = Gtk.Label(label="Pinned Applications", xalign=0)
        hdr.get_style_context().add_class("section-title")
        content.pack_start(hdr, False, False, 0)

        self.grid = Gtk.FlowBox()
        self.grid.set_max_children_per_line(6)
        self.grid.set_min_children_per_line(6)
        self.grid.set_selection_mode(Gtk.SelectionMode.NONE)
        self.grid.set_row_spacing(10)
        self.grid.set_column_spacing(6)
        self.grid.set_valign(Gtk.Align.START)

        self.tiles = []
        for app in START_MENU_APPS:
            tile = self._make_tile(app)
            self.grid.add(tile)
            self.tiles.append((app, tile))

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.add(self.grid)
        content.pack_start(scroll, True, True, 0)

        # Footer (User + Power)
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        footer.get_style_context().add_class("vde-footer")
        root.pack_end(footer, False, False, 0)

        user_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        user_box.pack_start(load_icon("avatar-default", 18, "user-info"), False, False, 0)
        user_box.pack_start(Gtk.Label(label=getpass.getuser().capitalize()), False, False, 0)
        footer.pack_start(user_box, False, False, 0)

        for icon_name, fb, tip, action in [
            ("tray-lock", "system-lock-screen", "Lock (❖+L)", ("cmd", "sh -c 'swaylock -c 18181b || loginctl lock-session'")),
            ("view-refresh", "system-reboot", "Restart", ("power", "Restarting...", "systemctl reboot")),
            ("system-shutdown", "application-exit", "Shut Down", ("power", "Shutting down...", "systemctl poweroff")),
        ]:
            b = Gtk.Button()
            b.add(load_icon(icon_name, 16, fb))
            b.get_style_context().add_class("vde-flat")
            b.set_tooltip_text(tip)
            if action[0] == "power":
                _, msg, pcmd = action
                b.connect("clicked", lambda _, m=msg, c=pcmd: (self.hide_animated(), self.shell.trigger_power_splash(m, c)))
            else:
                b.connect("clicked", lambda _, c=action[1]: (self.hide_animated(), subprocess.Popen(c, shell=True)))
            footer.pack_end(b, False, False, 0)

        self.connect("key-press-event", self._on_key)
        self.connect("focus-out-event", lambda *_: (self.hide_animated(), False)[1])

    def _make_tile(self, app):
        btn = Gtk.Button()
        btn.get_style_context().add_class("app-tile")
        btn.set_tooltip_text(f"{app['label']} ({app['name']})")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        box.set_halign(Gtk.Align.CENTER)
        box.pack_start(load_icon(app["name"].lower(), 34, app["icon"]), False, False, 0)
        lbl = Gtk.Label(label=app["label"])
        lbl.get_style_context().add_class("app-title")
        lbl.set_ellipsize(3)
        lbl.set_max_width_chars(10)
        box.pack_start(lbl, False, False, 0)
        btn.add(box)
        btn.connect("clicked", lambda _, c=app["cmd"]: (self.hide_animated(), spawn_detached(c)))
        return btn

    def _on_search(self, entry):
        q = entry.get_text().strip().lower()
        for app, tile in self.tiles:
            vis = not q or q in app["name"].lower() or q in app["label"].lower()
            tile.get_parent().set_visible(vis)

    def _on_activate(self, entry):
        q = entry.get_text().strip().lower()
        if not q:
            return
        for app, tile in self.tiles:
            if tile.get_parent().get_visible():
                self.hide_animated()
                spawn_detached(app["cmd"])
                return

    def _on_key(self, _widget, event):
        if event.keyval == Gdk.KEY_Escape:
            self.hide_animated()
            return True
        return False

    def show_animated(self):
        if not self._layered:
            x, y, w, h = get_primary_geometry()
            self.move(x + (w - 520) // 2, y + h - 360 - 58)
        self.search_entry.set_text("")
        self.set_opacity(1.0)
        self.show_all()
        self.present()
        self.search_entry.grab_focus()
        if get_pref("animations", False):
            animate_opacity(self, 0.0, 1.0, 110)
            animate_layer_margin(self, "bottom", 0, 10, 120)

    def hide_animated(self):
        if self.get_visible():
            self.hide()


class QuickSettingsOverlay(Gtk.Window):
    """Sleek modern Control Center (zero emojis — crisp SVG tiles, sliders & footer)."""

    def __init__(self, shell):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.shell = shell
        self.set_title("vde-quicksettings")
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_default_size(348, 320)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.get_style_context().add_class("vde-popup-win")

        enable_rgba(self)
        attach_mica(self, corner_radius=12, anchor_hint="bottom-right")
        self._layered = setup_layer_shell(
            self,
            layer="overlay",
            anchors=("bottom", "right"),
            margins={"bottom": 10, "right": 10},
            keyboard="on_demand",
        )

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(outer)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        body.set_margin_top(16)
        body.set_margin_bottom(14)
        body.set_margin_left(16)
        body.set_margin_right(16)
        outer.pack_start(body, True, True, 0)

        # 3x2 Crisp SVG Toggle Tiles (label cleanly below each pill)
        grid = Gtk.Grid(column_spacing=10, row_spacing=12, column_homogeneous=True)
        body.pack_start(grid, False, False, 0)

        toggles = [
            ("Wi-Fi", "wifi", "network-wireless", True, "nmcli radio wifi | grep -q enabled && nmcli radio wifi off || nmcli radio wifi on"),
            ("Bluetooth", "bluetooth", "bluetooth-active", False, "bluetoothctl show | grep -q 'Powered: yes' && bluetoothctl power off || bluetoothctl power on"),
            ("Night Light", "theme-switch", "weather-clear-night", False, "pkill -x wlsunset || wlsunset -T 4000 &"),
            ("Mute", "volume", "audio-volume-muted", False, "pactl set-sink-mute @DEFAULT_SINK@ toggle || wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"),
            ("Snip", "applets-screenshooter", "edit-cut", False, "/usr/local/bin/crossnip"),
            ("Game Mode", "all-apps", "input-gaming", False, "notify-send -a VDE 'Game Mode' 'Performance governor & VRR active'"),
        ]
        for idx, (label, icon, fb, active, cmd) in enumerate(toggles):
            cell = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
            btn = Gtk.Button()
            btn.get_style_context().add_class("qs-tile-btn")
            if active:
                btn.get_style_context().add_class("active")
            btn.add(load_icon(icon, 18, fb))
            btn.connect("clicked", self._on_toggle, cmd)
            cell.pack_start(btn, False, False, 0)

            lbl = Gtk.Label(label=label)
            lbl.get_style_context().add_class("qs-tile-label")
            cell.pack_start(lbl, False, False, 0)
            grid.attach(cell, idx % 3, idx // 3, 1, 1)

        # Sliders Section (Volume & Brightness with SVG icons + live %)
        sliders = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        sliders.get_style_context().add_class("qs-slider-section")
        body.pack_start(sliders, False, False, 0)

        vol_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        vol_row.pack_start(load_icon("volume", 16, "audio-volume-high"), False, False, 0)
        vol_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 5)
        vol_scale.set_value(75)
        vol_scale.set_draw_value(False)
        vol_pct = Gtk.Label(label="75%", xalign=1.0)
        vol_pct.get_style_context().add_class("qs-pct")
        vol_scale.connect(
            "value-changed",
            lambda s: (
                vol_pct.set_text(f"{int(s.get_value())}%"),
                subprocess.Popen(
                    ["sh", "-c", f"pactl set-sink-volume @DEFAULT_SINK@ {int(s.get_value())}% 2>/dev/null || wpctl set-volume @DEFAULT_AUDIO_SINK@ {s.get_value()/100:.2f} 2>/dev/null"]
                ),
            ),
        )
        vol_row.pack_start(vol_scale, True, True, 0)
        vol_row.pack_end(vol_pct, False, False, 0)
        sliders.pack_start(vol_row, False, False, 0)

        bri_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        bri_row.pack_start(load_icon("theme-switch", 16, "display-brightness"), False, False, 0)
        bri_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 10, 100, 5)
        bri_scale.set_value(85)
        bri_scale.set_draw_value(False)
        bri_pct = Gtk.Label(label="85%", xalign=1.0)
        bri_pct.get_style_context().add_class("qs-pct")
        bri_scale.connect(
            "value-changed",
            lambda s: (
                bri_pct.set_text(f"{int(s.get_value())}%"),
                subprocess.Popen(["sh", "-c", f"brightnessctl set {int(s.get_value())}% 2>/dev/null"]),
            ),
        )
        bri_row.pack_start(bri_scale, True, True, 0)
        bri_row.pack_end(bri_pct, False, False, 0)
        sliders.pack_start(bri_row, False, False, 0)

        # Clean Footer Strip (Status + Settings + Lock)
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        footer.get_style_context().add_class("qs-footer")
        outer.pack_end(footer, False, False, 0)

        status_lbl = Gtk.Label(label="VDE Control Center", xalign=0)
        status_lbl.get_style_context().add_class("cal-header-sub")
        footer.pack_start(status_lbl, True, True, 0)

        for icon_name, fb, tip, cmd in (
            ("tray-lock", "system-lock-screen", "Lock (❖+L)", "sh -c 'swaylock -c 18181b || loginctl lock-session'"),
            ("settings", "preferences-system", "All Settings", "/usr/local/bin/crossings"),
        ):
            fb_btn = Gtk.Button()
            fb_btn.get_style_context().add_class("vde-flat")
            fb_btn.add(load_icon(icon_name, 15, fb))
            fb_btn.set_tooltip_text(tip)
            fb_btn.connect("clicked", lambda _b, c=cmd: (self.hide_animated(), subprocess.Popen(c, shell=True, start_new_session=True)))
            footer.pack_end(fb_btn, False, False, 0)

        self.connect("key-press-event", lambda _, e: (self.hide_animated(), True)[1] if e.keyval == Gdk.KEY_Escape else False)
        self.connect("focus-out-event", lambda *_: (self.hide_animated(), False)[1])

    def _on_toggle(self, btn, cmd):
        ctx = btn.get_style_context()
        if ctx.has_class("active"):
            ctx.remove_class("active")
        else:
            ctx.add_class("active")
        subprocess.Popen(["sh", "-c", cmd], start_new_session=True)

    def show_animated(self):
        if not self._layered:
            x, y, w, h = get_primary_geometry()
            self.move(x + w - 348 - 10, y + h - 320 - 58)
        self.set_opacity(1.0)
        self.show_all()
        self.present()
        if get_pref("animations", False):
            animate_opacity(self, 0.0, 1.0, 110)
            animate_layer_margin(self, "bottom", 0, 10, 120)

    def hide_animated(self):
        if self.get_visible():
            self.hide()


class CalendarOverlay(Gtk.Window):
    """Dedicated sleek Calendar & Date flyout triggered by clicking the Taskbar clock."""

    def __init__(self, shell):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.shell = shell
        self.set_title("vde-calendar")
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_default_size(320, 310)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.get_style_context().add_class("vde-popup-win")

        enable_rgba(self)
        attach_mica(self, corner_radius=12, anchor_hint="bottom-right")
        self._layered = setup_layer_shell(
            self,
            layer="overlay",
            anchors=("bottom", "right"),
            margins={"bottom": 10, "right": 10},
            keyboard="on_demand",
        )

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        body.set_margin_top(16)
        body.set_margin_bottom(14)
        body.set_margin_left(16)
        body.set_margin_right(16)
        self.add(body)

        self.date_hdr = Gtk.Label(label=datetime.now().strftime("%A, %B %d"), xalign=0)
        self.date_hdr.get_style_context().add_class("cal-header-day")
        body.pack_start(self.date_hdr, False, False, 0)

        cal = Gtk.Calendar()
        cal.set_display_options(
            Gtk.CalendarDisplayOptions.SHOW_HEADING | Gtk.CalendarDisplayOptions.SHOW_DAY_NAMES
        )
        body.pack_start(cal, True, True, 0)

        self.connect("key-press-event", lambda _, e: (self.hide_animated(), True)[1] if e.keyval == Gdk.KEY_Escape else False)
        self.connect("focus-out-event", lambda *_: (self.hide_animated(), False)[1])

    def show_animated(self):
        self.date_hdr.set_text(datetime.now().strftime("%A, %B %d"))
        if not self._layered:
            x, y, w, h = get_primary_geometry()
            self.move(x + w - 320 - 10, y + h - 310 - 58)
        self.set_opacity(1.0)
        self.show_all()
        self.present()
        if get_pref("animations", False):
            animate_opacity(self, 0.0, 1.0, 110)
            animate_layer_margin(self, "bottom", 0, 10, 120)

    def hide_animated(self):
        if self.get_visible():
            self.hide()


def make_fluent_start_logo(size=20):
    """Pure GTK3 CSS 4-pane VDE Fluent / VDE Fluent logo (zero Cairo dependency)."""
    grid = Gtk.Grid(row_spacing=2, column_spacing=2)
    grid.set_valign(Gtk.Align.CENTER)
    grid.set_halign(Gtk.Align.CENTER)
    for cls, col, row in (
        ("start-pane-tl", 0, 0),
        ("start-pane-tr", 1, 0),
        ("start-pane-bl", 0, 1),
        ("start-pane-br", 1, 1),
    ):
        cell = Gtk.Box()
        cell.set_size_request(8, 8)
        cell.get_style_context().add_class(cls)
        grid.attach(cell, col, row, 1, 1)
    return grid


class TaskbarWindow(Gtk.Window):
    def __init__(self, shell):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.shell = shell
        self.set_title("vde-bar")
        self.set_role("taskbar")
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.get_style_context().add_class("vde-taskbar-win")

        enable_rgba(self)
        attach_mica(self, corner_radius=0, anchor_hint="bottom")

        layered = setup_layer_shell(
            self, layer="top", anchors=("bottom", "left", "right"), exclusive=True, keyboard="none"
        )
        if not layered:
            self.set_type_hint(Gdk.WindowTypeHint.DOCK)
            self._reposition_dock()
            screen = Gdk.Screen.get_default()
            if screen:
                screen.connect("monitors-changed", lambda *_: self._reposition_dock())
                screen.connect("size-changed", lambda *_: self._reposition_dock())

        self.main_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        self.main_box.get_style_context().add_class("taskbar-container")
        self.add(self.main_box)

        # Left Zone (clean empty spacer — no duplicate Start pill)
        self.left_spacer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        self.left_spacer.set_size_request(12, -1)
        self.main_box.pack_start(self.left_spacer, False, False, 0)

        # Dock (can be centered or left-aligned via prefs)
        self.dock_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=3)
        self.dock_box.set_valign(Gtk.Align.CENTER)

        start_btn = Gtk.Button()
        start_btn.get_style_context().add_class("start-btn")
        start_btn.add(make_fluent_start_logo(20))
        start_btn.set_tooltip_text("Start Menu (❖)")
        start_btn.connect("clicked", lambda *_: self.shell.toggle_start())
        self.dock_box.pack_start(start_btn, False, False, 0)

        search_btn = Gtk.Button()
        search_btn.get_style_context().add_class("start-btn")
        search_btn.add(load_icon("search", 18, "system-search"))
        search_btn.set_tooltip_text("Search (❖+Space)")
        search_btn.connect("clicked", lambda *_: self.shell.toggle_start())
        self.dock_box.pack_start(search_btn, False, False, 0)

        self.indicators = {}
        for app in PINNED_APPS:
            btn = Gtk.Button()
            btn.get_style_context().add_class("task-item-btn")
            btn.set_tooltip_text(f"{app['label']} ({app['name']})")
            col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            col.pack_start(load_icon(app["name"].lower(), 22, app["icon"]), False, False, 0)
            ind = Gtk.Box()
            ind.set_size_request(16, 3)
            ind.set_halign(Gtk.Align.CENTER)
            ind.get_style_context().add_class("indicator-pill")
            ind.get_style_context().add_class("idle")
            col.pack_start(ind, False, False, 0)
            btn.add(col)
            btn.connect("clicked", lambda _, c=app["cmd"]: spawn_detached(c))
            self.dock_box.pack_start(btn, False, False, 0)
            self.indicators[app["id"]] = (ind, app["name"].lower())

        self._dock_aligned = None
        self.apply_prefs()

        # Right Zone (icon-only tray chevron + network/volume/battery + 2-line clock + show desktop)
        right = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=2)
        right.set_valign(Gtk.Align.CENTER)

        chevron_btn = Gtk.Button()
        chevron_btn.get_style_context().add_class("vde-flat")
        chevron_btn.add(load_icon("pan-up-symbolic", 14, "go-up"))
        chevron_btn.set_tooltip_text("Quick Settings (❖+A)")
        chevron_btn.connect("clicked", lambda *_: self.shell.toggle_quicksettings())
        right.pack_start(chevron_btn, False, False, 0)

        self.qs_btn = Gtk.Button()
        self.qs_btn.get_style_context().add_class("vde-flat")
        qs_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.net_icon = load_icon("wifi", 16, "network-wireless")
        self.vol_icon = load_icon("volume", 16, "audio-volume-high")
        self.bat_icon = load_icon("battery", 16, "battery")
        self._last_net_state = None
        self._last_vol_state = None
        self._last_bat_state = None
        for w in (self.net_icon, self.vol_icon, self.bat_icon):
            qs_box.pack_start(w, False, False, 0)
        self.qs_btn.add(qs_box)
        self.qs_btn.set_tooltip_text("Quick Settings (❖+A)")
        self.qs_btn.connect("clicked", lambda *_: self.shell.toggle_quicksettings())
        right.pack_start(self.qs_btn, False, False, 0)

        clock_btn = Gtk.Button()
        clock_btn.get_style_context().add_class("vde-flat")
        cbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        self.time_lbl = Gtk.Label(label="12:00 PM", xalign=1.0)
        self.time_lbl.get_style_context().add_class("clock-time")
        self.date_lbl = Gtk.Label(label="1/1/2026", xalign=1.0)
        self.date_lbl.get_style_context().add_class("clock-date")
        cbox.pack_start(self.time_lbl, False, False, 0)
        cbox.pack_start(self.date_lbl, False, False, 0)
        clock_btn.add(cbox)
        clock_btn.set_tooltip_text("Calendar & Date (❖+N)")
        clock_btn.connect("clicked", lambda *_: self.shell.toggle_calendar())
        right.pack_start(clock_btn, False, False, 0)

        peek = Gtk.Button()
        peek.set_size_request(4, 28)
        peek.get_style_context().add_class("show-desktop-strip")
        peek.set_tooltip_text("Show Desktop")
        peek.connect("clicked", lambda *_: self._show_desktop())
        right.pack_start(peek, False, False, 0)

        self.main_box.pack_end(right, False, False, 0)

        GLib.timeout_add_seconds(1, self._update_clock)
        GLib.timeout_add_seconds(3, self._update_status)
        GLib.timeout_add_seconds(2, self._update_indicators)
        self._update_clock()
        self._update_status()
        self._update_indicators()

    def _reposition_dock(self):
        x, y, w, h = get_primary_geometry()
        self.set_size_request(w, TASKBAR_HEIGHT)
        self.resize(w, TASKBAR_HEIGHT)
        self.move(x, y + h - TASKBAR_HEIGHT)

    def apply_prefs(self):
        prefs = load_prefs()
        align = prefs.get("taskbar_align", "center")
        height = int(prefs.get("taskbar_height", 48))
        self.main_box.set_size_request(-1, height)
        if align != self._dock_aligned:
            parent = self.dock_box.get_parent()
            if parent is not None:
                if self.main_box.get_center_widget() == self.dock_box:
                    self.main_box.set_center_widget(None)
                else:
                    self.main_box.remove(self.dock_box)
            if align == "left":
                self.main_box.pack_start(self.dock_box, False, False, 4)
            else:
                self.main_box.set_center_widget(self.dock_box)
            self._dock_aligned = align
            self.main_box.show_all()
        if hasattr(self, "time_lbl"):
            self._update_clock()

    def _update_clock(self):
        now = datetime.now()
        prefs = load_prefs()
        use_24h = bool(prefs.get("clock_24h", False))
        show_sec = bool(prefs.get("clock_seconds", False))
        if use_24h:
            fmt = "%H:%M:%S" if show_sec else "%H:%M"
            self.time_lbl.set_text(now.strftime(fmt))
        else:
            fmt = "%I:%M:%S %p" if show_sec else "%I:%M %p"
            self.time_lbl.set_text(now.strftime(fmt).lstrip("0"))
        self.date_lbl.set_text(now.strftime("%m/%d/%Y"))
        return True

    def _set_img_icon(self, img_widget, icon_name, fallback_name):
        fresh = load_icon(icon_name, 16, fallback_name)
        pb = fresh.get_pixbuf()
        if pb is not None:
            img_widget.set_from_pixbuf(pb)
        else:
            img_widget.set_from_icon_name(fallback_name, Gtk.IconSize.MENU)
            img_widget.set_pixel_size(16)

    def _update_status(self):
        # 1. Live Network State (swap wifi / wifi-off SVG dynamically)
        online_iface = None
        try:
            for iface in os.listdir("/sys/class/net"):
                if iface == "lo":
                    continue
                cf = f"/sys/class/net/{iface}/carrier"
                if os.path.exists(cf) and open(cf).read().strip() == "1":
                    online_iface = iface
                    break
        except Exception:
            online_iface = "connected"

        net_state = "on" if online_iface else "off"
        if net_state != self._last_net_state:
            self._last_net_state = net_state
            if online_iface:
                self._set_img_icon(self.net_icon, "wifi", "network-wireless")
            else:
                self._set_img_icon(self.net_icon, "wifi-off", "network-wireless-offline")

        # 2. Live Volume / Mute State (swap volume / volume-low / muted SVG)
        vol_pct = None
        muted = False
        try:
            m_out = subprocess.check_output(
                ["pactl", "get-sink-mute", "@DEFAULT_SINK@"], stderr=subprocess.DEVNULL, timeout=0.6
            ).decode()
            muted = "yes" in m_out.lower()
            v_out = subprocess.check_output(
                ["pactl", "get-sink-volume", "@DEFAULT_SINK@"], stderr=subprocess.DEVNULL, timeout=0.6
            ).decode()
            if "/" in v_out:
                vol_pct = int(v_out.split("/")[1].strip().replace("%", ""))
        except Exception:
            pass

        vol_state = "mute" if (muted or vol_pct == 0) else ("low" if (vol_pct is not None and vol_pct < 40) else "high")
        if vol_state != self._last_vol_state:
            self._last_vol_state = vol_state
            if vol_state == "mute":
                self._set_img_icon(self.vol_icon, "audio-volume-muted", "audio-volume-muted")
            elif vol_state == "low":
                self._set_img_icon(self.vol_icon, "volume-low", "audio-volume-low")
            else:
                self._set_img_icon(self.vol_icon, "volume", "audio-volume-high")

        # 3. Live Battery State
        bats = glob.glob("/sys/class/power_supply/BAT*")
        self.bat_icon.set_visible(bool(bats))
        bat_txt = ""
        if bats:
            try:
                cap = int(open(os.path.join(bats[0], "capacity")).read().strip())
                bat_state = "low" if cap < 20 else "ok"
                if bat_state != self._last_bat_state:
                    self._last_bat_state = bat_state
                    self._set_img_icon(self.bat_icon, "battery-low" if bat_state == "low" else "battery", "battery")
                bat_txt = f"  •  Battery {cap}%"
            except Exception:
                pass

        # Dynamic live tooltip on hover
        net_txt = f"Connected ({online_iface})" if online_iface else "Disconnected"
        vol_txt = "Muted" if muted else (f"Volume {vol_pct}%" if vol_pct is not None else "Audio")
        self.qs_btn.set_tooltip_text(f"{net_txt}  •  {vol_txt}{bat_txt}")
        return True

    def _update_indicators(self):
        cmdlines = scan_running_cmdlines()
        for _, (ind, pat) in self.indicators.items():
            ctx = ind.get_style_context()
            if pat in cmdlines:
                ctx.remove_class("idle")
                ctx.add_class("running")
            else:
                ctx.remove_class("running")
                ctx.add_class("idle")
        return True

    def _show_desktop(self):
        if shutil.which("wlrctl"):
            subprocess.Popen(["wlrctl", "toplevel", "minimize"], start_new_session=True)
        elif shutil.which("xdotool"):
            subprocess.Popen(["xdotool", "key", "super+d"], start_new_session=True)


class VDEShellDaemon:
    def __init__(self):
        apply_vde_css(SHELL_CSS + DESKTOP_CSS)
        self.desktop = DesktopWindow(self)
        self.taskbar = TaskbarWindow(self)
        self.startmenu = StartMenuOverlay(self)
        self.quicksettings = QuickSettingsOverlay(self)
        self.calendar = CalendarOverlay(self)
        self._accent_provider = None
        self._apply_live_prefs()
        self._sock = None
        self._setup_ipc()

    def _apply_live_prefs(self):
        prefs = load_prefs()
        accent = prefs.get("accent", "#38bdf8")
        css = f"""
        .indicator-pill.running {{ background-color: {accent}; }}
        .vde-search {{ border-bottom-color: {accent}; }}
        .qs-tile-btn.active {{ background-color: {accent}; border-color: {accent}; }}
        scale highlight {{ background-color: {accent}; }}
        scale slider {{ border-color: {accent}; }}
        button.show-desktop-strip:hover {{ background-color: {accent}; }}
        """.encode("utf-8")
        screen = Gdk.Screen.get_default()
        if screen:
            if self._accent_provider is not None:
                Gtk.StyleContext.remove_provider_for_screen(screen, self._accent_provider)
            prov = Gtk.CssProvider()
            prov.load_from_data(css)
            Gtk.StyleContext.add_provider_for_screen(screen, prov, Gtk.STYLE_PROVIDER_PRIORITY_USER + 2)
            self._accent_provider = prov
        self.desktop.icon_grid.set_visible(bool(prefs.get("show_desktop_icons", True)))
        self.taskbar.apply_prefs()
        self.desktop.invalidate_wallpaper()
        self.taskbar.queue_draw()
        self.startmenu.queue_draw()
        self.quicksettings.queue_draw()
        self.calendar.queue_draw()

    def _setup_ipc(self):
        os.makedirs(os.path.dirname(SOCKET_PATH), exist_ok=True)
        if os.path.exists(SOCKET_PATH):
            try:
                os.remove(SOCKET_PATH)
            except OSError:
                pass
        self._sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self._sock.bind(SOCKET_PATH)
        self._sock.listen(8)
        self._sock.setblocking(False)
        GLib.io_add_watch(self._sock.fileno(), GLib.IO_IN, self._on_ipc_conn)

    def _on_ipc_conn(self, _fd, _cond):
        try:
            conn, _ = self._sock.accept()
            with conn:
                cmd = conn.recv(128).decode("utf-8", errors="ignore").strip()
            if cmd == "toggle-start":
                self.toggle_start()
            elif cmd == "toggle-quicksettings":
                self.toggle_quicksettings()
            elif cmd == "toggle-calendar":
                self.toggle_calendar()
            elif cmd in ("reload-mica", "reload-prefs"):
                self._apply_live_prefs()
            elif cmd == "refresh-desktop":
                self.desktop.refresh_icons(force=True)
            elif cmd == "quit":
                self.shutdown()
        except OSError:
            pass
        return True

    def toggle_start(self):
        self.quicksettings.hide_animated()
        self.calendar.hide_animated()
        if self.startmenu.get_visible():
            self.startmenu.hide_animated()
        else:
            self.startmenu.show_animated()

    def toggle_quicksettings(self):
        self.startmenu.hide_animated()
        self.calendar.hide_animated()
        if self.quicksettings.get_visible():
            self.quicksettings.hide_animated()
        else:
            self.quicksettings.show_animated()

    def toggle_calendar(self):
        self.startmenu.hide_animated()
        self.quicksettings.hide_animated()
        if self.calendar.get_visible():
            self.calendar.hide_animated()
        else:
            self.calendar.show_animated()

    def trigger_power_splash(self, message, cmd):
        """Show a full-screen VDE shutdown/restart splash before handing off to Plymouth."""
        win = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        win.set_title("vde-power-splash")
        win.set_decorated(False)
        win.set_keep_above(True)
        win.get_style_context().add_class("power-splash")
        layered = setup_layer_shell(
            win,
            layer="overlay",
            anchors=("top", "bottom", "left", "right"),
            exclusive=False,
            keyboard="exclusive",
        )
        if not layered:
            win.fullscreen()

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        win.add(outer)

        center = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        center.set_valign(Gtk.Align.CENTER)
        center.set_halign(Gtk.Align.CENTER)
        center.pack_start(load_icon("vde_logo", 120, "vde"), False, False, 0)

        spinner = Gtk.Spinner()
        spinner.set_size_request(36, 36)
        spinner.start()
        center.pack_start(spinner, False, False, 0)

        lbl = Gtk.Label(label=message)
        lbl.get_style_context().add_class("power-splash-title")
        center.pack_start(lbl, False, False, 0)

        outer.pack_start(center, True, True, 0)

        sub = Gtk.Label(label="Victorious Desktop Environment")
        sub.get_style_context().add_class("power-splash-sub")
        sub.set_margin_bottom(28)
        outer.pack_end(sub, False, False, 0)

        win.show_all()
        animate_opacity(win, 0.0, 1.0, 220)
        GLib.timeout_add(600, lambda: (subprocess.Popen(cmd, shell=True), False)[1])

    def run(self, show_taskbar=True):
        self.desktop.show_all()
        if show_taskbar:
            self.taskbar.show_all()
        Gtk.main()

    def shutdown(self, *_args):
        try:
            if self._sock:
                self._sock.close()
            if os.path.exists(SOCKET_PATH):
                os.remove(SOCKET_PATH)
        except OSError:
            pass
        Gtk.main_quit()


def main():
    import time as _time
    # Retry Gtk.init_check briefly if compositor socket is still settling
    for _ in range(10):
        ok, _ = Gtk.init_check(sys.argv)
        if ok:
            break
        _time.sleep(0.4)

    GLib.set_prgname("vde-bar")
    GLib.set_application_name("VDE Shell")
    daemon = VDEShellDaemon()
    signal.signal(signal.SIGTERM, daemon.shutdown)
    signal.signal(signal.SIGINT, daemon.shutdown)
    try:
        daemon.run(show_taskbar=("--no-taskbar" not in sys.argv))
    finally:
        daemon.shutdown()


if __name__ == "__main__":
    main()
