#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""制作物の品質チェック（レンダリング前に機械的に確認できる項目）。

確認内容:
- クリップマニフェストの整合性（依存関係・尺・状態）
- 字幕JSONの時刻重なり・行数・文字数と、クリップ尺との整合
- 焼き込み字幕（生成コード内の SUBTITLES）と字幕JSONの一致
- 生成コードの安全確認（外部通信・ファイル削除等の混入）
- 素材カタログのライセンス記入と素材ファイルの有無
- 台本・Blenderコード・字幕ファイルの有無

使い方:
    python scripts/quality_check.py
    python scripts/quality_check.py --clip clip_001
終了コード: エラーがあれば1、警告だけなら0。
"""
import argparse
import ast
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asset_catalog
import clip_manifest
import make_subtitles

ROOT = Path(__file__).resolve().parents[1]

# 生成コードに含まれていたらエラーにするパターン
DANGEROUS = [
    "os.system", "subprocess", "eval(", "exec(", "urllib", "requests",
    "socket", "os.remove", "os.unlink", "shutil.rmtree", "shutil.move",
]


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, message):
        self.errors.append(message)

    def warn(self, message):
        self.warnings.append(message)

    def print(self):
        for message in self.errors:
            print("エラー: " + message)
        for message in self.warnings:
            print("警告: " + message)
        print("品質チェック: エラー{}件 / 警告{}件".format(
            len(self.errors), len(self.warnings)))
        return 1 if self.errors else 0


def extract_subtitles_from_code(path):
    """生成コード内の SUBTITLES = [(開始, 終了, 本文), ...] を取り出す。"""
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "SUBTITLES"
                for t in node.targets):
            try:
                return ast.literal_eval(node.value)
            except (ValueError, SyntaxError):
                return None
    return None


def check_clip(clip, report):
    cid = clip["clip_id"]
    for key in ("script", "blender_script", "subtitles"):
        rel = clip.get(key)
        if rel and not (ROOT / rel).exists():
            message = "{}: ファイルがありません: {}".format(cid, rel)
            if clip.get("status") == "planned":
                report.warn(message + "（未着手）")
            else:
                report.error(message)
    duration = float(clip.get("duration_seconds", 0) or 0)
    if duration <= 0:
        report.warn("{}: duration_seconds が未記入です".format(cid))

    sub_path = ROOT / clip["subtitles"]
    subtitles = []
    if sub_path.exists():
        data = make_subtitles.load_subtitles(sub_path)
        subtitles = data["subtitles"]
        for problem in make_subtitles.validate_subtitles(subtitles):
            report.error("{}: 字幕 {}".format(cid, problem))
        if subtitles and duration > 0:
            last_end = max(float(s["end_time"]) for s in subtitles)
            if last_end > duration:
                report.error(
                    "{}: 字幕の終了 {:.1f}秒 がクリップ尺 {:.1f}秒 を超えています"
                    .format(cid, last_end, duration))

    code_path = ROOT / clip["blender_script"]
    if code_path.exists():
        code = code_path.read_text(encoding="utf-8")
        import code_safety
        for problem in code_safety.check_file(code_path):
            report.error("{}: 安全検査: {}".format(cid, problem))
        for pattern in DANGEROUS:
            if pattern in code:
                report.error(
                    "{}: 生成コードに危険なパターンがあります: {}（安全確認チェックリスト参照）"
                    .format(cid, pattern))
        burned = extract_subtitles_from_code(code_path)
        if burned is None:
            report.warn("{}: 生成コード内に SUBTITLES が見つかりません".format(cid))
        elif subtitles:
            expected = [(float(s["start_time"]), float(s["end_time"]),
                         s["text"].strip())
                        for s in subtitles if s.get("burn_in", True)]
            actual = [(float(s), float(e), t.strip()) for s, e, t in burned]
            if actual != expected:
                report.error(
                    "{}: 焼き込み字幕と字幕JSONが一致しません".format(cid))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest",
                        default=str(ROOT / "output" / "final" / "manifest.json"))
    parser.add_argument("--clip", help="特定クリップだけ確認")
    args = parser.parse_args()

    report = Report()
    manifest = clip_manifest.load_manifest(args.manifest)
    for problem in clip_manifest.validate(manifest):
        report.error("マニフェスト: " + problem)

    catalog = asset_catalog.load_catalog()
    for problem in asset_catalog.validate(catalog):
        report.error("素材カタログ: " + problem)
    for asset in catalog.get("assets", []):
        if asset["format"] != "procedural" and not (
                asset_catalog.LOCAL_DIR / asset["file"]).exists():
            report.warn("素材ファイルがありません: {}（{}）".format(
                asset["file"], asset["id"]))

    for clip in manifest["clips"]:
        if args.clip and clip["clip_id"] != args.clip:
            continue
        check_clip(clip, report)
    return report.print()


if __name__ == "__main__":
    sys.exit(main())
