#!/usr/bin/env python3
"""
Crossnip — VDE Sleek Top-Center Floating Snipping Overlay
Compact frosted-glass capture bar (Rectangle, Fullscreen, 3s Delay, Close)
with instant Wayland clipboard copy + auto-save to ~/Pictures/Screenshots.
"""

import os
import shutil
import subprocess
import sys
from datetime import datetime

for _cand in (os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")), "/usr/share/vde"):
    if os.path.isdir(os.path.join(_cand, "vde_ui")) and _cand not in sys.path:
        sys.path.insert(0, _cand)

import gi  # noqa: E402

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GLib  # noqa: E402

try:
    from vde_ui import (
        animate_opacity,
        apply_vde_css,
        attach_mica,
        enable_rgba,
        get_primary_geometry,
        setup_layer_shell,
    )
    HAS_VDE_UI = True
except Exception:
    HAS_VDE_UI = False

SNIP_CSS = b"""
window.crossnip-bar {
    background-color: rgba(24, 24, 30, 0.92);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 12px;
}

.snip-bar-inner {
    padding: 6px 10px;
}

button.snip-mode-btn {
    min-width: 0;
    min-height: 0;
    background: transparent;
    background-image: none;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 7px 14px;
    color: #f4f4f5;
    font-size: 12px;
    font-weight: 500;
    box-shadow: none;
    transition: all 0.14s ease;
}

button.snip-mode-btn:hover {
    background-color: rgba(255, 255, 255, 0.11);
    border-color: rgba(255, 255, 255, 0.16);
}

button.snip-mode-btn.primary {
    background-color: rgba(56, 189, 248, 0.18);
    border-color: rgba(56, 189, 248, 0.45);
    color: #e0f2fe;
}

button.snip-mode-btn.primary:hover {
    background-color: rgba(56, 189, 248, 0.30);
}

button.snip-close-btn {
    min-width: 0;
    min-height: 0;
    background: transparent;
    background-image: none;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 7px 11px;
    color: #a1a1aa;
    font-size: 12px;
    font-weight: 600;
    box-shadow: none;
}

button.snip-close-btn:hover {
    background-color: #c42b1c;
    color: #ffffff;
}

.snip-sep {
    background-color: rgba(255, 255, 255, 0.12);
    min-width: 1px;
    margin: 4px 4px;
}
"""


def _screenshots_dir():
    d = os.path.expanduser("~/Pictures/Screenshots")
    os.makedirs(d, exist_ok=True)
    return d


def _notify(title, body):
    if shutil.which("notify-send"):
        subprocess.Popen(["notify-send", "-a", "Crossnip", title, body], start_new_session=True)


def _copy_to_clipboard(filepath):
    if shutil.which("wl-copy") and os.path.isfile(filepath):
        try:
            with open(filepath, "rb") as f:
                subprocess.Popen(["wl-copy", "--type", "image/png"], stdin=f, start_new_session=True)
        except OSError:
            pass


def _capture(mode):
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    out_path = os.path.join(_screenshots_dir(), f"VDE_Snip_{ts}.png")

    if not shutil.which("grim"):
        _notify("Crossnip", "Install 'grim' and 'slurp' for Wayland capture.")
        return

    try:
        if mode == "rect":
            if not shutil.which("slurp"):
                subprocess.run(["grim", out_path], check=True)
            else:
                # Sleek dark backdrop + crisp cyan Fluent border (#38bdf8)
                res = subprocess.run(
                    ["slurp", "-b", "#090b1077", "-c", "#38bdf8ff", "-w", "2"],
                    capture_output=True,
                    text=True,
                )
                geom = res.stdout.strip()
                if res.returncode != 0 or not geom:
                    return
                subprocess.run(["grim", "-g", geom, out_path], check=True)
        elif mode == "full":
            subprocess.run(["grim", out_path], check=True)
        elif mode == "delay":
            subprocess.run(["sleep", "3"], check=False)
            subprocess.run(["grim", out_path], check=True)

        if os.path.isfile(out_path):
            _copy_to_clipboard(out_path)
            _notify("Snip Captured", f"Copied to clipboard & saved to {os.path.basename(out_path)}")
    except Exception as e:
        _notify("Crossnip Error", str(e))


class CrossnipBar(Gtk.Window):
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_title("crossnip")
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.get_style_context().add_class("crossnip-bar")

        if HAS_VDE_UI:
            enable_rgba(self)
            attach_mica(self, corner_radius=12, anchor_hint="center")
            layered = setup_layer_shell(
                self,
                layer="overlay",
                anchors=("top",),
                margins={"top": 14},
                keyboard="on_demand",
            )
            if not layered:
                x, y, w, _ = get_primary_geometry()
                self.move(x + (w - 390) // 2, y + 18)

        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        row.get_style_context().add_class("snip-bar-inner")
        self.add(row)

        buttons = [
            ("⬚  Rectangle", "rect", True, "Drag a crisp rectangular selection"),
            ("🖥  Fullscreen", "full", False, "Capture entire screen immediately"),
            ("⏱  3s Delay", "delay", False, "Capture full screen after 3 seconds"),
        ]
        for label, mode, is_primary, tip in buttons:
            btn = Gtk.Button(label=label)
            btn.get_style_context().add_class("snip-mode-btn")
            if is_primary:
                btn.get_style_context().add_class("primary")
            btn.set_tooltip_text(tip)
            btn.connect("clicked", self._on_capture, mode)
            row.pack_start(btn, False, False, 0)

        sep = Gtk.Box()
        sep.get_style_context().add_class("snip-sep")
        row.pack_start(sep, False, False, 2)

        close_btn = Gtk.Button(label="✕")
        close_btn.get_style_context().add_class("snip-close-btn")
        close_btn.set_tooltip_text("Cancel (Esc)")
        close_btn.connect("clicked", lambda *_: Gtk.main_quit())
        row.pack_start(close_btn, False, False, 0)

        self.connect("key-press-event", self._on_key)

    def _on_key(self, _w, event):
        if event.keyval == Gdk.KEY_Escape:
            Gtk.main_quit()
            return True
        return False

    def _on_capture(self, _btn, mode):
        self.hide()
        while Gtk.events_pending():
            Gtk.main_iteration()
        GLib.timeout_add(160, lambda: (_capture(mode), Gtk.main_quit(), False)[2])


def main():
    if HAS_VDE_UI:
        apply_vde_css(SNIP_CSS)
    else:
        prov = Gtk.CssProvider()
        prov.load_from_data(SNIP_CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_USER
        )

    GLib.set_prgname("crossnip")
    GLib.set_application_name("Crossnip")
    win = CrossnipBar()
    win.show_all()
    win.present()
    if HAS_VDE_UI:
        animate_opacity(win, 0.0, 1.0, 120)
    Gtk.main()


if __name__ == "__main__":
    main()
