"""Procedural copyright-free Indian mythology & anime SFX synthesis and audio mixer.

Zero-external-dependency studio audio module for the Indian Mythology 2D Animation Kit
(v24.0.0 Celestial Combat & Emotion Studio). Uses only Python's standard library
(`math`, `random`, `struct`, `wave`) to provide:

1. ``SFX_LIBRARY``: 20 deterministic, warm studio-EQ procedural SFX presets covering
   storybook transitions, Indian temple/Vedic sacred acoustics, elemental astras,
   epic chariot warfare, expressive anime/crayon comic emotes, magical weapon
   summon/dismiss shimmers, bare-hand Malla-Yuddha fist-fight & kick impacts,
   weapon shatter cracks, falling prop clatters, multiplying arrow swarms, and
   clean anime recoil thumps.
2. ``extract_auto_sfx_cues``: Automatic timeline cue extraction from ``EpisodeDirector``
   ``ShotSpec`` sequences (inspecting transitions, scene presets, shot FX,
   ``shot.arrow_volley``, actor FX, ``actor.weapon_state``, ``actor.fist_move``,
   ``actor.kick_move``, ``actor.weapon_break``, ``actor.falling_props``,
   ``actor.hit_reaction``, ``actor.defeat_anim``, and ``actor.arm_control``).
3. ``mix_episode_audio``: Multi-track mono WAV mixer combining narration, looped/trimmed
   BGM, and timestamped SFX cues through a gentle ``math.tanh`` soft-limiter.
"""

from __future__ import annotations

import inspect
import math
import os
import random
import struct
import wave
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

__all__ = [
    "KIT_VERSION",
    "DEFAULT_SAMPLE_RATE",
    "SFX_LIBRARY",
    "list_sfx",
    "register_sfx",
    "synthesize_sfx",
    "save_sfx_wav",
    "extract_auto_sfx_cues",
    "mix_episode_audio",
]

KIT_VERSION = "24.0.0"
DEFAULT_SAMPLE_RATE = 24000
_TWO_PI = 2.0 * math.pi


# ---------------------------------------------------------------------------
# Internal DSP utilities (pure Python stdlib, deterministic, zero-clipping)
# ---------------------------------------------------------------------------

def _clamp(val: float, lo: float = -1.0, hi: float = 1.0) -> float:
    if not math.isfinite(val):
        return 0.0
    if val < lo:
        return lo
    if val > hi:
        return hi
    return val


def _apply_edge_fades(samples: List[float], sr: int, fade_in_ms: float = 4.0, fade_out_ms: float = 12.0) -> List[float]:
    n = len(samples)
    if n == 0:
        return samples
    fi = min(n // 2, max(1, int(sr * fade_in_ms / 1000.0)))
    fo = min(n // 2, max(1, int(sr * fade_out_ms / 1000.0)))
    for i in range(fi):
        w = 0.5 - 0.5 * math.cos(math.pi * i / fi)
        samples[i] *= w
    for i in range(fo):
        w = 0.5 - 0.5 * math.cos(math.pi * i / fo)
        samples[n - 1 - i] *= w
    return samples


def _normalize_warm(samples: List[float], target_peak: float = 0.92, drive: float = 1.05) -> List[float]:
    if not samples:
        return samples
    peak = 0.0
    for x in samples:
        if math.isfinite(x):
            ax = abs(x)
            if ax > peak:
                peak = ax
    if peak < 1e-9:
        return [0.0] * len(samples)
    scale = (target_peak * drive) / peak
    norm_tanh = math.tanh(drive)
    inv_norm = target_peak / norm_tanh if norm_tanh > 1e-9 else target_peak
    out: List[float] = [0.0] * len(samples)
    for i, x in enumerate(samples):
        if not math.isfinite(x):
            out[i] = 0.0
        else:
            out[i] = _clamp(math.tanh(x * scale) * inv_norm)
    return out


def _lowpass_1p(samples: List[float], cutoff_hz: float, sr: int) -> List[float]:
    if not samples:
        return []
    rc = 1.0 / (_TWO_PI * max(10.0, cutoff_hz))
    dt = 1.0 / sr
    alpha = dt / (rc + dt)
    out = [0.0] * len(samples)
    y = 0.0
    for i, x in enumerate(samples):
        y += alpha * (x - y)
        out[i] = y
    return out


def _highpass_1p(samples: List[float], cutoff_hz: float, sr: int) -> List[float]:
    if not samples:
        return []
    rc = 1.0 / (_TWO_PI * max(10.0, cutoff_hz))
    dt = 1.0 / sr
    alpha = rc / (rc + dt)
    out = [0.0] * len(samples)
    y = 0.0
    prev_x = 0.0
    for i, x in enumerate(samples):
        y = alpha * (y + x - prev_x)
        prev_x = x
        out[i] = y
    return out


def _svf_bandpass_sweep(
    noise: List[float],
    sr: int,
    freq_fn: Callable[[float], float],
    q: float = 2.2,
) -> List[float]:
    """Chamberlin state-variable resonant bandpass filter with time-varying cutoff."""
    n = len(noise)
    if n == 0:
        return []
    out = [0.0] * n
    low = 0.0
    band = 0.0
    damp = 1.0 / max(0.5, q)
    max_f = min(sr * 0.38, 9000.0)
    inv_n = 1.0 / max(1, n - 1)
    for i, x in enumerate(noise):
        u = i * inv_n
        fc = max(40.0, min(max_f, freq_fn(u)))
        f = 2.0 * math.sin(math.pi * fc / sr)
        low += f * band
        high = x - low - damp * band
        band += f * high
        if not math.isfinite(band):
            low = 0.0
            band = 0.0
        out[i] = band
    return out


def _white_noise(n: int, seed: int) -> List[float]:
    rng = random.Random(seed)
    return [rng.uniform(-1.0, 1.0) for _ in range(n)]


# ---------------------------------------------------------------------------
# 20 Procedural SFX Synthesizers
# ---------------------------------------------------------------------------

def _synth_page_turn_rustle(duration_s: float = 0.55, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 101) -> List[float]:
    """Warm filtered noise sweep + paper deckle flutter for page_turn_curl & crayon_paper_tear."""
    n = max(1, int(round(duration_s * sr)))
    raw = _white_noise(n, seed)
    # Softly warm the raw noise before sweeping
    warm = _lowpass_1p(raw, 4800.0, sr)
    swept = _svf_bandpass_sweep(
        warm,
        sr,
        lambda u: 850.0 + 2100.0 * math.sin(math.pi * min(1.0, u * 1.15)) ** 1.4,
        q=1.8,
    )
    crisp = _highpass_1p(_lowpass_1p(_white_noise(n, seed + 17), 5500.0, sr), 2200.0, sr)

    out = [0.0] * n
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr
        # Two-lobe paper turn contour: initial lift + main turn arch + soft settle
        lift = math.exp(-((u - 0.14) / 0.11) ** 2) * 0.45
        arch = math.exp(-((u - 0.50) / 0.24) ** 2) * 1.0
        settle = math.exp(-((u - 0.84) / 0.12) ** 2) * 0.30
        env = lift + arch + settle
        # Subtle deckle paper flutter modulation
        flutter = 0.82 + 0.18 * math.sin(_TWO_PI * (31.0 * t + 0.4 * math.sin(_TWO_PI * 7.0 * t)))
        out[i] = (swept[i] * 0.85 + crisp[i] * 0.22) * env * flutter

    _apply_edge_fades(out, sr, 6.0, 20.0)
    return _normalize_warm(out, target_peak=0.86)


def _synth_scroll_unroll(duration_s: float = 0.65, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 102) -> List[float]:
    """Gentle wooden roller rumble + crisp parchment unroll sweep."""
    n = max(1, int(round(duration_s * sr)))
    roller_noise = _lowpass_1p(_white_noise(n, seed), 260.0, sr)
    parchment_raw = _white_noise(n, seed + 23)
    parchment = _svf_bandpass_sweep(
        parchment_raw,
        sr,
        lambda u: 1100.0 + 2050.0 * (u ** 0.75) * (1.0 - 0.28 * u),
        q=2.0,
    )

    out = [0.0] * n
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr
        # Smooth wooden roller rotation wobble
        roller_env = math.sin(math.pi * u) ** 0.7
        wood_tone = (
            0.22 * math.sin(_TWO_PI * 148.0 * t)
            + 0.14 * math.sin(_TWO_PI * 276.0 * t + 0.5)
        ) * (0.65 + 0.35 * math.sin(_TWO_PI * 10.5 * t))
        roller = (roller_noise[i] * 1.55 + wood_tone * 0.35) * roller_env

        # Crisp parchment unfurl swells smoothly and finishes with a gentle stop
        parch_env = (min(1.0, u / 0.18)) * math.exp(-max(0.0, u - 0.68) * 6.5)
        parch_flutter = 0.86 + 0.14 * math.sin(_TWO_PI * 24.0 * t)
        out[i] = roller * 0.55 + parchment[i] * parch_env * parch_flutter * 0.78

    _apply_edge_fades(out, sr, 8.0, 24.0)
    return _normalize_warm(out, target_peak=0.88)


def _synth_blade_slash_whoosh(duration_s: float = 0.45, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 103) -> List[float]:
    """Swift air-slice sweep + resonant bronze/steel harmonic shimmer."""
    n = max(1, int(round(duration_s * sr)))
    air = _svf_bandpass_sweep(
        _white_noise(n, seed),
        sr,
        lambda u: 550.0 + 3400.0 * math.exp(-((u - 0.26) / 0.20) ** 2),
        q=2.4,
    )

    # Resonant steel/bronze shimmer partials with subtle Doppler drop
    partials = [(1780.0, 0.36, 9.0), (2690.0, 0.28, 12.0), (3940.0, 0.20, 15.0), (5280.0, 0.12, 18.0)]
    phases = [0.0] * len(partials)
    out = [0.0] * n
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr
        whoosh_env = (min(1.0, u / 0.12) ** 1.3) * math.exp(-max(0.0, u - 0.18) * 5.2)
        doppler = 1.08 - 0.18 * u
        shimmer = 0.0
        for p_idx, (f_hz, amp, decay) in enumerate(partials):
            phases[p_idx] += _TWO_PI * (f_hz * doppler) / sr
            shimmer += amp * math.sin(phases[p_idx]) * math.exp(-t * decay)
        shimmer *= min(1.0, t / 0.015)
        out[i] = air[i] * whoosh_env * 1.15 + shimmer * 0.42

    _apply_edge_fades(out, sr, 3.0, 18.0)
    return _normalize_warm(out, target_peak=0.92)


def _synth_impact_thunder_thump(duration_s: float = 0.75, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 104) -> List[float]:
    """Deep dundubhi war-drum sub-punch + warm thunder crackle."""
    n = max(1, int(round(duration_s * sr)))
    thunder_base = _lowpass_1p(_white_noise(n, seed), 420.0, sr)
    crackle_base = _highpass_1p(_lowpass_1p(_white_noise(n, seed + 31), 2400.0, sr), 650.0, sr)

    out = [0.0] * n
    phase = 0.0
    phase2 = 0.0
    for i in range(n):
        t = i / sr
        # Dundubhi pitch sweep: punchy drop 165 Hz -> 46 Hz
        f_sub = 46.0 + 119.0 * math.exp(-t * 22.0)
        phase += _TWO_PI * f_sub / sr
        phase2 += _TWO_PI * (f_sub * 1.98) / sr
        drum_env = min(1.0, t / 0.004) * math.exp(-t * 5.2)
        drum = (math.sin(phase) * 0.90 + math.sin(phase2) * 0.25) * drum_env

        # Crisp leather-skin strike transient
        snap_env = math.exp(-t * 65.0)
        snap = crackle_base[i] * snap_env * 0.75

        # Rolling warm thunder tail
        th_env = min(1.0, t / 0.03) * math.exp(-t * 2.9)
        roll_mod = 0.72 + 0.28 * math.sin(_TWO_PI * 6.5 * t)
        thunder = (thunder_base[i] * 1.35 + crackle_base[i] * 0.22 * roll_mod) * th_env

        out[i] = drum * 0.95 + snap + thunder * 0.58

    _apply_edge_fades(out, sr, 2.0, 28.0)
    return _normalize_warm(out, target_peak=0.94, drive=1.18)


def _synth_temple_bell_ghanta(duration_s: float = 1.40, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 105) -> List[float]:
    """Authentic bronze Indian temple bell (ghanta) with inharmonic partials (1.0, 2.0, 2.76, 4.07, 5.4)."""
    n = max(1, int(round(duration_s * sr)))
    f0 = 432.0
    # Requested bronze inharmonic partial ratios with realistic amplitudes and warm decay rates
    partials = [
        (1.00, 1.00, 1.55, 1.15),  # fundamental + slight cast-bronze warble beat
        (2.00, 0.56, 2.25, 1.80),
        (2.76, 0.36, 3.30, 0.0),
        (4.07, 0.22, 4.90, 0.0),
        (5.40, 0.14, 6.80, 0.0),
    ]
    strike_noise = _highpass_1p(_lowpass_1p(_white_noise(n, seed), 4200.0, sr), 1200.0, sr)

    out = [0.0] * n
    for i in range(n):
        t = i / sr
        attack = min(1.0, t / 0.005)
        val = 0.0
        for ratio, amp, decay, beat_hz in partials:
            freq = f0 * ratio
            env = math.exp(-t * decay)
            if beat_hz > 0.0:
                sig = 0.55 * math.sin(_TWO_PI * freq * t) + 0.45 * math.sin(_TWO_PI * (freq + beat_hz) * t + 0.3)
            else:
                sig = math.sin(_TWO_PI * freq * t + ratio)
            val += amp * env * sig
        # Subtle warm sub-hum at 0.5 * f0
        val += 0.18 * math.exp(-t * 1.4) * math.sin(_TWO_PI * (f0 * 0.5) * t)
        # Brief brass clapper tap
        clapper = strike_noise[i] * math.exp(-t * 110.0) * 0.32
        out[i] = val * attack + clapper

    _apply_edge_fades(out, sr, 2.0, 45.0)
    return _normalize_warm(out, target_peak=0.90)


def _synth_shankha_conch_blow(duration_s: float = 1.20, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 106) -> List[float]:
    """Deep sacred resonant conch horn (~196 Hz + warm 2nd/3rd harmonics + subtle breath vibrato)."""
    n = max(1, int(round(duration_s * sr)))
    breath = _svf_bandpass_sweep(
        _white_noise(n, seed),
        sr,
        lambda u: 780.0 + 320.0 * math.sin(math.pi * u),
        q=2.6,
    )

    out = [0.0] * n
    phase = 0.0
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr
        # Gentle breathy onset pitch glide into 196 Hz with subtle sacred vibrato
        glide = 196.0 - 9.0 * math.exp(-t * 11.0)
        vib = 1.0 + 0.011 * math.sin(_TWO_PI * 5.2 * t) * min(1.0, t / 0.25)
        f = glide * vib
        phase += _TWO_PI * f / sr

        # Warm conch harmonic profile (strong fundamental + 2nd + 3rd + gentle 4th)
        tone = (
            1.00 * math.sin(phase)
            + 0.54 * math.sin(2.0 * phase + 0.25)
            + 0.28 * math.sin(3.0 * phase + 0.6)
            + 0.10 * math.sin(4.0 * phase + 1.1)
        )
        # Reverent swell-sustain-taper breath envelope
        attack = min(1.0, (u / 0.18) ** 1.35)
        release = min(1.0, ((1.0 - u) / 0.24) ** 1.5)
        env = attack * release
        out[i] = (tone * 0.88 + breath[i] * 0.20) * env

    _apply_edge_fades(out, sr, 10.0, 35.0)
    return _normalize_warm(out, target_peak=0.88)


def _synth_petal_wind_chime(duration_s: float = 0.80, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 107) -> List[float]:
    """Airy soft breeze + pentatonic golden chime sparkles."""
    n = max(1, int(round(duration_s * sr)))
    breeze = _svf_bandpass_sweep(
        _white_noise(n, seed),
        sr,
        lambda u: 720.0 + 1350.0 * math.sin(math.pi * u),
        q=2.0,
    )
    # Bhupali / major pentatonic golden chime notes (Hz)
    chime_notes = [
        (0.06, 1046.50, 0.55),  # C6
        (0.16, 1318.51, 0.60),  # E6
        (0.25, 1567.98, 0.65),  # G6
        (0.36, 1760.00, 0.55),  # A6
        (0.47, 2093.00, 0.52),  # C7
        (0.56, 1567.98, 0.42),  # G6 shimmer echo
    ]

    out = [0.0] * n
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr
        breeze_env = (math.sin(math.pi * u) ** 1.1) * 0.42
        val = breeze[i] * breeze_env
        for t0_frac, freq, amp in chime_notes:
            t0 = t0_frac * duration_s
            dt = t - t0
            if dt >= 0.0:
                c_env = min(1.0, dt / 0.004) * math.exp(-dt * 7.8)
                val += amp * c_env * (
                    0.78 * math.sin(_TWO_PI * freq * dt)
                    + 0.22 * math.sin(_TWO_PI * (freq * 2.01) * dt) * math.exp(-dt * 6.0)
                )
        out[i] = val

    _apply_edge_fades(out, sr, 8.0, 28.0)
    return _normalize_warm(out, target_peak=0.86)


def _synth_astra_charge_hum(duration_s: float = 0.90, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 108) -> List[float]:
    """Rising harmonic golden mandala swell for divine_mandala_seal & divine_teleport_beam."""
    n = max(1, int(round(duration_s * sr)))
    shimmer_noise = _svf_bandpass_sweep(
        _white_noise(n, seed),
        sr,
        lambda u: 1200.0 + 3200.0 * (u ** 1.3),
        q=3.2,
    )

    out = [0.0] * n
    phase = 0.0
    mod_phase = 0.0
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        # Rising sacred fundamental 132 Hz -> 330 Hz
        f0 = 132.0 * (2.5 ** (u ** 1.15))
        phase += _TWO_PI * f0 / sr
        # Accelerating golden mandala pulse (5 Hz -> 14 Hz)
        f_mod = 5.0 + 9.0 * u
        mod_phase += _TWO_PI * f_mod / sr
        pulse = 0.80 + 0.20 * math.sin(mod_phase)

        # Harmonic golden chord (root + fifth + octave + double octave)
        chord = (
            0.70 * math.sin(phase)
            + 0.42 * math.sin(1.5 * phase)
            + 0.34 * math.sin(2.0 * phase + 0.4)
            + 0.18 * math.sin(3.0 * phase + 0.8)
            + 0.10 * math.sin(4.0 * phase)
        )
        # Rising swell peaking at u=0.82 then graceful release
        swell = (min(1.0, u / 0.82) ** 1.35) * min(1.0, max(0.0, (1.0 - u) / 0.18) ** 1.2)
        out[i] = (chord * pulse * 0.85 + shimmer_noise[i] * 0.32 * u) * swell

    _apply_edge_fades(out, sr, 10.0, 28.0)
    return _normalize_warm(out, target_peak=0.90)


def _synth_fire_whoosh_ignite(duration_s: float = 0.65, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 109) -> List[float]:
    """Warm low-pass flame roar + crackling ember pops for agni_fire & aura_flame_ribbons."""
    n = max(1, int(round(duration_s * sr)))
    roar = _svf_bandpass_sweep(
        _white_noise(n, seed),
        sr,
        lambda u: 200.0 + 780.0 * math.exp(-((u - 0.18) / 0.24) ** 2),
        q=1.3,
    )
    sub_flame = _lowpass_1p(_white_noise(n, seed + 19), 210.0, sr)

    # Deterministic sparse ember crackle pops
    rng = random.Random(seed + 41)
    crackle = [0.0] * n
    num_pops = max(6, int(duration_s * 28))
    for _ in range(num_pops):
        pos = rng.randint(int(n * 0.08), max(int(n * 0.08) + 1, n - 40))
        pop_amp = rng.uniform(0.25, 0.85)
        pop_freq = rng.uniform(2200.0, 4800.0)
        pop_len = min(n - pos, int(sr * rng.uniform(0.004, 0.011)))
        for k in range(pop_len):
            dt = k / sr
            crackle[pos + k] += pop_amp * math.exp(-dt * 420.0) * math.sin(_TWO_PI * pop_freq * dt)

    out = [0.0] * n
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr
        ignite_env = min(1.0, u / 0.12) * math.exp(-max(0.0, u - 0.16) * 3.1)
        lick = 0.82 + 0.18 * math.sin(_TWO_PI * 14.0 * t + 0.8 * math.sin(_TWO_PI * 5.0 * t))
        out[i] = (roar[i] * 1.15 + sub_flame[i] * 1.05) * ignite_env * lick + crackle[i] * 0.42

    _apply_edge_fades(out, sr, 5.0, 24.0)
    return _normalize_warm(out, target_peak=0.90)


def _synth_vajra_lightning_crack(duration_s: float = 0.55, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 110) -> List[float]:
    """Crisp electric snap + rolling warm thunder tail for vajra_thunder."""
    n = max(1, int(round(duration_s * sr)))
    snap_noise = _highpass_1p(_lowpass_1p(_white_noise(n, seed), 6200.0, sr), 1500.0, sr)
    thunder_rumble = _lowpass_1p(_white_noise(n, seed + 29), 340.0, sr)

    out = [0.0] * n
    zap_phase = 0.0
    for i in range(n):
        t = i / sr
        # Multi-spike electric snap in first 85 ms
        snap_env = (
            math.exp(-t * 55.0)
            + 0.70 * math.exp(-((t - 0.028) / 0.012) ** 2)
            + 0.45 * math.exp(-((t - 0.062) / 0.014) ** 2)
        )
        f_zap = 2400.0 * math.exp(-t * 28.0) + 180.0
        zap_phase += _TWO_PI * f_zap / sr
        zap = math.sin(zap_phase) * math.exp(-t * 36.0) * 0.48

        # Warm rolling thunder tail
        th_env = min(1.0, t / 0.025) * math.exp(-t * 3.8)
        secondary_roll = 1.0 + 0.45 * math.exp(-((t - 0.22) / 0.08) ** 2)
        out[i] = snap_noise[i] * snap_env * 1.15 + zap + thunder_rumble[i] * th_env * secondary_roll * 1.25

    _apply_edge_fades(out, sr, 1.5, 24.0)
    return _normalize_warm(out, target_peak=0.93, drive=1.15)


def _synth_chariot_hooves_rumble(duration_s: float = 1.10, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 111) -> List[float]:
    """Rhythmic galloping horse-hoof cadence + wooden chariot wheel rumble."""
    n = max(1, int(round(duration_s * sr)))
    wheel_rumble = _lowpass_1p(_white_noise(n, seed), 190.0, sr)
    gravel = _svf_bandpass_sweep(
        _white_noise(n, seed + 37),
        sr,
        lambda u: 1150.0 + 450.0 * math.sin(_TWO_PI * 3.0 * u),
        q=1.8,
    )

    # Classic galloping 4-beat cadence cycle (~0.40s per stride: da-da-da-DUM)
    stride_s = 0.40
    beat_offsets = [(0.00, 0.72, 135.0), (0.095, 0.84, 150.0), (0.19, 0.76, 140.0), (0.285, 1.00, 118.0)]
    hoof_buf = [0.0] * n
    t_cycle = 0.03
    while t_cycle < duration_s:
        for off, amp, f_hoof in beat_offsets:
            t_hit = t_cycle + off
            if t_hit >= duration_s - 0.02:
                break
            idx0 = int(t_hit * sr)
            hit_len = min(n - idx0, int(0.085 * sr))
            ph = 0.0
            for k in range(hit_len):
                dt = k / sr
                f_cur = f_hoof * (0.65 + 0.55 * math.exp(-dt * 42.0))
                ph += _TWO_PI * f_cur / sr
                thud = math.sin(ph) * math.exp(-dt * 34.0)
                tap = gravel[idx0 + k] * math.exp(-dt * 68.0) * 0.55
                hoof_buf[idx0 + k] += amp * (thud * 0.85 + tap)
        t_cycle += stride_s

    out = [0.0] * n
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr
        env = min(1.0, u / 0.12) * min(1.0, (1.0 - u) / 0.14)
        # Subtle wooden chariot axle resonance
        axle = 0.16 * math.sin(_TWO_PI * 92.0 * t + 0.5 * math.sin(_TWO_PI * 7.5 * t))
        rumble = (wheel_rumble[i] * 1.45 + axle) * (0.85 + 0.15 * math.sin(_TWO_PI * 5.0 * t))
        out[i] = (hoof_buf[i] * 0.88 + rumble * 0.52) * env

    _apply_edge_fades(out, sr, 8.0, 28.0)
    return _normalize_warm(out, target_peak=0.90)


def _synth_comic_emote_pop(duration_s: float = 0.30, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 112) -> List[float]:
    """Playful Shin-chan pitch-bent bubble/woodblock pop for crayon_emote_pop."""
    n = max(1, int(round(duration_s * sr)))
    out = [0.0] * n
    ph1 = 0.0
    ph2 = 0.0
    for i in range(n):
        t = i / sr
        # Primary playful upward pitch-bent bubble pop (250 Hz -> 820 Hz)
        f1 = 250.0 + 570.0 * (1.0 - math.exp(-t * 36.0))
        ph1 += _TWO_PI * f1 / sr
        env1 = min(1.0, t / 0.004) * math.exp(-t * 24.0)
        pop1 = (math.sin(ph1) + 0.25 * math.sin(2.0 * ph1)) * env1

        # Hollow woodblock "tok" transient
        tok_env = min(1.0, t / 0.002) * math.exp(-t * 58.0)
        tok = (0.55 * math.sin(_TWO_PI * 1080.0 * t) + 0.30 * math.sin(_TWO_PI * 1640.0 * t)) * tok_env

        # Cute secondary comedic bounce pop at t=0.115s
        pop2 = 0.0
        dt2 = t - 0.115
        if dt2 >= 0.0:
            f2 = 420.0 + 520.0 * (1.0 - math.exp(-dt2 * 40.0))
            ph2 += _TWO_PI * f2 / sr
            env2 = min(1.0, dt2 / 0.004) * math.exp(-dt2 * 30.0)
            pop2 = 0.42 * math.sin(ph2) * env2

        out[i] = pop1 * 0.85 + tok * 0.45 + pop2

    _apply_edge_fades(out, sr, 2.0, 12.0)
    return _normalize_warm(out, target_peak=0.88)


def _synth_weapon_summon_shimmer(duration_s: float = 0.85, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 113) -> List[float]:
    """Rising crystalline golden chime arpeggio + airy warm harmonic materialize swell."""
    n = max(1, int(round(duration_s * sr)))
    airy = _svf_bandpass_sweep(
        _white_noise(n, seed),
        sr,
        lambda u: 900.0 + 3100.0 * (u ** 1.15),
        q=2.8,
    )

    # Ascending golden Lydian/pentatonic crystalline chime arpeggio (t0_frac, freq_hz, amp)
    chime_notes = [
        (0.04, 587.33, 0.48),   # D5
        (0.15, 739.99, 0.54),   # F#5
        (0.27, 880.00, 0.60),   # A5
        (0.39, 1174.66, 0.66),  # D6
        (0.52, 1479.98, 0.72),  # F#6
        (0.65, 1760.00, 0.78),  # A6
    ]

    out = [0.0] * n
    phase = 0.0
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr

        # Warm harmonic materialize swell (220 Hz -> 440 Hz golden fifth/octave chord)
        f0 = 220.0 * (2.0 ** (u ** 1.1))
        phase += _TWO_PI * f0 / sr
        trem = 0.88 + 0.12 * math.sin(_TWO_PI * 9.0 * t)
        chord = (
            0.65 * math.sin(phase)
            + 0.42 * math.sin(1.5 * phase + 0.3)
            + 0.32 * math.sin(2.0 * phase + 0.6)
            + 0.16 * math.sin(3.0 * phase + 1.0)
        )
        swell_env = (min(1.0, u / 0.72) ** 1.2) * min(1.0, max(0.0, (1.0 - u) / 0.28) ** 1.15)
        val = (chord * trem * 0.52 + airy[i] * 0.48) * swell_env

        # Rising crystalline golden chimes
        for t0_frac, freq, amp in chime_notes:
            dt = t - t0_frac * duration_s
            if dt >= 0.0:
                c_env = min(1.0, dt / 0.003) * math.exp(-dt * 6.8)
                val += amp * c_env * (
                    0.72 * math.sin(_TWO_PI * freq * dt)
                    + 0.22 * math.sin(_TWO_PI * (freq * 2.005) * dt) * math.exp(-dt * 5.0)
                    + 0.10 * math.sin(_TWO_PI * (freq * 3.01) * dt) * math.exp(-dt * 9.0)
                )
        out[i] = val

    _apply_edge_fades(out, sr, 6.0, 28.0)
    return _normalize_warm(out, target_peak=0.90)


def _synth_weapon_dismiss_vanish(duration_s: float = 0.65, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 114) -> List[float]:
    """Descending warm parchment-air whoosh + soft fading sparkle chime."""
    n = max(1, int(round(duration_s * sr)))
    warm_noise = _lowpass_1p(_white_noise(n, seed), 5200.0, sr)
    whoosh = _svf_bandpass_sweep(
        warm_noise,
        sr,
        lambda u: 2900.0 * ((1.0 - 0.78 * u) ** 1.25) + 320.0,
        q=2.0,
    )

    # Descending soft fading golden sparkle chimes
    sparkle_notes = [
        (0.04, 1760.00, 0.62),  # A6
        (0.14, 1567.98, 0.54),  # G6
        (0.26, 1318.51, 0.46),  # E6
        (0.40, 1046.50, 0.38),  # C6
        (0.56, 880.00, 0.28),   # A5
    ]

    out = [0.0] * n
    sigh_phase = 0.0
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr

        # Descending warm parchment-air whoosh + subtle paper flutter
        w_env = min(1.0, u / 0.12) * math.exp(-max(0.0, u - 0.12) * 3.2)
        flutter = 0.86 + 0.14 * math.sin(_TWO_PI * 22.0 * t)
        val = whoosh[i] * w_env * flutter * 0.92

        # Soft descending harmonic vanish sigh (392 Hz -> 196 Hz)
        f_sigh = 392.0 * (0.5 ** (u ** 0.9))
        sigh_phase += _TWO_PI * f_sigh / sr
        sigh_env = min(1.0, u / 0.08) * math.exp(-u * 3.8)
        val += (0.30 * math.sin(sigh_phase) + 0.14 * math.sin(2.0 * sigh_phase + 0.4)) * sigh_env

        # Soft fading sparkle chime tail
        for t0_frac, freq, amp in sparkle_notes:
            dt = t - t0_frac * duration_s
            if dt >= 0.0:
                s_env = min(1.0, dt / 0.003) * math.exp(-dt * 8.5)
                val += amp * s_env * (
                    0.78 * math.sin(_TWO_PI * freq * dt)
                    + 0.22 * math.sin(_TWO_PI * (freq * 2.01) * dt) * math.exp(-dt * 7.0)
                )
        out[i] = val

    _apply_edge_fades(out, sr, 5.0, 26.0)
    return _normalize_warm(out, target_peak=0.88)


def _synth_fist_punch_impact(duration_s: float = 0.35, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 115) -> List[float]:
    """Crisp martial-arts sleeve whoosh + tight warm low-mid thud impact (Malla-Yuddha)."""
    n = max(1, int(round(duration_s * sr)))
    sleeve = _svf_bandpass_sweep(
        _white_noise(n, seed),
        sr,
        lambda u: 480.0 + 2300.0 * math.exp(-((u - 0.18) / 0.12) ** 2),
        q=2.1,
    )
    snap_noise = _highpass_1p(_lowpass_1p(_white_noise(n, seed + 19), 3400.0, sr), 750.0, sr)
    body_noise = _lowpass_1p(_white_noise(n, seed + 37), 320.0, sr)

    t_hit = duration_s * 0.24
    out = [0.0] * n
    ph_body = 0.0
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr

        # Crisp martial-arts sleeve whoosh leading into the strike
        whoosh_env = min(1.0, u / 0.08) * math.exp(-((u - 0.18) / 0.13) ** 2)
        val = sleeve[i] * whoosh_env * 0.85

        # Tight warm low-mid Malla-Yuddha fist impact thud + knuckle snap
        dt = t - t_hit
        if dt >= 0.0:
            f_body = 68.0 + 175.0 * math.exp(-dt * 38.0)
            ph_body += _TWO_PI * f_body / sr
            thud_env = min(1.0, dt / 0.0025) * math.exp(-dt * 15.5)
            thud = (0.88 * math.sin(ph_body) + 0.28 * math.sin(2.0 * ph_body + 0.25)) * thud_env
            snap = snap_noise[i] * math.exp(-dt * 72.0) * 0.85
            low_mid = body_noise[i] * math.exp(-dt * 20.0) * 0.70
            val += thud * 1.15 + snap + low_mid

        out[i] = val

    _apply_edge_fades(out, sr, 2.0, 16.0)
    return _normalize_warm(out, target_peak=0.94, drive=1.18)




def _synth_kick_whoosh_impact(duration_s: float = 0.42, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 116) -> List[float]:
    """Snappy low-mid wind sweep + heavy martial thud + sub-bass punch."""
    n = max(1, int(round(duration_s * sr)))
    wind = _svf_bandpass_sweep(
        _white_noise(n, seed),
        sr,
        lambda u: 360.0 + 1480.0 * math.exp(-((u - 0.19) / 0.12) ** 2),
        q=1.9,
    )
    snap_noise = _highpass_1p(_lowpass_1p(_white_noise(n, seed + 17), 3200.0, sr), 820.0, sr)
    body_noise = _lowpass_1p(_white_noise(n, seed + 31), 360.0, sr)

    t_hit = duration_s * 0.24
    out = [0.0] * n
    ph_body = 0.0
    ph_sub = 0.0
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr

        # Snappy low-mid leg wind sweep leading into the strike
        whoosh_env = min(1.0, u / 0.08) * math.exp(-((u - 0.19) / 0.14) ** 2)
        val = wind[i] * whoosh_env * 0.92

        # Heavy martial thud + deep sub-bass punch
        dt = t - t_hit
        if dt >= 0.0:
            f_body = 54.0 + 165.0 * math.exp(-dt * 30.0)
            ph_body += _TWO_PI * f_body / sr
            body_env = min(1.0, dt / 0.0025) * math.exp(-dt * 12.5)
            thud = (0.85 * math.sin(ph_body) + 0.30 * math.sin(2.0 * ph_body + 0.2)) * body_env

            f_sub = 38.0 + 66.0 * math.exp(-dt * 20.0)
            ph_sub += _TWO_PI * f_sub / sr
            sub_env = min(1.0, dt / 0.004) * math.exp(-dt * 8.5)
            sub_punch = 0.78 * math.sin(ph_sub) * sub_env

            snap = snap_noise[i] * math.exp(-dt * 68.0) * 0.78
            low_mid = body_noise[i] * math.exp(-dt * 16.0) * 0.75
            val += thud * 1.05 + sub_punch + snap + low_mid

        out[i] = val

    _apply_edge_fades(out, sr, 2.0, 18.0)
    return _normalize_warm(out, target_peak=0.94, drive=1.18)


def _synth_weapon_shatter_crack(duration_s: float = 0.72, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 117) -> List[float]:
    """Sharp metallic/crystal snap transient + high harmonic ring-out + scattering clatter shards."""
    n = max(1, int(round(duration_s * sr)))
    nyq_cap = sr * 0.42
    crack_noise = _highpass_1p(_lowpass_1p(_white_noise(n, seed), min(6400.0, nyq_cap), sr), 1350.0, sr)
    shard_noise = _highpass_1p(_lowpass_1p(_white_noise(n, seed + 23), min(5800.0, nyq_cap), sr), 1800.0, sr)

    # High metallic/crystal harmonic ring-out partials (freq_hz, amp, decay)
    ring_partials = [
        (min(1920.0, nyq_cap), 0.50, 6.2),
        (min(2870.0, nyq_cap), 0.38, 8.0),
        (min(4180.0, nyq_cap), 0.28, 10.5),
        (min(5620.0, nyq_cap), 0.18, 13.5),
    ]

    # Deterministic scattering clatter shards across u in [0.10, 0.86]
    rng = random.Random(seed + 53)
    num_shards = 10
    shard_buf = [0.0] * n
    for k in range(num_shards):
        u_pos = 0.10 + 0.74 * ((k + rng.uniform(0.05, 0.85)) / num_shards)
        idx0 = min(n - 1, max(0, int(u_pos * n)))
        amp = (0.58 * (1.0 - 0.58 * u_pos)) * rng.uniform(0.75, 1.15)
        f1 = min(rng.uniform(2100.0, 4900.0), nyq_cap)
        f2 = min(f1 * rng.uniform(1.38, 1.68), nyq_cap)
        dec = rng.uniform(36.0, 72.0)
        slen = min(n - idx0, int(sr * rng.uniform(0.035, 0.085)))
        for j in range(slen):
            dt = j / sr
            env = min(1.0, dt / 0.0015) * math.exp(-dt * dec)
            tink = 0.65 * math.sin(_TWO_PI * f1 * dt) + 0.35 * math.sin(_TWO_PI * f2 * dt + 0.5)
            tap = shard_noise[idx0 + j] * math.exp(-dt * 120.0) * 0.45
            shard_buf[idx0 + j] += amp * (tink * env + tap)

    out = [0.0] * n
    chirp_ph = 0.0
    for i in range(n):
        t = i / sr
        # Sharp metallic/crystal fracture snap transient
        snap_env = math.exp(-t * 58.0) + 0.55 * math.exp(-((t - 0.018) / 0.008) ** 2)
        f_chirp = 3200.0 * math.exp(-t * 42.0) + 380.0
        chirp_ph += _TWO_PI * min(f_chirp, nyq_cap) / sr
        chirp = math.sin(chirp_ph) * math.exp(-t * 36.0) * 0.62

        # High harmonic ring-out
        ring = 0.0
        ring_atk = min(1.0, t / 0.003)
        for f_hz, amp, dec in ring_partials:
            ring += amp * math.exp(-t * dec) * math.sin(_TWO_PI * f_hz * t)
        ring *= ring_atk

        out[i] = crack_noise[i] * snap_env * 1.10 + chirp + ring * 0.68 + shard_buf[i] * 0.78

    _apply_edge_fades(out, sr, 1.5, 24.0)
    return _normalize_warm(out, target_peak=0.93, drive=1.12)


def _synth_prop_clatter_drop(duration_s: float = 0.75, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 118) -> List[float]:
    """Hollow metallic/wooden crown or weapon bounce-bounce-settle clatter on stone."""
    n = max(1, int(round(duration_s * sr)))
    nyq_cap = sr * 0.42
    stone_tap = _highpass_1p(_lowpass_1p(_white_noise(n, seed), 3400.0, sr), 620.0, sr)
    scrape_noise = _svf_bandpass_sweep(
        _white_noise(n, seed + 19),
        sr,
        lambda u: 900.0 + 750.0 * (1.0 - u),
        q=2.2,
    )

    # Gravity-accelerating bounce-bounce-settle cadence (u_frac, amp, pitch_jitter)
    bounces = [
        (0.02, 1.00, 1.00),
        (0.26, 0.70, 1.04),
        (0.45, 0.48, 0.97),
        (0.60, 0.33, 1.06),
        (0.72, 0.21, 0.99),
        (0.81, 0.13, 1.03),
    ]
    # Hollow bronze/wood crown partials (ratio_hz, amp, decay)
    hollow_partials = [
        (510.0, 0.62, 16.0),
        (845.0, 0.48, 21.0),
        (1470.0, 0.34, 28.0),
        (2290.0, 0.22, 36.0),
    ]

    out = [0.0] * n
    for u_frac, b_amp, p_mul in bounces:
        idx0 = min(n - 1, max(0, int(u_frac * n)))
        b_len = min(n - idx0, int(sr * min(0.24, duration_s * 0.38)))
        ph_stone = 0.0
        for j in range(b_len):
            dt = j / sr
            atk = min(1.0, dt / 0.002)
            # Stone floor contact thud
            f_st = 92.0 + 95.0 * math.exp(-dt * 48.0)
            ph_stone += _TWO_PI * f_st / sr
            stone_thud = math.sin(ph_stone) * math.exp(-dt * 26.0) * 0.65
            click = stone_tap[idx0 + j] * math.exp(-dt * 95.0) * 0.72

            # Hollow metallic/wood crown/weapon body resonance
            ring = 0.0
            for f_hz, p_amp, dec in hollow_partials:
                f_cur = min(f_hz * p_mul, nyq_cap)
                ring += p_amp * math.exp(-dt * dec) * math.sin(_TWO_PI * f_cur * dt)

            out[idx0 + j] += b_amp * (stone_thud + click + ring * 0.78) * atk

    # Subtle settle roll/scrape on stone near end
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        if u >= 0.70:
            settle_env = math.exp(-((u - 0.84) / 0.08) ** 2) * 0.20
            out[i] += scrape_noise[i] * settle_env

    _apply_edge_fades(out, sr, 2.0, 24.0)
    return _normalize_warm(out, target_peak=0.91, drive=1.10)


def _synth_arrow_multiply_swarm(duration_s: float = 0.85, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 119) -> List[float]:
    """Crisp bowstring twang + shimmering harmonic split + rapid multi-arrow air-whoosh flutter."""
    n = max(1, int(round(duration_s * sr)))
    nyq_cap = sr * 0.42
    release_noise = _highpass_1p(_lowpass_1p(_white_noise(n, seed), 4800.0, sr), 1200.0, sr)
    swarm_air = _svf_bandpass_sweep(
        _white_noise(n, seed + 29),
        sr,
        lambda u: 1100.0 + 2600.0 * math.sin(math.pi * min(1.0, max(0.0, (u - 0.15) / 0.85))),
        q=2.4,
    )

    # Shimmering celestial split chimes (u_frac, freq_hz, amp)
    split_notes = [
        (0.14, 880.00, 0.42),
        (0.20, 1318.51, 0.48),
        (0.27, 1760.00, 0.52),
        (0.35, 2637.02, 0.44),
    ]

    # Rapid multi-arrow air-whoosh flutter impulses across u in [0.22, 0.90]
    rng = random.Random(seed + 61)
    num_arrows = 8
    arrow_buf = [0.0] * n
    for k in range(num_arrows):
        u_a = 0.22 + 0.64 * (k / max(1, num_arrows - 1)) + rng.uniform(-0.02, 0.02)
        u_a = max(0.18, min(0.88, u_a))
        idx0 = int(u_a * n)
        a_len = min(n - idx0, int(sr * min(0.13, duration_s * 0.22)))
        f_start = min(rng.uniform(1550.0, 2350.0), nyq_cap)
        amp_a = rng.uniform(0.35, 0.58)
        ph_w = 0.0
        inv_a = 1.0 / max(1, a_len - 1)
        for j in range(a_len):
            ua = j * inv_a
            f_cur = f_start * (1.0 - 0.42 * ua)
            ph_w += _TWO_PI * f_cur / sr
            env_a = math.sin(math.pi * ua) ** 1.35
            whistle = 0.38 * math.sin(ph_w)
            air_slice = swarm_air[idx0 + j] * 1.25
            arrow_buf[idx0 + j] += amp_a * (whistle + air_slice) * env_a

    out = [0.0] * n
    twang_ph = 0.0
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr

        # Crisp bowstring twang at t=0
        f_str = 212.0 + 48.0 * math.exp(-t * 34.0)
        twang_ph += _TWO_PI * f_str / sr
        twang_env = min(1.0, t / 0.002) * math.exp(-t * 13.0)
        twang = (
            0.78 * math.sin(twang_ph)
            + 0.44 * math.sin(2.0 * twang_ph + 0.2)
            + 0.26 * math.sin(3.0 * twang_ph + 0.5)
            + 0.14 * math.sin(4.0 * twang_ph + 0.8)
        ) * twang_env
        snap = release_noise[i] * math.exp(-t * 90.0) * 0.65

        # Shimmering harmonic split
        split_sig = 0.0
        for u0, freq, amp in split_notes:
            dt = t - u0 * duration_s
            if dt >= 0.0:
                s_env = min(1.0, dt / 0.003) * math.exp(-dt * 9.5)
                split_sig += amp * s_env * (
                    0.75 * math.sin(_TWO_PI * min(freq, nyq_cap) * dt)
                    + 0.25 * math.sin(_TWO_PI * min(freq * 1.5, nyq_cap) * dt)
                )

        # Fluttering collective swarm bed
        swarm_bed_env = min(1.0, max(0.0, (u - 0.18) / 0.16)) * min(1.0, max(0.0, (1.0 - u) / 0.18))
        flutter = 0.72 + 0.28 * math.sin(_TWO_PI * 26.0 * t)
        swarm_bed = swarm_air[i] * swarm_bed_env * flutter * 0.55

        out[i] = twang * 0.92 + snap + split_sig * 0.62 + arrow_buf[i] * 0.78 + swarm_bed

    _apply_edge_fades(out, sr, 2.0, 24.0)
    return _normalize_warm(out, target_peak=0.92, drive=1.10)


def _synth_hurt_grunt_recoil(duration_s: float = 0.45, sr: int = DEFAULT_SAMPLE_RATE, seed: int = 120) -> List[float]:
    """Cinematic low resonant impact thump + muffled breathy recoil whoosh (clean anime broadcast feel)."""
    n = max(1, int(round(duration_s * sr)))
    thud_noise = _lowpass_1p(_white_noise(n, seed), 320.0, sr)
    breath_whoosh = _svf_bandpass_sweep(
        _lowpass_1p(_white_noise(n, seed + 17), 2200.0, sr),
        sr,
        lambda u: 740.0 * ((1.0 - 0.62 * u) ** 1.1) + 180.0,
        q=2.3,
    )
    cloth_skid = _highpass_1p(_lowpass_1p(_white_noise(n, seed + 37), 1650.0, sr), 420.0, sr)

    out = [0.0] * n
    ph_imp = 0.0
    ph_hum = 0.0
    inv_n = 1.0 / max(1, n - 1)
    for i in range(n):
        u = i * inv_n
        t = i / sr

        # Cinematic low resonant impact thump at onset
        f_imp = 54.0 + 96.0 * math.exp(-t * 28.0)
        ph_imp += _TWO_PI * f_imp / sr
        imp_env = min(1.0, t / 0.003) * math.exp(-t * 11.5)
        imp_thump = (0.88 * math.sin(ph_imp) + 0.25 * math.sin(2.0 * ph_imp + 0.2)) * imp_env
        body_thud = thud_noise[i] * math.exp(-t * 18.0) * 0.85

        # Muffled breathy recoil whoosh + subtle low damped resonant recoil hum
        rec_env = min(1.0, max(0.0, (u - 0.04) / 0.14)) * math.exp(-max(0.0, u - 0.18) * 3.8)
        f_hum = 148.0 - 42.0 * (u ** 0.8)
        ph_hum += _TWO_PI * f_hum / sr
        muffled_hum = (0.55 * math.sin(ph_hum) + 0.22 * math.sin(2.0 * ph_hum + 0.3)) * rec_env * 0.42
        recoil_air = breath_whoosh[i] * rec_env * 0.95
        skid = cloth_skid[i] * math.exp(-((u - 0.46) / 0.22) ** 2) * 0.30

        out[i] = imp_thump * 1.05 + body_thud + recoil_air + muffled_hum + skid

    _apply_edge_fades(out, sr, 2.0, 22.0)
    return _normalize_warm(out, target_peak=0.90, drive=1.12)


# ---------------------------------------------------------------------------
# SFX Library Registry (20 Built-in Presets)
# ---------------------------------------------------------------------------

SFX_LIBRARY: Dict[str, Dict[str, Any]] = {
    "page_turn_rustle": {
        "synth": _synth_page_turn_rustle,
        "default_duration": 0.55,
        "seed": 101,
        "description": "Warm filtered noise sweep + paper deckle flutter for page_turn_curl & crayon_paper_tear.",
    },
    "scroll_unroll": {
        "synth": _synth_scroll_unroll,
        "default_duration": 0.65,
        "seed": 102,
        "description": "Gentle wooden roller rumble + crisp parchment unroll sweep for scroll_unroll.",
    },
    "blade_slash_whoosh": {
        "synth": _synth_blade_slash_whoosh,
        "default_duration": 0.45,
        "seed": 103,
        "description": "Swift air-slice sweep + resonant bronze/steel harmonic shimmer for slash_split_cut & sword_slash.",
    },
    "impact_thunder_thump": {
        "synth": _synth_impact_thunder_thump,
        "default_duration": 0.75,
        "seed": 104,
        "description": "Deep dundubhi war-drum sub-punch + warm thunder crackle for impact_frame & hit_stop.",
    },
    "temple_bell_ghanta": {
        "synth": _synth_temple_bell_ghanta,
        "default_duration": 1.40,
        "seed": 105,
        "description": "Authentic bronze Indian temple bell with inharmonic partials (1.0, 2.0, 2.76, 4.07, 5.4) and warm decay.",
    },
    "shankha_conch_blow": {
        "synth": _synth_shankha_conch_blow,
        "default_duration": 1.20,
        "seed": 106,
        "description": "Deep sacred resonant conch horn (~196 Hz + warm 2nd/3rd harmonics + subtle breath vibrato).",
    },
    "shankha_conch": {
        "synth": _synth_shankha_conch_blow,
        "default_duration": 1.20,
        "seed": 106,
        "description": "Alias for shankha_conch_blow: deep sacred resonant conch horn (~196 Hz + warm 2nd/3rd harmonics).",
    },
    "petal_wind_chime": {
        "synth": _synth_petal_wind_chime,
        "default_duration": 0.80,
        "seed": 107,
        "description": "Airy soft breeze + pentatonic golden chime sparkles for petal_curtain_wipe & ayodhya_deepavali_gates.",
    },
    "astra_charge_hum": {
        "synth": _synth_astra_charge_hum,
        "default_duration": 0.90,
        "seed": 108,
        "description": "Rising harmonic golden mandala swell for divine_mandala_seal & divine_teleport_beam.",
    },
    "fire_whoosh_ignite": {
        "synth": _synth_fire_whoosh_ignite,
        "default_duration": 0.65,
        "seed": 109,
        "description": "Warm low-pass flame roar + crackling ember pops for agni_fire & aura_flame_ribbons.",
    },
    "vajra_lightning_crack": {
        "synth": _synth_vajra_lightning_crack,
        "default_duration": 0.55,
        "seed": 110,
        "description": "Crisp electric snap + rolling warm thunder tail for vajra_thunder.",
    },
    "chariot_hooves_rumble": {
        "synth": _synth_chariot_hooves_rumble,
        "default_duration": 1.10,
        "seed": 111,
        "description": "Rhythmic galloping horse-hoof cadence + wooden chariot wheel rumble for war_crowd_engine & kurukshetra_chariot_dawn.",
    },
    "comic_emote_pop": {
        "synth": _synth_comic_emote_pop,
        "default_duration": 0.30,
        "seed": 112,
        "description": "Playful Shin-chan pitch-bent bubble/woodblock pop for crayon_emote_pop.",
    },
    "weapon_summon_shimmer": {
        "synth": _synth_weapon_summon_shimmer,
        "default_duration": 0.85,
        "seed": 113,
        "description": "Rising crystalline golden chime arpeggio + airy warm harmonic materialize swell for magical weapon summon.",
    },
    "weapon_dismiss_vanish": {
        "synth": _synth_weapon_dismiss_vanish,
        "default_duration": 0.65,
        "seed": 114,
        "description": "Descending warm parchment-air whoosh + soft fading sparkle chime for magical weapon vanish/dismiss.",
    },
    "fist_punch_impact": {
        "synth": _synth_fist_punch_impact,
        "default_duration": 0.35,
        "seed": 115,
        "description": "Crisp martial-arts sleeve whoosh + tight warm low-mid thud impact for bare-hand Malla-Yuddha fist-fighting.",
    },
    "kick_whoosh_impact": {
        "synth": _synth_kick_whoosh_impact,
        "default_duration": 0.42,
        "seed": 116,
        "description": "Snappy low-mid wind sweep + heavy martial thud + sub-bass punch for aerial and sweeping leg kicks.",
    },
    "weapon_shatter_crack": {
        "synth": _synth_weapon_shatter_crack,
        "default_duration": 0.72,
        "seed": 117,
        "description": "Sharp metallic/crystal snap transient + high harmonic ring-out + scattering clatter shards for weapon breaks.",
    },
    "prop_clatter_drop": {
        "synth": _synth_prop_clatter_drop,
        "default_duration": 0.75,
        "seed": 118,
        "description": "Hollow metallic/wooden crown or weapon bounce-bounce-settle clatter on stone for falling props & defeats.",
    },
    "arrow_multiply_swarm": {
        "synth": _synth_arrow_multiply_swarm,
        "default_duration": 0.85,
        "seed": 119,
        "description": "Crisp bowstring twang + shimmering harmonic split + rapid multi-arrow air-whoosh flutter for arrow volleys.",
    },
    "hurt_grunt_recoil": {
        "synth": _synth_hurt_grunt_recoil,
        "default_duration": 0.45,
        "seed": 120,
        "description": "Cinematic low resonant impact thump + muffled breathy recoil whoosh (clean anime broadcast feel).",
    },
}


# ---------------------------------------------------------------------------
# Public Synthesis & Registry API
# ---------------------------------------------------------------------------

def list_sfx() -> List[str]:
    """Return the list of all registered procedural SFX preset names."""
    return list(SFX_LIBRARY.keys())


def register_sfx(
    name: str,
    synth_fn: Callable[..., List[float]],
    *,
    default_duration: float = 0.6,
    description: str = "",
    overwrite: bool = True,
) -> None:
    """Register a custom procedural SFX synthesizer into ``SFX_LIBRARY``."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("SFX name must be a non-empty string.")
    if not callable(synth_fn):
        raise TypeError("synth_fn must be callable.")
    if not isinstance(default_duration, (int, float)) or not math.isfinite(default_duration) or default_duration <= 0.0:
        raise ValueError("default_duration must be a positive finite number.")
    key = name.strip()
    if key in SFX_LIBRARY and not overwrite:
        raise ValueError(f"SFX preset '{key}' already exists and overwrite=False.")
    SFX_LIBRARY[key] = {
        "synth": synth_fn,
        "default_duration": float(default_duration),
        "seed": abs(hash(key)) % 100000 + 200,
        "description": description or f"Custom procedural SFX '{key}'.",
    }


def _invoke_synth(entry: Dict[str, Any], duration_s: float, sr: int) -> List[float]:
    synth_fn = entry["synth"]
    seed = int(entry.get("seed", 100))
    try:
        sig = inspect.signature(synth_fn)
        params = list(sig.parameters.values())
        accepts_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params)
        has_seed = "seed" in sig.parameters or accepts_var_kw or len(params) >= 3
    except (TypeError, ValueError):
        has_seed = False

    if has_seed:
        return list(synth_fn(duration_s, sr, seed))
    return list(synth_fn(duration_s, sr))


def synthesize_sfx(
    sfx_name: str,
    duration_s: Optional[float] = None,
    sr: int = DEFAULT_SAMPLE_RATE,
    gain: float = 0.85,
) -> List[float]:
    if not isinstance(sfx_name, str):
        raise ValueError(f"sfx_name must be str, got {type(sfx_name).__name__}")
    """Synthesize a named SFX preset as mono float samples safely clamped to [-1.0, 1.0]."""
    if sfx_name not in SFX_LIBRARY:
        available = ", ".join(list_sfx())
        raise KeyError(f"Unknown SFX preset '{sfx_name}'. Available presets: {available}")
    if isinstance(sr, bool) or not isinstance(sr, (int, float)) or not math.isfinite(sr) or int(sr) < 1:
        raise ValueError("Sample rate sr must be a positive finite number (>= 1).")

    entry = SFX_LIBRARY[sfx_name]
    if duration_s is None:
        dur = float(entry["default_duration"])
    else:
        if isinstance(duration_s, bool):
            raise ValueError("duration_s must be a positive finite number.")
        try:
            dur = float(duration_s)
        except (TypeError, ValueError) as exc:
            raise ValueError("duration_s must be a positive finite number.") from exc
    if not math.isfinite(dur) or dur <= 0.0:
        raise ValueError("duration_s must be a positive finite number.")

    raw_samples = _invoke_synth(entry, dur, int(sr))
    g_parsed = _safe_float(gain, 0.85)
    g = 0.85 if g_parsed is None else max(0.0, g_parsed)
    out: List[float] = [0.0] * len(raw_samples)
    for i, s in enumerate(raw_samples):
        if not math.isfinite(s):
            out[i] = 0.0
        else:
            out[i] = _clamp(s * g, -1.0, 1.0)
    return out


def _write_mono_wav_16bit(samples: Sequence[float], out_wav: str, sr: int) -> str:
    parent = os.path.dirname(os.path.abspath(out_wav))
    if parent:
        os.makedirs(parent, exist_ok=True)
    pcm = bytearray(len(samples) * 2)
    pack_into = struct.pack_into
    for i, s in enumerate(samples):
        clamped = _clamp(s, -1.0, 1.0)
        iv = int(round(clamped * 32767.0))
        if iv > 32767:
            iv = 32767
        elif iv < -32768:
            iv = -32768
        pack_into("<h", pcm, i * 2, iv)

    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(sr))
        wf.writeframes(bytes(pcm))
    return out_wav


def save_sfx_wav(
    sfx_name: str,
    out_wav: str,
    duration_s: Optional[float] = None,
    sr: int = DEFAULT_SAMPLE_RATE,
    gain: float = 0.85,
) -> str:
    """Synthesize a named SFX preset and write it to a clean 16-bit mono PCM WAV file."""
    samples = synthesize_sfx(sfx_name, duration_s=duration_s, sr=sr, gain=gain)
    return _write_mono_wav_16bit(samples, out_wav, sr)


# ---------------------------------------------------------------------------
# Automatic EpisodeDirector Cue Extraction
# ---------------------------------------------------------------------------

_TRANSITION_SFX_MAP: Dict[str, Tuple[str, float]] = {
    "anime_katana_split": ("blade_slash_whoosh", 0.88),
    "anime_speed_whip_pan": ("blade_slash_whoosh", 0.78),
    "anime_ink_splash_bloom": ("impact_thunder_thump", 0.85),
    "page_turn_curl": ("page_turn_rustle", 0.72),
    "crayon_paper_tear": ("page_turn_rustle", 0.78),
    "scroll_unroll": ("scroll_unroll", 0.75),
    "slash_split_cut": ("blade_slash_whoosh", 0.82),
    "petal_curtain_wipe": ("petal_wind_chime", 0.72),
    "lotus_iris_bloom": ("petal_wind_chime", 0.68),
    "cloud_mist_wipe": ("petal_wind_chime", 0.55),
    "ink_brush_wipe": ("page_turn_rustle", 0.60),
}

_SCENE_PRESET_SFX_MAP: Dict[str, Tuple[str, float]] = {
    "shiva_lingam_sanctum": ("temple_bell_ghanta", 0.65),
    "devi_temple_sanctum": ("temple_bell_ghanta", 0.65),
    "ganga_aarti_ceremony": ("temple_bell_ghanta", 0.68),
    "ayodhya_deepavali_gates": ("petal_wind_chime", 0.65),
    "kurukshetra_chariot_dawn": ("chariot_hooves_rumble", 0.70),
    "war_crowd_engine": ("chariot_hooves_rumble", 0.72),
    "kurukshetra_warfield": ("chariot_hooves_rumble", 0.70),
    "celestial_battle_conch": ("shankha_conch_blow", 0.75),
}

_FX_SFX_MAP: Dict[str, Tuple[str, float]] = {
    # Paper / scroll / transitions used as FX
    "page_turn_curl": ("page_turn_rustle", 0.70),
    "crayon_paper_tear": ("page_turn_rustle", 0.75),
    "scroll_unroll": ("scroll_unroll", 0.72),
    # Blade / weapon slashes
    "slash_split_cut": ("blade_slash_whoosh", 0.82),
    "sword_slash": ("blade_slash_whoosh", 0.85),
    "blade_slash": ("blade_slash_whoosh", 0.82),
    "slash_arc": ("blade_slash_whoosh", 0.78),
    "weapon_slash": ("blade_slash_whoosh", 0.80),
    # Heavy impacts / war drums
    "impact_frame": ("impact_thunder_thump", 0.90),
    "hit_stop": ("impact_thunder_thump", 0.88),
    "shockwave_ring": ("impact_thunder_thump", 0.82),
    "ground_shatter": ("impact_thunder_thump", 0.85),
    "dundubhi_drum": ("impact_thunder_thump", 0.82),
    # Sacred temple bell & conch
    "temple_bell": ("temple_bell_ghanta", 0.70),
    "temple_bell_ghanta": ("temple_bell_ghanta", 0.70),
    "ghanta_ring": ("temple_bell_ghanta", 0.70),
    "shankha": ("shankha_conch_blow", 0.80),
    "shankha_conch": ("shankha_conch_blow", 0.80),
    "shankha_conch_blow": ("shankha_conch_blow", 0.80),
    "conch_blast": ("shankha_conch_blow", 0.82),
    # Petals & breeze
    "petal_curtain_wipe": ("petal_wind_chime", 0.70),
    "petal_fall": ("petal_wind_chime", 0.62),
    "flower_petals": ("petal_wind_chime", 0.62),
    "lotus_petals": ("petal_wind_chime", 0.62),
    # Divine astra / mandala / teleport
    "divine_mandala_seal": ("astra_charge_hum", 0.78),
    "divine_teleport_beam": ("astra_charge_hum", 0.80),
    "astra_charge": ("astra_charge_hum", 0.82),
    "divine_aura": ("astra_charge_hum", 0.68),
    "golden_mandala": ("astra_charge_hum", 0.75),
    "brahmastra_glow": ("astra_charge_hum", 0.85),
    # Fire / Agni
    "agni_fire": ("fire_whoosh_ignite", 0.80),
    "aura_flame_ribbons": ("fire_whoosh_ignite", 0.75),
    "fire_whoosh": ("fire_whoosh_ignite", 0.80),
    "flame_burst": ("fire_whoosh_ignite", 0.82),
    "ember_swirl": ("fire_whoosh_ignite", 0.68),
    # Vajra / lightning
    "vajra_thunder": ("vajra_lightning_crack", 0.88),
    "vajra_lightning": ("vajra_lightning_crack", 0.88),
    "lightning_strike": ("vajra_lightning_crack", 0.85),
    "thunder_arc": ("vajra_lightning_crack", 0.80),
    # War / chariot
    "war_crowd_engine": ("chariot_hooves_rumble", 0.74),
    "chariot_charge": ("chariot_hooves_rumble", 0.78),
    "cavalry_dust": ("chariot_hooves_rumble", 0.70),
    # Comic / Shin-chan emotes
    "crayon_emote_pop": ("comic_emote_pop", 0.78),
    "comic_emote_pop": ("comic_emote_pop", 0.78),
    "emote_pop": ("comic_emote_pop", 0.75),
    "sweat_drop": ("comic_emote_pop", 0.68),
    "anger_vein": ("comic_emote_pop", 0.72),
    # Magical weapon summon / dismiss & bare-hand Malla-Yuddha fist-fighting
    "weapon_summon_shimmer": ("weapon_summon_shimmer", 0.78),
    "weapon_summon": ("weapon_summon_shimmer", 0.78),
    "weapon_dismiss_vanish": ("weapon_dismiss_vanish", 0.72),
    "weapon_dismiss": ("weapon_dismiss_vanish", 0.72),
    "fist_punch_impact": ("fist_punch_impact", 0.80),
    "fist_punch": ("fist_punch_impact", 0.80),
    "malla_yuddha": ("fist_punch_impact", 0.80),
    # v24.0.0 Celestial Combat & Emotion Studio SFX aliases
    "kick_whoosh_impact": ("kick_whoosh_impact", 0.84),
    "kick_move": ("kick_whoosh_impact", 0.84),
    "kick_impact": ("kick_whoosh_impact", 0.84),
    "weapon_shatter_crack": ("weapon_shatter_crack", 0.86),
    "weapon_break": ("weapon_shatter_crack", 0.86),
    "weapon_shatter": ("weapon_shatter_crack", 0.86),
    "prop_clatter_drop": ("prop_clatter_drop", 0.78),
    "falling_props": ("prop_clatter_drop", 0.78),
    "prop_drop": ("prop_clatter_drop", 0.78),
    "crown_drop": ("prop_clatter_drop", 0.78),
    "arrow_multiply_swarm": ("arrow_multiply_swarm", 0.84),
    "arrow_volley": ("arrow_multiply_swarm", 0.84),
    "arrow_swarm": ("arrow_multiply_swarm", 0.84),
    "hurt_grunt_recoil": ("hurt_grunt_recoil", 0.80),
    "hit_reaction": ("hurt_grunt_recoil", 0.80),
    "recoil_thump": ("hurt_grunt_recoil", 0.80),
    "defeat_anim": ("hurt_grunt_recoil", 0.82),
    # v30.0.0 Sakuga Anime FX Studio presets
    "yutapon_debris_cubes": ("impact_thunder_thump", 0.86),
    "ukiyoe_brushwork_slash": ("blade_slash_whoosh", 0.85),
    "sakuga_polarity_impact_frame": ("impact_thunder_thump", 0.90),
    "kaneda_light_trails": ("astra_charge_hum", 0.80),
    "domain_mandala_expansion": ("astra_charge_hum", 0.84),
}


def _get_field(obj: Any, name: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _match_sfx_token(token: str, mapping: Dict[str, Tuple[str, float]]) -> Optional[Tuple[str, float]]:
    if not token:
        return None
    norm = str(token).strip().lower()
    if norm in mapping:
        return mapping[norm]
    # Substring fallback for composite preset/FX identifiers
    for key, val in mapping.items():
        if key in norm:
            return val
    return None


def _parse_fx_item(item: Any) -> Tuple[str, Optional[float], Optional[float]]:
    """Return (fx_name, optional_time_offset, optional_gain_override)."""
    if isinstance(item, str):
        return item.strip(), None, None
    if isinstance(item, dict):
        fx_name = (
            item.get("name")
            or item.get("fx")
            or item.get("type")
            or item.get("preset")
            or item.get("element")
            or ""
        )
        t_off = None
        for tk in ("at", "t", "t0", "time", "start_s", "offset", "delay"):
            if tk in item and item[tk] is not None:
                t_off = _safe_float(item[tk], None)
                break
        g_ovr = None
        for gk in ("gain", "volume"):
            if gk in item and item[gk] is not None:
                g_val = _safe_float(item[gk], None)
                g_ovr = max(0.0, g_val) if g_val is not None else None
                break
        return str(fx_name).strip(), t_off, g_ovr
    return "", None, None


def _safe_float(val: Any, default: Optional[float] = None) -> Optional[float]:
    if val is None or isinstance(val, bool):
        return default
    try:
        fv = float(val)
    except (TypeError, ValueError):
        return default
    return fv if math.isfinite(fv) else default


def _extract_time_window(
    spec: Any,
    dur: float,
    default_t0: float = 0.2,
    default_t1: Optional[float] = None,
) -> Tuple[float, float, bool]:
    """Extract (t0, t1, has_explicit_t0) from a dict or object spec."""
    t0: Optional[float] = None
    t1: Optional[float] = None
    has_explicit_t0 = False

    if isinstance(spec, dict) or (spec is not None and not isinstance(spec, (str, bytes, bool, int, float, list, tuple))):
        for k in ("t0", "start", "start_s", "start_time", "t", "at", "time", "offset", "delay"):
            val = _get_field(spec, k, None)
            fv = _safe_float(val, None)
            if fv is not None:
                t0 = fv
                has_explicit_t0 = True
                break
        for k in ("t1", "end", "end_time"):
            val = _get_field(spec, k, None)
            fv = _safe_float(val, None)
            if fv is not None:
                t1 = fv
                break
        if t1 is None:
            for k in ("duration", "dur"):
                val = _get_field(spec, k, None)
                fv = _safe_float(val, None)
                if fv is not None and fv > 0.0:
                    base_t0 = t0 if t0 is not None else default_t0
                    t1 = base_t0 + fv
                    break

    final_t0 = max(0.0, t0 if t0 is not None else default_t0)
    fallback_t1 = dur if default_t1 is None else default_t1
    final_t1 = max(final_t0, t1 if t1 is not None else fallback_t1)
    return final_t0, final_t1, has_explicit_t0


def _iter_specs(val: Any) -> List[Any]:
    """Normalize a single spec (dict/str/bool/obj) or list/tuple of specs into a non-empty list."""
    if not val:
        return []
    if isinstance(val, (list, tuple)):
        items = list(val)
    else:
        items = [val]
    out: List[Any] = []
    for item in items:
        if not item:
            continue
        if isinstance(item, str) and item.strip().lower() in ("", "none", "off", "false"):
            continue
        out.append(item)
    return out


def _describe_spec_mode(spec: Any) -> str:
    """Extract a normalized lowercase mode/style text string from a spec dict, object, or string."""
    if isinstance(spec, str):
        return spec.strip().lower()
    if isinstance(spec, bool):
        return "true" if spec else ""
    parts: List[str] = []
    for k in ("mode", "action", "style", "kind", "type", "move", "anim", "reaction", "pose", "weapon", "prop", "name"):
        v = _get_field(spec, k, None)
        if isinstance(v, str) and v.strip():
            parts.append(v.strip().lower())
    return " ".join(parts)


def extract_auto_sfx_cues(shots_list: Sequence[Any], fps: int = 24) -> List[Dict[str, Any]]:
    """Walk ShotSpec objects (tracking cumulative t_start) and generate auto-synced SFX cues.

    Inspects ``shot.transition``, ``shot.scene_preset``, ``shot.fx``, ``shot.arrow_volley``,
    ``actor.fx``, ``actor.weapon_state``, ``actor.fist_move``, ``actor.kick_move``,
    ``actor.weapon_break``, ``actor.falling_props``, ``actor.hit_reaction``,
    ``actor.defeat_anim``, and ``actor.arm_control`` to produce a time-sorted list of
    ``{"time": float, "sfx": str, "gain": float, "reason": str}``.
    """
    _ = fps  # Accepted for timeline/API compatibility with EpisodeDirector & QA harnesses
    cues: List[Dict[str, Any]] = []
    seen: set = set()
    t_start = 0.0

    def _extract_spec_gain(spec: Any, default: float) -> float:
        for gk in ("gain", "volume"):
            raw = _get_field(spec, gk, None)
            if raw is not None:
                parsed = _safe_float(raw, None)
                if parsed is not None:
                    return max(0.0, parsed)
        return default

    def _add_cue(cue_time: float, sfx_name: str, gain: float, reason: str) -> None:
        if sfx_name not in SFX_LIBRARY:
            return
        ct = round(max(0.0, float(cue_time)), 4)
        dedup_key = (round(ct, 2), sfx_name)
        if dedup_key in seen:
            return
        seen.add(dedup_key)
        cues.append({
            "time": ct,
            "sfx": sfx_name,
            "gain": round(_clamp(float(gain), 0.0, 2.0), 3),
            "reason": reason,
        })

    for shot_idx, shot in enumerate(shots_list or []):
        shot_name = str(
            _get_field(shot, "name", None)
            or _get_field(shot, "shot_id", None)
            or f"shot_{shot_idx}"
        )
        raw_dur = _safe_float(_get_field(shot, "duration", None), None)
        if raw_dur is None or raw_dur <= 0.0:
            raw_dur = _safe_float(_get_field(shot, "duration_s", None), None)
        dur = raw_dur if (raw_dur is not None and raw_dur > 0.0) else 2.0

        # 1. Inspect shot.transition
        transition = _get_field(shot, "transition", None)
        if isinstance(transition, str) and transition.strip().lower() not in ("", "cut", "none"):
            match = _match_sfx_token(transition, _TRANSITION_SFX_MAP)
            if match:
                sfx_name, base_gain = match
                _add_cue(t_start, sfx_name, base_gain, f"{shot_name}:transition={transition}")

        # 2. Inspect shot.scene_preset
        scene_preset = _get_field(shot, "scene_preset", None)
        if isinstance(scene_preset, str) and scene_preset.strip():
            match = _match_sfx_token(scene_preset, _SCENE_PRESET_SFX_MAP)
            if match:
                sfx_name, base_gain = match
                _add_cue(t_start + min(0.08, dur * 0.05), sfx_name, base_gain, f"{shot_name}:scene_preset={scene_preset}")

        # 3. Inspect shot.fx
        shot_fx = _get_field(shot, "fx", None) or []
        if isinstance(shot_fx, (str, dict)):
            shot_fx = [shot_fx]
        for fx_item in shot_fx:
            fx_name, t_off, g_ovr = _parse_fx_item(fx_item)
            if not fx_name:
                continue
            match = _match_sfx_token(fx_name, _FX_SFX_MAP)
            if match:
                sfx_name, base_gain = match
                cue_t = t_start + (t_off if t_off is not None else min(0.12, dur * 0.10))
                cue_g = g_ovr if g_ovr is not None else base_gain
                _add_cue(cue_t, sfx_name, cue_g, f"{shot_name}:shot.fx={fx_name}")

        # 3a2. Inspect ShotBeat.vfx_fx
        shot_vfx_fx = _get_field(shot, "vfx_fx", None) or []
        if isinstance(shot_vfx_fx, (str, dict)):
            shot_vfx_fx = [shot_vfx_fx]
        for fx_item in shot_vfx_fx:
            fx_name, t_off, g_ovr = _parse_fx_item(fx_item)
            if not fx_name:
                continue
            match = _match_sfx_token(fx_name, _FX_SFX_MAP)
            if not match and fx_name.strip().lower() in SFX_LIBRARY:
                match = (fx_name.strip().lower(), 0.80)
            if match:
                sfx_name, base_gain = match
                cue_t = t_start + (t_off if t_off is not None else min(0.12, dur * 0.10))
                cue_g = g_ovr if g_ovr is not None else base_gain
                _add_cue(cue_t, sfx_name, cue_g, f"{shot_name}:shot.vfx_fx={fx_name}")

        # 3a3. Inspect ShotBeat.vfx_windows (2-tuple (t_start, tokens) and 3-tuple (t_start, t_end, tokens))
        vfx_windows = _get_field(shot, "vfx_windows", None) or []
        for win_entry in vfx_windows:
            if not isinstance(win_entry, (tuple, list)):
                continue
            if len(win_entry) == 2:
                win_t0 = _safe_float(win_entry[0], None)
                win_tokens = win_entry[1]
            elif len(win_entry) == 3:
                win_t0 = _safe_float(win_entry[0], None)
                win_tokens = win_entry[2]
            else:
                continue
            if win_t0 is None:
                continue
            if isinstance(win_tokens, (str, dict)):
                win_tokens = [win_tokens]
            for fx_item in (win_tokens or []):
                fx_name, t_off, g_ovr = _parse_fx_item(fx_item)
                if not fx_name:
                    continue
                match = _match_sfx_token(fx_name, _FX_SFX_MAP)
                if not match and fx_name.strip().lower() in SFX_LIBRARY:
                    match = (fx_name.strip().lower(), 0.80)
                if match:
                    sfx_name, base_gain = match
                    cue_t = t_start + max(0.0, win_t0) + (t_off if t_off is not None else 0.0)
                    cue_g = g_ovr if g_ovr is not None else base_gain
                    _add_cue(cue_t, sfx_name, cue_g, f"{shot_name}:vfx_windows={fx_name}")

        # 3a4. Inspect ShotBeat.combat_tl.impact_t_s
        combat_tl = _get_field(shot, "combat_tl", None)
        if combat_tl is not None:
            impact_t_s = _safe_float(_get_field(combat_tl, "impact_t_s", None), None)
            if impact_t_s is not None and impact_t_s >= 0.0:
                _add_cue(
                    t_start + impact_t_s,
                    "impact_thunder_thump",
                    0.88,
                    f"{shot_name}:combat_tl.impact_t_s={impact_t_s}",
                )

        # 3b. Inspect shot.arrow_volley -> arrow_multiply_swarm at t0
        for av_spec in _iter_specs(_get_field(shot, "arrow_volley", None)):
            av_t0, _, _ = _extract_time_window(av_spec, dur, default_t0=min(0.15, dur * 0.12))
            av_gain = _extract_spec_gain(av_spec, 0.84)
            _add_cue(
                t_start + av_t0,
                "arrow_multiply_swarm",
                av_gain,
                f"{shot_name}:shot.arrow_volley",
            )

        # 4. Inspect actor.fx and actor combat/emotion specs for every actor in shot.actors
        actors = _get_field(shot, "actors", None) or []
        for a_idx, actor in enumerate(actors):
            actor_name = str(_get_field(actor, "name", f"actor_{a_idx}"))
            actor_fx = _get_field(actor, "fx", None) or []
            if isinstance(actor_fx, (str, dict)):
                actor_fx = [actor_fx]
            for fx_item in actor_fx:
                fx_name, t_off, g_ovr = _parse_fx_item(fx_item)
                if not fx_name:
                    continue
                match = _match_sfx_token(fx_name, _FX_SFX_MAP)
                if match:
                    sfx_name, base_gain = match
                    cue_t = t_start + (t_off if t_off is not None else min(0.18, dur * 0.12))
                    cue_g = g_ovr if g_ovr is not None else base_gain
                    _add_cue(cue_t, sfx_name, cue_g, f"{shot_name}:actor({actor_name}).fx={fx_name}")

            # 4b. Inspect actor.weapon_state (magical weapon summon / dismiss)
            ws = _get_field(actor, "weapon_state", None)
            if isinstance(ws, dict):
                ws_mode = str(ws.get("mode", "") or "").strip().lower()
                ws_t0, _, _ = _extract_time_window(ws, dur, default_t0=0.2)
                if ws_mode == "summon":
                    _add_cue(
                        t_start + ws_t0,
                        "weapon_summon_shimmer",
                        _extract_spec_gain(ws, 0.78),
                        f"{shot_name}:actor({actor_name}).weapon_state=summon",
                    )
                elif ws_mode == "dismiss":
                    _add_cue(
                        t_start + ws_t0,
                        "weapon_dismiss_vanish",
                        _extract_spec_gain(ws, 0.72),
                        f"{shot_name}:actor({actor_name}).weapon_state=dismiss",
                    )

            # 4c. Inspect actor.fist_move (bare-hand Malla-Yuddha fist-fighting)
            fist_move = _get_field(actor, "fist_move", None)
            if fist_move and not (isinstance(fist_move, str) and fist_move.strip().lower() in ("", "none")):
                fm_t0, _, has_fm_t0 = _extract_time_window(fist_move, dur, default_t0=dur * 0.45)
                fm_gain = _extract_spec_gain(fist_move, 0.80)
                _add_cue(
                    t_start + (fm_t0 if has_fm_t0 else dur * 0.45),
                    "fist_punch_impact",
                    fm_gain,
                    f"{shot_name}:actor({actor_name}).fist_move={fist_move}",
                )

            # 4d. Inspect actor.kick_move -> kick_whoosh_impact
            for km_spec in _iter_specs(_get_field(actor, "kick_move", None)):
                km_t0, _, has_km_t0 = _extract_time_window(km_spec, dur, default_t0=dur * 0.45)
                km_gain = _extract_spec_gain(km_spec, 0.84)
                _add_cue(
                    t_start + (km_t0 if has_km_t0 else dur * 0.45),
                    "kick_whoosh_impact",
                    km_gain,
                    f"{shot_name}:actor({actor_name}).kick_move={_describe_spec_mode(km_spec) or 'kick'}",
                )

            # 4e. Inspect actor.weapon_break -> weapon_shatter_crack at t0
            for wb_spec in _iter_specs(_get_field(actor, "weapon_break", None)):
                wb_t0, _, _ = _extract_time_window(wb_spec, dur, default_t0=min(0.25, dur * 0.25))
                wb_gain = _extract_spec_gain(wb_spec, 0.86)
                _add_cue(
                    t_start + wb_t0,
                    "weapon_shatter_crack",
                    wb_gain,
                    f"{shot_name}:actor({actor_name}).weapon_break",
                )

            # 4f. Inspect actor.falling_props -> prop_clatter_drop at t0 + 0.55*(t1-t0)
            for fp_spec in _iter_specs(_get_field(actor, "falling_props", None)):
                fp_t0, fp_t1, _ = _extract_time_window(fp_spec, dur, default_t0=0.2, default_t1=dur)
                bounce_t = fp_t0 + 0.55 * (fp_t1 - fp_t0)
                fp_gain = _extract_spec_gain(fp_spec, 0.78)
                _add_cue(
                    t_start + bounce_t,
                    "prop_clatter_drop",
                    fp_gain,
                    f"{shot_name}:actor({actor_name}).falling_props",
                )

            # 4g. Inspect actor.hit_reaction -> hurt_grunt_recoil at t0
            for hr_spec in _iter_specs(_get_field(actor, "hit_reaction", None)):
                hr_t0, _, _ = _extract_time_window(hr_spec, dur, default_t0=min(0.20, dur * 0.20))
                hr_gain = _extract_spec_gain(hr_spec, 0.80)
                _add_cue(
                    t_start + hr_t0,
                    "hurt_grunt_recoil",
                    hr_gain,
                    f"{shot_name}:actor({actor_name}).hit_reaction={_describe_spec_mode(hr_spec) or 'hit'}",
                )

            # 4h. Inspect actor.defeat_anim -> prop_clatter_drop or hurt_grunt_recoil at t0 + 0.5*(t1-t0)
            for da_spec in _iter_specs(_get_field(actor, "defeat_anim", None)):
                da_t0, da_t1, _ = _extract_time_window(da_spec, dur, default_t0=0.0, default_t1=dur)
                da_mid = da_t0 + 0.5 * (da_t1 - da_t0)
                da_desc = _describe_spec_mode(da_spec)
                has_drop_flag = bool(_get_field(da_spec, "drop_prop", False) or _get_field(da_spec, "drop_crown", False))
                drop_tokens = ("drop", "fall", "collapse", "crown", "prop", "weapon", "kneel", "down", "slump", "topple")
                if has_drop_flag or any(tok in da_desc for tok in drop_tokens):
                    da_sfx, da_default_gain = "prop_clatter_drop", 0.80
                else:
                    da_sfx, da_default_gain = "hurt_grunt_recoil", 0.82
                da_gain = _extract_spec_gain(da_spec, da_default_gain)
                _add_cue(
                    t_start + da_mid,
                    da_sfx,
                    da_gain,
                    f"{shot_name}:actor({actor_name}).defeat_anim={da_desc or 'defeat'}",
                )

            # 4i. Inspect actor.arm_control -> blade_slash_whoosh / fist_punch_impact / arrow_multiply_swarm
            for ac_spec in _iter_specs(_get_field(actor, "arm_control", None)):
                ac_desc = _describe_spec_mode(ac_spec)
                if ac_desc in ("idle", "rest", "neutral", "none", "relaxed"):
                    continue
                ac_t0, _, has_ac_t0 = _extract_time_window(ac_spec, dur, default_t0=dur * 0.35)
                if any(tok in ac_desc for tok in ("arrow", "bow", "archery", "volley", "shoot", "quiver", "nock")):
                    ac_sfx, ac_default_gain = "arrow_multiply_swarm", 0.82
                elif any(tok in ac_desc for tok in ("fist", "punch", "palm", "grapple", "bare", "malla", "jab", "uppercut", "hook", "brawl", "unarmed")):
                    ac_sfx, ac_default_gain = "fist_punch_impact", 0.80
                elif "kick" in ac_desc:
                    ac_sfx, ac_default_gain = "kick_whoosh_impact", 0.82
                else:
                    ac_sfx, ac_default_gain = "blade_slash_whoosh", 0.80
                ac_gain = _extract_spec_gain(ac_spec, ac_default_gain)
                _add_cue(
                    t_start + (ac_t0 if has_ac_t0 else dur * 0.35),
                    ac_sfx,
                    ac_gain,
                    f"{shot_name}:actor({actor_name}).arm_control={ac_desc or 'combat'}",
                )

            # 4j. Also support actor.arrow_volley if attached to actor instead of shot
            for aav_spec in _iter_specs(_get_field(actor, "arrow_volley", None)):
                aav_t0, _, _ = _extract_time_window(aav_spec, dur, default_t0=min(0.15, dur * 0.12))
                aav_gain = _extract_spec_gain(aav_spec, 0.84)
                _add_cue(
                    t_start + aav_t0,
                    "arrow_multiply_swarm",
                    aav_gain,
                    f"{shot_name}:actor({actor_name}).arrow_volley",
                )

        t_start += max(0.0, dur)

    cues.sort(key=lambda c: (c["time"], c["sfx"]))
    return cues


# ---------------------------------------------------------------------------
# Multi-Track WAV Loader, Resampler & Episode Audio Mixer
# ---------------------------------------------------------------------------

def _resample_linear(samples: List[float], in_sr: int, out_sr: int) -> List[float]:
    if not samples or in_sr == out_sr:
        return list(samples)
    out_len = max(1, int(round(len(samples) * float(out_sr) / float(in_sr))))
    if out_len == 1:
        return [samples[0]]
    ratio = float(in_sr) / float(out_sr)
    n_in = len(samples)
    out = [0.0] * out_len
    for i in range(out_len):
        pos = i * ratio
        idx = int(pos)
        frac = pos - idx
        if idx >= n_in - 1:
            out[i] = samples[n_in - 1]
        else:
            out[i] = samples[idx] * (1.0 - frac) + samples[idx + 1] * frac
    return out


def _load_wav_mono(path: str, target_sr: int) -> List[float]:
    """Load an 8/16/24/32-bit mono or multi-channel PCM WAV as mono float [-1, 1] at target_sr."""
    try:
        with wave.open(path, "rb") as wf:
            nch = wf.getnchannels()
            sw = wf.getsampwidth()
            in_sr = wf.getframerate()
            nframes = wf.getnframes()
            raw = wf.readframes(nframes)
    except (wave.Error, EOFError, OSError):
        return []

    if nframes <= 0 or not raw or nch <= 0 or sw <= 0 or in_sr <= 0 or target_sr <= 0:
        return []

    frame_bytes = nch * sw
    actual_frames = min(nframes, len(raw) // frame_bytes)
    if actual_frames <= 0:
        return []
    nframes = actual_frames
    raw = raw[: nframes * frame_bytes]

    mono = [0.0] * nframes
    inv_ch = 1.0 / max(1, nch)

    if sw == 2:
        total_vals = nframes * nch
        unpacked = struct.unpack(f"<{total_vals}h", raw)
        inv_scale = 1.0 / 32768.0
        if nch == 1:
            for i in range(nframes):
                mono[i] = unpacked[i] * inv_scale
        else:
            for i in range(nframes):
                base = i * nch
                s = 0.0
                for c in range(nch):
                    s += unpacked[base + c]
                mono[i] = s * inv_ch * inv_scale
    elif sw == 1:
        inv_scale = 1.0 / 128.0
        for i in range(nframes):
            base = i * nch
            s = 0.0
            for c in range(nch):
                s += raw[base + c] - 128
            mono[i] = s * inv_ch * inv_scale
    elif sw == 3:
        inv_scale = 1.0 / 8388608.0
        step = 3 * nch
        for i in range(nframes):
            base = i * step
            s = 0.0
            for c in range(nch):
                o = base + c * 3
                val = raw[o] | (raw[o + 1] << 8) | (raw[o + 2] << 16)
                if val & 0x800000:
                    val -= 0x1000000
                s += val
            mono[i] = s * inv_ch * inv_scale
    elif sw == 4:
        total_vals = nframes * nch
        unpacked = struct.unpack(f"<{total_vals}i", raw)
        inv_scale = 1.0 / 2147483648.0
        for i in range(nframes):
            base = i * nch
            s = 0.0
            for c in range(nch):
                s += unpacked[base + c]
            mono[i] = s * inv_ch * inv_scale
    else:
        raise ValueError(f"Unsupported WAV sample width: {sw} bytes in '{path}'.")

    if in_sr != target_sr:
        return _resample_linear(mono, in_sr, target_sr)
    return mono


def mix_episode_audio(
    out_wav: str,
    total_duration_s: float,
    *,
    narration_wav: Optional[str] = None,
    bgm_wav: Optional[str] = None,
    sfx_cues: Optional[Sequence[Dict[str, Any]]] = None,
    narration_gain: float = 1.0,
    bgm_gain: float = 0.18,
    sfx_gain: float = 0.65,
    sr: int = DEFAULT_SAMPLE_RATE,
) -> str:
    """Mix narration + looped/trimmed BGM + timestamped SFX cues into a 16-bit mono WAV.

    Applies a gentle ``math.tanh`` soft-limiter so the master bus never clips digitally.
    """
    if isinstance(total_duration_s, bool):
        raise ValueError("total_duration_s must be a positive finite number.")
    try:
        total_dur = float(total_duration_s)
    except (TypeError, ValueError) as exc:
        raise ValueError("total_duration_s must be a positive finite number.") from exc
    if not math.isfinite(total_dur) or total_dur <= 0.0:
        raise ValueError("total_duration_s must be a positive finite number.")
    if isinstance(sr, bool) or not isinstance(sr, (int, float)) or not math.isfinite(sr) or int(sr) < 1:
        raise ValueError("Sample rate sr must be a positive finite number (>= 1).")
    sr = int(sr)

    n_total = max(1, int(round(total_dur * sr)))
    mix_buf = [0.0] * n_total

    ng_parsed = _safe_float(narration_gain, 1.0)
    ng = max(0.0, 1.0 if ng_parsed is None else ng_parsed)
    bg_parsed = _safe_float(bgm_gain, 0.25)
    bg = max(0.0, 0.25 if bg_parsed is None else bg_parsed)
    sg_parsed = _safe_float(sfx_gain, 0.65)
    sg_master = max(0.0, 0.65 if sg_parsed is None else sg_parsed)

    # 1. Narration stem (trimmed to total_duration_s)
    if narration_wav:
        narr = _load_wav_mono(narration_wav, sr)
        n_copy = min(n_total, len(narr))
        for i in range(n_copy):
            mix_buf[i] += narr[i] * ng

    # 2. BGM stem (looped seamlessly if shorter, trimmed with gentle fade-out at episode end)
    if bgm_wav:
        bgm = _load_wav_mono(bgm_wav, sr)
        bgm_len = len(bgm)
        if bgm_len > 0:
            fade_out_n = min(n_total // 4, int(0.35 * sr))
            loop_xfade = min(bgm_len // 8, int(0.025 * sr))
            for i in range(n_total):
                pos = i % bgm_len
                sample = bgm[pos]
                # Soften loop seam when looping
                if i >= bgm_len and loop_xfade > 1 and pos < loop_xfade:
                    w = pos / float(loop_xfade)
                    sample = sample * w + bgm[bgm_len - loop_xfade + pos] * (1.0 - w)
                # Gentle episode tail fade-out
                rem = n_total - 1 - i
                if fade_out_n > 0 and rem < fade_out_n:
                    sample *= rem / float(fade_out_n)
                mix_buf[i] += sample * bg

    # 3. Timestamped SFX cues (cached per (sfx_name, duration_s))
    if sfx_cues:
        sfx_cache: Dict[Tuple[str, Optional[float]], List[float]] = {}
        for cue in sfx_cues:
            if not isinstance(cue, dict):
                continue
            sfx_name = cue.get("sfx")
            if not isinstance(sfx_name, str) or not sfx_name or sfx_name not in SFX_LIBRARY:
                continue
            if "time" in cue and cue["time"] is not None:
                raw_t = cue["time"]
            elif "start_s" in cue and cue["start_s"] is not None:
                raw_t = cue["start_s"]
            else:
                raw_t = 0.0
            if "gain" in cue and cue["gain"] is not None:
                raw_g = cue["gain"]
            elif "volume" in cue and cue["volume"] is not None:
                raw_g = cue["volume"]
            else:
                raw_g = 1.0
            if isinstance(raw_t, bool) or isinstance(raw_g, bool):
                continue
            try:
                cue_time = float(raw_t)
                raw_gain_f = float(raw_g)
            except (TypeError, ValueError):
                continue
            if not math.isfinite(cue_time) or not math.isfinite(raw_gain_f):
                continue
            safe_raw_g = min(1e6, max(0.0, raw_gain_f))
            safe_sg = min(1e6, max(0.0, sg_master))
            cue_gain = min(100.0, safe_raw_g * safe_sg)
            cue_dur = cue.get("duration", None)
            if cue_dur is not None:
                if isinstance(cue_dur, bool):
                    continue
                try:
                    cue_dur = float(cue_dur)
                except (TypeError, ValueError):
                    continue
                if not math.isfinite(cue_dur) or cue_dur <= 0.0:
                    continue
            cache_key = (sfx_name, cue_dur)
            if cache_key not in sfx_cache:
                sfx_cache[cache_key] = synthesize_sfx(sfx_name, duration_s=cue_dur, sr=sr, gain=1.0)
            sfx_samples = sfx_cache[cache_key]
            start_idx = int(round(cue_time * sr))
            if start_idx >= n_total:
                continue
            src_offset = 0
            if start_idx < 0:
                src_offset = -start_idx
                start_idx = 0
            count = min(len(sfx_samples) - src_offset, n_total - start_idx)
            for k in range(max(0, count)):
                mix_buf[start_idx + k] += sfx_samples[src_offset + k] * cue_gain

    # 4. Gentle math.tanh soft-limiter (zero digital clipping, preserves natural dynamics)
    limited = [0.0] * n_total
    for i, x in enumerate(mix_buf):
        if not math.isfinite(x):
            limited[i] = 0.0
        else:
            limited[i] = _clamp(0.95 * math.tanh(x), -0.98, 0.98)

    return _write_mono_wav_16bit(limited, out_wav, sr)
