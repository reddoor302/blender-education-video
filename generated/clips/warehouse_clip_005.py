# -*- coding: utf-8 -*-
"""冷蔵倉庫マニュアル：商品をカゴ台車に積む"""

import edu_lib as edu

FPS = 30
FRAME_END = FPS * 30

SUBTITLES = [
    (0, 5, "袋詰めと送り状の貼り付けが\n終わった商品を運びます。"),
    (5, 12, "商品をカゴ台車に積みます。"),
    (12, 22, "商品を順番に積み重ねます。"),
    (22, 27, "商品をカゴ台車にまとめます。"),
    (27, 30, "この作業を繰り返します。")
]

edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground(size=(30, 22))

# マテリアル
blue = edu.mat("worker_blue", (0.16, 0.32, 0.62))
dark = edu.mat("dark_text", (0.08, 0.10, 0.13))
metal = edu.mat("cart_metal", (0.48, 0.53, 0.58))
product = edu.mat("product_color", (0.85, 0.72, 0.40))
wheel = edu.mat("wheel_black", (0.08, 0.09, 0.11))
table = edu.mat("table_color", (0.35, 0.40, 0.46))

# 作業員
worker = edu.person(
    "Worker",
    shirt=(0.20, 0.38, 0.68),
    pants=(0.18, 0.22, 0.30),
    hat=True
)
edu.key(worker, 1, loc=(-4.3, -1.6, 0))
edu.key(worker, FRAME_END, loc=(-4.3, -1.6, 0))
edu.bend_while_working(worker, 90, 750)

# 作業台
edu.box("WorkTable", (-3.0, 0.8, 0.85), (3.0, 1.8, 0.25), table)

# カゴ台車の下部フレーム
edu.box("CartBase", (3.0, 0.5, 0.35), (2.2, 1.5, 0.15), metal)

# カゴ台車の支柱
for x in (2.0, 4.0):
    for y in (-0.15, 1.15):
        edu.box(
            "CartPost",
            (x, y, 1.65),
            (0.10, 0.10, 2.6),
            metal
        )

# カゴ台車の上部フレーム
edu.box("CartTop", (3.0, 0.5, 2.95), (2.2, 1.5, 0.10), metal)

# 車輪
for x in (2.1, 3.9):
    for y in (-0.05, 1.05):
        edu.cylinder(
            "CartWheel",
            (x, y, 0.18),
            0.22,
            0.12,
            wheel,
            rot=(1.5708, 0, 0)
        )

# 商品4個を作成して順番に台車へ積む
for i in range(4):
    obj = edu.box(
        "ProductPack{}".format(i + 1),
        (-3.0, 0.4, 1.35 + i * 0.02),
        (0.75, 0.65, 0.35),
        product
    )

    start = 90 + i * 120
    end = start + 60

    target = (
        2.45 + (i % 2) * 0.85,
        0.1 + (i // 2) * 0.75,
        0.65 + (i // 2) * 0.55
    )

    edu.key(obj, 1, loc=(-3.0, 0.4, 1.35 + i * 0.02))
    edu.key(obj, start, loc=(-3.0, 0.4, 1.35 + i * 0.02))
    edu.key(obj, end, loc=target)
    edu.key(obj, FRAME_END, loc=target)

# 説明ラベル
edu.label(
    "MainTitle",
    "商品をカゴ台車に積む",
    (0, -1.3, 4.2),
    size=0.65
)

edu.label(
    "TableLabel",
    "作業台",
    (-3.0, -0.7, 2.2),
    size=0.45
)

edu.label(
    "CartLabel",
    "カゴ台車",
    (3.0, -0.8, 3.5),
    size=0.45
)

# 字幕
edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)

edu.camera("front", target_loc=(0, 0, 1.7), lens=50)
edu.lights()

print("[EDU] シーン5：商品をカゴ台車に積む")
