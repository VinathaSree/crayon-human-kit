"""Kit v131.0.0 — Typed 4-Level Episode DSL (Pydantic v2).

Hierarchy:
    EpisodeSpec -> SceneSpec -> ShotSpec -> BeatKeyframe

All models enforce ``ConfigDict(extra="forbid")`` so unknown fields fail
loudly before reaching downstream rendering or timeline assembly.
"""

from __future__ import annotations

import inspect
import math
from typing import Any, Dict, List, Literal, Optional, Tuple, Union

from pydantic import BaseModel, ConfigDict, Field, field_validator

import episode_studio
import multiplane_camera_compositor as mcc

PropState = Literal["intact", "damaged", "shattered", "holstered", "dropped"]
CadenceValue = Union[Literal["1s", "2s", "3s", "hold"], Literal[1, 2, 3]]
ScreenSide = Literal["left", "right", "center"]
GazeDir = Literal[-1, 0, 1]
VfxWindowEntry = Union[Tuple[float, List[str]], Tuple[float, float, List[str]]]


def _normalize_facing(value: Any) -> Optional[int]:
    """Normalize actor facing direction: 'left'/-1 -> -1, 'right'/1 -> 1, None -> None."""
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError(f"Invalid facing value {value!r}; expected 'left'/'right' or -1/1")
    if isinstance(value, int):
        if value in (-1, 1):
            return value
        raise ValueError(f"Invalid facing integer {value!r}; expected -1 or 1")
    if isinstance(value, str):
        key = value.strip().lower()
        if key in ("left", "-1"):
            return -1
        if key in ("right", "1", "+1"):
            return 1
        raise ValueError(f"Invalid facing string {value!r}; expected 'left'/'right' or '-1'/'1'")
    raise ValueError(f"Invalid facing value {value!r}; expected 'left'/'right' or -1/1")


class BeatKeyframe(BaseModel):
    """Single timing beat / keyframe inside a shot."""

    model_config = ConfigDict(extra="forbid")

    t_s: float = Field(default=0.0, ge=0.0)
    pose_clip: str = Field(default="living_breathing_idle", min_length=1)
    emotion: str = Field(default="determined", min_length=1)
    hold: Optional[str] = None
    speaking: bool = False
    mouth_viseme: Optional[str] = None
    vfx_tokens: List[str] = Field(default_factory=list)


class ActorPlacement(BaseModel):
    """Spatial placement, screen direction, eyeline, and wardrobe for an actor."""

    model_config = ConfigDict(extra="forbid")

    actor_id: str = Field(..., min_length=1)

    @field_validator("actor_id")
    @classmethod
    def _validate_actor_id(cls, value: str) -> str:
        if not str(value or "").strip():
            raise ValueError("actor_id must be a non-empty, non-whitespace string")
        return value
    xy: Optional[Tuple[float, float]] = None
    end_xy: Optional[Tuple[float, float]] = None
    center_x_norm: Optional[float] = None
    scale: float = 1.0
    screen_side: Optional[ScreenSide] = None
    gaze_dir: Optional[GazeDir] = None
    facing: Optional[Union[int, str]] = None
    costume: Optional[str] = None
    held_prop: Optional[str] = None

    @field_validator("facing", mode="before")
    @classmethod
    def _validate_facing(cls, value: Any) -> Optional[int]:
        return _normalize_facing(value)


class CameraSpec(BaseModel):
    """Camera framing, 180-degree axis metadata, and multiplane move parameters."""

    model_config = ConfigDict(extra="forbid")

    framing: str = Field(default="MS", min_length=1)
    view: str = Field(default="3/4", min_length=1)
    axis_side: Optional[str] = None
    intentional_axis_cross: bool = False
    is_neutral_cutaway: bool = False
    camera_preset: Optional[str] = None
    pan_start_xy: Tuple[float, float] = (-24.0, 0.0)
    pan_end_xy: Tuple[float, float] = (26.0, -6.0)
    zoom_start: float = 1.02
    zoom_end: float = 1.12
    roll_start_deg: float = 0.0
    roll_end_deg: float = 0.0
    pitch_start_deg: float = 0.0
    pitch_end_deg: float = 0.0
    handheld_amp_px: float = 1.5
    focus_z_start: float = 0.50
    focus_z_end: float = 0.50


class ShotSpec(BaseModel):
    """Atomic editorial cut with optional scene-inherited visual and world state."""

    model_config = ConfigDict(extra="forbid")

    shot_id: str = Field(..., min_length=1)
    duration_s: float
    cadence: CadenceValue = "2s"
    primary_actor: ActorPlacement
    secondary_actor: Optional[ActorPlacement] = None
    camera: CameraSpec = Field(default_factory=CameraSpec)
    beats: List[BeatKeyframe] = Field(default_factory=list)
    subtitle: str = ""
    color_script: Optional[str] = None
    env_preset: Optional[str] = None
    crowd_preset: Optional[str] = None
    rain_intensity: Optional[float] = None
    ground_y_px: Optional[int] = None
    locomotion_mode: str = "auto"
    creature_kind: Optional[str] = None
    creature_track: Optional[str] = None
    creature_xy: Tuple[float, float] = (320.0, 120.0)
    creature_end_xy: Optional[Tuple[float, float]] = None
    creature_facing: int = 1
    rider_on_mount: bool = False
    prop_state_updates: Dict[str, PropState] = Field(default_factory=dict)
    state_reset_reason: Optional[str] = None

    # Kit v119-v123 & Autonomous QA-Repair fields (backward-compatible defaults)
    satsuei_preset: Optional[str] = None
    style_profile: str = "warm_crayon"
    head_yaw_start_deg: float = 0.0
    head_yaw_end_deg: float = 0.0
    head_pitch_deg: float = 0.0
    actor2_clip: Optional[str] = None
    actor2_emotion: Optional[str] = None
    transition_out: str = "hard_cut"
    palette_safe_clamp: bool = True
    audio_gain_db: float = 0.0
    qa_repair_attempt: int = 0

    # Kit v131.0.0: Combat timeline, FX presets, facing, and multi-actor framing fields
    combat_tl: Optional[Dict[str, Any]] = None
    mountain_glow_prop: bool = False
    one_hand_mountain_lift: bool = False
    halahala_poison_fx: bool = False
    neelakantha_glow: bool = False
    transition_dur_s: float = 0.25
    proportion_mode: str = "storybook"
    actor_facing: Optional[Union[int, str]] = None
    actor2_facing: Optional[Union[int, str]] = None
    view2: Optional[str] = None
    particle_presets: List[str] = Field(default_factory=list)
    ambience_preset: Optional[str] = None
    actor_fx_stack: List[str] = Field(default_factory=list)
    vfx_windows: Optional[List[VfxWindowEntry]] = None

    # Kit v133.0.0: Secondary speaking, airborne lock, actor raster size, and shot-level costume override
    speaking2: bool = False
    allow_airborne: Optional[bool] = None
    actor_size: int = 580
    costume: Optional[str] = None

    # Kit v134.0.0: Normalized center placement, locomotion center travel, and lighting preset
    actor_center_x_norm: Optional[float] = None
    actor2_center_x_norm: Optional[float] = None
    locomotion_center_travel: bool = True
    lighting_preset: Optional[str] = None

    # Kit v143.0.0: Full ShotBeat parity (creature_center_x_norm, flagship Ratha theming, wind, mouth_viseme, costume2)
    creature_center_x_norm: Optional[float] = None
    chariot_faction: str = "pandava_gold"
    chariot_horses: int = 4
    chariot_banner_emblem: Optional[str] = None
    wind: Optional[Any] = None
    mouth_viseme: Optional[str] = None
    costume2: Optional[str] = None

    # Kit v144-v146: VFX origin anchors, secondary actor head-turn & FX stack parity
    vfx_origins: Optional[Dict[str, Any]] = None
    head2_yaw_start_deg: float = 0.0
    head2_yaw_end_deg: float = 0.0
    head2_pitch_deg: float = 0.0
    actor2_fx_stack: Optional[List[Any]] = None

    @field_validator("shot_id")
    @classmethod
    def _validate_shot_id(cls, value: str) -> str:
        if not str(value or "").strip():
            raise ValueError("shot_id must be a non-empty, non-whitespace string")
        return value

    @field_validator("duration_s")
    @classmethod
    def _validate_duration_s(cls, value: float) -> float:
        v = float(value)
        if not math.isfinite(v):
            raise ValueError(f"duration_s must be finite (got {value})")
        return v

    @field_validator("actor_facing", "actor2_facing", mode="before")
    @classmethod
    def _validate_actor_facing(cls, value: Any) -> Optional[int]:
        return _normalize_facing(value)


class SceneSpec(BaseModel):
    """Scene-level defaults inherited by child shots."""

    model_config = ConfigDict(extra="forbid")

    scene_id: str = Field(..., min_length=1)
    color_script: str = "suryodaya_golden_sunrise"
    env_preset: Optional[str] = None
    crowd_preset: Optional[str] = None
    rain_intensity: float = 0.0
    ground_y_px: int = 588
    default_axis_side: str = "A"
    costumes: Dict[str, str] = Field(default_factory=dict)
    initial_prop_states: Dict[str, PropState] = Field(default_factory=dict)
    shots: List[ShotSpec] = Field(default_factory=list)


class EpisodeSpec(BaseModel):
    """Top-level typed episode specification."""

    model_config = ConfigDict(extra="forbid")

    episode_id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    fps: int = Field(default=24, gt=0)
    resolution: Tuple[int, int] = (1280, 720)
    cast_hashes: Dict[str, str] = Field(default_factory=dict)
    scenes: List[SceneSpec] = Field(default_factory=list)


def resolve_shot_spec(scene: SceneSpec, shot: ShotSpec) -> ShotSpec:
    """Return a resolved copy of ``shot`` inheriting unset fields from ``scene``.

    Inherited fields:
    - ``color_script``, ``env_preset``, ``crowd_preset``, ``rain_intensity``, ``ground_y_px``
    - ``camera.axis_side`` (from ``scene.default_axis_side``)
    - ``primary_actor.costume`` and ``secondary_actor.costume`` (from ``scene.costumes``)
    """
    resolved_camera = shot.camera.model_copy(
        update={
            "axis_side": (
                shot.camera.axis_side
                if shot.camera.axis_side is not None
                else scene.default_axis_side
            )
        }
    )

    resolved_primary = shot.primary_actor.model_copy(
        update={
            "costume": (
                shot.primary_actor.costume
                if shot.primary_actor.costume is not None
                else scene.costumes.get(shot.primary_actor.actor_id)
            )
        }
    )

    resolved_secondary: Optional[ActorPlacement] = None
    if shot.secondary_actor is not None:
        resolved_secondary = shot.secondary_actor.model_copy(
            update={
                "costume": (
                    shot.secondary_actor.costume
                    if shot.secondary_actor.costume is not None
                    else scene.costumes.get(shot.secondary_actor.actor_id)
                )
            }
        )

    return shot.model_copy(
        update={
            "color_script": (
                shot.color_script
                if shot.color_script is not None
                else scene.color_script
            ),
            "env_preset": (
                shot.env_preset if shot.env_preset is not None else scene.env_preset
            ),
            "crowd_preset": (
                shot.crowd_preset
                if shot.crowd_preset is not None
                else scene.crowd_preset
            ),
            "rain_intensity": (
                shot.rain_intensity
                if shot.rain_intensity is not None
                else scene.rain_intensity
            ),
            "ground_y_px": (
                shot.ground_y_px if shot.ground_y_px is not None else scene.ground_y_px
            ),
            "camera": resolved_camera,
            "primary_actor": resolved_primary,
            "secondary_actor": resolved_secondary,
        }
    )


def _to_int_xy(xy: Tuple[float, float]) -> Tuple[int, int]:
    return (int(round(xy[0])), int(round(xy[1])))


def _shot_beat_supports_field(field_name: str) -> bool:
    """Safely inspect whether ``episode_studio.ShotBeat`` accepts ``field_name``."""
    dc_fields = getattr(episode_studio.ShotBeat, "__dataclass_fields__", None)
    if dc_fields is not None:
        return field_name in dc_fields
    try:
        sig = inspect.signature(episode_studio.ShotBeat)
        return field_name in sig.parameters
    except (TypeError, ValueError):
        return hasattr(episode_studio.ShotBeat, field_name)


def _build_combat_timeline(combat_tl_cfg: Optional[Dict[str, Any]]) -> Any:
    """Safely construct ``sakuga_combat_vfx.CombatBeatTimeline`` from a dict."""
    if not combat_tl_cfg or not isinstance(combat_tl_cfg, dict):
        return None
    try:
        import sakuga_combat_vfx as scv

        cls = getattr(scv, "CombatBeatTimeline", None)
        if cls is None:
            return None
        dc_fields = getattr(cls, "__dataclass_fields__", None) or {}
        tuple_fields = {"anticipation_s", "strike_s", "impact_xy"}
        int_fields = {"hit_stop_frames", "flash_frames"}
        float_fields = {"impact_t_s", "follow_through_s"}
        clean_kwargs: Dict[str, Any] = {}
        for k, v in combat_tl_cfg.items():
            if dc_fields and k not in dc_fields:
                continue
            if k in tuple_fields and isinstance(v, (list, tuple)) and len(v) == 2:
                clean_kwargs[k] = (float(v[0]), float(v[1]))
            elif k in int_fields:
                clean_kwargs[k] = int(v)
            elif k in float_fields:
                clean_kwargs[k] = float(v)
            else:
                clean_kwargs[k] = v
        return cls(**clean_kwargs)
    except Exception:
        return None


def compile_shot_beats_timeline(spec: ShotSpec) -> List[Dict[str, Any]]:
    """Compile ALL beats in ``spec.beats`` into an ordered, non-dropping timeline list.

    Each entry contains ``t_start``, ``t_end``, ``clip``, ``emotion``, ``hold``,
    ``speaking``, ``mouth_viseme``, and ``vfx_tokens``.
    """
    if not spec.beats:
        return []
    dur = max(0.0, float(spec.duration_s))
    # Stable sort by t_s preserves authored order for ties while ensuring monotonic windows
    ordered = sorted(spec.beats, key=lambda b: float(b.t_s))
    timeline: List[Dict[str, Any]] = []
    n = len(ordered)
    for idx, beat in enumerate(ordered):
        t_start = max(0.0, min(dur, float(beat.t_s)))
        if idx + 1 < n:
            next_t = max(0.0, min(dur, float(ordered[idx + 1].t_s)))
            t_end = max(t_start, next_t)
        else:
            t_end = max(t_start, dur)
        hold_val = beat.hold if beat.hold is not None else spec.primary_actor.held_prop
        viseme_val = beat.mouth_viseme if beat.mouth_viseme is not None else spec.mouth_viseme
        vfx_tokens = [str(tok) for tok in beat.vfx_tokens if str(tok).strip()]
        timeline.append(
            {
                "t_start": t_start,
                "t_end": t_end,
                "clip": beat.pose_clip,
                "emotion": beat.emotion,
                "hold": hold_val,
                "speaking": bool(beat.speaking),
                "mouth_viseme": viseme_val,
                "vfx_tokens": vfx_tokens,
            }
        )
    return timeline


def shot_spec_to_shot_beat(
    resolved: ShotSpec, scene: SceneSpec
) -> episode_studio.ShotBeat:
    """Convert a (resolved) ``ShotSpec`` and its parent ``SceneSpec`` into a live
    ``episode_studio.ShotBeat`` with exact field names and types.
    """
    eff = resolve_shot_spec(scene, resolved)

    vfx_windows: List[VfxWindowEntry] = []
    if eff.vfx_windows is not None:
        for entry in eff.vfx_windows:
            if len(entry) == 3:
                vfx_windows.append(
                    (float(entry[0]), float(entry[1]), [str(tok) for tok in entry[2] if str(tok).strip()])
                )
            elif len(entry) == 2:
                vfx_windows.append(
                    (float(entry[0]), [str(tok) for tok in entry[1] if str(tok).strip()])
                )
    if eff.beats:
        first_beat = eff.beats[0]
        clip = first_beat.pose_clip
        emotion = first_beat.emotion
        hold = first_beat.hold
        mouth_viseme: Optional[str] = first_beat.mouth_viseme
        speaking = any(beat.speaking for beat in eff.beats)
        seen_vfx: set[str] = set()
        merged_vfx: List[str] = []
        for beat in eff.beats:
            beat_tokens = [str(token) for token in beat.vfx_tokens if token]
            if beat_tokens and eff.vfx_windows is None:
                vfx_windows.append((float(beat.t_s), beat_tokens))
            for token in beat_tokens:
                if token not in seen_vfx:
                    seen_vfx.add(token)
                    merged_vfx.append(token)
        vfx_fx: Optional[List[str]] = merged_vfx if merged_vfx else None
    else:
        clip = "living_breathing_idle"
        emotion = "determined"
        hold = None
        mouth_viseme = None
        speaking = False
        vfx_fx = None

    if hold is None and eff.primary_actor.held_prop is not None:
        hold = eff.primary_actor.held_prop

    cam = eff.camera
    preset_cfg: Optional[Dict[str, object]] = None
    if cam.camera_preset is not None:
        preset_key = str(cam.camera_preset).strip().upper()
        if preset_key in mcc.CAMERA_GRAMMAR_PRESETS:
            preset_cfg = mcc.resolve_camera_grammar_preset(
                preset_key, duration_s=float(eff.duration_s)
            )

    explicit_cam_fields = set(resolved.camera.model_fields_set)

    def _cam_val(field_name: str):
        if preset_cfg is not None and field_name not in explicit_cam_fields and field_name in preset_cfg:
            return preset_cfg[field_name]
        return getattr(cam, field_name)

    pan_start = _cam_val("pan_start_xy")
    pan_end = _cam_val("pan_end_xy")
    cam_move = mcc.CameraMoveV101(
        pan_start_xy=(float(pan_start[0]), float(pan_start[1])),
        pan_end_xy=(float(pan_end[0]), float(pan_end[1])),
        zoom_start=float(_cam_val("zoom_start")),
        zoom_end=float(_cam_val("zoom_end")),
        roll_start_deg=float(_cam_val("roll_start_deg")),
        roll_end_deg=float(_cam_val("roll_end_deg")),
        handheld_amp_px=float(_cam_val("handheld_amp_px")),
        focus_z_start=float(_cam_val("focus_z_start")),
        focus_z_end=float(_cam_val("focus_z_end")),
        pitch_start_deg=float(_cam_val("pitch_start_deg")),
        pitch_end_deg=float(_cam_val("pitch_end_deg")),
    )

    sec = eff.secondary_actor
    actor_facing = (
        _normalize_facing(eff.actor_facing)
        if eff.actor_facing is not None
        else _normalize_facing(eff.primary_actor.facing)
    )
    actor2_facing = (
        _normalize_facing(eff.actor2_facing)
        if eff.actor2_facing is not None
        else (_normalize_facing(sec.facing) if sec is not None else None)
    )
    combat_tl_obj = _build_combat_timeline(eff.combat_tl)

    beat_kwargs: Dict[str, Any] = dict(
        shot_id=eff.shot_id,
        duration_s=float(eff.duration_s),
        actor=eff.primary_actor.actor_id,
        clip=clip,
        view=cam.view,
        emotion=emotion,
        hold=hold,
        speaking=speaking,
        actor_xy=_to_int_xy(eff.primary_actor.xy) if eff.primary_actor.xy is not None else (350, 70),
        framing=cam.framing,
        actor_scale=float(eff.primary_actor.scale),
        actor2_scale=float(sec.scale) if sec is not None else 1.0,
        ground_y_px=int(eff.ground_y_px if eff.ground_y_px is not None else scene.ground_y_px),
        locomotion_mode=eff.locomotion_mode,
        actor_end_xy=(
            _to_int_xy(eff.primary_actor.end_xy)
            if eff.primary_actor.end_xy is not None
            else None
        ),
        actor2_end_xy=(
            _to_int_xy(sec.end_xy)
            if (sec is not None and sec.end_xy is not None)
            else None
        ),
        creature_end_xy=(
            _to_int_xy(eff.creature_end_xy)
            if eff.creature_end_xy is not None
            else None
        ),
        actor2=sec.actor_id if sec is not None else None,
        clip2=eff.actor2_clip,
        emotion2=eff.actor2_emotion if eff.actor2_emotion is not None else "determined",
        hold2=sec.held_prop if sec is not None else None,
        actor2_xy=_to_int_xy(sec.xy) if (sec is not None and sec.xy is not None) else (650, 70),
        creature_kind=eff.creature_kind,
        creature_track=eff.creature_track,
        creature_xy=_to_int_xy(eff.creature_xy),
        creature_facing=int(eff.creature_facing),
        rider_on_mount=bool(eff.rider_on_mount),
        color_script=eff.color_script if eff.color_script is not None else scene.color_script,
        crowd_preset=eff.crowd_preset,
        env_preset=eff.env_preset,
        rain_intensity=float(
            eff.rain_intensity if eff.rain_intensity is not None else scene.rain_intensity
        ),
        cam_move=cam_move,
        vfx_fx=vfx_fx,
        subtitle=eff.subtitle,
        satsuei_preset=eff.satsuei_preset,
        head_yaw_start_deg=float(eff.head_yaw_start_deg),
        head_yaw_end_deg=float(eff.head_yaw_end_deg),
        head_pitch_deg=float(eff.head_pitch_deg),
        camera_preset=cam.camera_preset,
        transition_out=eff.transition_out,
        transition_dur_s=float(eff.transition_dur_s),
        proportion_mode=eff.proportion_mode,
        actor_facing=actor_facing,
        actor2_facing=actor2_facing,
        view2=eff.view2,
        particle_presets=list(eff.particle_presets),
        ambience_preset=eff.ambience_preset,
        actor_fx_stack=list(eff.actor_fx_stack),
        mountain_glow_prop=bool(eff.mountain_glow_prop),
        one_hand_mountain_lift=bool(eff.one_hand_mountain_lift),
        halahala_poison_fx=bool(eff.halahala_poison_fx),
        neelakantha_glow=bool(eff.neelakantha_glow),
        combat_tl=combat_tl_obj,
        speaking2=bool(eff.speaking2),
        allow_airborne=eff.allow_airborne,
        actor_size=int(eff.actor_size),
        cadence=eff.cadence,
        palette_safe_clamp=bool(eff.palette_safe_clamp),
        audio_gain_db=float(eff.audio_gain_db),
        costume=(eff.costume if eff.costume is not None else eff.primary_actor.costume),
        actor_center_x_norm=(
            eff.actor_center_x_norm
            if eff.actor_center_x_norm is not None
            else eff.primary_actor.center_x_norm
        ),
        actor2_center_x_norm=(
            eff.actor2_center_x_norm
            if eff.actor2_center_x_norm is not None
            else (sec.center_x_norm if sec is not None else None)
        ),
        locomotion_center_travel=bool(eff.locomotion_center_travel),
        lighting_preset=eff.lighting_preset,
        creature_center_x_norm=eff.creature_center_x_norm,
        chariot_faction=eff.chariot_faction,
        chariot_horses=int(eff.chariot_horses),
        chariot_banner_emblem=eff.chariot_banner_emblem,
        wind=eff.wind,
        costume2=(eff.costume2 if eff.costume2 is not None else (sec.costume if sec is not None else None)),
        vfx_origins=eff.vfx_origins,
        head2_yaw_start_deg=float(eff.head2_yaw_start_deg),
        head2_yaw_end_deg=float(eff.head2_yaw_end_deg),
        head2_pitch_deg=float(eff.head2_pitch_deg),
        actor2_fx_stack=list(eff.actor2_fx_stack) if eff.actor2_fx_stack is not None else None,
    )
    _eff_viseme = eff.mouth_viseme if eff.mouth_viseme is not None else mouth_viseme
    if _eff_viseme is not None:
        beat_kwargs["mouth_viseme"] = _eff_viseme
    if vfx_windows:
        beat_kwargs["vfx_windows"] = vfx_windows

    # Kit v146.0.0 Wave 3B: Compile ALL beats (not just beats[0]) into structured timeline
    compiled_beats = compile_shot_beats_timeline(eff)
    if compiled_beats and (_shot_beat_supports_field("beats") or hasattr(episode_studio.ShotBeat, "beats")):
        beat_kwargs["beats"] = compiled_beats

    dc_fields = getattr(episode_studio.ShotBeat, "__dataclass_fields__", None)
    if dc_fields is not None:
        beat_kwargs = {k: v for k, v in beat_kwargs.items() if k in dc_fields}
    else:
        beat_kwargs = {k: v for k, v in beat_kwargs.items() if _shot_beat_supports_field(k)}

    return episode_studio.ShotBeat(**beat_kwargs)
