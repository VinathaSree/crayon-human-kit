"""Multi-Character Dialogue Bus for Kit v120.0.0.

Combines multiple per-character dialogue WAV stems (e.g. ``actor1``, ``actor2``,
``narrator``) into a single broadcast-ready 48 kHz 16-bit stereo WAV dialogue
bus using FFmpeg, while emitting exact per-line timing metadata and subtitle
cues ready for ``ass_subtitle_engine`` and ``audio_master.master_episode_audio``.
"""

from __future__ import annotations

import math
import os
import shutil
import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple, Union

KIT_VERSION = "120.0.0"
DEFAULT_DIALOGUE_SR = 48000
VALID_ACTOR_SLOTS: Tuple[str, ...] = ("actor1", "actor2", "narrator")

__all__ = [
    "KIT_VERSION",
    "DEFAULT_DIALOGUE_SR",
    "VALID_ACTOR_SLOTS",
    "DialogueLine",
    "probe_wav_duration_s",
    "mix_dialogue_bus",
]


@dataclass
class DialogueLine:
    """Single timed character dialogue stem for multi-character bus mixing."""

    speaker_id: str
    actor_slot: str = "actor1"  # "actor1" | "actor2" | "narrator"
    text: str = ""
    start_s: float = 0.0
    wav_path: Optional[str] = None
    duration_s: Optional[float] = None
    language: str = "en"
    emotion: str = "neutral"
    gain: float = 1.0

    def __post_init__(self) -> None:
        if not isinstance(self.speaker_id, str) or not self.speaker_id.strip():
            raise ValueError("speaker_id must be a non-empty string.")
        if self.actor_slot not in VALID_ACTOR_SLOTS:
            raise ValueError(
                f"Invalid actor_slot {self.actor_slot!r}; "
                f"expected one of {VALID_ACTOR_SLOTS}."
            )
        if not isinstance(self.text, str):
            self.text = str(self.text)
        self.start_s = float(self.start_s)
        if not math.isfinite(self.start_s) or self.start_s < 0.0:
            raise ValueError(f"start_s must be a finite number >= 0.0, got {self.start_s!r}.")
        if self.wav_path is not None:
            self.wav_path = str(self.wav_path)
        if self.duration_s is not None:
            self.duration_s = float(self.duration_s)
            if not math.isfinite(self.duration_s) or self.duration_s <= 0.0:
                raise ValueError(
                    f"duration_s must be a positive finite number, got {self.duration_s!r}."
                )
        self.gain = float(self.gain)
        if not math.isfinite(self.gain) or self.gain < 0.0:
            raise ValueError(f"gain must be a finite number >= 0.0, got {self.gain!r}.")


def _require_tool(binary: str) -> str:
    path = shutil.which(binary)
    if not path:
        raise RuntimeError(f"Required audio binary '{binary}' was not found on PATH.")
    return path


def _normalize_line(item: Union[DialogueLine, Mapping[str, Any]]) -> DialogueLine:
    """Convert a DialogueLine or mapping/dict into a validated DialogueLine."""
    if isinstance(item, DialogueLine):
        return item
    if isinstance(item, Mapping):
        if "speaker_id" not in item:
            raise ValueError("Dialogue line dict is missing required key 'speaker_id'.")
        return DialogueLine(
            speaker_id=str(item["speaker_id"]),
            actor_slot=str(item.get("actor_slot", "actor1")),
            text=str(item.get("text", "")),
            start_s=float(item.get("start_s", 0.0)),
            wav_path=str(item["wav_path"]) if item.get("wav_path") is not None else None,
            duration_s=float(item["duration_s"]) if item.get("duration_s") is not None else None,
            language=str(item.get("language", "en")),
            emotion=str(item.get("emotion", "neutral")),
            gain=float(item.get("gain", 1.0)),
        )
    raise TypeError(f"Expected DialogueLine or dict, got {type(item).__name__}.")


def probe_wav_duration_s(wav_path: Union[str, Path]) -> float:
    """Probe the exact duration in seconds of a WAV/audio file.

    Uses stdlib ``wave`` first for fast, zero-subprocess WAV inspection, and
    falls back to ``ffprobe`` for non-PCM WAVs or other FFmpeg-supported formats.
    """
    path = Path(wav_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file not found: {path}")

    # Primary: stdlib wave (fast, exact sample-count ratio for PCM WAV)
    try:
        with wave.open(str(path), "rb") as wf:
            nframes = wf.getnframes()
            framerate = wf.getframerate()
        if framerate > 0 and nframes >= 0:
            dur = float(nframes) / float(framerate)
            if math.isfinite(dur) and dur > 0.0:
                return dur
    except (wave.Error, EOFError, OSError):
        pass

    # Fallback: ffprobe
    ffprobe = _require_tool("ffprobe")
    cmd = [
        ffprobe,
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode == 0:
        raw = (proc.stdout or "").strip().splitlines()
        if raw:
            try:
                dur = float(raw[0].strip())
                if math.isfinite(dur) and dur > 0.0:
                    return dur
            except ValueError:
                pass

    raise RuntimeError(
        f"Failed to probe duration for audio file {path}: {(proc.stderr or '').strip()}"
    )


def mix_dialogue_bus(
    lines: Sequence[Union[DialogueLine, Dict[str, Any]]],
    out_wav: Union[str, Path],
    *,
    total_duration_s: Optional[float] = None,
    sr: int = DEFAULT_DIALOGUE_SR,
) -> Dict[str, Any]:
    """Mix multiple character dialogue stems into a single stereo WAV bus.

    Parameters
    ----------
    lines:
        Sequence of ``DialogueLine`` instances or equivalent dicts.
    out_wav:
        Destination path for the mixed 16-bit stereo PCM WAV file.
    total_duration_s:
        Optional exact output duration in seconds (pads with silence and trims
        to ``total_duration_s`` via ``apad`` + ``atrim``).
    sr:
        Output sample rate in Hz (default ``48000``).

    Returns
    -------
    dict
        ``{"out_wav": str, "total_duration_s": float, "sr": int,
        "line_timings": list[dict], "subtitle_cues": list[tuple[float, float, str]]}``.
    """
    if isinstance(sr, bool) or int(sr) <= 0:
        raise ValueError(f"sr must be a positive integer, got {sr!r}.")
    sr_i = int(sr)

    if total_duration_s is not None:
        if isinstance(total_duration_s, bool):
            raise ValueError("total_duration_s must be a positive finite number.")
        total_duration_s = float(total_duration_s)
        if not math.isfinite(total_duration_s) or total_duration_s <= 0.0:
            raise ValueError(
                f"total_duration_s must be a positive finite number, got {total_duration_s!r}."
            )

    normalized: List[DialogueLine] = [_normalize_line(item) for item in lines]

    # Resolve each line's WAV path and exact duration from disk
    resolved_entries: List[Tuple[int, DialogueLine, str, float]] = []
    for idx, line in enumerate(normalized):
        if not line.wav_path or not str(line.wav_path).strip():
            raise FileNotFoundError(
                f"DialogueLine for speaker '{line.speaker_id}' (index {idx}) is missing wav_path."
            )
        wav_abs = str(Path(line.wav_path).expanduser().resolve())
        if not os.path.isfile(wav_abs):
            raise FileNotFoundError(
                f"Dialogue WAV not found for speaker '{line.speaker_id}': {wav_abs}"
            )
        exact_dur = probe_wav_duration_s(wav_abs)
        resolved_entries.append((idx, line, wav_abs, exact_dur))

    out_abs = os.path.abspath(str(out_wav))
    parent = os.path.dirname(out_abs)
    if parent:
        os.makedirs(parent, exist_ok=True)

    ffmpeg = _require_tool("ffmpeg")

    if not resolved_entries:
        if total_duration_s is None:
            raise ValueError("Cannot mix empty dialogue lines without total_duration_s.")
        cmd = [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel", "error",
            "-f", "lavfi",
            "-i", f"anullsrc=r={sr_i}:cl=stereo",
            "-filter_complex",
            f"[0:a]atrim=0:{total_duration_s:.6f},asetpts=PTS-STARTPTS[bus]",
            "-map", "[bus]",
            "-ac", "2",
            "-ar", str(sr_i),
            "-c:a", "pcm_s16le",
            out_abs,
        ]
    else:
        input_args: List[str] = []
        filter_parts: List[str] = []
        stem_labels: List[str] = []

        for idx, (_, line, wav_abs, _dur) in enumerate(resolved_entries):
            input_args.extend(["-i", wav_abs])
            delay_ms = int(round(line.start_s * 1000.0))
            lbl = f"[d{idx}]"
            filter_parts.append(
                f"[{idx}:a]"
                f"aformat=sample_fmts=fltp:sample_rates={sr_i}:channel_layouts=stereo,"
                f"volume={line.gain:.6g},"
                f"adelay={delay_ms}|{delay_ms}"
                f"{lbl}"
            )
            stem_labels.append(lbl)

        amix_expr = (
            f"{''.join(stem_labels)}"
            f"amix=inputs={len(stem_labels)}:duration=longest:dropout_transition=0:normalize=0"
        )
        if total_duration_s is not None:
            filter_parts.append(
                f"{amix_expr},apad,atrim=0:{total_duration_s:.6f},asetpts=PTS-STARTPTS[bus]"
            )
        else:
            filter_parts.append(f"{amix_expr}[bus]")

        filter_graph = ";".join(filter_parts)
        cmd = [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel", "error",
            *input_args,
            "-filter_complex", filter_graph,
            "-map", "[bus]",
            "-ac", "2",
            "-ar", str(sr_i),
            "-c:a", "pcm_s16le",
            out_abs,
        ]

    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not os.path.isfile(out_abs):
        raise RuntimeError(
            f"FFmpeg dialogue bus mix failed: {(proc.stderr or '').strip()}"
        )

    out_dur = probe_wav_duration_s(out_abs)

    # Build chronologically ordered line timings and subtitle cues
    ordered_entries = sorted(resolved_entries, key=lambda item: (item[1].start_s, item[0]))
    line_timings: List[Dict[str, Any]] = []
    subtitle_cues: List[Tuple[float, float, str]] = []

    for _, line, wav_abs, exact_dur in ordered_entries:
        start_s = float(line.start_s)
        end_s = round(start_s + exact_dur, 6)
        line_timings.append(
            {
                "speaker_id": line.speaker_id,
                "actor_slot": line.actor_slot,
                "start_s": start_s,
                "end_s": end_s,
                "duration_s": float(exact_dur),
                "wav_path": wav_abs,
                "text": line.text,
            }
        )
        if line.text.strip():
            subtitle_cues.append((start_s, end_s, line.text))

    return {
        "out_wav": out_abs,
        "total_duration_s": float(out_dur),
        "sr": sr_i,
        "line_timings": line_timings,
        "subtitle_cues": subtitle_cues,
    }
