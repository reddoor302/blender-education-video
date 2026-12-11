#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""クリップマニフェストに従ってMP4を結合し、最終SRTを生成する。

使い方:
    python scripts/join_clips.py                 # 結合を実行
    python scripts/join_clips.py --dry-run       # 手順だけ表示
    python scripts/join_clips.py --reencode      # 再エンコードして結合

前提: ffmpeg がインストールされていること。
既定は無劣化の連結（-c copy）。クリップ間で解像度・FPS・コーデックが
異なる場合は --reencode を使う。
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clip_manifest
import make_subtitles

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default=str(ROOT / "output" / "final" / "manifest.json"))
    parser.add_argument("--output", default=str(ROOT / "output" / "final" / "final.mp4"))
    parser.add_argument("--srt-output", default=str(ROOT / "output" / "final" / "final.srt"))
    parser.add_argument("--reencode", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    manifest = clip_manifest.load_manifest(args.manifest)
    problems = clip_manifest.validate(manifest)
    if problems:
        for p in problems:
            print("NG: " + p)
        return 1

    videos = []
    for clip in manifest["clips"]:
        video = ROOT / clip["video"]
        if not video.exists():
            print("動画がありません: {}（{}）".format(video, clip["clip_id"]))
            if not args.dry_run:
                return 1
        videos.append(video)

    # 最終SRT（時刻補正つき）
    try:
        srt = make_subtitles.merge_from_manifest(args.manifest)
    except (FileNotFoundError, ValueError) as e:
        print("字幕の結合に失敗しました: {}".format(e))
        return 1

    output = Path(args.output)
    list_path = output.parent / "concat_list.txt"
    list_text = "".join(
        "file '{}'\n".format(str(v).replace("'", "'\\''")) for v in videos)

    if args.dry_run:
        print("[dry-run] 結合順:")
        for clip, video in zip(manifest["clips"], videos):
            print("  {} {} ({:.1f}秒)".format(
                clip["clip_id"], video, float(clip.get("duration_seconds", 0) or 0)))
        print("[dry-run] 出力: {}".format(output))
        print("[dry-run] 字幕: {}（{}文字）".format(args.srt_output, len(srt)))
        return 0

    if shutil.which("ffmpeg") is None:
        print("ffmpeg が見つかりません。インストールしてから再実行してください。")
        return 1

    output.parent.mkdir(parents=True, exist_ok=True)
    list_path.write_text(list_text, encoding="utf-8")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_path)]
    if args.reencode:
        cmd += ["-c:v", "libx264", "-c:a", "aac"]
    else:
        cmd += ["-c", "copy"]
    cmd.append(str(output))
    print("実行: " + " ".join(cmd))
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print("ffmpeg が失敗しました。--reencode を試してください。")
        return result.returncode

    Path(args.srt_output).write_text(srt, encoding="utf-8")
    print("完了: {}".format(output))
    print("字幕: {}".format(args.srt_output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
