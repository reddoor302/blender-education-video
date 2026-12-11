# -*- coding: utf-8 -*-
"""ジャンル横断テスト：IT・プログラミング教材（20秒 / 30FPS）。"""
import edu_lib as edu

FPS = 30
FRAME_END = FPS * 20
SUBTITLES = [
    (0, 5, "Pythonのfor文を学びましょう"),
    (5, 10, "リストの中身を1つずつ取り出します"),
    (10, 15, "printで画面に表示できます"),
    (15, 20, "繰り返し処理は自動化の基本です"),
]

edu.setup_scene(fps=FPS, frame_end=FRAME_END,
                background=(0.16, 0.20, 0.32, 1.0))
edu.ground(color=(0.22, 0.28, 0.42))

# リストの要素をブロックで表現
values = ["りんご", "みかん", "ぶどう"]
colors = [(0.88, 0.30, 0.28), (0.96, 0.60, 0.18), (0.52, 0.36, 0.88)]
blocks = []
for i, (value, color) in enumerate(zip(values, colors)):
    block = edu.empty("Value{}".format(i), (-5.5 + i * 3.4, 1.5, 0))
    edu.box("ValueBox", (0, 0, 0.85), (2.6, 1.4, 1.7),
            edu.mat("value_{}".format(i), color), parent=block)
    edu.text_obj("ValueText", value, (0, -0.85, 0.85), 0.72,
                 edu.mat("text_white", (1, 1, 1)), parent=block)
    blocks.append(block)
    # 順番に持ち上がる
    start = FPS * (5 + i * 3)
    edu.key(block, 1, loc=(-5.5 + i * 3.4, 1.5, 0))
    edu.key(block, start, loc=(-5.5 + i * 3.4, 1.5, 0))
    edu.key(block, start + FPS, loc=(-5.5 + i * 3.4, 0.5, 1.2))
    edu.key(block, start + FPS * 2, loc=(-5.5 + i * 3.4, 1.5, 0))

edu.code_card(
    "for文の例",
    ["fruits = ['りんご', 'みかん', 'ぶどう']",
     "for fruit in fruits:",
     "    print(fruit)"],
    loc=(2.2, -2.8, 4.6), start_frame=FPS * 3 + 1,
    end_frame=FPS * 15, frame_end=FRAME_END, highlight_line=1)

worker = edu.person("Teacher", shirt=(0.25, 0.70, 0.45), hat=False)
edu.key(worker, 1, loc=(-8.5, -2.5, 0))
edu.key(worker, FRAME_END, loc=(-6.5, -2.5, 0))

edu.title_card("Python入門", "for文",
               start_frame=1, end_frame=FPS * 3, frame_end=FRAME_END)
edu.chapter_card("繰り返し処理", start_frame=FPS * 15 + 1,
                 end_frame=FRAME_END, frame_end=FRAME_END)
edu.info_card("まとめ", ["for文は繰り返しの基本", "リストと組み合わせて使う"],
              start_frame=FPS * 15 + 1, end_frame=FRAME_END,
              frame_end=FRAME_END)

cam = edu.camera("overview")
edu.key(cam, 1, loc=(-3, -22, 15))
edu.key(cam, FRAME_END, loc=(3, -22, 15))
edu.lights()
edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)
print("programming_lesson ready:", FRAME_END, "frames")
