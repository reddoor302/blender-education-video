# -*- coding: utf-8 -*-
"""clip_001 サンプル：データセンター入門（20秒 / 30FPS）。

台本: script/clips/clip_001.md
字幕: script/subtitles/clip_001.json と同じ文面・時刻。
共通処理は blender/lib/edu_lib.py を使う。
"""
import math

import edu_lib as edu

FPS = 30
DURATION_SECONDS = 20
FRAME_END = FPS * DURATION_SECONDS

SUBTITLES = [
    (0, 5, "データセンターとは何でしょうか"),
    (5, 10, "サーバーをたくさん集めた建物です"),
    (10, 15, "電気と冷房で24時間動かし続けます"),
    (15, 20, "次のクリップで中身を見ていきます"),
]

edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground()
edu.building("DataCenter", (-6.5, 3.5, 0), size=(8, 3.6, 5.0),
             sign_text="データセンター")
edu.building("Office", (6.5, 4.5, 0), size=(5, 3, 3.6), sign_text="事務所",
             body_color=(0.88, 0.82, 0.74), roof_color=(0.35, 0.45, 0.60))
for i, loc in enumerate([(-12, 1, 0), (11, 0, 0), (13, 4, 0), (-13, 5, 0)]):
    edu.tree("Tree{}".format(i), loc, scale=1.1)

# サーバーラック風の箱を施設前に並べる
rack_mat = edu.mat("rack", (0.22, 0.26, 0.34))
light_mat = edu.mat("rack_light", (0.30, 0.90, 0.55))
for i in range(4):
    rack = edu.empty("Rack{}".format(i), (-3.6 + i * 1.7, 0.8, 0))
    edu.box("RackBody", (0, 0, 1.1), (1.3, 0.9, 2.2), rack_mat, parent=rack)
    for j in range(4):
        edu.box("RackLight", (-0.4, -0.48, 0.45 + j * 0.45),
                (0.16, 0.05, 0.16), light_mat, parent=rack)

worker = edu.person("Worker", shirt=(0.20, 0.45, 0.85))
edu.key(worker, 1, loc=(-9, -2.5, 0))
edu.key(worker, FPS * 8, loc=(1.5, -2.0, 0))
edu.bend_while_working(worker, FPS * 8, FPS * 14)
edu.key(worker, FRAME_END, loc=(4, -2.5, 0))

label = edu.label("LabelServer", "サーバー", (-1.2, 0.2, 3.1), size=0.66)
edu.show_between(label, FPS * 5 + 1, FPS * 15, frame_end=FRAME_END)

cam = edu.camera("overview")
edu.key(cam, 1, loc=(-4, -23, 16))
edu.key(cam, FPS * 10, loc=(0, -19, 12))
edu.key(cam, FRAME_END, loc=(4, -23, 16))
edu.lights()
edu.title_card("データセンター入門", "clip_001",
               start_frame=1, end_frame=FPS * 3, frame_end=FRAME_END)
edu.chapter_card("第1章 施設の概要", start_frame=FPS * 3 + 1,
                 end_frame=FPS * 15, frame_end=FRAME_END)
edu.highlight_ring((-1.2, 0.8), radius=2.6, start_frame=FPS * 5 + 1,
                   end_frame=FPS * 10, frame_end=FRAME_END)
edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)
edu.summary_board(
    "clip_001 まとめ\n"
    "データセンターはサーバーを集めた建物\n"
    "電気と冷房で24時間稼働\n"
    "次回：サーバールームの中身",
    FPS * 15 + 1, FRAME_END)

print("clip_001 ready:", FRAME_END, "frames")
