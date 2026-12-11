#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汎用教育動画ジェネレーター：Blender MVP

プロジェクトのルートフォルダから実行:
  blender -b -P blender/render_lesson.py -- --lesson content/json-basics/lesson.json --preview

追加オプション:
  --config config/render_settings.json
  --output output/sample.mp4
  --full

Blender同梱Pythonと標準ライブラリのみを使用します。
"""
import argparse
import json
import os
import sys
import textwrap
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser(description="教材JSONからMP4動画を生成します。")
    parser.add_argument("--lesson", default="content/json-basics/lesson.json")
    parser.add_argument("--config", default="config/render_settings.json")
    parser.add_argument("--output", default="")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--full", action="store_true")
    return parser.parse_args(argv)


def resolve_path(value):
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def load_json(path):
    file_path = resolve_path(path)
    if not file_path.exists():
        raise FileNotFoundError("ファイルが見つかりません: {}".format(file_path))
    with file_path.open("r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def validate_lesson(data):
    required = ["schema_version", "lesson_id", "title", "category", "language", "template", "scenes"]
    missing = [key for key in required if key not in data]
    if missing:
        raise ValueError("教材JSONに必須項目がありません: {}".format(", ".join(missing)))
    if not isinstance(data["scenes"], list) or not data["scenes"]:
        raise ValueError("scenesは1件以上の配列にしてください。")

    supported = {"title", "explanation", "code_explanation", "concept", "steps",
                 "comparison", "list", "quiz", "summary"}
    scene_ids = set()
    for index, item in enumerate(data["scenes"], start=1):
        for key in ("scene_id", "type", "duration_sec", "title"):
            if key not in item:
                raise ValueError("シーン{}に必須項目{}がありません。".format(index, key))
        if item["scene_id"] in scene_ids:
            raise ValueError("scene_idが重複しています: {}".format(item["scene_id"]))
        scene_ids.add(item["scene_id"])
        if item["type"] not in supported:
            raise ValueError("未対応のシーンタイプです: {}".format(item["type"]))
        if not isinstance(item["duration_sec"], (int, float)) or item["duration_sec"] <= 0:
            raise ValueError("duration_secは0より大きい数値にしてください。")
    return True


def color_value(value, default):
    if isinstance(value, (list, tuple)) and len(value) == 4:
        return tuple(float(x) for x in value)
    return default


def make_material(name, color):
    material = bpy.data.materials.new(name=name)
    material.diffuse_color = color
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    if shader:
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Roughness"].default_value = 0.85
    return material


def add_box(name, location, dimensions, material, bevel=0.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel:
        modifier = obj.modifiers.new("RoundedEdges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 2
        obj.modifiers.new("WeightedNormals", "WEIGHTED_NORMAL")
    return obj


def find_font(configured_path):
    candidates = [configured_path] if configured_path else []
    candidates.extend([
        "C:/Windows/Fonts/meiryo.ttc",
        "C:/Windows/Fonts/YuGothM.ttc",
        "C:/Windows/Fonts/msgothic.ttc",
        "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
    ])
    for candidate in candidates:
        if candidate and os.path.isfile(candidate):
            try:
                return bpy.data.fonts.load(candidate)
            except Exception as error:
                print("WARNING: フォントを読み込めません: {} ({})".format(candidate, error))
    print("WARNING: 日本語フォントが見つかりません。config/render_settings.jsonのfont_pathを設定してください。")
    return bpy.data.fonts.get("Bfont")


def add_text(name, body, location, size, material, font, align="LEFT", line_spacing=1.2):
    curve = bpy.data.curves.new(name=name + "Curve", type="FONT")
    curve.body = body
    curve.size = size
    curve.align_x = align
    curve.space_line = line_spacing
    if font:
        curve.font = font
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.data.materials.append(material)
    return obj


def wrap_text(value, width):
    result = []
    for paragraph in str(value or "").splitlines() or [""]:
        if not paragraph:
            result.append("")
        else:
            result.extend(textwrap.wrap(paragraph, width=width, break_long_words=True,
                                        break_on_hyphens=False) or [""])
    return "\n".join(result)


def animate_visibility(objects, first_frame, last_frame):
    for obj in objects:
        obj.hide_render = True
        obj.keyframe_insert(data_path="hide_render", frame=1)
        obj.hide_render = False
        obj.keyframe_insert(data_path="hide_render", frame=first_frame)
        obj.keyframe_insert(data_path="hide_render", frame=last_frame)
        obj.hide_render = True
        obj.keyframe_insert(data_path="hide_render", frame=last_frame + 1)
        # Blender 4.x/5.x action APIs differ; visibility keys still work if this
        # optional interpolation adjustment is unavailable.
        try:
            action = obj.animation_data.action
            for fcurve in action.fcurves:
                for point in fcurve.keyframe_points:
                    point.interpolation = "CONSTANT"
        except Exception:
            pass


def build_lesson_scene(lesson, settings, args):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    bg = color_value(settings.get("background_color"), (0.035, 0.055, 0.09, 1.0))
    accent = color_value(settings.get("accent_color"), (0.15, 0.72, 0.78, 1.0))
    foreground = color_value(settings.get("text_color"), (0.94, 0.96, 1.0, 1.0))
    muted = color_value(settings.get("muted_color"), (0.62, 0.69, 0.78, 1.0))

    mat_board = make_material("BoardMaterial", bg)
    mat_card = make_material("CardMaterial", (0.075, 0.105, 0.16, 1.0))
    mat_accent = make_material("AccentMaterial", accent)
    mat_text = make_material("TextMaterial", foreground)
    mat_muted = make_material("MutedMaterial", muted)
    font = find_font(settings.get("font_path", ""))

    bpy.ops.object.camera_add(location=(0, 0, 22))
    camera = bpy.context.object
    camera.name = "LessonCamera"
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 16.0
    bpy.context.scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(0, 0, 12))
    light = bpy.context.object
    light.name = "MainAreaLight"
    light.data.energy = 1600
    light.data.shape = "DISK"
    light.data.size = 14

    add_box("BackgroundBoard", (0, 0, -1.0), (16.0, 9.0, 0.3), mat_board, 0.12)

    scene = bpy.context.scene
    # Blender 5.x uses BLENDER_EEVEE; earlier releases may expose EEVEE_NEXT.
    available_engines = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in available_engines else "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = int(settings.get("resolution_x", 1280))
    scene.render.resolution_y = int(settings.get("resolution_y", 720))
    scene.render.resolution_percentage = 100
    scene.render.fps = int(settings.get("fps", 30))
    scene.world.color = (0.025, 0.03, 0.05)

    is_preview = args.preview and not args.full
    if is_preview:
        scale = float(settings.get("preview_scale", 0.5))
        scene.render.resolution_percentage = max(25, min(100, int(scale * 100)))

    frame_cursor = 1
    scene_count = len(lesson["scenes"])
    preview_duration = float(settings.get("preview_seconds_per_scene", 2))

    for index, item in enumerate(lesson["scenes"], start=1):
        duration = float(item["duration_sec"])
        if is_preview:
            duration = min(duration, preview_duration)
        frame_count = max(1, int(round(duration * scene.render.fps)))
        first_frame = frame_cursor
        last_frame = frame_cursor + frame_count - 1
        objects = []

        objects.append(add_box("SceneCard_{:02d}".format(index), (0, 0, -0.35),
                               (14.4, 7.4, 0.35), mat_card, 0.16))
        objects.append(add_box("SceneAccent_{:02d}".format(index), (-6.75, 0, -0.05),
                               (0.16, 6.8, 0.12), mat_accent, 0.04))
        objects.append(add_text("SceneCounter_{:02d}".format(index),
                                "{:02d} / {:02d}".format(index, scene_count),
                                (-6.5, 3.05, 0.25), 0.28, mat_muted, font))

        title = wrap_text(item.get("title", lesson["title"]), 26)
        objects.append(add_text("SceneTitle_{:02d}".format(index), title,
                                (-6.5, 2.15, 0.25), 0.68, mat_text, font, line_spacing=1.1))

        body = item.get("body", "")
        if body:
            objects.append(add_text("SceneBody_{:02d}".format(index),
                                    wrap_text(body, 40), (-6.45, 0.65, 0.25),
                                    0.34, mat_muted, font, line_spacing=1.35))

        if item["type"] == "code_explanation" and item.get("code"):
            objects.append(add_box("CodePanel_{:02d}".format(index), (0, -1.65, -0.05),
                                   (12.8, 3.0, 0.16), mat_board, 0.12))
            objects.append(add_text("CodeText_{:02d}".format(index), str(item["code"]),
                                    (-5.95, -0.55, 0.2), 0.30, mat_text, font,
                                    line_spacing=1.25))
        elif item["type"] in ("steps", "list") and item.get("items"):
            entries = "\n".join("・" + str(value) for value in item["items"])
            objects.append(add_text("SceneItems_{:02d}".format(index),
                                    wrap_text(entries, 36), (-6.4, -0.8, 0.25),
                                    0.36, mat_text, font, line_spacing=1.4))

        if item.get("narration"):
            narration = "音声原稿： " + wrap_text(item["narration"], 44)
            objects.append(add_text("Narration_{:02d}".format(index), narration,
                                    (-6.45, -3.05, 0.25), 0.20, mat_muted, font))

        animate_visibility(objects, first_frame, last_frame)
        frame_cursor = last_frame + 1

    scene.frame_start = 1
    scene.frame_end = frame_cursor - 1
    scene.frame_set(1)
    return scene


def configure_video_output(scene, settings, output_path):
    # Blender 5.x changed the format selector: set media_type to VIDEO first.
    # This prevents the "FFMPEG not found" enum error seen when media_type is IMAGE.
    image_settings = scene.render.image_settings
    try:
        image_settings.media_type = "VIDEO"
    except Exception:
        pass
    try:
        image_settings.file_format = "FFMPEG"
    except Exception as error:
        raise RuntimeError(
            "動画形式FFMPEGを設定できません。Blenderのバージョンと出力形式のAPIを確認してください。"
        ) from error

    scene.render.ffmpeg.format = settings.get("file_format", "MPEG4")
    scene.render.ffmpeg.codec = settings.get("video_codec", "H264")
    try:
        scene.render.ffmpeg.audio_codec = settings.get("audio_codec", "AAC")
    except Exception:
        pass
    image_settings.color_mode = "RGB"
    scene.render.filepath = str(output_path)


def main():
    args = parse_args()
    lesson_path = resolve_path(args.lesson)
    config_path = resolve_path(args.config)

    lesson = load_json(lesson_path)
    settings = load_json(config_path) if config_path.exists() else {}
    validate_lesson(lesson)

    scene = build_lesson_scene(lesson, settings, args)

    if args.output:
        output_path = resolve_path(args.output)
    else:
        output_dir = resolve_path(settings.get("output_dir", "output"))
        suffix = "-preview" if args.preview and not args.full else ""
        output_path = output_dir / (lesson["lesson_id"] + suffix + ".mp4")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    configure_video_output(scene, settings, output_path)
    blend_path = output_path.with_suffix(".blend")
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    print("教材: {}".format(lesson["title"]))
    print("シーン数: {}".format(len(lesson["scenes"])))
    print("出力先: {}".format(output_path))
    bpy.ops.render.render(animation=True)
    print("生成処理が終了しました: {}".format(output_path))


if __name__ == "__main__":
    main()
