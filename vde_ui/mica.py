"""
VDE Wallpaper-Sampled Mica Backdrop Engine.
Creates true Windows 11-style Mica surfaces on Labwc with zero compositor overhead:
pre-blurs the active desktop wallpaper into a cached surface and paints the
screen-aligned blurred slice + dark tint + subtle 1px glass highlight via Cairo.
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


def _find_wallpaper():
    candidates = [
        os.path.expanduser("~/.config/vde/wallpaper.png"),
        os.path.join(ASSETS_DIR, "wallpapers", "default.png"),
        os.path.join(ASSETS_DIR, "wallpapers", "vde_default.png"),
        os.path.join(ASSETS_DIR, "wallpapers", "vde_mica_dark.png"),
    ]
    for path in candidates:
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
    """Caches a fast blurred version of the active wallpaper for Mica compositing."""

    _instance = None

    def __init__(self):
        self._surface = None
        self._mtime = 0.0
        self._path = None
        self._size = (0, 0)

    @classmethod
    def shared(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def invalidate(self):
        self._surface = None
        self._mtime = 0.0

    def get_surface(self):
        _, _, screen_w, screen_h = get_primary_geometry()
        wp = _find_wallpaper()
        if not wp:
            return None
        try:
            mtime = os.path.getmtime(wp)
        except OSError:
            return None

        if (
            self._surface is not None
            and wp == self._path
            and mtime == self._mtime
            and self._size == (screen_w, screen_h)
        ):
            return self._surface

        try:
            # Fast multi-pass downscale + upscale blur using GdkPixbuf (zero PIL/scipy dependency)
            # Downscaling to ~48px and bilinear-upscaling creates a smooth Gaussian-like Mica glow
            small_w = max(32, screen_w // 28)
            small_h = max(20, screen_h // 28)
            tiny = GdkPixbuf.Pixbuf.new_from_file_at_scale(wp, small_w, small_h, False)
            blurred = tiny.scale_simple(screen_w, screen_h, GdkPixbuf.InterpType.BILINEAR)
            surface = Gdk.cairo_surface_create_from_pixbuf(blurred, 1, None)
            self._surface = surface
            self._path = wp
            self._mtime = mtime
            self._size = (screen_w, screen_h)
            return surface
        except Exception:
            return None


def attach_mica(
    window,
    corner_radius=12,
    tint=(0.09, 0.09, 0.11, 0.80),
    border_rgba=(1.0, 1.0, 1.0, 0.14),
    anchor_hint="center",
):
    """
    Attach a Cairo draw handler to `window` that paints a Mica blurred wallpaper
    backdrop + translucent dark acrylic tint + crisp 1px glass border.
    Gracefully skips Cairo draw if python3-gi-cairo is unavailable (CSS handles styling).
    """
    if not HAS_GI_CAIRO:
        return
    backdrop = MicaBackdrop.shared()

    def _on_draw(widget, cr):
        alloc = widget.get_allocation()
        w, h = alloc.width, alloc.height
        if w <= 0 or h <= 0:
            return False

        cr.save()
        cr.set_operator(cairo.OPERATOR_SOURCE)
        cr.set_source_rgba(0, 0, 0, 0)
        cr.paint()

        _draw_rounded_rect(cr, 0.5, 0.5, w - 1, h - 1, corner_radius)
        cr.clip()

        cr.set_operator(cairo.OPERATOR_OVER)
        surf = backdrop.get_surface()
        if surf is not None:
            _, _, sw, sh = get_primary_geometry()
            if anchor_hint == "bottom":
                ox, oy = 0, sh - h
            elif anchor_hint == "bottom-center":
                ox, oy = (sw - w) // 2, sh - h - 56
            elif anchor_hint == "bottom-right":
                ox, oy = sw - w - 12, sh - h - 56
            else:
                ox, oy = (sw - w) // 2, (sh - h) // 2
            cr.set_source_surface(surf, -ox, -oy)
            cr.paint()

        # Dark Mica tint layer
        cr.set_source_rgba(*tint)
        cr.paint()
        cr.restore()

        # Subtle glass border
        if border_rgba:
            cr.save()
            _draw_rounded_rect(cr, 0.5, 0.5, w - 1, h - 1, corner_radius)
            cr.set_source_rgba(*border_rgba)
            cr.set_line_width(1.0)
            cr.stroke()
            cr.restore()

        # Propagate draw to child and return True so GTK's default CSS window
        # background renderer does not overwrite our Mica surface with transparent.
        child = widget.get_child()
        if child is not None:
            widget.propagate_draw(child, cr)
        return True

    window.connect("draw", _on_draw)
