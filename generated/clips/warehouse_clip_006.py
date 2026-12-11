# -*- coding: utf-8 -*-
"""冷蔵倉庫マニュアル：作業のまとめ・重要事項"""

import edu_lib as edu

FPS = 30
FRAME_END = FPS * 30

SUBTITLES = [
    (0, 5, "作業の流れを振り返りましょう。"),
    (5, 11, "商品を専用袋に1〜4個入れます。"),
    (11, 16, "袋を閉じて、送り状を貼ります。"),
    (16, 21, "商品をカゴ台車に積みます。"),
    (21, 26, "この1から3の作業を繰り返します。"),
    (26, 30, "冷蔵倉庫は約10℃です。防寒着を準備しましょう。")
]

edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground(size=(30, 22))

# マテリアル
blue = edu.mat("worker_blue", (0.16, 0.32, 0.62))
green = edu.mat("step_green", (0.18, 0.58, 0.38))
yellow = edu.mat("step_yellow", (0.95, 0.72, 0.18))
red = edu.mat("warning_red", (0.82, 0.16, 0.12))
white = edu.mat("white", (0.95, 0.95, 0.92))
dark = edu.mat("dark_text", (0.08, 0.10, 0.13))
bag = edu.mat("bag_color", (0.20, 0.55, 0.48))
product = edu.mat("product_color", (0.85, 0.72, 0.40))
metal = edu.mat("cart_metal", (0.48, 0.53, 0.58))

# 作業員
worker = edu.person(
    "Worker",
    shirt=(0.20, 0.38, 0.68),
    pants=(0.18, 0.22, 0.30),
    hat=True
)
edu.key(worker, 1, loc=(-7, 0, 0))
edu.key(worker, FRAME_END, loc=(-7, 0, 0))

# 3段階の作業を表すパネル
panel_positions = [-4.5, 0, 4.5]
panel_colors = [green, yellow, bag]
panel_titles = ["1. 袋に入れる", "2. 袋を閉じる", "3. 台車に積む"]

for i, x in enumerate(panel_positions):
    edu.box(
        "StepPanel{}".format(i + 1),
        (x, 0.5, 2.0),
        (3.4, 0.25, 3.0),
        panel_colors[i]
    )
    edu.label(
        "StepTitle{}".format(i + 1),
        panel_titles[i],
        (x, -0.2, 3.8),
        size=0.42
    )

# 1番目：袋と商品
edu.box("BagBottom", (-4.5, -0.1, 1.4), (1.7, 0.8, 0.12), bag)
edu.box("Product1", (-4.8, -0.1, 1.75), (0.65, 0.5, 0.3), product)
edu.box("Product2", (-4.1, -0.1, 1.75), (0.65, 0.5, 0.3), product)

# 2番目：閉じた袋と送り状
edu.box("ClosedBag", (0, -0.1, 1.8), (1.8, 0.8, 1.0), bag)
edu.box("ShippingLabel", (0, -0.54, 1.8), (0.7, 0.06, 0.45), white)

# 3番目：カゴ台車と商品
edu.box("CartBase", (4.5, 0.0, 0.8), (1.8, 1.0, 0.12), metal)
for x in (3.7, 5.3):
    for y in (-0.4, 0.4):
        edu.box("CartPost", (x, y, 1.8), (0.08, 0.08, 2.0), metal)

for i in range(3):
    edu.box(
        "CartProduct{}".format(i + 1),
        (4.0 + (i % 2) * 0.8, -0.1, 1.05 + (i // 2) * 0.5),
        (0.7, 0.6, 0.3),
        product
    )

# 注意事項パネル
edu.box("WarningPanel", (0, -2.0, 0.6), (10.5, 0.18, 0.9), red)
edu.label(
    "WarningText",
    "約10℃の冷蔵倉庫：防寒着を準備",
    (0, -2.2, 1.0),
    size=0.45
)

edu.label(
    "MainTitle",
    "作業の流れと重要事項",
    (0, -1.0, 5.0),
    size=0.7
)

# 字幕
edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)

edu.camera("front", target_loc=(0, 0, 1.8), lens=38)
edu.lights()

print("[EDU] シーン6：作業のまとめ・重要事項")
