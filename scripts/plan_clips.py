# -*- coding: utf-8 -*-
"""中間JSON（求人情報）からクリップ構成案を自動生成する。

出力（既定 output/plan/、既存ファイルは上書きしない）:
  lesson_outline.md   クリップ構成と字幕案
  manifest.json       マニフェスト案（status: planned）
  subtitles/clip_XXX.json  字幕案

構成: 仕事概要 → 服装・持ち物 → 手順ごとに1クリップ → まとめ・注意。
尺は字幕の文字数から概算する（1字幕あたり最低4秒、1秒あたり約6文字）。
生成後は人が確認・修正してから本番の台本・マニフェストへ反映する。

使い方: python scripts/plan_clips.py [input/job_posting.json]
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import job_schema


def _value(item):
    return item["value"] if isinstance(item, dict) else str(item)


def subtitle_duration(text):
    return max(5.0, math.ceil(len(text) / 5))


def build_plan(data):
    """[(title, [字幕文, ...]), ...] を返す。"""
    clips = []
    overview = ["{}の仕事を紹介します".format(_value(data["title"]))]
    overview += [_value(e) for e in data["environment"]]
    clips.append(("仕事概要", overview))

    prep = []
    if data["items_to_bring"]:
        prep.append("持ち物は、" + "、".join(
            _value(i) for i in data["items_to_bring"]) + "です")
    prep += [_value(c) for c in data["clothing"]]
    prep += [_value(p) for p in data["prohibitions"]]
    if prep:
        clips.append(("服装・持ち物", prep))

    for step in data["steps"]:
        lines = [step["action"]]
        if step.get("quantity"):
            lines.append("数量は{}です".format(_value(step["quantity"])))
        if step.get("tools"):
            lines.append("{}を使います".format(_value(step["tools"])))
        if step.get("condition"):
            lines.append(_value(step["condition"]))
        clips.append((step["action"], lines))

    summary = ["作業の流れを振り返りましょう"]
    summary += ["手順{}：{}".format(s["order"], s["action"])
                for s in data["steps"]]
    summary += [_value(c) for c in data["cautions"]]
    clips.append(("まとめ・重要事項", summary))
    return clips


def write_plan(data, out_dir):
    out_dir = Path(out_dir)
    (out_dir / "subtitles").mkdir(parents=True, exist_ok=True)
    clips = build_plan(data)
    manifest = {"project": _value(data["title"]), "fps": 30, "clips": []}
    outline = ["# {} クリップ構成案".format(_value(data["title"])), "",
               "中間JSONから自動生成した案です。人が確認・修正してください。",
               ""]
    if data["unknowns"]:
        outline += ["## 不明点（動画に追加しない）", ""]
        outline += ["- " + u for u in data["unknowns"]] + [""]
    for i, (title, lines) in enumerate(clips, start=1):
        clip_id = "clip_{:03d}".format(i)
        subtitles = []
        start = 0.0
        for j, text in enumerate(lines, start=1):
            duration = subtitle_duration(text)
            subtitles.append({
                "subtitle_id": "{}_{:03d}".format(clip_id, j),
                "clip_id": clip_id,
                "scene_id": "scene_{}".format(j),
                "start_time": start,
                "end_time": start + duration,
                "text": text,
                "speaker": "",
                "source_pages": "",
                "subtitle_type": "narration",
                "burn_in": True,
                "srt_export": True,
            })
            start += duration
        # タイトル表示とまとめの時間を確保するため最低20秒にする
        if start < 20:
            subtitles[-1]["end_time"] += 20 - start
            start = 20.0
        (out_dir / "subtitles" / "{}.json".format(clip_id)).write_text(
            json.dumps({"clip_id": clip_id, "subtitles": subtitles},
                       ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        manifest["clips"].append({
            "clip_id": clip_id,
            "title": title,
            "script": "script/clips/{}.md".format(clip_id),
            "blender_script": "generated/clips/{}.py".format(clip_id),
            "subtitles": "script/subtitles/{}.json".format(clip_id),
            "video": "output/clips/{0}/{0}.mp4".format(clip_id),
            "srt": "output/clips/{0}/{0}.srt".format(clip_id),
            "duration_seconds": start,
            "depends_on": ["clip_{:03d}".format(i - 1)] if i > 1 else [],
            "status": "planned",
        })
        outline += ["## {} {}（{:.0f}秒）".format(clip_id, title, start), ""]
        outline += ["- {:.0f}–{:.0f}秒：{}".format(
            s["start_time"], s["end_time"], s["text"]) for s in subtitles]
        outline.append("")
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    (out_dir / "lesson_outline.md").write_text(
        "\n".join(outline), encoding="utf-8")
    return manifest


def main(argv=None):
    args = argv if argv is not None else sys.argv[1:]
    source = Path(args[0]) if args else ROOT / "input" / "job_posting.json"
    if not source.is_absolute():
        source = ROOT / source
    data = json.loads(source.read_text(encoding="utf-8"))
    problems = job_schema.validate(data)
    if problems:
        print("中間JSONが不合格です。先に直してください:")
        for problem in problems:
            print("  " + problem)
        return 1
    manifest = write_plan(data, ROOT / "output" / "plan")
    total = sum(c["duration_seconds"] for c in manifest["clips"])
    print("構成案を output/plan/ に生成しました: {}クリップ、合計{:.0f}秒".format(
        len(manifest["clips"]), total))
    for clip in manifest["clips"]:
        print("  {} {:.0f}秒 {}".format(
            clip["clip_id"], clip["duration_seconds"], clip["title"]))
    print("内容を確認・修正してから本番へ反映してください。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
