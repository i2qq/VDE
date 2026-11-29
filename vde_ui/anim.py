"""
VDE Smooth 60fps Easing Animation Helpers (GLib frame-timed).
"""

import time
from gi.repository import GLib

from .theme import HAS_LAYER_SHELL, GtkLayerShell


def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def animate_opacity(window, start=0.0, end=1.0, duration_ms=160, on_done=None):
    """Smoothly fade a GTK window's opacity."""
    t0 = time.monotonic()
    dur = max(0.01, duration_ms / 1000.0)
    window.set_opacity(start)

    def _tick():
        p = (time.monotonic() - t0) / dur
        if p >= 1.0:
            window.set_opacity(end)
            if on_done:
                on_done()
            return False
        val = start + (end - start) * ease_out_cubic(p)
        window.set_opacity(val)
        return True

    GLib.timeout_add(16, _tick)


def animate_layer_margin(window, edge_name, start_px, end_px, duration_ms=170, on_done=None):
    """Smoothly slide a GtkLayerShell overlay into place (no-op if LayerShell unavailable)."""
    if not HAS_LAYER_SHELL or GtkLayerShell is None:
        if on_done:
            on_done()
        return

    edge_map = {
        "top": GtkLayerShell.Edge.TOP,
        "bottom": GtkLayerShell.Edge.BOTTOM,
        "left": GtkLayerShell.Edge.LEFT,
        "right": GtkLayerShell.Edge.RIGHT,
    }
    edge = edge_map.get(edge_name)
    if edge is None:
        if on_done:
            on_done()
        return

    t0 = time.monotonic()
    dur = max(0.01, duration_ms / 1000.0)
    GtkLayerShell.set_margin(window, edge, int(start_px))

    def _tick():
        p = (time.monotonic() - t0) / dur
        if p >= 1.0:
            GtkLayerShell.set_margin(window, edge, int(end_px))
            if on_done:
                on_done()
            return False
        cur = int(start_px + (end_px - start_px) * ease_out_cubic(p))
        GtkLayerShell.set_margin(window, edge, cur)
        return True

    GLib.timeout_add(16, _tick)
