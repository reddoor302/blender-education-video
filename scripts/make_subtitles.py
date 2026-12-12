#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""字幕JSONからSRTを生成し、クリップ結合時の時刻補正を行う。

字幕JSONの形式（script/subtitles/clip_001.json）:
{
  "clip_id": "clip_001",
  "subtitles": [
    {"subtitle_id": "clip_001_001", "start_time": 0.0, "end_time": 4.0,
     "text": "字幕本文", "burn_in": true, "srt_export": true}
  ]
}

使い方:
    # 1クリップ分
    python scripts/make_subtitles.py script/subtitles/clip_001.json \
        -o output/clips/clip_001/clip_001.srt
    # マニフェストに従って最終SRTを結合
    python scripts/make_subtitles.py --merge output/final/manifest.json \
        -o output/final/final.srt
    # テンプレート作成
    python scripts/make_subtitles.py --template clip_001
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_LINE_CHARS = 24
MAX_LINES = 2


def load_subtitles(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return {"clip_id": Path(path).stem, "subtitles": data}
    return data


def validate_subtitles(subtitles):
    problems = []
    prev_end = None
    for i, sub in enumerate(subtitles):
        start, end = sub.get("start_time"), sub.get("end_time")
        text = (sub.get("text") or "").strip()
        label = sub.get("subtitle_id", "#{}".format(i + 1))
        if start is None or end is None or end <= start:
            problems.append("{}: 開始・終了時刻が不正です".format(label))
            continue
        if prev_end is not None and start < prev_end:
            problems.append("{}: 前の字幕と時間が重なっています".format(label))
        prev_end = max(prev_end or 0, end)
        if not text:
            problems.append("{}: 本文が空です".format(label))
        lines = text.split("\n")
        if len(lines) > MAX_LINES:
            problems.append("{}: {}行あります（推奨{}行以内）".format(
                label, len(lines), MAX_LINES))
        for line in lines:
            if len(line) > MAX_LINE_CHARS:
                problems.append("{}: 1行{}文字です（推奨{}文字以内）".format(
                    label, len(line), MAX_LINE_CHARS))
    return problems


def srt_time(seconds):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "{:02d}:{:02d}:{:02d},{:03d}".format(h, m, s, ms)


def to_srt(subtitles, offset=0.0, start_index=1):
    blocks = []
    index = start_index
    for sub in subtitles:
        if not sub.get("srt_export", True):
            continue
        blocks.append("{}\n{} --> {}\n{}\n".format(
            index,
            srt_time(float(sub["start_time"]) + offset),
            srt_time(float(sub["end_time"]) + offset),
            sub["text"].strip()))
        index += 1
    return "\n".join(blocks), index


def to_vtt(subtitles, offset=0.0):
    """WebVTT形式（ブラウザ再生用）に変換する。"""
    blocks = ["WEBVTT\n"]
    for sub in subtitles:
        if not sub.get("srt_export", True):
            continue
        blocks.append("{} --> {}\n{}\n".format(
            srt_time(float(sub["start_time"]) + offset).replace(",", "."),
            srt_time(float(sub["end_time"]) + offset).replace(",", "."),
            sub["text"].strip()))
    return "\n".join(blocks)


def merge_from_manifest(manifest_path, fmt="srt"):
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)
    blocks, index, offset = [], 1, 0.0
    for clip in manifest["clips"]:
        sub_path = ROOT / clip["subtitles"]
        data = load_subtitles(sub_path)
        problems = validate_subtitles(data["subtitles"])
        if problems:
            raise ValueError("{}:\n{}".format(clip["clip_id"], "\n".join(problems)))
        if fmt == "vtt":
            text = to_vtt(data["subtitles"], offset=offset)
            # 先頭のWEBVTTヘッダーは全体で1回だけ
            if blocks:
                text = text.replace("WEBVTT\n\n", "", 1)
        else:
            text, index = to_srt(data["subtitles"], offset=offset,
                                 start_index=index)
        if text:
            blocks.append(text)
        offset += float(clip.get("duration_seconds", 0) or 0)
    return "\n".join(blocks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", help="字幕JSON")
    parser.add_argument("-o", "--output", help="出力SRT（省略時は標準出力）")
    parser.add_argument("--merge", metavar="MANIFEST",
                        help="クリップマニフェストから最終SRTを結合")
    parser.add_argument("--format", choices=["srt", "vtt"], default="srt",
                        help="出力形式（既定srt）")
    parser.add_argument("--template", metavar="CLIP_ID",
                        help="字幕JSONテンプレートを作成")
    args = parser.parse_args()

    if args.template:
        cid = args.template
        data = {"clip_id": cid, "subtitles": [{
            "subtitle_id": cid + "_001", "clip_id": cid, "scene_id": "",
            "start_time": 0.0, "end_time": 4.0, "text": "字幕本文をここに書く",
            "speaker": "", "source_pages": "", "subtitle_type": "narration",
            "burn_in": True, "srt_export": True}]}
        out = ROOT / "script" / "subtitles" / (cid + ".json")
        if out.exists():
            print("既に存在します: {}".format(out))
            return 1
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
        print("作成しました: {}".format(out))
        return 0

    if args.merge:
        srt = merge_from_manifest(args.merge, fmt=args.format)
    elif args.input:
        data = load_subtitles(args.input)
        problems = validate_subtitles(data["subtitles"])
        if problems:
            for p in problems:
                print("NG: " + p, file=sys.stderr)
            return 1
        if args.format == "vtt":
            srt = to_vtt(data["subtitles"])
        else:
            srt, _ = to_srt(data["subtitles"])
    else:
        parser.print_help()
        return 2

    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(srt, encoding="utf-8")
        print("作成しました: {}".format(out))
    else:
        print(srt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
