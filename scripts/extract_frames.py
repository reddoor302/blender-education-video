# -*- coding: utf-8 -*-
"""完成動画（またはプレビュー）から代表フレームを抽出する。

各クリップの中間時刻のフレームを output/inspection/ に保存し、
1枚のコンタクトシートにまとめる。AIや人が映像内容・字幕の
はみ出し・位置関係を確認するための材料になる。

使い方:
  python scripts/extract_frames.py
  python scripts/extract_frames.py --video output/final/final.mp4
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def clip_midpoints(manifest):
    """[(clip_id, 開始秒, 中間秒)] を返す。"""
    result = []
    start = 0.0
    for clip in manifest["clips"]:
        duration = float(clip["duration_seconds"])
        result.append((clip["clip_id"], start, start + duration / 2))
        start += duration
    return result


def extract(video, out_dir, manifest):
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = []
    for clip_id, _start, mid in clip_midpoints(manifest):
        frame = out_dir / "{}.png".format(clip_id)
        result = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", str(mid),
             "-i", str(video), "-frames:v", "1", str(frame)],
            capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(
                "{} のフレーム抽出に失敗: {}".format(clip_id, result.stderr))
        frames.append(frame)
    sheet = out_dir / "contact_sheet.png"
    cols = 2
    rows = (len(frames) + cols - 1) // cols
    inputs = []
    for frame in frames:
        inputs += ["-i", str(frame)]
    # xstackで2列に並べる
    layout = "|".join(
        "{}_{}".format("0" if i % cols == 0 else "w0",
                       "0" if i < cols else "h0" + "+h2" * (i // cols - 1)
                       if i // cols > 1 else "h0")
        for i in range(len(frames)))
    result = subprocess.run(
        ["ffmpeg", "-y", "-v", "error"] + inputs +
        ["-filter_complex",
         "xstack=inputs={}:layout={}".format(len(frames), layout),
         str(sheet)],
        capture_output=True, text=True)
    if result.returncode != 0:
        # コンタクトシート失敗時は個別フレームだけ残す
        print("コンタクトシート作成に失敗しました: " + result.stderr.strip())
        return frames, None
    return frames, sheet


def main():
    parser = argparse.ArgumentParser(description="代表フレーム抽出")
    parser.add_argument("--video", default="output/final/final.mp4")
    parser.add_argument("--out-dir", default="output/inspection")
    args = parser.parse_args()
    video = Path(args.video)
    if not video.is_absolute():
        video = ROOT / video
    if not video.is_file():
        print("動画がありません: {}".format(video))
        print("先に render_all.py で完成動画を作ってください。")
        return 1
    manifest = json.loads(
        (ROOT / "output" / "final" / "manifest.json").read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    frames, sheet = extract(video, out_dir, manifest)
    for frame in frames:
        print("抽出:", frame)
    if sheet:
        print("コンタクトシート:", sheet)
    print("次に ai_prompts/05_visual_inspection.md の観点で確認し、"
          "結果を output/inspection/inspection.json に記録してください。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
