"""
VDE UI Theme, Icon Scaling, RGBA Visual, and Layer-Shell Helpers.
Preloads libgtk-layer-shell before GTK initializes so Wayland Layer-Shell
anchoring works reliably in Python (PyGObject).
"""

import ctypes
import ctypes.util
import os

# CRITICAL: libgtk-layer-shell MUST be preloaded with RTLD_GLOBAL before gi/Gtk
# initializes Wayland surfaces, otherwise GtkLayerShell anchoring is ignored.
for _lib_name in (
    "libgtk-layer-shell.so.0",
    "/usr/lib/x86_64-linux-gnu/libgtk-layer-shell.so.0",
    "/usr/lib/aarch64-linux-gnu/libgtk-layer-shell.so.0",
    "/usr/lib64/libgtk-layer-shell.so.0",
    "/usr/lib/libgtk-layer-shell.so.0",
    ctypes.util.find_library("gtk-layer-shell"),
):
    if _lib_name:
        try:
            ctypes.CDLL(_lib_name, mode=ctypes.RTLD_GLOBAL)
            break
        except OSError:
            continue

import gi  # noqa: E402

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gtk, Gdk, GdkPixbuf  # noqa: E402

try:
    gi.require_version("GtkLayerShell", "0.1")
    from gi.repository import GtkLayerShell  # noqa: E402
    HAS_LAYER_SHELL = True
except Exception:
    GtkLayerShell = None
    HAS_LAYER_SHELL = False


def _resolve_assets_dir():
    if os.path.isdir("/usr/share/vde/assets"):
        return "/usr/share/vde/assets"
    local = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
    if os.path.isdir(local):
        return local
    return "/usr/share/vde/assets"


ASSETS_DIR = _resolve_assets_dir()

BASE_FLUENT_CSS = b"""
* {
    font-family: 'Segoe UI Variable Text', 'Segoe UI', 'Inter', 'Cantarell', sans-serif;
    color: #f4f4f5;
    -gtk-icon-style: regular;
}

tooltip {
    background-color: rgba(24, 24, 28, 0.96);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 8px;
    padding: 4px 10px;
}

tooltip label {
    color: #fafafa;
    font-size: 11px;
}

button.vde-flat {
    min-width: 0;
    min-height: 0;
    background: transparent;
    background-image: none;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 4px 6px;
    box-shadow: none;
    transition: all 0.15s ease;
}

button.vde-flat:hover {
    background-color: rgba(255, 255, 255, 0.10);
    border-color: rgba(255, 255, 255, 0.14);
}

button.vde-flat:active {
    background-color: rgba(255, 255, 255, 0.05);
}

button.vde-accent {
    min-width: 0;
    min-height: 28px;
    background-color: #0284c7;
    background-image: none;
    border: 1px solid #38bdf8;
    border-radius: 6px;
    padding: 4px 12px;
    color: #ffffff;
    font-weight: 600;
}

button.vde-accent:hover {
    background-color: #0369a1;
}
"""

_css_applied = False


def apply_vde_css(extra_css=b""):
    """Load base Fluent CSS at USER priority so it cleanly overrides global gtk.css."""
    global _css_applied
    screen = Gdk.Screen.get_default()
    if not screen:
        return
    if not _css_applied:
        base_provider = Gtk.CssProvider()
        base_provider.load_from_data(BASE_FLUENT_CSS)
        Gtk.StyleContext.add_provider_for_screen(
            screen, base_provider, Gtk.STYLE_PROVIDER_PRIORITY_USER
        )
        _css_applied = True
    if extra_css:
        provider = Gtk.CssProvider()
        provider.load_from_data(extra_css if isinstance(extra_css, bytes) else extra_css.encode("utf-8"))
        Gtk.StyleContext.add_provider_for_screen(
            screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1
        )


def enable_rgba(window):
    """Enable 32-bit RGBA visual so Cairo / CSS translucency renders properly."""
    screen = window.get_screen()
    if screen:
        visual = screen.get_rgba_visual()
        if visual:
            window.set_visual(visual)
            window.set_app_paintable(True)
            return True
    return False


def get_primary_geometry():
    """Return (x, y, width, height) of the primary monitor."""
    display = Gdk.Display.get_default()
    if display:
        mon = display.get_primary_monitor() or display.get_monitor(0)
        if mon:
            g = mon.get_geometry()
            return g.x, g.y, g.width, g.height
    screen = Gdk.Screen.get_default()
    if screen:
        g = screen.get_monitor_geometry(screen.get_primary_monitor())
        return g.x, g.y, g.width, g.height
    return 0, 0, 1280, 800


def setup_layer_shell(window, layer="top", anchors=(), margins=None, exclusive=False, keyboard="none"):
    """Configure Wayland GtkLayerShell if available; returns True if active."""
    if not HAS_LAYER_SHELL or GtkLayerShell is None:
        return False
    try:
        if hasattr(GtkLayerShell, "is_supported") and not GtkLayerShell.is_supported():
            return False
        GtkLayerShell.init_for_window(window)
        layer_map = {
            "background": GtkLayerShell.Layer.BACKGROUND,
            "bottom": GtkLayerShell.Layer.BOTTOM,
            "top": GtkLayerShell.Layer.TOP,
            "overlay": GtkLayerShell.Layer.OVERLAY,
        }
        GtkLayerShell.set_layer(window, layer_map.get(layer, GtkLayerShell.Layer.TOP))
        if exclusive:
            GtkLayerShell.auto_exclusive_zone_enable(window)

        kb_map = {
            "none": GtkLayerShell.KeyboardMode.NONE,
            "on_demand": GtkLayerShell.KeyboardMode.ON_DEMAND,
            "exclusive": GtkLayerShell.KeyboardMode.EXCLUSIVE,
        }
        GtkLayerShell.set_keyboard_mode(window, kb_map.get(keyboard, GtkLayerShell.KeyboardMode.NONE))

        edge_map = {
            "top": GtkLayerShell.Edge.TOP,
            "bottom": GtkLayerShell.Edge.BOTTOM,
            "left": GtkLayerShell.Edge.LEFT,
            "right": GtkLayerShell.Edge.RIGHT,
        }
        for edge_name in anchors:
            if edge_name in edge_map:
                GtkLayerShell.set_anchor(window, edge_map[edge_name], True)
        if margins:
            for edge_name, px in margins.items():
                if edge_name in edge_map:
                    GtkLayerShell.set_margin(window, edge_map[edge_name], int(px))
        return True
    except Exception:
        return False


def load_icon(icon_name, pixel_size=22, fallback_name=None):
    """
    Safely load an SVG/PNG from VDE assets (properly scaled via GdkPixbuf)
    or fall back to the active GTK icon theme.
    """
    candidates = [
        os.path.join(ASSETS_DIR, "icons", "glm", f"{icon_name}.svg"),
        os.path.join(ASSETS_DIR, "icons", f"{icon_name}.svg"),
        os.path.join(ASSETS_DIR, "icons", f"{icon_name}-dark.svg"),
        os.path.join(ASSETS_DIR, "icons", f"{icon_name}.png"),
    ]
    if fallback_name:
        candidates.extend([
            os.path.join(ASSETS_DIR, "icons", "glm", f"{fallback_name}.svg"),
            os.path.join(ASSETS_DIR, "icons", f"{fallback_name}.svg"),
            os.path.join(ASSETS_DIR, "icons", f"{fallback_name}-dark.svg"),
        ])

    for path in candidates:
        if os.path.isfile(path):
            try:
                pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, pixel_size, pixel_size, True)
                return Gtk.Image.new_from_pixbuf(pixbuf)
            except Exception:
                continue

    theme = Gtk.IconTheme.get_default()
    for name in (icon_name, fallback_name, "application-x-executable"):
        if name and theme and theme.has_icon(name):
            img = Gtk.Image.new_from_icon_name(name, Gtk.IconSize.LARGE_TOOLBAR)
            img.set_pixel_size(pixel_size)
            return img

    img = Gtk.Image.new_from_icon_name("application-x-executable", Gtk.IconSize.LARGE_TOOLBAR)
    img.set_pixel_size(pixel_size)
    return img
