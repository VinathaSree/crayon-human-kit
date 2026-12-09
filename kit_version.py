#!/usr/bin/env python3
"""
kit_version.py — Single Version Source of Truth for Kit v146.0.0.

Zero-dependency leaf module exposing the canonical kit version string,
release codename, release date, structured version tuple, and helper accessor
so all kit modules, manifests, and QA gates report one consistent version.
"""

from __future__ import annotations

from typing import Any, Dict, Tuple

KIT_VERSION: str = "146.0.0"
KIT_CODENAME: str = "wave3_living_acting_and_track8_flagship_lock"
KIT_RELEASE_DATE: str = "2026-12-09"
KIT_VERSION_INFO: Tuple[int, int, int] = (146, 0, 0)
KIT_RELEASE_TAG: str = f"kit_v{KIT_VERSION}_{KIT_CODENAME}"


def get_version() -> str:
    """Return the canonical semantic version string for the animation kit."""
    return KIT_VERSION


USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Import kit_version as the single source of truth whenever a module, "
        "manifest, QA gate, or rendered SVG metadata block needs the current "
        "kit version or release codename."
    ),
    "key_exports": [
        "KIT_VERSION: canonical semantic version string ('146.0.0').",
        "KIT_CODENAME: canonical release codename string.",
        "KIT_RELEASE_DATE: canonical ISO release date string ('2026-12-09').",
        "KIT_VERSION_INFO: 3-tuple of ints (major, minor, patch).",
        "KIT_RELEASE_TAG: formatted release directory tag.",
        "get_version() -> str: accessor returning KIT_VERSION.",
    ],
    "constraints": (
        "Zero-dependency leaf module. Never import other kit modules from "
        "kit_version.py to guarantee an acyclic dependency graph."
    ),
}

__all__ = [
    "KIT_VERSION",
    "KIT_CODENAME",
    "KIT_RELEASE_DATE",
    "KIT_VERSION_INFO",
    "KIT_RELEASE_TAG",
    "get_version",
    "USAGE_NOTES",
]
