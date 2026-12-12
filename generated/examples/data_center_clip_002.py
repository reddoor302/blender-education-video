# -*- coding: utf-8 -*-
"""clip_002 サンプル：サーバールームの中身（30秒 / 30FPS）。

台本: script/clips/clip_002.md
字幕: script/subtitles/clip_002.json と同じ文面・時刻。
"""
import edu_lib as edu

FPS = 30
DURATION_SECONDS = 30
FRAME_END = FPS * DURATION_SECONDS

SUBTITLES = [
    (0, 5, "サーバールームの中を見てみましょう"),
    (5, 10, "ラックにサーバーが何段も入っています"),
    (10, 15, "熱くなるので冷房で冷やし続けます"),
    (15, 20, "停電に備えて予備の電源もあります"),
    (20, 25, "作業員が毎日点検しています"),
    (25, 30, "データセンターは設備と人の力で動いています"),
]

edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground(color=(0.78, 0.82, 0.86))
# 奥の壁
edu.box("BackWall", (0, 6.5, 3.0), (30, 0.4, 6.0),
        edu.mat("wall", (0.88, 0.90, 0.92)))

rack_mat = edu.mat("rack", (0.22, 0.26, 0.34))
light_mat = edu.mat("rack_light", (0.30, 0.90, 0.55))
warn_mat = edu.mat("rack_warn", (0.95, 0.75, 0.20))
for row, y in enumerate((2.5, -0.5)):
    for i in range(6):
        rack = edu.empty("Rack{}_{}".format(row, i), (-7.5 + i * 3.0, y, 0))
        edu.box("RackBody", (0, 0, 1.6), (2.2, 1.1, 3.2), rack_mat, parent=rack)
        for j in range(6):
            edu.box("ServerUnit", (0, -0.58, 0.45 + j * 0.48),
                    (1.8, 0.06, 0.36), edu.mat("unit", (0.34, 0.40, 0.50)),
                    parent=rack)
            edu.box("UnitLight", (-0.7, -0.63, 0.45 + j * 0.48),
                    (0.14, 0.04, 0.14),
                    warn_mat if (i + j) % 7 == 0 else light_mat, parent=rack)

# 空調ユニット
for i, x in enumerate((-11, 11)):
    unit = edu.empty("AirCon{}".format(i), (x, 4.5, 0))
    edu.box("AirConBody", (0, 0, 2.0), (2.4, 1.4, 4.0),
            edu.mat("aircon", (0.70, 0.82, 0.90)), parent=unit)
    edu.cylinder("Fan", (0, -0.75, 2.8), 0.75, 0.12,
                 edu.mat("fan", (0.35, 0.45, 0.55)), parent=unit,
                 rot=(1.5708, 0, 0))
edu.label("LabelAirCon", "空調", (-11, 3.2, 4.6), size=0.66)

worker = edu.person("Worker", shirt=(0.20, 0.45, 0.85))
edu.key(worker, 1, loc=(-9, -3.5, 0))
edu.key(worker, FPS * 12, loc=(0, -3.0, 0))
edu.bend_while_working(worker, FPS * 12, FPS * 24)
edu.key(worker, FRAME_END, loc=(6, -3.5, 0))

edu.title_card("サーバールームの中身", "clip_002",
               start_frame=1, end_frame=FPS * 3, frame_end=FRAME_END)
edu.chapter_card("第2章 設備", start_frame=FPS * 3 + 1,
                 end_frame=FPS * 15, frame_end=FRAME_END)
edu.highlight_ring((-1.5, -0.5), radius=2.2, start_frame=FPS * 5 + 1,
                   end_frame=FPS * 10, frame_end=FRAME_END)
edu.comparison_card("通常の電源", ["電力会社から", "供給を受ける"],
                    "予備の電源", ["停電時に", "発電機が動く"],
                    start_frame=FPS * 15 + 1, end_frame=FPS * 20,
                    frame_end=FRAME_END)
steps = edu.step_cards(["確認", "記録", "報告"], active_index=0)
edu.show_between(steps, FPS * 20 + 1, FPS * 25, frame_end=FRAME_END)

cam = edu.camera("overview")
edu.key(cam, 1, loc=(-4, -23, 16))
edu.key(cam, FPS * 15, loc=(0, -19, 12))
edu.key(cam, FRAME_END, loc=(4, -23, 16))
edu.lights()
edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)
edu.summary_board(
    "clip_002 まとめ\n"
    "ラックにサーバーが何段も入っている\n"
    "空調と予備電源で止まらない仕組み\n"
    "作業員の点検が支えている",
    FPS * 25 + 1, FRAME_END)

print("clip_002 ready:", FRAME_END, "frames")
