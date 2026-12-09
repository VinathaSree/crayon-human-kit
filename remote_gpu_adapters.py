#!/usr/bin/env python3
"""
remote_gpu_adapters.py — P3.1 Remote GPU ComfyUI & AniSora HTTP Adapters (Kit v122.0.0)
========================================================================================

Pure-stdlib ``urllib.request`` HTTP clients for optional remote GPU generation backends:
  1. ``ComfyUIBackdropAdapter`` — ComfyUI Qwen-Image-2.1 multiplane set generation
     (configured via ``endpoint_url`` or ``KIT_COMFYUI_URL``).
  2. ``AniSoraSakugaAdapter`` — Index-AniSora v3.2 / AniDoc hero sakuga clip generation
     with optional base64 start/end anchor frame upload
     (configured via ``endpoint_url`` or ``KIT_ANISORA_URL``).

Both adapters degrade gracefully to local CPU procedural execution whenever no remote
endpoint URL is configured or when the remote HTTP service errors or times out.
"""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

__all__ = [
    "ComfyUIBackdropAdapter",
    "AniSoraSakugaAdapter",
]

_DEFAULT_LAYER_NAMES = [
    "far_sky_horizon",
    "distant_architecture_mountains",
    "midground_stage",
    "foreground_framing",
    "atmospheric_particles",
    "near_foreground_silhouette",
    "lighting_wash_plane",
    "vignette_overlay",
]


def _normalize_url(endpoint_url: Optional[str], env_var: str) -> Optional[str]:
    raw = endpoint_url if endpoint_url is not None else os.environ.get(env_var)
    if isinstance(raw, str):
        cleaned = raw.strip()
        if cleaned:
            return cleaned
    return None


def _post_json(url: str, payload: Dict[str, Any], timeout_s: float) -> Dict[str, Any]:
    """Send a JSON HTTP POST request using pure stdlib urllib.request."""
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Kit-v122-RemoteGPUAdapter/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=float(timeout_s)) as resp:
        status = getattr(resp, "status", None)
        if status is None and hasattr(resp, "getcode"):
            status = resp.getcode()
        if status != 200:
            raise urllib.error.HTTPError(
                url=url,
                code=int(status or 500),
                msg=f"Unexpected HTTP status {status}",
                hdrs=resp.headers,
                fp=None,
            )
        raw_bytes = resp.read()
    decoded = json.loads(raw_bytes.decode("utf-8"))
    if not isinstance(decoded, dict):
        raise ValueError(f"Expected JSON object response from {url}, got {type(decoded).__name__}")
    return decoded


def _resolve_procedural_backdrop(
    scene_id: str,
    env_preset: str,
    width: int,
    height: int,
    multiplane_depth: int,
) -> tuple[str, List[Dict[str, Any]]]:
    """Resolve env_preset via local high_detail_backdrop_router and build procedural layer specs."""
    resolved_preset = env_preset
    router_source = "procedural_preset_passthrough"
    try:
        import high_detail_backdrop_router as hdbr  # type: ignore

        if hasattr(hdbr, "resolve_high_detail_preset"):
            resolved_preset = hdbr.resolve_high_detail_preset(env_preset)
            router_source = "high_detail_backdrop_router"
    except Exception:
        resolved_preset = env_preset

    depth = max(1, int(multiplane_depth))
    layers: List[Dict[str, Any]] = []
    for idx in range(depth):
        name = _DEFAULT_LAYER_NAMES[idx] if idx < len(_DEFAULT_LAYER_NAMES) else f"plane_{idx}"
        parallax = round(0.15 + (idx / float(max(1, depth - 1))) * 0.85, 3) if depth > 1 else 0.5
        layers.append(
            {
                "layer_index": idx,
                "name": name,
                "depth_z": idx,
                "parallax_factor": parallax,
                "scene_id": scene_id,
                "env_preset": resolved_preset,
                "width": int(width),
                "height": int(height),
                "source": router_source,
            }
        )
    return resolved_preset, layers


def _encode_frame_b64(frame_path: Optional[str]) -> Optional[str]:
    """Read an image frame from disk and return standard base64 ASCII string."""
    if not frame_path:
        return None
    p = Path(frame_path)
    if not p.is_file():
        raise FileNotFoundError(f"Anchor frame not found: {frame_path}")
    return base64.b64encode(p.read_bytes()).decode("ascii")


class ComfyUIBackdropAdapter:
    """HTTP adapter for remote ComfyUI Qwen-Image-2.1 multiplane backdrop generation."""

    def __init__(self, endpoint_url: Optional[str] = None, timeout_s: float = 30.0) -> None:
        self.endpoint_url: Optional[str] = _normalize_url(endpoint_url, "KIT_COMFYUI_URL")
        self.timeout_s: float = float(timeout_s)

    def generate_multiplane_set(
        self,
        scene_id: str,
        prompt: str,
        env_preset: str,
        *,
        width: int = 1920,
        height: int = 1080,
        multiplane_depth: int = 3,
    ) -> Dict[str, Any]:
        """Generate multiplane backdrop layers via ComfyUI HTTP endpoint or CPU fallback."""
        depth = max(1, int(multiplane_depth))

        if not self.endpoint_url:
            resolved_preset, layers = _resolve_procedural_backdrop(
                scene_id=scene_id,
                env_preset=env_preset,
                width=width,
                height=height,
                multiplane_depth=depth,
            )
            return {
                "backend": "procedural_cpu_fallback",
                "remote_endpoint": self.endpoint_url,
                "fallback_reason": "KIT_COMFYUI_URL is not configured",
                "scene_id": scene_id,
                "env_preset": resolved_preset,
                "multiplane_depth": depth,
                "layers": layers,
            }

        payload = {
            "scene_id": scene_id,
            "prompt": prompt,
            "env_preset": env_preset,
            "width": int(width),
            "height": int(height),
            "multiplane_depth": depth,
        }
        try:
            resp = _post_json(self.endpoint_url, payload, timeout_s=self.timeout_s)
            return {
                "backend": "remote_comfyui_qwen_image",
                "remote_endpoint": self.endpoint_url,
                "scene_id": scene_id,
                "layers": resp.get("layers", []),
                "raw_response": resp,
            }
        except Exception as exc:
            resolved_preset, layers = _resolve_procedural_backdrop(
                scene_id=scene_id,
                env_preset=env_preset,
                width=width,
                height=height,
                multiplane_depth=depth,
            )
            return {
                "backend": "procedural_cpu_fallback",
                "remote_endpoint": self.endpoint_url,
                "fallback_reason": str(exc),
                "scene_id": scene_id,
                "env_preset": resolved_preset,
                "multiplane_depth": depth,
                "layers": layers,
            }


class AniSoraSakugaAdapter:
    """HTTP adapter for remote Index-AniSora v3.2 / AniDoc hero sakuga clip generation."""

    def __init__(self, endpoint_url: Optional[str] = None, timeout_s: float = 60.0) -> None:
        self.endpoint_url: Optional[str] = _normalize_url(endpoint_url, "KIT_ANISORA_URL")
        self.timeout_s: float = float(timeout_s)

    def generate_hero_sakuga_clip(
        self,
        shot_id: str,
        prompt: str,
        *,
        start_frame_path: Optional[str] = None,
        end_frame_path: Optional[str] = None,
        duration_s: float = 2.5,
        fps: int = 24,
    ) -> Dict[str, Any]:
        """Generate a hero sakuga clip via remote AniSora HTTP endpoint or CPU fallback."""
        if not self.endpoint_url:
            return {
                "backend": "procedural_cpu_fallback",
                "remote_endpoint": self.endpoint_url,
                "fallback_reason": "KIT_ANISORA_URL is not configured",
                "shot_id": shot_id,
                "recommended_mode": "legacy_resvg",
            }

        try:
            payload: Dict[str, Any] = {
                "shot_id": shot_id,
                "prompt": prompt,
                "duration_s": float(duration_s),
                "fps": int(fps),
            }
            if start_frame_path:
                payload["start_frame_b64"] = _encode_frame_b64(start_frame_path)
                payload["start_frame_filename"] = Path(start_frame_path).name
            if end_frame_path:
                payload["end_frame_b64"] = _encode_frame_b64(end_frame_path)
                payload["end_frame_filename"] = Path(end_frame_path).name

            resp = _post_json(self.endpoint_url, payload, timeout_s=self.timeout_s)
            return {
                "backend": "remote_anisora_v32",
                "remote_endpoint": self.endpoint_url,
                "shot_id": shot_id,
                "video_url": resp.get("video_url"),
                "raw_response": resp,
            }
        except Exception as exc:
            return {
                "backend": "procedural_cpu_fallback",
                "remote_endpoint": self.endpoint_url,
                "fallback_reason": str(exc),
                "shot_id": shot_id,
                "recommended_mode": "legacy_resvg",
            }
