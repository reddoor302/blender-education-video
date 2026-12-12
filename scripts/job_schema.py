# -*- coding: utf-8 -*-
"""求人情報の中間JSON（構造化データ）の検証。

求人文章 → 中間JSON → 台本・シーン設計 の前段。
各項目は {"value": ..., "source": "原文の該当箇所", "kind": "fact|inference"}
の形で、明記事実と推測を区別し、原文との対応を保持する。

使い方: python scripts/job_schema.py input/job_posting.json
"""
import json
import sys
from pathlib import Path

KINDS = {"fact", "inference"}
ITEM_FIELDS = {"value", "source", "kind"}


def _check_item(item, where, problems):
    if not isinstance(item, dict):
        problems.append("{}: オブジェクトではありません".format(where))
        return
    missing = ITEM_FIELDS - set(item)
    if missing:
        problems.append("{}: 必須項目がありません: {}".format(
            where, ", ".join(sorted(missing))))
        return
    if item["kind"] not in KINDS:
        problems.append("{}: kindはfactかinferenceです: {}".format(
            where, item["kind"]))
    if item["kind"] == "fact" and not str(item["source"]).strip():
        problems.append("{}: factには原文の該当箇所（source）が必要です".format(where))
    if isinstance(item["value"], str) and not item["value"].strip():
        problems.append("{}: valueが空です".format(where))


def validate(data):
    """問題の一覧を返す。空なら合格。"""
    problems = []
    if not isinstance(data, dict):
        return ["全体がオブジェクトではありません"]
    for key in ("title", "workplace", "environment", "steps",
                "items_to_bring", "clothing", "prohibitions",
                "cautions", "unknowns"):
        if key not in data:
            problems.append("必須項目がありません: {}".format(key))
    if problems:
        return problems
    _check_item(data["title"], "title", problems)
    _check_item(data["workplace"], "workplace", problems)
    for key in ("environment", "items_to_bring", "clothing",
                "prohibitions", "cautions"):
        if not isinstance(data[key], list):
            problems.append("{}: 配列ではありません".format(key))
            continue
        for i, item in enumerate(data[key]):
            _check_item(item, "{}[{}]".format(key, i), problems)
    steps = data["steps"]
    if not isinstance(steps, list) or not steps:
        problems.append("steps: 1件以上の配列が必要です")
    else:
        orders = []
        for i, step in enumerate(steps):
            where = "steps[{}]".format(i)
            if not isinstance(step, dict):
                problems.append("{}: オブジェクトではありません".format(where))
                continue
            for key in ("order", "action", "source", "kind"):
                if key not in step:
                    problems.append("{}: 必須項目がありません: {}".format(where, key))
            if "order" in step:
                orders.append(step["order"])
            if step.get("kind") not in KINDS:
                problems.append("{}: kindはfactかinferenceです".format(where))
            if step.get("kind") == "fact" and not str(step.get("source", "")).strip():
                problems.append("{}: factにはsourceが必要です".format(where))
            for key in ("quantity", "tools", "condition"):
                if key in step and step[key] is not None:
                    _check_item(step[key], "{}.{}".format(where, key), problems)
        if orders != list(range(1, len(steps) + 1)):
            problems.append("steps: orderは1から順番に並べてください: {}".format(orders))
    if not isinstance(data["unknowns"], list):
        problems.append("unknowns: 配列ではありません")
    else:
        for i, unknown in enumerate(data["unknowns"]):
            if not isinstance(unknown, str) or not unknown.strip():
                problems.append("unknowns[{}]: 空でない文字列が必要です".format(i))
    return problems


def main(argv=None):
    paths = argv if argv is not None else sys.argv[1:]
    if not paths:
        print("使い方: python scripts/job_schema.py <中間JSON> [...]")
        return 2
    failed = False
    for path in paths:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        problems = validate(data)
        if problems:
            failed = True
            print("{}: 不合格".format(path))
            for problem in problems:
                print("  " + problem)
        else:
            print("{}: 合格（手順{}件、不明点{}件）".format(
                path, len(data["steps"]), len(data["unknowns"])))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
