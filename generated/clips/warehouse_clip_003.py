# -*- coding: utf-8 -*-
"""冷蔵倉庫マニュアル：商品を専用袋に入れる"""

import edu_lib as edu

FPS = 30
FRAME_END = FPS * 35

SUBTITLES = [
    (0, 5, "作業手順：商品を専用袋に入れます。"),
    (5, 12, "商品を1〜4個用意します。"),
    (12, 24, "商品を一つずつ専用袋に入れます。"),
    (24, 30, "袋の中に商品をまとめます。"),
    (30, 35, "次は袋を閉じて、送り状を貼ります。")
]

edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground(size=(30, 22))

# マテリアル
blue = edu.mat("worker_blue", (0.16, 0.32, 0.62))
dark = edu.mat("dark_text", (0.08, 0.10, 0.13))
bag_color = edu.mat("bag_color", (0.20, 0.55, 0.48))
product_color = edu.mat("product_color", (0.85, 0.72, 0.40))
table_color = edu.mat("table_color", (0.35, 0.40, 0.46))
white = edu.mat("white", (0.95, 0.95, 0.92))

# 作業員
worker = edu.person(
    "Worker",
    shirt=(0.20, 0.38, 0.68),
    pants=(0.18, 0.22, 0.30),
    hat=True
)
edu.key(worker, 1, loc=(-7, 0, 0))
edu.key(worker, FRAME_END, loc=(-7, 0, 0))

# 作業台
edu.box("WorkTable", (0, 1.0, 0.85), (5.5, 2.0, 0.25), table_color)
edu.box("TableLeg1", (-2.3, 1.7, 0.4), (0.18, 0.18, 0.8), dark)
edu.box("TableLeg2", (2.3, 1.7, 0.4), (0.18, 0.18, 0.8), dark)
edu.box("TableLeg3", (-2.3, 0.3, 0.4), (0.18, 0.18, 0.8), dark)
edu.box("TableLeg4", (2.3, 0.3, 0.4), (0.18, 0.18, 0.8), dark)

# 専用袋（底と四方の壁）
edu.box("BagBottom", (0, 0.0, 1.08), (2.0, 1.5, 0.12), bag_color)
edu.box("BagWallBack", (0, 0.68, 1.48), (2.0, 0.12, 0.8), bag_color)
edu.box("BagWallLeft", (-0.94, 0, 1.48), (0.12, 1.3, 0.8), bag_color)
edu.box("BagWallRight", (0.94, 0, 1.48), (0.12, 1.3, 0.8), bag_color)

# 商品4個。右側から袋の中へ順番に移動
products = []
for i in range(4):
    obj = edu.box(
        "ProductPack{}".format(i + 1),
        (5.0, 0.0, 1.45 + i * 0.03),
        (0.72, 0.48, 0.28),
        product_color
    )
    products.append(obj)

# 商品を1個ずつ袋に入れるアニメーション
for i, obj in enumerate(products):
    start = 150 + i * 150
    end = start + 45

    edu.key(obj, 1, loc=(5.0, 0.0, 1.45 + i * 0.03))
    edu.key(obj, start, loc=(5.0, 0.0, 1.45 + i * 0.03))
    edu.key(obj, end, loc=(-0.35 + (i % 2) * 0.65,
                           -0.25 + (i // 2) * 0.45,
                           1.35 + i * 0.08))
    edu.key(obj, FRAME_END, loc=(-0.35 + (i % 2) * 0.65,
                                 -0.25 + (i // 2) * 0.45,
                                 1.35 + i * 0.08))

# 説明ラベル
edu.label("MainTitle", "商品を専用袋に入れる", (0, -1.2, 4.2), size=0.75)
edu.label("Step1", "商品を1〜4個用意", (5.0, -0.8, 2.5), size=0.45)
edu.label("Step2", "専用袋に入れる", (0, -1.0, 2.5), size=0.45)
edu.label("Step3", "袋の中に商品をまとめる", (0, -1.0, 3.0), size=0.4)

# 字幕
edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)

# カメラ・照明
edu.camera("front", target_loc=(0, 0, 1.5), lens=38)
edu.lights()

print("[EDU] シーン3：商品を専用袋に入れる")
