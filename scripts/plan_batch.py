# -*- coding: utf-8 -*-
"""複数の求人中間JSONから構成案とコード雛形を一括生成する。

入力: input/jobs/*.json（中間JSON）
出力: output/plan/<ファイル名>/ に構成案・字幕案・マニフェスト案・コード雛形

使い方: python scripts/plan_batch.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import generate_clip_code
import job_schema
import plan_clips


def main():
    jobs_dir = ROOT / "input" / "jobs"
    files = sorted(jobs_dir.glob("*.json")) if jobs_dir.is_dir() else []
    if not files:
        print("input/jobs/ に中間JSONがありません。")
        print("求人ごとに input/jobs/<名前>.json を置いてください"
              "（形式は input/job_posting.json 参照）。")
        return 1
    failed = []
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        problems = job_schema.validate(data)
        if problems:
            failed.append(path.name)
            print("{}: 不合格".format(path.name))
            for problem in problems:
                print("  " + problem)
            continue
        out_dir = ROOT / "output" / "plan" / path.stem
        manifest = plan_clips.write_plan(data, out_dir)
        generate_clip_code.generate(out_dir)
        total = sum(c["duration_seconds"] for c in manifest["clips"])
        print("{}: {}クリップ、合計{:.0f}秒 → {}".format(
            path.name, len(manifest["clips"]), total,
            out_dir.relative_to(ROOT)))
    if failed:
        print("不合格: {}".format(", ".join(failed)))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
