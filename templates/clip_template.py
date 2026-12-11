# -*- coding: utf-8 -*-
"""クリップ別Blender Pythonテンプレート。

ChatGPTが生成する各クリップ（generated/clips/clip_XXX.py）は
この形を土台にし、共通処理は blender/lib/edu_lib.py を使う。

実行例:
    blender -b -P blender/run_generated_script.py -- \
        --script generated/clips/clip_001.py --name clip_001 --preview

字幕は script/subtitles/clip_001.json と同じ文面・時刻を使うこと
（焼き込み字幕とSRTを一致させる）。
"""
import edu_lib as edu

FPS = 30
DURATION_SECONDS = 20
FRAME_END = FPS * DURATION_SECONDS

# 字幕（開始秒, 終了秒, 本文）— 字幕JSONと一致させる
SUBTITLES = [
    (0, 5, "タイトル・導入の字幕"),
    (5, 10, "説明1の字幕"),
    (10, 15, "説明2の字幕"),
    (15, 20, "まとめの字幕"),
]

edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground()
edu.building("Facility", (-7, 3.5, 0), sign_text="施設名")
edu.tree("Tree1", (7, 4, 0))
edu.tree("Tree2", (10, 1, 0))

worker = edu.person("Worker", shirt=(0.85, 0.30, 0.25))
edu.key(worker, 1, loc=(-5, -1, 0))
edu.key(worker, FPS * 8, loc=(2, -1, 0))
edu.bend_while_working(worker, FPS * 8, FPS * 14)
edu.key(worker, FRAME_END, loc=(5, -1, 0))

edu.label("Label1", "説明ラベル", (2, 0.5, 2.6))

cam = edu.camera("overview")
edu.key(cam, 1, loc=(-3, -22, 15))
edu.key(cam, FRAME_END, loc=(3, -22, 15))
edu.lights()
edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)

print("clip template ready:", FRAME_END, "frames")
