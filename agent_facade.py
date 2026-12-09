#!/usr/bin/env python3
"""
Phase 1.1 Thin Agent Facade (12-Tool CLI + MCP Stdio Server) for Kit v115.0.0.

Exposes a compact 12-tool JSON Schema contract (<= 15,000 bytes / <= 4,000 tokens)
over both CLI (`--list-tools --json`, `<tool_name> --input ... --json`) and
pure-stdlib JSON-RPC 2.0 MCP stdio (`--mcp-stdio`).

All heavy or sibling-built modules (`kit_registry`, `high_detail_backdrop_router`,
`anime_dsl`, `continuity_solver`, `content_cache`, `otio_timeline`, `cv2`, `PIL`)
are strictly lazy-imported inside handler functions.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

KIT_ROOT = Path(__file__).resolve().parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

try:
    from kit_version import KIT_VERSION as _KIT_VERSION_SSOT

    KIT_VERSION: str = str(_KIT_VERSION_SSOT)
except Exception:
    KIT_VERSION = "133.0.0"

SERVER_NAME = f"kit-v{KIT_VERSION.split('.')[0]}-anime-facade"
MCP_PROTOCOL_VERSION = "2024-11-05"


# ---------------------------------------------------------------------------
# 12-Tool Compact JSON Schema Contract (strictly <= 15,000 bytes / <= 4,000 tok)
# ---------------------------------------------------------------------------

TOOLS_SCHEMA: List[Dict[str, Any]] = [
    {
        "name": "catalog_search",
        "description": "Progressive search over kit_registry and MODULE_INDEX.json; returns compact top-k matches.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "domain": {
                    "type": "string",
                    "description": "Domain filter: cast, set, fx, motion, voice, or all.",
                },
                "query": {"type": "string", "description": "Search keywords."},
                "top_k": {"type": "integer", "default": 10, "minimum": 1, "maximum": 50},
            },
            "required": ["domain", "query"],
        },
    },
    {
        "name": "cast_register_character",
        "description": "Persist deterministic character identity hash into episode state manifest.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "character_id": {"type": "string"},
                "rig_pack_id": {"type": "string"},
                "voice_profile": {"type": "string", "default": ""},
                "default_wardrobe": {"type": "string", "default": ""},
                "manifest_path": {"type": "string", "default": ".episode_state.json"},
            },
            "required": ["character_id", "rig_pack_id"],
        },
    },
    {
        "name": "scene_create_set",
        "description": "Register scene set spec and validate env_preset against backdrop router and registry.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "scene_id": {"type": "string"},
                "env_preset": {"type": "string"},
                "color_script": {
                    "type": ["string", "object"],
                    "description": "Color mood preset name or color-script object.",
                },
                "multiplane_depth": {"type": "integer", "default": 3, "minimum": 1, "maximum": 8},
                "manifest_path": {"type": "string", "default": ".episode_state.json"},
            },
            "required": ["scene_id", "env_preset", "color_script"],
        },
    },
    {
        "name": "audio_synthesize_dialogue",
        "description": "Validate dialogue lines, compute 24fps durations, and emit 3-shape kuchipaku scaffold.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "scene_id": {"type": "string"},
                "lines": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "speaker_id": {"type": "string"},
                            "text": {"type": "string"},
                            "language": {"type": "string"},
                            "emotion": {"type": "string"},
                            "wav_path": {"type": "string"},
                        },
                        "required": ["speaker_id", "text"],
                    },
                },
                "fps": {"type": "integer", "default": 24, "minimum": 1, "maximum": 120},
            },
            "required": ["scene_id", "lines"],
        },
    },
    {
        "name": "episode_validate_blocking",
        "description": "Validate EpisodeSpec/SceneSpec schema and 180-deg continuity via anime_dsl and continuity_solver.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "episode_spec": {"type": "object", "description": "Typed EpisodeSpec or SceneSpec JSON."},
            },
            "required": ["episode_spec"],
        },
    },
    {
        "name": "shot_preview_animatic",
        "description": "Render fast 2fps PIL layout schematic and actor/ground bounds diagnostics in <1s.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "shot_id": {"type": "string"},
                "shot_spec": {"type": "object"},
                "out_dir": {"type": "string", "default": ".animatics"},
            },
            "required": ["shot_id", "shot_spec"],
        },
    },
    {
        "name": "shot_render",
        "description": "Check 16-hex content cache; return hit, dry-run plan, or ShotBeat render output.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "shot_id": {"type": "string"},
                "shot_spec": {"type": "object"},
                "scene_spec": {"type": ["object", "null"], "default": None},
                "mode": {
                    "type": "string",
                    "default": "legacy_resvg",
                    "enum": ["legacy_resvg", "gpu_25d", "blender_npr", "hybrid_sakuga"],
                },
                "cache_dir": {"type": "string", "default": ".shot_cache"},
                "dry_run": {"type": "boolean", "default": False},
                "resolution": {"type": ["array", "null"], "items": {"type": "integer"}, "default": None},
                "fps": {"type": ["integer", "null"], "default": None},
            },
            "required": ["shot_id", "shot_spec"],
        },
    },
    {
        "name": "shot_inspect_qa",
        "description": "Run Tier-1 QA checks (cv2 optical flow freeze/jitter, black/white pixels, bounds).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "shot_id": {"type": "string"},
                "video_or_frames_path": {"type": ["string", "null"], "default": None},
                "style_profile": {"type": ["string", "null"], "default": None},
                "shot_spec": {"type": ["object", "null"], "default": None},
            },
            "required": ["shot_id"],
        },
    },
    {
        "name": "shot_patch",
        "description": "Apply RFC-6902 JSON Patch ops to shot_spec, re-validate, and compute old/new cache keys.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "shot_id": {"type": "string"},
                "shot_spec": {"type": "object"},
                "patch_ops": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "op": {"type": "string", "enum": ["replace", "add", "remove", "move", "copy", "test"]},
                            "path": {"type": "string"},
                            "value": {},
                            "from": {"type": "string"},
                        },
                        "required": ["op", "path"],
                    },
                },
                "scene_spec": {"type": ["object", "null"], "default": None},
                "cache_dir": {"type": "string", "default": ".shot_cache"},
            },
            "required": ["shot_id", "shot_spec", "patch_ops"],
        },
    },
    {
        "name": "timeline_build_otio",
        "description": "Build OpenTimelineIO (.otio) editorial timeline with 24fps RationalTime and xfade schedule.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "episode_id": {"type": "string"},
                "clips": {"type": "array", "items": {"type": "object"}},
                "transitions": {"type": ["array", "null"], "default": None},
                "audio_tracks": {"type": ["object", "array", "null"], "default": None},
                "out_path": {"type": ["string", "null"], "default": None},
                "fps": {"type": "integer", "default": 24, "minimum": 1, "maximum": 120},
            },
            "required": ["episode_id", "clips"],
        },
    },
    {
        "name": "episode_master_export",
        "description": "Build FFmpeg master filtergraph (xfade, sidechain ducking, loudnorm, libass) and optionally run.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "otio_path": {"type": "string"},
                "delivery_profile": {
                    "type": "string",
                    "default": "youtube_14lufs",
                    "enum": ["youtube_14lufs", "web_16lufs", "broadcast_23lufs"],
                },
                "subtitle_ass": {"type": ["string", "null"], "default": None},
                "dry_run": {"type": "boolean", "default": True},
            },
            "required": ["otio_path"],
        },
    },
    {
        "name": "cache_status_and_prune",
        "description": "Inspect content-addressed shot cache stats and optionally prune orphaned artifacts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "cache_dir": {"type": "string", "default": ".shot_cache"},
                "active_keys": {"type": ["array", "null"], "items": {"type": "string"}, "default": None},
                "dry_run": {"type": "boolean", "default": True},
            },
            "required": [],
        },
    },
]


# ---------------------------------------------------------------------------
# Internal Helpers (Pure Stdlib)
# ---------------------------------------------------------------------------

def _ensure_kit_root_on_path() -> None:
    root_str = str(KIT_ROOT)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)


def _canonical_json(obj: Any) -> str:
    """Serialize deterministically; reject non-deterministic Python sets."""
    def _reject_set(val: Any) -> Any:
        if isinstance(val, (set, frozenset)):
            raise TypeError("Sets are non-deterministic and disallowed in canonical hashing")
        raise TypeError(f"Object of type {type(val).__name__} is not JSON serializable")
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=_reject_set)


def _sha256_hex16(payload: Any) -> str:
    return hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()[:16]


def _to_jsonable(obj: Any) -> Any:
    if hasattr(obj, "model_dump") and callable(obj.model_dump):
        return obj.model_dump()
    if hasattr(obj, "dict") and callable(obj.dict):
        return obj.dict()
    if isinstance(obj, Path):
        return str(obj)
    if isinstance(obj, (tuple, list)):
        return [_to_jsonable(x) for x in obj]
    if isinstance(obj, dict):
        return {str(k): _to_jsonable(v) for k, v in obj.items()}
    if hasattr(obj, "__dict__") and not isinstance(obj, type):
        return {k: _to_jsonable(v) for k, v in vars(obj).items() if not k.startswith("_")}
    return obj


def _load_manifest(manifest_path: str) -> Dict[str, Any]:
    path = Path(manifest_path)
    if path.exists():
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            return data
    return {"kit_version": KIT_VERSION, "characters": {}, "scenes": {}}


def _save_manifest(manifest_path: str, data: Dict[str, Any]) -> str:
    path = Path(manifest_path)
    if path.parent and str(path.parent) not in ("", "."):
        path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    with tmp_path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, sort_keys=True, ensure_ascii=False)
    os.replace(tmp_path, path)
    return str(path.resolve())


def _compute_shot_cache_key(
    shot_id: str,
    shot_spec: Dict[str, Any],
    scene_spec: Optional[Dict[str, Any]] = None,
    mode: str = "legacy_resvg",
    stage: str = "shot_render",
    extra_assets: Optional[Dict[str, str]] = None,
    resolution: Optional[Tuple[int, int]] = None,
    fps: Optional[int] = None,
) -> Tuple[str, bool]:
    """Compute 16-hex shot cache key via content_cache.compute_shot_cache_key if available."""
    _ensure_kit_root_on_path()
    _sc_dict = dict(scene_spec) if isinstance(scene_spec, dict) else {}
    _sc_res = _sc_dict.pop("resolution", None)
    _sc_fps = _sc_dict.pop("fps", None)
    scene_hash = _sha256_hex16(_sc_dict)
    asset_hashes: Dict[str, str] = {"scene_spec": scene_hash}
    if resolution is not None and len(resolution) >= 2:
        eff_res = (int(resolution[0]), int(resolution[1]))
    elif _sc_res is not None and len(_sc_res) >= 2:
        eff_res = (int(_sc_res[0]), int(_sc_res[1]))
    else:
        eff_res = (640, 360)
    if fps is not None:
        eff_fps = int(fps)
    elif _sc_fps is not None:
        eff_fps = int(_sc_fps)
    else:
        eff_fps = 12
    asset_hashes["resolution"] = f"{int(eff_res[0])}x{int(eff_res[1])}"
    asset_hashes["fps"] = str(eff_fps)
    if extra_assets:
        for k, v in extra_assets.items():
            asset_hashes[str(k)] = str(v)
    try:
        import content_cache  # type: ignore

        key = content_cache.compute_shot_cache_key(
            stage=stage,
            renderer_version=f"{KIT_VERSION}:{mode}",
            shot_spec={"shot_id": shot_id, **shot_spec},
            asset_hashes=asset_hashes,
        )
        return str(key)[:16], True
    except ImportError:
        pass
    payload = {
        "stage": stage,
        "renderer_version": f"{KIT_VERSION}:{mode}",
        "shot_spec": {"shot_id": shot_id, **shot_spec},
        "asset_hashes": asset_hashes,
    }
    return _sha256_hex16(payload), False


def _decode_json_pointer(path: str) -> List[str]:
    if path == "":
        return []
    if not path.startswith("/"):
        raise ValueError(f"Invalid JSON Pointer (must start with '/'): {path!r}")
    return [tok.replace("~1", "/").replace("~0", "~") for tok in path.split("/")[1:]]


def apply_json_patch(doc: Any, patch_ops: List[Dict[str, Any]]) -> Any:
    """Apply RFC-6902 JSON Patch operations (replace, add, remove, move, copy, test) to a deep copy."""
    if not isinstance(patch_ops, list):
        raise ValueError("patch_ops must be a list of RFC-6902 operation dicts")
    target = copy.deepcopy(doc)

    def _resolve_parent(root: Any, tokens: List[str]) -> Tuple[Any, str]:
        if not tokens:
            raise ValueError("Cannot resolve parent of root pointer ''")
        cur = root
        for tok in tokens[:-1]:
            if isinstance(cur, list):
                idx = int(tok)
                if idx < 0 or idx >= len(cur):
                    raise ValueError(f"Array index out of range: {idx}")
                cur = cur[idx]
            elif isinstance(cur, dict):
                if tok not in cur:
                    raise ValueError(f"Missing object key in path: {tok!r}")
                cur = cur[tok]
            else:
                raise ValueError(f"Cannot traverse non-container at token {tok!r}")
        return cur, tokens[-1]

    def _get_value(root: Any, pointer: str) -> Any:
        tokens = _decode_json_pointer(pointer)
        if not tokens:
            return root
        parent, leaf = _resolve_parent(root, tokens)
        if isinstance(parent, list):
            return parent[int(leaf)]
        if isinstance(parent, dict) and leaf in parent:
            return parent[leaf]
        raise ValueError(f"Pointer not found: {pointer!r}")

    for idx_op, op_obj in enumerate(patch_ops):
        if not isinstance(op_obj, dict) or "op" not in op_obj or "path" not in op_obj:
            raise ValueError(f"Patch op #{idx_op} must have 'op' and 'path'")
        op = op_obj["op"]
        path = op_obj["path"]
        tokens = _decode_json_pointer(path)

        if op == "add":
            if "value" not in op_obj:
                raise ValueError(f"Patch 'add' at {path!r} missing 'value'")
            val = copy.deepcopy(op_obj["value"])
            if not tokens:
                target = val
            else:
                parent, leaf = _resolve_parent(target, tokens)
                if isinstance(parent, list):
                    if leaf == "-":
                        parent.append(val)
                    else:
                        i = int(leaf)
                        if i < 0 or i > len(parent):
                            raise ValueError(f"Array index out of range for add: {i}")
                        parent.insert(i, val)
                elif isinstance(parent, dict):
                    parent[leaf] = val
                else:
                    raise ValueError(f"Cannot add into non-container at {path!r}")

        elif op == "replace":
            if "value" not in op_obj:
                raise ValueError(f"Patch 'replace' at {path!r} missing 'value'")
            val = copy.deepcopy(op_obj["value"])
            if not tokens:
                target = val
            else:
                parent, leaf = _resolve_parent(target, tokens)
                if isinstance(parent, list):
                    i = int(leaf)
                    if i < 0 or i >= len(parent):
                        raise ValueError(f"Array index out of range for replace: {i}")
                    parent[i] = val
                elif isinstance(parent, dict):
                    if leaf not in parent:
                        raise ValueError(f"Key {leaf!r} does not exist for replace at {path!r}")
                    parent[leaf] = val
                else:
                    raise ValueError(f"Cannot replace in non-container at {path!r}")

        elif op == "remove":
            if not tokens:
                raise ValueError("Cannot remove root document")
            parent, leaf = _resolve_parent(target, tokens)
            if isinstance(parent, list):
                i = int(leaf)
                if i < 0 or i >= len(parent):
                    raise ValueError(f"Array index out of range for remove: {i}")
                parent.pop(i)
            elif isinstance(parent, dict):
                if leaf not in parent:
                    raise ValueError(f"Key {leaf!r} does not exist for remove at {path!r}")
                del parent[leaf]
            else:
                raise ValueError(f"Cannot remove from non-container at {path!r}")

        elif op == "move":
            src = op_obj.get("from")
            if not isinstance(src, str):
                raise ValueError(f"Patch 'move' at {path!r} missing 'from'")
            val = copy.deepcopy(_get_value(target, src))
            target = apply_json_patch(target, [{"op": "remove", "path": src}, {"op": "add", "path": path, "value": val}])

        elif op == "copy":
            src = op_obj.get("from")
            if not isinstance(src, str):
                raise ValueError(f"Patch 'copy' at {path!r} missing 'from'")
            val = copy.deepcopy(_get_value(target, src))
            target = apply_json_patch(target, [{"op": "add", "path": path, "value": val}])

        elif op == "test":
            if "value" not in op_obj:
                raise ValueError(f"Patch 'test' at {path!r} missing 'value'")
            actual = _get_value(target, path)
            if actual != op_obj["value"]:
                raise ValueError(f"Patch 'test' failed at {path!r}: expected {op_obj['value']!r}, got {actual!r}")

        else:
            raise ValueError(f"Unsupported RFC-6902 op: {op!r}")

    return target


# ---------------------------------------------------------------------------
# VFX Discovery Helper (Kit v131.0.0)
# ---------------------------------------------------------------------------

_NATIVE_VFX_TOKENS: Tuple[str, ...] = (
    "speedlines",
    "yutapon_debris",
    "divine_aura",
    "arrow_volley",
    "clash_sparks",
    "water_cascade",
    "water_cascade_sky",
    "impact_frame",
    "impact_flash",
    "arrow_release",
)


def list_available_vfx() -> List[str]:
    """Return all usable VFX tokens (native EpisodeStudio tokens + bridged SVG VFX if present)."""
    _ensure_kit_root_on_path()
    tokens: List[str] = list(_NATIVE_VFX_TOKENS)
    seen = set(tokens)
    try:
        import svg_vfx_overlay_bridge  # type: ignore

        bridge_fn = getattr(svg_vfx_overlay_bridge, "list_supported_vfx_tokens", None)
        if callable(bridge_fn):
            for tok in bridge_fn() or []:
                norm = str(tok).strip().lower()
                if norm and norm not in seen:
                    seen.add(norm)
                    tokens.append(norm)
    except Exception:
        pass
    return tokens


# ---------------------------------------------------------------------------
# Tool 1: catalog_search
# ---------------------------------------------------------------------------

_DOMAIN_CATEGORY_MAP: Dict[str, List[str]] = {
    "cast": ["character", "characters", "cast", "rig", "anatomy", "face", "wardrobe", "myth"],
    "set": ["scene", "scenes", "backdrop", "set", "env", "camera", "background"],
    "fx": ["fx", "vfx", "sakuga", "effect", "combat", "lighting", "shader"],
    "motion": ["motion", "pose", "rig", "kinetic", "choreography", "animation", "walk"],
    "voice": ["audio", "voice", "tts", "sfx", "narration", "caption", "dialogue"],
    "all": [],
}


def catalog_search(domain: str, query: str, top_k: int = 10) -> Dict[str, Any]:
    """Progressive disclosure search over kit_registry.search() and MODULE_INDEX.json."""
    top_k = max(1, min(int(top_k), 50))
    dom = str(domain if domain is not None else "all").strip().lower() or "all"
    q = str(query if query is not None else "").strip()
    q_tokens = [t for t in re.split(r"[\s_\-/]+", q.lower()) if t]
    domain_hints = _DOMAIN_CATEGORY_MAP.get(dom, [dom] if dom and dom != "all" else [])

    results: List[Dict[str, Any]] = []
    seen: set = set()

    # 1. Lazy-load kit_registry.search()
    registry_error: Optional[str] = None
    try:
        _ensure_kit_root_on_path()
        import kit_registry  # type: ignore

        reg_hits = kit_registry.search(q, category=None, limit=max(top_k * 3, 20))
        for item in reg_hits or []:
            if not isinstance(item, dict):
                continue
            sym = str(item.get("symbol", item.get("name", "")))
            mod = str(item.get("module", ""))
            cat = str(item.get("category", ""))
            sig = str(item.get("signature", ""))[:140]
            score = 10
            hay = f"{sym} {mod} {cat}".lower()
            if domain_hints and any(h in hay for h in domain_hints):
                score += 5
            if q.lower() in sym.lower():
                score += 4
            key = ("registry", mod, sym)
            if key in seen:
                continue
            seen.add(key)
            results.append({
                "source": "kit_registry",
                "id": f"{mod}.{sym}" if mod and sym else (sym or mod),
                "symbol": sym,
                "module": mod,
                "category": cat,
                "signature": sig,
                "_score": score,
            })
    except Exception as exc:
        registry_error = str(exc)

    # 2. Lazy-load MODULE_INDEX.json
    index_path = KIT_ROOT / "MODULE_INDEX.json"
    if index_path.exists():
        try:
            with index_path.open("r", encoding="utf-8") as fh:
                idx_data = json.load(fh)
            modules = idx_data.get("modules", []) if isinstance(idx_data, dict) else idx_data
            for entry in modules:
                if not isinstance(entry, dict):
                    continue
                mod = str(entry.get("module", ""))
                cat = str(entry.get("category", ""))
                summary = str(entry.get("summary", ""))
                funcs = entry.get("top_public_functions", []) or []
                blob = f"{mod} {cat} {summary} {' '.join(map(str, funcs))}".lower()

                token_hits = sum(1 for t in q_tokens if t in blob) if q_tokens else 1
                if q_tokens and token_hits == 0:
                    continue
                score = token_hits * 4
                if q.lower() in mod.lower():
                    score += 6
                if domain_hints and any(h in f"{cat} {mod}".lower() for h in domain_hints):
                    score += 4
                key = ("module_index", mod, "")
                if key in seen:
                    continue
                seen.add(key)
                results.append({
                    "source": "MODULE_INDEX",
                    "id": mod,
                    "module": mod,
                    "category": cat,
                    "status": entry.get("status", "unknown"),
                    "top_functions": funcs[:5],
                    "summary": summary[:160],
                    "_score": score,
                })
        except Exception:
            pass

    results.sort(key=lambda r: (-r["_score"], r["id"]))
    trimmed = [{k: v for k, v in r.items() if k != "_score"} for r in results[:top_k]]

    out: Dict[str, Any] = {
        "ok": True,
        "domain": dom,
        "query": q,
        "top_k": top_k,
        "count": len(trimmed),
        "results": trimmed,
    }
    if registry_error:
        out["registry_warning"] = registry_error
    return out


# ---------------------------------------------------------------------------
# Tool 2: cast_register_character
# ---------------------------------------------------------------------------

def cast_register_character(
    character_id: str,
    rig_pack_id: str,
    voice_profile: str = "",
    default_wardrobe: str = "",
    manifest_path: str = ".episode_state.json",
) -> Dict[str, Any]:
    """Persist deterministic character identity hash into episode state manifest."""
    if not character_id or not isinstance(character_id, str):
        return {"ok": False, "error": "character_id must be a non-empty string"}
    if not rig_pack_id or not isinstance(rig_pack_id, str):
        return {"ok": False, "error": "rig_pack_id must be a non-empty string"}

    identity_payload = {
        "character_id": character_id,
        "rig_pack_id": rig_pack_id,
        "voice_profile": voice_profile or "",
        "default_wardrobe": default_wardrobe or "",
    }
    identity_hash = _sha256_hex16(identity_payload)
    record = {**identity_payload, "identity_hash": identity_hash}

    manifest = _load_manifest(manifest_path)
    manifest.setdefault("characters", {})[character_id] = record
    saved_path = _save_manifest(manifest_path, manifest)

    return {
        "ok": True,
        "character_id": character_id,
        "identity_hash": identity_hash,
        "record": record,
        "manifest_path": saved_path,
    }


# ---------------------------------------------------------------------------
# Tool 3: scene_create_set
# ---------------------------------------------------------------------------

def scene_create_set(
    scene_id: str,
    env_preset: str,
    color_script: Any,
    multiplane_depth: int = 3,
    manifest_path: str = ".episode_state.json",
) -> Dict[str, Any]:
    """Register scene set spec and validate env_preset against backdrop router / registry."""
    if not scene_id:
        return {"ok": False, "error": "scene_id must be a non-empty string"}
    if not env_preset:
        return {"ok": False, "error": "env_preset must be a non-empty string"}

    resolved_preset = env_preset
    preset_validated = False
    validation_source = "none"
    available_presets: List[str] = []

    _ensure_kit_root_on_path()

    try:
        import high_detail_backdrop_router as hdbr  # type: ignore

        if hasattr(hdbr, "list_high_detail_presets"):
            available_presets = list(hdbr.list_high_detail_presets())
        if hasattr(hdbr, "resolve_high_detail_preset"):
            try:
                resolved_preset = hdbr.resolve_high_detail_preset(env_preset)
                preset_validated = True
                validation_source = "high_detail_backdrop_router"
            except KeyError:
                pass
    except Exception:
        pass

    if not preset_validated:
        try:
            import kit_registry  # type: ignore

            if hasattr(kit_registry, "get_scene_preset"):
                try:
                    sp = kit_registry.get_scene_preset(env_preset)
                    if sp:
                        preset_validated = True
                        validation_source = "kit_registry"
                except Exception:
                    pass
            if not preset_validated and hasattr(kit_registry, "search"):
                hits = kit_registry.search(env_preset, limit=5)
                if any(env_preset.lower() in str(h.get("symbol", "")).lower() for h in hits or []):
                    preset_validated = True
                    validation_source = "kit_registry.search"
        except Exception:
            pass

    set_payload = {
        "scene_id": scene_id,
        "env_preset": env_preset,
        "resolved_preset": resolved_preset,
        "color_script": color_script,
        "multiplane_depth": int(multiplane_depth),
    }
    set_hash = _sha256_hex16(set_payload)
    record = {
        **set_payload,
        "preset_validated": preset_validated,
        "validation_source": validation_source,
        "set_hash": set_hash,
    }

    manifest = _load_manifest(manifest_path)
    manifest.setdefault("scenes", {})[scene_id] = record
    saved_path = _save_manifest(manifest_path, manifest)

    gpu_adapter: Dict[str, Any]
    try:
        import remote_gpu_adapters as rga  # type: ignore

        prompt_desc = (
            f"Multiplane anime set '{resolved_preset}' (preset={env_preset}, color_script={color_script})"
        )
        gpu_adapter = rga.ComfyUIBackdropAdapter().generate_multiplane_set(
            scene_id=scene_id,
            prompt=prompt_desc,
            env_preset=resolved_preset,
            multiplane_depth=int(multiplane_depth),
        )
    except Exception as exc:
        gpu_adapter = {
            "backend": "procedural_cpu_fallback",
            "remote_endpoint": None,
            "fallback_reason": str(exc),
            "scene_id": scene_id,
            "env_preset": resolved_preset,
            "multiplane_depth": int(multiplane_depth),
            "layers": [],
        }

    return {
        "ok": True,
        "scene_id": scene_id,
        "env_preset": env_preset,
        "resolved_preset": resolved_preset,
        "preset_validated": preset_validated,
        "validation_source": validation_source,
        "available_presets": available_presets,
        "set_hash": set_hash,
        "record": record,
        "manifest_path": saved_path,
        "gpu_adapter": gpu_adapter,
    }


# ---------------------------------------------------------------------------
# Tool 4: audio_synthesize_dialogue
# ---------------------------------------------------------------------------

def _measure_wav_duration(wav_path: str) -> Optional[float]:
    p = Path(wav_path)
    if not p.exists() or not p.is_file():
        return None
    try:
        with wave.open(str(p), "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate()
            if rate > 0:
                return frames / float(rate)
    except Exception:
        return None
    return None


def _estimate_line_duration_sec(text: str) -> float:
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    if not cleaned:
        return 0.5
    chars = len(re.sub(r"\s+", "", cleaned))
    words = len(cleaned.split())
    est = max(chars / 14.0, words / 2.6, 0.6)
    return round(est, 3)


def _build_kuchipaku_track(
    speaker_id: str,
    text: str,
    start_frame: int,
    duration_frames: int,
    step_frames: int = 2,
) -> List[Dict[str, Any]]:
    """Build deterministic 3-shape Japanese kuchipaku (closed/half_open/wide_open) on 2s."""
    vowels = set("aeiouAEIOUāīūēōअआइईउऊएऐओऔािीुूेैोौ")
    chars = [c for c in (text or "") if not c.isspace()]
    track: List[Dict[str, Any]] = []
    if duration_frames <= 0:
        return track
    num_steps = max(1, math.ceil(duration_frames / step_frames))
    for i in range(num_steps):
        f_start = start_frame + i * step_frames
        f_end = min(start_frame + duration_frames, f_start + step_frames)
        if i == num_steps - 1 or not chars:
            shape = "closed"
        else:
            ch = chars[(i * len(chars)) // max(1, num_steps)]
            if ch in ",.;:!?\u0964":
                shape = "closed"
            elif ch in vowels:
                shape = "wide_open"
            else:
                shape = "half_open"
        track.append({
            "speaker_id": speaker_id,
            "start_frame": f_start,
            "end_frame": f_end,
            "mouth_shape": shape,
        })
    return track


def _kuchipaku_frames_to_intervals(
    speaker_id: str,
    frame_dicts: List[Dict[str, Any]],
    start_frame: int,
    duration_frames: int,
) -> List[Dict[str, Any]]:
    """Convert per-frame dicts from ``facial_acting_director.build_kuchipaku_track``
    into run-length encoded interval dicts matching the facade JSON schema."""
    if duration_frames <= 0 or not frame_dicts:
        return []
    valid_shapes = {"closed", "half_open", "wide_open"}
    states: List[str] = []
    for i in range(duration_frames):
        if i < len(frame_dicts):
            st = str(frame_dicts[i].get("kuchipaku_state") or "closed")
            states.append(st if st in valid_shapes else "closed")
        else:
            states.append("closed")
    intervals: List[Dict[str, Any]] = []
    run_start = 0
    run_shape = states[0]
    for i in range(1, len(states)):
        if states[i] != run_shape:
            intervals.append({
                "speaker_id": speaker_id,
                "start_frame": start_frame + run_start,
                "end_frame": start_frame + i,
                "mouth_shape": run_shape,
            })
            run_start = i
            run_shape = states[i]
    intervals.append({
        "speaker_id": speaker_id,
        "start_frame": start_frame + run_start,
        "end_frame": start_frame + len(states),
        "mouth_shape": run_shape,
    })
    return intervals


def audio_synthesize_dialogue(
    scene_id: str,
    lines: List[Dict[str, Any]],
    fps: int = 24,
) -> Dict[str, Any]:
    """Validate dialogue lines, compute exact 24fps durations, and generate 3-shape kuchipaku scaffold."""
    if not scene_id:
        return {"ok": False, "error": "scene_id must be a non-empty string"}
    if not isinstance(lines, list) or len(lines) == 0:
        return {"ok": False, "error": "lines must be a non-empty list of dialogue dicts"}

    fps = max(1, int(fps))
    clips: List[Dict[str, Any]] = []
    kuchipaku_track: List[Dict[str, Any]] = []
    cursor_frame = 0

    for idx, line in enumerate(lines):
        if not isinstance(line, dict):
            return {"ok": False, "error": f"Line #{idx} must be an object"}
        speaker_id = str(line.get("speaker_id", "")).strip()
        text = str(line.get("text", "")).strip()
        if not speaker_id or not text:
            return {"ok": False, "error": f"Line #{idx} requires non-empty 'speaker_id' and 'text'"}

        wav_path = line.get("wav_path") or line.get("audio_path")
        wav_dur = _measure_wav_duration(str(wav_path)) if wav_path else None
        if wav_dur is not None:
            dur_sec = wav_dur
            timing_source = "wav_exact"
        else:
            dur_sec = _estimate_line_duration_sec(text)
            timing_source = "syllable_char_estimate"

        dur_frames = max(1, int(round(dur_sec * fps)))
        exact_sec = round(dur_frames / float(fps), 4)
        start_f = cursor_frame
        end_f = start_f + dur_frames
        cursor_frame = end_f

        line_kuchipaku: Optional[List[Dict[str, Any]]] = None
        if wav_path and os.path.isfile(str(wav_path)):
            try:
                _ensure_kit_root_on_path()
                import facial_acting_director  # type: ignore

                raw_frames = facial_acting_director.build_kuchipaku_track(str(wav_path), fps=fps)
                if raw_frames:
                    line_kuchipaku = _kuchipaku_frames_to_intervals(
                        speaker_id=speaker_id,
                        frame_dicts=raw_frames,
                        start_frame=start_f,
                        duration_frames=dur_frames,
                    )
            except Exception:
                line_kuchipaku = None

        if line_kuchipaku and (len(line_kuchipaku) >= 2 or not text.strip() or dur_frames <= 4):
            kuchipaku_track.extend(line_kuchipaku)
        else:
            kuchipaku_track.extend(_build_kuchipaku_track(speaker_id, text, start_f, dur_frames, step_frames=2))
        clips.append({
            "line_index": idx,
            "speaker_id": speaker_id,
            "text": text,
            "language": line.get("language", "en"),
            "emotion": line.get("emotion", "neutral"),
            "wav_path": wav_path,
            "timing_source": timing_source,
            "start_frame": start_f,
            "end_frame": end_f,
            "duration_frames": dur_frames,
            "duration_sec": exact_sec,
        })

    return {
        "ok": True,
        "scene_id": scene_id,
        "fps": fps,
        "line_count": len(clips),
        "total_frames": cursor_frame,
        "total_duration_sec": round(cursor_frame / float(fps), 4),
        "clips": clips,
        "kuchipaku_track": kuchipaku_track,
    }


# ---------------------------------------------------------------------------
# Tool 5: episode_validate_blocking
# ---------------------------------------------------------------------------

def episode_validate_blocking(episode_spec: Dict[str, Any]) -> Dict[str, Any]:
    """Lazy-import anime_dsl & continuity_solver and return structured ValidationReport JSON."""
    if not isinstance(episode_spec, dict):
        return {
            "ok": False,
            "passed": False,
            "violations": [{"shot_id": "", "rule": "schema", "severity": "error", "detail": "episode_spec must be a dict"}],
        }

    _ensure_kit_root_on_path()
    try:
        import anime_dsl  # type: ignore
        import continuity_solver  # type: ignore
    except ImportError as exc:
        return {
            "ok": False,
            "passed": False,
            "error": f"Required validation modules unavailable: {exc}",
        }

    try:
        if "scenes" in episode_spec:
            parsed = anime_dsl.EpisodeSpec.model_validate(episode_spec)
            report = continuity_solver.validate_episode_blocking(parsed)
        elif "shots" in episode_spec:
            parsed = anime_dsl.SceneSpec.model_validate(episode_spec)
            report = continuity_solver.validate_scene_blocking(parsed)
        else:
            return {
                "ok": False,
                "passed": False,
                "violations": [
                    {
                        "shot_id": "",
                        "rule": "schema",
                        "severity": "error",
                        "detail": "episode_spec must contain 'scenes' (EpisodeSpec) or 'shots' (SceneSpec)",
                    }
                ],
            }
    except Exception as exc:
        return {
            "ok": True,
            "passed": False,
            "violations": [{"shot_id": "", "rule": "dsl_schema", "severity": "error", "detail": str(exc)}],
            "resolved_prop_states": {},
        }

    report_dict = _to_jsonable(report)
    if isinstance(report_dict, dict):
        report_dict["ok"] = True
        return report_dict
    return {"ok": True, "passed": False, "report": report_dict}


# ---------------------------------------------------------------------------
# Tool 6: shot_preview_animatic
# ---------------------------------------------------------------------------

def _extract_actors_for_animatic(shot_spec: Dict[str, Any], ground_y: int) -> List[Dict[str, Any]]:
    """Support both anime_dsl (primary_actor/secondary_actor) and generic actors list."""
    out: List[Dict[str, Any]] = []
    if "primary_actor" in shot_spec and isinstance(shot_spec["primary_actor"], dict):
        out.append(shot_spec["primary_actor"])
    if "secondary_actor" in shot_spec and isinstance(shot_spec["secondary_actor"], dict):
        out.append(shot_spec["secondary_actor"])
    for key in ("actors", "characters"):
        vals = shot_spec.get(key)
        if isinstance(vals, list):
            for idx, item in enumerate(vals):
                if isinstance(item, str):
                    out.append({"actor_id": item, "x": 640 + idx * 420, "y": ground_y})
                elif isinstance(item, dict):
                    out.append(item)
    return out


def shot_preview_animatic(
    shot_id: str,
    shot_spec: Dict[str, Any],
    out_dir: str = ".animatics",
) -> Dict[str, Any]:
    """Render a lightweight 2fps PIL layout schematic + actor/ground bounds diagnostics in <1s."""
    t0 = time.perf_counter()
    if not shot_id:
        return {"ok": False, "error": "shot_id must be a non-empty string"}
    if not isinstance(shot_spec, dict):
        return {"ok": False, "error": "shot_spec must be a dict"}

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # Logical canvas defaults to 1280x720 (matching ShotBeat/anime_dsl); honor explicit
    # width/height or legacy 1080p specs whose ground_y_px exceeds 720.
    default_w, default_h = 1280, 720
    raw_ground_y = shot_spec.get("ground_y_px", shot_spec.get("ground_y"))
    if (
        "width" not in shot_spec
        and "height" not in shot_spec
        and raw_ground_y is not None
        and float(raw_ground_y) > 720.0
    ):
        default_w, default_h = 1920, 1080
    logical_w = int(shot_spec.get("width", default_w))
    logical_h = int(shot_spec.get("height", default_h))
    scale = 640.0 / float(max(1, logical_w))
    img_w = 640
    img_h = max(180, int(round(logical_h * scale)))
    safe_margin_x = int(logical_w * 0.05)
    safe_margin_y = int(logical_h * 0.05)
    ground_y = int(raw_ground_y if raw_ground_y is not None else int(logical_h * 0.8))
    duration_sec = float(shot_spec.get("duration_s", shot_spec.get("duration_sec", shot_spec.get("duration", 2.0))))
    frame_count_2fps = max(1, int(math.ceil(duration_sec * 2.0)))
    raw_actors = _extract_actors_for_animatic(shot_spec, ground_y)
    raw_actor_size = float(shot_spec.get("actor_size", 580))
    is_non_720p = (logical_w != 1280 or logical_h != 720)
    if raw_actor_size == 580.0 and is_non_720p:
        if logical_h > logical_w:
            _frac = 0.60 if len(raw_actors) >= 2 else 0.78
            shot_actor_size = max(160.0, min(logical_w * _frac, logical_h * 0.46))
        else:
            shot_actor_size = max(140.0, 580.0 * (logical_h / 720.0))
    else:
        shot_actor_size = raw_actor_size

    actor_bounds: List[Dict[str, Any]] = []
    out_of_bounds_actors: List[str] = []

    for idx, actor in enumerate(raw_actors):
        cid = str(
            actor.get("actor_id")
            or actor.get("character_id")
            or actor.get("id")
            or actor.get("name")
            or f"actor_{idx}"
        )
        a_scale = float(actor.get("scale", 1.0))
        has_xy_val = (
            "xy" in actor
            and isinstance(actor["xy"], (list, tuple))
            and len(actor["xy"]) >= 2
        )
        is_cel_origin = has_xy_val or ("x" not in actor and "y" not in actor)
        if is_cel_origin:
            cel_dim = shot_actor_size * a_scale
            aw = float(actor.get("width", cel_dim))
            ah = float(actor.get("height", cel_dim))
            _cx_norm = actor.get("center_x_norm")
            _is_default_720p_xy = (
                not has_xy_val
                or (idx == 0 and abs(float(actor["xy"][0]) - 350.0) < 1e-3 and abs(float(actor["xy"][1]) - 70.0) < 1e-3)
                or (idx >= 1 and abs(float(actor["xy"][0]) - 650.0) < 1e-3 and abs(float(actor["xy"][1]) - 70.0) < 1e-3)
            )
            if _cx_norm is not None:
                ax = float(_cx_norm) * logical_w - aw * 0.5
                ay = max(0.0, min(float(logical_h) - ah, float(ground_y) - ah * 0.90))
            elif _is_default_720p_xy and is_non_720p:
                if len(raw_actors) >= 2:
                    _cx_frac = 0.30 if idx == 0 else 0.70
                else:
                    _cx_frac = 0.50
                ax = _cx_frac * logical_w - aw * 0.5
                ay = max(0.0, min(float(logical_h) - ah, float(ground_y) - ah * 0.90))
            elif has_xy_val:
                ax, ay = float(actor["xy"][0]), float(actor["xy"][1])
            else:
                ax, ay = (350.0, 70.0) if idx == 0 else (650.0, 70.0)
            x0 = ax
            y0 = ay
            x1 = ax + aw
            y1 = ay + ah
        else:
            ax = float(actor.get("x", 640 + idx * 400))
            ay = float(actor.get("y", ground_y))
            aw = float(actor.get("width", 220 * a_scale))
            ah = float(actor.get("height", 460 * a_scale))
            x0 = ax - aw / 2.0
            y0 = ay - ah
            x1 = ax + aw / 2.0
            y1 = ay
        facing = (
            actor["gaze_dir"]
            if actor.get("gaze_dir") is not None
            else (
                actor["facing"]
                if actor.get("facing") is not None
                else (actor["gaze"] if actor.get("gaze") is not None else "right")
            )
        )
        in_frame = (x0 >= 0 and x1 <= logical_w and y0 >= 0 and y1 <= logical_h)
        in_safe = (
            x0 >= safe_margin_x
            and x1 <= (logical_w - safe_margin_x)
            and y0 >= safe_margin_y
            and y1 <= (logical_h - safe_margin_y)
        )
        if not in_frame:
            out_of_bounds_actors.append(cid)
        actor_bounds.append({
            "actor_id": cid,
            "x": ax,
            "y": ay,
            "bbox": [round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)],
            "facing": facing,
            "in_frame": in_frame,
            "in_safe_action": in_safe,
            "ground_delta_px": round(ay - ground_y, 1),
        })

    png_file = out_path / f"{shot_id}_animatic.png"
    pil_rendered = False
    try:
        from PIL import Image, ImageDraw  # type: ignore

        img = Image.new("RGB", (img_w, img_h), color=(24, 28, 38))
        draw = ImageDraw.Draw(img)

        sx0, sy0 = int(safe_margin_x * scale), int(safe_margin_y * scale)
        sx1, sy1 = int((logical_w - safe_margin_x) * scale), int((logical_h - safe_margin_y) * scale)
        draw.rectangle([sx0, sy0, sx1, sy1], outline=(70, 160, 210), width=1)

        gy_s = int(max(0, min(logical_h, ground_y)) * scale)
        draw.line([(0, gy_s), (img_w, gy_s)], fill=(110, 200, 120), width=2)

        for ab in actor_bounds:
            bx0, by0, bx1, by1 = [int(v * scale) for v in ab["bbox"]]
            color = (80, 220, 140) if ab["in_frame"] else (240, 80, 80)
            draw.rectangle([bx0, by0, bx1, by1], outline=color, width=2)
            draw.text((max(4, bx0 + 4), max(4, by0 + 4)), ab["actor_id"], fill=color)
            cx = (bx0 + bx1) // 2
            cy = by0 + max(8, (by1 - by0) // 5)
            dx = 22 if str(ab["facing"]).lower() in ("right", "1", "+1", "east") else -22
            draw.line([(cx, cy), (cx + dx, cy)], fill=(250, 210, 90), width=2)

        cam = shot_spec.get("camera", {}) if isinstance(shot_spec.get("camera"), dict) else {}
        cam_label = cam.get("framing", cam.get("shot_type", shot_spec.get("shot_type", "MS")))
        hud = f"ANIMATIC 2fps | {shot_id} | {cam_label} | {duration_sec:.2f}s ({frame_count_2fps}f)"
        draw.rectangle([0, 0, img_w, 22], fill=(12, 14, 20))
        draw.text((8, 5), hud, fill=(235, 240, 250))

        img.save(png_file, format="PNG")
        pil_rendered = True
    except Exception:
        pil_rendered = False

    render_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    meta = {
        "ok": True,
        "shot_id": shot_id,
        "fps": 2,
        "duration_sec": duration_sec,
        "frame_count_2fps": frame_count_2fps,
        "canvas": {"width": logical_w, "height": logical_h},
        "ground_y": ground_y,
        "safe_action_box": [safe_margin_x, safe_margin_y, logical_w - safe_margin_x, logical_h - safe_margin_y],
        "actor_bounds": actor_bounds,
        "out_of_bounds_actors": out_of_bounds_actors,
        "bounds_ok": len(out_of_bounds_actors) == 0,
        "pil_rendered": pil_rendered,
        "image_path": str(png_file.resolve()) if pil_rendered else None,
        "render_ms": render_ms,
    }

    meta_file = out_path / f"{shot_id}_animatic.json"
    with meta_file.open("w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2, sort_keys=True)
    meta["metadata_path"] = str(meta_file.resolve())
    return meta


# ---------------------------------------------------------------------------
# Tool 7: shot_render
# ---------------------------------------------------------------------------

def _sanitize_pose_clip_for_studio(clip_name: Optional[str]) -> Optional[str]:
    """Ensure a pose track name is valid for skeletal_pose_engine, falling back cleanly."""
    if clip_name is None:
        return None
    try:
        import skeletal_pose_engine as spe  # type: ignore

        tracks = getattr(spe, "POSE_TRACKS", None)
        if isinstance(tracks, dict) and tracks:
            if clip_name in tracks:
                return clip_name
            return "living_breathing_idle" if "living_breathing_idle" in tracks else next(iter(tracks))
    except Exception:
        pass
    return clip_name


def shot_render(
    shot_id: str,
    shot_spec: Dict[str, Any],
    scene_spec: Optional[Dict[str, Any]] = None,
    mode: str = "legacy_resvg",
    cache_dir: str = ".shot_cache",
    dry_run: bool = False,
    resolution: Optional[Tuple[int, int]] = None,
    fps: Optional[int] = None,
) -> Dict[str, Any]:
    """Check 16-hex content cache; return hit, dry-run plan, or real EpisodeStudio MP4 render."""
    if not shot_id:
        return {"ok": False, "error": "shot_id must be a non-empty string"}
    if not isinstance(shot_spec, dict):
        return {"ok": False, "error": "shot_spec must be a dict"}

    _ensure_kit_root_on_path()
    stage = "shot_render"

    eff_resolution = resolution
    if eff_resolution is None and isinstance(scene_spec, dict) and scene_spec.get("resolution"):
        try:
            _sr = scene_spec["resolution"]
            eff_resolution = (int(_sr[0]), int(_sr[1]))
        except Exception:
            eff_resolution = resolution
    eff_fps = fps
    if eff_fps is None and isinstance(scene_spec, dict) and scene_spec.get("fps") is not None:
        try:
            eff_fps = int(scene_spec["fps"])
        except Exception:
            eff_fps = fps
    _norm_scene = dict(scene_spec) if isinstance(scene_spec, dict) else scene_spec
    if isinstance(_norm_scene, dict):
        if eff_resolution is not None:
            _norm_scene["resolution"] = [int(eff_resolution[0]), int(eff_resolution[1])]
        if eff_fps is not None:
            _norm_scene["fps"] = int(eff_fps)
    try:
        cache_key, used_content_cache = _compute_shot_cache_key(
            shot_id,
            shot_spec,
            _norm_scene,
            mode=mode,
            stage=stage,
            resolution=eff_resolution,
            fps=eff_fps,
        )
    except (ValueError, TypeError) as _ck_exc:
        return {"ok": False, "error": f"Invalid shot_spec or scene_spec: {_ck_exc}"}

    # Check ShotContentCache if available
    cache_obj = None
    if used_content_cache:
        try:
            import content_cache  # type: ignore

            cache_obj = content_cache.ShotContentCache(cache_dir)
            hit_path = cache_obj.get(stage, cache_key)
            if hit_path is not None:
                resolved_hit = str(hit_path.resolve())
                return {
                    "ok": True,
                    "shot_id": shot_id,
                    "mode": mode,
                    "cache_key": cache_key,
                    "cache_hit": True,
                    "artifact_path": resolved_hit,
                    "media_path": resolved_hit,
                    "manifest": cache_obj.get_manifest(stage, cache_key),
                }
        except Exception:
            cache_obj = None

    plan = {
        "shot_id": shot_id,
        "mode": mode,
        "cache_key": cache_key,
        "cache_dir": str(Path(cache_dir).resolve()),
        "steps": [
            "validate_shot_spec",
            "shot_spec_to_shot_beat",
            f"render_frames({mode})",
            "pipe_rgba_to_ffmpeg_10bit",
            "store_content_addressed_cache",
        ],
    }

    sakuga_adapter: Optional[Dict[str, Any]] = None
    if mode == "hybrid_sakuga":
        try:
            import remote_gpu_adapters as rga  # type: ignore

            sakuga_prompt = str(
                shot_spec.get("prompt")
                or shot_spec.get("subtitle")
                or f"Hero sakuga cut {shot_id}"
            )
            sakuga_dur = float(
                shot_spec.get("duration_s", shot_spec.get("duration_sec", shot_spec.get("duration", 2.5)))
            )
            sakuga_fps = int(fps or shot_spec.get("fps", 24))
            sakuga_adapter = rga.AniSoraSakugaAdapter().generate_hero_sakuga_clip(
                shot_id=shot_id,
                prompt=sakuga_prompt,
                start_frame_path=shot_spec.get("start_frame_path"),
                end_frame_path=shot_spec.get("end_frame_path"),
                duration_s=sakuga_dur,
                fps=sakuga_fps,
            )
        except Exception as exc:
            sakuga_adapter = {
                "backend": "procedural_cpu_fallback",
                "remote_endpoint": None,
                "fallback_reason": str(exc),
                "shot_id": shot_id,
                "recommended_mode": "legacy_resvg",
            }

    if dry_run:
        dry_res: Dict[str, Any] = {
            "ok": True,
            "shot_id": shot_id,
            "mode": mode,
            "cache_key": cache_key,
            "cache_hit": False,
            "dry_run": True,
            "execution_plan": plan,
        }
        if sakuga_adapter is not None:
            dry_res["sakuga_adapter"] = sakuga_adapter
        return dry_res

    # Resolve render dimensions and fps
    raw_res = resolution or (scene_spec or {}).get("resolution") or shot_spec.get("resolution")
    if isinstance(raw_res, (list, tuple)) and len(raw_res) >= 2:
        render_w, render_h = max(64, int(raw_res[0])), max(64, int(raw_res[1]))
    else:
        render_w, render_h = 640, 360
    render_fps = max(1, int(fps or (scene_spec or {}).get("fps") or shot_spec.get("fps") or 12))

    # Convert via anime_dsl.shot_spec_to_shot_beat
    shot_beat_data: Dict[str, Any]
    converted_via_dsl = False
    dsl_error: Optional[str] = None
    beat_obj: Any = None
    style_profile_val: str = str(shot_spec.get("style_profile") or "warm_crayon")
    satsuei_preset_val: Optional[str] = shot_spec.get("satsuei_preset")

    try:
        import anime_dsl  # type: ignore

        shot_input = dict(shot_spec)
        shot_input.setdefault("shot_id", shot_id)
        if "duration_s" not in shot_input and "duration_sec" in shot_input:
            shot_input["duration_s"] = shot_input.pop("duration_sec")
        shot_model = anime_dsl.ShotSpec.model_validate(shot_input)
        style_profile_val = shot_model.style_profile
        satsuei_preset_val = shot_model.satsuei_preset

        scene_input = dict(scene_spec) if isinstance(scene_spec, dict) else {"scene_id": f"scene_for_{shot_id}"}
        scene_input.setdefault("scene_id", f"scene_for_{shot_id}")
        scene_model = anime_dsl.SceneSpec.model_validate(scene_input)
        beat_obj = anime_dsl.shot_spec_to_shot_beat(shot_model, scene_model)
        shot_beat_data = _to_jsonable(beat_obj)
        converted_via_dsl = True
    except Exception as exc:
        dsl_error = str(exc)
        shot_beat_data = {
            "shot_id": shot_id,
            "duration_s": float(shot_spec.get("duration_s", shot_spec.get("duration_sec", 2.0))),
            "camera": shot_spec.get("camera", {}),
            "primary_actor": shot_spec.get("primary_actor"),
            "env_preset": (scene_spec or {}).get("env_preset", shot_spec.get("env_preset", "")),
        }

    # Render single shot to a real .mp4 via EpisodeStudio
    media_path: Optional[str] = None
    artifact_path: str
    render_error: Optional[str] = None
    render_meta: Optional[Dict[str, Any]] = None

    if beat_obj is not None:
        try:
            import episode_studio  # type: ignore

            beat_for_render = copy.copy(beat_obj)
            beat_for_render.clip = _sanitize_pose_clip_for_studio(beat_for_render.clip) or "living_breathing_idle"
            if beat_for_render.clip2 is not None:
                beat_for_render.clip2 = _sanitize_pose_clip_for_studio(beat_for_render.clip2)

            with tempfile.TemporaryDirectory() as render_tmp:
                tmp_mp4 = Path(render_tmp) / f"{shot_id}_{cache_key}.mp4"
                tmp_strip = Path(render_tmp) / f"{shot_id}_{cache_key}_strip.png"
                studio = episode_studio.EpisodeStudio(
                    width=render_w,
                    height=render_h,
                    fps=render_fps,
                    workers=2,
                )
                render_kwargs: Dict[str, Any] = {
                    "out_mp4": tmp_mp4,
                    "out_strip": tmp_strip,
                    "strict_qa": False,
                    "enable_audio_mastering": False,
                    "use_frame_cache": True,
                    "style_profile": style_profile_val,
                }
                if satsuei_preset_val is not None:
                    render_kwargs["satsuei_preset"] = satsuei_preset_val
                render_meta = studio.render_episode([beat_for_render], **render_kwargs)

                if tmp_mp4.is_file() and tmp_mp4.stat().st_size > 0:
                    if cache_obj is not None:
                        stored_path = cache_obj.put(
                            stage,
                            cache_key,
                            tmp_mp4,
                            meta={
                                "shot_id": shot_id,
                                "mode": mode,
                                "kit_version": KIT_VERSION,
                                "converted_via_dsl": converted_via_dsl,
                                "style_profile": style_profile_val,
                                "satsuei_preset": satsuei_preset_val,
                                "resolution": [render_w, render_h],
                                "fps": render_fps,
                            },
                        )
                        media_path = str(stored_path.resolve())
                    else:
                        cache_root = Path(cache_dir)
                        cache_root.mkdir(parents=True, exist_ok=True)
                        dest_mp4 = cache_root / f"{cache_key}.mp4"
                        shutil.copy2(tmp_mp4, dest_mp4)
                        media_path = str(dest_mp4.resolve())
        except Exception as exc:
            render_error = str(exc)

    if media_path is None or not Path(media_path).is_file():
        # Kit v133.0.0: Never poison ShotContentCache with an error JSON on failed render!
        err_parts = [p for p in (dsl_error, render_error) if p]
        err_msg = "; ".join(err_parts) if err_parts else "Shot render failed: no media output produced"
        fail_res: Dict[str, Any] = {
            "ok": False,
            "shot_id": shot_id,
            "mode": mode,
            "cache_key": cache_key,
            "cache_hit": False,
            "dry_run": False,
            "converted_via_dsl": converted_via_dsl,
            "artifact_path": None,
            "media_path": None,
            "error": err_msg,
            "resolution": [render_w, render_h],
            "fps": render_fps,
            "style_profile": style_profile_val,
            "satsuei_preset": satsuei_preset_val,
            "shot_beat": shot_beat_data,
        }
        if sakuga_adapter is not None:
            fail_res["sakuga_adapter"] = sakuga_adapter
        if dsl_error:
            fail_res["dsl_fallback_note"] = dsl_error
        if render_error:
            fail_res["render_error"] = render_error
        return fail_res

    artifact_path = media_path
    res: Dict[str, Any] = {
        "ok": True,
        "shot_id": shot_id,
        "mode": mode,
        "cache_key": cache_key,
        "cache_hit": False,
        "dry_run": False,
        "converted_via_dsl": converted_via_dsl,
        "artifact_path": artifact_path,
        "media_path": media_path,
        "resolution": [render_w, render_h],
        "fps": render_fps,
        "style_profile": style_profile_val,
        "satsuei_preset": satsuei_preset_val,
        "shot_beat": shot_beat_data,
    }
    if sakuga_adapter is not None:
        res["sakuga_adapter"] = sakuga_adapter
    if dsl_error:
        res["dsl_fallback_note"] = dsl_error
    if render_error:
        res["render_error"] = render_error
    return res


# ---------------------------------------------------------------------------
# Tool 8: shot_inspect_qa
# ---------------------------------------------------------------------------

def shot_inspect_qa(
    shot_id: str,
    video_or_frames_path: Optional[str] = None,
    style_profile: Optional[str] = None,
    shot_spec: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Tier-1 deterministic QA checks: cv2 optical flow freeze/jitter, black/white frames, bounds."""
    if not shot_id:
        return {"ok": False, "error": "shot_id must be a non-empty string"}

    effective_style_profile = (
        style_profile
        or (shot_spec.get("style_profile") if isinstance(shot_spec, dict) else None)
        or "warm_crayon"
    )

    if not video_or_frames_path:
        return {
            "ok": True,
            "shot_id": shot_id,
            "tier": 1,
            "style_profile": effective_style_profile,
            "status": "no_media",
            "passed": True,
            "checks": {"optical_flow": "skipped", "black_white_pixels": "skipped", "bounds": "skipped"},
            "metrics": {},
            "defects": [],
            "issues": [],
        }

    media_path = Path(video_or_frames_path)
    if not media_path.exists():
        missing_defect = [{"code": "MISSING_MEDIA", "message": f"Not found: {video_or_frames_path}"}]
        return {
            "ok": False,
            "shot_id": shot_id,
            "tier": 1,
            "style_profile": effective_style_profile,
            "passed": False,
            "error": f"Media path does not exist: {video_or_frames_path}",
            "defects": missing_defect,
            "issues": missing_defect,
        }

    if media_path.is_file() and media_path.suffix.lower() == ".mp4":
        _ensure_kit_root_on_path()
        try:
            import inspect
            import autonomous_qa_repair as aqr  # type: ignore

            if hasattr(aqr, "run_tier1_qa"):
                sig = inspect.signature(aqr.run_tier1_qa)
                params = list(sig.parameters.keys())
                qa_kwargs: Dict[str, Any] = {}
                if "style_profile" in sig.parameters:
                    qa_kwargs["style_profile"] = effective_style_profile

                if params and params[0] == "shot_id":
                    tier1_raw = aqr.run_tier1_qa(shot_id, str(media_path), **qa_kwargs)
                elif "shot_id" in sig.parameters:
                    tier1_raw = aqr.run_tier1_qa(str(media_path), shot_id=shot_id, **qa_kwargs)
                else:
                    tier1_raw = aqr.run_tier1_qa(str(media_path), **qa_kwargs)
                tier1_report = _to_jsonable(tier1_raw)

                contact_sheet_path: Optional[str] = None
                if hasattr(aqr, "build_3x3_contact_sheet"):
                    cs_sig = inspect.signature(aqr.build_3x3_contact_sheet)
                    cs_params = list(cs_sig.parameters.values())
                    default_cs = str(media_path.with_name(f"{media_path.stem}_contact_3x3.png"))
                    if len(cs_params) >= 2 and cs_params[1].default is inspect.Parameter.empty:
                        cs_res = aqr.build_3x3_contact_sheet(str(media_path), default_cs)
                    else:
                        cs_res = aqr.build_3x3_contact_sheet(str(media_path))
                    if isinstance(cs_res, dict):
                        contact_sheet_path = cs_res.get("contact_sheet_path") or cs_res.get("path") or default_cs
                    elif cs_res is not None:
                        contact_sheet_path = str(cs_res)

                report_dict = tier1_report if isinstance(tier1_report, dict) else {"raw_report": tier1_report}
                defects_list = report_dict.get("defects", report_dict.get("issues", []))
                passed_flag = bool(report_dict.get("passed", len(defects_list) == 0))
                return {
                    "ok": True,
                    "shot_id": shot_id,
                    "tier": 1,
                    "engine": "autonomous_qa_repair",
                    "style_profile": report_dict.get("style_profile", effective_style_profile),
                    "passed": passed_flag,
                    "tier1_qa": report_dict,
                    "contact_sheet_path": contact_sheet_path,
                    "checks": report_dict.get("checks", {}),
                    "metrics": report_dict.get("metrics", {}),
                    "defects": defects_list,
                    "issues": defects_list,
                }
        except ImportError:
            pass
        except Exception:
            pass

    import cv2  # type: ignore
    import numpy as np  # type: ignore

    frames: List[Any] = []
    video_exts = {".mp4", ".mov", ".mkv", ".avi", ".webm"}
    image_exts = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}

    if media_path.is_dir():
        img_files = sorted(p for p in media_path.iterdir() if p.suffix.lower() in image_exts)
        for p in img_files[:60]:
            img = cv2.imread(str(p))
            if img is not None:
                frames.append(img)
    elif media_path.suffix.lower() in image_exts:
        img = cv2.imread(str(media_path))
        if img is not None:
            frames.append(img)
    elif media_path.suffix.lower() in video_exts:
        cap = cv2.VideoCapture(str(media_path))
        try:
            total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
            step = max(1, total // 48) if total > 48 else 1
            idx = 0
            while len(frames) < 48:
                ret, frame = cap.read()
                if not ret:
                    break
                if idx % step == 0:
                    frames.append(frame)
                idx += 1
        finally:
            cap.release()
    else:
        return {
            "ok": False,
            "shot_id": shot_id,
            "tier": 1,
            "passed": False,
            "error": f"Unsupported media format: {media_path.suffix}",
        }

    if not frames:
        return {
            "ok": False,
            "shot_id": shot_id,
            "tier": 1,
            "passed": False,
            "error": "No readable frames decoded from media path",
        }

    h, w = frames[0].shape[:2]
    black_frames = 0
    white_frames = 0
    for fr in frames:
        mean_luma = float(np.mean(fr))
        if mean_luma < 3.0:
            black_frames += 1
        elif mean_luma > 252.0:
            white_frames += 1

    black_ratio = round(black_frames / float(len(frames)), 4)
    white_ratio = round(white_frames / float(len(frames)), 4)

    flow_mags: List[float] = []
    frozen_pairs = 0
    if len(frames) >= 2:
        prev_gray = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
        if prev_gray.shape[1] > 320:
            scale_f = 320.0 / prev_gray.shape[1]
            prev_gray = cv2.resize(prev_gray, (320, max(16, int(prev_gray.shape[0] * scale_f))))
        for fr in frames[1:]:
            gray = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
            if gray.shape != prev_gray.shape:
                gray = cv2.resize(gray, (prev_gray.shape[1], prev_gray.shape[0]))
            flow = cv2.calcOpticalFlowFarneback(
                prev_gray, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0
            )
            mag = float(np.mean(np.sqrt(flow[..., 0] ** 2 + flow[..., 1] ** 2)))
            flow_mags.append(mag)
            if mag < 0.02:
                frozen_pairs += 1
            prev_gray = gray

    mean_flow = round(sum(flow_mags) / len(flow_mags), 4) if flow_mags else 0.0
    max_flow = round(max(flow_mags), 4) if flow_mags else 0.0
    frozen_ratio = round(frozen_pairs / float(len(flow_mags)), 4) if flow_mags else 0.0
    jitter_detected = bool(len(flow_mags) >= 3 and (max_flow > 25.0 and mean_flow < 4.0))
    bounds_ok = bool(w >= 64 and h >= 64)

    issues: List[Dict[str, Any]] = []
    if black_ratio > 0.5:
        issues.append({"code": "PURE_BLACK_FRAMES", "ratio": black_ratio})
    if white_ratio > 0.5:
        issues.append({"code": "PURE_WHITE_FRAMES", "ratio": white_ratio})
    if jitter_detected:
        issues.append({"code": "OPTICAL_FLOW_JITTER", "max_flow": max_flow, "mean_flow": mean_flow})
    if not bounds_ok:
        issues.append({"code": "INVALID_DIMENSIONS", "width": w, "height": h})

    return {
        "ok": True,
        "shot_id": shot_id,
        "tier": 1,
        "passed": len(issues) == 0,
        "checks": {
            "optical_flow": "ran" if flow_mags else "single_frame",
            "black_white_pixels": "pass" if (black_ratio <= 0.5 and white_ratio <= 0.5) else "fail",
            "bounds": "pass" if bounds_ok else "fail",
        },
        "metrics": {
            "frames_inspected": len(frames),
            "width": w,
            "height": h,
            "black_frame_ratio": black_ratio,
            "white_frame_ratio": white_ratio,
            "mean_optical_flow": mean_flow,
            "max_optical_flow": max_flow,
            "frozen_pair_ratio": frozen_ratio,
            "jitter_detected": jitter_detected,
        },
        "style_profile": effective_style_profile,
        "defects": issues,
        "issues": issues,
    }


# ---------------------------------------------------------------------------
# Tool 9: shot_patch
# ---------------------------------------------------------------------------

def shot_patch(
    shot_id: str,
    shot_spec: Dict[str, Any],
    patch_ops: List[Dict[str, Any]],
    scene_spec: Optional[Dict[str, Any]] = None,
    cache_dir: str = ".shot_cache",
    mode: str = "legacy_resvg",
    resolution: Optional[Tuple[int, int]] = None,
    fps: Optional[int] = None,
) -> Dict[str, Any]:
    """Apply RFC-6902 JSON Patch ops to shot_spec, re-validate, and return old/new 16-hex cache keys."""
    if not shot_id:
        return {"ok": False, "error": "shot_id must be a non-empty string"}
    if not isinstance(shot_spec, dict):
        return {"ok": False, "error": "shot_spec must be a dict"}

    old_cache_key, _ = _compute_shot_cache_key(
        shot_id,
        shot_spec,
        scene_spec,
        mode=mode,
        resolution=resolution,
        fps=fps,
    )

    try:
        patched_spec = apply_json_patch(shot_spec, patch_ops)
    except Exception as first_exc:
        # If replace/add targeted a default-valued ShotSpec field (e.g. /camera/handheld_amp_px,
        # /palette_safe_clamp, /audio_gain_db, /qa_repair_attempt) not yet materialized in the raw dict,
        # materialize defaults via ShotSpec and retry the RFC-6902 patch cleanly.
        try:
            _ensure_kit_root_on_path()
            import anime_dsl  # type: ignore

            base_in = copy.deepcopy(shot_spec)
            base_in.setdefault("shot_id", shot_id)
            normalized = anime_dsl.ShotSpec.model_validate(base_in).model_dump()
            patched_spec = apply_json_patch(normalized, patch_ops)
        except Exception:
            return {
                "ok": False,
                "shot_id": shot_id,
                "error": f"RFC-6902 patch failed: {first_exc}",
                "old_cache_key": old_cache_key,
            }

    new_cache_key, _ = _compute_shot_cache_key(
        shot_id,
        patched_spec,
        scene_spec,
        mode=mode,
        resolution=resolution,
        fps=fps,
    )

    # Re-validate patched shot via EpisodeSpec (anime_dsl + continuity_solver)
    if isinstance(scene_spec, dict) and "scenes" in scene_spec:
        ep_copy = copy.deepcopy(scene_spec)
        replaced = False
        for sc in ep_copy.get("scenes", []):
            if not isinstance(sc, dict):
                continue
            sc_shots = list(sc.get("shots", []))
            for i, sh in enumerate(sc_shots):
                if isinstance(sh, dict) and sh.get("shot_id") == shot_id:
                    sc_shots[i] = patched_spec
                    sc["shots"] = sc_shots
                    replaced = True
                    break
            if replaced:
                break
        if not replaced and ep_copy.get("scenes"):
            ep_copy["scenes"][0].setdefault("shots", []).append(patched_spec)
        validation = episode_validate_blocking(ep_copy)
    elif isinstance(scene_spec, dict):
        scene_copy = copy.deepcopy(scene_spec)
        scene_copy.setdefault("scene_id", f"scene_for_{shot_id}")
        shots = list(scene_copy.get("shots", []))
        replaced = False
        for i, sh in enumerate(shots):
            if isinstance(sh, dict) and sh.get("shot_id") == shot_id:
                shots[i] = patched_spec
                replaced = True
                break
        if not replaced:
            shots.append(patched_spec)
        scene_copy["shots"] = shots
        validation = episode_validate_blocking(
            {
                "episode_id": f"ep_patch_{shot_id}",
                "title": f"Patch Validation ({shot_id})",
                "scenes": [scene_copy],
            }
        )
    else:
        validation = episode_validate_blocking(
            {
                "episode_id": f"ep_patch_{shot_id}",
                "title": f"Patch Validation ({shot_id})",
                "scenes": [{"scene_id": f"scene_for_{shot_id}", "shots": [patched_spec]}],
            }
        )

    # Invalidate old cache artifact(s) if key changed (both provided and default variants)
    invalidated_files: List[str] = []
    if old_cache_key != new_cache_key and cache_dir:
        cdir = Path(cache_dir)
        if cdir.exists():
            keys_to_invalidate: List[str] = [old_cache_key]
            variant_params: List[Tuple[str, Optional[Tuple[int, int]], Optional[int]]] = [
                (mode, None, None),
                ("legacy_resvg", None, None),
            ]
            inferred_res = (scene_spec or {}).get("resolution") or shot_spec.get("resolution")
            inferred_fps = (scene_spec or {}).get("fps") or shot_spec.get("fps")
            if isinstance(inferred_res, (list, tuple)) and len(inferred_res) >= 2:
                res_tuple = (int(inferred_res[0]), int(inferred_res[1]))
                variant_params.append((mode, res_tuple, int(inferred_fps) if inferred_fps else None))
                variant_params.append((mode, res_tuple, None))
            for v_mode, v_res, v_fps in variant_params:
                vk, _ = _compute_shot_cache_key(
                    shot_id,
                    shot_spec,
                    scene_spec,
                    mode=v_mode,
                    resolution=v_res,
                    fps=v_fps,
                )
                if vk != new_cache_key and vk not in keys_to_invalidate:
                    keys_to_invalidate.append(vk)
            seen_inv: set[str] = set()
            for inv_key in keys_to_invalidate:
                for entry in sorted(cdir.rglob(f"*{inv_key}*")):
                    entry_str = str(entry)
                    if entry_str in seen_inv or not entry.exists():
                        continue
                    try:
                        if entry.is_dir():
                            shutil.rmtree(entry)
                            invalidated_files.append(entry_str)
                            seen_inv.add(entry_str)
                        elif entry.is_file():
                            entry.unlink()
                            invalidated_files.append(entry_str)
                            seen_inv.add(entry_str)
                    except OSError:
                        pass

    return {
        "ok": True,
        "shot_id": shot_id,
        "old_cache_key": old_cache_key,
        "new_cache_key": new_cache_key,
        "invalidated_key": old_cache_key if old_cache_key != new_cache_key else None,
        "invalidated_files": invalidated_files,
        "cache_changed": old_cache_key != new_cache_key,
        "validation": validation,
        "patched_shot_spec": patched_spec,
    }


# ---------------------------------------------------------------------------
# Tool 10: timeline_build_otio
# ---------------------------------------------------------------------------

def timeline_build_otio(
    episode_id: str,
    clips: List[Dict[str, Any]],
    transitions: Optional[List[Any]] = None,
    audio_tracks: Optional[Any] = None,
    out_path: Optional[str] = None,
    fps: int = 24,
) -> Dict[str, Any]:
    """Lazy-import otio_timeline, write .otio, and return schedule & path."""
    if not episode_id:
        return {"ok": False, "error": "episode_id must be a non-empty string"}
    if not isinstance(clips, list):
        return {"ok": False, "error": "clips must be a list"}

    fps = max(1, int(fps))
    target_path = Path(out_path or f"{episode_id}.otio")
    if target_path.parent and str(target_path.parent) not in ("", "."):
        target_path.parent.mkdir(parents=True, exist_ok=True)

    _ensure_kit_root_on_path()
    import otio_timeline  # type: ignore

    # Normalize audio_tracks if caller passed a list instead of dict[str, list]
    norm_audio: Optional[Dict[str, Any]] = None
    if isinstance(audio_tracks, dict):
        norm_audio = audio_tracks
    elif isinstance(audio_tracks, list):
        norm_audio = {str(t.get("name", f"Audio_{i}")): t.get("clips", []) for i, t in enumerate(audio_tracks) if isinstance(t, dict)}

    # Normalize clip duration keys (duration_s / duration_sec / duration)
    norm_clips: List[Dict[str, Any]] = []
    durations_s: List[float] = []
    for idx, c in enumerate(clips):
        cd = dict(c)
        dur = float(cd.get("duration_s", cd.get("duration_sec", cd.get("duration", 2.0))))
        cd.setdefault("duration_s", dur)
        cd.setdefault("name", cd.get("shot_id", f"clip_{idx}"))
        cd.setdefault("shot_id", cd["name"])
        cd.setdefault("path", cd.get("media_path", f"{cd['shot_id']}.mp4"))
        norm_clips.append(cd)
        durations_s.append(dur)

    req_trans: Optional[List[float]] = None
    if isinstance(transitions, list):
        req_trans = [
            float(t.get("duration_s", t.get("duration_sec", t.get("duration", 0.35)))) if isinstance(t, dict) else float(t)
            for t in transitions
        ]

    doc = otio_timeline.build_otio_timeline(
        episode_id=episode_id,
        clips=norm_clips,
        transitions=transitions,
        audio_tracks=norm_audio,
        fps=float(fps),
    )
    written = otio_timeline.write_otio(doc, target_path)
    schedule = otio_timeline.compute_xfade_schedule(
        durations_s=durations_s,
        requested_transitions_s=req_trans,
        fps=fps,
    )

    return {
        "ok": True,
        "episode_id": episode_id,
        "fps": fps,
        "clip_count": len(norm_clips),
        "otio_path": str(Path(written).resolve()),
        "schedule": schedule,
    }


# ---------------------------------------------------------------------------
# Tool 11: episode_master_export
# ---------------------------------------------------------------------------

def episode_master_export(
    otio_path: str,
    delivery_profile: str = "youtube_14lufs",
    subtitle_ass: Optional[str] = None,
    dry_run: bool = True,
) -> Dict[str, Any]:
    """Build FFmpeg master filtergraph via otio_timeline and return command/filtergraph (or execute)."""
    if not otio_path:
        return {"ok": False, "error": "otio_path must be a non-empty string"}

    p = Path(otio_path)
    if not p.exists():
        return {"ok": False, "error": f"OTIO file not found: {otio_path}"}

    with p.open("r", encoding="utf-8") as fh:
        otio_doc = json.load(fh)

    # Extract video clips, dialogue wavs, bgm, sfx, and transitions from OTIO tracks
    video_clips: List[Dict[str, Any]] = []
    dialogue_wavs: List[Dict[str, Any]] = []
    bgm_wav: Optional[str] = None
    sfx_wav: Optional[str] = None
    transitions_s: List[float] = []

    tracks = otio_doc.get("tracks", {}).get("children", [])
    for tr in tracks:
        kind = str(tr.get("kind", "")).lower()
        tname = str(tr.get("name", "")).lower()
        for ch in tr.get("children", []):
            schema = str(ch.get("OTIO_SCHEMA", ""))
            if schema.startswith("Transition"):
                in_off = ch.get("in_offset", {})
                out_off = ch.get("out_offset", {})
                rate = float(in_off.get("rate") or out_off.get("rate") or 24.0)
                dur_t = (float(in_off.get("value", 0.0)) + float(out_off.get("value", 0.0))) / rate
                transitions_s.append(dur_t)
            elif schema.startswith("Clip"):
                media_ref = ch.get("media_reference") or {}
                if not media_ref and isinstance(ch.get("media_references"), dict):
                    active_key = ch.get("active_media_reference_key", "DEFAULT_MEDIA")
                    media_ref = ch["media_references"].get(active_key) or next(
                        iter(ch["media_references"].values()), {}
                    )
                url = media_ref.get("target_url", "") if isinstance(media_ref, dict) else ""
                sr = ch.get("source_range", {}).get("duration", {})
                rate = float(sr.get("rate") or 24.0)
                dur_s = float(sr.get("value", 48.0)) / rate
                entry = {"path": url, "duration_s": dur_s, "name": ch.get("name", "")}
                if kind == "video":
                    video_clips.append(entry)
                elif kind == "audio":
                    if "bgm" in tname and bgm_wav is None:
                        bgm_wav = url
                    elif "sfx" in tname and sfx_wav is None:
                        sfx_wav = url
                    else:
                        dialogue_wavs.append(entry)

    _ensure_kit_root_on_path()
    import otio_timeline  # type: ignore

    otio_fps = float(
        (otio_doc.get("metadata") or {}).get("fps")
        or (otio_doc.get("global_start_time") or {}).get("rate")
        or 24.0
    )
    resolved_profile = "vod_16lufs" if delivery_profile == "web_16lufs" else delivery_profile

    effective_dialogue = dialogue_wavs or [{"path": "dialogue_silence.wav", "duration_s": sum(v["duration_s"] for v in video_clips) or 1.0}]
    fg_res = otio_timeline.build_ffmpeg_master_filtergraph(
        video_clips=video_clips,
        dialogue_wavs=effective_dialogue,
        bgm_wav=bgm_wav,
        sfx_wav=sfx_wav,
        transitions_s=transitions_s or None,
        delivery_profile=resolved_profile,
        subtitle_ass=subtitle_ass,
        fps=otio_fps,
    )

    out_mp4 = str(p.with_suffix(".master.mp4"))
    cmd = fg_res.get("ffmpeg_command") or fg_res.get("command")
    if not cmd:
        filter_complex = (
            fg_res.get("filter_complex")
            or fg_res.get("filter_complex_pass1")
            or fg_res.get("filtergraph", "")
        )
        cmd = ["ffmpeg", "-y"]
        for vc in video_clips:
            cmd.extend(["-i", str(vc["path"])])
        for dw in dialogue_wavs:
            cmd.extend(["-i", str(dw["path"])])
        if bgm_wav:
            cmd.extend(["-i", str(bgm_wav)])
        if sfx_wav:
            cmd.extend(["-i", str(sfx_wav)])
        if filter_complex:
            cmd.extend(["-filter_complex", filter_complex])
        cmd.extend(["-c:v", "libx264", "-tune", "animation", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", out_mp4])

    result: Dict[str, Any] = {
        "ok": True,
        "otio_path": str(p.resolve()),
        "output_path": out_mp4,
        "delivery_profile": delivery_profile,
        "subtitle_ass": subtitle_ass,
        "dry_run": bool(dry_run),
        "filtergraph": fg_res,
        "ffmpeg_command": cmd,
    }

    if not dry_run:
        try:
            exec_res = otio_timeline.execute_xfade_master_export(
                video_clips=video_clips,
                out_mp4=out_mp4,
                dialogue_wavs=dialogue_wavs,
                bgm_wav=bgm_wav,
                sfx_wav=sfx_wav,
                transitions_s=transitions_s or None,
                delivery_profile=resolved_profile,
                subtitle_ass=subtitle_ass,
                fps=int(round(otio_fps)),
            )
            result.update(
                {
                    "ok": True,
                    "out_mp4": exec_res["out_mp4"],
                    "output_path": exec_res["out_mp4"],
                    "expected_duration_s": exec_res["expected_duration_s"],
                    "actual_video_duration_s": exec_res["actual_video_duration_s"],
                    "actual_audio_duration_s": exec_res["actual_audio_duration_s"],
                    "drift_s": exec_res["drift_s"],
                    "schedule": exec_res["schedule"],
                    "audio_loudness": exec_res["audio_loudness"],
                    "export": exec_res,
                }
            )
        except Exception as exc:
            result["ok"] = False
            result["error"] = str(exc)

    return result


# ---------------------------------------------------------------------------
# Tool 12: cache_status_and_prune
# ---------------------------------------------------------------------------

def cache_status_and_prune(
    cache_dir: str = ".shot_cache",
    active_keys: Optional[List[str]] = None,
    dry_run: bool = True,
) -> Dict[str, Any]:
    """Lazy-import content_cache and return cache stats & prune report."""
    _ensure_kit_root_on_path()
    try:
        import content_cache  # type: ignore

        cache = content_cache.ShotContentCache(cache_dir)
        status = cache.status()
        prune_report = (
            cache.prune_orphans(active_keys, dry_run=dry_run)
            if active_keys is not None
            else {"dry_run": bool(dry_run), "pruned_count": 0, "pruned_keys": []}
        )
        return {
            "ok": True,
            "cache_dir": str(Path(cache_dir).resolve()),
            "dry_run": bool(dry_run),
            "status": _to_jsonable(status),
            "prune_report": _to_jsonable(prune_report),
        }
    except ImportError as exc:
        return {"ok": False, "error": f"content_cache module unavailable: {exc}"}


# ---------------------------------------------------------------------------
# Tool Dispatcher
# ---------------------------------------------------------------------------

TOOL_HANDLERS: Dict[str, Callable[..., Dict[str, Any]]] = {
    "catalog_search": catalog_search,
    "cast_register_character": cast_register_character,
    "scene_create_set": scene_create_set,
    "audio_synthesize_dialogue": audio_synthesize_dialogue,
    "episode_validate_blocking": episode_validate_blocking,
    "shot_preview_animatic": shot_preview_animatic,
    "shot_render": shot_render,
    "shot_inspect_qa": shot_inspect_qa,
    "shot_patch": shot_patch,
    "timeline_build_otio": timeline_build_otio,
    "episode_master_export": episode_master_export,
    "cache_status_and_prune": cache_status_and_prune,
}


def dispatch_tool(tool_name: str, arguments: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    handler = TOOL_HANDLERS.get(tool_name)
    if handler is None:
        return {"ok": False, "error": f"Unknown tool: {tool_name!r}", "available_tools": list(TOOL_HANDLERS.keys())}
    kwargs = arguments if isinstance(arguments, dict) else {}
    try:
        return handler(**kwargs)
    except TypeError as exc:
        return {"ok": False, "error": f"Invalid arguments for {tool_name}: {exc}"}
    except Exception as exc:
        return {"ok": False, "error": f"Tool {tool_name} failed: {exc}"}


# ---------------------------------------------------------------------------
# Pure-Stdlib JSON-RPC 2.0 MCP Stdio Server
# ---------------------------------------------------------------------------

def handle_mcp_request(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Process a single JSON-RPC 2.0 MCP request; return None for notifications."""
    req_id = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}

    if method == "notifications/initialized" or (req_id is None and method.startswith("notifications/")):
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": KIT_VERSION},
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SCHEMA}}

    if method == "tools/call":
        tool_name = params.get("name", "")
        arguments = params.get("arguments") or {}
        if tool_name not in TOOL_HANDLERS:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": f"Unknown tool: {tool_name!r}"},
            }
        result = dispatch_tool(tool_name, arguments)
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}],
                "isError": not bool(result.get("ok", True)),
            },
        }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method!r}"},
    }


def run_mcp_stdio() -> int:
    """Run newline-delimited JSON-RPC 2.0 MCP server over stdin/stdout."""
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
            if not isinstance(msg, dict):
                raise ValueError("JSON-RPC payload must be an object")
        except Exception as exc:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}}
            sys.stdout.write(json.dumps(err, ensure_ascii=False) + "\n")
            sys.stdout.flush()
            continue

        resp = handle_mcp_request(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def _load_cli_input(input_arg: Optional[str]) -> Dict[str, Any]:
    if not input_arg:
        return {}
    p = Path(input_arg)
    if p.exists() and p.is_file():
        with p.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
    else:
        data = json.loads(input_arg)
    if not isinstance(data, dict):
        raise ValueError("CLI --input JSON must decode to an object")
    return data


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent_facade.py",
        description=f"Kit v{KIT_VERSION} 12-Tool Thin Agent Facade (CLI + MCP Stdio Server)",
    )
    parser.add_argument("tool_name", nargs="?", help="Tool name to invoke in CLI mode.")
    parser.add_argument("--list-tools", action="store_true", help="List the 12-tool JSON schema contract.")
    parser.add_argument("--mcp-stdio", action="store_true", help="Run JSON-RPC 2.0 MCP server over stdin/stdout.")
    parser.add_argument("--input", dest="input_json", default=None, help="JSON file path or inline JSON string.")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit machine-readable JSON output.")
    args = parser.parse_args(argv)

    if args.mcp_stdio:
        return run_mcp_stdio()

    if args.list_tools:
        schema_bytes = len(json.dumps(TOOLS_SCHEMA, ensure_ascii=False).encode("utf-8"))
        payload = {
            "kit_version": KIT_VERSION,
            "tool_count": len(TOOLS_SCHEMA),
            "schema_bytes": schema_bytes,
            "estimated_tokens": round(schema_bytes / 3.8, 1),
            "tools": TOOLS_SCHEMA,
        }
        if args.as_json:
            print(json.dumps(payload, ensure_ascii=False))
        else:
            for t in TOOLS_SCHEMA:
                print(f"- {t['name']}: {t['description']}")
        return 0

    if not args.tool_name:
        parser.print_help()
        return 2

    try:
        tool_args = _load_cli_input(args.input_json)
    except Exception as exc:
        err = {"ok": False, "error": f"Failed to parse --input: {exc}"}
        print(json.dumps(err, ensure_ascii=False))
        return 1

    result = dispatch_tool(args.tool_name, tool_args)
    print(json.dumps(result, ensure_ascii=False, indent=None if args.as_json else 2))
    return 0 if result.get("ok", False) else 1


if __name__ == "__main__":
    raise SystemExit(main())
