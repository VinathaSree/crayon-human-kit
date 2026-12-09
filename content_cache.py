"""SHA-256 Content-Addressed Shot Cache for Kit v115.0.0 (Phase 1.1).

Provides deterministic canonical JSON serialization (rejecting non-deterministic
Python types and wall-clock keys), 16-hex-char SHA-256 shot cache keys, and a
filesystem-backed content-addressed cache under ``<root_dir>/<stage>/<key16>/``.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import os
import re
import shutil
import tempfile
from pathlib import Path
from typing import Any, Iterable, Optional

__all__ = [
    "FORBIDDEN_WALL_CLOCK_KEYS",
    "canonical_json_bytes",
    "compute_shot_cache_key",
    "sha256_file",
    "ShotContentCache",
]

FORBIDDEN_WALL_CLOCK_KEYS: frozenset[str] = frozenset(
    {
        "timestamp",
        "mtime",
        "atime",
        "ctime",
        "created_at",
        "updated_at",
    }
)

_KEY16_RE = re.compile(r"^[0-9a-f]{16}$")
_STAGE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def _validate_canonical_value(value: Any, path: str = "$") -> Any:
    """Recursively validate ``value`` for deterministic JSON serialization.

    Raises:
        TypeError: On non-deterministic or non-JSON-serializable types such as
            ``set``, ``frozenset``, ``datetime``, ``date``, or non-string dict keys.
        ValueError: On forbidden wall-clock keys or non-finite floats (NaN/Inf).
    """
    if value is None or isinstance(value, (bool, int, str)):
        return value

    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(
                f"Non-finite float {value!r} at {path} is not deterministic JSON"
            )
        return value

    if isinstance(value, (set, frozenset)):
        raise TypeError(
            f"Non-deterministic type {type(value).__name__!r} at {path} "
            "is forbidden in canonical JSON; convert to a sorted list first"
        )

    if isinstance(value, (_dt.datetime, _dt.date, _dt.time)):
        raise TypeError(
            f"Non-deterministic temporal type {type(value).__name__!r} at {path} "
            "is forbidden in canonical JSON"
        )

    if isinstance(value, dict):
        validated: dict[str, Any] = {}
        for k, v in value.items():
            if not isinstance(k, str):
                raise TypeError(
                    f"Dictionary key {k!r} (type {type(k).__name__!r}) at {path} "
                    "must be a string for canonical JSON"
                )
            if k.lower() in FORBIDDEN_WALL_CLOCK_KEYS:
                raise ValueError(
                    f"Forbidden wall-clock key {k!r} at {path}.{k} "
                    "must be stripped before hashing"
                )
            validated[k] = _validate_canonical_value(v, f"{path}.{k}")
        return validated

    if isinstance(value, (list, tuple)):
        return [
            _validate_canonical_value(item, f"{path}[{idx}]")
            for idx, item in enumerate(value)
        ]

    raise TypeError(
        f"Unsupported non-JSON type {type(value).__name__!r} at {path} "
        "in canonical JSON"
    )


def canonical_json_bytes(payload: Any) -> bytes:
    """Validate and serialize ``payload`` to deterministic UTF-8 JSON bytes.

    Rejects ``set``, ``frozenset``, ``datetime``, ``date``, ``time``, non-finite
    floats, and any dict key matching forbidden wall-clock fields (``timestamp``,
    ``mtime``, ``atime``, ``ctime``, ``created_at``, ``updated_at``).
    """
    validated = _validate_canonical_value(payload)
    serialized = json.dumps(
        validated,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    )
    return serialized.encode("utf-8")


def sha256_file(path: str | Path, chunk_size: int = 1024 * 1024) -> str:
    """Return the full 64-hex-char SHA-256 digest of a file on disk."""
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def compute_shot_cache_key(
    *,
    stage: str,
    renderer_version: str,
    shot_spec: dict[str, Any],
    asset_hashes: dict[str, str],
    audio_sha: str = "",
    color_matrix: str = "bt709_8bit",
) -> str:
    """Compute the deterministic 16-hex-char SHA-256 content-addressed cache key.

    Args:
        stage: Pipeline stage name (e.g. ``"tts_stem"``, ``"bg_plate"``,
            ``"animatic"``, ``"shot_render"``, ``"audio_mix"``).
        renderer_version: Semantic or git version string of the renderer.
        shot_spec: Typed/JSON-compatible shot specification dictionary.
        asset_hashes: Mapping of asset identifier -> content SHA-256 hex digest.
        audio_sha: Optional SHA-256 digest of bound dialogue/audio stem.
        color_matrix: Output color space / bit depth tag (default ``"bt709_8bit"``).

    Returns:
        Exact 16 lowercase hexadecimal characters from SHA-256 of canonical JSON.
    """
    if not isinstance(stage, str) or not stage.strip():
        raise ValueError("stage must be a non-empty string")
    if not isinstance(renderer_version, str) or not renderer_version.strip():
        raise ValueError("renderer_version must be a non-empty string")
    if not isinstance(shot_spec, dict):
        raise TypeError(f"shot_spec must be a dict, got {type(shot_spec).__name__}")
    if not isinstance(asset_hashes, dict):
        raise TypeError(
            f"asset_hashes must be a dict, got {type(asset_hashes).__name__}"
        )
    if not isinstance(audio_sha, str):
        raise TypeError(f"audio_sha must be a str, got {type(audio_sha).__name__}")
    if not isinstance(color_matrix, str) or not color_matrix.strip():
        raise ValueError("color_matrix must be a non-empty string")

    envelope = {
        "stage": stage,
        "renderer_version": renderer_version,
        "shot_spec": shot_spec,
        "asset_hashes": asset_hashes,
        "audio_sha": audio_sha,
        "color_matrix": color_matrix,
    }
    raw = canonical_json_bytes(envelope)
    return hashlib.sha256(raw).hexdigest()[:16]


def _validate_stage(stage: str) -> str:
    if not isinstance(stage, str) or not _STAGE_RE.match(stage):
        raise ValueError(
            f"Invalid stage name {stage!r}; must match {_STAGE_RE.pattern}"
        )
    return stage


def _validate_key16(key16: str) -> str:
    if not isinstance(key16, str) or not _KEY16_RE.match(key16):
        raise ValueError(
            f"Invalid cache key {key16!r}; expected 16 lowercase hex chars"
        )
    return key16


def _dir_size_bytes(directory: Path) -> int:
    total = 0
    for entry in directory.rglob("*"):
        if entry.is_file():
            try:
                total += entry.stat().st_size
            except OSError:
                pass
    return total


class ShotContentCache:
    """Content-addressed disk cache storing artifacts under ``<root>/<stage>/<key16>/``.

    Each entry directory contains:
        - ``artifact.<ext>`` (or ``artifact.bin`` if the source has no extension)
        - ``manifest.json`` with integrity metadata and optional ``episode_id`` /
          ``render_ms`` telemetry.
    """

    def __init__(self, root_dir: str | Path) -> None:
        self.root_dir = Path(root_dir)
        self.root_dir.mkdir(parents=True, exist_ok=True)
        self._hits: int = 0
        self._misses: int = 0
        self._saved_render_ms: float = 0.0
        self._episode_hits: dict[str, int] = {}
        self._episode_saved_ms: dict[str, float] = {}

    def _entry_dir(self, stage: str, key16: str) -> Path:
        return self.root_dir / _validate_stage(stage) / _validate_key16(key16)

    def _read_manifest(self, entry_dir: Path) -> Optional[dict[str, Any]]:
        manifest_path = entry_dir / "manifest.json"
        if not manifest_path.is_file():
            return None
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        if not isinstance(data, dict):
            return None
        return data

    def has(self, stage: str, key16: str) -> bool:
        """Return ``True`` if a complete entry (manifest + artifact) exists."""
        entry_dir = self._entry_dir(stage, key16)
        manifest = self._read_manifest(entry_dir)
        if manifest is None:
            return False
        artifact_name = manifest.get("artifact_filename")
        if not isinstance(artifact_name, str) or not artifact_name:
            return False
        return (entry_dir / artifact_name).is_file()

    def get_manifest(self, stage: str, key16: str) -> Optional[dict[str, Any]]:
        """Return the stored manifest dict for ``(stage, key16)``, or ``None``."""
        entry_dir = self._entry_dir(stage, key16)
        return self._read_manifest(entry_dir)

    def get(self, stage: str, key16: str) -> Optional[Path]:
        """Look up a cached artifact path and update hit/miss/saved-ms counters."""
        entry_dir = self._entry_dir(stage, key16)
        manifest = self._read_manifest(entry_dir)
        if manifest is not None:
            artifact_name = manifest.get("artifact_filename")
            if isinstance(artifact_name, str) and artifact_name:
                artifact_path = entry_dir / artifact_name
                if artifact_path.is_file():
                    self._hits += 1
                    render_ms = float(manifest.get("render_ms", 0.0) or 0.0)
                    self._saved_render_ms += render_ms
                    ep_id = manifest.get("episode_id")
                    if isinstance(ep_id, str) and ep_id:
                        self._episode_hits[ep_id] = (
                            self._episode_hits.get(ep_id, 0) + 1
                        )
                        self._episode_saved_ms[ep_id] = (
                            self._episode_saved_ms.get(ep_id, 0.0) + render_ms
                        )
                    return artifact_path

        self._misses += 1
        return None

    def put(
        self,
        stage: str,
        key16: str,
        src_path: str | Path,
        meta: Optional[dict[str, Any]] = None,
    ) -> Path:
        """Store ``src_path`` under ``<root>/<stage>/<key16>/artifact.<ext>``.

        Writes both the artifact and ``manifest.json`` atomically via temp files
        in the target directory so concurrent readers never observe partial files.
        """
        src = Path(src_path)
        if not src.is_file():
            raise FileNotFoundError(f"Source artifact does not exist: {src}")

        entry_dir = self._entry_dir(stage, key16)
        entry_dir.mkdir(parents=True, exist_ok=True)

        ext = src.suffix.lower() if src.suffix else ".bin"
        artifact_filename = f"artifact{ext}"
        dst_artifact = entry_dir / artifact_filename

        # Atomic copy into entry_dir
        fd, tmp_name = tempfile.mkstemp(prefix=".tmp_art_", dir=str(entry_dir))
        os.close(fd)
        tmp_path = Path(tmp_name)
        try:
            shutil.copy2(src, tmp_path)
            os.replace(tmp_path, dst_artifact)
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise

        meta_copy = dict(meta) if meta is not None else {}
        size_bytes = dst_artifact.stat().st_size
        artifact_sha256 = sha256_file(dst_artifact)

        manifest = {
            "stage": stage,
            "key16": key16,
            "artifact_filename": artifact_filename,
            "artifact_sha256": artifact_sha256,
            "size_bytes": size_bytes,
            "episode_id": meta_copy.get("episode_id"),
            "render_ms": float(meta_copy.get("render_ms", 0.0) or 0.0),
            "meta": meta_copy,
        }

        manifest_path = entry_dir / "manifest.json"
        fd_m, tmp_m_name = tempfile.mkstemp(prefix=".tmp_man_", dir=str(entry_dir))
        os.close(fd_m)
        tmp_m_path = Path(tmp_m_name)
        try:
            tmp_m_path.write_text(
                json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=True),
                encoding="utf-8",
            )
            os.replace(tmp_m_path, manifest_path)
        except Exception:
            if tmp_m_path.exists():
                tmp_m_path.unlink(missing_ok=True)
            raise

        return dst_artifact

    def status(self, episode_id: Optional[str] = None) -> dict[str, Any]:
        """Return cache inventory counts, total bytes, hits/misses, and saved ms."""
        stage_counts: dict[str, int] = {}
        entry_count = 0
        total_bytes = 0
        artifact_bytes = 0

        if self.root_dir.is_dir():
            for stage_dir in sorted(self.root_dir.iterdir()):
                if not stage_dir.is_dir():
                    continue
                stage_name = stage_dir.name
                for key_dir in sorted(stage_dir.iterdir()):
                    if not key_dir.is_dir():
                        continue
                    manifest = self._read_manifest(key_dir)
                    if manifest is None:
                        continue
                    if episode_id is not None and manifest.get("episode_id") != episode_id:
                        continue
                    entry_count += 1
                    stage_counts[stage_name] = stage_counts.get(stage_name, 0) + 1
                    total_bytes += _dir_size_bytes(key_dir)
                    artifact_bytes += int(manifest.get("size_bytes", 0) or 0)

        if episode_id is not None:
            hits = self._episode_hits.get(episode_id, 0)
            saved_render_ms = self._episode_saved_ms.get(episode_id, 0.0)
        else:
            hits = self._hits
            saved_render_ms = self._saved_render_ms

        misses = self._misses
        total_lookups = hits + misses
        hit_rate = (hits / total_lookups) if total_lookups > 0 else 0.0

        return {
            "root_dir": str(self.root_dir),
            "episode_id": episode_id,
            "entry_count": entry_count,
            "stage_counts": stage_counts,
            "total_bytes": total_bytes,
            "artifact_bytes": artifact_bytes,
            "hits": hits,
            "misses": misses,
            "hit_rate": round(hit_rate, 6),
            "saved_render_ms": round(saved_render_ms, 3),
        }

    def prune_orphans(
        self,
        active_keys: Iterable[str],
        dry_run: bool = True,
    ) -> dict[str, Any]:
        """Identify (and optionally delete) cached entries not in ``active_keys``.

        ``active_keys`` may contain bare 16-hex keys (``"<key16>"``) and/or
        stage-qualified keys (``"<stage>/<key16>"``).
        """
        active_set = {str(k) for k in active_keys}
        pruned_entries: list[dict[str, Any]] = []
        pruned_keys: list[str] = []
        reclaimed_bytes = 0

        if self.root_dir.is_dir():
            for stage_dir in sorted(self.root_dir.iterdir()):
                if not stage_dir.is_dir():
                    continue
                stage_name = stage_dir.name
                for key_dir in sorted(stage_dir.iterdir()):
                    if not key_dir.is_dir():
                        continue
                    key16 = key_dir.name
                    qualified = f"{stage_name}/{key16}"
                    if key16 in active_set or qualified in active_set:
                        continue
                    size_b = _dir_size_bytes(key_dir)
                    pruned_keys.append(key16)
                    pruned_entries.append(
                        {
                            "stage": stage_name,
                            "key16": key16,
                            "bytes": size_b,
                        }
                    )
                    reclaimed_bytes += size_b
                    if not dry_run:
                        shutil.rmtree(key_dir)

        return {
            "dry_run": dry_run,
            "pruned_keys": pruned_keys,
            "pruned_entries": pruned_entries,
            "pruned_count": len(pruned_entries),
            "reclaimed_bytes": reclaimed_bytes,
        }
