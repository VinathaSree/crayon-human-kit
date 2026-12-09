#!/usr/bin/env python3
"""
P3.1 Verification Suite: Remote GPU ComfyUI / AniSora Adapters & agent_facade Wiring (Kit v122.0.0)
"""

from __future__ import annotations

import base64
import http.server
import json
import os
import sys
import tempfile
import threading
import types
import unittest
from pathlib import Path
from typing import Any, Dict, List, Tuple
from unittest import mock

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import agent_facade as af
import remote_gpu_adapters as rga


class _MockGPUServer:
    """Thread-backed local HTTPServer on 127.0.0.1:0 for deterministic adapter tests."""

    def __init__(self) -> None:
        self.received_requests: List[Tuple[str, Dict[str, Any]]] = []
        parent = self

        class _Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return

            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length > 0 else b"{}"
                payload = json.loads(raw.decode("utf-8"))
                parent.received_requests.append((self.path, payload))

                if self.path == "/error500":
                    body = json.dumps({"error": "simulated GPU OOM"}).encode("utf-8")
                    self.send_response(500)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return

                if self.path == "/comfyui":
                    resp = {
                        "status": "ok",
                        "model": "qwen-image-2.1",
                        "layers": [
                            {"layer_index": 0, "name": "sky", "image_url": "http://gpu/sky.png"},
                            {"layer_index": 1, "name": "mountains", "image_url": "http://gpu/mtn.png"},
                            {"layer_index": 2, "name": "foreground", "image_url": "http://gpu/fg.png"},
                        ],
                    }
                    body = json.dumps(resp).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return

                if self.path == "/anisora":
                    resp = {
                        "status": "ok",
                        "model": "index-anisora-v3.2",
                        "video_url": f"http://gpu/renders/{payload.get('shot_id', 'shot')}.mp4",
                        "received_start_b64": bool(payload.get("start_frame_b64")),
                        "received_end_b64": bool(payload.get("end_frame_b64")),
                    }
                    body = json.dumps(resp).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return

                self.send_response(404)
                self.end_headers()

        self._server = http.server.HTTPServer(("127.0.0.1", 0), _Handler)
        self.port = self._server.server_address[1]
        self.base_url = f"http://127.0.0.1:{self.port}"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def __enter__(self) -> "_MockGPUServer":
        self._thread.start()
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=2.0)


class TestP31RemoteAdapters(unittest.TestCase):
    def test_01_comfyui_cpu_fallback_when_env_unset(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("KIT_COMFYUI_URL", None)
            adapter = rga.ComfyUIBackdropAdapter()
            self.assertIsNone(adapter.endpoint_url)

            res = adapter.generate_multiplane_set(
                scene_id="sc_kailash",
                prompt="Snowy Kailash peaks at golden dawn",
                env_preset="kailash",
                width=1920,
                height=1080,
                multiplane_depth=4,
            )
            self.assertEqual(res["backend"], "procedural_cpu_fallback")
            self.assertIsNone(res["remote_endpoint"])
            self.assertTrue(bool(res["fallback_reason"]))
            self.assertEqual(res["scene_id"], "sc_kailash")
            self.assertEqual(res["env_preset"], "kailash_snow")
            self.assertEqual(res["multiplane_depth"], 4)
            self.assertEqual(len(res["layers"]), 4)

    def test_02_anisora_cpu_fallback_when_env_unset(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("KIT_ANISORA_URL", None)
            adapter = rga.AniSoraSakugaAdapter()
            self.assertIsNone(adapter.endpoint_url)

            res = adapter.generate_hero_sakuga_clip(
                shot_id="sh_astra_01",
                prompt="Divyastra energy clash with cel-shaded impact frames",
                duration_s=2.5,
                fps=24,
            )
            self.assertEqual(res["backend"], "procedural_cpu_fallback")
            self.assertIsNone(res["remote_endpoint"])
            self.assertTrue(bool(res["fallback_reason"]))
            self.assertEqual(res["shot_id"], "sh_astra_01")
            self.assertEqual(res["recommended_mode"], "legacy_resvg")

    def test_03_live_http_mock_comfyui_and_anisora_with_b64_anchors(self) -> None:
        with _MockGPUServer() as srv, tempfile.TemporaryDirectory() as tmp:
            # 1) ComfyUIBackdropAdapter live POST
            comfy = rga.ComfyUIBackdropAdapter(endpoint_url=f"{srv.base_url}/comfyui", timeout_s=5.0)
            c_res = comfy.generate_multiplane_set(
                scene_id="sc_lanka",
                prompt="Golden Lanka palace courtyard at crimson dusk",
                env_preset="lanka_palace_court",
                width=1920,
                height=1080,
                multiplane_depth=3,
            )
            self.assertEqual(c_res["backend"], "remote_comfyui_qwen_image")
            self.assertEqual(c_res["remote_endpoint"], f"{srv.base_url}/comfyui")
            self.assertEqual(c_res["scene_id"], "sc_lanka")
            self.assertEqual(len(c_res["layers"]), 3)
            self.assertEqual(c_res["raw_response"]["model"], "qwen-image-2.1")

            # 2) AniSoraSakugaAdapter live POST with base64 start/end anchor frames
            start_png = Path(tmp) / "start_anchor.png"
            end_png = Path(tmp) / "end_anchor.png"
            start_bytes = b"\x89PNG\r\n\x1a\nSTART_ANCHOR_FRAME_BYTES"
            end_bytes = b"\x89PNG\r\n\x1a\nEND_ANCHOR_FRAME_BYTES"
            start_png.write_bytes(start_bytes)
            end_png.write_bytes(end_bytes)

            anisora = rga.AniSoraSakugaAdapter(endpoint_url=f"{srv.base_url}/anisora", timeout_s=5.0)
            a_res = anisora.generate_hero_sakuga_clip(
                shot_id="sh_hero_clash",
                prompt="Rama draws Kodanda bow with swirling golden wind smears",
                start_frame_path=str(start_png),
                end_frame_path=str(end_png),
                duration_s=3.0,
                fps=24,
            )
            self.assertEqual(a_res["backend"], "remote_anisora_v32")
            self.assertEqual(a_res["remote_endpoint"], f"{srv.base_url}/anisora")
            self.assertEqual(a_res["shot_id"], "sh_hero_clash")
            self.assertEqual(a_res["video_url"], "http://gpu/renders/sh_hero_clash.mp4")
            self.assertTrue(a_res["raw_response"]["received_start_b64"])
            self.assertTrue(a_res["raw_response"]["received_end_b64"])

            # Verify exact base64 anchor bytes received by server
            anisora_reqs = [payload for path, payload in srv.received_requests if path == "/anisora"]
            self.assertEqual(len(anisora_reqs), 1)
            sent = anisora_reqs[0]
            self.assertEqual(base64.b64decode(sent["start_frame_b64"]), start_bytes)
            self.assertEqual(base64.b64decode(sent["end_frame_b64"]), end_bytes)
            self.assertEqual(sent["duration_s"], 3.0)
            self.assertEqual(sent["fps"], 24)

    def test_04_http_500_error_graceful_cpu_fallback(self) -> None:
        with _MockGPUServer() as srv:
            err_url = f"{srv.base_url}/error500"

            comfy = rga.ComfyUIBackdropAdapter(endpoint_url=err_url, timeout_s=5.0)
            c_res = comfy.generate_multiplane_set(
                scene_id="sc_err",
                prompt="Battlefield embers",
                env_preset="kurukshetra_battlefield",
                multiplane_depth=3,
            )
            self.assertEqual(c_res["backend"], "procedural_cpu_fallback")
            self.assertEqual(c_res["remote_endpoint"], err_url)
            self.assertIn("500", c_res["fallback_reason"])
            self.assertEqual(c_res["env_preset"], "kurukshetra_dusk")
            self.assertEqual(len(c_res["layers"]), 3)

            anisora = rga.AniSoraSakugaAdapter(endpoint_url=err_url, timeout_s=5.0)
            a_res = anisora.generate_hero_sakuga_clip(
                shot_id="sh_err",
                prompt="Sword clash",
                duration_s=2.0,
                fps=24,
            )
            self.assertEqual(a_res["backend"], "procedural_cpu_fallback")
            self.assertEqual(a_res["remote_endpoint"], err_url)
            self.assertIn("500", a_res["fallback_reason"])
            self.assertEqual(a_res["recommended_mode"], "legacy_resvg")

    def test_05_agent_facade_wiring_scene_create_set_and_hybrid_sakuga(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manifest = str(Path(tmp) / ".episode_state.json")
            cache_dir = str(Path(tmp) / ".shot_cache")

            # CPU fallback via unset env
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("KIT_COMFYUI_URL", None)
                os.environ.pop("KIT_ANISORA_URL", None)

                set_res = af.scene_create_set(
                    scene_id="sc_p31_kailash",
                    env_preset="kailash",
                    color_script="dawn_saffron",
                    multiplane_depth=4,
                    manifest_path=manifest,
                )
                self.assertTrue(set_res["ok"])
                self.assertIn("gpu_adapter", set_res)
                self.assertEqual(set_res["gpu_adapter"]["backend"], "procedural_cpu_fallback")
                self.assertEqual(set_res["gpu_adapter"]["env_preset"], "kailash_snow")
                self.assertEqual(len(set_res["gpu_adapter"]["layers"]), 4)

                shot_res = af.shot_render(
                    shot_id="sh_p31_sakuga",
                    shot_spec={"duration_s": 2.5, "subtitle": "Lightning strikes the summit!"},
                    scene_spec={"scene_id": "sc_p31_kailash", "env_preset": "kailash_snow"},
                    mode="hybrid_sakuga",
                    cache_dir=cache_dir,
                    dry_run=True,
                )
                self.assertTrue(shot_res["ok"])
                self.assertTrue(shot_res["dry_run"])
                self.assertIn("sakuga_adapter", shot_res)
                self.assertEqual(shot_res["sakuga_adapter"]["backend"], "procedural_cpu_fallback")
                self.assertEqual(shot_res["sakuga_adapter"]["recommended_mode"], "legacy_resvg")

            # Live HTTP dispatch via env vars
            with _MockGPUServer() as srv:
                env_override = {
                    "KIT_COMFYUI_URL": f"{srv.base_url}/comfyui",
                    "KIT_ANISORA_URL": f"{srv.base_url}/anisora",
                }
                with mock.patch.dict(os.environ, env_override, clear=False):
                    set_live = af.scene_create_set(
                        scene_id="sc_p31_live",
                        env_preset="lanka_palace_court",
                        color_script="crimson_dusk",
                        multiplane_depth=3,
                        manifest_path=manifest,
                    )
                    self.assertTrue(set_live["ok"])
                    self.assertEqual(set_live["gpu_adapter"]["backend"], "remote_comfyui_qwen_image")
                    self.assertEqual(len(set_live["gpu_adapter"]["layers"]), 3)

                    shot_live = af.shot_render(
                        shot_id="sh_p31_live",
                        shot_spec={"duration_s": 2.0, "prompt": "Hero aerial dash"},
                        mode="hybrid_sakuga",
                        cache_dir=cache_dir,
                        dry_run=True,
                    )
                    self.assertTrue(shot_live["ok"])
                    self.assertEqual(shot_live["sakuga_adapter"]["backend"], "remote_anisora_v32")
                    self.assertEqual(
                        shot_live["sakuga_adapter"]["video_url"],
                        "http://gpu/renders/sh_p31_live.mp4",
                    )

    def test_06_shot_inspect_qa_lazy_autonomous_qa_repair_and_schema_budget(self) -> None:
        # Verify TOOLS_SCHEMA remains 12 tools / <= 4,000 tokens
        schema_bytes = len(json.dumps(af.TOOLS_SCHEMA, ensure_ascii=False).encode("utf-8"))
        self.assertEqual(len(af.TOOLS_SCHEMA), 12)
        self.assertLessEqual(schema_bytes, 15000)
        self.assertLessEqual(schema_bytes / 3.8, 4000.0)

        # Verify lazy import of autonomous_qa_repair on a real .mp4 path
        with tempfile.TemporaryDirectory() as tmp:
            fake_mp4 = Path(tmp) / "hero_cut.mp4"
            fake_mp4.write_bytes(b"fake_mp4_header")
            fake_cs = str(Path(tmp) / "hero_cut_contact_3x3.png")

            mock_mod = types.ModuleType("autonomous_qa_repair")

            def _mock_run_tier1_qa(video_path: str, shot_id: str = "") -> Dict[str, Any]:
                return {
                    "passed": True,
                    "shot_id": shot_id,
                    "video_path": video_path,
                    "checks": {"optical_flow": "pass", "ebu_r128_true_peak": "pass"},
                    "metrics": {"mean_flow": 3.42, "true_peak_dbtp": -1.5},
                    "issues": [],
                }

            def _mock_build_3x3_contact_sheet(video_path: str, out_path: str = fake_cs) -> str:
                Path(out_path).write_bytes(b"\x89PNG\r\n\x1a\nCONTACT")
                return out_path

            mock_mod.run_tier1_qa = _mock_run_tier1_qa  # type: ignore[attr-defined]
            mock_mod.build_3x3_contact_sheet = _mock_build_3x3_contact_sheet  # type: ignore[attr-defined]

            with mock.patch.dict(sys.modules, {"autonomous_qa_repair": mock_mod}):
                qa_res = af.shot_inspect_qa("sh_hero_mp4", str(fake_mp4))
                self.assertTrue(qa_res["ok"])
                self.assertTrue(qa_res["passed"])
                self.assertEqual(qa_res["engine"], "autonomous_qa_repair")
                self.assertEqual(qa_res["metrics"]["true_peak_dbtp"], -1.5)
                self.assertIsNotNone(qa_res["contact_sheet_path"])
                self.assertTrue(Path(qa_res["contact_sheet_path"]).is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
