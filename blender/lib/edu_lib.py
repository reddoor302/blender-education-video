# -*- coding: utf-8 -*-
"""Blender共通ライブラリ（ローポリ教育動画用）。

ChatGPTが生成するクリップ別スクリプトから import して使う。
blender/run_generated_script.py が blender/lib を sys.path に追加する。

使い方:
    import edu_lib as edu
    edu.setup_scene(fps=30, frame_end=300)
    edu.ground()
    worker = edu.person("Worker", shirt=(0.85, 0.3, 0.25))
    edu.key(worker, 1, loc=(-4, 0, 0))
    edu.key(worker, 120, loc=(4, 0, 0))
    edu.captions([(0, 4, "字幕1"), (4, 8, "字幕2")], fps=30)

注意:
- テロップ（字幕バー）は画面下部に置く。高い位置に置くと
  シーン中央を覆って人物や設備が隠れてしまう。
- Action.fcurves などバージョンで変わるAPIには触れない。
- レンダリングエンジンは自動判定する（Eevee系を優先）。
"""
import math
import os

import bpy

# ------------------------------------------------------------
# テーマ（themes/<name>.json）
# ------------------------------------------------------------
THEME = {
    "colors": {
        "background": [0.62, 0.80, 0.94],
        "ground": [0.42, 0.72, 0.42],
        "caption_board": [0.12, 0.28, 0.45],
        "caption_text": [1.0, 1.0, 1.0],
        "label_board": [0.97, 0.95, 0.88],
        "label_text": [0.10, 0.10, 0.12],
        "card_board": [0.98, 0.85, 0.35],
        "card_text": [0.12, 0.12, 0.14],
        "accent": [0.92, 0.38, 0.25],
    },
    "caption": {"board_width": 13.5, "board_height": 1.5, "text_size": 0.95},
}


def theme_color(key, default=(1.0, 1.0, 1.0)):
    value = THEME.get("colors", {}).get(key, default)
    return tuple(value[:3])


def load_theme(name="lowpoly_edu"):
    """themes/<name>.json を読み込んで標準ビジュアルを適用する。"""
    import json
    path = os.path.join(_project_root(), "themes", name + ".json")
    with open(path, encoding="utf-8") as f:
        loaded = json.load(f)
    THEME["colors"].update(loaded.get("colors", {}))
    THEME["caption"].update(loaded.get("caption", {}))
    THEME["name"] = loaded.get("name", name)
    return THEME


# ------------------------------------------------------------
# シーン初期化
# ------------------------------------------------------------

def setup_scene(fps=30, frame_end=300, resolution=(1920, 1080),
                background=None, theme="lowpoly_edu"):
    if theme:
        try:
            load_theme(theme)
        except Exception:
            pass  # テーマが無くても既定色で続行する
    if background is None:
        background = (*theme_color("background"), 1.0)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras,
                  bpy.data.lights, bpy.data.materials):
        for item in list(block):
            if item.users == 0:
                block.remove(item)
    scene = bpy.context.scene

    # 教育用動画向けに色をはっきり表示する
    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
        scene.view_settings.exposure = 0.0
        scene.view_settings.gamma = 1.0
    except Exception as e:
        print("[EDU] Color management setting:", e)

    engines = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    if "BLENDER_EEVEE_NEXT" in engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in engines:
        scene.render.engine = "BLENDER_EEVEE"
    else:
        scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    eevee = getattr(scene, "eevee", None)
    if eevee is not None and hasattr(eevee, "taa_render_samples"):
        eevee.taa_render_samples = 16
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = frame_end
    try:
        scene.eevee.taa_render_samples = 32
    except Exception:
        pass
    world = bpy.data.worlds.new("World") if not bpy.data.worlds else bpy.data.worlds[0]
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*_srgb_to_linear(background), 1.0)
        bg.inputs[1].default_value = 0.45
    _materials.clear()
    return scene


# ------------------------------------------------------------
# 日本語フォント
# ------------------------------------------------------------
_FONT_CANDIDATES = [
    "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "C:\\Windows\\Fonts\\YuGothB.ttc",
    "C:\\Windows\\Fonts\\meiryob.ttc",
    "C:\\Windows\\Fonts\\msgothic.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]
_font = None
_font_searched = False


def jp_font():
    global _font, _font_searched
    if not _font_searched:
        _font_searched = True
        for path in _FONT_CANDIDATES:
            if os.path.exists(path):
                try:
                    _font = bpy.data.fonts.load(path)
                    break
                except Exception:
                    pass
    return _font


# ------------------------------------------------------------
# 基本形状
# ------------------------------------------------------------
_materials = {}


def _srgb_to_linear(color):
    """テーマやコードで指定する色はsRGB前提。Blender内部の
    リニア色に変換しないと全体が青白く色あせて見える。"""
    def convert(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(convert(c) for c in color[:3])


def mat(name, color, roughness=0.8):
    if name in _materials:
        return _materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*_srgb_to_linear(color), 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
    _materials[name] = m
    return m


def _finish(obj, material=None, parent=None, name=None):
    if name:
        obj.name = name
    if material is not None and hasattr(obj.data, "materials"):
        obj.data.materials.append(material)
    if parent is not None:
        obj.parent = parent
    return obj


def box(name, loc, scale, material, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.scale = scale
    return _finish(obj, material, parent, name)


def cylinder(name, loc, radius, depth, material, parent=None, rot=(0, 0, 0), vertices=12):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rot)
    return _finish(bpy.context.active_object, material, parent, name)


def sphere(name, loc, radius, material, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=10, radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.scale = scale
    return _finish(obj, material, parent, name)


def cone(name, loc, radius, depth, material, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(
        vertices=12, radius1=radius, radius2=0.0, depth=depth,
        location=loc, rotation=rot)
    return _finish(bpy.context.active_object, material, parent, name)


def empty(name, loc=(0, 0, 0)):
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.empty_display_size = 0.3
    return obj


def text_obj(name, body, loc, size, material, parent=None, rot_x_deg=65):
    bpy.ops.object.text_add(location=loc, rotation=(math.radians(rot_x_deg), 0, 0))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.body = body
    obj.data.size = size
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"
    obj.data.extrude = 0.02
    font = jp_font()
    if font is not None:
        obj.data.font = font
    if material is not None:
        obj.data.materials.append(material)
    if parent is not None:
        obj.parent = parent
    # 文字の影が板に落ちて二重に見えるのを防ぐ
    try:
        obj.visible_shadow = False
    except Exception:
        pass
    if material is not None:
        try:
            material.shadow_method = "NONE"
        except Exception:
            pass
    return obj


# ------------------------------------------------------------
# アニメーション補助
# ------------------------------------------------------------

def key(obj, frame, loc=None, rot=None, scale=None):
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert(data_path="location", frame=frame)
    if rot is not None:
        obj.rotation_euler = rot
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale
        obj.keyframe_insert(data_path="scale", frame=frame)


def key_visible(obj, frame, visible):
    obj.hide_render = not visible
    obj.hide_viewport = not visible
    obj.keyframe_insert(data_path="hide_render", frame=max(1, frame))
    obj.keyframe_insert(data_path="hide_viewport", frame=max(1, frame))


def show_between(obj, start_frame, end_frame, frame_end=None):
    """start_frame～end_frame の間だけ表示する（子オブジェクト含む）。"""
    parts = [obj] + list(obj.children_recursive)
    for part in parts:
        key_visible(part, 1, start_frame == 1)
        if start_frame > 1:
            key_visible(part, start_frame - 1, False)
            key_visible(part, start_frame, True)
        if frame_end is None or end_frame < frame_end:
            key_visible(part, end_frame, True)
            key_visible(part, end_frame + 1, False)


def bend_while_working(worker, start_frame, end_frame, angle_deg=24):
    """作業中に前かがみを繰り返す。"""
    f = start_frame
    while f <= end_frame:
        angle = math.radians(angle_deg) if (f // 12) % 2 == 0 else math.radians(6)
        key(worker, f, rot=(angle, 0, 0))
        f += 12
    key(worker, end_frame + 8, rot=(0, 0, 0))


# ------------------------------------------------------------
# 標準パーツ
# ------------------------------------------------------------

def ground(color=None, size=(38, 24)):
    return box("Ground", (0, 0, -0.25), (size[0], size[1], 0.5),
               mat("ground", color or theme_color("ground")))


def tree(name, loc, scale=1.0):
    root = empty(name, loc)
    cylinder("Trunk", (0, 0, 0.8 * scale), 0.22 * scale, 1.6 * scale,
             mat("wood", (0.60, 0.42, 0.25)), parent=root)
    cone("Leaves", (0, 0, 2.6 * scale), 1.25 * scale, 2.6 * scale,
         mat("leaf", (0.20, 0.58, 0.28)), parent=root)
    return root


def building(name, loc, size=(6, 3.4, 4.4), sign_text=None,
             body_color=(0.86, 0.84, 0.80), roof_color=(0.55, 0.34, 0.28)):
    root = empty(name, loc)
    w, d, h = size
    box("Body", (0, 0, h / 2), (w, d, h), mat(name + "_body", body_color), parent=root)
    box("Roof", (0, 0, h + 0.22), (w + 0.5, d + 0.5, 0.45),
        mat(name + "_roof", roof_color), parent=root)
    glass = mat("glass", (0.42, 0.66, 0.86), roughness=0.25)
    cols = max(2, int(w // 1.6))
    rows = max(2, int(h // 1.5))
    for ix in range(cols):
        for iz in range(rows):
            x = -w / 2 + (ix + 0.5) * (w / cols)
            box("Window", (x, -d / 2 - 0.05, 0.9 + iz * 1.45),
                (0.9, 0.08, 0.95), glass, parent=root)
    if sign_text:
        box("SignBoard", (0, -d / 2 - 0.08, h - 0.55), (w * 0.85, 0.12, 0.95),
            mat("sign", (0.96, 0.86, 0.32)), parent=root)
        text_obj("SignText", sign_text, (0, -d / 2 - 0.28, h - 0.55), 0.72,
                 mat("text_dark", (0.10, 0.10, 0.12)), parent=root)
    return root


def person(name, shirt=(0.85, 0.30, 0.25), pants=(0.25, 0.30, 0.45),
           hat=True, skin=(0.96, 0.76, 0.60)):
    """簡単な人型モデル（球・円柱・直方体）。原点が足元。"""
    root = empty(name, (0, 0, 0))
    shirt_m = mat(name + "_shirt", shirt)
    pants_m = mat(name + "_pants", pants)
    skin_m = mat("skin", skin)
    black = mat("black", (0.08, 0.08, 0.08))
    cylinder("LegL", (-0.17, 0, 0.45), 0.13, 0.9, pants_m, parent=root)
    cylinder("LegR", (0.17, 0, 0.45), 0.13, 0.9, pants_m, parent=root)
    box("ShoeL", (-0.17, -0.10, 0.07), (0.26, 0.44, 0.14), black, parent=root)
    box("ShoeR", (0.17, -0.10, 0.07), (0.26, 0.44, 0.14), black, parent=root)
    cylinder("Torso", (0, 0, 1.28), 0.34, 0.85, shirt_m, parent=root)
    cylinder("ArmL", (-0.48, -0.16, 1.22), 0.10, 0.78, shirt_m, parent=root,
             rot=(math.radians(38), 0, math.radians(14)))
    cylinder("ArmR", (0.48, -0.16, 1.22), 0.10, 0.78, shirt_m, parent=root,
             rot=(math.radians(38), 0, math.radians(-14)))
    sphere("HandL", (-0.58, -0.42, 0.92), 0.11, skin_m, parent=root)
    sphere("HandR", (0.58, -0.42, 0.92), 0.11, skin_m, parent=root)
    sphere("Head", (0, 0, 1.98), 0.30, skin_m, parent=root)
    if hat:
        hat_m = mat("hat", (0.92, 0.82, 0.55))
        cylinder("HatBrim", (0, 0, 2.20), 0.46, 0.07, hat_m, parent=root)
        sphere("HatTop", (0, 0, 2.28), 0.30, hat_m, parent=root, scale=(1, 1, 0.62))
    return root


def label(name, body, loc, size=0.6, board=True):
    """説明ラベル（明るい板＋文字）。"""
    root = empty(name, loc)
    if board:
        width = max(1.6, len(body) * size * 0.95)
        box("LabelBoard", (0, 0.06, 0), (width, 0.1, size * 1.7),
            mat("label_board", theme_color("label_board")), parent=root,
            rot=(math.radians(-25), 0, 0))
    text_obj("LabelText", body, (0, -0.08, 0), size,
             mat("text_dark", (0.10, 0.10, 0.12)), parent=root)
    return root


def captions(items, fps=30, frame_end=None):
    """画面下部の字幕バー。items は (開始秒, 終了秒, 本文) のリスト。

    字幕バーは手前・低い位置に置くこと。高い位置に置くと
    シーン中央を覆って人物や設備が隠れてしまう。
    """
    board = box("CaptionBoard", (0, -8.2, 1.55), (13.5, 0.18, 1.5),
                mat("caption_board", theme_color("caption_board"), roughness=0.5),
                rot=(math.radians(-25), 0, 0))
    white = mat("text_white", theme_color("caption_text"), roughness=0.4)
    for start, end, body in items:
        cap = text_obj("Caption", body, (0, -8.48, 1.6), 0.95, white)
        show_between(cap, int(start * fps) + 1, int(end * fps), frame_end=frame_end)
    return board


def summary_board(body, start_frame, frame_end):
    """最後のまとめボード。"""
    board = box("InfoBoard", (0, -2.5, 3.4), (11.5, 0.2, 4.8),
                mat("white", (0.97, 0.97, 0.97)), rot=(math.radians(-25), 0, 0))
    text = text_obj("InfoText", body, (0, -2.88, 3.45), 0.95,
                    mat("text_dark", (0.10, 0.10, 0.12)))
    show_between(board, start_frame, frame_end, frame_end=frame_end)
    show_between(text, start_frame, frame_end, frame_end=frame_end)
    return board


# ------------------------------------------------------------
# カメラ・ライト
# ------------------------------------------------------------
CAMERA_PRESETS = {
    "overview": (0, -23, 16),      # 斜め俯瞰（標準）
    "front": (0, -20, 7),          # 正面
    "close": (0, -13, 6),          # クローズアップ
    "top": (0, -8, 24),            # 真上寄り
}


def camera(preset="overview", target_loc=(0, 0.3, 1.0), lens=34):
    target = empty("CameraTarget", target_loc)
    bpy.ops.object.camera_add(location=CAMERA_PRESETS.get(preset, CAMERA_PRESETS["overview"]))
    cam = bpy.context.active_object
    cam.name = "Camera"
    cam.data.lens = lens
    con = cam.constraints.new(type="TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam


def lights(sun_energy=2.2):
    bpy.ops.object.light_add(type="SUN", location=(8, -6, 18))
    sun = bpy.context.active_object
    sun.data.energy = sun_energy
    sun.rotation_euler = (math.radians(48), 0, math.radians(35))
    bpy.ops.object.light_add(type="AREA", location=(0, -10, 14))
    fill = bpy.context.active_object
    fill.data.energy = 250
    fill.data.shape = "DISK"
    fill.data.size = 13
    fill.rotation_euler = (math.radians(55), 0, 0)
    return sun


# ------------------------------------------------------------
# 素材ライブラリ読み込み
# ------------------------------------------------------------
_PROCEDURAL = {
    "person": lambda name: person(name),
    "building": lambda name: building(name, (0, 0, 0)),
    "tree": lambda name: tree(name, (0, 0, 0)),
}


def _project_root():
    root = os.environ.get("EDU_VIDEO_PROJECT_ROOT")
    if root:
        return root
    # blender/lib/edu_lib.py から2つ上がプロジェクトルート
    return os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))))


def load_asset(asset_id, loc=(0, 0, 0), scale=1.0, rot_z_deg=0, name=None):
    """素材カタログ（assets/asset_manifest.json）から素材を読み込む。

    対応形式: procedural（edu_lib簡易形状）、blend（オブジェクトappend、
    アクションも一緒に読み込む）、glb/gltf、fbx、obj。
    素材本体は assets/local/ 配下に置く。戻り値は配置用Empty。
    """
    import json
    root = _project_root()
    manifest_path = os.path.join(root, "assets", "asset_manifest.json")
    with open(manifest_path, encoding="utf-8") as f:
        catalog = json.load(f)
    asset = None
    for entry in catalog.get("assets", []):
        if entry.get("id") == asset_id:
            asset = entry
            break
    if asset is None:
        raise ValueError("素材がカタログにありません: {}".format(asset_id))

    root_obj = empty(name or asset_id, loc)
    root_obj.scale = (scale, scale, scale)
    root_obj.rotation_euler = (0, 0, math.radians(rot_z_deg))
    fmt = asset.get("format")

    if fmt == "procedural":
        kind = asset["file"].split(":", 1)[-1]
        if kind not in _PROCEDURAL:
            raise ValueError("未対応のprocedural素材です: {}".format(kind))
        obj = _PROCEDURAL[kind](asset_id)
        obj.parent = root_obj
        return root_obj

    path = os.path.join(root, "assets", "local", asset["file"])
    if not os.path.exists(path):
        raise FileNotFoundError(
            "素材ファイルがありません: {}（ライセンス: {}）".format(
                path, asset.get("license")))
    before = set(bpy.data.objects)
    if fmt == "blend":
        obj_name = asset.get("blend_object")
        with bpy.data.libraries.load(path, link=False) as (data_from, data_to):
            if obj_name not in data_from.objects:
                raise ValueError(
                    "{} にオブジェクト {} がありません（候補: {}）".format(
                        path, obj_name, data_from.objects[:10]))
            data_to.objects = [obj_name]
            # 人物アニメーション等も一緒に読み込む
            data_to.actions = list(data_from.actions)
        for obj in data_to.objects:
            if obj is not None:
                bpy.context.scene.collection.objects.link(obj)
    elif fmt in ("glb", "gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif fmt == "fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif fmt == "obj":
        if hasattr(bpy.ops.wm, "obj_import"):
            bpy.ops.wm.obj_import(filepath=path)
        else:
            bpy.ops.import_scene.obj(filepath=path)
    else:
        raise ValueError("未対応の素材形式です: {}".format(fmt))

    for obj in set(bpy.data.objects) - before:
        if obj.parent is None:
            obj.parent = root_obj
    return root_obj


# ------------------------------------------------------------
# 表示コンポーネント（タイトル・章カード・比較・手順・強調）
# ------------------------------------------------------------

def title_card(title, subtitle="", start_frame=1, end_frame=90, frame_end=None):
    """冒頭のタイトルカード（中央の大きな板）。"""
    root = empty("TitleCard", (0, -3.5, 4.2))
    box("TitleBoard", (0, 0.1, 0), (9.5, 0.18, 3.6),
        mat("card_board", theme_color("card_board")), parent=root,
        rot=(math.radians(-25), 0, 0))
    text_obj("TitleText", title, (0, -0.45, 0.45), 1.35,
             mat("card_text", theme_color("card_text")), parent=root)
    if subtitle:
        text_obj("TitleSub", subtitle, (0, -0.45, -0.85), 0.75,
                 mat("card_text", theme_color("card_text")), parent=root)
    show_between(root, start_frame, end_frame, frame_end=frame_end)
    return root


def chapter_card(body, start_frame=1, end_frame=None, frame_end=None):
    """右上の年代・章・テーマカード。"""
    root = empty("ChapterCard", (4.4, -6.0, 6.1))
    width = max(3.2, len(body) * 0.52)
    box("ChapterBoard", (0, 0.08, 0), (width, 0.14, 1.25),
        mat("card_board", theme_color("card_board")), parent=root,
        rot=(math.radians(-25), 0, 0))
    text_obj("ChapterText", body, (0, -0.4, 0), 0.66,
             mat("card_text", theme_color("card_text")), parent=root)
    if end_frame is not None:
        show_between(root, start_frame, end_frame, frame_end=frame_end)
    return root


def info_card(title, lines, loc=(0, -3.0, 3.8), start_frame=1,
              end_frame=None, frame_end=None):
    """情報カード（見出し＋箇条書き）。"""
    root = empty("InfoCard", loc)
    height = 1.5 + len(lines) * 0.85
    box("InfoCardBoard", (0, 0.1, 0), (11.0, 0.16, height),
        mat("label_board", theme_color("label_board")), parent=root,
        rot=(math.radians(-25), 0, 0))
    body = title + "\n" + "\n".join("・" + line for line in lines)
    text_obj("InfoCardText", body, (0, -0.45, 0), 0.78,
             mat("label_text", theme_color("label_text")), parent=root)
    if end_frame is not None:
        show_between(root, start_frame, end_frame, frame_end=frame_end)
    return root


def comparison_card(left_title, left_lines, right_title, right_lines,
                    start_frame=1, end_frame=None, frame_end=None):
    """左右比較カード。"""
    root = empty("ComparisonCard", (0, -3.2, 3.9))
    for x, title, lines, color in [
            (-3.4, left_title, left_lines, (0.35, 0.60, 0.90)),
            (3.4, right_title, right_lines, (0.92, 0.55, 0.30))]:
        box("CompareBoard", (x, 0.1, 0), (6.2, 0.16, 4.4),
            mat("compare_" + title, color), parent=root,
            rot=(math.radians(-25), 0, 0))
        body = title + "\n" + "\n".join(lines)
        text_obj("CompareText", body, (x, -0.45, 0), 0.85,
                 mat("text_white", theme_color("caption_text")), parent=root)
    if end_frame is not None:
        show_between(root, start_frame, end_frame, frame_end=frame_end)
    return root


def step_cards(steps, active_index=0, loc=(0, -5.5, 4.9)):
    """手順カード列。active_index の手順だけ強調色にする。"""
    root = empty("StepCards", loc)
    count = len(steps)
    for i, step in enumerate(steps):
        x = (i - (count - 1) / 2) * 4.3
        color = theme_color("accent") if i == active_index else (0.80, 0.84, 0.88)
        box("StepBoard", (x, 0.08, 0), (3.9, 0.14, 1.5),
            mat("step_{}".format(i), color), parent=root,
            rot=(math.radians(-25), 0, 0))
        text_color = theme_color("caption_text") if i == active_index \
            else theme_color("label_text")
        text_obj("StepText", "{}. {}".format(i + 1, step), (x, -0.4, 0), 0.58,
                 mat("step_text_{}".format(i), text_color), parent=root)
    return root


def highlight_ring(loc, radius=1.4, start_frame=1, end_frame=None, frame_end=None):
    """説明対象を囲む強調リング（地面に置く円環）。"""
    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius, minor_radius=0.09,
        major_segments=36, minor_segments=8,
        location=(loc[0], loc[1], 0.12))
    ring = bpy.context.active_object
    ring.name = "HighlightRing"
    ring.data.materials.append(mat("accent", theme_color("accent")))
    if end_frame is not None:
        show_between(ring, start_frame, end_frame, frame_end=frame_end)
    return ring


def arrow(from_loc, to_loc, start_frame=1, end_frame=None, frame_end=None):
    """2点間を結ぶ矢印（円柱＋円錐）。"""
    import mathutils
    a = mathutils.Vector(from_loc)
    b = mathutils.Vector(to_loc)
    direction = b - a
    length = direction.length
    root = empty("Arrow", tuple((a + b) / 2))
    shaft = cylinder("ArrowShaft", (0, 0, 0), 0.09, max(0.1, length - 0.55),
                     mat("accent", theme_color("accent")), parent=root)
    head = cone("ArrowHead", (0, 0, length / 2 - 0.28), 0.30, 0.6,
                mat("accent", theme_color("accent")), parent=root)
    quat = direction.to_track_quat("Z", "Y")
    root.rotation_euler = quat.to_euler()
    if end_frame is not None:
        show_between(root, start_frame, end_frame, frame_end=frame_end)
    return root


def code_card(title, code_lines, loc=(0, -3.2, 4.0), start_frame=1,
              end_frame=None, frame_end=None, highlight_line=None):
    """プログラミング教材用のコード表示カード（濃色背景）。"""
    root = empty("CodeCard", loc)
    height = 1.7 + len(code_lines) * 0.95
    box("CodeBoard", (0, 0.1, 0), (11.5, 0.16, height),
        mat("code_board", (0.10, 0.13, 0.20), roughness=0.5), parent=root,
        rot=(math.radians(-25), 0, 0))
    if highlight_line is not None and 0 <= highlight_line < len(code_lines):
        y_offset = height / 2 - 2.30 - highlight_line * 0.95
        box("CodeHighlight", (0, -0.35, y_offset), (10.8, 0.05, 0.85),
            mat("accent", theme_color("accent")), parent=root,
            rot=(math.radians(-25), 0, 0))
    body = title + "\n" + "\n".join(code_lines)
    text_obj("CodeText", body, (0, -0.85, 0), 0.80,
             mat("code_text", (0.85, 0.95, 0.85), roughness=0.4), parent=root)
    if end_frame is not None:
        show_between(root, start_frame, end_frame, frame_end=frame_end)
    return root


def shelf(name, loc, levels=3, box_color=(0.78, 0.62, 0.42)):
    """倉庫の棚（段ボール箱付き）。"""
    root = empty(name, loc)
    frame_mat = mat("shelf_frame", (0.35, 0.45, 0.60))
    carton = mat("carton", box_color)
    for x in (-2.2, 2.2):
        box("ShelfPost", (x, 0, 1.8), (0.22, 1.1, 3.6), frame_mat, parent=root)
    for level in range(levels):
        z = 0.35 + level * 1.25
        box("ShelfBoard", (0, 0, z), (4.7, 1.15, 0.14), frame_mat, parent=root)
        for i in range(3):
            if (level + i) % 4 == 3:
                continue
            box("Carton", (-1.5 + i * 1.5, 0, z + 0.55), (1.25, 0.95, 0.95),
                carton, parent=root)
    return root


def forklift(name, loc=(0, 0, 0), body_color=(0.95, 0.70, 0.15)):
    """簡単なフォークリフト。"""
    root = empty(name, loc)
    body = mat("forklift", body_color)
    black = mat("black", (0.08, 0.08, 0.08))
    box("ForkBody", (0, 0.3, 0.75), (1.5, 2.2, 1.1), body, parent=root)
    box("ForkCabin", (0, 0.55, 1.95), (1.35, 1.3, 1.3),
        mat("glass", (0.42, 0.66, 0.86), roughness=0.25), parent=root)
    for x in (-0.62, 0.62):
        box("Mast", (x, -0.95, 1.7), (0.16, 0.16, 3.4), black, parent=root)
        box("Fork", (x, -1.75, 0.18), (0.22, 1.5, 0.09), black, parent=root)
    for x, y, r in [(-0.8, -0.55, 0.42), (0.8, -0.55, 0.42),
                    (-0.8, 1.05, 0.32), (0.8, 1.05, 0.32)]:
        cylinder("Wheel", (x, y, r), r, 0.28, black, parent=root,
                 rot=(0, math.radians(90), 0))
    return root


# ------------------------------------------------------------
# 共通動作部品（Phase 3）
# 生成コードは個別にキーフレームを書かず、これらを組み合わせる。
# ------------------------------------------------------------

def move_arc(obj, start_frame, end_frame, to_loc, arc_height=0.8):
    """放物線を描いて移動する（持ち上げて運ぶ動き）。"""
    from_loc = tuple(obj.location)
    mid_frame = (start_frame + end_frame) // 2
    mid_loc = ((from_loc[0] + to_loc[0]) / 2,
               (from_loc[1] + to_loc[1]) / 2,
               max(from_loc[2], to_loc[2]) + arc_height)
    key(obj, start_frame, loc=from_loc)
    key(obj, mid_frame, loc=mid_loc)
    key(obj, end_frame, loc=to_loc)


def pick_up(obj, start_frame, end_frame, lift=0.9):
    """その場で持ち上げる。"""
    loc = tuple(obj.location)
    key(obj, start_frame, loc=loc)
    key(obj, end_frame, loc=(loc[0], loc[1], loc[2] + lift))


def put_into(obj, start_frame, end_frame, into_loc, arc_height=0.9):
    """容器（袋・箱）の中へ入れる。"""
    move_arc(obj, start_frame, end_frame, into_loc, arc_height=arc_height)


def seal(flap, start_frame, end_frame, closed_deg=-100):
    """袋の口などのフラップを回転させて閉じる。"""
    key(flap, start_frame, rot=(0, 0, 0))
    key(flap, end_frame, rot=(math.radians(closed_deg), 0, 0))


def attach_label(label_obj, start_frame, end_frame, target_loc,
                 arc_height=0.5):
    """送り状などのラベルを対象へ貼り付ける位置まで運ぶ。"""
    move_arc(label_obj, start_frame, end_frame, target_loc,
             arc_height=arc_height)


def stack_items(items, start_frame, per_item_frames, base_loc,
                columns=2, dx=0.85, dy=0.75, dz=0.55, arc_height=1.0):
    """複数アイテムを順番に積み付ける。終了フレームを返す。"""
    frame = start_frame
    for i, obj in enumerate(items):
        col = i % columns
        row = (i // columns) % 2
        level = i // (columns * 2)
        target = (base_loc[0] + col * dx,
                  base_loc[1] + row * dy,
                  base_loc[2] + level * dz)
        move_arc(obj, frame, frame + per_item_frames, target,
                 arc_height=arc_height)
        frame += per_item_frames
    return frame


def cage_cart(name, loc=(0, 0, 0), frame_color=(0.35, 0.40, 0.46)):
    """カゴ台車。戻り値のルートを move_cart で移動できる。"""
    root = empty(name, loc)
    metal = mat("cart_metal", frame_color, roughness=0.4)
    black = mat("black", (0.08, 0.08, 0.08))
    box("CartBase", (0, 0, 0.35), (2.2, 1.5, 0.1), metal, parent=root)
    for x in (-1.05, 1.05):
        for y in (-0.7, 0.7):
            box("CartPost", (x, y, 1.65), (0.1, 0.1, 2.6), metal, parent=root)
    for z in (1.1, 1.9, 2.9):
        box("CartRailF", (0, -0.7, z), (2.2, 0.08, 0.08), metal, parent=root)
        box("CartRailB", (0, 0.7, z), (2.2, 0.08, 0.08), metal, parent=root)
        box("CartRailL", (-1.05, 0, z), (0.08, 1.5, 0.08), metal, parent=root)
        box("CartRailR", (1.05, 0, z), (0.08, 1.5, 0.08), metal, parent=root)
    for x in (-0.9, 0.9):
        for y in (-0.55, 0.55):
            cylinder("CartWheel", (x, y, 0.18), 0.18, 0.1, black,
                     parent=root, rot=(math.radians(90), 0, 0))
    return root


def move_cart(cart, start_frame, end_frame, to_loc):
    """台車を水平移動する（積んだ荷物は子にしておくこと）。"""
    from_loc = tuple(cart.location)
    key(cart, start_frame, loc=from_loc)
    key(cart, end_frame, loc=(to_loc[0], to_loc[1], from_loc[2]))


def frame_camera(objects, lens=42, margin=1.25, height=7):
    """対象オブジェクト群が収まるようカメラ位置と注視点を自動調整する。"""
    xs, ys, zs = [], [], []
    for obj in objects:
        loc = obj.location
        xs.append(loc[0]); ys.append(loc[1]); zs.append(loc[2])
    center = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2,
              (min(zs) + max(zs)) / 2)
    span = max(max(xs) - min(xs), 4.0) * margin
    distance = span * 1.9
    target = empty("CameraTarget", (center[0], center[1], center[2] + 0.6))
    bpy.ops.object.camera_add(
        location=(center[0], center[1] - distance, height))
    cam = bpy.context.active_object
    cam.name = "Camera"
    cam.data.lens = lens
    con = cam.constraints.new(type="TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam


def pallet(name, loc=(0, 0, 0), wood_color=(0.72, 0.55, 0.35)):
    """木製パレット。"""
    root = empty(name, loc)
    wood = mat("pallet_wood", wood_color)
    for y in (-0.55, 0, 0.55):
        box("PalletBoard", (0, y, 0.16), (1.6, 0.28, 0.06), wood, parent=root)
        box("PalletBoardLow", (0, y, 0.03), (1.6, 0.28, 0.06), wood, parent=root)
    for x in (-0.65, 0, 0.65):
        for y in (-0.55, 0, 0.55):
            box("PalletBlock", (x, y, 0.095), (0.22, 0.22, 0.07),
                wood, parent=root)
    return root


def cardboard_stack(name, loc=(0, 0, 0), rows=2, cols=2, levels=2,
                    box_color=(0.78, 0.62, 0.42)):
    """段ボール箱の積み上げ。"""
    root = empty(name, loc)
    carton = mat("carton", box_color)
    tape = mat("carton_tape", (0.62, 0.48, 0.32))
    for level in range(levels):
        for row in range(rows):
            for col in range(cols):
                x = (col - (cols - 1) / 2) * 1.05
                y = (row - (rows - 1) / 2) * 0.85
                z = 0.4 + level * 0.82
                box("CardboardBox", (x, y, z), (1.0, 0.8, 0.8),
                    carton, parent=root)
                box("CardboardTape", (x, y, z + 0.41), (1.02, 0.18, 0.02),
                    tape, parent=root)
    return root


def conveyor(name, loc=(0, 0, 0), length=6.0,
             frame_color=(0.35, 0.40, 0.46)):
    """ベルトコンベア。"""
    root = empty(name, loc)
    metal = mat("conveyor_metal", frame_color, roughness=0.4)
    belt = mat("conveyor_belt", (0.15, 0.16, 0.18))
    box("ConveyorBelt", (0, 0, 0.95), (length, 1.1, 0.1), belt, parent=root)
    for x in (-length / 2 + 0.3, length / 2 - 0.3):
        for y in (-0.45, 0.45):
            box("ConveyorLeg", (x, y, 0.45), (0.12, 0.12, 0.9),
                metal, parent=root)
    for y in (-0.58, 0.58):
        box("ConveyorRail", (0, y, 1.1), (length, 0.06, 0.18),
            metal, parent=root)
    return root
