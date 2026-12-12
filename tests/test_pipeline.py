# -*- coding: utf-8 -*-
"""補助スクリプトのテスト（標準ライブラリのみ）。

実行: python -m unittest discover -s tests
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import clip_manifest
import make_subtitles


def sample_manifest():
    return {"project": "test", "fps": 30, "clips": [
        dict(clip_manifest.clip_entry(1), duration_seconds=10.0),
        dict(clip_manifest.clip_entry(2), duration_seconds=20.0,
             depends_on=["clip_001"]),
    ]}


class TestManifest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(clip_manifest.validate(sample_manifest()), [])

    def test_duplicate_and_missing_dep(self):
        m = sample_manifest()
        m["clips"][1]["clip_id"] = "clip_001"
        m["clips"][1]["depends_on"] = ["clip_999"]
        problems = clip_manifest.validate(m)
        self.assertTrue(any("重複" in p for p in problems))
        self.assertTrue(any("存在しません" in p for p in problems))

    def test_cycle(self):
        m = sample_manifest()
        m["clips"][0]["depends_on"] = ["clip_002"]
        self.assertTrue(any("循環" in p for p in clip_manifest.validate(m)))

    def test_offsets(self):
        self.assertEqual(
            clip_manifest.cumulative_offsets(sample_manifest()), [0.0, 10.0])


class TestSubtitles(unittest.TestCase):
    def test_srt_time(self):
        self.assertEqual(make_subtitles.srt_time(3661.5), "01:01:01,500")

    def test_overlap_detected(self):
        subs = [{"start_time": 0, "end_time": 5, "text": "a"},
                {"start_time": 4, "end_time": 8, "text": "b"}]
        self.assertTrue(make_subtitles.validate_subtitles(subs))

    def test_to_srt_offset(self):
        subs = [{"start_time": 0, "end_time": 4, "text": "こんにちは"}]
        srt, next_index = make_subtitles.to_srt(subs, offset=10.0)
        self.assertIn("00:00:10,000 --> 00:00:14,000", srt)
        self.assertEqual(next_index, 2)

    def test_merge_from_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            # ROOT相対パスを使うため、一時的にROOTを差し替える
            orig_root = make_subtitles.ROOT
            make_subtitles.ROOT = tmp
            try:
                (tmp / "script" / "subtitles").mkdir(parents=True)
                for i, text in enumerate(["最初", "次"], 1):
                    data = {"clip_id": "clip_{:03d}".format(i), "subtitles": [
                        {"start_time": 0, "end_time": 3, "text": text}]}
                    (tmp / "script" / "subtitles" /
                     "clip_{:03d}.json".format(i)).write_text(
                        json.dumps(data, ensure_ascii=False), encoding="utf-8")
                manifest_path = tmp / "manifest.json"
                manifest_path.write_text(
                    json.dumps(sample_manifest(), ensure_ascii=False),
                    encoding="utf-8")
                srt = make_subtitles.merge_from_manifest(manifest_path)
            finally:
                make_subtitles.ROOT = orig_root
            self.assertIn("00:00:00,000 --> 00:00:03,000", srt)
            # 2本目は1本目の尺10秒ぶんずれる
            self.assertIn("00:00:10,000 --> 00:00:13,000", srt)


class TestCliDryRun(unittest.TestCase):
    def test_join_dry_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest_path = Path(tmp) / "manifest.json"
            manifest_path.write_text(
                json.dumps(sample_manifest(), ensure_ascii=False), encoding="utf-8")
            # 字幕ファイルが無いとdry-runでも失敗するので用意する
            for i in (1, 2):
                p = ROOT / "script" / "subtitles" / "clip_{:03d}.json".format(i)
                if not p.exists():
                    self.skipTest("字幕サンプルが無いためスキップ")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "join_clips.py"),
                 "--manifest", str(manifest_path), "--dry-run"],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("clip_001", result.stdout)


if __name__ == "__main__":
    unittest.main()


import asset_catalog


class TestAssetCatalog(unittest.TestCase):
    def test_builtin_catalog_valid(self):
        catalog = asset_catalog.load_catalog()
        self.assertEqual(asset_catalog.validate(catalog), [])
        self.assertIsNotNone(asset_catalog.find_asset(catalog, "builtin_person"))

    def test_unfilled_license_detected(self):
        catalog = {"assets": [dict(
            asset_catalog.load_catalog()["assets"][0],
            id="x", license="REPLACE_WITH_LICENSE")]}
        self.assertTrue(asset_catalog.validate(catalog))


import quality_check


class TestQualityCheck(unittest.TestCase):
    def test_extract_subtitles(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = Path(tmp) / "clip_test.py"
            code.write_text(
                "SUBTITLES = [(0, 5, '字幕1'), (5, 10, '字幕2')]\n",
                encoding="utf-8")
            subs = quality_check.extract_subtitles_from_code(code)
        self.assertEqual(len(subs), 2)
        self.assertEqual(subs[0][2], "字幕1")


import render_clip


class TestRenderClip(unittest.TestCase):
    def test_analyze_error_hints(self):
        record = {"error": {
            "type": "AttributeError",
            "message": "'Action' object has no attribute 'fcurves'",
            "traceback": 'File "generated/clips/clip_001.py", line 42, in <module>'}}
        analysis = render_clip.analyze_error(record)
        self.assertEqual(analysis["file_line"][1], 42)
        self.assertTrue(any("fcurves" in h for h in analysis["hints"]))

    def test_regenerate_prompt(self):
        clip = clip_manifest.clip_entry(1)
        record = {"blender_version": "4.0.2", "error": {
            "type": "NameError", "message": "name 'edu' is not defined",
            "traceback": ""}}
        prompt = render_clip.make_regenerate_prompt(
            clip, record, render_clip.analyze_error(record))
        self.assertIn("clip_001 再生成依頼", prompt)
        self.assertIn("字幕（SUBTITLES）の文面と時刻は変えない", prompt)


import code_safety
import verify_final


class TestCodeSafety(unittest.TestCase):
    def test_allows_edu_lib(self):
        self.assertEqual(
            code_safety.check_code("import edu_lib as edu\nedu.ground()\n"), [])

    def test_rejects_os_import(self):
        problems = code_safety.check_code("import os\nos.system('x')\n")
        self.assertTrue(any("import" in p for p in problems))

    def test_rejects_open_and_eval(self):
        problems = code_safety.check_code("open('x')\neval('1')\n")
        self.assertEqual(len(problems), 2)


class TestVerifyFinal(unittest.TestCase):
    def test_parse_fps(self):
        self.assertEqual(verify_final.parse_fps("30/1"), 30.0)

    def test_srt_last_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.srt"
            path.write_text(
                "1\n00:02:56,000 --> 00:03:00,000\n字幕\n", encoding="utf-8")
            self.assertEqual(verify_final.srt_last_end(path), 180.0)


import job_schema


class TestJobSchema(unittest.TestCase):
    def test_example_posting_is_valid(self):
        data = json.loads(
            (ROOT / "input" / "job_posting.json").read_text(encoding="utf-8"))
        self.assertEqual(job_schema.validate(data), [])

    def test_fact_requires_source(self):
        data = json.loads(
            (ROOT / "input" / "job_posting.json").read_text(encoding="utf-8"))
        data["steps"][0]["source"] = ""
        problems = job_schema.validate(data)
        self.assertTrue(any("source" in p for p in problems))

    def test_step_order_must_be_sequential(self):
        data = json.loads(
            (ROOT / "input" / "job_posting.json").read_text(encoding="utf-8"))
        data["steps"][1]["order"] = 5
        problems = job_schema.validate(data)
        self.assertTrue(any("order" in p for p in problems))


import extract_frames


class TestExtractFrames(unittest.TestCase):
    def test_clip_midpoints(self):
        manifest = {"clips": [
            {"clip_id": "clip_001", "duration_seconds": 25},
            {"clip_id": "clip_002", "duration_seconds": 30},
        ]}
        self.assertEqual(
            extract_frames.clip_midpoints(manifest),
            [("clip_001", 0.0, 12.5), ("clip_002", 25.0, 40.0)])


import plan_clips


class TestPlanClips(unittest.TestCase):
    def test_build_plan_from_example(self):
        data = json.loads(
            (ROOT / "input" / "job_posting.json").read_text(encoding="utf-8"))
        clips = plan_clips.build_plan(data)
        # 概要 + 準備 + 手順3 + まとめ = 6クリップ
        self.assertEqual(len(clips), 6)
        self.assertEqual(clips[0][0], "仕事概要")
        self.assertEqual(clips[-1][0], "まとめ・重要事項")

    def test_subtitle_duration_minimum(self):
        self.assertEqual(plan_clips.subtitle_duration("短い"), 5.0)
        self.assertGreater(plan_clips.subtitle_duration("あ" * 60), 5.0)


import generate_clip_code


class TestGenerateClipCode(unittest.TestCase):
    def test_generate_from_plan(self):
        data = json.loads(
            (ROOT / "input" / "job_posting.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            plan_clips.write_plan(data, Path(tmp))
            written = generate_clip_code.generate(Path(tmp))
            self.assertEqual(len(written), 6)
            code = written[2].read_text(encoding="utf-8")
            self.assertIn("SUBTITLES", code)
            self.assertEqual(code_safety.check_code(code), [])


import text_ingest


class TestTextIngest(unittest.TestCase):
    def test_long_paragraph_is_split(self):
        text = "あ" * 300 + "。" + "い" * 300 + "。" + "う" * 300 + "。\n"
        paragraphs = text_ingest.split_paragraphs(text)
        chunks = text_ingest.make_chunks(paragraphs, target=400, overlap=50)
        self.assertEqual(len(chunks), 3)
        for chunk in chunks:
            self.assertLessEqual(len(chunk["text"]), 400)
        self.assertEqual(chunks[0]["start_char"], 0)
        self.assertEqual(chunks[-1]["end_char"], 903)


class TestWebVtt(unittest.TestCase):
    def test_to_vtt(self):
        subs = [{"start_time": 0, "end_time": 5, "text": "字幕",
                 "srt_export": True}]
        vtt = make_subtitles.to_vtt(subs)
        self.assertTrue(vtt.startswith("WEBVTT"))
        self.assertIn("00:00:00.000 --> 00:00:05.000", vtt)


class TestInspectionSheet(unittest.TestCase):
    def test_build_rows(self):
        import inspection_sheet
        data = {"clips": [
            {"clip_id": "clip_001", "result": "pass", "issues": [],
             "checked_by": "human", "note": ""},
            {"clip_id": "clip_002", "result": "fail",
             "issues": ["ラベル重なり", "字幕小さい"],
             "checked_by": "ai", "note": ""}]}
        rows = inspection_sheet.build_rows(data)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0][2], "合格")
        self.assertEqual(rows[1][3], "ラベル重なり")
        self.assertIn("改善事項", inspection_sheet.to_markdown(rows))


class TestMixNarration(unittest.TestCase):
    def _make_media(self, tmp):
        import shutil
        if not shutil.which("ffmpeg"):
            self.skipTest("ffmpegなし")
        video = Path(tmp) / "video.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
             "-i", "color=c=blue:s=320x180:r=30:d=10",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)],
            check=True)
        audios = []
        for name, secs in (("short.mp3", 1), ("long.mp3", 6)):
            audio = Path(tmp) / name
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                 "-i", "sine=frequency=440:d={}".format(secs),
                 str(audio)], check=True)
            audios.append(audio)
        return video, audios

    def test_long_audio_not_cut_and_duration_capped(self):
        import mix_narration
        with tempfile.TemporaryDirectory() as tmp:
            video, audios = self._make_media(tmp)
            items = [{"start": 0, "clip_id": "clip_001"},
                     {"start": 3, "clip_id": "clip_001"}]
            out = Path(tmp) / "out.mp4"
            cmd = mix_narration.build_command(
                video, items, audios, out, duration=10.0)
            subprocess.run(cmd, check=True, capture_output=True)
            duration = mix_narration.probe_duration(out)
            self.assertAlmostEqual(duration, 10.0, delta=0.5)
            # 8秒付近（長い音声の後半）に音があることを確認
            result = subprocess.run(
                ["ffmpeg", "-v", "info", "-ss", "7.5", "-t", "1",
                 "-i", str(out), "-af", "volumedetect",
                 "-f", "null", "-"], capture_output=True, text=True)
            self.assertIn("mean_volume", result.stderr)
            self.assertNotIn("mean_volume: -inf", result.stderr)

    def test_single_audio(self):
        import mix_narration
        with tempfile.TemporaryDirectory() as tmp:
            video, audios = self._make_media(tmp)
            out = Path(tmp) / "out.mp4"
            cmd = mix_narration.build_command(
                video, [{"start": 1, "clip_id": "clip_001"}],
                audios[:1], out, duration=10.0)
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertAlmostEqual(
                mix_narration.probe_duration(out), 10.0, delta=0.5)
