# -*- coding: utf-8 -*-
"""ナレーション音声を完成動画へ合成する。

output/narration/ のタイミング表（narration.json）と音声ファイル
（001_clip_001.mp3 など）を、開始時刻に合わせて配置し、
output/final/final_narrated.mp4 を出力する。

前提: python scripts/make_narration.py --tts で音声生成済み。

使い方: python scripts/mix_narration.py [--video output/final/final.mp4]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def probe_duration(path):
    """ffprobeでメディアの尺（秒）を返す。取得できなければNone。"""
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True)
    try:
        return float(result.stdout.strip())
    except ValueError:
        return None


def build_command(video, items, audio_files, out_path, duration=None):
    """合成コマンドを作る。

    amixはduration=longestとし、最初の音声が短くても後続が切れない
    ようにする。そのうえでapad+atrimにより、音声全体を最終動画の尺
    （duration）に正確に合わせる。durationがNoneの場合は尺制御なし。
    """
    inputs = ["-i", str(video)]
    for audio in audio_files:
        inputs += ["-i", str(audio)]
    filters = []
    labels = []
    for i, item in enumerate(items, start=1):
        delay_ms = int(item["start"] * 1000)
        filters.append(
            "[{}:a]adelay={}|{}[a{}]".format(i, delay_ms, delay_ms, i))
        labels.append("[a{}]".format(i))
    if duration:
        filters.append(
            "{}amix=inputs={}:duration=longest:dropout_transition=0"
            ":normalize=0[amixed]".format("".join(labels), len(items)))
        filters.append(
            "[amixed]apad,atrim=0:{:.3f}[aout]".format(duration))
    else:
        filters.append(
            "{}amix=inputs={}:duration=longest:dropout_transition=0"
            ":normalize=0[aout]".format("".join(labels), len(items)))
    return (["ffmpeg", "-y", "-v", "error"] + inputs +
            ["-filter_complex", ";".join(filters),
             "-map", "0:v", "-map", "[aout]",
             "-c:v", "copy", "-c:a", "aac", str(out_path)])


def main():
    parser = argparse.ArgumentParser(description="ナレーション合成")
    parser.add_argument("--video", default="output/final/final.mp4")
    parser.add_argument("--out", default="output/final/final_narrated.mp4")
    args = parser.parse_args()

    video = ROOT / args.video
    narration_dir = ROOT / "output" / "narration"
    timing = narration_dir / "narration.json"
    if not video.is_file():
        print("動画がありません: {}".format(video))
        return 1
    if not timing.is_file():
        print("タイミング表がありません。先に "
              "python scripts/make_narration.py --tts を実行してください。")
        return 1
    items = json.loads(timing.read_text(encoding="utf-8"))
    if not items:
        print("ナレーション項目がありません。")
        return 1
    audio_files = []
    for i, item in enumerate(items, start=1):
        audio = narration_dir / "{:03d}_{}.mp3".format(i, item["clip_id"])
        if not audio.is_file():
            print("音声ファイルがありません: {}".format(audio))
            return 1
        audio_files.append(audio)
    out_path = ROOT / args.out
    duration = probe_duration(video)
    result = subprocess.run(
        build_command(video, items, audio_files, out_path,
                      duration=duration),
        capture_output=True, text=True)
    if result.returncode != 0:
        print("合成に失敗しました: " + result.stderr.strip()[-500:])
        return 1
    print("ナレーション付き動画を生成しました: {}".format(out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
