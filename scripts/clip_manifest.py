#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""クリップマニフェストの作成・検証・進捗確認。

マニフェストはクリップの順番・依存関係・尺・成果物パスを管理する
補助データです。動画生成の本体はBlender Pythonスクリプトです。

使い方:
    python scripts/clip_manifest.py init --project "教材名" --clips 3
    python scripts/clip_manifest.py validate
    python scripts/clip_manifest.py status
    python scripts/clip_manifest.py check-files
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PATH = ROOT / "output" / "final" / "manifest.json"
STATUSES = ("planned", "scripted", "rendered", "joined", "done", "failed")


def clip_entry(index):
    cid = "clip_{:03d}".format(index)
    return {
        "clip_id": cid,
        "title": "",
        "script": "script/clips/{}.md".format(cid),
        "blender_script": "generated/clips/{}.py".format(cid),
        "subtitles": "script/subtitles/{}.json".format(cid),
        "video": "output/clips/{0}/{0}.mp4".format(cid),
        "srt": "output/clips/{0}/{0}.srt".format(cid),
        "duration_seconds": 0.0,
        "depends_on": [],
        "status": "planned",
    }


def load_manifest(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate(manifest):
    """問題点のリストを返す。空なら正常。"""
    problems = []
    clips = manifest.get("clips")
    if not isinstance(clips, list) or not clips:
        return ["clips が空、またはリストではありません"]
    ids = []
    for i, clip in enumerate(clips):
        cid = clip.get("clip_id")
        if not cid:
            problems.append("clips[{}] に clip_id がありません".format(i))
            continue
        if cid in ids:
            problems.append("clip_id が重複しています: {}".format(cid))
        ids.append(cid)
        duration = clip.get("duration_seconds", 0)
        if not isinstance(duration, (int, float)) or duration < 0:
            problems.append("{}: duration_seconds が不正です".format(cid))
        if clip.get("status", "planned") not in STATUSES:
            problems.append("{}: status が不正です: {}".format(cid, clip.get("status")))
    id_set = set(ids)
    for clip in clips:
        for dep in clip.get("depends_on", []):
            if dep not in id_set:
                problems.append("{}: 依存先 {} が存在しません".format(clip.get("clip_id"), dep))
            if dep == clip.get("clip_id"):
                problems.append("{}: 自分自身に依存しています".format(dep))
    # 循環依存チェック（DFS）
    graph = {c["clip_id"]: list(c.get("depends_on", [])) for c in clips if c.get("clip_id")}
    visiting, visited = set(), set()

    def dfs(node, trail):
        if node in visiting:
            problems.append("循環依存があります: {}".format(" -> ".join(trail + [node])))
            return
        if node in visited:
            return
        visiting.add(node)
        for dep in graph.get(node, []):
            if dep in graph:
                dfs(dep, trail + [node])
        visiting.discard(node)
        visited.add(node)

    for node in graph:
        dfs(node, [])
    return problems


def cumulative_offsets(manifest):
    """各クリップの開始オフセット（秒）のリストを返す。"""
    offsets, total = [], 0.0
    for clip in manifest["clips"]:
        offsets.append(total)
        total += float(clip.get("duration_seconds", 0) or 0)
    return offsets


def cmd_init(args):
    path = Path(args.manifest)
    if path.exists() and not args.force:
        print("既に存在します（上書きは --force）: {}".format(path))
        return 1
    manifest = {
        "project": args.project,
        "fps": args.fps,
        "clips": [clip_entry(i + 1) for i in range(args.clips)],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    print("作成しました: {}（{}クリップ）".format(path, args.clips))
    print("各クリップの title と duration_seconds を記入してください。")
    return 0


def cmd_validate(args):
    manifest = load_manifest(args.manifest)
    problems = validate(manifest)
    if problems:
        for p in problems:
            print("NG: " + p)
        return 1
    total = sum(float(c.get("duration_seconds", 0) or 0) for c in manifest["clips"])
    print("OK: {}クリップ、合計 {:.1f} 秒".format(len(manifest["clips"]), total))
    return 0


def cmd_status(args):
    manifest = load_manifest(args.manifest)
    offsets = cumulative_offsets(manifest)
    for clip, offset in zip(manifest["clips"], offsets):
        print("{} 開始 {:7.1f}s 尺 {:6.1f}s 状態 {:9s} {}".format(
            clip["clip_id"], offset, float(clip.get("duration_seconds", 0) or 0),
            clip.get("status", "planned"), clip.get("title", "")))
    return 0


def cmd_check_files(args):
    manifest = load_manifest(args.manifest)
    missing = 0
    for clip in manifest["clips"]:
        for key in ("script", "blender_script", "subtitles", "video", "srt"):
            rel = clip.get(key)
            if rel and not (ROOT / rel).exists():
                print("未作成: {} ({})".format(rel, clip["clip_id"]))
                missing += 1
    print("未作成ファイル: {}件".format(missing))
    return 0 if missing == 0 else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default=str(DEFAULT_PATH))
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init")
    p.add_argument("--project", default="")
    p.add_argument("--clips", type=int, default=1)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--force", action="store_true")
    sub.add_parser("validate")
    sub.add_parser("status")
    sub.add_parser("check-files")
    args = parser.parse_args()
    return {"init": cmd_init, "validate": cmd_validate,
            "status": cmd_status, "check-files": cmd_check_files}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
