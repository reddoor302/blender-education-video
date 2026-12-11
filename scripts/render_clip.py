#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""クリップ単位のレンダリングと、失敗時の再生成材料の作成。

使い方:
    # 1クリップだけレンダリング（プレビュー）
    python scripts/render_clip.py clip_001 --preview
    # フレーム範囲を指定
    python scripts/render_clip.py clip_001 --preview --frame-end 90
    # 失敗ログを解析して、再生成用プロンプトを作る
    python scripts/render_clip.py clip_001 --analyze-only

レンダリング結果は output/clips/<clip_id>/render_log.json に残り、
マニフェストの status が rendered / failed に更新される。
失敗時は output/clips/<clip_id>/regenerate_prompt.md に、
ChatGPTへ渡して該当クリップだけ直してもらうための材料を作る。
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clip_manifest

ROOT = Path(__file__).resolve().parents[1]

# よくあるエラーの対処ヒント
HINTS = [
    (r"media_type", "Blenderのバージョン差です。実行ラッパーの"
     "バージョン切り替えを使ってください（生成コード側では触らない）。"),
    (r"fcurves", "新しいBlenderには Action.fcurves がありません。"
     "補間設定のコードを削除してください。"),
    (r"BLENDER_EEVEE", "レンダリングエンジン名はバージョンで異なります。"
     "edu_lib.setup_scene() の自動判定を使ってください。"),
    (r"素材ファイルがありません|素材がカタログにありません",
     "素材カタログと assets/local/ の配置を確認してください。"
     "無い素材は builtin_* の簡易形状で代替してください。"),
    (r"has no attribute '(\w+)'",
     "edu_libに無い関数・属性を使っています。edu_libの関数一覧に"
     "あるものだけを使ってください。"),
    (r"ModuleNotFoundError.*edu_lib",
     "edu_libが読み込めていません。実行ラッパー経由で実行してください。"),
]


def find_clip(manifest, clip_id):
    for clip in manifest["clips"]:
        if clip["clip_id"] == clip_id:
            return clip
    return None


def update_status(manifest_path, manifest, clip_id, status):
    clip = find_clip(manifest, clip_id)
    if clip is not None:
        clip["status"] = status
        Path(manifest_path).write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")


def analyze_error(log_record):
    """render_log.json の内容から、エラー要約とヒントを作る。"""
    error = log_record.get("error") or {}
    message = error.get("message", "")
    tb = error.get("traceback", "")
    # 生成コード内の該当行を探す
    line_match = None
    for match in re.finditer(r'File "([^"]+)", line (\d+)', tb):
        if "generated" in match.group(1) or "clip_" in match.group(1):
            line_match = (match.group(1), int(match.group(2)))
    hints = [hint for pattern, hint in HINTS
             if re.search(pattern, message + "\n" + tb)]
    return {
        "type": error.get("type", "不明"),
        "message": message,
        "file_line": line_match,
        "hints": hints,
    }


def make_regenerate_prompt(clip, log_record, analysis):
    script_path = ROOT / clip["blender_script"]
    code = script_path.read_text(encoding="utf-8") if script_path.exists() else ""
    lines = [
        "# {} 再生成依頼".format(clip["clip_id"]),
        "",
        "次のBlender Pythonスクリプトがエラーになりました。",
        "このクリップだけを修正してください。他のクリップや共通ライブラリは変更しないでください。",
        "",
        "## エラー",
        "- 種類: {}".format(analysis["type"]),
        "- メッセージ: {}".format(analysis["message"]),
    ]
    if analysis["file_line"]:
        lines.append("- 該当箇所: {} の {}行目付近".format(
            Path(analysis["file_line"][0]).name, analysis["file_line"][1]))
    lines += ["- Blender: {}".format(log_record.get("blender_version", "不明")), ""]
    if analysis["hints"]:
        lines.append("## 対処ヒント")
        lines += ["- " + hint for hint in analysis["hints"]]
        lines.append("")
    lines += [
        "## 守ること",
        "- 字幕（SUBTITLES）の文面と時刻は変えない",
        "- 共通処理は blender/lib/edu_lib.py の関数を使う",
        "- 外部通信・ファイル削除などの処理を入れない",
        "- 修正後のスクリプト全体を出力する",
        "",
        "## 現在のスクリプト",
        "",
        "```python",
        code.rstrip(),
        "```",
        "",
    ]
    return "\n".join(lines)


def analyze_and_write_prompt(clip):
    out_dir = ROOT / "output" / "clips" / clip["clip_id"]
    log_path = out_dir / "render_log.json"
    if not log_path.exists():
        print("レンダリングログがありません: {}".format(log_path))
        return 1
    record = json.loads(log_path.read_text(encoding="utf-8"))
    if record.get("status") == "success":
        print("{} は成功しています。再生成は不要です。".format(clip["clip_id"]))
        return 0
    analysis = analyze_error(record)
    print("エラー: {}: {}".format(analysis["type"], analysis["message"]))
    for hint in analysis["hints"]:
        print("ヒント: " + hint)
    prompt_path = out_dir / "regenerate_prompt.md"
    prompt_path.write_text(
        make_regenerate_prompt(clip, record, analysis), encoding="utf-8")
    print("再生成用プロンプトを作成しました: {}".format(prompt_path))
    print("この内容をChatGPTに渡すと、該当クリップだけ直せます。")
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clip_id")
    parser.add_argument("--manifest",
                        default=str(ROOT / "output" / "final" / "manifest.json"))
    parser.add_argument("--blender", default="blender",
                        help="Blender実行ファイル（パス指定可）")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--frame-start", type=int, default=0)
    parser.add_argument("--frame-end", type=int, default=0)
    parser.add_argument("--analyze-only", action="store_true",
                        help="レンダリングせず、既存ログの解析だけ行う")
    args = parser.parse_args()

    manifest = clip_manifest.load_manifest(args.manifest)
    clip = find_clip(manifest, args.clip_id)
    if clip is None:
        print("マニフェストにクリップがありません: {}".format(args.clip_id))
        return 2
    if args.analyze_only:
        return analyze_and_write_prompt(clip)

    if shutil.which(args.blender) is None and not Path(args.blender).exists():
        print("Blenderが見つかりません: {}".format(args.blender))
        print("--blender で実行ファイルのパスを指定してください。")
        return 2

    out_dir = ROOT / "output" / "clips" / args.clip_id
    cmd = [args.blender, "-b", "--factory-startup", "-P",
           str(ROOT / "blender" / "run_generated_script.py"), "--",
           "--script", clip["blender_script"],
           "--output-dir", str(out_dir.relative_to(ROOT)),
           "--name", args.clip_id]
    if args.preview:
        cmd.append("--preview")
    if args.frame_start:
        cmd += ["--frame-start", str(args.frame_start)]
    if args.frame_end:
        cmd += ["--frame-end", str(args.frame_end)]
    print("実行: " + " ".join(cmd))
    result = subprocess.run(cmd, cwd=str(ROOT))

    log_path = out_dir / "render_log.json"
    record = {}
    if log_path.exists():
        record = json.loads(log_path.read_text(encoding="utf-8"))
    if result.returncode == 0 and record.get("status") == "success":
        if not args.preview and not args.frame_end:
            update_status(args.manifest, manifest, args.clip_id, "rendered")
        print("{} のレンダリングが完了しました。".format(args.clip_id))
        return 0
    update_status(args.manifest, manifest, args.clip_id, "failed")
    print("{} のレンダリングが失敗しました。".format(args.clip_id))
    return analyze_and_write_prompt(clip)


if __name__ == "__main__":
    sys.exit(main())
