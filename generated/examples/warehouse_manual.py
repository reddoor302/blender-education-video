# -*- coding: utf-8 -*-
"""ジャンル横断テスト：倉庫作業マニュアル（20秒 / 30FPS）。"""
import edu_lib as edu

FPS = 30
FRAME_END = FPS * 20
SUBTITLES = [
    (0, 5, "倉庫でのピッキング作業を説明します"),
    (5, 10, "伝票の棚番号を確認して移動します"),
    (10, 15, "重い荷物はフォークリフトを使います"),
    (15, 20, "安全確認をしてから運搬しましょう"),
]

edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground(color=(0.80, 0.82, 0.84))
edu.box("BackWall", (0, 6.5, 3.0), (32, 0.4, 6.0),
        edu.mat("wall", (0.90, 0.91, 0.93)))
for i, x in enumerate((-8, -2.7, 2.7, 8)):
    edu.shelf("Shelf{}".format(i), (x, 3.2, 0))
edu.label("LabelShelf", "A-3 棚", (-2.7, 2.2, 4.3), size=0.66)

fork = edu.forklift("Forklift", loc=(7.5, -2.5, 0))
edu.key(fork, FPS * 10, loc=(7.5, -2.5, 0), rot=(0, 0, 0.5))
edu.key(fork, FPS * 18, loc=(2.5, -3.5, 0), rot=(0, 0, 0.5))
carton = edu.box("CarriedCarton", (2.5, -5.2, 0.65), (1.3, 1.0, 1.0),
                 edu.mat("carton", (0.78, 0.62, 0.42)))
edu.key(carton, FPS * 10, loc=(7.5, -4.2, 0.65))
edu.key(carton, FPS * 18, loc=(2.5, -5.2, 0.65))

worker = edu.person("Worker", shirt=(0.92, 0.55, 0.16))
edu.key(worker, 1, loc=(-9, -3.0, 0))
edu.key(worker, FPS * 9, loc=(-2.7, -1.5, 0))
edu.bend_while_working(worker, FPS * 9, FPS * 14)
edu.key(worker, FRAME_END, loc=(-5, -3.5, 0))

edu.title_card("倉庫作業マニュアル", "ピッキング編",
               start_frame=1, end_frame=FPS * 3, frame_end=FRAME_END)
edu.chapter_card("作業手順", start_frame=FPS * 3 + 1,
                 end_frame=FPS * 15, frame_end=FRAME_END)
edu.highlight_ring((-2.7, 3.2), radius=2.8, start_frame=FPS * 5 + 1,
                   end_frame=FPS * 10, frame_end=FRAME_END)
steps = edu.step_cards(["伝票確認", "ピッキング", "運搬"], active_index=1)
edu.show_between(steps, FPS * 15 + 1, FRAME_END, frame_end=FRAME_END)

cam = edu.camera("overview")
edu.key(cam, 1, loc=(-4, -23, 16))
edu.key(cam, FRAME_END, loc=(4, -23, 16))
edu.lights()
edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)
print("warehouse_manual ready:", FRAME_END, "frames")
