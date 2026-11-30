#!/usr/bin/env python3
"""
Crossings v3 — Maximal VDE System Settings Hub
Full Windows 11-depth OS settings for Linux:
  Home | Display | Sound & Audio | Power & Battery | Storage | Compositor & Glass
  Bluetooth & Devices | Mouse & Touchpad | Keyboard & Typing | Wi-Fi & Network
  Personalization | Taskbar & Desktop | Apps & Startup | Time & Language
  Accounts & Security | Updates & About
"""

import getpass
import grp
import os
import platform
import shutil
import socket
import subprocess
import sys

for _cand in (os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")), "/usr/share/vde"):
    if os.path.isdir(os.path.join(_cand, "vde_ui")) and _cand not in sys.path:
        sys.path.insert(0, _cand)

_APP_DIR = os.path.dirname(os.path.abspath(__file__))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

try:
    import gi
    gi.require_version("Gtk", "3.0")
    gi.require_version("Gdk", "3.0")
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import Gtk, Gdk, GdkPixbuf, GLib
    HAS_GTK = True
except Exception:
    HAS_GTK = False

try:
    from vde_ui import ASSETS_DIR, load_icon, get_material_mode, load_prefs, save_prefs
except Exception:
    ASSETS_DIR = "/usr/share/vde/assets"

    def load_icon(icon_name, pixel_size=18, fallback_name=None):
        img = Gtk.Image.new_from_icon_name(fallback_name or icon_name, Gtk.IconSize.MENU)
        img.set_pixel_size(pixel_size)
        return img

    def get_material_mode():
        return "mica"

    def load_prefs():
        return {}

    def save_prefs(u):
        return u

import sys_backend as sb


CSS = b"""
* {
    font-family: 'Segoe UI Variable Text', 'Segoe UI', 'Inter', 'Cantarell', sans-serif;
    color: #eceef2;
}

window.crossings-win {
    background-color: #16181e;
}

headerbar.crossings-hdr {
    background-color: #13151a;
    background-image: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    min-height: 36px;
    padding: 0 8px;
    box-shadow: none;
}

.hdr-search {
    background-color: #20232b;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 7px;
    padding: 3px 10px;
    min-width: 280px;
    min-height: 26px;
    font-size: 12px;
    color: #f4f4f5;
}

.hdr-search:focus {
    border-color: #38bdf8;
    background-color: #252933;
}

.nav-sidebar {
    background-color: #121419;
    border-right: 1px solid rgba(255, 255, 255, 0.06);
    padding: 8px 8px;
}

.nav-section {
    font-size: 10px;
    font-weight: 700;
    color: #64748b;
    padding: 10px 10px 3px 10px;
}

button.nav-item {
    min-width: 0;
    min-height: 30px;
    background: transparent;
    background-image: none;
    border: 1px solid transparent;
    border-radius: 7px;
    padding: 4px 10px;
    margin: 1px 0;
    box-shadow: none;
}

button.nav-item:hover {
    background-color: rgba(255, 255, 255, 0.06);
}

button.nav-item.active {
    background-color: #242832;
    border-color: rgba(255, 255, 255, 0.09);
}

.nav-label {
    font-size: 12.5px;
    font-weight: 500;
    color: #cbd5e1;
}

button.nav-item.active .nav-label {
    color: #ffffff;
    font-weight: 600;
}

.content-wrap {
    padding: 20px 32px 32px 32px;
}

.page-title {
    font-size: 22px;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 14px;
}

.group-label {
    font-size: 12px;
    font-weight: 600;
    color: #94a3b8;
    margin-top: 14px;
    margin-bottom: 6px;
}

.setting-row {
    background-color: #1e2129;
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 8px;
    padding: 11px 16px;
    margin-bottom: 6px;
}

.setting-row:hover {
    background-color: #232731;
    border-color: rgba(255, 255, 255, 0.11);
}

.row-title {
    font-size: 13px;
    font-weight: 500;
    color: #f1f5f9;
}

.row-sub {
    font-size: 11.5px;
    color: #94a3b8;
}

.bento-card {
    background-color: #1e2129;
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 10px;
    padding: 15px 17px;
}

.bento-title {
    font-size: 14px;
    font-weight: 600;
    color: #ffffff;
}

.bento-sub {
    font-size: 11.5px;
    color: #94a3b8;
}

.pill-btn {
    min-height: 28px;
    padding: 3px 12px;
    background-color: #292e3a;
    background-image: none;
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 6px;
    color: #f1f5f9;
    font-size: 12px;
    font-weight: 500;
    box-shadow: none;
}

.pill-btn:hover {
    background-color: #343b4a;
    border-color: rgba(56, 189, 248, 0.5);
}

.pill-btn.danger:hover {
    background-color: rgba(225, 29, 72, 0.25);
    border-color: #fb7185;
}

button.link-row {
    min-height: 36px;
    padding: 7px 10px;
    background: transparent;
    background-image: none;
    border: none;
    border-radius: 6px;
    box-shadow: none;
}

button.link-row:hover {
    background-color: rgba(255, 255, 255, 0.06);
}

button.wp-thumb-btn {
    min-width: 0;
    min-height: 0;
    padding: 2px;
    border-radius: 7px;
    background: transparent;
    background-image: none;
    border: 2px solid transparent;
    box-shadow: none;
}

button.wp-thumb-btn:hover {
    border-color: #38bdf8;
}

switch {
    background-color: #313642;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 14px;
    min-width: 40px;
    min-height: 20px;
}

switch:checked {
    background-color: #10b981;
    border-color: #34d399;
}

switch slider {
    background-color: #ffffff;
    border-radius: 50%;
    min-width: 14px;
    min-height: 14px;
    margin: 2px;
}

combobox button {
    min-height: 26px;
    padding: 2px 10px;
    background-color: #292e3a;
    background-image: none;
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 6px;
    font-size: 12px;
}

scale trough {
    background-color: #2f3440;
    border-radius: 4px;
    min-height: 5px;
}

scale highlight {
    background-color: #38bdf8;
    border-radius: 4px;
}

scale slider {
    background-color: #ffffff;
    border-radius: 50%;
    min-width: 14px;
    min-height: 14px;
}

progressbar trough {
    background-color: #2b303c;
    border-radius: 6px;
    min-height: 8px;
}

progressbar progress {
    background-color: #38bdf8;
    border-radius: 6px;
}

entry.vde-entry {
    background-color: #242833;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 12px;
    min-height: 26px;
}

headerbar button.titlebutton {
    min-height: 24px;
    min-width: 30px;
    padding: 0;
    background: transparent;
    background-image: none;
    border: none;
    border-radius: 5px;
    box-shadow: none;
}

headerbar button.titlebutton:hover {
    background-color: rgba(255, 255, 255, 0.10);
}

headerbar button.titlebutton.close:hover {
    background-color: #e11d48;
    color: #ffffff;
}
"""

WALLPAPERS = [
    ("Default VDE", os.path.join(ASSETS_DIR, "wallpapers", "default.png")),
    ("Mica Dark", os.path.join(ASSETS_DIR, "wallpapers", "vde_mica_dark.png")),
    ("Abstract Flow", os.path.join(ASSETS_DIR, "wallpapers", "vde_abstract_flow.png")),
    ("Aurora", os.path.join(ASSETS_DIR, "wallpapers", "vde_aurora_ribbon.png")),
    ("Nebula", os.path.join(ASSETS_DIR, "wallpapers", "vde_cosmic_nebula.png")),
    ("Crystal Waves", os.path.join(ASSETS_DIR, "wallpapers", "vde_crystal_waves.png")),
]

SEARCH_KEYWORDS = {
    "home": "home overview device wallpaper summary",
    "display": "display screen monitor resolution refresh rate scale rotation brightness night light warmth",
    "sound": "sound audio volume speaker output microphone input mute pipewire pulseaudio",
    "power": "power battery profile performance saver sleep suspend screen timeout lid",
    "storage": "storage disk drive space partition trash cache cleanup",
    "compositor": "compositor wayfire hyprland labwc blur acrylic glass corners radius animations vsync",
    "bluetooth": "bluetooth devices pair connect wireless audio",
    "mouse": "mouse touchpad pointer speed natural scroll tap click left handed cursor size",
    "keyboard": "keyboard layout typing repeat delay rate caps lock",
    "network": "network wifi internet ethernet ip dns airplane mode connect",
    "personalization": "personalization theme mica frosted solid accent color wallpaper font scale",
    "taskbar": "taskbar desktop icons alignment height autohide clock 24h seconds date",
    "apps": "apps installed default browser terminal editor startup autostart",
    "time": "time date clock timezone ntp region week celsius fahrenheit",
    "accounts": "accounts user hostname security firewall ufw ssh privacy telemetry",
    "about": "about updates system specs cpu ram gpu kernel version license",
}


def _load_thumb(path, w, h):
    if os.path.isfile(path):
        try:
            pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, w, h, False)
            return Gtk.Image.new_from_pixbuf(pb)
        except Exception:
            pass
    return load_icon("image-x-generic-symbolic", min(w, h))


def _make_row(title, subtitle, right_widget):
    row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
    row.get_style_context().add_class("setting-row")

    left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
    left.set_valign(Gtk.Align.CENTER)
    t = Gtk.Label(label=title, xalign=0)
    t.get_style_context().add_class("row-title")
    left.pack_start(t, False, False, 0)
    if subtitle:
        s = Gtk.Label(label=subtitle, xalign=0)
        s.get_style_context().add_class("row-sub")
        s.set_line_wrap(True)
        left.pack_start(s, False, False, 0)

    row.pack_start(left, True, True, 0)
    if right_widget is not None:
        right_widget.set_valign(Gtk.Align.CENTER)
        row.pack_end(right_widget, False, False, 0)
    return row


def _make_group_label(text):
    lbl = Gtk.Label(label=text, xalign=0)
    lbl.get_style_context().add_class("group-label")
    return lbl


def _make_page_container(title):
    scrolled = Gtk.ScrolledWindow()
    scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

    outer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
    col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
    col.get_style_context().add_class("content-wrap")
    col.set_size_request(640, -1)
    col.set_halign(Gtk.Align.FILL)
    col.set_hexpand(True)

    hdr = Gtk.Label(label=title, xalign=0)
    hdr.get_style_context().add_class("page-title")
    col.pack_start(hdr, False, False, 0)

    outer.pack_start(col, True, True, 0)
    scrolled.add(outer)
    return scrolled, col


def _make_combo(options, current_val, on_change):
    combo = Gtk.ComboBoxText()
    active_idx = 0
    for i, (cid, lbl) in enumerate(options):
        combo.append(str(cid), lbl)
        if str(cid) == str(current_val):
            active_idx = i
    combo.set_active(active_idx)
    combo.connect("changed", lambda c: on_change(c.get_active_id()))
    return combo


def _make_switch(initial, on_toggle):
    sw = Gtk.Switch()
    sw.set_active(bool(initial))
    sw.connect("state-set", lambda _w, st: (on_toggle(bool(st)), False)[1])
    return sw


class CrossingsApp(Gtk.Window):
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_title("Settings")
        self.set_default_size(1080, 700)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.get_style_context().add_class("crossings-win")
        self.connect("destroy", Gtk.main_quit)

        hb = Gtk.HeaderBar()
        hb.set_show_close_button(True)
        hb.set_decoration_layout(":minimize,maximize,close")
        hb.get_style_context().add_class("crossings-hdr")
        self.set_titlebar(hb)

        title_lbl = Gtk.Label(label="Crossings Settings")
        title_lbl.set_margin_start(6)
        hb.pack_start(title_lbl)

        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Search all settings (blur, wifi, mouse, timezone...)")
        self.search_entry.get_style_context().add_class("hdr-search")
        self.search_entry.connect("search-changed", self._on_search)
        hb.set_custom_title(self.search_entry)

        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        self.add(root)

        self.nav_buttons = {}
        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.stack.set_transition_duration(90)

        root.pack_start(self._build_sidebar(), False, False, 0)
        root.pack_start(self.stack, True, True, 0)

        self._build_home_page()
        self._build_display_page()
        self._build_sound_page()
        self._build_power_page()
        self._build_storage_page()
        self._build_compositor_page()
        self._build_bluetooth_page()
        self._build_mouse_page()
        self._build_keyboard_page()
        self._build_network_page()
        self._build_personalization_page()
        self._build_taskbar_page()
        self._build_apps_page()
        self._build_time_page()
        self._build_accounts_page()
        self._build_about_page()

        self._select_page("home")

    # ------------------------------------------------------------------
    # Sidebar Navigation (16 pages, 100% guaranteed symbolic icons)
    # ------------------------------------------------------------------
    def _build_sidebar(self):
        wrap = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        wrap.set_size_request(234, -1)
        wrap.get_style_context().add_class("nav-sidebar")

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        nav_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        scroll.add(nav_list)

        sections = [
            (None, [("home", "Home", "go-home-symbolic")]),
            ("SYSTEM", [
                ("display", "Display", "video-display-symbolic"),
                ("sound", "Sound & Audio", "audio-volume-high-symbolic"),
                ("power", "Power & Battery", "battery-good-symbolic"),
                ("storage", "Storage", "drive-harddisk-symbolic"),
                ("compositor", "Compositor & Glass", "preferences-system-symbolic"),
            ]),
            ("DEVICES & INPUT", [
                ("bluetooth", "Bluetooth & Devices", "bluetooth-active-symbolic"),
                ("mouse", "Mouse & Touchpad", "input-mouse-symbolic"),
                ("keyboard", "Keyboard & Typing", "input-keyboard-symbolic"),
            ]),
            ("NETWORK", [
                ("network", "Wi-Fi & Network", "network-wireless-symbolic"),
            ]),
            ("APPEARANCE", [
                ("personalization", "Personalization", "applications-graphics-symbolic"),
                ("taskbar", "Taskbar & Desktop", "view-grid-symbolic"),
            ]),
            ("APPS & SYSTEM", [
                ("apps", "Apps & Startup", "application-x-executable-symbolic"),
                ("time", "Time & Language", "preferences-system-time-symbolic"),
                ("accounts", "Accounts & Security", "security-high-symbolic"),
                ("about", "Updates & About", "dialog-information-symbolic"),
            ]),
        ]

        for sec_title, items in sections:
            if sec_title:
                lbl = Gtk.Label(label=sec_title, xalign=0)
                lbl.get_style_context().add_class("nav-section")
                nav_list.pack_start(lbl, False, False, 0)
            for pid, label, icon_name in items:
                btn = Gtk.Button()
                btn.get_style_context().add_class("nav-item")
                btn.set_relief(Gtk.ReliefStyle.NONE)
                btn.set_can_focus(False)
                inner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
                img = Gtk.Image.new_from_icon_name(icon_name, Gtk.IconSize.MENU)
                img.set_pixel_size(15)
                inner.pack_start(img, False, False, 0)
                tl = Gtk.Label(label=label, xalign=0)
                tl.get_style_context().add_class("nav-label")
                inner.pack_start(tl, True, True, 0)
                btn.add(inner)
                btn.connect("clicked", lambda _b, p=pid: self._select_page(p))
                nav_list.pack_start(btn, False, False, 0)
                self.nav_buttons[pid] = (btn, label.lower())

        wrap.pack_start(scroll, True, True, 0)

        user_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        user_bar.set_margin_top(6)
        user_bar.set_margin_start(8)
        user_bar.set_margin_bottom(4)
        u_ico = Gtk.Image.new_from_icon_name("avatar-default-symbolic", Gtk.IconSize.MENU)
        u_ico.set_pixel_size(18)
        user_bar.pack_start(u_ico, False, False, 0)
        u_lbl = Gtk.Label(label=f"{getpass.getuser().capitalize()} • VDE v3", xalign=0)
        u_lbl.get_style_context().add_class("row-sub")
        user_bar.pack_start(u_lbl, True, True, 0)
        wrap.pack_end(user_bar, False, False, 0)
        return wrap

    def _select_page(self, pid):
        self.stack.set_visible_child_name(pid)
        for key, (btn, _) in self.nav_buttons.items():
            ctx = btn.get_style_context()
            if key == pid:
                ctx.add_class("active")
            else:
                ctx.remove_class("active")

    def _on_search(self, entry):
        q = entry.get_text().strip().lower()
        first_match = None
        for pid, (btn, lbl) in self.nav_buttons.items():
            haystack = f"{lbl} {SEARCH_KEYWORDS.get(pid, '')}"
            matched = (not q) or (q in haystack)
            btn.set_visible(matched)
            if matched and first_match is None:
                first_match = pid
        if q and first_match:
            self._select_page(first_match)

    # ------------------------------------------------------------------
    # 1. Home Overview
    # ------------------------------------------------------------------
    def _build_home_page(self):
        scrolled, col = _make_page_container("Home")

        banner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        banner.get_style_context().add_class("bento-card")
        banner.set_margin_bottom(14)

        cur_wp = os.path.expanduser("~/.config/vde/wallpaper.png")
        if not os.path.isfile(cur_wp):
            cur_wp = WALLPAPERS[0][1]
        banner.pack_start(_load_thumb(cur_wp, 108, 66), False, False, 0)

        meta = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        meta.set_valign(Gtk.Align.CENTER)
        hn = Gtk.Label(label=socket.gethostname(), xalign=0)
        hn.get_style_context().add_class("bento-title")
        meta.pack_start(hn, False, False, 0)
        sp = Gtk.Label(label=f"{sb.get_os_pretty()}  •  {sb.detect_compositor()}", xalign=0)
        sp.get_style_context().add_class("bento-sub")
        meta.pack_start(sp, False, False, 0)
        hw = Gtk.Label(label=f"RAM: {sb.get_mem_summary()}  •  Net: {sb.get_network_status()}", xalign=0)
        hw.get_style_context().add_class("bento-sub")
        meta.pack_start(hw, False, False, 0)
        banner.pack_start(meta, True, True, 0)
        col.pack_start(banner, False, False, 0)

        grid = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        grid.set_homogeneous(True)

        # Quick links card
        rec = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        rec.get_style_context().add_class("bento-card")
        rt = Gtk.Label(label="Quick jumps", xalign=0)
        rt.get_style_context().add_class("bento-title")
        rec.pack_start(rt, False, False, 0)
        for label, target in (
            ("Display & Resolution", "display"),
            ("Compositor & Acrylic Blur", "compositor"),
            ("Wi-Fi & Network", "network"),
            ("Mouse, Touchpad & Keyboard", "mouse"),
            ("Taskbar & Desktop", "taskbar"),
            ("Apps & Startup", "apps"),
        ):
            b = Gtk.Button()
            b.get_style_context().add_class("link-row")
            b.set_relief(Gtk.ReliefStyle.NONE)
            b.set_can_focus(False)
            hb = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
            hb.pack_start(Gtk.Label(label=label, xalign=0), True, True, 0)
            hb.pack_end(Gtk.Label(label="›"), False, False, 0)
            b.add(hb)
            b.connect("clicked", lambda _b, t=target: self._select_page(t))
            rec.pack_start(b, False, False, 0)
        grid.pack_start(rec, True, True, 0)

        # Personalization quick card
        pers = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        pers.get_style_context().add_class("bento-card")
        pt = Gtk.Label(label="Personalize your PC", xalign=0)
        pt.get_style_context().add_class("bento-title")
        pers.pack_start(pt, False, False, 0)

        wp_grid = Gtk.Grid(column_spacing=6, row_spacing=6)
        for idx, (name, path) in enumerate(WALLPAPERS[:6]):
            wb = Gtk.Button()
            wb.get_style_context().add_class("wp-thumb-btn")
            wb.set_tooltip_text(name)
            wb.add(_load_thumb(path, 88, 52))
            wb.connect("clicked", lambda _b, p=path: self._apply_wallpaper(p))
            wp_grid.attach(wb, idx % 3, idx // 3, 1, 1)
        pers.pack_start(wp_grid, False, False, 0)

        mat_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        mat_row.pack_start(Gtk.Label(label="Surface material", xalign=0), True, True, 0)
        mat_row.pack_end(self._make_material_combo(), False, False, 0)
        pers.pack_start(mat_row, False, False, 0)
        grid.pack_start(pers, True, True, 0)

        col.pack_start(grid, False, False, 0)
        self.stack.add_named(scrolled, "home")

    # ------------------------------------------------------------------
    # 2. Display
    # ------------------------------------------------------------------
    def _build_display_page(self):
        scrolled, col = _make_page_container("Display")
        prefs = load_prefs()
        displays = sb.get_displays()

        col.pack_start(_make_group_label("Monitors & resolution"), False, False, 0)
        if displays:
            d0 = displays[0]
            out_combo = _make_combo([(d["name"], d["name"]) for d in displays], d0["name"], lambda _v: None)
            col.pack_start(_make_row("Active display output", "Connected Wayland display via wlr-randr", out_combo), False, False, 0)

            modes = [(m, m) for m in (d0["modes"][:12] or ["1920x1080@60Hz", "1280x800@60Hz"])]
            mode_combo = _make_combo(
                modes,
                d0["current"] or modes[0][0],
                lambda val: val and sb.spawn_bg(["wlr-randr", "--output", out_combo.get_active_id() or d0["name"], "--mode", val]),
            )
            col.pack_start(_make_row("Resolution & refresh rate", "Apply mode immediately via wlr-randr", mode_combo), False, False, 0)

            rot_combo = _make_combo(
                [("normal", "Landscape (0°)"), ("90", "Portrait (90°)"), ("180", "Flipped (180°)"), ("270", "Portrait Flipped (270°)")],
                "normal",
                lambda val: val and sb.spawn_bg(["wlr-randr", "--output", out_combo.get_active_id() or d0["name"], "--transform", val]),
            )
            col.pack_start(_make_row("Display orientation", "Rotate screen output", rot_combo), False, False, 0)
        else:
            col.pack_start(_make_row("Display output", "Default Wayland output (install wlr-randr for multi-monitor modes)", Gtk.Label(label="Auto")), False, False, 0)

        scale_combo = _make_combo(
            [("1.0", "100% (Native)"), ("1.25", "125%"), ("1.5", "150%"), ("1.75", "175%"), ("2.0", "200% (HiDPI)")],
            "1.0",
            lambda val: val and shutil.which("wlr-randr") and sb.spawn_bg(["wlr-randr", "--scale", val]),
        )
        col.pack_start(_make_row("Display scaling", "Scale text, icons, and windows", scale_combo), False, False, 0)

        col.pack_start(_make_group_label("Brightness & color"), False, False, 0)
        b_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 10, 100, 5)
        b_scale.set_value(sb.get_brightness_pct())
        b_scale.set_size_request(210, -1)
        b_scale.connect("value-changed", lambda s: shutil.which("brightnessctl") and sb.spawn_bg(["brightnessctl", "set", f"{int(s.get_value())}%"]))
        col.pack_start(_make_row("Screen brightness", "Adjust panel backlight level", b_scale), False, False, 0)

        nl_sw = _make_switch(
            False,
            lambda st: sb.spawn_bg(["wlsunset", "-T", str(load_prefs().get("night_light_temp", 4000))]) if (st and shutil.which("wlsunset")) else sb.spawn_bg(["pkill", "-x", "wlsunset"]),
        )
        col.pack_start(_make_row("Night Light", "Reduce blue light in the evening", nl_sw), False, False, 0)

        nl_temp = _make_combo(
            [("2700", "Ultra Warm (2700K)"), ("3500", "Warm (3500K)"), ("4000", "Balanced (4000K)"), ("4500", "Mild (4500K)")],
            prefs.get("night_light_temp", 4000),
            lambda val: val and self._update_pref("night_light_temp", int(val)),
        )
        col.pack_start(_make_row("Night Light color temperature", "Warmth applied when Night Light is active", nl_temp), False, False, 0)

        self.stack.add_named(scrolled, "display")

    # ------------------------------------------------------------------
    # 3. Sound & Audio
    # ------------------------------------------------------------------
    def _build_sound_page(self):
        scrolled, col = _make_page_container("Sound & Audio")
        prefs = load_prefs()
        out_vol, out_muted = sb.get_audio_state("sink")
        in_vol, in_muted = sb.get_audio_state("source")

        col.pack_start(_make_group_label("Output (Speakers & Headphones)"), False, False, 0)
        v_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 125, 2)
        v_scale.set_value(out_vol)
        v_scale.set_size_request(210, -1)
        v_scale.connect("value-changed", lambda s: sb.spawn_bg(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{int(s.get_value())}%"]))
        col.pack_start(_make_row("Master volume", "PipeWire / PulseAudio default output", v_scale), False, False, 0)

        col.pack_start(_make_row("Mute output", "Silence all audio playback", _make_switch(out_muted, lambda st: sb.spawn_bg(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "1" if st else "0"]))), False, False, 0)

        sinks = sb.list_audio_devices("sinks")
        if sinks:
            sink_combo = _make_combo(sinks, sinks[0][0], lambda sid: sid and sb.spawn_bg(["pactl", "set-default-sink", sid]))
            col.pack_start(_make_row("Output device", "Select active playback device", sink_combo), False, False, 0)

        col.pack_start(_make_group_label("Input (Microphone)"), False, False, 0)
        m_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 125, 2)
        m_scale.set_value(in_vol)
        m_scale.set_size_request(210, -1)
        m_scale.connect("value-changed", lambda s: sb.spawn_bg(["pactl", "set-source-volume", "@DEFAULT_SOURCE@", f"{int(s.get_value())}%"]))
        col.pack_start(_make_row("Microphone gain", "Input capture volume level", m_scale), False, False, 0)

        col.pack_start(_make_row("Mute microphone", "Disable voice capture globally", _make_switch(in_muted, lambda st: sb.spawn_bg(["pactl", "set-source-mute", "@DEFAULT_SOURCE@", "1" if st else "0"]))), False, False, 0)

        sources = sb.list_audio_devices("sources")
        if sources:
            src_combo = _make_combo(sources, sources[0][0], lambda sid: sid and sb.spawn_bg(["pactl", "set-default-source", sid]))
            col.pack_start(_make_row("Input device", "Select active microphone", src_combo), False, False, 0)

        col.pack_start(_make_group_label("System sounds"), False, False, 0)
        col.pack_start(_make_row("Notification & UI sounds", "Play subtle feedback chimes on alerts", _make_switch(prefs.get("notification_sounds", True), lambda st: self._update_pref("notification_sounds", st))), False, False, 0)

        self.stack.add_named(scrolled, "sound")

    # ------------------------------------------------------------------
    # 4. Power & Battery
    # ------------------------------------------------------------------
    def _build_power_page(self):
        scrolled, col = _make_page_container("Power & Battery")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Battery & power mode"), False, False, 0)
        bat_lbl = Gtk.Label(label=sb.get_battery_info())
        bat_lbl.get_style_context().add_class("row-sub")
        col.pack_start(_make_row("Power source", "Live hardware battery telemetry", bat_lbl), False, False, 0)

        prof_combo = _make_combo(
            [("power-saver", "Power Saver"), ("balanced", "Balanced"), ("performance", "Best Performance")],
            prefs.get("power_profile", "balanced"),
            self._on_power_profile_changed,
        )
        col.pack_start(_make_row("Power profile", "Adjust CPU governor & efficiency via powerprofilesctl", prof_combo), False, False, 0)

        col.pack_start(_make_group_label("Screen, sleep & lid"), False, False, 0)
        scr_combo = _make_combo(
            [("5", "5 minutes"), ("10", "10 minutes"), ("15", "15 minutes"), ("30", "30 minutes"), ("0", "Never")],
            prefs.get("screen_timeout", 15),
            lambda val: val is not None and self._update_pref("screen_timeout", int(val)),
        )
        col.pack_start(_make_row("Turn off screen after", "Idle display timeout", scr_combo), False, False, 0)

        sus_combo = _make_combo(
            [("15", "15 minutes"), ("30", "30 minutes"), ("60", "1 hour"), ("0", "Never")],
            prefs.get("suspend_timeout", 30),
            lambda val: val is not None and self._update_pref("suspend_timeout", int(val)),
        )
        col.pack_start(_make_row("Auto-suspend PC after", "Put system to sleep when idle", sus_combo), False, False, 0)

        lid_combo = _make_combo(
            [("suspend", "Suspend"), ("lock", "Lock screen"), ("nothing", "Do nothing")],
            prefs.get("lid_action", "suspend"),
            lambda val: val and self._update_pref("lid_action", val),
        )
        col.pack_start(_make_row("When laptop lid closes", "Action on lid close event", lid_combo), False, False, 0)

        self.stack.add_named(scrolled, "power")

    # ------------------------------------------------------------------
    # 5. Storage
    # ------------------------------------------------------------------
    def _build_storage_page(self):
        scrolled, col = _make_page_container("Storage")

        col.pack_start(_make_group_label("Mounted drives & partitions"), False, False, 0)
        for m in sb.get_storage_mounts():
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            box.get_style_context().add_class("setting-row")
            top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
            t = Gtk.Label(label=f"{m['mount']}  ({m['fstype']})", xalign=0)
            t.get_style_context().add_class("row-title")
            top.pack_start(t, True, True, 0)
            u = Gtk.Label(label=f"{m['used_gb']:.1f} GB / {m['total_gb']:.1f} GB ({m['pct']}%)", xalign=1)
            u.get_style_context().add_class("row-sub")
            top.pack_end(u, False, False, 0)
            box.pack_start(top, False, False, 0)
            pb = Gtk.ProgressBar()
            pb.set_fraction(min(1.0, max(0.0, m["pct"] / 100.0)))
            box.pack_start(pb, False, False, 0)
            col.pack_start(box, False, False, 0)

        col.pack_start(_make_group_label("Cleanup & temporary files"), False, False, 0)
        trash_dir = os.path.expanduser("~/.local/share/Trash/files")
        trash_mb = sb.get_dir_size_mb(trash_dir)
        empty_btn = Gtk.Button(label="Empty Trash")
        empty_btn.get_style_context().add_class("pill-btn")
        empty_btn.get_style_context().add_class("danger")
        empty_btn.connect("clicked", lambda b: self._empty_trash(b, trash_dir))
        col.pack_start(_make_row("Recycle Bin (Trash)", f"Currently using {trash_mb:.1f} MB in ~/.local/share/Trash", empty_btn), False, False, 0)

        cache_mb = sb.get_dir_size_mb(os.path.expanduser("~/.cache/thumbnails"))
        clr_btn = Gtk.Button(label="Clear Thumbnails")
        clr_btn.get_style_context().add_class("pill-btn")
        clr_btn.connect("clicked", lambda b: self._clear_thumbs(b))
        col.pack_start(_make_row("Thumbnail cache", f"Currently using {cache_mb:.1f} MB in ~/.cache/thumbnails", clr_btn), False, False, 0)

        self.stack.add_named(scrolled, "storage")

    # ------------------------------------------------------------------
    # 6. Compositor & Glass (VDE v3)
    # ------------------------------------------------------------------
    def _build_compositor_page(self):
        scrolled, col = _make_page_container("Compositor & Glass")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Wayland compositor engine"), False, False, 0)
        cur_comp = Gtk.Label(label=sb.detect_compositor())
        cur_comp.get_style_context().add_class("row-sub")
        col.pack_start(_make_row("Active compositor", "Running display engine for this session", cur_comp), False, False, 0)

        comp_combo = _make_combo(
            [("auto", "Auto (Wayfire default)"), ("wayfire", "Wayfire (Floating + Kawase Blur)"), ("hyprland", "Hyprland Mode (Glowing Borders)"), ("labwc", "Labwc (Ultra-light Fallback)")],
            prefs.get("compositor", "auto"),
            lambda val: val and self._update_pref("compositor", val),
        )
        col.pack_start(_make_row("Default session compositor", "Applied next time VDE starts", comp_combo), False, False, 0)

        col.pack_start(_make_group_label("Acrylic blur & window geometry"), False, False, 0)
        blur_combo = _make_combo(
            [("off", "Off (Maximum FPS)"), ("subtle", "Subtle Glass"), ("standard", "Standard Acrylic (Recommended)"), ("heavy", "Heavy Frosted Blur")],
            prefs.get("blur_strength", "standard"),
            lambda val: val and self._update_compositor_pref("blur_strength", val),
        )
        col.pack_start(_make_row("GPU Kawase blur intensity", "Controls Wayfire & Hyprland frosted-glass blur passes", blur_combo), False, False, 0)

        rad_combo = _make_combo(
            [("0", "Sharp (0 px)"), ("8", "Compact (8 px)"), ("12", "Modern (12 px)"), ("16", "Extra Rounded (16 px)")],
            prefs.get("corner_radius", 12),
            lambda val: val is not None and self._update_compositor_pref("corner_radius", int(val)),
        )
        col.pack_start(_make_row("Window corner radius", "Rounded window corners in compositor", rad_combo), False, False, 0)

        col.pack_start(_make_row("VSync / Tear-free rendering", "Prevent screen tearing on desktop & video playback", _make_switch(prefs.get("vsync", True), lambda st: self._update_pref("vsync", st))), False, False, 0)

        self.stack.add_named(scrolled, "compositor")

    # ------------------------------------------------------------------
    # 7. Bluetooth & Devices
    # ------------------------------------------------------------------
    def _build_bluetooth_page(self):
        scrolled, col = _make_page_container("Bluetooth & Devices")

        col.pack_start(_make_group_label("Bluetooth radio"), False, False, 0)
        bt_sw = _make_switch(
            sb.get_bluetooth_powered(),
            lambda st: sb.spawn_bg(["bluetoothctl", "power", "on" if st else "off"]),
        )
        col.pack_start(_make_row("Bluetooth", "Discoverable for audio, mice, keyboards, and phones", bt_sw), False, False, 0)

        scan_btn = Gtk.Button(label="Scan Nearby")
        scan_btn.get_style_context().add_class("pill-btn")
        scan_btn.connect("clicked", lambda _b: sb.spawn_bg(["bluetoothctl", "--timeout", "8", "scan", "on"]))
        col.pack_start(_make_row("Pair a new device", "Start an 8-second Bluetooth discovery scan", scan_btn), False, False, 0)

        col.pack_start(_make_group_label("Known & paired devices"), False, False, 0)
        devs = sb.list_bluetooth_devices()
        if devs:
            for mac, name in devs:
                c_btn = Gtk.Button(label="Connect")
                c_btn.get_style_context().add_class("pill-btn")
                c_btn.connect("clicked", lambda _b, m=mac: sb.spawn_bg(["bluetoothctl", "connect", m]))
                col.pack_start(_make_row(name, mac, c_btn), False, False, 0)
        else:
            col.pack_start(_make_row("No paired Bluetooth devices", "Turn on Bluetooth and click Scan Nearby to discover devices", None), False, False, 0)

        self.stack.add_named(scrolled, "bluetooth")

    # ------------------------------------------------------------------
    # 8. Mouse & Touchpad
    # ------------------------------------------------------------------
    def _build_mouse_page(self):
        scrolled, col = _make_page_container("Mouse & Touchpad")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Pointer & buttons"), False, False, 0)
        spd = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, -1.0, 1.0, 0.1)
        spd.set_value(float(prefs.get("mouse_speed", 0.0)))
        spd.set_size_request(210, -1)
        spd.connect("value-changed", lambda s: self._update_compositor_pref("mouse_speed", round(float(s.get_value()), 2)))
        col.pack_start(_make_row("Pointer speed", "Adjust mouse & touchpad sensitivity (-1.0 slow to +1.0 fast)", spd), False, False, 0)

        col.pack_start(_make_row("Left-handed mouse mode", "Swap primary left and right mouse buttons", _make_switch(prefs.get("left_handed", False), lambda st: self._update_compositor_pref("left_handed", st))), False, False, 0)

        cur_combo = _make_combo(
            [("24", "Standard (24 px)"), ("32", "Medium (32 px)"), ("48", "Large Accessibility (48 px)")],
            prefs.get("cursor_size", 24),
            lambda val: val and self._update_pref("cursor_size", int(val)),
        )
        col.pack_start(_make_row("Cursor size", "Adjust mouse pointer size across Wayland apps", cur_combo), False, False, 0)

        col.pack_start(_make_group_label("Touchpad gestures"), False, False, 0)
        col.pack_start(_make_row("Natural scrolling", "Scroll content in the direction of your fingers", _make_switch(prefs.get("natural_scroll", False), lambda st: self._update_compositor_pref("natural_scroll", st))), False, False, 0)
        col.pack_start(_make_row("Tap to click", "Single-finger tap on touchpad acts as left click", _make_switch(prefs.get("tap_to_click", True), lambda st: self._update_compositor_pref("tap_to_click", st))), False, False, 0)

        self.stack.add_named(scrolled, "mouse")

    # ------------------------------------------------------------------
    # 9. Keyboard & Typing
    # ------------------------------------------------------------------
    def _build_keyboard_page(self):
        scrolled, col = _make_page_container("Keyboard & Typing")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Input layout"), False, False, 0)
        kb_combo = _make_combo(
            [("us", "English (US)"), ("gb", "English (UK)"), ("de", "German (DE)"), ("fr", "French (FR)"), ("es", "Spanish (ES)"), ("ru", "Russian (RU)"), ("jp", "Japanese (JP)")],
            prefs.get("kb_layout", "us"),
            lambda val: val and self._update_compositor_pref("kb_layout", val),
        )
        col.pack_start(_make_row("Keyboard layout", "Syncs directly with Wayfire & Hyprland XKB layout", kb_combo), False, False, 0)

        caps_combo = _make_combo(
            [("default", "Default (Caps Lock)"), ("ctrl", "Use as Control"), ("escape", "Use as Escape")],
            prefs.get("caps_behavior", "default"),
            lambda val: val and self._update_pref("caps_behavior", val),
        )
        col.pack_start(_make_row("Caps Lock behavior", "Remap Caps Lock key for faster workflows", caps_combo), False, False, 0)

        col.pack_start(_make_group_label("Key repeat"), False, False, 0)
        d_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 150, 800, 50)
        d_scale.set_value(int(prefs.get("kb_repeat_delay", 400)))
        d_scale.set_size_request(210, -1)
        d_scale.connect("value-changed", lambda s: self._update_pref("kb_repeat_delay", int(s.get_value())))
        col.pack_start(_make_row("Repeat delay (ms)", "How long to hold a key before it repeats", d_scale), False, False, 0)

        r_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 10, 60, 5)
        r_scale.set_value(int(prefs.get("kb_repeat_rate", 30)))
        r_scale.set_size_request(210, -1)
        r_scale.connect("value-changed", lambda s: self._update_pref("kb_repeat_rate", int(s.get_value())))
        col.pack_start(_make_row("Repeat rate (chars/sec)", "Speed of repeated characters when holding a key", r_scale), False, False, 0)

        self.stack.add_named(scrolled, "keyboard")

    # ------------------------------------------------------------------
    # 10. Wi-Fi & Network
    # ------------------------------------------------------------------
    def _build_network_page(self):
        scrolled, col = _make_page_container("Wi-Fi & Network")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Connection status"), False, False, 0)
        st_lbl = Gtk.Label(label=sb.get_network_status())
        st_lbl.get_style_context().add_class("row-sub")
        col.pack_start(_make_row("Active network", f"Local IP: {sb.get_local_ip()}", st_lbl), False, False, 0)

        wifi_sw = _make_switch(
            sb.get_wifi_enabled(),
            lambda st: shutil.which("nmcli") and sb.spawn_bg(["nmcli", "radio", "wifi", "on" if st else "off"]),
        )
        col.pack_start(_make_row("Wi-Fi radio", "Enable or disable wireless networking", wifi_sw), False, False, 0)

        dns_combo = _make_combo(
            [("auto", "Automatic (DHCP)"), ("1.1.1.1", "Cloudflare (1.1.1.1)"), ("9.9.9.9", "Quad9 Privacy (9.9.9.9)"), ("8.8.8.8", "Google (8.8.8.8)")],
            prefs.get("dns_preset", "auto"),
            lambda val: val and self._update_pref("dns_preset", val),
        )
        col.pack_start(_make_row("Preferred DNS resolver", "Privacy DNS preset saved in VDE network config", dns_combo), False, False, 0)

        col.pack_start(_make_group_label("Available Wi-Fi networks"), False, False, 0)
        nets = sb.scan_wifi_networks()
        if nets:
            for ssid, sig, sec, active in nets:
                btn = Gtk.Button(label="Connected" if active else "Connect")
                btn.get_style_context().add_class("pill-btn")
                btn.set_sensitive(not active)
                btn.connect("clicked", lambda _b, s=ssid: sb.spawn_bg(["nmcli", "dev", "wifi", "connect", s]))
                col.pack_start(_make_row(ssid, f"Signal: {sig}%  •  Security: {sec}", btn), False, False, 0)
        else:
            col.pack_start(_make_row("Wired Ethernet / No Wi-Fi adapter", "Using wired interface or VM virtual NIC", None), False, False, 0)

        self.stack.add_named(scrolled, "network")

    # ------------------------------------------------------------------
    # 11. Personalization
    # ------------------------------------------------------------------
    def _build_personalization_page(self):
        scrolled, col = _make_page_container("Personalization")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Theme, glass & typography"), False, False, 0)
        col.pack_start(_make_row("Surface material", "Mica, Frosted Glass, or Solid Dark across VDE", self._make_material_combo()), False, False, 0)

        acc_combo = _make_combo(
            [("cyan", "Cyan (#38bdf8)"), ("indigo", "Indigo (#818cf8)"), ("emerald", "Emerald (#34d399)"), ("rose", "Rose (#fb7185)"), ("amber", "Amber (#fbbf24)")],
            prefs.get("accent", "cyan"),
            lambda val: val and self._update_pref("accent", val),
        )
        col.pack_start(_make_row("Accent color", "Active highlights, taskbar indicator pills, and focus rings", acc_combo), False, False, 0)

        font_combo = _make_combo(
            [("90", "Compact (90%)"), ("100", "Default (100%)"), ("110", "Large (110%)"), ("125", "Extra Large (125%)")],
            prefs.get("font_scale", 100),
            lambda val: val and self._update_pref("font_scale", int(val)),
        )
        col.pack_start(_make_row("Interface text scale", "Adjust global UI typography density", font_combo), False, False, 0)

        col.pack_start(_make_group_label("Desktop wallpaper"), False, False, 0)
        wp_mode = _make_combo(
            [("fill", "Fill screen"), ("fit", "Fit"), ("center", "Center"), ("stretch", "Stretch")],
            prefs.get("wallpaper_mode", "fill"),
            lambda val: val and self._update_pref("wallpaper_mode", val),
        )
        col.pack_start(_make_row("Wallpaper fit mode", "How swaybg scales your background image", wp_mode), False, False, 0)

        wp_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        wp_card.get_style_context().add_class("setting-row")
        wp_grid = Gtk.Grid(column_spacing=8, row_spacing=8)
        for idx, (name, path) in enumerate(WALLPAPERS):
            wb = Gtk.Button()
            wb.get_style_context().add_class("wp-thumb-btn")
            wb.set_tooltip_text(name)
            wb.add(_load_thumb(path, 148, 86))
            wb.connect("clicked", lambda _b, p=path: self._apply_wallpaper(p))
            wp_grid.attach(wb, idx % 3, idx // 3, 1, 1)
        wp_card.pack_start(wp_grid, False, False, 0)

        browse = Gtk.Button(label="Browse custom image...")
        browse.get_style_context().add_class("pill-btn")
        browse.set_halign(Gtk.Align.START)
        browse.connect("clicked", self._on_browse_wallpaper)
        wp_card.pack_start(browse, False, False, 0)
        col.pack_start(wp_card, False, False, 0)

        self.stack.add_named(scrolled, "personalization")

    # ------------------------------------------------------------------
    # 12. Taskbar & Desktop
    # ------------------------------------------------------------------
    def _build_taskbar_page(self):
        scrolled, col = _make_page_container("Taskbar & Desktop")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Taskbar behavior"), False, False, 0)
        col.pack_start(_make_row("Taskbar alignment", "Position pinned apps in the center or on the left", _make_combo([("center", "Center"), ("left", "Left")], prefs.get("taskbar_align", "center"), lambda v: v and self._update_pref("taskbar_align", v))), False, False, 0)
        col.pack_start(_make_row("Taskbar height", "Adjust taskbar height across the bottom edge", _make_combo([("40", "Compact (40 px)"), ("48", "Standard (48 px)"), ("56", "Large (56 px)")], prefs.get("taskbar_height", 48), lambda v: v and self._update_pref("taskbar_height", int(v)))), False, False, 0)
        col.pack_start(_make_row("Auto-hide taskbar", "Hide taskbar when windows approach the bottom edge", _make_switch(prefs.get("taskbar_autohide", False), lambda st: self._update_pref("taskbar_autohide", st))), False, False, 0)

        col.pack_start(_make_group_label("Clock & desktop"), False, False, 0)
        for key, title, sub in (
            ("show_desktop_icons", "Show desktop icons", "Display This PC, Recycle Bin, and ~/Desktop shortcuts"),
            ("clock_24h", "Use 24-hour clock", "Display 14:30 instead of 2:30 PM"),
            ("clock_seconds", "Show seconds in taskbar clock", "Include live seconds on the taskbar"),
            ("clock_show_date", "Show date beneath clock", "Display MM/DD/YYYY below time"),
            ("animations", "Overlay fade & slide animations", "Disable for instant zero-lag popups"),
        ):
            col.pack_start(_make_row(title, sub, _make_switch(prefs.get(key, False), lambda st, k=key: self._update_pref(k, st))), False, False, 0)

        self.stack.add_named(scrolled, "taskbar")

    # ------------------------------------------------------------------
    # 13. Apps & Startup
    # ------------------------------------------------------------------
    def _build_apps_page(self):
        scrolled, col = _make_page_container("Apps & Startup")

        col.pack_start(_make_group_label("Default applications"), False, False, 0)
        for role, mime, choices in (
            ("File Manager", "inode/directory", [("crossmanager.desktop", "Crossmanager (VDE)"), ("pcmanfm.desktop", "PCManFM")]),
            ("Text Editor", "text/plain", [("crosspad.desktop", "Crosspad (VDE)")]),
            ("Image Viewer", "image/png", [("crosstos.desktop", "Crosstos (VDE)")]),
        ):
            c = _make_combo(choices, choices[0][0], lambda d, m=mime: d and shutil.which("xdg-mime") and sb.spawn_bg(["xdg-mime", "default", d, m]))
            col.pack_start(_make_row(f"Default {role}", f"Handler for {mime}", c), False, False, 0)

        col.pack_start(_make_group_label("Startup applications (~/.config/autostart)"), False, False, 0)
        startups = sb.list_startup_apps()
        if startups:
            for name, fp, enabled in startups:
                col.pack_start(_make_row(name, os.path.basename(fp), _make_switch(enabled, lambda st, p=fp: sb.set_startup_enabled(p, st))), False, False, 0)
        else:
            col.pack_start(_make_row("No user startup entries", "Your boot sequence is clean (~/.config/autostart is empty)", None), False, False, 0)

        apps = sb.list_installed_apps()
        col.pack_start(_make_group_label(f"Installed applications ({len(apps)})"), False, False, 0)
        for name, cmd, _fp in apps[:24]:
            launch_btn = Gtk.Button(label="Open")
            launch_btn.get_style_context().add_class("pill-btn")
            launch_btn.connect("clicked", lambda _b, c=cmd: sb.spawn_bg(["sh", "-c", c]))
            col.pack_start(_make_row(name, cmd[:60], launch_btn), False, False, 0)

        self.stack.add_named(scrolled, "apps")

    # ------------------------------------------------------------------
    # 14. Time & Language
    # ------------------------------------------------------------------
    def _build_time_page(self):
        scrolled, col = _make_page_container("Time & Language")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Date, time & timezone"), False, False, 0)
        ntp_sw = _make_switch(
            sb.get_ntp_enabled(),
            lambda st: shutil.which("timedatectl") and sb.spawn_bg(["timedatectl", "set-ntp", "true" if st else "false"]),
        )
        col.pack_start(_make_row("Set time automatically (NTP)", "Synchronize system clock with network time servers", ntp_sw), False, False, 0)

        tz_list = [
            ("UTC", "UTC"),
            ("America/New_York", "Eastern Time (New York)"),
            ("America/Chicago", "Central Time (Chicago)"),
            ("America/Los_Angeles", "Pacific Time (Los Angeles)"),
            ("Europe/London", "London (GMT/BST)"),
            ("Europe/Berlin", "Central Europe (Berlin)"),
            ("Asia/Tokyo", "Japan (Tokyo)"),
            ("Australia/Sydney", "Australia (Sydney)"),
        ]
        cur_tz = sb.get_timezone()
        if all(z[0] != cur_tz for z in tz_list):
            tz_list.insert(0, (cur_tz, cur_tz))
        tz_combo = _make_combo(tz_list, cur_tz, lambda val: val and shutil.which("timedatectl") and sb.spawn_bg(["timedatectl", "set-timezone", val]))
        col.pack_start(_make_row("Time zone", f"Current: {cur_tz}", tz_combo), False, False, 0)

        col.pack_start(_make_group_label("Regional format"), False, False, 0)
        lang_lbl = Gtk.Label(label=os.environ.get("LANG", "en_US.UTF-8"))
        lang_lbl.get_style_context().add_class("row-sub")
        col.pack_start(_make_row("System locale", "Active language & character encoding", lang_lbl), False, False, 0)

        col.pack_start(_make_row("First day of week", "Used by Calendar flyout", _make_combo([("sunday", "Sunday"), ("monday", "Monday")], prefs.get("first_day_of_week", "sunday"), lambda v: v and self._update_pref("first_day_of_week", v))), False, False, 0)
        col.pack_start(_make_row("Temperature units", "Display units for system & weather widgets", _make_combo([("C", "Celsius (°C)"), ("F", "Fahrenheit (°F)")], prefs.get("temp_unit", "C"), lambda v: v and self._update_pref("temp_unit", v))), False, False, 0)

        self.stack.add_named(scrolled, "time")

    # ------------------------------------------------------------------
    # 15. Accounts & Security
    # ------------------------------------------------------------------
    def _build_accounts_page(self):
        scrolled, col = _make_page_container("Accounts & Security")
        user = getpass.getuser()
        groups = [g.gr_name for g in grp.getgrall() if user in g.gr_mem]

        col.pack_start(_make_group_label("Your account & device identity"), False, False, 0)
        col.pack_start(_make_row("Signed-in user", f"Groups: {', '.join(groups[:6]) or 'standard user'}", Gtk.Label(label=user)), False, False, 0)

        hn_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        hn_entry = Gtk.Entry()
        hn_entry.set_text(socket.gethostname())
        hn_entry.get_style_context().add_class("vde-entry")
        hn_btn = Gtk.Button(label="Rename")
        hn_btn.get_style_context().add_class("pill-btn")
        hn_btn.connect("clicked", lambda _b: hn_entry.get_text().strip() and shutil.which("hostnamectl") and sb.spawn_bg(["pkexec", "hostnamectl", "set-hostname", hn_entry.get_text().strip()]))
        hn_box.pack_start(hn_entry, False, False, 0)
        hn_box.pack_start(hn_btn, False, False, 0)
        col.pack_start(_make_row("Device hostname", "Network name of this PC", hn_box), False, False, 0)

        col.pack_start(_make_group_label("Firewall & privacy"), False, False, 0)
        fw_lbl = Gtk.Label(label=sb.get_ufw_status())
        fw_lbl.get_style_context().add_class("row-sub")
        col.pack_start(_make_row("UFW Firewall", "Uncomplicated Firewall protection status", fw_lbl), False, False, 0)

        ssh_lbl = Gtk.Label(label=sb.get_ssh_active())
        ssh_lbl.get_style_context().add_class("row-sub")
        col.pack_start(_make_row("Remote SSH daemon", "OpenSSH server service status", ssh_lbl), False, False, 0)

        for title, sub in (
            ("Zero-telemetry enforcement", "No crash uploads, analytics, or background tracking daemons"),
            ("Wayland screen-capture isolation", "Apps cannot silently record your screen or keystrokes"),
        ):
            sw = Gtk.Switch()
            sw.set_active(True)
            sw.set_sensitive(False)
            col.pack_start(_make_row(title, sub, sw), False, False, 0)

        self.stack.add_named(scrolled, "accounts")

    # ------------------------------------------------------------------
    # 16. Updates & About
    # ------------------------------------------------------------------
    def _build_about_page(self):
        scrolled, col = _make_page_container("Updates & About")

        col.pack_start(_make_group_label("System & VDE updates"), False, False, 0)
        upd_btn = Gtk.Button(label="Update VDE Now")
        upd_btn.get_style_context().add_class("pill-btn")
        upd_btn.connect("clicked", lambda _b: sb.spawn_bg(["/usr/local/bin/crossminal", "-e", "bash -c 'wget -qO- https://vde.vopple.uk/install.sh | sudo bash; read -p \"Done. Press Enter...\"'"]))
        col.pack_start(_make_row("VDE rolling update", "Pull latest VDE v3 release directly from vde.vopple.uk", upd_btn), False, False, 0)

        col.pack_start(_make_group_label("Hardware & OS specifications"), False, False, 0)
        for title, val in (
            ("Device name", socket.gethostname()),
            ("Operating System", sb.get_os_pretty()),
            ("Desktop Environment", f"Victorious Desktop Environment (VDE v3) on {sb.detect_compositor()}"),
            ("Processor", sb.get_cpu_model()),
            ("Graphics", sb.get_gpu_model()),
            ("Memory", sb.get_mem_summary()),
            ("Kernel", f"{platform.system()} {platform.release()}"),
            ("License", "Vopple Public License (VPL) v2.0"),
        ):
            vl = Gtk.Label(label=val, xalign=1)
            vl.get_style_context().add_class("row-sub")
            col.pack_start(_make_row(title, None, vl), False, False, 0)

        self.stack.add_named(scrolled, "about")

    # ------------------------------------------------------------------
    # Shared Handlers
    # ------------------------------------------------------------------
    def _make_material_combo(self):
        return _make_combo(
            [("mica", "Mica"), ("frosted", "Frosted Glass"), ("solid", "Solid Dark")],
            get_material_mode(),
            lambda mode: mode and self._update_pref("material", mode),
        )

    def _update_pref(self, key, value):
        save_prefs({key: value})
        sb.spawn_bg(["/usr/local/bin/vde-shell-ctl", "reload-prefs"])

    def _update_compositor_pref(self, key, value):
        prefs = save_prefs({key: value})
        sb.apply_compositor_tweaks(prefs)
        sb.spawn_bg(["/usr/local/bin/vde-shell-ctl", "reload-prefs"])

    def _on_power_profile_changed(self, prof):
        if not prof:
            return
        save_prefs({"power_profile": prof})
        if shutil.which("powerprofilesctl"):
            sb.spawn_bg(["powerprofilesctl", "set", prof])

    def _empty_trash(self, btn, trash_dir):
        try:
            if os.path.isdir(trash_dir):
                for entry in os.listdir(trash_dir):
                    fp = os.path.join(trash_dir, entry)
                    if os.path.isdir(fp):
                        shutil.rmtree(fp, ignore_errors=True)
                    else:
                        os.remove(fp)
            btn.set_label("Trash Emptied")
            btn.set_sensitive(False)
        except Exception:
            pass

    def _clear_thumbs(self, btn):
        tdir = os.path.expanduser("~/.cache/thumbnails")
        try:
            if os.path.isdir(tdir):
                shutil.rmtree(tdir, ignore_errors=True)
            btn.set_label("Cleared")
            btn.set_sensitive(False)
        except Exception:
            pass

    def _apply_wallpaper(self, file_path):
        if not os.path.isfile(file_path):
            return
        conf_dir = os.path.expanduser("~/.config/vde")
        os.makedirs(conf_dir, exist_ok=True)
        target = os.path.join(conf_dir, "wallpaper.png")
        try:
            shutil.copyfile(file_path, target)
        except OSError:
            pass
        mode = load_prefs().get("wallpaper_mode", "fill")
        subprocess.call(["pkill", "-9", "-x", "swaybg"])
        if shutil.which("swaybg"):
            sb.spawn_bg(["swaybg", "-i", target, "-m", mode])
        sb.spawn_bg(["/usr/local/bin/vde-shell-ctl", "reload-mica"])

    def _on_browse_wallpaper(self, _btn):
        dlg = Gtk.FileChooserDialog(
            title="Select Wallpaper Image",
            parent=self,
            action=Gtk.FileChooserAction.OPEN,
        )
        dlg.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_OPEN, Gtk.ResponseType.OK)
        if dlg.run() == Gtk.ResponseType.OK:
            self._apply_wallpaper(dlg.get_filename())
        dlg.destroy()


def main():
    if not HAS_GTK:
        print("[Crossings] PyGObject (GTK 3) required.")
        sys.exit(1)

    prov = Gtk.CssProvider()
    prov.load_from_data(CSS)
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_USER
    )
    GLib.set_prgname("crossings")
    GLib.set_application_name("Settings")
    win = CrossingsApp()
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
