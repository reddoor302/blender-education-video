# -*- coding: utf-8 -*-
"""マニフェストの全クリップをレンダリングして結合する。

使い方:
  python scripts/render_all.py --blender "C:\\...\\blender.exe"
  python scripts/render_all.py --preview --blender blender
  python scripts/render_all.py --dry-run
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(description="全クリップのレンダリングと結合")
    parser.add_argument("--blender", default="blender",
                        help="Blender実行ファイルのパス")
    parser.add_argument("--preview", action="store_true",
                        help="解像度50%%でプレビュー描画（結合は行わない）")
    parser.add_argument("--skip-join", action="store_true",
                        help="レンダリングのみで結合しない")
    parser.add_argument("--dry-run", action="store_true",
                        help="実行せずコマンドだけ表示")
    args = parser.parse_args()

    manifest = json.loads(
        (ROOT / "output" / "final" / "manifest.json").read_text(encoding="utf-8"))
    clips = manifest["clips"]
    print("プロジェクト: {}（{}クリップ、合計{:.0f}秒）".format(
        manifest.get("project", ""), len(clips),
        sum(c["duration_seconds"] for c in clips)))

    for clip in clips:
        cmd = [sys.executable, str(ROOT / "scripts" / "render_clip.py"),
               clip["clip_id"], "--blender", args.blender]
        if args.preview:
            cmd.append("--preview")
        print("実行:", " ".join(cmd))
        if args.dry_run:
            continue
        result = subprocess.run(cmd, cwd=str(ROOT))
        if result.returncode != 0:
            print("{} のレンダリングに失敗しました。"
                  "output/clips/{}/regenerate_prompt.md を確認してください。".format(
                      clip["clip_id"], clip["clip_id"]))
            return 1

    if args.preview or args.skip_join:
        print("完了（結合はスキップ）")
        return 0

    cmd = [sys.executable, str(ROOT / "scripts" / "join_clips.py")]
    print("実行:", " ".join(cmd))
    if args.dry_run:
        return 0
    result = subprocess.run(cmd, cwd=str(ROOT))
    if result.returncode != 0:
        return result.returncode
    verify = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "verify_final.py")],
        cwd=str(ROOT))
    if verify.returncode != 0:
        print("完成動画の検証に不合格です。上の内容を確認してください。")
        return verify.returncode
    print("完成: output/final/final.mp4 / output/final/final.srt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
