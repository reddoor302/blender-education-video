#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ChatGPTが生成したBlender Pythonスクリプトを実行してBlend/MP4を保存する。

実行例:
blender -b -P blender/run_generated_script.py -- --script generated/blender_script.py --preview
"""
import argparse
import datetime
import json
import os
import runpy
import sys
import traceback
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]


def load_settings():
    """レンダリング設定の単一の読み込み元。

    優先順位: CLI引数 > config/render_settings.json > コード内既定値。
    """
    settings = {"resolution_x": 1920, "resolution_y": 1080,
                "fps": 30, "preview_scale": 0.5}
    config = ROOT / "config" / "render_settings.json"
    if config.is_file():
        settings.update(json.loads(config.read_text(encoding="utf-8")))
    return settings


def check_generated_code(script_path):
    """実行前にAST安全検査を行う（多層防御の一層。サンドボックスではない）。"""
    sys.path.insert(0, str(ROOT / "scripts"))
    import code_safety
    problems = code_safety.check_file(script_path)
    if problems:
        raise ValueError(
            "生成コードの安全検査に不合格です:\n" + "\n".join(problems))


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--script", default="generated/blender_script.py")
    parser.add_argument("--output-dir", default="output")
    parser.add_argument("--name", default="lesson")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--resolution", default=None,
                        help="例: 1920x1080（省略時はconfig/render_settings.json）")
    parser.add_argument("--fps", type=int, default=None,
                        help="省略時はconfig/render_settings.json")
    parser.add_argument("--frame-start", type=int, default=0,
                        help="レンダリング開始フレーム（0=スクリプト設定）")
    parser.add_argument("--frame-end", type=int, default=0,
                        help="レンダリング終了フレーム（0=スクリプト設定）")
    return parser.parse_args(argv)


def project_path(value):
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def write_log(output_dir, name, status, args, script_path, error=None):
    """レンダリング結果を render_log.json / render.log に残す。

    失敗したクリップだけ再生成するための材料になる。
    """
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        record = {
            "name": name,
            "status": status,
            "script": str(script_path),
            "preview": bool(args.preview),
            "resolution": args.resolution,
            "fps": args.fps,
            "frame_start": args.frame_start,
            "frame_end": args.frame_end,
            "blender_version": bpy.app.version_string,
            "finished_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "error": error,
        }
        (output_dir / "render_log.json").write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        lines = ["status: " + status, "script: " + str(script_path),
                 "blender: " + bpy.app.version_string,
                 "finished_at: " + record["finished_at"]]
        if error:
            lines += ["", "error_type: " + error["type"],
                      "error_message: " + error["message"], "",
                      error["traceback"]]
        (output_dir / "render.log").write_text(
            "\n".join(lines) + "\n", encoding="utf-8")
    except Exception:
        traceback.print_exc()


def main():
    args = parse_args()
    script_path = project_path(args.script).resolve()
    output_dir = project_path(args.output_dir).resolve()
    if not script_path.is_file():
        raise FileNotFoundError("生成Pythonファイルが見つかりません: {}".format(script_path))

    output_dir.mkdir(parents=True, exist_ok=True)
    settings = load_settings()
    if args.resolution is None:
        args.resolution = "{}x{}".format(
            settings["resolution_x"], settings["resolution_y"])
    if args.fps is None:
        args.fps = int(settings["fps"])
    try:
        width, height = [int(x) for x in args.resolution.lower().split("x", 1)]
    except Exception:
        raise ValueError("--resolutionは例: 1920x1080 の形式で指定してください")
    check_generated_code(script_path)

    os.environ["EDU_VIDEO_PROJECT_ROOT"] = str(ROOT)
    os.environ["EDU_VIDEO_OUTPUT_DIR"] = str(output_dir)
    sys.path.insert(0, str(ROOT / "blender" / "lib"))

    # 生成コードはBlenderプロセス内で通常のPythonコードとして実行される。
    # このラッパーはサンドボックスではない。実行前に必ずコードを確認すること。
    print("[EDU] Script: {}".format(script_path))
    runpy.run_path(str(script_path), run_name="__main__")

    scene = bpy.context.scene
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = (
        int(settings["preview_scale"] * 100) if args.preview else 100)
    scene.render.fps = args.fps
    if args.frame_start:
        scene.frame_start = args.frame_start
    if args.frame_end:
        scene.frame_end = args.frame_end

    blend_path = output_dir / (args.name + ("-preview" if args.preview else "") + ".blend")
    video_path = output_dir / (args.name + ("-preview" if args.preview else "") + ".mp4")
    scene.render.filepath = str(video_path)

    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    # Blender 5.3: メディア種別をVideoに切り替え、FFmpeg設定を行う。
    # image_settings.file_formatへFFMPEGを設定しない（画像形式の列挙値ではない）。
    # 旧バージョン（4.0等）にはmedia_typeが無いのでfile_formatで指定する。
    if hasattr(scene.render.image_settings, "media_type"):
        scene.render.image_settings.media_type = "VIDEO"
    else:
        scene.render.image_settings.file_format = "FFMPEG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.render.ffmpeg.audio_codec = "AAC"

    print("[EDU] Rendering: {}".format(video_path))
    bpy.ops.render.render(animation=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print("[EDU] 完了")
    print("[EDU] Blend: {}".format(blend_path))
    print("[EDU] MP4: {}".format(video_path))
    write_log(output_dir, args.name, "success", args, script_path)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        traceback.print_exc()
        # 失敗ログを残してから終了する（該当クリップだけ再生成するため）
        try:
            _args = parse_args()
            write_log(project_path(_args.output_dir).resolve(), _args.name,
                      "failed", _args,
                      project_path(_args.script).resolve(),
                      error={"type": type(exc).__name__,
                             "message": str(exc),
                             "traceback": traceback.format_exc()})
        except Exception:
            traceback.print_exc()
        raise
