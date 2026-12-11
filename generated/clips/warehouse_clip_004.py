# -*- coding: utf-8 -*-
"""冷蔵倉庫マニュアル：袋を閉じて送り状を貼る"""

import edu_lib as edu

FPS = 30
FRAME_END = FPS * 30

SUBTITLES = [
    (0, 5, "袋詰めが終わったら、袋を閉じます。"),
    (5, 12, "袋の口をしっかり閉じます。"),
    (12, 19, "袋が閉じたことを確認します。"),
    (19, 25, "送り状を貼り付けます。"),
    (25, 30, "次は商品をカゴ台車に積みます。")
]

edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground(size=(30, 22))

# マテリアル
blue = edu.mat("worker_blue", (0.16, 0.32, 0.62))
bag_color = edu.mat("bag_color", (0.20, 0.55, 0.48))
seal_color = edu.mat("seal_color", (0.85, 0.25, 0.16))
label_color = edu.mat("label_white", (0.95, 0.95, 0.90))
dark = edu.mat("dark_text", (0.08, 0.10, 0.13))
table_color = edu.mat("table_color", (0.35, 0.40, 0.46))

# 作業員
worker = edu.person(
    "Worker",
    shirt=(0.20, 0.38, 0.68),
    pants=(0.18, 0.22, 0.30),
    hat=True
)
edu.key(worker, 1, loc=(-4.3, -1.6, 0))
edu.key(worker, FRAME_END, loc=(-4.3, -1.6, 0))
edu.bend_while_working(worker, 120, 780)

# 作業台
edu.box("WorkTable", (0, 1.0, 0.85), (5.5, 2.0, 0.25), table_color)

# 専用袋
edu.box("BagBody", (0, 0, 1.55), (2.8, 1.7, 1.0), bag_color)

# 袋の上部（閉じる部分）
edu.box("BagTop", (0, 0, 2.10), (2.8, 1.7, 0.12), bag_color)

# 封をする帯
seal = edu.box(
    "SealStrip",
    (0, -0.88, 2.15),
    (2.4, 0.08, 0.12),
    seal_color
)

# 送り状
shipping_label = edu.box(
    "ShippingLabel",
    (4.5, -0.9, 1.7),
    (1.0, 0.08, 0.65),
    label_color
)

# 送り状の文字
edu.label(
    "ShippingLabelText",
    "送り状",
    (4.5, -1.0, 2.5),
    size=0.45
)

# 送り状が袋の正面に移動する
edu.key(shipping_label, 1, loc=(4.5, -0.9, 1.7))
edu.key(shipping_label, 420, loc=(4.5, -0.9, 1.7))
edu.key(shipping_label, 510, loc=(0, -0.91, 1.65))
edu.key(shipping_label, FRAME_END, loc=(0, -0.91, 1.65))

# 封をする帯を表示
edu.key(seal, 1, loc=(0, -0.88, 2.15))
edu.key(seal, 180, loc=(0, -0.88, 2.15))
edu.key(seal, 270, loc=(0, -0.88, 2.15))
edu.key(seal, FRAME_END, loc=(0, -0.88, 2.15))

# 説明
edu.label(
    "MainTitle",
    "袋を閉じて送り状を貼る",
    (0, -1.4, 4.0),
    size=0.65
)

edu.label(
    "SealCaption",
    "袋の口を閉じる",
    (-3.5, -0.8, 3.0),
    size=0.45
)

edu.label(
    "LabelCaption",
    "送り状を貼る",
    (3.5, -0.8, 3.0),
    size=0.45
)

# 字幕
edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)

edu.camera("front", target_loc=(0, 0, 1.7), lens=50)
edu.lights()

print("[EDU] シーン4：袋を閉じて送り状を貼る")
