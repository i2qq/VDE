#!/usr/bin/env python3
"""
VDE v3 Hyper-Clean GTK4 Frosted-Glass Taskbar
- Native GTK4 + Gtk4LayerShell (anchored bottom, full width, exclusive zone)
- Real transparent Acrylic glass (blurred live by Wayfire / Hyprland Kawase shader)
- Zero boxes behind idle icons — bare crisp icons, subtle active tile + bottom accent pill
- Bare system tray (live Wi-Fi, Volume/Mute with scroll wheel, Battery) + 2-line clock
- Live-reloads ~/.config/vde/prefs.json automatically (alignment, height, clock, accent, material)
"""

import datetime
import glob
import os
import re
import signal
import subprocess
import sys

for _cand in (os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "/usr/share/vde"):
    if os.path.isdir(os.path.join(_cand, "vde_ui")) and _cand not in sys.path:
        sys.path.insert(0, _cand)

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Gtk4LayerShell", "1.0")
from gi.repository import Gtk, Gdk, GLib, Gio, Gtk4LayerShell

try:
    from vde_ui.prefs import load_prefs, PREFS_FILE
except Exception:
    PREFS_FILE = os.path.expanduser("~/.config/vde/prefs.json")

    def load_prefs():
        return {}

ASSETS_ICONS = "/usr/share/vde/assets/icons/glm"
if not os.path.isdir(ASSETS_ICONS):
    ASSETS_ICONS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets", "icons", "glm"))

ACCENT_MAP = {
    "cyan": "#38bdf8",
    "indigo": "#818cf8",
    "emerald": "#34d399",
    "rose": "#fb7185",
    "amber": "#fbbf24",
}

MATERIAL_BG = {
    "mica": "rgba(15, 21, 30, 0.56)",
    "frosted": "rgba(18, 25, 36, 0.42)",
    "solid": "rgba(16, 19, 25, 0.96)",
}

PINNED_APPS = [
    ("vde", "Start", "vde_logo", "__start__", None),
    ("crossminal", "Terminal", "terminal", "/usr/local/bin/crossminal", "crossminal"),
    ("crossmanager", "Files", "folder", "/usr/local/bin/crossmanager", "crossmanager"),
    ("crosspad", "Notepad", "notepad", "/usr/local/bin/crosspad", "crosspad"),
    ("crossings", "Settings", "settings", "/usr/local/bin/crossings", "crossings"),
    ("crossaint", "Paint", "paint", "/usr/local/bin/crossaint", "crossaint"),
    ("crossculator", "Calculator", "calculator", "/usr/local/bin/crossculator", "crossculator"),
    ("crossnip", "Snipping Tool", "snip", "/usr/local/bin/crossnip", "crossnip"),
]


def _make_css(accent_hex: str, material: str) -> bytes:
    bg = MATERIAL_BG.get(material, MATERIAL_BG["mica"])
    return f"""
window.vde-taskbar-win {{
    background-color: {bg};
    border-top: 1px solid rgba(255, 255, 255, 0.12);
    color: #f8fafc;
}}

/* Bare floating app buttons — ZERO boxes when idle */
button.tb-app {{
    min-width: 40px;
    min-height: 40px;
    padding: 0;
    margin: 2px 1px;
    border-radius: 6px;
    background: transparent;
    border: 1px solid transparent;
    box-shadow: none;
    transition: background-color 120ms ease, border-color 120ms ease;
}}

button.tb-app:hover {{
    background-color: rgba(255, 255, 255, 0.08);
    border-color: rgba(255, 255, 255, 0.06);
}}

button.tb-app:active {{
    background-color: rgba(255, 255, 255, 0.13);
}}

button.tb-app.running {{
    background-color: rgba(255, 255, 255, 0.05);
}}

.tb-pill {{
    min-height: 3px;
    min-width: 0px;
    border-radius: 99px;
    background-color: transparent;
    margin-top: 2px;
    transition: all 140ms ease;
}}

button.tb-app.running .tb-pill {{
    min-width: 14px;
    background-color: {accent_hex};
}}

/* Bare system tray & clock buttons — ZERO idle boxes */
button.tb-tray-btn {{
    min-width: 0;
    min-height: 34px;
    padding: 0 8px;
    margin: 2px 1px;
    border-radius: 6px;
    background: transparent;
    border: 1px solid transparent;
    box-shadow: none;
    transition: background-color 120ms ease;
}}

button.tb-tray-btn:hover {{
    background-color: rgba(255, 255, 255, 0.08);
}}

.tb-clock-time {{
    font-size: 12px;
    font-weight: 500;
    color: #f8fafc;
}}

.tb-clock-date {{
    font-size: 11px;
    color: rgba(248, 250, 252, 0.78);
}}

.tb-chevron {{
    font-size: 11px;
    color: rgba(248, 250, 252, 0.72);
}}
""".encode("utf-8")


def _load_app_icon(name: str, size: int = 24) -> Gtk.Image:
    parent_icons = os.path.dirname(ASSETS_ICONS)
    search_names = [name, "vde", "apps"] if name == "vde_logo" else [name]
    for base_dir in (ASSETS_ICONS, parent_icons):
        for nm in search_names:
            for ext in ("svg", "png"):
                cand = os.path.join(base_dir, f"{nm}.{ext}")
                if os.path.isfile(cand):
                    img = Gtk.Image.new_from_file(cand)
                    img.set_pixel_size(size)
                    return img
    fallback = {
        "vde_logo": "view-app-grid-symbolic",
        "apps": "view-app-grid-symbolic",
        "terminal": "utilities-terminal-symbolic",
        "folder": "system-file-manager-symbolic",
        "notepad": "accessories-text-editor-symbolic",
        "settings": "emblem-system-symbolic",
        "paint": "applications-graphics-symbolic",
        "calculator": "accessories-calculator-symbolic",
        "snip": "applets-screenshooter-symbolic",
    }.get(name, "application-x-executable-symbolic")
    img = Gtk.Image.new_from_icon_name(fallback)
    img.set_pixel_size(size)
    return img


def _get_volume_state():
    try:
        out_m = subprocess.check_output(["pactl", "get-sink-mute", "@DEFAULT_SINK@"], text=True, stderr=subprocess.DEVNULL, timeout=1)
        muted = "yes" in out_m.lower()
        out_v = subprocess.check_output(["pactl", "get-sink-volume", "@DEFAULT_SINK@"], text=True, stderr=subprocess.DEVNULL, timeout=1)
        m = re.search(r"(\d+)%", out_v)
        vol = int(m.group(1)) if m else 50
        return vol, muted
    except Exception:
        return 50, False


def _get_net_icon():
    try:
        for path in glob.glob("/sys/class/net/*/operstate"):
            iface = path.split("/")[-2]
            if iface == "lo":
                continue
            with open(path, "r", encoding="utf-8") as f:
                if f.read().strip() == "up":
                    if os.path.isdir(f"/sys/class/net/{iface}/wireless"):
                        return "network-wireless-signal-excellent-symbolic", f"Wi-Fi ({iface})"
                    return "network-wired-symbolic", f"Ethernet ({iface})"
    except Exception:
        pass
    return "network-offline-symbolic", "No internet access"


def _get_battery():
    try:
        for bat in sorted(glob.glob("/sys/class/power_supply/BAT*")):
            cap_p = os.path.join(bat, "capacity")
            st_p = os.path.join(bat, "status")
            if os.path.isfile(cap_p):
                cap = int(open(cap_p).read().strip())
                status = open(st_p).read().strip() if os.path.isfile(st_p) else ""
                charging = status.lower() == "charging"
                if charging:
                    icon = "battery-level-80-charging-symbolic"
                elif cap >= 80:
                    icon = "battery-level-100-symbolic"
                elif cap >= 40:
                    icon = "battery-level-50-symbolic"
                else:
                    icon = "battery-level-20-symbolic"
                return icon, f"Battery: {cap}% ({status})"
    except Exception:
        pass
    return None, None


class VDETaskbarApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.vde.taskbar", flags=Gio.ApplicationFlags.NON_UNIQUE)
        self.win = None
        self.css_provider = None
        self.prefs = load_prefs()
        self._prefs_mtime = self._stat_prefs()
        self.app_buttons = {}

    def _stat_prefs(self):
        try:
            return os.path.getmtime(PREFS_FILE)
        except OSError:
            return 0.0

    def do_activate(self):
        self.win = Gtk.ApplicationWindow(application=self)
        self.win.set_title("vde-taskbar")
        self.win.set_decorated(False)
        self.win.add_css_class("vde-taskbar-win")

        # Anchor to bottom via Gtk4LayerShell
        Gtk4LayerShell.init_for_window(self.win)
        Gtk4LayerShell.set_namespace(self.win, "vde-taskbar")
        Gtk4LayerShell.set_layer(self.win, Gtk4LayerShell.Layer.TOP)
        Gtk4LayerShell.set_anchor(self.win, Gtk4LayerShell.Edge.BOTTOM, True)
        Gtk4LayerShell.set_anchor(self.win, Gtk4LayerShell.Edge.LEFT, True)
        Gtk4LayerShell.set_anchor(self.win, Gtk4LayerShell.Edge.RIGHT, True)
        Gtk4LayerShell.auto_exclusive_zone_enable(self.win)

        # Apply CSS
        self.css_provider = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            self.css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

        # Main CenterBox: [left spacer] | [app icons] | [system tray + clock]
        self.root = Gtk.CenterBox()
        self.root.set_hexpand(True)
        self.win.set_child(self.root)

        self.apps_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=3)
        self.apps_box.set_valign(Gtk.Align.CENTER)

        for app_id, tooltip, icon_name, cmd, proc_name in PINNED_APPS:
            btn = Gtk.Button()
            btn.add_css_class("tb-app")
            btn.set_tooltip_text(tooltip)
            btn.set_focusable(False)

            col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
            col.set_valign(Gtk.Align.CENTER)
            col.set_halign(Gtk.Align.CENTER)
            col.append(_load_app_icon(icon_name, 22))
            pill = Gtk.Box()
            pill.add_css_class("tb-pill")
            pill.set_halign(Gtk.Align.CENTER)
            col.append(pill)
            btn.set_child(col)
            btn.connect("clicked", self._on_app_click, cmd)
            self.apps_box.append(btn)
            if proc_name:
                self.app_buttons[proc_name] = btn

        # Right System Tray (bare icons + 2-line clock)
        right_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=2)
        right_box.set_valign(Gtk.Align.CENTER)
        right_box.set_margin_end(8)

        # Tray group (Network + Volume + Battery) -> Quick Settings
        self.tray_btn = Gtk.Button()
        self.tray_btn.add_css_class("tb-tray-btn")
        self.tray_btn.set_focusable(False)
        tray_inner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        tray_inner.set_valign(Gtk.Align.CENTER)

        chev = Gtk.Label(label="⌃")
        chev.add_css_class("tb-chevron")
        tray_inner.append(chev)

        self.net_img = Gtk.Image.new_from_icon_name("network-wireless-signal-excellent-symbolic")
        self.net_img.set_pixel_size(15)
        tray_inner.append(self.net_img)

        self.vol_img = Gtk.Image.new_from_icon_name("audio-volume-medium-symbolic")
        self.vol_img.set_pixel_size(15)
        tray_inner.append(self.vol_img)

        self.bat_img = Gtk.Image.new_from_icon_name("battery-level-100-symbolic")
        self.bat_img.set_pixel_size(15)
        self.bat_img.set_visible(False)
        tray_inner.append(self.bat_img)

        self.tray_btn.set_child(tray_inner)
        self.tray_btn.connect("clicked", lambda _b: self._ctl("toggle-quicksettings"))

        # Mouse wheel on tray adjusts volume smoothly
        scroll = Gtk.EventControllerScroll.new(Gtk.EventControllerScrollFlags.VERTICAL)
        scroll.connect("scroll", self._on_vol_scroll)
        self.tray_btn.add_controller(scroll)
        right_box.append(self.tray_btn)

        # Bare 2-line Clock -> Calendar
        self.clock_btn = Gtk.Button()
        self.clock_btn.add_css_class("tb-tray-btn")
        self.clock_btn.set_focusable(False)
        clk_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        clk_box.set_valign(Gtk.Align.CENTER)
        self.lbl_time = Gtk.Label()
        self.lbl_time.add_css_class("tb-clock-time")
        self.lbl_time.set_halign(Gtk.Align.END)
        self.lbl_date = Gtk.Label()
        self.lbl_date.add_css_class("tb-clock-date")
        self.lbl_date.set_halign(Gtk.Align.END)
        clk_box.append(self.lbl_time)
        clk_box.append(self.lbl_date)
        self.clock_btn.set_child(clk_box)
        self.clock_btn.connect("clicked", lambda _b: self._ctl("toggle-calendar"))
        right_box.append(self.clock_btn)

        self.root.set_end_widget(right_box)
        self._apply_prefs()
        self._tick_clock()
        self._tick_status()

        GLib.timeout_add_seconds(1, self._tick_clock)
        GLib.timeout_add_seconds(2, self._tick_status)
        self.win.present()

    def _apply_prefs(self):
        self.prefs = load_prefs()
        height = int(self.prefs.get("taskbar_height", 48))
        align = self.prefs.get("taskbar_align", "center")
        accent = ACCENT_MAP.get(self.prefs.get("accent", "cyan"), "#38bdf8")
        material = self.prefs.get("material", "mica")

        self.css_provider.load_from_data(_make_css(accent, material))
        self.win.set_default_size(-1, height)
        self.root.set_size_request(-1, height)

        # Detach from previous slot cleanly before placing
        if self.root.get_start_widget() is self.apps_box:
            self.root.set_start_widget(None)
        if self.root.get_center_widget() is self.apps_box:
            self.root.set_center_widget(None)

        if align == "left":
            self.apps_box.set_margin_start(10)
            self.root.set_start_widget(self.apps_box)
        else:
            self.apps_box.set_margin_start(0)
            self.root.set_center_widget(self.apps_box)

    def _on_app_click(self, _btn, cmd):
        if cmd == "__start__":
            self._ctl("toggle-start")
        else:
            try:
                subprocess.Popen([cmd], start_new_session=True)
            except Exception:
                pass

    def _ctl(self, action):
        try:
            subprocess.Popen(["/usr/local/bin/vde-shell-ctl", action], start_new_session=True)
        except Exception:
            pass

    def _on_vol_scroll(self, _ctrl, _dx, dy):
        delta = "+5%" if dy < 0 else "-5%"
        try:
            subprocess.Popen(["pactl", "set-sink-volume", "@DEFAULT_SINK@", delta], start_new_session=True)
        except Exception:
            pass
        GLib.timeout_add(120, self._update_vol_once)
        return True

    def _update_vol_once(self):
        self._refresh_tray()
        return False

    def _tick_clock(self):
        now = datetime.datetime.now()
        use_24 = bool(self.prefs.get("clock_24h", False))
        show_sec = bool(self.prefs.get("clock_seconds", False))
        if use_24:
            fmt = "%H:%M:%S" if show_sec else "%H:%M"
        else:
            fmt = "%I:%M:%S %p" if show_sec else "%I:%M %p"
        self.lbl_time.set_text(now.strftime(fmt).lstrip("0"))
        self.lbl_date.set_text(now.strftime("%m/%d/%Y"))
        return True

    def _refresh_tray(self):
        net_icon, net_tip = _get_net_icon()
        self.net_img.set_from_icon_name(net_icon)

        vol, muted = _get_volume_state()
        if muted or vol == 0:
            v_icon = "audio-volume-muted-symbolic"
        elif vol < 35:
            v_icon = "audio-volume-low-symbolic"
        elif vol < 70:
            v_icon = "audio-volume-medium-symbolic"
        else:
            v_icon = "audio-volume-high-symbolic"
        self.vol_img.set_from_icon_name(v_icon)

        bat_icon, bat_tip = _get_battery()
        if bat_icon:
            self.bat_img.set_from_icon_name(bat_icon)
            self.bat_img.set_visible(True)
        else:
            self.bat_img.set_visible(False)

        tips = [net_tip, f"Volume: {'Muted' if muted else f'{vol}%'}"]
        if bat_tip:
            tips.append(bat_tip)
        self.tray_btn.set_tooltip_text("  •  ".join(tips))

    def _tick_status(self):
        # Live-reload prefs when changed in Settings
        mt = self._stat_prefs()
        if mt != self._prefs_mtime:
            self._prefs_mtime = mt
            self._apply_prefs()
            self._tick_clock()

        # Update running-app indicator pills
        try:
            ps_out = subprocess.check_output(["ps", "-eo", "args"], text=True, stderr=subprocess.DEVNULL, timeout=1)
        except Exception:
            ps_out = ""
        for proc_name, btn in self.app_buttons.items():
            running = proc_name in ps_out
            if running:
                btn.add_css_class("running")
            else:
                btn.remove_css_class("running")

        self._refresh_tray()
        return True


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    signal.signal(signal.SIGINT, lambda *_: sys.exit(0))
    app = VDETaskbarApp()
    app.run(None)


if __name__ == "__main__":
    main()
