"""
VDE Surface Material Engine — Full Mica, Frosted Glass (Acrylic), and Solid Dark.
Reads active material from ~/.config/vde/material.conf ('mica' | 'frosted' | 'solid')
and paints a screen-aligned blurred wallpaper backdrop + tint + top glass sheen + 1px border.
"""

import math
import os
import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf  # noqa: E402

from .theme import ASSETS_DIR, HAS_GI_CAIRO, get_primary_geometry  # noqa: E402

MATERIAL_CONF = os.path.expanduser("~/.config/vde/material.conf")

MATERIAL_PROFILES = {
    "mica": {
        "blur_divisor": 28,
        "tint": (0.09, 0.09, 0.12, 0.78),
        "sheen_top": (1.0, 1.0, 1.0, 0.06),
        "sheen_bot": (1.0, 1.0, 1.0, 0.00),
        "border": (1.0, 1.0, 1.0, 0.15),
    },
    "frosted": {
        "blur_divisor": 14,
        "tint": (0.10, 0.11, 0.15, 0.48),
        "sheen_top": (1.0, 1.0, 1.0, 0.15),
        "sheen_bot": (1.0, 1.0, 1.0, 0.03),
        "border": (1.0, 1.0, 1.0, 0.26),
    },
    "solid": {
        "blur_divisor": 32,
        "tint": (0.08, 0.08, 0.10, 0.96),
        "sheen_top": (1.0, 1.0, 1.0, 0.02),
        "sheen_bot": (1.0, 1.0, 1.0, 0.00),
        "border": (1.0, 1.0, 1.0, 0.12),
    },
}


def get_material_mode():
    try:
        if os.path.isfile(MATERIAL_CONF):
            mode = open(MATERIAL_CONF, "r", encoding="utf-8").read().strip().lower()
            if mode in MATERIAL_PROFILES:
                return mode
    except OSError:
        pass
    return "mica"


def set_material_mode(mode):
    mode = mode.strip().lower()
    if mode not in MATERIAL_PROFILES:
        mode = "mica"
    os.makedirs(os.path.dirname(MATERIAL_CONF), exist_ok=True)
    with open(MATERIAL_CONF, "w", encoding="utf-8") as f:
        f.write(mode + "\n")
    MicaBackdrop.shared().invalidate()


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


def _draw_rounded_rect(cr, x, y, w, h, r):
    if r <= 0:
        cr.rectangle(x, y, w, h)
        return
    r = min(r, w / 2.0, h / 2.0)
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2.0, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2.0)
    cr.arc(x + r, y + h - r, r, math.pi / 2.0, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3.0 * math.pi / 2.0)
    cr.close_path()


class MicaBackdrop:
    """Caches a fast blurred version of the active wallpaper for Mica / Frosted Glass."""

    _instance = None

    def __init__(self):
        self._surface = None
        self._key = None

    @classmethod
    def shared(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def invalidate(self):
        self._surface = None
        self._key = None

    def get_surface(self, blur_divisor=28):
        _, _, screen_w, screen_h = get_primary_geometry()
        wp = _find_wallpaper()
        if not wp:
            return None
        try:
            mtime = os.path.getmtime(wp)
        except OSError:
            return None

        key = (wp, mtime, screen_w, screen_h, blur_divisor)
        if self._surface is not None and self._key == key:
            return self._surface

        try:
            small_w = max(32, screen_w // blur_divisor)
            small_h = max(20, screen_h // blur_divisor)
            tiny = GdkPixbuf.Pixbuf.new_from_file_at_scale(wp, small_w, small_h, False)
            blurred = tiny.scale_simple(screen_w, screen_h, GdkPixbuf.InterpType.BILINEAR)
            surface = Gdk.cairo_surface_create_from_pixbuf(blurred, 1, None)
            self._surface = surface
            self._key = key
            return surface
        except Exception:
            return None


def attach_mica(
    window,
    corner_radius=12,
    tint=None,
    border_rgba=None,
    anchor_hint="center",
):
    """
    Attach a Cairo draw handler painting the active VDE Surface Material
    (Mica / Frosted Glass / Solid Dark) + top glass sheen + 1px luminous border.
    Gracefully skips Cairo draw if python3-gi-cairo is unavailable.
    """
    if not HAS_GI_CAIRO:
        return
    backdrop = MicaBackdrop.shared()

    def _on_draw(widget, cr):
        alloc = widget.get_allocation()
        w, h = alloc.width, alloc.height
        if w <= 0 or h <= 0:
            return False

        mode = get_material_mode()
        prof = MATERIAL_PROFILES.get(mode, MATERIAL_PROFILES["mica"])
        use_tint = tint if (tint is not None and mode == "mica") else prof["tint"]
        use_border = border_rgba if (border_rgba is not None and mode == "mica") else prof["border"]

        cr.save()
        cr.set_operator(cairo.OPERATOR_SOURCE)
        cr.set_source_rgba(0, 0, 0, 0)
        cr.paint()

        _draw_rounded_rect(cr, 0.5, 0.5, w - 1, h - 1, corner_radius)
        cr.clip()

        cr.set_operator(cairo.OPERATOR_OVER)
        if mode != "solid":
            surf = backdrop.get_surface(prof["blur_divisor"])
            if surf is not None:
                _, _, sw, sh = get_primary_geometry()
                if anchor_hint == "bottom":
                    ox, oy = 0, sh - h
                elif anchor_hint == "bottom-center":
                    ox, oy = (sw - w) // 2, sh - h - 58
                elif anchor_hint == "bottom-right":
                    ox, oy = sw - w - 10, sh - h - 58
                else:
                    ox, oy = (sw - w) // 2, (sh - h) // 2
                cr.set_source_surface(surf, -ox, -oy)
                cr.paint()

        # Material tint layer
        cr.set_source_rgba(*use_tint)
        cr.paint()

        # Subtle frosted top sheen gradient
        grad = cairo.LinearGradient(0, 0, 0, min(h, 90))
        grad.add_color_stop_rgba(0.0, *prof["sheen_top"])
        grad.add_color_stop_rgba(1.0, *prof["sheen_bot"])
        cr.set_source(grad)
        cr.paint()
        cr.restore()

        # Crisp luminous glass border
        if use_border:
            cr.save()
            _draw_rounded_rect(cr, 0.5, 0.5, w - 1, h - 1, corner_radius)
            cr.set_source_rgba(*use_border)
            cr.set_line_width(1.0)
            cr.stroke()
            cr.restore()

        child = widget.get_child()
        if child is not None:
            widget.propagate_draw(child, cr)
        return True

    window.connect("draw", _on_draw)
