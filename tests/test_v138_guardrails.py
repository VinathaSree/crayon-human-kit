#!/usr/bin/env python3
"""
Kit v138.0.0 Track 0 Guardrails — Multi-Resolution Framing & Coordinate Origins.

Permanent regression locks for:
1. Portrait 9:16 2-shot/duel (including wide 10-armed Ravana) zero right-edge clipping.
2. agent_facade.shot_preview_animatic multi-resolution bounds parity across all 5 resolutions.
3. OTS_L / OTS_R foreground overlap strictly < 25% over hero on 16:9 and 9:16.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

KIT_DIR = Path(__file__).resolve().parent.parent
if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))

import agent_facade
import anime_dsl
import episode_studio as es


def _extract_first_frame(mp4_path: Path) -> np.ndarray:
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(mp4_path), str(Path(td) / "f_%04d.png")],
            check=True,
        )
        return np.array(Image.open(sorted(Path(td).glob("f_*.png"))[0]).convert("RGB"))


class TestV138Track0Guardrails(unittest.TestCase):
    """Track 0 Multi-Resolution Framing & Coordinate Origin regression tests."""

    def test_01_facade_animatic_bounds_all_5_resolutions(self) -> None:
        resolutions = [
            (1920, 1080),
            (1280, 720),
            (960, 540),
            (1080, 1920),
            (540, 960),
        ]
        for w, h in resolutions:
            for two_shot in (False, True):
                spec = anime_dsl.ShotSpec(
                    shot_id=f"v138_{w}x{h}_{'2s' if two_shot else '1s'}",
                    duration_s=0.5,
                    env_preset="forest_ashram",
                    primary_actor=anime_dsl.ActorPlacement(actor_id="rama"),
                    secondary_actor=anime_dsl.ActorPlacement(actor_id="lakshmana") if two_shot else None,
                )
                sd = spec.model_dump()
                sd["width"], sd["height"] = w, h
                with tempfile.TemporaryDirectory() as td:
                    res = agent_facade.shot_preview_animatic(spec.shot_id, sd, out_dir=td)
                self.assertTrue(res["ok"], f"Animatic failed at {w}x{h} two_shot={two_shot}")
                self.assertTrue(
                    res["bounds_ok"],
                    f"Out-of-bounds actors at {w}x{h} two_shot={two_shot}: {res['out_of_bounds_actors']} ({res['actor_bounds']})",
                )
                self.assertEqual(res["out_of_bounds_actors"], [])

    def test_02_portrait_916_duel_zero_right_edge_clipping(self) -> None:
        for w, h in [(540, 960), (1080, 1920)]:
            with tempfile.TemporaryDirectory() as td:
                studio = es.EpisodeStudio(width=w, height=h, fps=24)
                bg = es.ShotBeat(
                    shot_id="bg",
                    duration_s=0.084,
                    clip="living_breathing_idle",
                    env_preset="forest_ashram",
                    actor="",
                    framing="WS",
                )
                duel = es.ShotBeat(
                    shot_id="duel",
                    duration_s=0.084,
                    clip="bow_draw_release",
                    clip2="sword_diagonal_slash",
                    env_preset="forest_ashram",
                    actor="rama",
                    actor2="ravana",
                    framing="WS",
                )
                bg_mp4 = Path(td) / "bg.mp4"
                duel_mp4 = Path(td) / "duel.mp4"
                studio.render_episode(
                    [bg],
                    out_mp4=bg_mp4,
                    out_strip=Path(td) / "bg.png",
                    strict_qa=False,
                    enable_audio_mastering=False,
                )
                studio.render_episode(
                    [duel],
                    out_mp4=duel_mp4,
                    out_strip=Path(td) / "duel.png",
                    strict_qa=False,
                    enable_audio_mastering=False,
                )
                bg_f = _extract_first_frame(bg_mp4)
                d_f = _extract_first_frame(duel_mp4)
                mask = np.abs(d_f.astype(np.int16) - bg_f.astype(np.int16)).max(axis=2) > 20
                right_clip = int(mask[:, -1].sum())
                self.assertEqual(
                    right_clip,
                    0,
                    f"Portrait duel {w}x{h} clipped right edge by {right_clip} px",
                )
                self.assertGreater(int(mask.sum()), 20000, f"Duel actors vanished at {w}x{h}")

    def test_03_ots_foreground_overlap_under_25_percent(self) -> None:
        for w, h in [(960, 540), (540, 960)]:
            for preset in ("OTS_L", "OTS_R"):
                with tempfile.TemporaryDirectory() as td:
                    studio = es.EpisodeStudio(width=w, height=h, fps=24)
                    sh_bg = es.ShotBeat(
                        shot_id="bg",
                        duration_s=0.084,
                        clip="living_breathing_idle",
                        env_preset="forest_ashram",
                        actor="",
                        camera_preset=preset,
                        framing="OTS",
                    )
                    sh_hero = es.ShotBeat(
                        shot_id="hero",
                        duration_s=0.084,
                        clip="living_breathing_idle",
                        env_preset="forest_ashram",
                        actor="rama",
                        camera_preset=preset,
                        framing="OTS",
                    )
                    sh_both = es.ShotBeat(
                        shot_id="both",
                        duration_s=0.084,
                        clip="living_breathing_idle",
                        env_preset="forest_ashram",
                        actor="rama",
                        actor2="lakshmana",
                        camera_preset=preset,
                        framing="OTS",
                    )
                    bg_mp4 = Path(td) / "bg.mp4"
                    hero_mp4 = Path(td) / "hero.mp4"
                    both_mp4 = Path(td) / "both.mp4"
                    studio.render_episode([sh_bg], out_mp4=bg_mp4, out_strip=Path(td) / "b.png", strict_qa=False, enable_audio_mastering=False)
                    studio.render_episode([sh_hero], out_mp4=hero_mp4, out_strip=Path(td) / "h.png", strict_qa=False, enable_audio_mastering=False)
                    studio.render_episode([sh_both], out_mp4=both_mp4, out_strip=Path(td) / "o.png", strict_qa=False, enable_audio_mastering=False)
                    bg_f = _extract_first_frame(bg_mp4)
                    hero_f = _extract_first_frame(hero_mp4)
                    both_f = _extract_first_frame(both_mp4)
                    hero_mask = np.abs(hero_f.astype(np.int16) - bg_f.astype(np.int16)).max(axis=2) > 18
                    fg_change = np.abs(both_f.astype(np.int16) - hero_f.astype(np.int16)).max(axis=2) > 18
                    overlap_pct = 100.0 * float((hero_mask & fg_change).sum()) / float(max(1, hero_mask.sum()))
                    self.assertLess(
                        overlap_pct,
                        25.0,
                        f"{preset} at {w}x{h} foreground overlap {overlap_pct:.2f}% >= 25%",
                    )


if __name__ == "__main__":
    unittest.main()
