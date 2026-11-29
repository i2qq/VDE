#!/usr/bin/env python3
"""
Crossings — VDE System Settings Hub (v2)
OpenClaw-inspired clean grouped sidebar, centered horizontal setting row cards,
Home Bento overview with wallpaper thumbnails, live Mica/Frosted Glass switching,
and real Linux system controls.
"""

import getpass
import os
import platform
import shutil
import socket
import subprocess
import sys

for _cand in (os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")), "/usr/share/vde"):
    if os.path.isdir(os.path.join(_cand, "vde_ui")) and _cand not in sys.path:
        sys.path.insert(0, _cand)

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


CSS = b"""
* {
    font-family: 'Segoe UI Variable Text', 'Segoe UI', 'Inter', 'Cantarell', sans-serif;
    color: #eceef2;
}

window.crossings-win {
    background-color: #1a1c21;
}

headerbar.crossings-hdr {
    background-color: #16181d;
    background-image: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    min-height: 44px;
    padding: 0 10px;
    box-shadow: none;
}

.hdr-search {
    background-color: #23262e;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 8px;
    padding: 4px 12px;
    min-width: 280px;
    font-size: 12px;
    color: #f4f4f5;
}

.hdr-search:focus {
    border-color: #38bdf8;
    background-color: #282c36;
}

/* Left Navigation Sidebar */
.nav-sidebar {
    background-color: #15171c;
    border-right: 1px solid rgba(255, 255, 255, 0.06);
    padding: 10px 8px;
}

.nav-section {
    font-size: 11px;
    font-weight: 600;
    color: #6b7280;
    padding: 10px 10px 4px 10px;
}

button.nav-item {
    min-width: 0;
    min-height: 32px;
    background: transparent;
    background-image: none;
    border: 1px solid transparent;
    border-radius: 7px;
    padding: 5px 10px;
    margin: 1px 0;
    box-shadow: none;
    transition: all 0.12s ease;
}

button.nav-item:hover {
    background-color: rgba(255, 255, 255, 0.06);
}

button.nav-item.active {
    background-color: #262a33;
    border-color: rgba(255, 255, 255, 0.08);
}

.nav-item-label {
    font-size: 12.5px;
    font-weight: 500;
    color: #d4d7de;
}

button.nav-item.active .nav-item-label {
    color: #ffffff;
    font-weight: 600;
}

.sidebar-footer {
    border-top: 1px solid rgba(255, 255, 255, 0.06);
    padding: 10px 10px 4px 10px;
    margin-top: 6px;
}

/* Main Content Area */
.content-wrap {
    padding: 24px 36px 36px 36px;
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
    color: #8e95a2;
    margin-top: 16px;
    margin-bottom: 6px;
}

/* OpenClaw-style Horizontal Setting Row Card */
.setting-row {
    background-color: #22252c;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 5px;
    transition: background-color 0.12s ease;
}

.setting-row:hover {
    background-color: #272b33;
}

.row-title {
    font-size: 13px;
    font-weight: 500;
    color: #f4f4f5;
}

.row-sub {
    font-size: 11px;
    color: #8e95a2;
}

/* Bento Card for Home Page */
.bento-card {
    background-color: #22252c;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 10px;
    padding: 16px;
}

.bento-title {
    font-size: 14px;
    font-weight: 600;
    color: #ffffff;
    margin-bottom: 4px;
}

.bento-sub {
    font-size: 11.5px;
    color: #8e95a2;
    margin-bottom: 10px;
}

button.row-action-btn {
    min-width: 0;
    min-height: 28px;
    background-color: #2d313b;
    background-image: none;
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 6px;
    padding: 4px 12px;
    font-size: 12px;
    color: #f4f4f5;
    box-shadow: none;
}

button.row-action-btn:hover {
    background-color: #373c48;
    border-color: rgba(255, 255, 255, 0.18);
}

button.link-row {
    min-width: 0;
    min-height: 36px;
    background-color: transparent;
    background-image: none;
    border: none;
    border-radius: 6px;
    padding: 6px 8px;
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
    background-color: #343944;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 14px;
    min-width: 42px;
    min-height: 22px;
}

switch:checked {
    background-color: #10b981;
    border-color: #34d399;
}

switch slider {
    background-color: #ffffff;
    border-radius: 50%;
    min-width: 16px;
    min-height: 16px;
    margin: 2px;
}

combobox button {
    min-height: 28px;
    padding: 2px 10px;
    background-color: #2d313b;
    background-image: none;
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 6px;
    font-size: 12px;
}

scale trough {
    background-color: #323642;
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
    min-width: 15px;
    min-height: 15px;
}

headerbar button.titlebutton {
    min-height: 28px;
    min-width: 38px;
    padding: 0;
    background: transparent;
    background-image: none;
    border: none;
    border-radius: 4px;
    box-shadow: none;
}

headerbar button.titlebutton:hover {
    background-color: rgba(255, 255, 255, 0.09);
}

headerbar button.titlebutton.close:hover {
    background-color: #c42b1c;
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


def _get_mem_summary():
    try:
        info = {}
        with open("/proc/meminfo", encoding="utf-8") as f:
            for line in f:
                k, v = line.split(":", 1)
                info[k.strip()] = int(v.strip().split()[0])
        total_gb = info.get("MemTotal", 0) / (1024 * 1024)
        avail_gb = info.get("MemAvailable", 0) / (1024 * 1024)
        used_gb = max(0.0, total_gb - avail_gb)
        return f"{used_gb:.1f} GB / {total_gb:.1f} GB"
    except Exception:
        return "Unknown"


def _get_cpu_model():
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            for line in f:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return platform.processor() or platform.machine()


def _load_thumb(path, w, h):
    if os.path.isfile(path):
        try:
            pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, w, h, False)
            return Gtk.Image.new_from_pixbuf(pb)
        except Exception:
            pass
    return load_icon("image-x-generic", min(w, h))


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
    col.set_size_request(620, -1)
    col.set_halign(Gtk.Align.FILL)
    col.set_hexpand(True)

    hdr = Gtk.Label(label=title, xalign=0)
    hdr.get_style_context().add_class("page-title")
    col.pack_start(hdr, False, False, 0)

    outer.pack_start(col, True, True, 0)
    scrolled.add(outer)
    return scrolled, col


class CrossingsApp(Gtk.Window):
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_title("Settings")
        self.set_default_size(1020, 660)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.get_style_context().add_class("crossings-win")
        self.connect("destroy", Gtk.main_quit)

        # Headerbar with centered search bar and explicit ─ □ ✕ controls
        hb = Gtk.HeaderBar()
        hb.set_show_close_button(True)
        hb.set_decoration_layout(":minimize,maximize,close")
        hb.get_style_context().add_class("crossings-hdr")
        self.set_titlebar(hb)

        title_lbl = Gtk.Label(label="Settings")
        title_lbl.set_margin_start(6)
        hb.pack_start(title_lbl)

        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Find a setting...")
        self.search_entry.get_style_context().add_class("hdr-search")
        self.search_entry.connect("search-changed", self._on_search)
        hb.set_custom_title(self.search_entry)

        # Main Split: Sidebar | Stack
        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        self.add(root)

        self.nav_buttons = {}
        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.stack.set_transition_duration(120)

        root.pack_start(self._build_sidebar(), False, False, 0)
        root.pack_start(self.stack, True, True, 0)

        # Build all pages
        self._build_home_page()
        self._build_display_page()
        self._build_sound_page()
        self._build_power_page()
        self._build_network_page()
        self._build_personalization_page()
        self._build_taskbar_page()
        self._build_privacy_page()
        self._build_about_page()

        self._select_page("home")

    def _build_sidebar(self):
        wrap = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        wrap.set_size_request(228, -1)
        wrap.get_style_context().add_class("nav-sidebar")

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        nav_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        scroll.add(nav_list)

        sections = [
            (None, [("home", "Home", "go-home-symbolic")]),
            ("Device", [
                ("display", "Display", "video-display-symbolic"),
                ("sound", "Sound & Audio", "audio-volume-high-symbolic"),
                ("power", "Power & Battery", "battery-good-symbolic"),
            ]),
            ("Connectivity", [
                ("network", "Network & Bluetooth", "network-wireless-symbolic"),
            ]),
            ("Appearance", [
                ("personalization", "Personalization", "applications-graphics-symbolic"),
                ("taskbar", "Taskbar & Desktop", "view-grid-symbolic"),
            ]),
            ("System", [
                ("privacy", "Privacy & Security", "security-high-symbolic"),
                ("about", "About VDE", "dialog-information-symbolic"),
            ]),
        ]

        for sec_title, items in sections:
            if sec_title:
                lbl = Gtk.Label(label=sec_title, xalign=0)
                lbl.get_style_context().add_class("nav-section")
                nav_list.pack_start(lbl, False, False, 0)
            for page_id, label, icon_name in items:
                btn = Gtk.Button()
                btn.get_style_context().add_class("nav-item")
                row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
                row.pack_start(load_icon(icon_name, 16, icon_name), False, False, 0)
                tl = Gtk.Label(label=label, xalign=0)
                tl.get_style_context().add_class("nav-item-label")
                row.pack_start(tl, True, True, 0)
                btn.add(row)
                btn.connect("clicked", lambda _b, pid=page_id: self._select_page(pid))
                nav_list.pack_start(btn, False, False, 0)
                self.nav_buttons[page_id] = (btn, label.lower())

        wrap.pack_start(scroll, True, True, 0)

        # User profile footer (OpenClaw style)
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        footer.get_style_context().add_class("sidebar-footer")
        footer.pack_start(load_icon("avatar-default", 20, "user-info"), False, False, 0)
        ulbl = Gtk.Label(label=getpass.getuser().capitalize(), xalign=0)
        ulbl.get_style_context().add_class("nav-item-label")
        footer.pack_start(ulbl, True, True, 0)
        wrap.pack_end(footer, False, False, 0)

        return wrap

    def _select_page(self, page_id):
        self.stack.set_visible_child_name(page_id)
        for pid, (btn, _) in self.nav_buttons.items():
            ctx = btn.get_style_context()
            if pid == page_id:
                ctx.add_class("active")
            else:
                ctx.remove_class("active")

    def _on_search(self, entry):
        q = entry.get_text().strip().lower()
        for pid, (btn, label) in self.nav_buttons.items():
            btn.set_visible(not q or q in label or q in pid)

    # ------------------------------------------------------------------
    # Pages
    # ------------------------------------------------------------------
    def _build_home_page(self):
        scrolled, col = _make_page_container("Home")

        # Device Banner
        banner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        banner.get_style_context().add_class("bento-card")
        banner.set_margin_bottom(14)

        wp_path = os.path.expanduser("~/.config/vde/wallpaper.png")
        if not os.path.isfile(wp_path):
            wp_path = os.path.join(ASSETS_DIR, "wallpapers", "default.png")
        banner.pack_start(_load_thumb(wp_path, 96, 56), False, False, 0)

        dev_info = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        dev_info.set_valign(Gtk.Align.CENTER)
        hn = Gtk.Label(label=socket.gethostname(), xalign=0)
        hn.get_style_context().add_class("bento-title")
        sub = Gtk.Label(label=f"Victorious Desktop Environment  •  RAM {_get_mem_summary()}", xalign=0)
        sub.get_style_context().add_class("row-sub")
        dev_info.pack_start(hn, False, False, 0)
        dev_info.pack_start(sub, False, False, 0)
        banner.pack_start(dev_info, True, True, 0)
        col.pack_start(banner, False, False, 0)

        # Two-column Bento Grid
        grid = Gtk.Grid(column_spacing=12, row_spacing=12, column_homogeneous=True)
        col.pack_start(grid, False, False, 0)

        # Left Bento: Recommended Settings
        rec_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        rec_card.get_style_context().add_class("bento-card")
        rt = Gtk.Label(label="Recommended settings", xalign=0)
        rt.get_style_context().add_class("bento-title")
        rs = Gtk.Label(label="Commonly used VDE controls", xalign=0)
        rs.get_style_context().add_class("bento-sub")
        rec_card.pack_start(rt, False, False, 0)
        rec_card.pack_start(rs, False, False, 0)

        for label, icon, target in (
            ("Display & Scaling", "video-display", "display"),
            ("Personalization & Glass", "applications-graphics", "personalization"),
            ("Sound & Output", "audio-volume-high", "sound"),
            ("Power & Sleep", "system-shutdown", "power"),
        ):
            lb = Gtk.Button()
            lb.get_style_context().add_class("link-row")
            r = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            r.pack_start(load_icon(icon, 16, icon), False, False, 0)
            r.pack_start(Gtk.Label(label=label, xalign=0), True, True, 0)
            r.pack_end(Gtk.Label(label="›"), False, False, 0)
            lb.add(r)
            lb.connect("clicked", lambda _b, pid=target: self._select_page(pid))
            rec_card.pack_start(lb, False, False, 0)
        grid.attach(rec_card, 0, 0, 1, 1)

        # Right Bento: Personalize your device
        pers_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        pers_card.get_style_context().add_class("bento-card")
        pt = Gtk.Label(label="Personalize your device", xalign=0)
        pt.get_style_context().add_class("bento-title")
        ps = Gtk.Label(label="Pick a wallpaper or surface material", xalign=0)
        ps.get_style_context().add_class("bento-sub")
        pers_card.pack_start(pt, False, False, 0)
        pers_card.pack_start(ps, False, False, 0)

        wp_grid = Gtk.Grid(column_spacing=6, row_spacing=6, column_homogeneous=True)
        for idx, (name, path) in enumerate(WALLPAPERS):
            tb = Gtk.Button()
            tb.get_style_context().add_class("wp-thumb-btn")
            tb.set_tooltip_text(name)
            tb.add(_load_thumb(path, 90, 52))
            tb.connect("clicked", lambda _b, p=path: self._apply_wallpaper(p))
            wp_grid.attach(tb, idx % 3, idx // 3, 1, 1)
        pers_card.pack_start(wp_grid, False, False, 0)

        mat_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        mat_row.pack_start(Gtk.Label(label="Surface material", xalign=0), True, True, 0)
        mat_row.pack_end(self._make_material_combo(), False, False, 0)
        pers_card.pack_start(mat_row, False, False, 0)
        grid.attach(pers_card, 1, 0, 1, 1)

        self.stack.add_named(scrolled, "home")

    def _build_display_page(self):
        scrolled, col = _make_page_container("Display")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Scale & layout"), False, False, 0)
        scale_combo = Gtk.ComboBoxText()
        for val, text in (("1.0", "100% (Native)"), ("1.25", "125%"), ("1.5", "150%"), ("2.0", "200%")):
            scale_combo.append(val, text)
        scale_combo.set_active(0)
        scale_combo.connect("changed", self._on_scale_changed)
        col.pack_start(_make_row("Display scale", "Adjust text, app, and UI scaling", scale_combo), False, False, 0)

        col.pack_start(_make_group_label("Brightness & color"), False, False, 0)
        bri = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 10, 100, 5)
        bri.set_size_request(200, -1)
        bri.set_value(85)
        bri.set_draw_value(False)
        bri.connect("value-changed", lambda s: subprocess.Popen(["brightnessctl", "set", f"{int(s.get_value())}%"]) if shutil.which("brightnessctl") else None)
        col.pack_start(_make_row("Brightness", "Adjust built-in display backlight", bri), False, False, 0)

        nl_sw = Gtk.Switch()
        nl_sw.connect("state-set", lambda _w, st: (subprocess.Popen(["sh", "-c", f"wlsunset -T {int(load_prefs().get('night_light_temp', 4000))} &" if st else "pkill -x wlsunset"]), False)[1])
        col.pack_start(_make_row("Night light", "Use warmer colors at night to reduce eye strain", nl_sw), False, False, 0)

        temp_combo = Gtk.ComboBoxText()
        cur_temp = str(prefs.get("night_light_temp", 4000))
        for i, (tval, tlbl) in enumerate((("3500", "Warm (3500K)"), ("4000", "Balanced (4000K)"), ("4500", "Mild (4500K)"))):
            temp_combo.append(tval, tlbl)
            if tval == cur_temp:
                temp_combo.set_active(i)
        temp_combo.connect("changed", lambda c: save_prefs({"night_light_temp": int(c.get_active_id() or 4000)}))
        col.pack_start(_make_row("Color temperature", "Warmth used when Night light is enabled", temp_combo), False, False, 0)

        self.stack.add_named(scrolled, "display")

    def _build_sound_page(self):
        scrolled, col = _make_page_container("Sound & Audio")

        # Read real current volume & mute state
        cur_vol = 75
        cur_mute = False
        sinks = []
        try:
            v_out = subprocess.check_output(["pactl", "get-sink-volume", "@DEFAULT_SINK@"], stderr=subprocess.DEVNULL, timeout=1).decode()
            if "/" in v_out:
                cur_vol = max(0, min(100, int(v_out.split("/")[1].strip().replace("%", ""))))
            m_out = subprocess.check_output(["pactl", "get-sink-mute", "@DEFAULT_SINK@"], stderr=subprocess.DEVNULL, timeout=1).decode()
            cur_mute = "yes" in m_out.lower()
            s_out = subprocess.check_output(["pactl", "list", "short", "sinks"], stderr=subprocess.DEVNULL, timeout=1).decode()
            for line in s_out.strip().splitlines():
                parts = line.split("\t")
                if len(parts) >= 2:
                    sinks.append(parts[1])
        except Exception:
            pass

        col.pack_start(_make_group_label("Output"), False, False, 0)
        if sinks:
            sink_combo = Gtk.ComboBoxText()
            for sname in sinks:
                sink_combo.append(sname, sname.replace("alsa_output.", "")[:36])
            sink_combo.set_active(0)
            sink_combo.connect("changed", lambda c: subprocess.Popen(["pactl", "set-default-sink", c.get_active_id()]) if c.get_active_id() else None)
            col.pack_start(_make_row("Output device", "Choose active speakers or headphones", sink_combo), False, False, 0)

        vol = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 5)
        vol.set_size_request(200, -1)
        vol.set_value(cur_vol)
        vol.set_draw_value(False)
        vol.connect(
            "value-changed",
            lambda s: subprocess.Popen(
                ["sh", "-c", f"pactl set-sink-volume @DEFAULT_SINK@ {int(s.get_value())}% 2>/dev/null || wpctl set-volume @DEFAULT_AUDIO_SINK@ {s.get_value()/100:.2f} 2>/dev/null"]
            ),
        )
        col.pack_start(_make_row("Master volume", "PipeWire / PulseAudio system output level", vol), False, False, 0)

        mute_sw = Gtk.Switch()
        mute_sw.set_active(cur_mute)
        mute_sw.connect("state-set", lambda _w, st: (subprocess.Popen(["sh", "-c", f"pactl set-sink-mute @DEFAULT_SINK@ {'1' if st else '0'} 2>/dev/null || wpctl set-mute @DEFAULT_AUDIO_SINK@ {'1' if st else '0'} 2>/dev/null"]), False)[1])
        col.pack_start(_make_row("Mute output", "Silence all desktop audio streams", mute_sw), False, False, 0)

        self.stack.add_named(scrolled, "sound")

    def _build_power_page(self):
        scrolled, col = _make_page_container("Power & Battery")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Performance & energy"), False, False, 0)
        prof_combo = Gtk.ComboBoxText()
        cur_prof = prefs.get("power_profile", "balanced")
        for i, (pid, lbl) in enumerate((("power-saver", "Power Saver"), ("balanced", "Balanced"), ("performance", "Performance"))):
            prof_combo.append(pid, lbl)
            if pid == cur_prof:
                prof_combo.set_active(i)
        prof_combo.connect("changed", self._on_power_profile_changed)
        col.pack_start(_make_row("Power mode", "Balance performance, fan noise, and battery life", prof_combo), False, False, 0)

        timeout_combo = Gtk.ComboBoxText()
        cur_to = str(prefs.get("screen_timeout", 15))
        for i, (val, lbl) in enumerate((("5", "5 minutes"), ("15", "15 minutes"), ("30", "30 minutes"), ("0", "Never"))):
            timeout_combo.append(val, lbl)
            if val == cur_to:
                timeout_combo.set_active(i)
        timeout_combo.connect("changed", lambda c: save_prefs({"screen_timeout": int(c.get_active_id() or 15)}))
        col.pack_start(_make_row("Screen turn-off timeout", "Automatically blank display after inactivity", timeout_combo), False, False, 0)

        self.stack.add_named(scrolled, "power")

    def _build_network_page(self):
        scrolled, col = _make_page_container("Network & Bluetooth")

        col.pack_start(_make_group_label("Wireless"), False, False, 0)
        wifi_sw = Gtk.Switch()
        wifi_sw.set_active(True)
        wifi_sw.connect("state-set", lambda _w, st: (subprocess.Popen(["nmcli", "radio", "wifi", "on" if st else "off"]) if shutil.which("nmcli") else None, False)[1])
        col.pack_start(_make_row("Wi-Fi", "Connect to wireless networks via NetworkManager", wifi_sw), False, False, 0)

        bt_sw = Gtk.Switch()
        bt_sw.connect("state-set", lambda _w, st: (subprocess.Popen(["bluetoothctl", "power", "on" if st else "off"]) if shutil.which("bluetoothctl") else None, False)[1])
        col.pack_start(_make_row("Bluetooth", "Discover and pair wireless headsets and controllers", bt_sw), False, False, 0)

        self.stack.add_named(scrolled, "network")

    def _build_personalization_page(self):
        scrolled, col = _make_page_container("Personalization")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Surface material & accent"), False, False, 0)
        col.pack_start(
            _make_row("Desktop material", "Switch live between Mica, Frosted Glass, or Solid Dark", self._make_material_combo()),
            False,
            False,
            0,
        )

        accent_combo = Gtk.ComboBoxText()
        cur_accent = prefs.get("accent", "#38bdf8")
        accents = (
            ("#38bdf8", "Electric Cyan"),
            ("#6366f1", "Mica Indigo"),
            ("#10b981", "Emerald"),
            ("#f43f5e", "Crimson Rose"),
            ("#f59e0b", "Amber Gold"),
        )
        for i, (hx, name) in enumerate(accents):
            accent_combo.append(hx, name)
            if hx.lower() == cur_accent.lower():
                accent_combo.set_active(i)
        accent_combo.connect("changed", lambda c: self._update_pref("accent", c.get_active_id() or "#38bdf8"))
        col.pack_start(_make_row("Accent color", "Highlight color for taskbar indicators, search, and active toggles", accent_combo), False, False, 0)

        col.pack_start(_make_group_label("Wallpaper"), False, False, 0)
        wp_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        wp_card.get_style_context().add_class("bento-card")
        wp_grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
        for idx, (name, path) in enumerate(WALLPAPERS):
            tb = Gtk.Button()
            tb.get_style_context().add_class("wp-thumb-btn")
            tb.set_tooltip_text(name)
            tb.add(_load_thumb(path, 150, 88))
            tb.connect("clicked", lambda _b, p=path: self._apply_wallpaper(p))
            wp_grid.attach(tb, idx % 3, idx // 3, 1, 1)
        wp_card.pack_start(wp_grid, False, False, 0)

        browse = Gtk.Button(label="Browse custom image...")
        browse.get_style_context().add_class("row-action-btn")
        browse.set_halign(Gtk.Align.START)
        browse.connect("clicked", self._on_browse_wallpaper)
        wp_card.pack_start(browse, False, False, 0)
        col.pack_start(wp_card, False, False, 0)

        self.stack.add_named(scrolled, "personalization")

    def _build_taskbar_page(self):
        scrolled, col = _make_page_container("Taskbar & Desktop")
        prefs = load_prefs()

        col.pack_start(_make_group_label("Taskbar layout"), False, False, 0)
        align_combo = Gtk.ComboBoxText()
        cur_align = prefs.get("taskbar_align", "center")
        for i, (aid, lbl) in enumerate((("center", "Center"), ("left", "Left"))):
            align_combo.append(aid, lbl)
            if aid == cur_align:
                align_combo.set_active(i)
        align_combo.connect("changed", lambda c: self._update_pref("taskbar_align", c.get_active_id() or "center"))
        col.pack_start(_make_row("Taskbar alignment", "Position pinned apps in the center or on the left", align_combo), False, False, 0)

        size_combo = Gtk.ComboBoxText()
        cur_h = str(prefs.get("taskbar_height", 48))
        for i, (val, lbl) in enumerate((("40", "Compact (40px)"), ("48", "Standard (48px)"), ("56", "Large (56px)"))):
            size_combo.append(val, lbl)
            if val == cur_h:
                size_combo.set_active(i)
        size_combo.connect("changed", lambda c: self._update_pref("taskbar_height", int(c.get_active_id() or 48)))
        col.pack_start(_make_row("Taskbar size", "Adjust taskbar height across the bottom edge", size_combo), False, False, 0)

        col.pack_start(_make_group_label("Clock & desktop"), False, False, 0)
        for key, title, sub in (
            ("show_desktop_icons", "Show desktop icons", "Display This PC, Recycle Bin, and ~/Desktop items on the home screen"),
            ("clock_24h", "Use 24-hour clock", "Display time in 24-hour format (14:30 instead of 2:30 PM)"),
            ("clock_seconds", "Show seconds in clock", "Include live seconds on the taskbar clock"),
            ("animations", "Overlay fade & slide animations", "Disable for instant zero-lag popups (recommended in VMs)"),
        ):
            sw = Gtk.Switch()
            sw.set_active(bool(prefs.get(key, False)))
            sw.connect("state-set", lambda _w, st, k=key: (self._update_pref(k, bool(st)), False)[1])
            col.pack_start(_make_row(title, sub, sw), False, False, 0)

        self.stack.add_named(scrolled, "taskbar")

    def _build_privacy_page(self):
        scrolled, col = _make_page_container("Privacy & Security")

        col.pack_start(_make_group_label("Telemetry & diagnostics"), False, False, 0)
        for title, sub, active in (
            ("Zero-telemetry mode", "No analytics, crash uploads, or background tracking daemons", True),
            ("Local-only app search", "App Launcher searches only installed local applications", True),
        ):
            sw = Gtk.Switch()
            sw.set_active(active)
            sw.set_sensitive(False)
            col.pack_start(_make_row(title, sub, sw), False, False, 0)

        self.stack.add_named(scrolled, "privacy")

    def _detect_compositor(self):
        for proc, label in (("wayfire", "Wayfire (GPU Acrylic Blur)"), ("Hyprland", "Hyprland Mode"), ("labwc", "Labwc (Fallback)")):
            if subprocess.call(["pgrep", "-x", proc], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
                return label
        return "Wayland"

    def _build_about_page(self):
        scrolled, col = _make_page_container("About VDE")

        col.pack_start(_make_group_label("Device specifications"), False, False, 0)
        for title, val in (
            ("Device name", socket.gethostname()),
            ("Processor", _get_cpu_model()),
            ("Memory", _get_mem_summary()),
            ("Kernel", f"{platform.system()} {platform.release()}"),
            ("Desktop Environment", f"Victorious Desktop Environment (VDE v3) on {self._detect_compositor()}"),
            ("License", "Vopple Public License (VPL) v2.0"),
        ):
            vl = Gtk.Label(label=val, xalign=1)
            vl.get_style_context().add_class("row-sub")
            col.pack_start(_make_row(title, None, vl), False, False, 0)

        self.stack.add_named(scrolled, "about")

    # ------------------------------------------------------------------
    # Handlers
    # ------------------------------------------------------------------
    def _make_material_combo(self):
        combo = Gtk.ComboBoxText()
        modes = (("mica", "Mica"), ("frosted", "Frosted Glass"), ("solid", "Solid Dark"))
        cur = get_material_mode()
        active_idx = 0
        for i, (mid, label) in enumerate(modes):
            combo.append(mid, label)
            if mid == cur:
                active_idx = i
        combo.set_active(active_idx)
        combo.connect("changed", self._on_material_changed)
        return combo

    def _update_pref(self, key, value):
        save_prefs({key: value})
        subprocess.Popen(["/usr/local/bin/vde-shell-ctl", "reload-prefs"], start_new_session=True)

    def _on_power_profile_changed(self, combo):
        prof = combo.get_active_id()
        if not prof:
            return
        save_prefs({"power_profile": prof})
        if shutil.which("powerprofilesctl"):
            subprocess.Popen(["powerprofilesctl", "set", prof], start_new_session=True)

    def _on_material_changed(self, combo):
        mode = combo.get_active_id()
        if mode:
            self._update_pref("material", mode)

    def _on_scale_changed(self, combo):
        val = combo.get_active_id()
        if val and shutil.which("wlr-randr"):
            subprocess.Popen(["wlr-randr", "--scale", val], start_new_session=True)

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
        subprocess.call(["pkill", "-9", "-x", "swaybg"])
        if shutil.which("swaybg"):
            subprocess.Popen(["swaybg", "-i", target, "-m", "fill"], start_new_session=True)
        subprocess.Popen(["/usr/local/bin/vde-shell-ctl", "reload-mica"], start_new_session=True)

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
