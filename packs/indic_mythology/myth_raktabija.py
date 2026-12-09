"""myth_raktabija.py: Backward-compatible facade for Raktabija episode scenes and effects.

Implementation lives in `raktabija_scenes.py` so scene/effect edits merge cleanly without conflicts.
"""
from raktabija_scenes import *  # noqa: F401, F403
from raktabija_scenes import (  # noqa: F401
    _uid,
    _grad,
    _vgrad,
    _rad_glow,
    _vig,
    _cracks,
    _clay,
    _lotus,
    _pad,
    _flame,
    _bez,
    _stream,
    _burst,
    _shock,
    _svg_to_png_cairo,
)

if __name__ == "__main__":
    import sys
    render_sheet(sys.argv[1] if len(sys.argv) > 1 else "/tmp/rk")
