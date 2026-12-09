"""Backward-compatible shim -> packs.indic_mythology.myth_motion_core."""
import importlib as _importlib, sys as _sys
_sys.modules[__name__] = _importlib.import_module("packs.indic_mythology.myth_motion_core")
