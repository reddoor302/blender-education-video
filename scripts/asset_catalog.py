#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""素材カタログ（assets/asset_manifest.json）の検証・一覧・登録。

素材本体は assets/local/ に置き、GitHubにはカタログと
ライセンス・出典情報だけを管理する。

使い方:
    python scripts/asset_catalog.py validate
    python scripts/asset_catalog.py list
    python scripts/asset_catalog.py check-files
    python scripts/asset_catalog.py add --id chair_01 --category object \
        --file objects/chair.glb --license CC0 --source-url https://example.com \
        --author "作者名" --commercial-use 可 --modification 可 \
        --redistribution 不可 --attribution "クレジット表記"
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PATH = ROOT / "assets" / "asset_manifest.json"
LOCAL_DIR = ROOT / "assets" / "local"
CATEGORIES = ("character", "building", "equipment", "object",
              "environment", "animation", "texture", "audio", "font")
FORMATS = ("blend", "glb", "gltf", "fbx", "obj", "png", "jpg",
           "wav", "mp3", "ttf", "ttc", "procedural")
REQUIRED = ("id", "category", "file", "format", "license",
            "source_url", "author", "commercial_use",
            "modification_allowed", "redistribution_allowed", "attribution")


def load_catalog(path=DEFAULT_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate(catalog):
    problems = []
    assets = catalog.get("assets")
    if not isinstance(assets, list):
        return ["assets がリストではありません"]
    ids = set()
    for asset in assets:
        aid = asset.get("id", "(idなし)")
        if aid in ids:
            problems.append("idが重複しています: {}".format(aid))
        ids.add(aid)
        for key in REQUIRED:
            value = asset.get(key)
            if not value or (isinstance(value, str) and value.startswith("REPLACE")):
                problems.append("{}: {} が未記入です".format(aid, key))
        if asset.get("category") not in CATEGORIES:
            problems.append("{}: category が不正です: {}".format(
                aid, asset.get("category")))
        if asset.get("format") not in FORMATS:
            problems.append("{}: format が不正です: {}".format(
                aid, asset.get("format")))
        if asset.get("format") == "blend" and not asset.get("blend_object"):
            problems.append("{}: blend形式には blend_object が必要です".format(aid))
    return problems


def find_asset(catalog, asset_id):
    for asset in catalog.get("assets", []):
        if asset.get("id") == asset_id:
            return asset
    return None


def cmd_validate(args):
    problems = validate(load_catalog(args.manifest))
    if problems:
        for p in problems:
            print("NG: " + p)
        return 1
    print("OK: 素材カタログに問題はありません")
    return 0


def cmd_list(args):
    catalog = load_catalog(args.manifest)
    for asset in catalog["assets"]:
        print("{:24s} {:12s} {:10s} {}".format(
            asset["id"], asset["category"], asset["format"],
            asset.get("description_ja", "")))
    print("合計 {}件".format(len(catalog["assets"])))
    return 0


def cmd_check_files(args):
    catalog = load_catalog(args.manifest)
    missing = 0
    for asset in catalog["assets"]:
        if asset["format"] == "procedural":
            continue
        path = LOCAL_DIR / asset["file"]
        if not path.exists():
            print("素材ファイルがありません: {}（{}）".format(path, asset["id"]))
            missing += 1
    print("不足ファイル: {}件".format(missing))
    return 0 if missing == 0 else 1


def cmd_add(args):
    catalog = load_catalog(args.manifest)
    if find_asset(catalog, args.id):
        print("同じidが既にあります: {}".format(args.id))
        return 1
    catalog["assets"].append({
        "id": args.id,
        "category": args.category,
        "description_ja": args.description,
        "file": args.file,
        "format": Path(args.file).suffix.lstrip(".").lower(),
        "blend_object": args.blend_object,
        "license": args.license,
        "source_url": args.source_url,
        "author": args.author,
        "commercial_use": args.commercial_use,
        "modification_allowed": args.modification,
        "redistribution_allowed": args.redistribution,
        "attribution": args.attribution,
        "has_rig": args.has_rig,
        "animations": [],
    })
    problems = validate(catalog)
    if problems:
        for p in problems:
            print("NG: " + p)
        return 1
    Path(args.manifest).write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("登録しました: {}".format(args.id))
    print("素材本体を {} に置いてください。".format(LOCAL_DIR / args.file))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default=str(DEFAULT_PATH))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    sub.add_parser("list")
    sub.add_parser("check-files")
    p = sub.add_parser("add")
    p.add_argument("--id", required=True)
    p.add_argument("--category", required=True, choices=CATEGORIES)
    p.add_argument("--file", required=True, help="assets/local/ からの相対パス")
    p.add_argument("--description", default="")
    p.add_argument("--blend-object", default="")
    p.add_argument("--license", required=True)
    p.add_argument("--source-url", required=True)
    p.add_argument("--author", required=True)
    p.add_argument("--commercial-use", required=True)
    p.add_argument("--modification", required=True)
    p.add_argument("--redistribution", required=True)
    p.add_argument("--attribution", required=True)
    p.add_argument("--has-rig", action="store_true")
    args = parser.parse_args()
    return {"validate": cmd_validate, "list": cmd_list,
            "check-files": cmd_check_files, "add": cmd_add}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
