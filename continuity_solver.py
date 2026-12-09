"""Kit v115.0.0 — Pre-Render 180-Degree Continuity & State Solver.

Deterministically validates blocking, camera axis continuity, eyeline
direction, persistent prop states, and safe canvas bounds before rendering.
"""

from __future__ import annotations

from typing import Any, Dict, FrozenSet, List, Literal, Optional, Tuple

from pydantic import BaseModel, ConfigDict, Field

from anime_dsl import ActorPlacement, EpisodeSpec, SceneSpec, resolve_shot_spec

Severity = Literal["error", "warning"]

AXIS_180_VIOLATION = "AXIS_180_VIOLATION"
EYELINE_MISMATCH = "EYELINE_MISMATCH"
PROP_CONTINUITY_ERROR = "PROP_CONTINUITY_ERROR"
BOUNDS_OR_DURATION_ERROR = "BOUNDS_OR_DURATION_ERROR"

_SAFE_MARGIN_PX = 200.0


class ContinuityViolation(BaseModel):
    """Single deterministic continuity or bounds violation."""

    model_config = ConfigDict(extra="forbid")

    shot_id: str
    rule: str
    severity: Severity = "error"
    detail: str
    suggested_patch: Optional[Dict[str, Any]] = None


class ValidationReport(BaseModel):
    """Aggregated pre-render validation report for a scene or episode."""

    model_config = ConfigDict(extra="forbid")

    passed: bool
    violations: List[ContinuityViolation] = Field(default_factory=list)
    resolved_prop_states: Dict[str, str] = Field(default_factory=dict)


def _check_xy_bounds(
    xy: Tuple[float, float],
    width: int,
    height: int,
) -> bool:
    x, y = xy
    return (
        -_SAFE_MARGIN_PX <= x <= float(width) + _SAFE_MARGIN_PX
        and -_SAFE_MARGIN_PX <= y <= float(height) + _SAFE_MARGIN_PX
    )


def _check_actor_eyeline(
    shot_id: str,
    role: str,
    actor: ActorPlacement,
    violations: List[ContinuityViolation],
) -> None:
    if actor.screen_side is None or actor.gaze_dir is None:
        return
    if actor.screen_side == "left" and actor.gaze_dir != 1:
        violations.append(
            ContinuityViolation(
                shot_id=shot_id,
                rule=EYELINE_MISMATCH,
                severity="error",
                detail=(
                    f"{role} '{actor.actor_id}' is on screen_side='left' "
                    f"but gaze_dir={actor.gaze_dir} (expected +1)."
                ),
                suggested_patch={role: {"gaze_dir": 1}},
            )
        )
    elif actor.screen_side == "right" and actor.gaze_dir != -1:
        violations.append(
            ContinuityViolation(
                shot_id=shot_id,
                rule=EYELINE_MISMATCH,
                severity="error",
                detail=(
                    f"{role} '{actor.actor_id}' is on screen_side='right' "
                    f"but gaze_dir={actor.gaze_dir} (expected -1)."
                ),
                suggested_patch={role: {"gaze_dir": -1}},
            )
        )


def _check_actor_bounds(
    shot_id: str,
    role: str,
    actor: ActorPlacement,
    width: int,
    height: int,
    violations: List[ContinuityViolation],
) -> None:
    if actor.scale <= 0:
        violations.append(
            ContinuityViolation(
                shot_id=shot_id,
                rule=BOUNDS_OR_DURATION_ERROR,
                severity="error",
                detail=f"{role} '{actor.actor_id}' has non-positive scale={actor.scale}.",
                suggested_patch={role: {"scale": 1.0}},
            )
        )
    if not _check_xy_bounds(actor.xy, width, height):
        clamped_x = min(max(actor.xy[0], -_SAFE_MARGIN_PX), float(width) + _SAFE_MARGIN_PX)
        clamped_y = min(max(actor.xy[1], -_SAFE_MARGIN_PX), float(height) + _SAFE_MARGIN_PX)
        violations.append(
            ContinuityViolation(
                shot_id=shot_id,
                rule=BOUNDS_OR_DURATION_ERROR,
                severity="error",
                detail=(
                    f"{role} '{actor.actor_id}' xy={actor.xy} is outside safe canvas "
                    f"bounds [-200, {width + 200}] x [-200, {height + 200}]."
                ),
                suggested_patch={role: {"xy": [clamped_x, clamped_y]}},
            )
        )
    if actor.end_xy is not None and not _check_xy_bounds(actor.end_xy, width, height):
        clamped_x = min(
            max(actor.end_xy[0], -_SAFE_MARGIN_PX), float(width) + _SAFE_MARGIN_PX
        )
        clamped_y = min(
            max(actor.end_xy[1], -_SAFE_MARGIN_PX), float(height) + _SAFE_MARGIN_PX
        )
        violations.append(
            ContinuityViolation(
                shot_id=shot_id,
                rule=BOUNDS_OR_DURATION_ERROR,
                severity="error",
                detail=(
                    f"{role} '{actor.actor_id}' end_xy={actor.end_xy} is outside safe canvas "
                    f"bounds [-200, {width + 200}] x [-200, {height + 200}]."
                ),
                suggested_patch={role: {"end_xy": [clamped_x, clamped_y]}},
            )
        )


def validate_scene_blocking(
    scene: SceneSpec,
    resolution: Tuple[int, int] = (1280, 720),
) -> ValidationReport:
    """Validate 180-degree axis, eyelines, prop continuity, and bounds for a scene."""
    width, height = resolution
    violations: List[ContinuityViolation] = []
    prop_states: Dict[str, str] = dict(scene.initial_prop_states)

    # 180-degree axis tracking state
    pair_axis: Dict[FrozenSet[str], str] = {}
    active_pair: Optional[FrozenSet[str]] = None
    active_axis: Optional[str] = None
    last_single_actor: Optional[str] = None
    last_single_axis: Optional[str] = None

    for raw_shot in scene.shots:
        shot = resolve_shot_spec(scene, raw_shot)
        sid = shot.shot_id

        # ------------------------------------------------------------------
        # 1. Safe Bounds & Duration Guard (BOUNDS_OR_DURATION_ERROR)
        # ------------------------------------------------------------------
        if shot.duration_s <= 0:
            violations.append(
                ContinuityViolation(
                    shot_id=sid,
                    rule=BOUNDS_OR_DURATION_ERROR,
                    severity="error",
                    detail=f"Shot duration_s={shot.duration_s} must be > 0.",
                    suggested_patch={"duration_s": 2.0},
                )
            )

        _check_actor_bounds(sid, "primary_actor", shot.primary_actor, width, height, violations)
        if shot.secondary_actor is not None:
            _check_actor_bounds(
                sid, "secondary_actor", shot.secondary_actor, width, height, violations
            )

        if shot.creature_kind is not None:
            if not _check_xy_bounds(shot.creature_xy, width, height):
                violations.append(
                    ContinuityViolation(
                        shot_id=sid,
                        rule=BOUNDS_OR_DURATION_ERROR,
                        severity="error",
                        detail=(
                            f"Creature '{shot.creature_kind}' creature_xy={shot.creature_xy} "
                            f"is outside safe canvas bounds [-200, {width + 200}] x [-200, {height + 200}]."
                        ),
                        suggested_patch={
                            "creature_xy": [
                                min(max(shot.creature_xy[0], -_SAFE_MARGIN_PX), float(width) + _SAFE_MARGIN_PX),
                                min(max(shot.creature_xy[1], -_SAFE_MARGIN_PX), float(height) + _SAFE_MARGIN_PX),
                            ]
                        },
                    )
                )
            if shot.creature_end_xy is not None and not _check_xy_bounds(
                shot.creature_end_xy, width, height
            ):
                violations.append(
                    ContinuityViolation(
                        shot_id=sid,
                        rule=BOUNDS_OR_DURATION_ERROR,
                        severity="error",
                        detail=(
                            f"Creature '{shot.creature_kind}' creature_end_xy={shot.creature_end_xy} "
                            f"is outside safe canvas bounds [-200, {width + 200}] x [-200, {height + 200}]."
                        ),
                        suggested_patch={
                            "creature_end_xy": [
                                min(max(shot.creature_end_xy[0], -_SAFE_MARGIN_PX), float(width) + _SAFE_MARGIN_PX),
                                min(max(shot.creature_end_xy[1], -_SAFE_MARGIN_PX), float(height) + _SAFE_MARGIN_PX),
                            ]
                        },
                    )
                )

        # ------------------------------------------------------------------
        # 2. 180-Degree Axis Check (AXIS_180_VIOLATION)
        # ------------------------------------------------------------------
        cam = shot.camera
        axis_side = cam.axis_side
        if cam.is_neutral_cutaway:
            # Neutral cutaway resets the line of action cleanly.
            pair_axis.clear()
            active_axis = None
            last_single_axis = None
        elif axis_side is not None:
            if shot.secondary_actor is not None:
                pair = frozenset({shot.primary_actor.actor_id, shot.secondary_actor.actor_id})
                prev_axis = pair_axis.get(pair)
                if prev_axis is not None and prev_axis != axis_side:
                    if cam.intentional_axis_cross:
                        pair_axis[pair] = axis_side
                        active_pair = pair
                        active_axis = axis_side
                    else:
                        pair_label = ", ".join(sorted(pair))
                        violations.append(
                            ContinuityViolation(
                                shot_id=sid,
                                rule=AXIS_180_VIOLATION,
                                severity="error",
                                detail=(
                                    f"Camera axis_side flipped from '{prev_axis}' to '{axis_side}' "
                                    f"for actor pair ({pair_label}) without intentional_axis_cross=True "
                                    "or an intervening neutral cutaway."
                                ),
                                suggested_patch={"camera": {"axis_side": prev_axis}},
                            )
                        )
                else:
                    pair_axis[pair] = axis_side
                    active_pair = pair
                    active_axis = axis_side
                last_single_actor = None
                last_single_axis = None
            else:
                actor_id = shot.primary_actor.actor_id
                if active_pair is not None and actor_id in active_pair and active_axis is not None:
                    if axis_side != active_axis:
                        if cam.intentional_axis_cross:
                            active_axis = axis_side
                            pair_axis[active_pair] = axis_side
                        else:
                            pair_label = ", ".join(sorted(active_pair))
                            violations.append(
                                ContinuityViolation(
                                    shot_id=sid,
                                    rule=AXIS_180_VIOLATION,
                                    severity="error",
                                    detail=(
                                        f"Shot-reverse-shot close-up of '{actor_id}' flipped "
                                        f"axis_side from '{active_axis}' to '{axis_side}' within "
                                        f"active pair ({pair_label}) without intentional_axis_cross=True "
                                        "or an intervening neutral cutaway."
                                    ),
                                    suggested_patch={"camera": {"axis_side": active_axis}},
                                )
                            )
                elif (
                    last_single_actor == actor_id
                    and last_single_axis is not None
                    and axis_side != last_single_axis
                ):
                    if cam.intentional_axis_cross:
                        last_single_axis = axis_side
                    else:
                        violations.append(
                            ContinuityViolation(
                                shot_id=sid,
                                rule=AXIS_180_VIOLATION,
                                severity="error",
                                detail=(
                                    f"Camera axis_side flipped from '{last_single_axis}' to '{axis_side}' "
                                    f"on actor '{actor_id}' without intentional_axis_cross=True "
                                    "or an intervening neutral cutaway."
                                ),
                                suggested_patch={"camera": {"axis_side": last_single_axis}},
                            )
                        )
                else:
                    last_single_actor = actor_id
                    last_single_axis = axis_side

        # ------------------------------------------------------------------
        # 3. Eyeline & Screen Direction Check (EYELINE_MISMATCH)
        # ------------------------------------------------------------------
        if not cam.is_neutral_cutaway:
            _check_actor_eyeline(sid, "primary_actor", shot.primary_actor, violations)
            if shot.secondary_actor is not None:
                _check_actor_eyeline(
                    sid, "secondary_actor", shot.secondary_actor, violations
                )

        # ------------------------------------------------------------------
        # 4. Persistent Prop State Timeline (PROP_CONTINUITY_ERROR)
        # ------------------------------------------------------------------
        has_reset = bool(shot.state_reset_reason and shot.state_reset_reason.strip())

        for prop_name, new_state in shot.prop_state_updates.items():
            prev_state = prop_states.get(prop_name)
            if prev_state in ("shattered", "damaged") and new_state == "intact":
                if not has_reset:
                    violations.append(
                        ContinuityViolation(
                            shot_id=sid,
                            rule=PROP_CONTINUITY_ERROR,
                            severity="error",
                            detail=(
                                f"Prop '{prop_name}' regressed from '{prev_state}' to 'intact' "
                                "without a non-empty state_reset_reason."
                            ),
                            suggested_patch={
                                "prop_state_updates": {prop_name: prev_state},
                                "state_reset_reason": "repaired_or_replaced",
                            },
                        )
                    )
                    continue
            prop_states[prop_name] = new_state

        for role, actor in (
            ("primary_actor", shot.primary_actor),
            ("secondary_actor", shot.secondary_actor),
        ):
            if actor is None or not actor.held_prop:
                continue
            prop_name = actor.held_prop
            curr_state = prop_states.get(prop_name)
            if curr_state in ("shattered", "dropped") and not has_reset:
                violations.append(
                    ContinuityViolation(
                        shot_id=sid,
                        rule=PROP_CONTINUITY_ERROR,
                        severity="error",
                        detail=(
                            f"{role} '{actor.actor_id}' is holding prop '{prop_name}' "
                            f"whose state is '{curr_state}' without a non-empty state_reset_reason."
                        ),
                        suggested_patch={role: {"held_prop": None}},
                    )
                )
            elif curr_state is None:
                prop_states[prop_name] = "intact"

    passed = not any(v.severity == "error" for v in violations)
    return ValidationReport(
        passed=passed,
        violations=violations,
        resolved_prop_states=prop_states,
    )


def validate_episode_blocking(episode: EpisodeSpec) -> ValidationReport:
    """Validate all scenes in an ``EpisodeSpec`` using the episode's resolution."""
    all_violations: List[ContinuityViolation] = []
    merged_prop_states: Dict[str, str] = {}

    for scene in episode.scenes:
        report = validate_scene_blocking(scene, resolution=episode.resolution)
        all_violations.extend(report.violations)
        merged_prop_states.update(report.resolved_prop_states)

    passed = not any(v.severity == "error" for v in all_violations)
    return ValidationReport(
        passed=passed,
        violations=all_violations,
        resolved_prop_states=merged_prop_states,
    )
