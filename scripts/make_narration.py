# -*- coding: utf-8 -*-
"""字幕JSONからナレーション原稿とタイミング表を生成する。

出力: output/narration/narration.txt / narration.json
音声合成は任意: edge-tts が入っていれば --tts で各字幕の
MP3を生成する（pip install edge-tts）。入っていない場合は
原稿とタイミング表だけを出す。

使い方:
  python scripts/make_narration.py
  python scripts/make_narration.py --tts --voice ja-JP-NanamiNeural
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def collect(manifest):
    """マニフェスト順に字幕を集め、全体時刻を付ける。"""
    items = []
    offset = 0.0
    for clip in manifest["clips"]:
        path = ROOT / clip["subtitles"]
        data = json.loads(path.read_text(encoding="utf-8"))
        for sub in data["subtitles"]:
            items.append({
                "clip_id": clip["clip_id"],
                "start": offset + float(sub["start_time"]),
                "end": offset + float(sub["end_time"]),
                "text": sub["text"].replace("\n", ""),
            })
        offset += float(clip["duration_seconds"])
    return items


def main():
    parser = argparse.ArgumentParser(description="ナレーション原稿生成")
    parser.add_argument("--tts", action="store_true",
                        help="edge-ttsで音声も生成する")
    parser.add_argument("--voice", default="ja-JP-NanamiNeural")
    args = parser.parse_args()

    manifest = json.loads(
        (ROOT / "output" / "final" / "manifest.json").read_text(encoding="utf-8"))
    items = collect(manifest)
    out_dir = ROOT / "output" / "narration"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "narration.json").write_text(
        json.dumps(items, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    lines = []
    for item in items:
        lines.append("[{:06.1f}-{:06.1f}] {}".format(
            item["start"], item["end"], item["text"]))
    (out_dir / "narration.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")
    print("ナレーション原稿を生成しました: {}件、合計{:.0f}秒".format(
        len(items), items[-1]["end"] if items else 0))
    # 読み上げ速度の目安（1秒あたり約6文字）で収まるか確認
    for item in items:
        needed = len(item["text"]) / 6
        available = item["end"] - item["start"]
        if needed > available:
            print("警告: {:.0f}秒の字幕「{}」は読み上げに約{:.1f}秒必要です"
                  "（枠{:.0f}秒）".format(
                      item["start"], item["text"], needed, available))

    if args.tts:
        for i, item in enumerate(items, start=1):
            out = out_dir / "{:03d}_{}.mp3".format(i, item["clip_id"])
            result = subprocess.run(
                [sys.executable, "-m", "edge_tts", "--voice", args.voice,
                 "--text", item["text"], "--write-media", str(out)],
                capture_output=True, text=True)
            if result.returncode != 0:
                print("edge-ttsに失敗しました。pip install edge-tts "
                      "で導入してください。")
                print(result.stderr.strip()[-500:])
                return 1
        print("音声を生成しました: {}ファイル".format(len(items)))
        print("各MP3をタイミング表の開始時刻に合わせて動画へ合成してください。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
