#!/usr/bin/env python3
"""
prop_character_binding.py — Single-Source-of-Truth Reactive Prop-to-Character Binding Engine (Kit v100.0.0).

Fixes the critical architectural disconnect in v99.0.0 where upgrading a prop in
`propslib.py` or `weapon_archery.py` did NOT automatically update characters holding
legacy prop keys (e.g. `gada_kaumodaki`, `gandiva_bow`, `vijaya_bow`, `shankha_d`,
`damaru`, `japamala`, `padma_d`, `gada`) or hardcoded local prop overrides.

Key Capabilities:
1. Canonical `PropBindingSpec` registry unifying `propslib.PROPS` and `weapon_archery`.
2. `PROP_ALIAS_REDIRECTS` mapping all legacy character prop keys to their live upgraded
   `propslib.py` / `weapon_archery.py` counterparts.
3. `CHARACTER_PROP_MANIFEST` declaring each canon character's signature props, grip
   offsets, hand poses, and view-aware scaling.
4. `sync_all_character_props()` reactive hook that binds `crayon_human.PROPS` to live
   delegating callables so ANY edit to `propslib.py` propagates immediately to every
   character without restarting or editing character modules.
5. `compute_prop_hash()` & `audit_prop_character_sync()` for deterministic cache
   invalidation and QA gate enforcement (0 stale/disconnected props).
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

KIT_VERSION = "100.0.0"


@dataclass(frozen=True)
class PropBindingSpec:
    """Canonical metadata binding a prop renderer to character hand/back sockets."""
    prop_id: str
    source_module: str
    source_key: str
    hand_pose: str = "grip"
    grip_dx: float = 0.0
    grip_dy: float = 0.0
    grip_angle_deg: float = 0.0
    two_handed: bool = False
    z_layer: str = "front"
    socket: str = "right_hand"
    scale_by_view: Dict[str, float] = field(
        default_factory=lambda: {"front": 1.0, "3/4": 0.98, "side": 0.96, "back": 0.95, "3/4_back": 0.96}
    )
    aliases: Tuple[str, ...] = ()


# Legacy character prop keys -> canonical upgraded propslib.py keys
PROP_ALIAS_REDIRECTS: Dict[str, str] = {
    "gada_kaumodaki": "kaumodaki",
    "gandiva_bow": "gandiva",
    "vijaya_bow": "vijaya",
    "kodanda_bow": "kodanda",
    "sharnga_bow": "sharnga",
    "pinaka_bow": "pinaka",
    "bhishma_bow": "gangeya_bow",
    "drona_bow": "acharya_bow",
    "shankha": "shankha_conch",
    "shankha_d": "shankha_conch",
    "conch": "shankha_conch",
    "damaru": "damaru_prop",
    "japamala": "japa_mala",
    "akshamala": "japa_mala",
    "padma": "lotus_bloom",
    "padma_d": "lotus_bloom",
    "lotus": "lotus_bloom",
    "naga_pasha": "nagapasha",
    "dhanush_bare": "kodanda",
    "dhanush_d": "sharnga",
    "pustaka": "palm_manuscript",
    "guru_pustaka": "palm_manuscript",
}

# Canon character -> signature props with character-specific overrides
CHARACTER_PROP_MANIFEST: Dict[str, Dict[str, Any]] = {
    "krishna": {
        "primary": "bansuri",
        "secondary": "kaumodaki",
        "ceremonial": "shankha_conch",
        "bow": "sharnga",
        "gada": "kaumodaki",
    },
    "vishnu": {
        "primary": "kaumodaki",
        "secondary": "shankha_conch",
        "ceremonial": "lotus_bloom",
        "bow": "sharnga",
        "gada": "kaumodaki",
    },
    "shiva": {
        "primary": "damaru_prop",
        "bow": "pinaka",
        "ceremonial": "kamandalu",
    },
    "rama": {
        "primary": "kodanda",
        "bow": "kodanda",
    },
    "arjuna": {
        "primary": "gandiva",
        "bow": "gandiva",
    },
    "karna": {
        "primary": "vijaya",
        "bow": "vijaya",
    },
    "bhima": {
        "primary": "bhima_gada",
        "gada": "bhima_gada",
    },
    "duryodhana": {
        "primary": "duryodhana_gada",
        "gada": "duryodhana_gada",
    },
    "hanuman": {
        "primary": "hanuman_gada",
        "gada": "hanuman_gada",
    },
    "saraswati": {
        "primary": "veena",
        "secondary": "japa_mala",
        "ceremonial": "palm_manuscript",
    },
    "brahma": {
        "primary": "kamandalu",
        "secondary": "japa_mala",
        "ceremonial": "palm_manuscript",
    },
    "bhishma": {
        "primary": "gangeya_bow",
        "bow": "gangeya_bow",
    },
    "drona": {
        "primary": "acharya_bow",
        "bow": "acharya_bow",
    },
    "ashwatthama": {
        "primary": "raudra_bow",
        "bow": "raudra_bow",
    },
    "abhimanyu": {
        "primary": "abhimanyu_bow",
        "bow": "abhimanyu_bow",
    },
    "rishi": {
        "primary": "kamandalu",
        "secondary": "japa_mala",
        "ceremonial": "palm_manuscript",
    },
}

# Canonical prop metadata specs
PROP_SPECS: Dict[str, PropBindingSpec] = {
    "kaumodaki": PropBindingSpec("kaumodaki", "propslib", "kaumodaki", hand_pose="grip", grip_dy=-4.0, aliases=("gada_kaumodaki",)),
    "hanuman_gada": PropBindingSpec("hanuman_gada", "propslib", "hanuman_gada", hand_pose="grip", grip_dy=-5.0),
    "bhima_gada": PropBindingSpec("bhima_gada", "propslib", "bhima_gada", hand_pose="grip", grip_dy=-6.0, two_handed=True),
    "duryodhana_gada": PropBindingSpec("duryodhana_gada", "propslib", "duryodhana_gada", hand_pose="grip", grip_dy=-5.0),
    "gandiva": PropBindingSpec("gandiva", "propslib", "gandiva", hand_pose="grip", two_handed=True, aliases=("gandiva_bow",)),
    "vijaya": PropBindingSpec("vijaya", "propslib", "vijaya", hand_pose="grip", two_handed=True, aliases=("vijaya_bow",)),
    "kodanda": PropBindingSpec("kodanda", "propslib", "kodanda", hand_pose="grip", two_handed=True, aliases=("kodanda_bow", "dhanush_bare")),
    "sharnga": PropBindingSpec("sharnga", "propslib", "sharnga", hand_pose="grip", two_handed=True, aliases=("sharnga_bow", "dhanush_d")),
    "pinaka": PropBindingSpec("pinaka", "propslib", "pinaka", hand_pose="grip", two_handed=True, aliases=("pinaka_bow",)),
    "gangeya_bow": PropBindingSpec("gangeya_bow", "propslib", "gangeya_bow", hand_pose="grip", two_handed=True, aliases=("bhishma_bow",)),
    "acharya_bow": PropBindingSpec("acharya_bow", "propslib", "acharya_bow", hand_pose="grip", two_handed=True, aliases=("drona_bow",)),
    "raudra_bow": PropBindingSpec("raudra_bow", "propslib", "raudra_bow", hand_pose="grip", two_handed=True),
    "shweta_bow": PropBindingSpec("shweta_bow", "propslib", "shweta_bow", hand_pose="grip", two_handed=True),
    "uttara_bow": PropBindingSpec("uttara_bow", "propslib", "uttara_bow", hand_pose="grip", two_handed=True),
    "abhimanyu_bow": PropBindingSpec("abhimanyu_bow", "propslib", "abhimanyu_bow", hand_pose="grip", two_handed=True),
    "bansuri": PropBindingSpec("bansuri", "propslib", "bansuri", hand_pose="flute", two_handed=True, grip_angle_deg=-8.0),
    "veena": PropBindingSpec("veena", "propslib", "veena", hand_pose="open", two_handed=True, grip_angle_deg=12.0),
    "shankha_conch": PropBindingSpec("shankha_conch", "propslib", "shankha_conch", hand_pose="grip", aliases=("shankha", "shankha_d", "conch")),
    "damaru_prop": PropBindingSpec("damaru_prop", "propslib", "damaru_prop", hand_pose="grip", aliases=("damaru",)),
    "kamandalu": PropBindingSpec("kamandalu", "propslib", "kamandalu", hand_pose="grip"),
    "japa_mala": PropBindingSpec("japa_mala", "propslib", "japa_mala", hand_pose="dhyana", aliases=("japamala", "akshamala")),
    "lotus_bloom": PropBindingSpec("lotus_bloom", "propslib", "lotus_bloom", hand_pose="open", aliases=("padma", "padma_d", "lotus")),
    "palm_manuscript": PropBindingSpec("palm_manuscript", "propslib", "palm_manuscript", hand_pose="open", aliases=("pustaka", "guru_pustaka")),
    "aarti_thali": PropBindingSpec("aarti_thali", "propslib", "aarti_thali", hand_pose="open"),
    "kalasha": PropBindingSpec("kalasha", "propslib", "kalasha", hand_pose="grip"),
    "nagapasha": PropBindingSpec("nagapasha", "propslib", "nagapasha", hand_pose="grip", aliases=("naga_pasha",)),
}

_PROP_VERSION_CACHE: Dict[str, str] = {}
_SYNC_INSTALLED: bool = False


class _DummyPropContext:
    """Lightweight figure stub for deterministic prop hashing and standalone inspection."""
    def __init__(self) -> None:
        self._id_counter = 0
        self.defs: List[str] = []

    def uid(self, prefix: str = "pr") -> str:
        self._id_counter += 1
        return f"{prefix}_{self._id_counter}"


def resolve_canonical_prop_key(prop_name: str, character_name: Optional[str] = None) -> str:
    """Resolve any legacy or generic prop key to its canonical propslib.py key.

    When `character_name` is provided and `prop_name` is a generic class like `'gada'`
    or `'bow'`, upgrades automatically to that character's signature weapon (e.g.
    `('gada', 'hanuman') -> 'hanuman_gada'`, `('gada', 'duryodhana') -> 'duryodhana_gada'`,
    `('gada', 'vishnu') -> 'kaumodaki'`, `('bow', 'arjuna') -> 'gandiva'`).
    """
    key = str(prop_name or "").strip().lower()
    if not key:
        return key
    if character_name:
        ckey = str(character_name).strip().lower()
        manifest = CHARACTER_PROP_MANIFEST.get(ckey)
        if manifest:
            if key in ("gada", "mace") and "gada" in manifest:
                return manifest["gada"]
            if key in ("bow", "dhanush", "dhanush_bare") and "bow" in manifest:
                return manifest["bow"]
    return PROP_ALIAS_REDIRECTS.get(key, key)


def _make_live_propslib_proxy(canonical_key: str) -> Callable[[Any], str]:
    """Create a dynamic delegating proxy that ALWAYS calls the live `propslib.PROPS[canonical_key]`.

    Because it resolves `propslib.PROPS[canonical_key]` at call time rather than import time,
    any runtime or file update to `propslib.py` immediately takes effect on every character.
    """
    def _proxy(fig: Any) -> str:
        import propslib
        fn = propslib.PROPS.get(canonical_key)
        if fn is None:
            raise KeyError(f"Canonical prop '{canonical_key}' missing from propslib.PROPS")
        return fn(fig)
    _proxy.__name__ = f"live_prop_{canonical_key}"
    _proxy.__doc__ = f"Reactive live proxy delegating to propslib.PROPS['{canonical_key}']."
    _proxy._reactive_prop_key = canonical_key  # type: ignore[attr-defined]
    _proxy._is_reactive_prop_proxy = True  # type: ignore[attr-defined]
    return _proxy


def sync_all_character_props(*, force: bool = False) -> Dict[str, Any]:
    """Bind `crayon_human.PROPS` dynamically to `propslib.PROPS` for all canonical props and legacy aliases.

    Returns a sync summary dict with bound counts and active prop hashes.
    """
    global _SYNC_INSTALLED
    import propslib
    import crayon_human as ch

    bound_canonical: List[str] = []
    bound_aliases: List[str] = []

    # 1. Bind every key in propslib.PROPS via live proxy (never stale copy)
    for key in sorted(propslib.PROPS.keys()):
        ch.PROPS[key] = _make_live_propslib_proxy(key)
        bound_canonical.append(key)

    # 2. Bind every legacy alias in PROP_ALIAS_REDIRECTS so old character code auto-upgrades
    for legacy_key, canonical_key in sorted(PROP_ALIAS_REDIRECTS.items()):
        if canonical_key in propslib.PROPS:
            ch.PROPS[legacy_key] = _make_live_propslib_proxy(canonical_key)
            bound_aliases.append(f"{legacy_key}->{canonical_key}")

    _SYNC_INSTALLED = True
    return {
        "kit_version": KIT_VERSION,
        "bound_canonical_count": len(bound_canonical),
        "bound_alias_count": len(bound_aliases),
        "bound_canonical": bound_canonical,
        "bound_aliases": bound_aliases,
    }


def resolve_prop_for_character(
    character_name: str,
    prop_name: Optional[str] = None,
    *,
    view: str = "front",
) -> Dict[str, Any]:
    """Resolve the live prop callable, canonical key, spec, and content hash for a character."""
    if not _SYNC_INSTALLED:
        sync_all_character_props()
    import propslib

    ckey = str(character_name or "").strip().lower()
    if not prop_name:
        manifest = CHARACTER_PROP_MANIFEST.get(ckey, {})
        prop_name = manifest.get("primary", "kaumodaki")

    canonical_key = resolve_canonical_prop_key(prop_name, character_name=ckey)
    spec = PROP_SPECS.get(
        canonical_key,
        PropBindingSpec(canonical_key, "propslib", canonical_key),
    )
    fn = propslib.PROPS.get(canonical_key)
    prop_hash = compute_prop_hash(canonical_key) if fn is not None else ""
    view_norm = str(view or "front").strip().lower()
    scale = spec.scale_by_view.get(view_norm, 1.0)
    return {
        "character": ckey,
        "requested_prop": prop_name,
        "canonical_prop": canonical_key,
        "spec": spec,
        "renderer": _make_live_propslib_proxy(canonical_key) if fn is not None else None,
        "prop_hash": prop_hash,
        "view_scale": scale,
    }


def compute_prop_hash(prop_name: str) -> str:
    """Compute a deterministic 16-char SHA-256 hash of a prop's live rendered SVG."""
    import propslib
    canonical = resolve_canonical_prop_key(prop_name)
    fn = propslib.PROPS.get(canonical)
    if fn is None:
        return ""
    ctx = _DummyPropContext()
    svg = str(fn(ctx))
    digest = hashlib.sha256(svg.encode("utf-8")).hexdigest()[:16]
    _PROP_VERSION_CACHE[canonical] = digest
    return digest


def render_character_prop_svg(
    character_name: str,
    prop_name: Optional[str] = None,
    fig: Optional[Any] = None,
    *,
    view: str = "front",
) -> Tuple[str, str]:
    """Render a character's live prop SVG and return `(svg_fragment, prop_hash)`."""
    info = resolve_prop_for_character(character_name, prop_name, view=view)
    renderer = info["renderer"]
    if renderer is None:
        return "", ""
    ctx = fig if fig is not None else _DummyPropContext()
    return str(renderer(ctx)), str(info["prop_hash"])


def audit_prop_character_sync() -> Dict[str, Any]:
    """Verify that every canonical prop and legacy alias in `crayon_human.PROPS` is live-synced to `propslib.PROPS`.

    Used as a QA gate to prevent silent prop drift across future kit releases.
    """
    if not _SYNC_INSTALLED:
        sync_all_character_props()
    import propslib
    import crayon_human as ch

    issues: List[str] = []
    verified_canonical = 0
    verified_aliases = 0
    hashes: Dict[str, str] = {}

    for key in sorted(propslib.PROPS.keys()):
        bound_fn = ch.PROPS.get(key)
        if bound_fn is None:
            issues.append(f"MISSING_IN_CRAYON_HUMAN: {key}")
            continue
        if not getattr(bound_fn, "_is_reactive_prop_proxy", False):
            issues.append(f"STALE_STATIC_COPY: crayon_human.PROPS['{key}'] is not a reactive proxy")
            continue
        # Verify identical live SVG output
        ctx_a, ctx_b = _DummyPropContext(), _DummyPropContext()
        svg_src = str(propslib.PROPS[key](ctx_a))
        svg_dst = str(bound_fn(ctx_b))
        if svg_src != svg_dst:
            issues.append(f"SVG_MISMATCH: {key}")
            continue
        hashes[key] = hashlib.sha256(svg_src.encode("utf-8")).hexdigest()[:16]
        verified_canonical += 1

    for alias, canonical in sorted(PROP_ALIAS_REDIRECTS.items()):
        if canonical not in propslib.PROPS:
            continue
        bound_fn = ch.PROPS.get(alias)
        if bound_fn is None or getattr(bound_fn, "_reactive_prop_key", None) != canonical:
            issues.append(f"UNBOUND_ALIAS: {alias} -> {canonical}")
            continue
        verified_aliases += 1

    # Verify every manifest character resolves cleanly
    manifest_ok = 0
    for cname, cfg in sorted(CHARACTER_PROP_MANIFEST.items()):
        primary = cfg.get("primary", "")
        if primary not in propslib.PROPS:
            issues.append(f"MANIFEST_BROKEN: {cname}.{primary} not in propslib.PROPS")
        else:
            manifest_ok += 1

    return {
        "status": "PASS" if not issues else "FAIL",
        "kit_version": KIT_VERSION,
        "verified_canonical": verified_canonical,
        "verified_aliases": verified_aliases,
        "manifest_characters_verified": manifest_ok,
        "issues": issues,
        "prop_hashes": hashes,
    }


def verify_live_prop_propagation(prop_key: str = "kaumodaki") -> Dict[str, Any]:
    """Self-test proving that mutating `propslib.PROPS[prop_key]` immediately propagates to `crayon_human.PROPS` and legacy aliases."""
    if not _SYNC_INSTALLED:
        sync_all_character_props()
    import propslib
    import crayon_human as ch

    orig_fn = propslib.PROPS[prop_key]
    marker = f"<!-- prop_propagation_probe_{prop_key} -->"
    try:
        propslib.PROPS[prop_key] = lambda f: orig_fn(f) + marker
        ctx = _DummyPropContext()
        direct_out = ch.PROPS[prop_key](ctx)
        direct_ok = marker in direct_out

        # Also check any legacy alias pointing to prop_key
        alias_checks: Dict[str, bool] = {}
        for alias, target in PROP_ALIAS_REDIRECTS.items():
            if target == prop_key:
                alias_out = ch.PROPS[alias](_DummyPropContext())
                alias_checks[alias] = marker in alias_out
        all_ok = direct_ok and all(alias_checks.values())
        return {
            "status": "PASS" if all_ok else "FAIL",
            "prop_key": prop_key,
            "direct_propagated": direct_ok,
            "alias_propagated": alias_checks,
        }
    finally:
        propslib.PROPS[prop_key] = orig_fn




class ReactivePropDict(dict):
    """Drop-in dict subclass for `crayon_human.PROPS` that enforces Single-Source-of-Truth.

    - Reads for any canonical prop or legacy alias ALWAYS delegate live to `propslib.PROPS`.
    - Attempts by legacy modules (e.g. `myth_gods.py`) to overwrite canonical props via
      `PROPS.update(...)` or `PROPS[k] = ...` are silently blocked & logged in `shadow_attempts`,
      while non-canonical extension props remain fully supported.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__()
        self.shadow_attempts: List[str] = []
        self.update(*args, **kwargs)

    def _canonical_in_propslib(self, key: str) -> Optional[str]:
        import propslib
        canon = PROP_ALIAS_REDIRECTS.get(str(key), str(key))
        if canon in propslib.PROPS:
            return canon
        return None

    def __getitem__(self, key: str) -> Callable[[Any], str]:
        canon = self._canonical_in_propslib(key)
        if canon is not None:
            return _make_live_propslib_proxy(canon)
        return super().__getitem__(key)

    def get(self, key: str, default: Any = None) -> Any:
        canon = self._canonical_in_propslib(key)
        if canon is not None:
            return _make_live_propslib_proxy(canon)
        return super().get(key, default)

    def __contains__(self, key: object) -> bool:
        if isinstance(key, str) and self._canonical_in_propslib(key) is not None:
            return True
        return super().__contains__(key)

    def __setitem__(self, key: str, value: Any) -> None:
        if getattr(value, "_is_reactive_prop_proxy", False):
            super().__setitem__(key, value)
            return
        if self._canonical_in_propslib(key) is not None:
            if key not in self.shadow_attempts:
                self.shadow_attempts.append(key)
            return
        super().__setitem__(key, value)

    def update(self, *args: Any, **kwargs: Any) -> None:
        items = dict(*args, **kwargs)
        for k, v in items.items():
            self[k] = v


USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Import prop_character_binding and call sync_all_character_props() (auto-invoked by "
        "crayon_human.py and puppet_quick_api.py) so every prop update in propslib.py immediately "
        "propagates to every deity, hero, and legacy prop alias without stale copies."
    ),
    "key_exports": [
        "sync_all_character_props() -> dict: binds crayon_human.PROPS via live reactive proxies.",
        "resolve_canonical_prop_key(prop_name, character_name=None) -> str: upgrades generic/legacy keys.",
        "resolve_prop_for_character(character_name, prop_name=None, view='front') -> dict.",
        "compute_prop_hash(prop_name) -> str: 16-char SHA-256 hash for render-cache invalidation.",
        "audit_prop_character_sync() -> dict: QA gate verifying 0 stale prop overrides.",
        "verify_live_prop_propagation(prop_key='kaumodaki') -> dict: live mutation propagation probe.",
    ],
    "constraints": (
        "Never copy SVG strings or static lambdas into character modules; always resolve through "
        "propslib.PROPS via reactive proxies."
    ),
}

__all__ = [
    "KIT_VERSION",
    "PropBindingSpec",
    "PROP_ALIAS_REDIRECTS",
    "CHARACTER_PROP_MANIFEST",
    "PROP_SPECS",
    "resolve_canonical_prop_key",
    "sync_all_character_props",
    "resolve_prop_for_character",
    "compute_prop_hash",
    "render_character_prop_svg",
    "audit_prop_character_sync",
    "verify_live_prop_propagation",
    "ReactivePropDict",
    "USAGE_NOTES",
]
