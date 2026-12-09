"""Zero-dependency OpenTimelineIO (.otio) Exporter & FFmpeg Master Filtergraph Builder.

Kit v115.0.0 (Phase 1.1):
- Produces byte-valid OpenTimelineIO JSON (Timeline.1, Stack.1, Track.1 for
  Video, Dialogue, SFX, BGM, Clip.2, Transition.1, ExternalReference.1,
  RationalTime.1, TimeRange.1), automatically using ``opentimelineio`` if
  installed.
- Exact 24fps frame-quantized cumulative ``xfade`` + ``tpad`` recurrence with
  zero floating-point drift.
- FFmpeg master filtergraph builder supporting ``tpad``, chained ``xfade``,
  HarfBuzz ``ass`` subtitles with explicit ``fontsdir``, 48kHz stereo float
  normalization, 85Hz dialogue highpass, ``asplit=2`` + ``sidechaincompress``
  BGM ducking, ``amix=normalize=0``, and two-pass EBU R128 ``loudnorm``.
"""

from __future__ import annotations

import json
import math
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote
from typing import Any, Mapping, Optional, Sequence

try:
    import opentimelineio as _otio  # type: ignore[import-not-found]

    HAS_OPENTIMELINEIO = True
except ImportError:
    _otio = None
    HAS_OPENTIMELINEIO = False

__all__ = [
    "HAS_OPENTIMELINEIO",
    "DELIVERY_PROFILES",
    "CANONICAL_TRANSITION_MAP",
    "resolve_ffmpeg_transition",
    "rational_time",
    "time_range",
    "compute_xfade_schedule",
    "build_otio_timeline",
    "write_otio",
    "format_loudnorm_pass2",
    "build_ffmpeg_master_filtergraph",
    "execute_xfade_master_export",
]

DELIVERY_PROFILES: dict[str, dict[str, float | int]] = {
    "youtube_14lufs": {
        "I": -14.0,
        "TP": -1.5,
        "LRA": 11.0,
        "sample_rate": 48000,
    },
    "vod_16lufs": {
        "I": -16.0,
        "TP": -1.5,
        "LRA": 11.0,
        "sample_rate": 48000,
    },
    "broadcast_23lufs": {
        "I": -23.0,
        "TP": -1.0,
        "LRA": 7.0,
        "sample_rate": 48000,
    },
}

CANONICAL_TRANSITION_MAP: dict[str, Optional[str]] = {
    "hard_cut": None,
    "xfade_dissolve": "fade",
    "dip_to_umber": "fadeblack",
    "whip_pan": "slideleft",
    "impact_cut": "fadewhite",
    # All 11 page_transitions.py modes (aligned with episode_studio.SUPPORTED_TRANSITION_OUT_MODES)
    "anime_ink_splash_bloom": "circleopen",
    "anime_katana_split": "diagtr",
    "anime_speed_whip_pan": "slideleft",
    "cloud_mist_wipe": "smoothleft",
    "crayon_paper_tear": "wipeleft",
    "ink_brush_wipe": "wiperight",
    "lotus_iris_bloom": "circleopen",
    "page_turn_curl": "wipeleft",
    "petal_curtain_wipe": "wipedown",
    "scroll_unroll": "wiperight",
    "slash_split_cut": "diagtl",
}


def resolve_ffmpeg_transition(transition_name: Optional[str]) -> Optional[str]:
    """Map canonical Kit ``transition_out`` names to FFmpeg ``xfade`` transition names.

    - ``"xfade_dissolve"`` -> ``"fade"``
    - ``"dip_to_umber"`` -> ``"fadeblack"``
    - ``"whip_pan"`` -> ``"slideleft"``
    - ``"impact_cut"`` -> ``"fadewhite"``
    - ``"hard_cut"`` -> ``None`` (direct cut/concat, 0s overlap)
    - Standard FFmpeg xfade names (e.g. ``"fade"``, ``"fadeblack"``, ``"slideleft"``) pass through.
    """
    if transition_name is None:
        return "fade"
    key = str(transition_name).strip().lower()
    if not key:
        return "fade"
    if key in CANONICAL_TRANSITION_MAP:
        return CANONICAL_TRANSITION_MAP[key]
    return key


def rational_time(value_frames: float, rate: float = 24.0) -> dict[str, Any]:
    """Build an OpenTimelineIO ``RationalTime.1`` dict."""
    if rate <= 0:
        raise ValueError(f"fps/rate must be positive, got {rate}")
    return {
        "OTIO_SCHEMA": "RationalTime.1",
        "rate": float(rate),
        "value": float(value_frames),
    }


def time_range(
    start_frames: float,
    duration_frames: float,
    rate: float = 24.0,
) -> dict[str, Any]:
    """Build an OpenTimelineIO ``TimeRange.1`` dict."""
    if duration_frames < 0:
        raise ValueError(f"duration_frames must be >= 0, got {duration_frames}")
    return {
        "OTIO_SCHEMA": "TimeRange.1",
        "duration": rational_time(duration_frames, rate),
        "start_time": rational_time(start_frames, rate),
    }


def _external_reference(
    target_url: str,
    duration_frames: int,
    rate: float,
    start_frames: int = 0,
    name: str = "",
) -> dict[str, Any]:
    return {
        "OTIO_SCHEMA": "ExternalReference.1",
        "metadata": {},
        "name": name,
        "available_range": time_range(start_frames, duration_frames, rate),
        "available_image_bounds": None,
        "target_url": target_url,
    }


def _otio_clip(
    name: str,
    target_url: str,
    duration_frames: int,
    rate: float,
    source_start_frames: int = 0,
    metadata: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    sr = time_range(source_start_frames, duration_frames, rate)
    return {
        "OTIO_SCHEMA": "Clip.2",
        "metadata": dict(metadata) if metadata else {},
        "name": name,
        "source_range": sr,
        "effects": [],
        "markers": [],
        "enabled": True,
        "media_references": {
            "DEFAULT_MEDIA": _external_reference(
                target_url=target_url,
                duration_frames=source_start_frames + duration_frames,
                rate=rate,
                start_frames=0,
                name=name,
            )
        },
        "active_media_reference_key": "DEFAULT_MEDIA",
    }


def _otio_gap(duration_frames: int, rate: float, name: str = "gap") -> dict[str, Any]:
    return {
        "OTIO_SCHEMA": "Gap.1",
        "metadata": {},
        "name": name,
        "source_range": time_range(0, duration_frames, rate),
        "effects": [],
        "markers": [],
        "enabled": True,
    }


def _otio_transition(
    name: str,
    duration_frames: int,
    rate: float,
    transition_type: str = "SMPTE_Dissolve",
    metadata: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    in_frames = duration_frames // 2
    out_frames = duration_frames - in_frames
    return {
        "OTIO_SCHEMA": "Transition.1",
        "metadata": dict(metadata) if metadata else {},
        "name": name,
        "transition_type": transition_type,
        "in_offset": rational_time(in_frames, rate),
        "out_offset": rational_time(out_frames, rate),
    }


def _otio_track(
    name: str,
    kind: str,
    children: list[dict[str, Any]],
    metadata: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    return {
        "OTIO_SCHEMA": "Track.1",
        "metadata": dict(metadata) if metadata else {},
        "name": name,
        "source_range": None,
        "effects": [],
        "markers": [],
        "enabled": True,
        "children": children,
        "kind": kind,
    }


def _quantize_frames(seconds: float, fps: float, minimum: int = 1) -> int:
    return max(minimum, int(round(seconds * fps)))


def compute_xfade_schedule(
    durations_s: Sequence[float],
    requested_transitions_s: Optional[Sequence[float]] = None,
    default_trans_s: float = 0.35,
    fps: float = 24,
) -> dict[str, Any]:
    """Compute exact frame-quantized cumulative ``xfade`` + ``tpad`` schedule.

    Implements the drift-free recurrence in integer frames at ``fps``:
        - ``trans_i = min(T_{i-1}, 0.4 * min(D_{i-1}, D_i))`` (quantized to exact
          frame multiples without exceeding the 0.4 cap)
        - ``offset_i = accum_i - trans_i``
        - ``accum_{i+1} = offset_i + D_i``

    Returns:
        Dictionary containing quantized per-clip durations and
        ``tpad_stop_duration_s``, per-join ``xfade_offset_s`` and
        ``xfade_duration_s``, and exact ``total_frames`` / ``total_duration_s``.
    """
    if fps <= 0:
        raise ValueError(f"fps must be positive, got {fps}")
    if not durations_s:
        raise ValueError("durations_s must contain at least one clip duration")
    if default_trans_s < 0:
        raise ValueError(f"default_trans_s must be >= 0, got {default_trans_s}")

    n = len(durations_s)
    d_frames: list[int] = []
    for idx, d in enumerate(durations_s):
        if d <= 0:
            raise ValueError(f"Clip {idx} duration must be > 0, got {d}")
        d_frames.append(_quantize_frames(float(d), float(fps), minimum=1))

    d_s = [f / float(fps) for f in d_frames]

    if requested_transitions_s is not None:
        if len(requested_transitions_s) != max(0, n - 1):
            raise ValueError(
                f"requested_transitions_s length ({len(requested_transitions_s)}) "
                f"must equal len(durations_s) - 1 ({max(0, n - 1)})"
            )
        req_list = [float(t) for t in requested_transitions_s]
    else:
        req_list = [float(default_trans_s)] * max(0, n - 1)

    trans_frames: list[int] = []
    offset_frames: list[int] = []

    accum_frames = d_frames[0]
    for i in range(1, n):
        t_req = req_list[i - 1]
        if t_req < 0:
            raise ValueError(f"Transition {i - 1} duration must be >= 0, got {t_req}")
        cap_s = 0.4 * min(d_s[i - 1], d_s[i])
        max_cap_frames = int(math.floor(cap_s * float(fps) + 1e-9))
        raw_frames = int(round(min(t_req, cap_s) * float(fps)))
        tf = min(raw_frames, max_cap_frames)
        tf = max(0, tf)

        off = accum_frames - tf
        accum_frames = off + d_frames[i]

        trans_frames.append(tf)
        offset_frames.append(off)

    trans_s = [tf / float(fps) for tf in trans_frames]
    offset_s = [of / float(fps) for of in offset_frames]

    # Per-clip tpad tail hold duration matches the outgoing xfade overlap.
    tpad_frames = [trans_frames[i] if i < n - 1 else 0 for i in range(n)]
    tpad_s = [tf / float(fps) for tf in tpad_frames]

    clips_out = [
        {
            "index": i,
            "duration_frames": d_frames[i],
            "duration_s": d_s[i],
            "tpad_stop_frames": tpad_frames[i],
            "tpad_stop_duration_s": tpad_s[i],
        }
        for i in range(n)
    ]

    joins_out = [
        {
            "index": j,
            "from_clip": j,
            "to_clip": j + 1,
            "xfade_duration_frames": trans_frames[j],
            "xfade_duration_s": trans_s[j],
            "xfade_offset_frames": offset_frames[j],
            "xfade_offset_s": offset_s[j],
        }
        for j in range(n - 1)
    ]

    return {
        "fps": float(fps),
        "clip_count": n,
        "quantized_durations_frames": d_frames,
        "quantized_durations_s": d_s,
        "clips": clips_out,
        "joins": joins_out,
        "total_frames": accum_frames,
        "total_duration_s": accum_frames / float(fps),
    }


def _to_target_url(raw_path: str | Path) -> str:
    s = str(raw_path)
    if s.startswith(("file://", "http://", "https://")):
        return s
    return f"file://{s}" if s.startswith("/") else s


def _build_audio_track_children(
    items: Sequence[Mapping[str, Any]],
    fps: float,
) -> list[dict[str, Any]]:
    children: list[dict[str, Any]] = []
    cursor_frames = 0
    for idx, item in enumerate(items):
        name = str(item.get("name") or item.get("id") or f"audio_{idx:03d}")
        target = _to_target_url(item.get("path") or item.get("target_url") or "")
        dur_s = float(item.get("duration_s", 0.0))
        if dur_s <= 0:
            raise ValueError(f"Audio clip {name!r} duration_s must be > 0, got {dur_s}")
        dur_frames = _quantize_frames(dur_s, fps, minimum=1)
        src_start_frames = _quantize_frames(
            float(item.get("source_start_s", 0.0)), fps, minimum=0
        )

        if "start_s" in item and item["start_s"] is not None:
            desired_start = _quantize_frames(float(item["start_s"]), fps, minimum=0)
            if desired_start > cursor_frames:
                children.append(
                    _otio_gap(desired_start - cursor_frames, fps, name=f"gap_{idx:03d}")
                )
                cursor_frames = desired_start

        meta = dict(item.get("metadata") or {})
        children.append(
            _otio_clip(
                name=name,
                target_url=target,
                duration_frames=dur_frames,
                rate=fps,
                source_start_frames=src_start_frames,
                metadata=meta,
            )
        )
        cursor_frames += dur_frames
    return children


def build_otio_timeline(
    episode_id: str,
    clips: Sequence[Mapping[str, Any]],
    transitions: Optional[Sequence[float | Mapping[str, Any]]] = None,
    audio_tracks: Optional[Mapping[str, Sequence[Mapping[str, Any]]]] = None,
    fps: float = 24.0,
) -> dict[str, Any]:
    """Build a valid OpenTimelineIO ``Timeline.1`` document dict.

    Always emits four standard tracks inside ``Stack.1``:
    ``Video``, ``Dialogue``, ``SFX``, and ``BGM``.
    """
    if not isinstance(episode_id, str) or not episode_id.strip():
        raise ValueError("episode_id must be a non-empty string")
    if fps <= 0:
        raise ValueError(f"fps must be positive, got {fps}")
    if not clips:
        raise ValueError("clips must contain at least one video clip")

    durations_s = [float(c["duration_s"]) for c in clips]
    req_trans_s: Optional[list[float]] = None
    trans_types: list[str] = ["SMPTE_Dissolve"] * max(0, len(clips) - 1)

    if transitions is not None:
        if len(transitions) != max(0, len(clips) - 1):
            raise ValueError(
                f"transitions length ({len(transitions)}) must equal "
                f"len(clips) - 1 ({max(0, len(clips) - 1)})"
            )
        req_trans_s = []
        for idx, tr in enumerate(transitions):
            if isinstance(tr, Mapping):
                req_trans_s.append(float(tr.get("duration_s", 0.35)))
                trans_types[idx] = str(tr.get("transition_type", "SMPTE_Dissolve"))
            else:
                req_trans_s.append(float(tr))

    schedule = compute_xfade_schedule(
        durations_s,
        requested_transitions_s=req_trans_s,
        fps=fps,
    )

    video_children: list[dict[str, Any]] = []
    for i, clip in enumerate(clips):
        clip_info = schedule["clips"][i]
        name = str(clip.get("name") or clip.get("shot_id") or f"shot_{i:03d}")
        target = _to_target_url(clip.get("path") or clip.get("target_url") or "")
        src_start_frames = _quantize_frames(
            float(clip.get("source_start_s", 0.0)), fps, minimum=0
        )
        meta = dict(clip.get("metadata") or {})
        meta["tpad_stop_duration_s"] = clip_info["tpad_stop_duration_s"]
        if "cache_key" in clip:
            meta["cache_key"] = clip["cache_key"]

        video_children.append(
            _otio_clip(
                name=name,
                target_url=target,
                duration_frames=clip_info["duration_frames"],
                rate=fps,
                source_start_frames=src_start_frames,
                metadata=meta,
            )
        )
        if i < len(clips) - 1:
            join = schedule["joins"][i]
            if join["xfade_duration_frames"] > 0:
                video_children.append(
                    _otio_transition(
                        name=f"xfade_{i:03d}",
                        duration_frames=join["xfade_duration_frames"],
                        rate=fps,
                        transition_type=trans_types[i],
                        metadata={
                            "xfade_offset_s": join["xfade_offset_s"],
                            "xfade_duration_s": join["xfade_duration_s"],
                        },
                    )
                )

    audio_map = audio_tracks or {}
    dialogue_children = _build_audio_track_children(
        audio_map.get("Dialogue") or audio_map.get("dialogue") or [], fps
    )
    sfx_children = _build_audio_track_children(
        audio_map.get("SFX") or audio_map.get("sfx") or [], fps
    )
    bgm_children = _build_audio_track_children(
        audio_map.get("BGM") or audio_map.get("bgm") or [], fps
    )

    tracks_stack = {
        "OTIO_SCHEMA": "Stack.1",
        "metadata": {},
        "name": "tracks",
        "source_range": None,
        "effects": [],
        "markers": [],
        "enabled": True,
        "children": [
            _otio_track("Video", "Video", video_children),
            _otio_track("Dialogue", "Audio", dialogue_children),
            _otio_track("SFX", "Audio", sfx_children),
            _otio_track("BGM", "Audio", bgm_children),
        ],
    }

    return {
        "OTIO_SCHEMA": "Timeline.1",
        "metadata": {
            "episode_id": episode_id,
            "fps": float(fps),
            "total_frames": schedule["total_frames"],
            "total_duration_s": schedule["total_duration_s"],
            "xfade_schedule": schedule,
        },
        "name": episode_id,
        "global_start_time": rational_time(0.0, fps),
        "tracks": tracks_stack,
    }


def write_otio(doc: Mapping[str, Any], out_path: str | Path) -> Path:
    """Write an OTIO ``Timeline.1`` document to ``out_path`` and return its ``Path``.

    Automatically validates and writes through ``opentimelineio`` when installed;
    otherwise writes byte-valid UTF-8 OpenTimelineIO JSON directly.
    """
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(doc, indent=2, ensure_ascii=False) + "\n"

    if HAS_OPENTIMELINEIO and _otio is not None:
        timeline = _otio.adapters.read_from_string(serialized, adapter_name="otio_json")
        _otio.adapters.write_to_file(timeline, str(target), adapter_name="otio_json")
    else:
        target.write_text(serialized, encoding="utf-8")

    return target


def _escape_ffmpeg_filter_path(path: str | Path) -> str:
    """Escape path characters for FFmpeg filtergraph arguments."""
    s = str(path)
    s = s.replace("\\", "\\\\")
    s = s.replace(":", "\\:")
    s = s.replace("'", "\\'")
    return s


def format_loudnorm_pass2(
    delivery_profile: str,
    measured: Mapping[str, Any],
) -> str:
    """Build a concrete Pass-2 linear ``loudnorm`` filter from Pass-1 JSON stats."""
    if delivery_profile not in DELIVERY_PROFILES:
        raise ValueError(
            f"Unknown delivery_profile {delivery_profile!r}; "
            f"choose from {sorted(DELIVERY_PROFILES)}"
        )
    prof = DELIVERY_PROFILES[delivery_profile]
    return (
        f"loudnorm=I={prof['I']}:TP={prof['TP']}:LRA={prof['LRA']}"
        f":measured_I={measured['input_i']}"
        f":measured_TP={measured['input_tp']}"
        f":measured_LRA={measured['input_lra']}"
        f":measured_thresh={measured['input_thresh']}"
        f":offset={measured['target_offset']}"
        f":linear=true:print_format=summary"
    )


def build_ffmpeg_master_filtergraph(
    video_clips: Sequence[str | Path | Mapping[str, Any]],
    dialogue_wavs: Sequence[str | Path | Mapping[str, Any]] = (),
    bgm_wav: Optional[str | Path] = None,
    sfx_wav: Optional[str | Path] = None,
    transitions_s: Optional[Sequence[float]] = None,
    delivery_profile: str = "youtube_14lufs",
    subtitle_ass: Optional[str | Path] = None,
    fontsdir: str = "/usr/share/fonts/truetype/noto",
    fps: float = 24.0,
) -> dict[str, Any]:
    """Build deterministic FFmpeg filtergraph strings for master episode assembly.

    Video pipeline:
        - ``tpad=stop_mode=clone:stop_duration=...`` + chained ``xfade``
        - Optional HarfBuzz ``ass=<file>:fontsdir=<fontsdir>`` burn-in

    Audio pipeline:
        - ``aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo``
          on every stem
        - ``highpass=f=85`` + ``asplit=2[narr_mix][narr_sc]`` on dialogue
        - ``sidechaincompress=threshold=0.025:ratio=6:attack=18:release=320`` on BGM
        - ``amix=normalize=0`` stem summation
        - Two-pass EBU R128 ``loudnorm`` (Pass 1 JSON analysis + Pass 2 linear)
    """
    if not video_clips:
        raise ValueError("video_clips must contain at least one clip")
    if delivery_profile not in DELIVERY_PROFILES:
        raise ValueError(
            f"Unknown delivery_profile {delivery_profile!r}; "
            f"choose from {sorted(DELIVERY_PROFILES)}"
        )

    prof = DELIVERY_PROFILES[delivery_profile]
    inputs: list[str] = []
    durations_s: list[float] = []
    xfade_kinds: list[str] = []

    for clip in video_clips:
        if isinstance(clip, Mapping):
            inputs.append(str(clip["path"]))
            durations_s.append(float(clip.get("duration_s", 3.0)))
            raw_tr = clip.get("transition_out", clip.get("transition", "fade"))
            xfade_kinds.append(str(raw_tr) if raw_tr is not None else "fade")
        else:
            inputs.append(str(clip))
            durations_s.append(3.0)
            xfade_kinds.append("fade")

    n_vid = len(video_clips)
    mapped_kinds: list[Optional[str]] = [
        resolve_ffmpeg_transition(xfade_kinds[j] if j < len(xfade_kinds) else "fade")
        for j in range(max(0, n_vid - 1))
    ]
    eff_transitions_s: Optional[list[float]] = None
    if transitions_s is not None:
        if len(transitions_s) == max(0, n_vid - 1):
            eff_transitions_s = [
                0.0 if mapped_kinds[j] is None else float(transitions_s[j])
                for j in range(max(0, n_vid - 1))
            ]
        else:
            eff_transitions_s = [float(t) for t in transitions_s]
    elif any(k is None for k in mapped_kinds):
        eff_transitions_s = [
            0.0 if mapped_kinds[j] is None else 0.35
            for j in range(max(0, n_vid - 1))
        ]

    schedule = compute_xfade_schedule(
        durations_s,
        requested_transitions_s=eff_transitions_s,
        fps=fps,
    )

    d_frames: list[int] = schedule["quantized_durations_frames"]
    expected_frames = sum(d_frames)
    expected_duration_s = expected_frames / float(fps)

    # --- Video filtergraph ---
    # With per-clip tpad tail hold = trans_i, clip i's effective length is
    # d_frames[i] + trans_frames[i], so the zero-drift xfade offset for join j
    # is exact cumulative unpadded duration sum(d_frames[:j+1]), matching
    # execute_xfade_master_export.
    fps_str = f"{fps:g}"
    v_chains: list[str] = []
    for i in range(n_vid):
        tpad_s = schedule["clips"][i]["tpad_stop_duration_s"]
        if tpad_s > 0:
            v_chains.append(
                f"[{i}:v]fps={fps_str},settb=1/{fps_str},format=yuv420p,"
                f"tpad=stop_mode=clone:stop_duration={tpad_s:.6f},"
                f"setpts=PTS-STARTPTS[v{i}]"
            )
        else:
            v_chains.append(
                f"[{i}:v]fps={fps_str},settb=1/{fps_str},format=yuv420p,setpts=PTS-STARTPTS[v{i}]"
            )

    if n_vid == 1:
        last_v_pad = "[v0]"
    else:
        prev_pad = "[v0]"
        cum_frames = d_frames[0]
        for j, join in enumerate(schedule["joins"]):
            next_pad = f"[v{j + 1}]"
            out_pad = f"[vx{j + 1}]"
            tpad_off_s = cum_frames / float(fps)
            join["tpad_xfade_offset_frames"] = cum_frames
            join["tpad_xfade_offset_s"] = tpad_off_s
            kind = mapped_kinds[j] if j < len(mapped_kinds) else "fade"
            if kind is None or join["xfade_duration_frames"] <= 0:
                v_chains.append(f"{prev_pad}{next_pad}concat=n=2:v=1:a=0,fps={fps_str},settb=1/{fps_str}{out_pad}")
            else:
                v_chains.append(
                    f"{prev_pad}{next_pad}xfade=transition={kind}"
                    f":duration={join['xfade_duration_s']:.6f}"
                    f":offset={tpad_off_s:.6f}{out_pad}"
                )
            prev_pad = out_pad
            cum_frames += d_frames[j + 1]
        last_v_pad = prev_pad

    schedule["tpad_compensated_total_frames"] = expected_frames
    schedule["tpad_compensated_total_duration_s"] = expected_duration_s

    if subtitle_ass is not None:
        esc_ass = _escape_ffmpeg_filter_path(subtitle_ass)
        esc_fonts = _escape_ffmpeg_filter_path(fontsdir)
        v_chains.append(f"{last_v_pad}ass={esc_ass}:fontsdir={esc_fonts}[vout]")
    else:
        v_chains.append(f"{last_v_pad}null[vout]")

    video_filtergraph = ";".join(v_chains)

    # --- Audio filtergraph ---
    a_fmt = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"
    a_chains: list[str] = []

    dial_start_idx = len(inputs)
    dial_pads: list[str] = []
    for k, dw in enumerate(dialogue_wavs):
        in_idx = dial_start_idx + k
        if isinstance(dw, Mapping):
            inputs.append(str(dw["path"]))
            delay_ms = int(round(float(dw.get("start_s", 0.0)) * 1000.0))
        else:
            inputs.append(str(dw))
            delay_ms = 0
        pad = f"[d{k}]"
        if delay_ms > 0:
            a_chains.append(
                f"[{in_idx}:a]{a_fmt},adelay={delay_ms}|{delay_ms}{pad}"
            )
        else:
            a_chains.append(f"[{in_idx}:a]{a_fmt}{pad}")
        dial_pads.append(pad)

    has_dialogue = len(dial_pads) > 0
    mix_pads: list[str] = []

    if has_dialogue:
        if len(dial_pads) == 1:
            a_chains.append(
                f"{dial_pads[0]}highpass=f=85,asplit=2[narr_mix][narr_sc]"
            )
        else:
            a_chains.append(
                f"{''.join(dial_pads)}amix=inputs={len(dial_pads)}"
                ":duration=longest:dropout_transition=0:normalize=0[narr_cat]"
            )
            a_chains.append("[narr_cat]highpass=f=85,asplit=2[narr_mix][narr_sc]")
        mix_pads.append("[narr_mix]")

    if bgm_wav is not None:
        bgm_idx = len(inputs)
        inputs.append(str(bgm_wav))
        a_chains.append(f"[{bgm_idx}:a]{a_fmt}[bgm_fmt]")
        if has_dialogue:
            a_chains.append(
                "[bgm_fmt][narr_sc]"
                "sidechaincompress=threshold=0.025:ratio=6:attack=18:release=320"
                "[bgm_duck]"
            )
            mix_pads.append("[bgm_duck]")
        else:
            mix_pads.append("[bgm_fmt]")
    elif has_dialogue:
        a_chains.append("[narr_sc]anullsink")

    if sfx_wav is not None:
        sfx_idx = len(inputs)
        inputs.append(str(sfx_wav))
        a_chains.append(f"[{sfx_idx}:a]{a_fmt}[sfx_fmt]")
        mix_pads.append("[sfx_fmt]")

    if len(mix_pads) > 1:
        a_chains.append(
            f"{''.join(mix_pads)}amix=inputs={len(mix_pads)}"
            ":duration=longest:dropout_transition=0:normalize=0[a_pre_norm]"
        )
    elif len(mix_pads) == 1:
        a_chains.append(f"{mix_pads[0]}anull[a_pre_norm]")
    else:
        a_chains.append(
            f"anullsrc=r={int(prof['sample_rate'])}:cl=stereo,"
            f"atrim=duration={expected_duration_s:.6f},{a_fmt}[a_pre_norm]"
        )

    loudnorm_pass1 = (
        f"loudnorm=I={prof['I']}:TP={prof['TP']}:LRA={prof['LRA']}:print_format=json"
    )
    loudnorm_pass2_tpl = (
        f"loudnorm=I={prof['I']}:TP={prof['TP']}:LRA={prof['LRA']}"
        ":measured_I={input_i}:measured_TP={input_tp}"
        ":measured_LRA={input_lra}:measured_thresh={input_thresh}"
        ":offset={target_offset}:linear=true:print_format=summary"
    )

    audio_base = ";".join(a_chains)
    audio_filtergraph_pass1 = f"{audio_base};[a_pre_norm]{loudnorm_pass1}[aout]"
    audio_filtergraph_pass2_template = (
        f"{audio_base};[a_pre_norm]{loudnorm_pass2_tpl}[aout]"
    )

    return {
        "inputs": inputs,
        "delivery_profile": delivery_profile,
        "loudnorm_params": dict(prof),
        "xfade_schedule": schedule,
        "video_filtergraph": video_filtergraph,
        "audio_filtergraph_pass1": audio_filtergraph_pass1,
        "audio_filtergraph_pass2_template": audio_filtergraph_pass2_template,
        "filter_complex_pass1": f"{video_filtergraph};{audio_filtergraph_pass1}",
        "filter_complex_pass2_template": (
            f"{video_filtergraph};{audio_filtergraph_pass2_template}"
        ),
        "video_output_pad": "[vout]",
        "audio_output_pad": "[aout]",
        "output_audio_rate": int(prof["sample_rate"]),
    }


_LOUDNORM_JSON_RE = re.compile(r"\{[^{}]*\"input_i\"[^{}]*\}", re.DOTALL)


def _from_target_url(raw_path: str | Path) -> str:
    """Convert a ``file://`` URI back to a local filesystem path."""
    s = str(raw_path)
    if s.startswith("file://"):
        return unquote(s[7:])
    return s


def _resolve_delivery_profile(delivery_profile: str) -> str:
    """Resolve delivery profile aliases (e.g. ``web_16lufs`` -> ``vod_16lufs``)."""
    aliases = {"web_16lufs": "vod_16lufs"}
    key = aliases.get(delivery_profile, delivery_profile)
    if key not in DELIVERY_PROFILES:
        raise ValueError(
            f"Unknown delivery_profile {delivery_profile!r}; "
            f"choose from {sorted(DELIVERY_PROFILES)}"
        )
    return key


def _parse_loudnorm_json(stderr_text: str) -> dict[str, Any]:
    """Extract the last FFmpeg ``loudnorm`` JSON stats block from stderr.

    Delegates to ``audio_master._parse_loudnorm_json`` (which performs finite-float
    validation), falling back to direct JSON extraction so non-finite silent-track
    blocks (e.g. ``"-inf"``) still parse cleanly for dynamic loudnorm fallback.
    """
    text = stderr_text or ""
    try:
        import audio_master as _audio_master  # type: ignore

        parsed_am = _audio_master._parse_loudnorm_json(text)
        if parsed_am:
            return dict(parsed_am)
    except Exception:
        pass

    matches = _LOUDNORM_JSON_RE.findall(text)
    if not matches:
        raise RuntimeError(
            "FFmpeg loudnorm did not emit JSON stats. stderr tail: "
            + text[-600:]
        )
    raw = json.loads(matches[-1])
    out: dict[str, Any] = dict(raw)
    for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset"):
        if k in out:
            fv = _safe_float(out[k])
            if fv is not None:
                out[k] = fv
    return out


def _safe_float(value: Any) -> Optional[float]:
    try:
        f = float(value)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None


def _ffprobe_durations(media_path: str | Path) -> dict[str, Optional[float]]:
    """Probe exact video and audio stream durations in seconds using ``ffprobe``."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "stream=codec_type,duration",
        "-show_entries",
        "format=duration",
        "-of",
        "json",
        str(media_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"ffprobe failed on {media_path}: {proc.stderr[-400:]}"
        )
    data = json.loads(proc.stdout or "{}")
    fmt_dur = _safe_float((data.get("format") or {}).get("duration"))
    vid_dur: Optional[float] = None
    aud_dur: Optional[float] = None
    for st in data.get("streams") or []:
        ctype = st.get("codec_type")
        sdur = _safe_float(st.get("duration"))
        if ctype == "video" and vid_dur is None:
            vid_dur = sdur
        elif ctype == "audio" and aud_dur is None:
            aud_dur = sdur
    if vid_dur is None:
        vid_dur = fmt_dur
    return {
        "video_duration_s": vid_dur,
        "audio_duration_s": aud_dur,
        "format_duration_s": fmt_dur,
    }


def _build_audio_pre_norm_chains(
    dialogue_wavs: Sequence[str | Path | Mapping[str, Any]],
    bgm_wav: Optional[str | Path],
    sfx_wav: Optional[str | Path],
    input_index_offset: int = 0,
    total_video_dur: Optional[float] = None,
) -> tuple[list[str], list[str]]:
    """Build audio input paths and FFmpeg filter chains up to ``[a_pre_norm]``."""
    a_fmt = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"
    audio_inputs: list[str] = []
    a_chains: list[str] = []
    mix_pads: list[str] = []

    dial_pads: list[str] = []
    for k, dw in enumerate(dialogue_wavs):
        in_idx = input_index_offset + len(audio_inputs)
        if isinstance(dw, Mapping):
            audio_inputs.append(_from_target_url(dw["path"]))
            delay_ms = int(round(float(dw.get("start_s", 0.0)) * 1000.0))
        else:
            audio_inputs.append(_from_target_url(dw))
            delay_ms = 0
        pad = f"[d{k}]"
        if delay_ms > 0:
            a_chains.append(f"[{in_idx}:a]{a_fmt},adelay={delay_ms}|{delay_ms}{pad}")
        else:
            a_chains.append(f"[{in_idx}:a]{a_fmt}{pad}")
        dial_pads.append(pad)

    has_dialogue = len(dial_pads) > 0
    if has_dialogue:
        if len(dial_pads) == 1:
            a_chains.append(
                f"{dial_pads[0]}highpass=f=85,asplit=2[narr_mix][narr_sc]"
            )
        else:
            a_chains.append(
                f"{''.join(dial_pads)}amix=inputs={len(dial_pads)}"
                ":duration=longest:dropout_transition=0:normalize=0[narr_cat]"
            )
            a_chains.append("[narr_cat]highpass=f=85,asplit=2[narr_mix][narr_sc]")
        mix_pads.append("[narr_mix]")

    if bgm_wav is not None:
        bgm_idx = input_index_offset + len(audio_inputs)
        audio_inputs.append(_from_target_url(bgm_wav))
        a_chains.append(f"[{bgm_idx}:a]{a_fmt}[bgm_fmt]")
        if has_dialogue:
            if total_video_dur is not None and total_video_dur > 0:
                a_chains.append(
                    f"[narr_sc]apad=whole_dur={total_video_dur:.6f},"
                    f"atrim=0:{total_video_dur:.6f},asetpts=PTS-STARTPTS[narr_sc_pad]"
                )
                sc_pad = "[narr_sc_pad]"
            else:
                sc_pad = "[narr_sc]"
            a_chains.append(
                f"[bgm_fmt]{sc_pad}"
                "sidechaincompress=threshold=0.025:ratio=6:attack=18:release=320"
                "[bgm_duck]"
            )
            mix_pads.append("[bgm_duck]")
        else:
            mix_pads.append("[bgm_fmt]")
    elif has_dialogue:
        a_chains.append("[narr_sc]anullsink")

    if sfx_wav is not None:
        sfx_idx = input_index_offset + len(audio_inputs)
        audio_inputs.append(_from_target_url(sfx_wav))
        a_chains.append(f"[{sfx_idx}:a]{a_fmt}[sfx_fmt]")
        mix_pads.append("[sfx_fmt]")

    dur_clamp = (
        f",apad=whole_dur={total_video_dur:.6f},atrim=0:{total_video_dur:.6f},asetpts=PTS-STARTPTS"
        if (total_video_dur is not None and total_video_dur > 0)
        else ""
    )
    if len(mix_pads) > 1:
        a_chains.append(
            f"{''.join(mix_pads)}amix=inputs={len(mix_pads)}"
            f":duration=longest:dropout_transition=0:normalize=0{dur_clamp}[a_pre_norm]"
        )
    elif len(mix_pads) == 1:
        a_chains.append(f"{mix_pads[0]}anull{dur_clamp}[a_pre_norm]")

    return audio_inputs, a_chains


def execute_xfade_master_export(
    video_clips: Sequence[Mapping[str, Any]],
    out_mp4: str | Path,
    dialogue_wavs: Sequence[str | Path | Mapping[str, Any]] = (),
    bgm_wav: Optional[str | Path] = None,
    sfx_wav: Optional[str | Path] = None,
    transitions_s: Optional[Sequence[float]] = None,
    transition_name: str = "fade",
    delivery_profile: str = "youtube_14lufs",
    subtitle_ass: Optional[str | Path] = None,
    fps: int = 24,
) -> dict[str, Any]:
    """Execute zero-drift ``tpad`` + ``xfade`` master assembly with two-pass EBU R128 loudnorm.

    Every clip tail (except the final clip) is padded with
    ``tpad=stop_mode=clone:stop_duration=<trans_i>`` so each ``xfade`` consumes
    only cloned reaction-hold frames and never pulls video ahead of dialogue.
    """
    if not video_clips:
        raise ValueError("video_clips must contain at least one clip")
    if fps <= 0:
        raise ValueError(f"fps must be positive, got {fps}")

    profile_key = _resolve_delivery_profile(delivery_profile)
    prof = DELIVERY_PROFILES[profile_key]
    out_path = Path(out_mp4)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    video_paths: list[str] = []
    durations_s: list[float] = []
    clip_transitions: list[str] = []
    for idx, clip in enumerate(video_clips):
        if not isinstance(clip, Mapping) or "path" not in clip:
            raise ValueError(f"video_clips[{idx}] must be a dict with 'path' and 'duration_s'")
        video_paths.append(_from_target_url(clip["path"]))
        durations_s.append(float(clip["duration_s"]))
        raw_tr = clip.get("transition_out", clip.get("transition", transition_name))
        clip_transitions.append(str(raw_tr) if raw_tr is not None else str(transition_name))

    n_joins = max(0, len(video_paths) - 1)
    mapped_join_transitions: list[Optional[str]] = [
        resolve_ffmpeg_transition(clip_transitions[j])
        for j in range(n_joins)
    ]
    eff_transitions_s: Optional[list[float]] = None
    if transitions_s is not None:
        if len(transitions_s) == n_joins:
            eff_transitions_s = [
                0.0 if mapped_join_transitions[j] is None else float(transitions_s[j])
                for j in range(n_joins)
            ]
        else:
            eff_transitions_s = [float(t) for t in transitions_s]
    elif any(k is None for k in mapped_join_transitions):
        eff_transitions_s = [
            0.0 if mapped_join_transitions[j] is None else 0.35
            for j in range(n_joins)
        ]

    schedule = compute_xfade_schedule(
        durations_s=durations_s,
        requested_transitions_s=eff_transitions_s,
        fps=float(fps),
    )

    d_frames: list[int] = schedule["quantized_durations_frames"]
    expected_frames = sum(d_frames)
    expected_duration_s = expected_frames / float(fps)

    # With per-clip tpad tail hold = trans_i, clip i's effective length is
    # d_frames[i] + trans_frames[i], so the zero-drift xfade offset for join j
    # is exact cumulative unpadded duration sum(d_frames[:j+1]).
    n_vid = len(video_paths)
    v_chains: list[str] = []
    for i in range(n_vid):
        tpad_s = schedule["clips"][i]["tpad_stop_duration_s"]
        if tpad_s > 0:
            v_chains.append(
                f"[{i}:v]fps={fps},settb=1/{fps},format=yuv420p,"
                f"tpad=stop_mode=clone:stop_duration={tpad_s:.6f},"
                f"setpts=PTS-STARTPTS[v{i}]"
            )
        else:
            v_chains.append(
                f"[{i}:v]fps={fps},settb=1/{fps},format=yuv420p,setpts=PTS-STARTPTS[v{i}]"
            )

    tpad_offsets_frames: list[int] = []
    if n_vid == 1:
        last_v_pad = "[v0]"
    else:
        prev_pad = "[v0]"
        cum_frames = d_frames[0]
        for j, join in enumerate(schedule["joins"]):
            next_pad = f"[v{j + 1}]"
            out_pad = f"[vx{j + 1}]"
            tpad_off_s = cum_frames / float(fps)
            tpad_offsets_frames.append(cum_frames)
            join["tpad_xfade_offset_frames"] = cum_frames
            join["tpad_xfade_offset_s"] = tpad_off_s
            join_kind = (
                mapped_join_transitions[j]
                if j < len(mapped_join_transitions)
                else resolve_ffmpeg_transition(transition_name)
            )
            if join_kind is not None and join["xfade_duration_frames"] > 0:
                v_chains.append(
                    f"{prev_pad}{next_pad}xfade=transition={join_kind}"
                    f":duration={join['xfade_duration_s']:.6f}"
                    f":offset={tpad_off_s:.6f}{out_pad}"
                )
            else:
                v_chains.append(f"{prev_pad}{next_pad}concat=n=2:v=1:a=0,fps={fps},settb=1/{fps}{out_pad}")
            prev_pad = out_pad
            cum_frames += d_frames[j + 1]
        last_v_pad = prev_pad

    schedule["tpad_compensated_total_frames"] = expected_frames
    schedule["tpad_compensated_total_duration_s"] = expected_duration_s

    if subtitle_ass is not None:
        esc_ass = _escape_ffmpeg_filter_path(_from_target_url(subtitle_ass))
        esc_fonts = _escape_ffmpeg_filter_path("/usr/share/fonts/truetype/noto")
        v_chains.append(
            f"{last_v_pad}fps={fps},tpad=stop_mode=clone:stop=2,trim=end_frame={expected_frames},"
            f"setpts=PTS-STARTPTS,ass={esc_ass}:fontsdir={esc_fonts}[vout]"
        )
    else:
        v_chains.append(
            f"{last_v_pad}fps={fps},tpad=stop_mode=clone:stop=2,trim=end_frame={expected_frames},setpts=PTS-STARTPTS[vout]"
        )

    video_filtergraph = ";".join(v_chains)

    has_audio = bool(dialogue_wavs) or bgm_wav is not None or sfx_wav is not None
    audio_loudness: dict[str, Any] = {}

    if has_audio:
        # --- Pass 1: Audio-only EBU R128 loudnorm measurement ---
        a_inputs_p1, a_chains_p1 = _build_audio_pre_norm_chains(
            dialogue_wavs=dialogue_wavs,
            bgm_wav=bgm_wav,
            sfx_wav=sfx_wav,
            input_index_offset=0,
            total_video_dur=expected_duration_s,
        )
        loudnorm_p1 = (
            f"loudnorm=I={prof['I']}:TP={prof['TP']}:LRA={prof['LRA']}:print_format=json"
        )
        afg_p1 = f"{';'.join(a_chains_p1)};[a_pre_norm]{loudnorm_p1}[aout]"
        cmd_p1: list[str] = ["ffmpeg", "-y", "-hide_banner", "-nostats"]
        for ap in a_inputs_p1:
            cmd_p1.extend(["-i", ap])
        cmd_p1.extend(["-filter_complex", afg_p1, "-map", "[aout]", "-f", "null", "-"])

        proc_p1 = subprocess.run(cmd_p1, capture_output=True, text=True)
        if proc_p1.returncode != 0:
            raise RuntimeError(
                f"FFmpeg loudnorm Pass 1 failed (rc={proc_p1.returncode}): "
                + proc_p1.stderr[-600:]
            )
        pass1_stats = _parse_loudnorm_json(proc_p1.stderr)

        required_finite = (
            "input_i",
            "input_tp",
            "input_lra",
            "input_thresh",
            "target_offset",
        )
        use_linear_p2 = all(
            _safe_float(pass1_stats.get(k)) is not None for k in required_finite
        )

        # --- Pass 2: Full xfade video + linear loudnorm mastered audio ---
        a_inputs_p2, a_chains_p2 = _build_audio_pre_norm_chains(
            dialogue_wavs=dialogue_wavs,
            bgm_wav=bgm_wav,
            sfx_wav=sfx_wav,
            input_index_offset=n_vid,
            total_video_dur=expected_duration_s,
        )
        if use_linear_p2:
            loudnorm_p2 = format_loudnorm_pass2(profile_key, pass1_stats)
        else:
            loudnorm_p2 = (
                f"loudnorm=I={prof['I']}:TP={prof['TP']}:LRA={prof['LRA']}"
                ":print_format=summary"
            )
        sr_out = int(prof["sample_rate"])
        afg_p2 = (
            f"{';'.join(a_chains_p2)};"
            f"[a_pre_norm]{loudnorm_p2},"
            f"aresample={sr_out},"
            f"aformat=sample_rates={sr_out}:channel_layouts=stereo,"
            f"apad=whole_dur={expected_duration_s:.6f},"
            f"atrim=0:{expected_duration_s:.6f},asetpts=PTS-STARTPTS[aout]"
        )
        filter_complex = f"{video_filtergraph};{afg_p2}"

        cmd_p2: list[str] = ["ffmpeg", "-y", "-hide_banner", "-nostats"]
        for vp in video_paths:
            cmd_p2.extend(["-i", vp])
        for ap in a_inputs_p2:
            cmd_p2.extend(["-i", ap])
        cmd_p2.extend(
            [
                "-filter_complex",
                filter_complex,
                "-map",
                "[vout]",
                "-map",
                "[aout]",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-tune",
                "animation",
                "-pix_fmt",
                "yuv420p",
                "-r",
                str(int(fps)),
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ac",
                "2",
                "-ar",
                str(sr_out),
                "-movflags",
                "+faststart",
                str(out_path),
            ]
        )
        proc_p2 = subprocess.run(cmd_p2, capture_output=True, text=True)
        if proc_p2.returncode != 0:
            raise RuntimeError(
                f"FFmpeg master export Pass 2 failed (rc={proc_p2.returncode}): "
                + proc_p2.stderr[-600:]
            )

        # Verify actual integrated loudness of the final muxed MP4
        cmd_verify = [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            str(out_path),
            "-af",
            f"loudnorm=I={prof['I']}:TP={prof['TP']}:LRA={prof['LRA']}:print_format=json",
            "-f",
            "null",
            "-",
        ]
        proc_v = subprocess.run(cmd_verify, capture_output=True, text=True)
        verified_stats: dict[str, Any] = {}
        if proc_v.returncode == 0:
            try:
                verified_stats = _parse_loudnorm_json(proc_v.stderr)
            except RuntimeError:
                verified_stats = {}

        audio_loudness = {
            "delivery_profile": delivery_profile,
            "target_i": float(prof["I"]),
            "target_tp": float(prof["TP"]),
            "target_lra": float(prof["LRA"]),
            "input_i": _safe_float(verified_stats.get("input_i")),
            "input_tp": _safe_float(verified_stats.get("input_tp")),
            "input_lra": _safe_float(verified_stats.get("input_lra")),
            "input_thresh": _safe_float(verified_stats.get("input_thresh")),
            "target_offset": _safe_float(verified_stats.get("target_offset")),
            "pass1_measured": pass1_stats,
            "verified_measured": verified_stats,
            "two_pass_linear": use_linear_p2,
        }
    else:
        # Video-only xfade assembly
        cmd_v: list[str] = ["ffmpeg", "-y", "-hide_banner", "-nostats"]
        for vp in video_paths:
            cmd_v.extend(["-i", vp])
        cmd_v.extend(
            [
                "-filter_complex",
                video_filtergraph,
                "-map",
                "[vout]",
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-tune",
                "animation",
                "-pix_fmt",
                "yuv420p",
                "-r",
                str(int(fps)),
                "-movflags",
                "+faststart",
                str(out_path),
            ]
        )
        proc_v = subprocess.run(cmd_v, capture_output=True, text=True)
        if proc_v.returncode != 0:
            raise RuntimeError(
                f"FFmpeg video-only master export failed (rc={proc_v.returncode}): "
                + proc_v.stderr[-600:]
            )

    probe = _ffprobe_durations(out_path)
    actual_video_duration_s = float(probe["video_duration_s"] or 0.0)
    actual_audio_duration_s = probe["audio_duration_s"]
    drift_s = round(abs(actual_video_duration_s - expected_duration_s), 6)

    return {
        "out_mp4": str(out_path),
        "expected_duration_s": round(expected_duration_s, 6),
        "actual_video_duration_s": round(actual_video_duration_s, 6),
        "actual_audio_duration_s": (
            round(actual_audio_duration_s, 6)
            if actual_audio_duration_s is not None
            else None
        ),
        "drift_s": drift_s,
        "schedule": schedule,
        "audio_loudness": audio_loudness,
    }
