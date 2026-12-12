#!/usr/bin/env python3
"""映像検査結果（inspection.json）を改善事項シート（CSV/Markdown）にする。

使い方:
    python scripts/inspection_sheet.py
    python scripts/inspection_sheet.py --template   # 検査記録の雛形を作る

出力:
    output/inspection/improvements.csv  （表計算ソフトで開ける）
    output/inspection/improvements.md   （GitHubやメモで見やすい表）

列: No / クリップ / 判定 / 改善事項 / 対応方法 / 状態 / 確認者 / 備考
fail の問題は1件ごとに1行になる。対応が終わったら状態を「対応済み」に
変えて再描画・再検査し、判定が pass になれば完了。
"""

import argparse
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSPECTION = ROOT / "output" / "inspection" / "inspection.json"
MANIFEST = ROOT / "output" / "final" / "manifest.json"
COLUMNS = ["No", "クリップ", "判定", "改善事項", "対応方法", "状態",
           "確認者", "備考"]


def make_template():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    data = {
        "video": "output/final/final.mp4",
        "clips": [{
            "clip_id": clip["clip_id"],
            "result": "pass",
            "issues": [],
            "checked_by": "human",
            "note": "",
        } for clip in manifest["clips"]],
    }
    INSPECTION.parent.mkdir(parents=True, exist_ok=True)
    if INSPECTION.exists():
        print("既に存在します: {}".format(INSPECTION))
        return 1
    INSPECTION.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print("雛形を作成しました: {}".format(INSPECTION))
    print("代表フレームを見て result / issues を記入してください。")
    return 0


def build_rows(data):
    rows = []
    no = 1
    for clip in data.get("clips", []):
        clip_id = clip.get("clip_id", "")
        result = clip.get("result", "")
        checked_by = clip.get("checked_by", "")
        note = clip.get("note", "")
        issues = clip.get("issues", []) or []
        if result == "fail" and issues:
            for issue in issues:
                rows.append([no, clip_id, "不合格", issue,
                             "該当クリップを修正して再描画・再検査",
                             "未対応", checked_by, note])
                no += 1
        elif result == "fail":
            rows.append([no, clip_id, "不合格", "（問題の詳細未記入）",
                         "該当クリップを修正して再描画・再検査",
                         "未対応", checked_by, note])
            no += 1
        else:
            rows.append([no, clip_id, "合格", "", "", "完了",
                         checked_by, note])
            no += 1
    return rows


def to_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(COLUMNS)
    writer.writerows(rows)
    return buf.getvalue()


def to_markdown(rows, video=""):
    lines = ["# 改善事項シート", ""]
    if video:
        lines += ["対象動画: `{}`".format(video), ""]
    lines.append("| " + " | ".join(COLUMNS) + " |")
    lines.append("|" + "---|" * len(COLUMNS))
    for row in rows:
        cells = [str(c).replace("|", "｜").replace("\n", " ") for c in row]
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("不合格の行は、修正・再描画・再検査が終わったら状態を"
                 "「対応済み」に変える。")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", action="store_true",
                        help="inspection.json の雛形を作成")
    parser.add_argument("--input", default=str(INSPECTION),
                        help="inspection.json のパス")
    args = parser.parse_args()

    if args.template:
        return make_template()

    src = Path(args.input)
    if not src.exists():
        print("検査記録がありません: {}".format(src), file=sys.stderr)
        print("先に --template で雛形を作るか、映像検査を行ってください。",
              file=sys.stderr)
        return 1
    data = json.loads(src.read_text(encoding="utf-8"))
    rows = build_rows(data)
    out_dir = ROOT / "output" / "inspection"
    out_dir.mkdir(parents=True, exist_ok=True)
    # Excelで文字化けしないようBOM付きUTF-8
    (out_dir / "improvements.csv").write_bytes(
        to_csv(rows).encode("utf-8-sig"))
    (out_dir / "improvements.md").write_text(
        to_markdown(rows, data.get("video", "")), encoding="utf-8")
    fails = sum(1 for r in rows if r[2] == "不合格")
    print("改善事項シートを作成しました: {}行（不合格{}件）".format(
        len(rows), fails))
    print("  {}".format(out_dir / "improvements.csv"))
    print("  {}".format(out_dir / "improvements.md"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
