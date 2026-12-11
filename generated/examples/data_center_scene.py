# -*- coding: utf-8 -*-
"""サンプル：ローポリ風データセンターの簡易シーン。Blender 5.3.1向け。"""
import bpy
import math
from mathutils import Vector

# 初期化
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    pass

def mat(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    return m

grass = mat("PastelGrass", (0.66, 0.82, 0.48))
floor_mat = mat("PaleFloor", (0.91, 0.91, 0.84))
wall_mat = mat("WarmWhite", (0.88, 0.88, 0.83))
dark = mat("ServerDark", (0.12, 0.16, 0.18))
blue = mat("GridBlue", (0.30, 0.56, 0.82))
orange = mat("CableOrange", (0.95, 0.48, 0.16))
green = mat("TreeGreen", (0.20, 0.55, 0.25))
black = mat("LabelBlack", (0.04, 0.04, 0.04))
cream = mat("LabelCream", (1.0, 0.91, 0.79))

def cube(name, loc, scale, material, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("SoftEdges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        o.modifiers.new("WeightedNormals", "WEIGHTED_NORMAL")
    return o

def text(body, loc, size, material, align="CENTER"):
    c = bpy.data.curves.new("Text", "FONT")
    c.body = body
    c.size = size
    c.align_x = align
    o = bpy.data.objects.new(body, c)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.data.materials.append(material)
    return o

# 背景と床
cube("Ground", (0, 0, -0.28), (28, 20, 0.5), grass, 0)
cube("DataCenterPlot", (0, 0, 0), (18, 9, 0.18), floor_mat, 0.04)
for x in range(-9, 10):
    cube("GridX", (x, 0, 0.105), (0.025, 9, 0.012), blue, 0)
for y in range(-4, 5):
    cube("GridY", (0, y, 0.105), (18, 0.025, 0.012), blue, 0)

# データセンター本体とサーバー列
cube("DataCenterBuilding", (0, 0, 0.42), (8.5, 5.0, 0.55), wall_mat)
for row in (-1.0, 0.0, 1.0):
    for i in range(8):
        x = -3.4 + i * 0.95
        cube("ServerRack", (x, row, 1.05), (0.72, 0.62, 0.9), dark, 0.025)
        for z in range(3):
            cube("ServerLED", (x, row - 0.315, 0.85 + z * 0.18), (0.28, 0.018, 0.035), green, 0)

# 冷却設備
for x in (5.4, 6.8, 8.2):
    cube("CoolingUnit", (x, 0.2, 0.72), (1.0, 1.4, 1.3), wall_mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.42, depth=0.12, location=(x, -0.53, 1.4))
    bpy.context.object.name = "CoolingFan"
    bpy.context.object.data.materials.append(blue)

# 変電設備・電池・発電機の簡易表現
for x in (-7.1, -6.0, -4.9):
    cube("PowerUnit", (x, 2.2, 0.65), (0.75, 0.8, 1.0), dark)
cube("BatteryBank", (-5.8, -1.6, 0.48), (2.4, 1.0, 0.75), wall_mat)
for x in (-6.5, -5.8, -5.1):
    cube("Generator", (x, -3.1, 0.48), (0.8, 0.9, 0.8), orange)

# 木
for x, y in [(-10, -5), (-6, 6), (0, 6), (7, 6), (10, -4)]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.12, depth=0.8, location=(x, y, 0.35))
    bpy.context.object.data.materials.append(orange)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.55, location=(x, y, 0.95))
    bpy.context.object.data.materials.append(green)

# ラベル用テキスト（カメラに向けて配置する簡易3D文字）
text("DATA CENTER", (0, -5.4, 2.4), 0.8, black)
text("SERVER", (0, 0, 2.15), 0.35, cream)
text("COOLING", (6.8, -1.4, 2.15), 0.32, black)

# カメラ・照明
bpy.ops.object.light_add(type="AREA", location=(0, -4, 13))
light = bpy.context.object
light.data.energy = 1800
light.data.shape = "DISK"
light.data.size = 12

bpy.ops.object.camera_add(location=(18, -23, 22))
camera = bpy.context.object
direction = Vector((0, 0, 0.3)) - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 30
bpy.context.scene.camera = camera

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 90
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.image_settings.color_mode = "RGB"
scene.world.color = (0.65, 0.78, 0.9)
scene.render.film_transparent = False
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.fps = 30

# カメラを少し寄せる短いアニメーション
camera.data.ortho_scale = 34
camera.data.keyframe_insert(data_path="ortho_scale", frame=1)
camera.data.ortho_scale = 29
camera.data.keyframe_insert(data_path="ortho_scale", frame=90)
