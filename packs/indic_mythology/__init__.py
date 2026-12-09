"""Indic Mythology IP Pack (Kit v118.0.0).

Decouples all 59 Indic mythology characters, deities, scenes, temples, crowds,
vahanas, celestial weapons, and divine VFX modules into an isolated pack while
preserving full backward compatibility via module-identity-preserving root shims.
"""
from __future__ import annotations

import importlib
from pathlib import Path
from types import ModuleType
from typing import Any, Dict, List

PACK_ID: str = "indic_mythology"
PACK_VERSION: str = "118.0.0"

_CORE_MYTH_MODULES: List[str] = [
    "myth_arch_kit",
    "myth_asura",
    "myth_backdrops",
    "myth_battle",
    "myth_beings",
    "myth_cards",
    "myth_cast",
    "myth_court_extra",
    "myth_deva",
    "myth_devi",
    "myth_ds_elements",
    "myth_ds_fight",
    "myth_ds_props",
    "myth_ds_scenes",
    "myth_ds_thrones",
    "myth_ep2",
    "myth_fx_motion",
    "myth_gods",
    "myth_indra",
    "myth_kubera",
    "myth_motion",
    "myth_motion_core",
    "myth_motion_episodes",
    "myth_raktabija",
    "myth_regalia",
    "myth_rk_scenes",
    "myth_shakti",
    "myth_thrones",
    "myth_vahana",
    "mythic_env_impact_fx",
]

_STORY_ASSET_MODULES: List[str] = [
    "animal_head_human_studio",
    "birdseye_temples_cities",
    "daksha_yagna_scenes",
    "ganga_stream_fx",
    "horde_and_goddess_arms_fx",
    "mahabharata_day1_assets",
    "page_transitions_mythology",
    "raktabija_scenes",
    "reclining_sati_and_lying_bodies",
    "saree_kick_drape_fx",
    "shiva_jata_hair_studio",
    "war_crowd_engine",
]

_WEAPONS_VFX_MODULES: List[str] = [
    "anime_fx_divine",
    "anime_fx_divine_storms_and_barriers",
    "arrow_chariot_aerial_duel_fx",
    "birdseye_vahana_flight_40_60",
    "celestial_flight",
    "chakra_front_fx",
    "mace_seismic_fx",
    "nagapasha_fx",
    "pushpaka_vimana_fx",
    "shastra_vidya_martial_arts",
    "trident_360_combat",
    "vahana_combat",
    "vahana_motion",
    "vajra_sky_storm_fx",
    "weapon_blunt_vajra",
    "weapon_chakra",
    "weapon_sacred",
]

PACK_MODULES: List[str] = sorted(
    _CORE_MYTH_MODULES + _STORY_ASSET_MODULES + _WEAPONS_VFX_MODULES
)
_PACK_MODULE_SET = frozenset(PACK_MODULES)


def load_module(name: str) -> ModuleType:
    """Load and return a module from the Indic Mythology pack by its short name."""
    clean = name[:-3] if name.endswith(".py") else name
    if clean not in _PACK_MODULE_SET:
        raise ValueError(
            f"Unknown module {name!r} for pack {PACK_ID!r}. "
            f"Expected one of {len(PACK_MODULES)} registered pack modules."
        )
    return importlib.import_module(f"packs.{PACK_ID}.{clean}")


def get_pack_manifest() -> Dict[str, Any]:
    """Return a structured manifest describing this IP pack."""
    pack_root = Path(__file__).resolve().parent
    return {
        "pack_id": PACK_ID,
        "pack_version": PACK_VERSION,
        "module_count": len(PACK_MODULES),
        "modules": list(PACK_MODULES),
        "categories": {
            "core_myth": sorted(_CORE_MYTH_MODULES),
            "story_assets": sorted(_STORY_ASSET_MODULES),
            "weapons_vfx": sorted(_WEAPONS_VFX_MODULES),
        },
        "pack_root": str(pack_root),
    }


__all__ = [
    "PACK_ID",
    "PACK_VERSION",
    "PACK_MODULES",
    "load_module",
    "get_pack_manifest",
]
