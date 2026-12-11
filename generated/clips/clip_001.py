# -*- coding: utf-8 -*-
"""
clip_001
script_version: 1.0
目的：冷蔵倉庫での返礼品出荷作業の概要紹介
必要素材：Blender基本図形のみ
Blender：5.3.1
尺：25秒 / 30FPS / 750フレーム
"""
import math
import edu_lib as edu

FPS = 30
DURATION_SECONDS = 25
FRAME_END = FPS * DURATION_SECONDS

SUBTITLES = [
    (0, 5, "冷蔵倉庫での返礼品の出荷作業です"),
    (5, 10, "商品を専用袋に入れて梱包します"),
    (10, 15, "冷蔵倉庫内は約10℃です"),
    (15, 20, "防寒着などを準備して作業します"),
    (20, 25, "袋詰め・封かん・積み付けを繰り返します"),
]

# --------------------------------------------------
# シーン初期化
# --------------------------------------------------
edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground(size=(40, 30))

# マテリアル
warehouse_color = edu.mat("warehouse_gray", (0.72, 0.78, 0.82))
floor_color = edu.mat("floor_gray", (0.78, 0.82, 0.84))
bag_color = edu.mat("special_bag", (0.20, 0.48, 0.78))
package_color = edu.mat("product_package", (0.88, 0.72, 0.43))
cart_color = edu.mat("cart_metal", (0.22, 0.27, 0.32))
wheel_color = edu.mat("wheel", (0.08, 0.09, 0.11))
white = edu.mat("white", (0.96, 0.96, 0.94))
accent = edu.mat("accent", (0.95, 0.40, 0.20))

# --------------------------------------------------
# 冷蔵倉庫
# --------------------------------------------------
warehouse = edu.building(
    "ColdWarehouse",
    (0, 5, 0),
    size=(15, 5, 7),
    sign_text="出荷作業エリア",
    body_color=(0.72, 0.79, 0.84),
    roof_color=(0.38, 0.48, 0.58)
)

# 倉庫内の床
edu.box(
    "WarehouseFloor",
    (0, 1.8, 0.04),
    (14.5, 4.5, 0.12),
    floor_color
)

# 冷蔵を示す温度計アイコン
thermo = edu.empty("Thermometer", (-6.2, -1.0, 0))
edu.box("ThermoBody", (0, 0, 2.1), (0.55, 0.25, 2.7), white, parent=thermo)
edu.cylinder("ThermoBulb", (0, -0.02, 0.75), 0.42, 0.35, accent, parent=thermo)
edu.box("ThermoRed", (0, -0.16, 1.45), (0.16, 0.08, 1.25), accent, parent=thermo)
edu.label("TemperatureLabel", "約10℃", (-6.2, -1.5, 4.0), size=0.72)

# --------------------------------------------------
# 作業員
# --------------------------------------------------
worker = edu.person(
    "WarehouseWorker",
    shirt=(0.25, 0.48, 0.72),
    pants=(0.20, 0.25, 0.32),
    hat=True
)
edu.key(worker, 1, loc=(-3.5, -1.4, 0))
edu.key(worker, FPS * 8, loc=(-2.0, -1.4, 0))
edu.key(worker, FPS * 17, loc=(-1.0, -1.4, 0))
edu.key(worker, FRAME_END, loc=(-1.0, -1.4, 0))
edu.bend_while_working(worker, FPS * 8, FPS * 18, angle_deg=12)

# --------------------------------------------------
# 専用袋と商品パック
# --------------------------------------------------
bag_root = edu.empty("SpecialBag", (0.0, -1.2, 0))
edu.box(
    "BagBody",
    (0, 0, 1.0),
    (1.5, 0.35, 1.8),
    bag_color,
    parent=bag_root
)
edu.box(
    "BagOpening",
    (0, -0.02, 1.95),
    (1.5, 0.38, 0.12),
    accent,
    parent=bag_root
)

# 商品パックを4個表示
for i in range(4):
    x = -0.55 + (i % 2) * 0.72
    y = -0.45 - (i // 2) * 0.42
    package = edu.box(
        "ProductPack{}".format(i + 1),
        (x, y, 0.65),
        (0.58, 0.35, 0.30),
        package_color
    )
    edu.key(package, 1, loc=(x - 2.5, y, 0.65))
    edu.key(package, FPS * 10, loc=(x, y, 0.65))
    edu.key(package, FRAME_END, loc=(x, y, 0.65))

edu.label("BagLabel", "専用袋", (0.0, -1.7, 3.0), size=0.65)

# --------------------------------------------------
# カゴ台車
# --------------------------------------------------
cart = edu.empty("CageCart", (5.0, -0.6, 0))

# 台車の底面
edu.box("CartBase", (0, 0, 0.75), (2.8, 1.8, 0.18), cart_color, parent=cart)

# 台車の支柱・柵
for x in (-1.3, 1.3):
    for y in (-0.8, 0.8):
        edu.box(
            "CartPost",
            (x, y, 2.0),
            (0.10, 0.10, 2.5),
            cart_color,
            parent=cart
        )

for z in (1.0, 1.8, 2.6):
    for y in (-0.8, 0.8):
        edu.box(
            "CartRail",
            (0, y, z),
            (2.7, 0.08, 0.08),
            cart_color,
            parent=cart
        )
    for x in (-1.3, 1.3):
        edu.box(
            "CartSideRail",
            (x, 0, z),
            (0.08, 1.6, 0.08),
            cart_color,
            parent=cart
        )

# 車輪
for x in (-1.1, 1.1):
    for y in (-0.65, 0.65):
        edu.cylinder(
            "CartWheel",
            (x, y, 0.32),
            0.28,
            0.18,
            wheel_color,
            parent=cart,
            rot=(0, math.radians(90), 0)
        )

# 台車に載せた商品
for i in range(3):
    edu.box(
        "CartProduct{}".format(i + 1),
        (-0.65 + i * 0.65, 0, 1.25),
        (0.55, 0.65, 0.38),
        package_color,
        parent=cart
    )

edu.label("CartLabel", "カゴ台車", (5.0, -1.4, 4.2), size=0.65)

# --------------------------------------------------
# 作業の流れを示すラベル
# --------------------------------------------------
edu.label("Step1", "① 袋に入れる", (-4.0, 2.0, 5.2), size=0.55)
edu.label("Step2", "② 封を閉じる・送り状", (0.0, 2.0, 5.2), size=0.55)
edu.label("Step3", "③ 台車へ積む", (4.0, 2.0, 5.2), size=0.55)

# --------------------------------------------------
# カメラ・照明
# --------------------------------------------------
cam = edu.camera(
    "overview",
    target_loc=(0, 0.8, 2.0),
    lens=38
)
edu.key(cam, 1, loc=(-2, -25, 15))
edu.key(cam, FPS * 12, loc=(0, -23, 13))
edu.key(cam, FRAME_END, loc=(2, -24, 14))

edu.lights(sun_energy=2.5)

# --------------------------------------------------
# タイトル・章・字幕
# --------------------------------------------------
edu.title_card(
    "冷蔵倉庫の出荷作業",
    "ふるさと納税 返礼品",
    start_frame=1,
    end_frame=FPS * 3,
    frame_end=FRAME_END
)

edu.chapter_card(
    "仕事の概要",
    start_frame=FPS * 3 + 1,
    end_frame=FRAME_END,
    frame_end=FRAME_END
)

edu.captions(
    SUBTITLES,
    fps=FPS,
    frame_end=FRAME_END
)

edu.summary_board(
    "今回の仕事\n"
    "冷蔵倉庫での返礼品出荷作業\n"
    "商品を専用袋に入れる\n"
    "封を閉じて送り状を貼る\n"
    "カゴ台車へ積み付ける",
    FPS * 20 + 1,
    FRAME_END
)

print("warehouse clip_001 ready:", FRAME_END, "frames")
