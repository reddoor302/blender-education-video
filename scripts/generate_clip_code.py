# -*- coding: utf-8 -*-
"""クリップ構成案（output/plan/）からBlenderコードの雛形を生成する。

各クリップについて、タイトル・作業員・字幕・まとめを持つ
実行可能な雛形を output/plan/generated/clip_XXX.py に出力する。
演出（商品・袋・台車などの動き）は、共通動作部品
（docs/motion_parts.md）を使って人が/AIが肉付けする前提。

使い方:
  python scripts/plan_clips.py
  python scripts/generate_clip_code.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TEMPLATE = '''# -*- coding: utf-8 -*-
"""{title}（自動生成の雛形。演出を肉付けしてください）"""
import edu_lib as edu

FPS = 30
FRAME_END = FPS * {duration}
SUBTITLES = {subtitles}

edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground(size=(30, 22))
edu.title_card({title!r}, "", start_frame=1, end_frame=FPS * 3,
               frame_end=FRAME_END)

worker = edu.person("Worker", shirt=(0.20, 0.38, 0.68),
                    pants=(0.18, 0.22, 0.30), hat=True)
edu.key(worker, 1, loc=(-3.6, -1.6, 0))
edu.key(worker, FRAME_END, loc=(-3.6, -1.6, 0))
edu.bend_while_working(worker, FPS * 3, FRAME_END - FPS * 3)

# TODO: 共通動作部品（put_into / seal / attach_label / stack_items /
# move_cart など）で作業の動きをここに追加する。

edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)
edu.summary_board({summary!r}, FRAME_END - FPS * 4, FRAME_END)
edu.camera("front", target_loc=(0, 0, 1.7), lens=44)
edu.lights()
print("{clip_id} ready:", FRAME_END, "frames")
'''


def generate(plan_dir):
    plan_dir = Path(plan_dir)
    manifest = json.loads(
        (plan_dir / "manifest.json").read_text(encoding="utf-8"))
    out_dir = plan_dir / "generated"
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for clip in manifest["clips"]:
        clip_id = clip["clip_id"]
        subtitle_data = json.loads(
            (plan_dir / "subtitles" / "{}.json".format(clip_id))
            .read_text(encoding="utf-8"))
        subtitles = [(s["start_time"], s["end_time"], s["text"])
                     for s in subtitle_data["subtitles"]]
        summary = "\n".join(s[2] for s in subtitles[-3:])
        code = TEMPLATE.format(
            title=clip["title"],
            duration=int(clip["duration_seconds"]),
            subtitles=repr(subtitles),
            summary=summary,
            clip_id=clip_id)
        path = out_dir / "{}.py".format(clip_id)
        path.write_text(code, encoding="utf-8")
        written.append(path)
    return written


def main():
    plan_dir = ROOT / "output" / "plan"
    if not (plan_dir / "manifest.json").is_file():
        print("構成案がありません。先に python scripts/plan_clips.py "
              "を実行してください。")
        return 1
    written = generate(plan_dir)
    for path in written:
        print("生成:", path.relative_to(ROOT))
    print("演出を肉付けしてから generated/clips/ へ反映してください。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
