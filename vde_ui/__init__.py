"""VDE UI Engine — Shared Fluent Dark Mica, Icon, Layer-Shell & Animation Toolkit."""

from .theme import (
    ASSETS_DIR,
    HAS_GI_CAIRO,
    apply_vde_css,
    enable_rgba,
    load_icon,
    setup_layer_shell,
    get_primary_geometry,
)
from .mica import MicaBackdrop, attach_mica, get_material_mode, set_material_mode
from .prefs import load_prefs, save_prefs, get_pref
from .anim import animate_opacity, animate_layer_margin, ease_out_cubic

__all__ = [
    "ASSETS_DIR",
    "apply_vde_css",
    "enable_rgba",
    "load_icon",
    "setup_layer_shell",
    "get_primary_geometry",
    "MicaBackdrop",
    "attach_mica",
    "animate_opacity",
    "animate_layer_margin",
    "ease_out_cubic",
]
