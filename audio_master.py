"""Universal MP3/WAV 6-viseme lip-sync, procedural Indian BGM beds, and broadcast audio mastering.

Studio audio mastering module for the Indian Mythology 2D Animation Kit
(v71.0.0 Anime Episode Engine & Clean Architecture Studio). Closes Pillar A
(universal audio-driven lip-sync beyond WAV-only guards) and Pillar C
(broadcast-ready stereo Indian mythology audio beds, true sidechain ducking,
and EBU R128 -14 LUFS loudness normalization).

Core capabilities:
1. Universal Audio Probing & 6-Viseme Lip-Sync:
   - ``probe_audio_duration(audio_path) -> float`` via ``ffprobe`` with stdlib ``wave`` fallback.
   - ``decode_audio_to_pcm_mono(audio_path, sr=24000)`` auto-decodes ``.mp3``, ``.wav``,
     ``.m4a``, ``.ogg``, ``.flac``, and other FFmpeg-supported containers to 24 kHz mono PCM.
   - ``extract_audio_visemes(audio_path, fps=24, speaker=None) -> list[dict]`` computes
     frame-accurate multi-band spectral energy + ZCR + envelope-weighted 6-viseme tracks
     (``rest``, ``mm``, ``ee``, ``oh``, ``ah``, ``fv``) with ``speaking`` and ``jaw_open``.
2. Procedural Loopable Indian BGM & Ambient Beds:
   - ``generate_ambient_bed(preset, duration_s, out_wav, sr=24000, seed=42)`` synthesizes
     warm, copyright-free, seamlessly loopable stereo beds:
     ``"tanpura_drone"``, ``"temple_ambience"``, ``"forest_ashram"``,
     ``"war_drum_pulse"``, and ``"cosmic_void"``.
3. Stereo Broadcast Mastering with True Sidechain Ducking:
   - ``master_episode_audio(...) -> dict`` mixes narration + ``sfx_mixer`` cues +
     BGM/ambient bed in stereo using FFmpeg ``sidechaincompress`` ducking and two-pass
     EBU R128 ``loudnorm`` targeting ``-14.0 LUFS``.
"""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import struct
import subprocess
import tempfile
import warnings
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

KIT_VERSION = "71.0.0"
DEFAULT_ANALYSIS_SR = 24000
DEFAULT_MASTER_SR = 48000

DELIVERY_PROFILES: Dict[str, Dict[str, float]] = {
    "youtube_14lufs": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    "vod_16lufs": {"target_lufs": -16.0, "true_peak_db": -1.5, "lra": 11.0},
    "broadcast_23lufs": {"target_lufs": -23.0, "true_peak_db": -1.0, "lra": 7.0},
}

VISEME_SET: Tuple[str, ...] = ("rest", "mm", "ee", "oh", "ah", "fv")

AMBIENT_PRESETS: Dict[str, str] = {
    "tanpura_drone": (
        "Warm Sa-Pa-Sa harmonic tanpura drone with gentle jawari shimmer and "
        "four-string Pa-Sa-Sa-sa cyclic overtone bloom."
    ),
    "temple_ambience": (
        "Sanctuary breeze with soft warm low-pass air and distant resonant "
        "temple ghanta (bell) harmonic chimes."
    ),
    "forest_ashram": (
        "Serene hermitage breeze with gentle bamboo-flute harmonic air pads "
        "and delicate distant forest overtones."
    ),
    "war_drum_pulse": (
        "Driving mridangam and dundubhi rhythmic war-drum tension bed with "
        "pitched bass strikes, rim accents, and a low heroic drone."
    ),
    "cosmic_void": (
        "Deep Mount Kailasha celestial sub-harmonic drone with slow ethereal "
        "fifth overtone drift and spacious stereo breath."
    ),
}

USAGE_NOTES = """audio_master.py — Kit v71.0.0 Broadcast Audio & Universal Lip-Sync Engine

Quick Start:
  1. Probe any audio file duration (.mp3, .wav, .m4a, .ogg):
       dur = probe_audio_duration("narration.mp3")

  2. Extract frame-accurate 6-viseme lip-sync (rest/mm/ee/oh/ah/fv):
       frames = extract_audio_visemes("narration.mp3", fps=24, speaker="shiva")
       # Each item: {
       #   "frame": 0, "time_s": 0.0, "viseme": "ah", "mouth": "ah",
       #   "speaking": True, "jaw_open": 0.82, "mouth_open": 0.82,
       #   "rms": 0.14, "zcr_hz": 720.0, "speaker": "shiva"
       # }

  3. Generate a copyright-free loopable Indian BGM / ambient bed:
       bed_wav = generate_ambient_bed("tanpura_drone", 12.0, "/tmp/tanpura.wav", sr=24000, seed=42)
       # Presets: "tanpura_drone", "temple_ambience", "forest_ashram",
       #          "war_drum_pulse", "cosmic_void"

  4. Master stereo episode audio with FFmpeg sidechain ducking & -14 LUFS loudnorm:
       report = master_episode_audio(
           out_path="/tmp/episode_master.mp3",
           narration_path="/tmp/narration.mp3",
           ambient_preset="war_drum_pulse",
           sfx_cues=[{"time": 1.2, "sfx": "shankha_conch", "gain": 0.85}],
           duck_db=-12.0,
           target_lufs=-14.0,
       )
"""

__all__ = [
    "KIT_VERSION",
    "DEFAULT_ANALYSIS_SR",
    "DEFAULT_MASTER_SR",
    "DELIVERY_PROFILES",
    "VISEME_SET",
    "AMBIENT_PRESETS",
    "USAGE_NOTES",
    "list_ambient_presets",
    "probe_audio_duration",
    "decode_audio_to_pcm_mono",
    "extract_audio_visemes",
    "viseme_sequence_strings",
    "generate_ambient_bed",
    "measure_loudness",
    "measure_loudness_ebur128",
    "master_episode_audio",
]


# ---------------------------------------------------------------------------
# Internal Utilities
# ---------------------------------------------------------------------------

def _require_tool(binary: str) -> str:
    path = shutil.which(binary)
    if not path:
        raise RuntimeError(f"Required audio binary '{binary}' was not found on PATH.")
    return path


def _validate_positive_float(value: Any, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a positive finite number.")
    try:
        val = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a positive finite number.") from exc
    if not math.isfinite(val) or val <= 0.0:
        raise ValueError(f"{name} must be a positive finite number.")
    return val


def _validate_positive_int(value: Any, name: str) -> int:
    val = _validate_positive_float(value, name)
    ival = int(round(val))
    if ival < 1:
        raise ValueError(f"{name} must be >= 1.")
    return ival


def _validate_finite_float(value: Any, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a finite number.")
    try:
        val = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite number.") from exc
    if not math.isfinite(val):
        raise ValueError(f"{name} must be a finite number.")
    return val


def _write_pcm16_wav(samples: np.ndarray, out_wav: str, sr: int) -> str:
    """Write mono (N,) or stereo (N, 2) float samples in [-1, 1] to 16-bit PCM WAV."""
    arr = np.asarray(samples, dtype=np.float64)
    if arr.ndim == 1:
        channels = 1
        clipped = np.clip(np.nan_to_num(arr, nan=0.0, posinf=1.0, neginf=-1.0), -1.0, 1.0)
        pcm = np.round(clipped * 32767.0).astype("<i2")
    elif arr.ndim == 2 and arr.shape[1] in (1, 2):
        channels = arr.shape[1]
        clipped = np.clip(np.nan_to_num(arr, nan=0.0, posinf=1.0, neginf=-1.0), -1.0, 1.0)
        pcm = np.round(clipped * 32767.0).astype("<i2").reshape(-1)
    else:
        raise ValueError(f"Expected 1D mono or 2D (N, 1|2) stereo array, got shape {arr.shape}.")

    out_abs = os.path.abspath(out_wav)
    parent = os.path.dirname(out_abs)
    if parent:
        os.makedirs(parent, exist_ok=True)

    with wave.open(out_abs, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(int(sr))
        wf.writeframes(pcm.tobytes())
    return out_abs


def _one_pole_lowpass(x: np.ndarray, cutoff_hz: float, sr: int) -> np.ndarray:
    """Fast vectorized first-order low-pass filter using FFT brickwall-smooth rolloff."""
    n = len(x)
    if n <= 1:
        return x.copy()
    freqs = np.fft.rfftfreq(n, d=1.0 / float(sr))
    spec = np.fft.rfft(x)
    # Smooth Butterworth-like 2nd-order magnitude rolloff (zero phase, click-free on loops)
    fc = max(1.0, float(cutoff_hz))
    resp = 1.0 / np.sqrt(1.0 + (freqs / fc) ** 4)
    return np.fft.irfft(spec * resp, n=n)


def _bandpass_smooth(x: np.ndarray, low_hz: float, high_hz: float, sr: int) -> np.ndarray:
    """Smooth zero-phase bandpass filter suitable for seamlessly loopable ambient beds."""
    n = len(x)
    if n <= 1:
        return x.copy()
    freqs = np.fft.rfftfreq(n, d=1.0 / float(sr))
    spec = np.fft.rfft(x)
    lo = max(1.0, float(low_hz))
    hi = max(lo + 1.0, float(high_hz))
    hp = (freqs / lo) ** 2 / (1.0 + (freqs / lo) ** 2)
    lp = 1.0 / np.sqrt(1.0 + (freqs / hi) ** 4)
    return np.fft.irfft(spec * hp * lp, n=n)


def _apply_loop_crossfade(buf: np.ndarray, target_n: int, xfade_n: int) -> np.ndarray:
    """Wrap tail beyond ``target_n`` into the head with an equal-power crossfade for seamless loops."""
    if buf.shape[0] <= target_n or xfade_n <= 1:
        return buf[:target_n].copy()
    avail = min(xfade_n, buf.shape[0] - target_n, target_n // 2)
    out = buf[:target_n].copy()
    tail = buf[target_n : target_n + avail]
    t = np.linspace(0.0, 0.5 * math.pi, avail, dtype=np.float64)
    fade_in = np.sin(t)
    fade_out = np.cos(t)
    if out.ndim == 2:
        fade_in = fade_in[:, None]
        fade_out = fade_out[:, None]
    out[:avail] = out[:avail] * fade_in + tail * fade_out
    return out


# ---------------------------------------------------------------------------
# 1. Universal MP3/WAV Probing, Decoding & 6-Viseme Lip-Sync
# ---------------------------------------------------------------------------

def probe_audio_duration(audio_path: str) -> float:
    """Probe the duration in seconds of any audio file (MP3, WAV, M4A, OGG, FLAC).

    Uses ``ffprobe`` first and falls back to Python's stdlib ``wave`` module for WAV files.
    """
    path = os.path.abspath(str(audio_path))
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Audio file not found: {path}")

    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        cmd = [
            ffprobe,
            "-v", "error",
            "-show_entries", "format=duration:stream=duration",
            "-of", "json",
            path,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode == 0 and proc.stdout.strip():
            try:
                info = json.loads(proc.stdout)
                fmt_dur = info.get("format", {}).get("duration")
                if fmt_dur is not None:
                    d = float(fmt_dur)
                    if math.isfinite(d) and d > 0.0:
                        return d
                for st in info.get("streams", []):
                    sd = st.get("duration")
                    if sd is not None:
                        d = float(sd)
                        if math.isfinite(d) and d > 0.0:
                            return d
            except (ValueError, TypeError, json.JSONDecodeError):
                pass

    # Stdlib wave fallback for WAV containers
    try:
        with wave.open(path, "rb") as wf:
            fr = wf.getframerate()
            nf = wf.getnframes()
            if fr > 0 and nf > 0:
                return float(nf) / float(fr)
    except (wave.Error, EOFError, OSError):
        pass

    raise ValueError(f"Unable to probe valid audio duration for '{path}'.")


def _decode_wav_stdlib_mono(path: str, target_sr: int) -> Tuple[np.ndarray, int]:
    """Fallback stdlib PCM WAV decoder when FFmpeg is unavailable."""
    with wave.open(path, "rb") as wf:
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        in_sr = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)

    if nframes <= 0 or in_sr <= 0 or nch <= 0:
        return np.zeros(0, dtype=np.float32), target_sr

    frame_bytes = nch * sw
    actual = min(nframes, len(raw) // frame_bytes)
    raw = raw[: actual * frame_bytes]
    if sw == 2:
        data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sw == 1:
        data = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    elif sw == 4:
        data = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
    elif sw == 3:
        vals = []
        mv = memoryview(raw)
        for off in range(0, len(raw), 3):
            v = mv[off] | (mv[off + 1] << 8) | (mv[off + 2] << 16)
            if v & 0x800000:
                v -= 0x1000000
            vals.append(v)
        data = np.asarray(vals, dtype=np.float64) / 8388608.0
    else:
        raise ValueError(f"Unsupported WAV sample width: {sw} bytes")

    if nch > 1:
        data = data.reshape(actual, nch).mean(axis=1)

    if in_sr != target_sr and len(data) > 1:
        out_n = max(1, int(round(len(data) * float(target_sr) / float(in_sr))))
        xp = np.linspace(0.0, 1.0, len(data))
        x_new = np.linspace(0.0, 1.0, out_n)
        data = np.interp(x_new, xp, data)

    return data.astype(np.float32), int(target_sr)


def decode_audio_to_pcm_mono(
    audio_path: str,
    sr: int = DEFAULT_ANALYSIS_SR,
) -> Tuple[np.ndarray, int]:
    """Decode any audio file (.mp3, .wav, .m4a, .ogg, .flac, etc.) to mono float32 PCM.

    Uses FFmpeg to decode directly to 16-bit signed little-endian mono PCM at ``sr`` Hz
    (default 24000 Hz), eliminating the legacy ``.wav``-only restriction.
    """
    path = os.path.abspath(str(audio_path))
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Audio file not found: {path}")
    target_sr = _validate_positive_int(sr, "sr")

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        cmd = [
            ffmpeg,
            "-hide_banner",
            "-loglevel", "error",
            "-i", path,
            "-vn",
            "-ac", "1",
            "-ar", str(target_sr),
            "-f", "s16le",
            "-acodec", "pcm_s16le",
            "pipe:1",
        ]
        proc = subprocess.run(cmd, capture_output=True, check=False)
        if proc.returncode == 0 and proc.stdout:
            n_samples = len(proc.stdout) // 2
            samples = np.frombuffer(proc.stdout[: n_samples * 2], dtype="<i2").astype(np.float32) / 32768.0
            return samples, target_sr
        # Fall back to stdlib wave only if the file is a WAV and ffmpeg failed
        if path.lower().endswith(".wav"):
            return _decode_wav_stdlib_mono(path, target_sr)
        err_msg = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"FFmpeg failed to decode '{path}': {err_msg or 'unknown error'}")

    if path.lower().endswith(".wav"):
        return _decode_wav_stdlib_mono(path, target_sr)
    raise RuntimeError(f"FFmpeg is required to decode non-WAV audio file '{path}'.")


def extract_audio_visemes(
    audio_path: str,
    fps: int = 24,
    speaker: Optional[str] = None,
    *,
    hold_frames: int = 2,
    silence_threshold: float = 0.015,
    sr: int = DEFAULT_ANALYSIS_SR,
) -> List[Dict[str, Any]]:
    """Extract frame-accurate 6-viseme lip-sync data from any MP3/WAV/M4A/OGG audio file.

    Returns a list of per-frame dicts, one per video frame at ``fps``:
      - ``frame``: int frame index (0-based)
      - ``time_s``: float timestamp in seconds
      - ``viseme``: one of ``"rest"``, ``"mm"``, ``"ee"``, ``"oh"``, ``"ah"``, ``"fv"``
      - ``mouth``: alias of ``viseme`` for direct rig/director compatibility
      - ``speaking``: bool (``False`` for ``"rest"``, ``True`` for active speech visemes)
      - ``jaw_open``: float in ``[0.0, 1.0]`` (envelope-weighted, temporally smoothed)
      - ``mouth_open``: alias of ``jaw_open``
      - ``rms``: float frame RMS amplitude
      - ``zcr_hz``: float sample-rate-independent zero-crossing rate in Hz
      - ``speaker``: ``speaker`` argument (or ``None``)
    """
    fps_i = _validate_positive_int(fps, "fps")
    hold_i = _validate_positive_int(hold_frames, "hold_frames")
    sil_thr = max(0.001, _validate_positive_float(silence_threshold, "silence_threshold"))

    mono, actual_sr = decode_audio_to_pcm_mono(audio_path, sr=sr)
    n_mono = len(mono)
    if n_mono == 0:
        return []

    duration = float(n_mono) / float(actual_sr)
    num_frames = max(1, int(math.ceil(duration * float(fps_i))))

    rms_arr = np.zeros(num_frames, dtype=np.float64)
    zcr_arr = np.zeros(num_frames, dtype=np.float64)
    low_ratio = np.zeros(num_frames, dtype=np.float64)   # 80 - 650 Hz (fundamental / rounded vowels / nasals)
    mid_ratio = np.zeros(num_frames, dtype=np.float64)   # 650 - 2200 Hz (open & front formants)
    high_ratio = np.zeros(num_frames, dtype=np.float64)  # 2200 - 4500 Hz (bright / ee formants)
    fric_ratio = np.zeros(num_frames, dtype=np.float64)  # 3500 - 9500 Hz (fricatives / fv / sibilants)

    for fi in range(num_frames):
        s0 = int(round(fi * actual_sr / float(fps_i)))
        s1 = int(round((fi + 1) * actual_sr / float(fps_i)))
        s0 = max(0, min(n_mono, s0))
        s1 = max(s0, min(n_mono, s1))
        seg = mono[s0:s1].astype(np.float64)
        seg_len = len(seg)
        if seg_len < 2:
            continue

        centered = seg - np.mean(seg)
        rms = float(np.sqrt(np.mean(centered * centered)))
        rms_arr[fi] = rms

        signs = centered >= 0.0
        crossings = int(np.count_nonzero(signs[1:] != signs[:-1]))
        zcr_arr[fi] = (crossings * float(actual_sr)) / (2.0 * float(seg_len - 1))

        # Hann-windowed FFT band energy
        win = np.hanning(seg_len)
        n_fft = max(256, 1 << (seg_len - 1).bit_length())
        spec = np.abs(np.fft.rfft(centered * win, n=n_fft)) ** 2
        freqs = np.fft.rfftfreq(n_fft, d=1.0 / float(actual_sr))

        total_e = float(np.sum(spec[(freqs >= 80.0) & (freqs <= 9500.0)])) + 1e-12
        low_e = float(np.sum(spec[(freqs >= 80.0) & (freqs < 650.0)]))
        mid_e = float(np.sum(spec[(freqs >= 650.0) & (freqs < 2200.0)]))
        high_e = float(np.sum(spec[(freqs >= 2200.0) & (freqs < 4500.0)]))
        fric_e = float(np.sum(spec[(freqs >= 3500.0) & (freqs <= 9500.0)]))

        low_ratio[fi] = low_e / total_e
        mid_ratio[fi] = mid_e / total_e
        high_ratio[fi] = high_e / total_e
        fric_ratio[fi] = fric_e / total_e

    peak_rms = float(np.max(rms_arr)) if num_frames > 0 else 0.0
    eff_silence = max(sil_thr, peak_rms * 0.08)

    # Smooth amplitude envelope for natural jaw openness
    if num_frames >= 3:
        kernel = np.array([0.22, 0.56, 0.22], dtype=np.float64)
        env_rms = np.convolve(rms_arr, kernel, mode="same")
    else:
        env_rms = rms_arr.copy()

    raw_visemes: List[str] = []
    for fi in range(num_frames):
        rms = rms_arr[fi]
        zcr = zcr_arr[fi]
        lo = low_ratio[fi]
        mi = mid_ratio[fi]
        hi = high_ratio[fi]
        fr = fric_ratio[fi]

        if peak_rms < sil_thr or rms < eff_silence:
            raw_visemes.append("rest")
            continue

        rel_rms = rms / max(peak_rms, 1e-9)

        # 1. Fricative / labiodental ("fv"): dominant high-frequency energy or high ZCR
        if (fr >= 0.34 and zcr >= 2200.0) or (zcr >= 3000.0 and rel_rms < 0.78) or (fr >= 0.48 and lo < 0.30):
            raw_visemes.append("fv")
        # 2. Closed nasal / bilabial hum ("mm"): low energy near threshold or strong low-only murmur
        elif rel_rms < 0.24 or (rel_rms < 0.34 and lo >= 0.65 and zcr < 650.0):
            raw_visemes.append("mm")
        # 3. Wide open vowel ("ah"): strong relative RMS with rich low+mid formant energy
        elif (rel_rms >= 0.62 and (lo + mi) >= 0.65 and zcr < 1950.0) or rel_rms >= 0.80:
            raw_visemes.append("ah")
        # 4. Bright / front vowel ("ee"): elevated mid-high / high formant energy & ZCR
        elif (hi >= 0.20 and zcr >= 1050.0) or (zcr >= 1350.0 and mi + hi >= 0.45):
            raw_visemes.append("ee")
        # 5. Rounded back vowel ("oh"): low-band dominant with moderate ZCR and energy
        else:
            raw_visemes.append("oh")

    # Apply minimum hold_frames smoothing so visemes don't flicker on 1-frame transients
    if hold_i > 1 and len(raw_visemes) > 1:
        smoothed: List[str] = []
        cur = raw_visemes[0]
        run = 1
        for v in raw_visemes[1:]:
            if v == cur:
                smoothed.append(cur)
                run += 1
            elif run < hold_i and not (cur == "rest" and v != "rest"):
                # Allow instant onset from rest -> speech; hold speech visemes cleanly
                smoothed.append(cur)
                run += 1
            else:
                smoothed.append(cur)
                cur = v
                run = 1
        smoothed.append(cur)
    else:
        smoothed = raw_visemes

    # Envelope-weighted jaw openness calibrated per viseme class
    viseme_jaw_base = {
        "rest": 0.0,
        "mm": 0.12,
        "fv": 0.24,
        "ee": 0.46,
        "oh": 0.58,
        "ah": 0.84,
    }
    jaw_raw = np.zeros(num_frames, dtype=np.float64)
    for fi, vis in enumerate(smoothed):
        if vis == "rest" or peak_rms < sil_thr:
            jaw_raw[fi] = 0.0
        else:
            rel_env = min(1.0, max(0.0, env_rms[fi] / max(peak_rms, 1e-9)))
            base = viseme_jaw_base[vis]
            jaw_raw[fi] = min(1.0, max(0.0, base * 0.60 + rel_env * 0.40))

    if num_frames >= 3:
        jaw_smooth = np.convolve(jaw_raw, np.array([0.2, 0.6, 0.2]), mode="same")
        for fi, vis in enumerate(smoothed):
            if vis == "rest":
                jaw_smooth[fi] = 0.0
    else:
        jaw_smooth = jaw_raw

    frames: List[Dict[str, Any]] = []
    for fi in range(num_frames):
        vis = smoothed[fi]
        speaking = vis != "rest"
        jaw = round(float(min(1.0, max(0.0, jaw_smooth[fi]))), 4)
        frames.append({
            "frame": fi,
            "time_s": round(fi / float(fps_i), 4),
            "viseme": vis,
            "mouth": vis,
            "speaking": speaking,
            "jaw_open": jaw,
            "mouth_open": jaw,
            "rms": round(float(rms_arr[fi]), 6),
            "zcr_hz": round(float(zcr_arr[fi]), 2),
            "speaker": speaker,
        })
    return frames


def viseme_sequence_strings(viseme_frames: Sequence[Dict[str, Any]]) -> List[str]:
    """Extract just the viseme string sequence from ``extract_audio_visemes`` output."""
    return [str(f.get("viseme", "rest")) for f in viseme_frames]


# ---------------------------------------------------------------------------
# 2. Procedural Loopable Indian BGM & Ambient Beds
# ---------------------------------------------------------------------------

def list_ambient_presets() -> List[str]:
    """Return sorted list of available procedural Indian BGM / ambient bed presets."""
    return sorted(AMBIENT_PRESETS.keys())


def _synth_tanpura_drone(n: int, sr: int, rng: np.random.Generator) -> np.ndarray:
    """Warm stereo Sa-Pa-Sa harmonic tanpura drone with jawari shimmer."""
    t = np.arange(n, dtype=np.float64) / float(sr)
    sa = 138.5913  # C#3 (classic Indian classical vocal pitch)
    # 4 strings: Pa (3/2 Sa), Upper Sa (2 Sa), Upper Sa (2 Sa, slight detune), Kharaja Sa (1 Sa)
    strings = [
        (sa * 1.5, 0.00, 0.24, -0.22),
        (sa * 2.0, 0.25, 0.26, +0.18),
        (sa * 2.0025, 0.50, 0.24, -0.14),
        (sa * 1.0, 0.75, 0.34, +0.10),
    ]
    cycle_s = 3.2  # 4-string pluck cycle

    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    for base_f, phase_off, amp, pan in strings:
        # Smooth cyclic pluck envelope
        cyc_pos = ((t / cycle_s) - phase_off) % 1.0
        attack = np.clip(cyc_pos / 0.04, 0.0, 1.0)
        decay = np.exp(-cyc_pos * 2.1)
        env = 0.38 + 0.62 * attack * decay

        # Jawari harmonic overtone stack with gentle slow shimmer
        sig = np.zeros(n, dtype=np.float64)
        for h in range(1, 8):
            fh = base_f * h
            if fh >= sr * 0.42:
                break
            h_amp = (1.0 / (h ** 1.28)) * (1.0 + 0.16 * np.sin(2.0 * math.pi * (0.21 * h + 0.13) * t + rng.uniform(0, 6.28)))
            phase0 = rng.uniform(0.0, 2.0 * math.pi)
            sig += h_amp * np.sin(2.0 * math.pi * fh * t + phase0)

        sig *= env * amp
        pan_l = math.sqrt(0.5 * (1.0 - pan))
        pan_r = math.sqrt(0.5 * (1.0 + pan))
        left += sig * pan_l
        right += sig * pan_r

    # Subtle sub-Sa warmth
    sub = 0.14 * np.sin(2.0 * math.pi * (sa * 0.5) * t)
    left = _one_pole_lowpass(left + sub, 2400.0, sr)
    right = _one_pole_lowpass(right + sub, 2400.0, sr)
    return np.stack([left, right], axis=1)


def _synth_temple_ambience(n: int, sr: int, rng: np.random.Generator) -> np.ndarray:
    """Distant sanctuary breeze + warm resonant temple bell (ghanta) harmonic chimes."""
    t = np.arange(n, dtype=np.float64) / float(sr)
    dur = float(n) / float(sr)

    # Warm stereo temple air / distant breeze
    noise_l = rng.standard_normal(n)
    noise_r = rng.standard_normal(n)
    breeze_l = _bandpass_smooth(noise_l, 90.0, 520.0, sr)
    breeze_r = _bandpass_smooth(noise_r, 110.0, 560.0, sr)
    swell_l = 0.55 + 0.45 * np.sin(2.0 * math.pi * 0.14 * t + 0.4)
    swell_r = 0.55 + 0.45 * np.sin(2.0 * math.pi * 0.11 * t + 2.1)
    left = breeze_l * swell_l * 0.30
    right = breeze_r * swell_r * 0.30

    # Subtle temple sanctuary stone resonance (very quiet Sa-Pa hum)
    hum = 0.05 * np.sin(2.0 * math.pi * 130.81 * t) + 0.03 * np.sin(2.0 * math.pi * 196.0 * t)
    left += hum
    right += hum

    # Distant resonant ghanta (bell) chimes with inharmonic bronze partials
    chime_interval = 3.4
    num_chimes = max(1, int(dur / chime_interval))
    bell_partials = [(1.0, 1.0, 0.9), (2.01, 0.52, 1.35), (2.76, 0.34, 1.8), (4.07, 0.18, 2.5)]
    for ci in range(num_chimes):
        t0 = (ci * chime_interval) + rng.uniform(0.25, 0.85)
        idx0 = int(t0 * sr)
        if idx0 >= n:
            continue
        bell_len = min(n - idx0, int(3.8 * sr))
        tb = np.arange(bell_len, dtype=np.float64) / float(sr)
        base_f = float(rng.choice([523.25, 587.33, 659.25, 783.99]))
        bell = np.zeros(bell_len, dtype=np.float64)
        atk = np.clip(tb / 0.008, 0.0, 1.0)
        for ratio, p_amp, dec in bell_partials:
            bell += p_amp * np.sin(2.0 * math.pi * (base_f * ratio) * tb) * np.exp(-tb * dec)
        bell *= atk * 0.14
        pan = float(rng.uniform(-0.55, 0.55))
        left[idx0 : idx0 + bell_len] += bell * math.sqrt(0.5 * (1.0 - pan))
        right[idx0 : idx0 + bell_len] += bell * math.sqrt(0.5 * (1.0 + pan))

    left = _one_pole_lowpass(left, 3600.0, sr)
    right = _one_pole_lowpass(right, 3600.0, sr)
    return np.stack([left, right], axis=1)


def _synth_forest_ashram(n: int, sr: int, rng: np.random.Generator) -> np.ndarray:
    """Soft hermitage breeze + subtle pentatonic harmonic air + gentle distant chirps."""
    t = np.arange(n, dtype=np.float64) / float(sr)
    dur = float(n) / float(sr)

    # Soft rustling leaf breeze
    wind_l = _bandpass_smooth(rng.standard_normal(n), 180.0, 1400.0, sr)
    wind_r = _bandpass_smooth(rng.standard_normal(n), 200.0, 1500.0, sr)
    sway_l = 0.45 + 0.55 * np.sin(2.0 * math.pi * 0.19 * t + 0.3)
    sway_r = 0.45 + 0.55 * np.sin(2.0 * math.pi * 0.16 * t + 1.8)
    left = wind_l * sway_l * 0.22
    right = wind_r * sway_r * 0.22

    # Warm Raga Bhupali / pentatonic flute-like air pad (Sa, Ga, Pa)
    pad_freqs = [(261.63, 0.055, -0.25), (329.63, 0.042, 0.25), (392.00, 0.045, 0.0)]
    for pf, amp, pan in pad_freqs:
        breath = 0.65 + 0.35 * np.sin(2.0 * math.pi * (0.12 + 0.03 * pan) * t + rng.uniform(0, 6.28))
        vib = 1.0 + 0.0025 * np.sin(2.0 * math.pi * 4.5 * t)
        phase = 2.0 * math.pi * np.cumsum(pf * vib) / float(sr)
        tone = (np.sin(phase) + 0.22 * np.sin(2.0 * phase)) * breath * amp
        left += tone * math.sqrt(0.5 * (1.0 - pan))
        right += tone * math.sqrt(0.5 * (1.0 + pan))

    # Occasional gentle distant forest bird-like harmonic notes
    num_chirps = max(1, int(dur / 2.6))
    for ci in range(num_chirps):
        t0 = ci * 2.6 + rng.uniform(0.4, 1.8)
        idx0 = int(t0 * sr)
        clen = min(n - idx0, int(0.18 * sr))
        if clen <= 16:
            continue
        tc = np.arange(clen, dtype=np.float64) / float(sr)
        f0 = float(rng.uniform(1850.0, 2600.0))
        f1 = f0 * float(rng.uniform(1.12, 1.28))
        inst_f = f0 + (f1 - f0) * np.sin(math.pi * tc / (clen / float(sr)))
        env = np.sin(math.pi * tc / (clen / float(sr))) ** 2
        chirp = np.sin(2.0 * math.pi * np.cumsum(inst_f) / float(sr)) * env * 0.045
        pan = float(rng.uniform(-0.7, 0.7))
        left[idx0 : idx0 + clen] += chirp * math.sqrt(0.5 * (1.0 - pan))
        right[idx0 : idx0 + clen] += chirp * math.sqrt(0.5 * (1.0 + pan))

    left = _one_pole_lowpass(left, 3800.0, sr)
    right = _one_pole_lowpass(right, 3800.0, sr)
    return np.stack([left, right], axis=1)


def _synth_war_drum_pulse(n: int, sr: int, rng: np.random.Generator) -> np.ndarray:
    """Mridangam / dundubhi rhythmic war-drum tension bed with heroic sub-drone."""
    t = np.arange(n, dtype=np.float64) / float(sr)
    dur = float(n) / float(sr)

    # Low heroic tension drone (D2 + A2)
    drone = (
        0.13 * np.sin(2.0 * math.pi * 73.42 * t)
        + 0.08 * np.sin(2.0 * math.pi * 110.0 * t)
        + 0.04 * np.sin(2.0 * math.pi * 146.83 * t)
    )
    pulse_mod = 0.75 + 0.25 * np.sin(2.0 * math.pi * 0.5 * t)
    left = drone * pulse_mod
    right = drone * pulse_mod

    # 8-beat Adi-tala / martial pulse at 120 BPM (0.25s eighth-note grid)
    step_s = 0.25
    # Pattern: (hit_type, velocity, pan)
    pattern = [
        ("dundubhi", 1.00, 0.00),
        ("rim", 0.35, -0.35),
        ("mridangam", 0.65, 0.22),
        ("rim", 0.45, 0.35),
        ("dundubhi", 0.85, -0.08),
        ("mridangam", 0.55, -0.25),
        ("dundubhi", 0.92, 0.08),
        ("rim", 0.50, 0.30),
    ]
    total_steps = int(math.ceil(dur / step_s))
    for step_idx in range(total_steps):
        htype, vel, pan = pattern[step_idx % len(pattern)]
        idx0 = int(round(step_idx * step_s * sr))
        if idx0 >= n:
            break

        if htype == "dundubhi":
            hlen = min(n - idx0, int(0.42 * sr))
            th = np.arange(hlen, dtype=np.float64) / float(sr)
            # Deep war-kettle pitch drop (115 Hz -> 52 Hz)
            f_inst = 52.0 + 63.0 * np.exp(-th * 18.0)
            phase = 2.0 * math.pi * np.cumsum(f_inst) / float(sr)
            skin = _bandpass_smooth(rng.standard_normal(hlen), 180.0, 950.0, sr) * np.exp(-th * 36.0) * 0.25
            hit = (np.sin(phase) * np.exp(-th * 7.2) + skin) * (0.48 * vel)
        elif htype == "mridangam":
            hlen = min(n - idx0, int(0.28 * sr))
            th = np.arange(hlen, dtype=np.float64) / float(sr)
            f_inst = 146.83 + 55.0 * np.exp(-th * 28.0)
            phase = 2.0 * math.pi * np.cumsum(f_inst) / float(sr)
            hit = (np.sin(phase) + 0.32 * np.sin(2.0 * phase)) * np.exp(-th * 12.5) * (0.34 * vel)
        else:  # metallic rim / manjira accent
            hlen = min(n - idx0, int(0.11 * sr))
            th = np.arange(hlen, dtype=np.float64) / float(sr)
            ring = np.sin(2.0 * math.pi * 1180.0 * th) + 0.6 * np.sin(2.0 * math.pi * 1790.0 * th)
            click = _bandpass_smooth(rng.standard_normal(hlen), 1200.0, 4200.0, sr) * 0.45
            hit = (ring * 0.35 + click) * np.exp(-th * 38.0) * (0.20 * vel)

        left[idx0 : idx0 + hlen] += hit * math.sqrt(0.5 * (1.0 - pan))
        right[idx0 : idx0 + hlen] += hit * math.sqrt(0.5 * (1.0 + pan))

    left = _one_pole_lowpass(left, 4200.0, sr)
    right = _one_pole_lowpass(right, 4200.0, sr)
    return np.stack([left, right], axis=1)


def _synth_cosmic_void(n: int, sr: int, rng: np.random.Generator) -> np.ndarray:
    """Deep Mount Kailasha cosmic sub-harmonic drone with slow celestial shimmer."""
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Deep Kailasha Om-root fundamental (65.41 Hz C2) + fifths
    sub_l = (
        0.26 * np.sin(2.0 * math.pi * 65.41 * t)
        + 0.16 * np.sin(2.0 * math.pi * 98.00 * t + 0.3)
        + 0.11 * np.sin(2.0 * math.pi * 130.81 * t + 1.1)
    )
    sub_r = (
        0.26 * np.sin(2.0 * math.pi * 65.58 * t + 0.2)
        + 0.16 * np.sin(2.0 * math.pi * 98.22 * t + 0.8)
        + 0.11 * np.sin(2.0 * math.pi * 130.65 * t + 1.9)
    )

    # Slow celestial overtone drift
    drift_l = (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.08 * t)) * np.sin(2.0 * math.pi * 261.63 * t) * 0.07
    drift_r = (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.07 * t + 1.6)) * np.sin(2.0 * math.pi * 392.00 * t) * 0.06

    # Ethereal high-altitude Kailasha wind
    air_l = _bandpass_smooth(rng.standard_normal(n), 140.0, 760.0, sr) * (0.14 + 0.08 * np.sin(2.0 * math.pi * 0.11 * t))
    air_r = _bandpass_smooth(rng.standard_normal(n), 160.0, 820.0, sr) * (0.14 + 0.08 * np.cos(2.0 * math.pi * 0.09 * t))

    left = _one_pole_lowpass(sub_l + drift_l + air_l, 2200.0, sr)
    right = _one_pole_lowpass(sub_r + drift_r + air_r, 2200.0, sr)
    return np.stack([left, right], axis=1)


_AMBIENT_SYNTHS = {
    "tanpura_drone": _synth_tanpura_drone,
    "temple_ambience": _synth_temple_ambience,
    "forest_ashram": _synth_forest_ashram,
    "war_drum_pulse": _synth_war_drum_pulse,
    "cosmic_void": _synth_cosmic_void,
}


def generate_ambient_bed(
    preset: str,
    duration_s: float,
    out_wav: str,
    sr: int = DEFAULT_ANALYSIS_SR,
    seed: int = 42,
    *,
    stereo: bool = True,
    gain: float = 0.85,
) -> str:
    """Synthesize a clean, warm, copyright-free, seamlessly loopable Indian BGM / ambient bed.

    Supported presets:
      ``"tanpura_drone"``, ``"temple_ambience"``, ``"forest_ashram"``,
      ``"war_drum_pulse"``, ``"cosmic_void"``.
    """
    key = str(preset).strip().lower()
    if key not in _AMBIENT_SYNTHS:
        valid = ", ".join(sorted(_AMBIENT_SYNTHS.keys()))
        raise ValueError(f"Unknown ambient preset '{preset}'. Valid presets: {valid}")

    dur = _validate_positive_float(duration_s, "duration_s")
    sr_i = _validate_positive_int(sr, "sr")
    gain_f = max(0.0, min(2.0, _validate_positive_float(gain, "gain") if gain != 0 else 0.0))

    target_n = max(1, int(round(dur * sr_i)))
    xfade_n = min(target_n // 3, int(round(min(0.6, dur * 0.15) * sr_i)))
    gen_n = target_n + xfade_n

    rng = np.random.default_rng(int(seed))
    raw_stereo = _AMBIENT_SYNTHS[key](gen_n, sr_i, rng)
    looped = _apply_loop_crossfade(raw_stereo, target_n, xfade_n)

    # Normalize gently to warm broadcast headroom and apply soft tanh limiter
    peak = float(np.max(np.abs(looped))) if looped.size else 0.0
    if peak > 1e-9:
        looped = looped * (0.78 * gain_f / peak)
    looped = 0.94 * np.tanh(looped)

    if not stereo:
        out_arr = np.mean(looped, axis=1)
    else:
        out_arr = looped

    return _write_pcm16_wav(out_arr, out_wav, sr_i)


# ---------------------------------------------------------------------------
# 3. Stereo Broadcast Mastering with True Sidechain Ducking & -14 LUFS Loudnorm
# ---------------------------------------------------------------------------

def _parse_loudnorm_json(stderr_text: str) -> Optional[Dict[str, float]]:
    """Extract FFmpeg loudnorm JSON metrics from stderr output."""
    matches = list(re.finditer(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr_text, flags=re.DOTALL))
    if not matches:
        return None
    raw_json = matches[-1].group(0)
    try:
        parsed = json.loads(raw_json)
    except json.JSONDecodeError:
        return None

    out: Dict[str, float] = {}
    for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset"):
        v = parsed.get(k)
        if v is None:
            continue
        try:
            fv = float(v)
            if math.isfinite(fv):
                out[k] = fv
        except (TypeError, ValueError):
            continue
    return out if "input_i" in out else None


def measure_loudness(
    audio_path: str,
    *,
    target_lufs: float = -14.0,
    true_peak_db: float = -1.5,
    lra: float = 11.0,
) -> Dict[str, Optional[float]]:
    """Measure EBU R128 integrated loudness (LUFS) and true peak (dBTP) via FFmpeg loudnorm."""
    ffmpeg = _require_tool("ffmpeg")
    path = os.path.abspath(str(audio_path))
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Audio file not found: {path}")

    af = f"loudnorm=I={float(target_lufs):.2f}:TP={float(true_peak_db):.2f}:LRA={float(lra):.2f}:print_format=json"
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-i", path,
        "-af", af,
        "-f", "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    stats = _parse_loudnorm_json(proc.stderr or "")
    if not stats:
        return {"integrated_lufs": None, "true_peak_db": None, "lra": None, "thresh": None, "target_offset": None}
    return {
        "integrated_lufs": stats.get("input_i"),
        "true_peak_db": stats.get("input_tp"),
        "lra": stats.get("input_lra"),
        "thresh": stats.get("input_thresh"),
        "target_offset": stats.get("target_offset"),
    }


def measure_loudness_ebur128(
    audio_path: str | Path,
    allow_silent: bool = False,
) -> Dict[str, Any]:
    """Measure EBU R128 loudness metrics via FFmpeg loudnorm JSON output for QA verification.

    Returns ``{"input_i": float, "input_tp": float, "input_lra": float, "input_thresh": float}``.
    When ``allow_silent=True`` and FFmpeg loudnorm returns ``-inf`` / non-finite stats
    (e.g. silent shot or ``< 0.4s`` clip), returns
    ``{"input_i": None, "input_tp": None, "input_lra": None, "input_thresh": None, "silent": True}``
    instead of raising ``RuntimeError``.
    """
    ffmpeg = _require_tool("ffmpeg")
    path = os.path.abspath(str(audio_path))
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Audio file not found: {path}")

    cmd = [
        ffmpeg,
        "-hide_banner",
        "-i", path,
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
        "-f", "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    stats = _parse_loudnorm_json(proc.stderr or "")
    required_keys = ("input_i", "input_tp", "input_lra", "input_thresh")
    if not stats or any(k not in stats for k in required_keys):
        if allow_silent and proc.returncode == 0:
            return {
                "input_i": None,
                "input_tp": None,
                "input_lra": None,
                "input_thresh": None,
                "silent": True,
            }
        raise RuntimeError(
            f"Failed to measure EBU R128 loudness for {path}: {(proc.stderr or '').strip()}"
        )
    return {k: float(stats[k]) for k in required_keys}


def _wav_is_non_silent(wav_path: str, rms_floor: float = 1e-6) -> bool:
    """Return True when a local PCM WAV file contains non-silent audio energy."""
    try:
        with wave.open(wav_path, "rb") as wf:
            sampwidth = wf.getsampwidth()
            raw = wf.readframes(wf.getnframes())
        if not raw or sampwidth != 2:
            return bool(raw)
        samples = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
        if samples.size == 0:
            return False
        return float(np.sqrt(np.mean(samples * samples))) > rms_floor
    except Exception:
        return True


def _codec_args_for_output(out_path: str) -> Tuple[List[str], str]:
    ext = os.path.splitext(out_path)[1].lower().lstrip(".")
    if ext == "mp3":
        return ["-c:a", "libmp3lame", "-b:a", "192k"], "mp3"
    if ext in ("m4a", "aac"):
        return ["-c:a", "aac", "-b:a", "192k"], ext
    if ext == "ogg":
        return ["-c:a", "libvorbis", "-q:a", "6"], "ogg"
    if ext == "flac":
        return ["-c:a", "flac"], "flac"
    return ["-c:a", "pcm_s16le"], (ext or "wav")


def _compute_sidechain_params(duck_db: float) -> Tuple[float, float]:
    """Map desired ducking depth in dB (e.g. -12.0) to FFmpeg sidechaincompress (threshold, ratio).

    At the default ``duck_db=-12.0``, yields ``threshold=0.025`` and ``ratio=6.0`` for
    smooth 9-12 dB speech ducking without inter-word pumping.
    """
    abs_duck = min(24.0, max(0.0, abs(float(duck_db))))
    if abs_duck < 0.5:
        return 0.5, 1.0
    if abs(abs_duck - 12.0) < 1e-6:
        return 0.025, 6.0
    base_thresh_db = 20.0 * math.log10(0.025)
    thresh_db = max(-42.0, min(-18.0, base_thresh_db - (abs_duck - 12.0) * 0.5))
    threshold = max(0.001, min(0.5, 10.0 ** (thresh_db / 20.0)))
    ratio = max(1.5, min(20.0, 1.0 + (abs_duck / 12.0) * 5.0))
    return threshold, ratio


def master_episode_audio(
    out_path: str,
    narration_path: Optional[str] = None,
    bgm_path: Optional[str] = None,
    ambient_preset: Optional[str] = None,
    sfx_cues: Optional[Sequence[Dict[str, Any]]] = None,
    total_duration_s: Optional[float] = None,
    duck_db: float = -12.0,
    target_lufs: float = -14.0,
    *,
    sr: int = DEFAULT_MASTER_SR,
    narration_gain: float = 1.0,
    bgm_gain: float = 0.30,
    sfx_gain: float = 0.70,
    true_peak_db: float = -1.5,
    lra: float = 11.0,
    seed: int = 42,
    delivery_profile: Optional[str] = None,
    strict_two_pass: bool = False,
) -> Dict[str, Any]:
    """Master stereo broadcast episode audio with true FFmpeg sidechain ducking and -14 LUFS loudnorm.

    Combines:
      - ``narration_path``: optional narration track (.mp3, .wav, .m4a, .ogg, etc.)
      - ``bgm_path``: optional external music bed (looped seamlessly if shorter than episode)
      - ``ambient_preset``: optional procedural Indian bed via ``generate_ambient_bed``
      - ``sfx_cues``: optional timestamped SFX cue list rendered via ``sfx_mixer``

    When narration and BGM/ambient bed are both present, applies real FFmpeg
    ``sidechaincompress`` so the BGM ducks cleanly under speech and swells in pauses,
    followed by two-pass EBU R128 ``loudnorm`` targeting ``target_lufs`` (default ``-14.0 LUFS``).
    """
    if delivery_profile is not None:
        if delivery_profile not in DELIVERY_PROFILES:
            raise ValueError(
                f"Unknown delivery_profile {delivery_profile!r}; "
                f"expected one of {sorted(DELIVERY_PROFILES)}"
            )
        profile_cfg = DELIVERY_PROFILES[delivery_profile]
        target_lufs = profile_cfg["target_lufs"]
        true_peak_db = profile_cfg["true_peak_db"]
        lra = profile_cfg["lra"]

    sr_i = _validate_positive_int(sr, "sr")
    target_lufs = _validate_finite_float(target_lufs, "target_lufs")
    true_peak_db = _validate_finite_float(true_peak_db, "true_peak_db")
    duck_db = _validate_finite_float(duck_db, "duck_db")
    narration_gain = _validate_finite_float(narration_gain, "narration_gain")
    bgm_gain = _validate_finite_float(bgm_gain, "bgm_gain")
    sfx_gain = _validate_finite_float(sfx_gain, "sfx_gain")
    for _g_name, _g_val in (
        ("narration_gain", narration_gain),
        ("bgm_gain", bgm_gain),
        ("sfx_gain", sfx_gain),
    ):
        if _g_val < 0.0:
            raise ValueError(f"{_g_name} must be >= 0.0, got {_g_val}")
    lra = _validate_positive_float(lra, "lra")
    ffmpeg = _require_tool("ffmpeg")
    out_abs = os.path.abspath(str(out_path))
    parent_dir = os.path.dirname(out_abs)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    narr_abs = os.path.abspath(str(narration_path)) if narration_path else None
    if narr_abs and not os.path.isfile(narr_abs):
        raise FileNotFoundError(f"Narration audio not found: {narr_abs}")

    bgm_abs = os.path.abspath(str(bgm_path)) if bgm_path else None
    if bgm_abs and not os.path.isfile(bgm_abs):
        raise FileNotFoundError(f"BGM audio not found: {bgm_abs}")

    # Determine target episode duration
    if total_duration_s is not None:
        dur_s = _validate_positive_float(total_duration_s, "total_duration_s")
    else:
        inferred: List[float] = []
        if narr_abs:
            inferred.append(probe_audio_duration(narr_abs))
        if bgm_abs:
            inferred.append(probe_audio_duration(bgm_abs))
        if sfx_cues:
            max_cue_t = 0.0
            for cue in sfx_cues:
                if isinstance(cue, dict):
                    ct = cue.get("time", cue.get("start_s", 0.0))
                    try:
                        max_cue_t = max(max_cue_t, float(ct))
                    except (TypeError, ValueError):
                        pass
            inferred.append(max_cue_t + 1.5)
        dur_s = max(inferred) if inferred else 5.0

    fade_out_d = min(0.45, max(0.05, dur_s * 0.10))
    fade_out_st = max(0.0, dur_s - fade_out_d)
    fade_in_d = min(0.15, dur_s * 0.05)

    sfx_count = 0
    sidechain_applied = False
    has_ambient = bool(ambient_preset)

    with tempfile.TemporaryDirectory(prefix="audio_master_", dir="/tmp") as tmpdir:
        ambient_wav: Optional[str] = None
        if ambient_preset:
            ambient_wav = os.path.join(tmpdir, "ambient_bed.wav")
            generate_ambient_bed(
                ambient_preset,
                duration_s=min(dur_s, 32.0),
                out_wav=ambient_wav,
                sr=sr_i,
                seed=seed,
                stereo=True,
            )

        sfx_wav: Optional[str] = None
        if sfx_cues:
            candidate_cues = [c for c in sfx_cues if isinstance(c, dict) and c.get("sfx")]
            if candidate_cues:
                import sfx_mixer  # lazy import from kit directory

                valid_cues: List[Dict[str, Any]] = []
                for cue in candidate_cues:
                    sfx_name = str(cue.get("sfx", "")).strip()
                    if sfx_name in sfx_mixer.SFX_LIBRARY:
                        valid_cues.append(cue)
                    else:
                        warnings.warn(
                            f"Unknown SFX cue {sfx_name!r} not found in sfx_mixer.SFX_LIBRARY; skipping.",
                            UserWarning,
                            stacklevel=2,
                        )
                if valid_cues:
                    sfx_wav = os.path.join(tmpdir, "sfx_stem.wav")
                    sfx_mixer.mix_episode_audio(
                        out_wav=sfx_wav,
                        total_duration_s=dur_s,
                        sfx_cues=valid_cues,
                        sfx_gain=float(sfx_gain),
                        sr=min(sr_i, DEFAULT_MASTER_SR),
                    )
                    sfx_count = len(valid_cues)

        # Build FFmpeg inputs and filter_complex graph
        input_args: List[str] = []
        filter_parts: List[str] = []
        idx = 0

        narr_idx: Optional[int] = None
        if narr_abs:
            input_args.extend(["-i", narr_abs])
            narr_idx = idx
            idx += 1

        bgm_indices: List[Tuple[int, float]] = []
        if bgm_abs:
            input_args.extend(["-stream_loop", "-1", "-i", bgm_abs])
            bgm_indices.append((idx, float(bgm_gain)))
            idx += 1
        if ambient_wav:
            input_args.extend(["-stream_loop", "-1", "-i", ambient_wav])
            # If both external BGM and ambient preset are provided, layer ambient gently underneath
            amb_g = float(bgm_gain) * (0.55 if bgm_abs else 1.0)
            bgm_indices.append((idx, amb_g))
            idx += 1

        sfx_idx: Optional[int] = None
        if sfx_wav:
            input_args.extend(["-i", sfx_wav])
            sfx_idx = idx
            idx += 1

        # If no audio stems at all, synthesize stereo silence
        if idx == 0:
            input_args.extend(["-f", "lavfi", "-i", f"anullsrc=r={sr_i}:cl=stereo"])
            filter_parts.append(f"[0:a]atrim=0:{dur_s:.6f},asetpts=PTS-STARTPTS[premaster]")
        else:
            mix_labels: List[str] = []

            # Prepare narration stem (stereo, padded with silence to dur_s so sidechain stays valid)
            narr_sc_label: Optional[str] = None
            needs_sidechain = bool(bgm_indices) and math.isfinite(float(duck_db)) and abs(float(duck_db)) >= 0.5
            if narr_idx is not None:
                narr_chain = (
                    f"[{narr_idx}:a]aresample={sr_i},"
                    f"aformat=sample_fmts=fltp:channel_layouts=stereo,"
                    f"apad=whole_dur={dur_s:.6f},atrim=0:{dur_s:.6f},asetpts=PTS-STARTPTS,"
                    f"volume={float(narration_gain):.4f},"
                    f"highpass=f=85"
                )
                if needs_sidechain:
                    filter_parts.append(f"{narr_chain},asplit=2[narr_mix][narr_sc]")
                    narr_sc_label = "[narr_sc]"
                else:
                    filter_parts.append(f"{narr_chain}[narr_mix]")
                mix_labels.append("[narr_mix]")

            # Prepare BGM / ambient bed stem
            if bgm_indices:
                bed_labels: List[str] = []
                for b_i, (inp_i, b_gain) in enumerate(bgm_indices):
                    lbl = f"[bed_{b_i}]"
                    filter_parts.append(
                        f"[{inp_i}:a]aresample={sr_i},"
                        f"aformat=sample_fmts=fltp:channel_layouts=stereo,"
                        f"atrim=0:{dur_s:.6f},asetpts=PTS-STARTPTS,"
                        f"afade=t=in:st=0:d={fade_in_d:.4f},"
                        f"afade=t=out:st={fade_out_st:.4f}:d={fade_out_d:.4f},"
                        f"volume={b_gain:.4f}{lbl}"
                    )
                    bed_labels.append(lbl)

                if len(bed_labels) == 1:
                    bgm_pre_label = bed_labels[0]
                else:
                    bgm_pre_label = "[bgm_combined]"
                    filter_parts.append(
                        f"{''.join(bed_labels)}amix=inputs={len(bed_labels)}:"
                        f"duration=longest:dropout_transition=0:normalize=0{bgm_pre_label}"
                    )

                # Apply true FFmpeg sidechaincompress ducking when narration is present
                if narr_sc_label is not None and needs_sidechain:
                    sc_thresh, sc_ratio = _compute_sidechain_params(duck_db)
                    filter_parts.append(
                        f"{bgm_pre_label}{narr_sc_label}"
                        f"sidechaincompress=threshold={sc_thresh:.6g}:ratio={sc_ratio:.6g}:"
                        f"attack=18:release=320:knee=4:makeup=1:detection=rms[bgm_ducked]"
                    )
                    mix_labels.append("[bgm_ducked]")
                    sidechain_applied = True
                else:
                    mix_labels.append(bgm_pre_label)

            # Prepare SFX stem with gentle true-peak pre-tamer
            if sfx_idx is not None:
                filter_parts.append(
                    f"[{sfx_idx}:a]aresample={sr_i},"
                    f"aformat=sample_fmts=fltp:channel_layouts=stereo,"
                    f"apad=whole_dur={dur_s:.6f},atrim=0:{dur_s:.6f},asetpts=PTS-STARTPTS,"
                    f"alimiter=limit=0.89:attack=2:release=40:level=false[sfx_st]"
                )
                mix_labels.append("[sfx_st]")

            # Combine active stems cleanly (normalize=0 preserves relative stem balance)
            if len(mix_labels) == 1:
                filter_parts.append(f"{mix_labels[0]}acopy[premaster]")
            else:
                filter_parts.append(
                    f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:"
                    f"duration=longest:dropout_transition=0:normalize=0,"
                    f"alimiter=limit=0.89:attack=2:release=40:level=false,"
                    f"atrim=0:{dur_s:.6f},asetpts=PTS-STARTPTS[premaster]"
                )

        # Stage 1: Render premaster stereo WAV in /tmp
        premaster_wav = os.path.join(tmpdir, "premaster.wav")
        filter_graph = ";".join(filter_parts)
        cmd_pre = [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel", "error",
            *input_args,
            "-filter_complex", filter_graph,
            "-map", "[premaster]",
            "-ac", "2",
            "-ar", str(sr_i),
            "-c:a", "pcm_s16le",
            premaster_wav,
        ]
        proc_pre = subprocess.run(cmd_pre, capture_output=True, text=True, check=False)
        if proc_pre.returncode != 0 or not os.path.isfile(premaster_wav):
            raise RuntimeError(f"FFmpeg premaster mix failed: {proc_pre.stderr.strip()}")

        # Stage 2: Two-pass EBU R128 loudnorm mastering targeting target_lufs (-14.0 LUFS)
        pre_stats = measure_loudness(
            premaster_wav,
            target_lufs=target_lufs,
            true_peak_db=true_peak_db,
            lra=lra,
        )
        codec_args, fmt_name = _codec_args_for_output(out_abs)

        in_i = pre_stats.get("integrated_lufs")
        in_tp = pre_stats.get("true_peak_db")
        in_lra = pre_stats.get("lra")
        in_thr = pre_stats.get("thresh")
        in_off = pre_stats.get("target_offset")

        two_pass_ok = (
            in_i is not None
            and in_tp is not None
            and in_lra is not None
            and in_thr is not None
            and in_off is not None
            and in_i > -60.0
        )
        # Gentle true-peak pre-tamer for high-crest mixes (e.g. voice + BGM + thunder SFX):
        # if linear gain to target_lufs would push true peak past true_peak_db, FFmpeg
        # loudnorm reverts to dynamic mode and can undershoot LUFS. Shave only extreme
        # transient spikes with alimiter before re-measuring for true linear Pass 2.
        master_src_wav = premaster_wav
        if two_pass_ok and (in_tp + (float(target_lufs) - in_i) > float(true_peak_db)):
            gain_stage_db = (float(target_lufs) - in_i) + 1.5
            lim_lin = min(0.89, 10.0 ** ((float(true_peak_db) - 0.35) / 20.0))
            lim_lin = max(0.0625, min(1.0, lim_lin))
            tamed_wav = os.path.join(tmpdir, "premaster_tamed.wav")
            cmd_tame = [
                ffmpeg,
                "-y",
                "-hide_banner",
                "-loglevel", "error",
                "-i", premaster_wav,
                "-af", f"aresample=192000,volume={gain_stage_db:.2f}dB,alimiter=limit={lim_lin:.4f}:attack=2:release=40:level=false,aresample={sr_i}",
                "-ac", "2",
                "-ar", str(sr_i),
                "-c:a", "pcm_s16le",
                tamed_wav,
            ]
            proc_tame = subprocess.run(cmd_tame, capture_output=True, text=True, check=False)
            if proc_tame.returncode == 0 and os.path.isfile(tamed_wav):
                tamed_stats = measure_loudness(
                    tamed_wav,
                    target_lufs=target_lufs,
                    true_peak_db=true_peak_db,
                    lra=lra,
                )
                t_i = tamed_stats.get("integrated_lufs")
                t_tp = tamed_stats.get("true_peak_db")
                t_lra = tamed_stats.get("lra")
                t_thr = tamed_stats.get("thresh")
                t_off = tamed_stats.get("target_offset")
                if (
                    t_i is not None
                    and t_tp is not None
                    and t_lra is not None
                    and t_thr is not None
                    and t_off is not None
                    and t_i > -60.0
                ):
                    master_src_wav = tamed_wav
                    in_i, in_tp, in_lra, in_thr, in_off = t_i, t_tp, t_lra, t_thr, t_off

        if two_pass_ok:
            ln_filter = (
                f"loudnorm=I={float(target_lufs):.2f}:TP={float(true_peak_db):.2f}:LRA={float(lra):.2f}:"
                f"measured_I={in_i:.2f}:measured_TP={in_tp:.2f}:measured_LRA={in_lra:.2f}:"
                f"measured_thresh={in_thr:.2f}:offset={in_off:.2f}:linear=true:print_format=summary"
            )
        else:
            is_non_silent = idx > 0 and _wav_is_non_silent(premaster_wav)
            if is_non_silent:
                msg = (
                    "Two-pass EBU R128 loudnorm Pass 1 JSON stats missing or invalid on non-silent audio"
                    f" (measured_I={in_i!r}); falling back to single-pass loudnorm."
                )
                if strict_two_pass:
                    raise RuntimeError(msg)
                warnings.warn(msg, RuntimeWarning, stacklevel=2)
            ln_filter = (
                f"loudnorm=I={float(target_lufs):.2f}:TP={float(true_peak_db):.2f}:LRA={float(lra):.2f}"
            )

        cmd_master = [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel", "error",
            "-i", master_src_wav,
            "-af", f"{ln_filter},aresample={sr_i}",
            "-ac", "2",
            "-ar", str(sr_i),
            *codec_args,
            out_abs,
        ]
        proc_m = subprocess.run(cmd_master, capture_output=True, text=True, check=False)
        if proc_m.returncode != 0 or not os.path.isfile(out_abs):
            raise RuntimeError(f"FFmpeg loudnorm mastering failed: {proc_m.stderr.strip()}")

    # Verify final mastered output duration and loudness
    out_dur = probe_audio_duration(out_abs)
    post_stats = measure_loudness(
        out_abs,
        target_lufs=target_lufs,
        true_peak_db=true_peak_db,
        lra=lra,
    )

    return {
        "out_path": out_abs,
        "format": fmt_name,
        "duration_s": round(out_dur, 4),
        "sample_rate": sr_i,
        "channels": 2,
        "delivery_profile": delivery_profile,
        "two_pass_loudnorm": two_pass_ok,
        "target_lufs": float(target_lufs),
        "measured_lufs": post_stats.get("integrated_lufs"),
        "measured_true_peak_db": post_stats.get("true_peak_db"),
        "duck_db": float(duck_db),
        "sidechain_applied": sidechain_applied,
        "ambient_preset": ambient_preset,
        "sfx_count": sfx_count,
        "stems": {
            "narration": bool(narr_abs),
            "bgm": bool(bgm_abs),
            "ambient": has_ambient,
            "sfx": sfx_count > 0,
        },
    }
