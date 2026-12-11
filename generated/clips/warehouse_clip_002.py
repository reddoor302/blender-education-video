# -*- coding: utf-8 -*-
"""冷蔵倉庫マニュアル：作業前の服装・持ち物"""
import edu_lib as edu

FPS = 30
FRAME_END = FPS * 30

edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground(size=(30, 22))

# 色
blue = edu.mat("jacket_blue", (0.16, 0.32, 0.62))
yellow = edu.mat("cap_yellow", (0.95, 0.75, 0.18))
glove = edu.mat("rubber_glove", (0.18, 0.55, 0.30))
white = edu.mat("mask_white", (0.92, 0.94, 0.96))
black = edu.mat("shoe_black", (0.08, 0.10, 0.13))
red = edu.mat("warning_red", (0.85, 0.12, 0.10))
dark = edu.mat("dark_text", (0.08, 0.10, 0.13))

# 作業員
worker = edu.person("Worker", shirt=(0.20, 0.38, 0.68),
                    pants=(0.18, 0.22, 0.30), hat=True)
edu.key(worker, 1, loc=(-6.4, -1.8, 0))
edu.key(worker, FPS * 15, loc=(-5.9, -1.8, 0))
edu.key(worker, FRAME_END, loc=(-6.4, -1.8, 0))

# 防寒着
edu.box("JacketBody", (-3.8, 0, 1.35), (1.35, 0.65, 1.65), blue)
edu.box("JacketLeftSleeve", (-4.65, 0, 1.35), (0.42, 0.55, 1.35), blue)
edu.box("JacketRightSleeve", (-2.95, 0, 1.35), (0.42, 0.55, 1.35), blue)
edu.label("JacketLabel", "防寒着", (-3.8, -0.9, 3.3), size=0.6)

# つば付き帽子
edu.cylinder("CapBrim", (-0.8, 0, 2.1), 0.75, 0.12, yellow)
edu.sphere("CapTop", (-0.8, 0, 2.25), 0.48, yellow,
           scale=(1, 1, 0.55))
edu.label("CapLabel", "つば付き帽子", (-0.8, -0.9, 3.3), size=0.52)

# ゴム付き作業手袋（左右）
edu.box("GloveLeft", (1.7, 0, 1.25), (0.48, 0.30, 0.75), glove)
edu.box("GloveRight", (2.35, 0, 1.25), (0.48, 0.30, 0.75), glove)
edu.label("GloveLabel", "ゴム付き作業手袋", (2.0, -0.9, 2.6), size=0.44)

# マスク
edu.box("Mask", (4.5, 0, 1.4), (1.0, 0.18, 0.55), white)
edu.label("MaskLabel", "マスク（必要に応じて）",
          (4.5, -0.9, 2.6), size=0.4)

# 安全靴・スニーカー
edu.box("SafetyShoeLeft", (5.6, -1.6, 0.25), (0.75, 1.0, 0.42), black)
edu.box("SafetyShoeRight", (6.5, -1.6, 0.25), (0.75, 1.0, 0.42), black)
edu.label("ShoesLabel", "安全靴（なければスニーカー）",
          (6.0, -2.2, 1.2), size=0.38)

# 禁止する服装
edu.box("ProhibitionBoard", (2.8, 4.6, 2.9), (6.5, 0.18, 2.0), white)
edu.text_obj("ProhibitionText",
             "禁止：スウェット・ジャージ\n短パン・サンダル",
             (2.8, 4.4, 3.0), 0.52, dark)
edu.box("WarningBar1", (2.8, 4.35, 4.05), (6.2, 0.12, 0.12), red)

# タイトル・章表示
edu.title_card("作業前の服装と持ち物", "冷蔵倉庫で働く前に",
               start_frame=1, end_frame=FPS * 3,
               frame_end=FRAME_END)
edu.chapter_card("準備・安全", start_frame=FPS * 3 + 1,
                 end_frame=FPS * 10, frame_end=FRAME_END)

# 字幕
SUBTITLES = [
    (0, 5, "作業前に服装と持ち物を確認しましょう"),
    (5, 10, "冷蔵倉庫は約10℃です。防寒着を用意します"),
    (10, 15, "つば付き帽子とゴム付き作業手袋を準備します"),
    (15, 20, "綿手袋は使用できません。\n必要に応じてマスクを着用します"),
    (20, 25, "安全靴を持参します。\nなければスニーカーでも可能です"),
    (25, 30, "動きやすく汚れてもよい服装で来てください"),
]
edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)

edu.summary_board(
    "作業前の確認\n"
    "防寒着・帽子・ゴム付き手袋\n"
    "安全靴（なければスニーカー）\n"
    "綿手袋・スウェット・ジャージ・短パン・サンダルは禁止",
    FPS * 25 + 1, FRAME_END)

cam = edu.camera("front", target_loc=(0, 0.5, 1.9), lens=44)
edu.lights()

print("warehouse_clip_002 ready:", FRAME_END, "frames")
