# 共通動作部品（edu_lib）

生成コードは個別にキーフレームを書かず、次の部品を組み合わせます。
すべて `blender/lib/edu_lib.py` にあります。

| 部品 | 用途 |
|---|---|
| `move_arc(obj, start, end, to_loc, arc_height)` | 放物線を描いて移動（持ち上げて運ぶ） |
| `pick_up(obj, start, end, lift)` | その場で持ち上げる |
| `put_into(obj, start, end, into_loc)` | 袋・箱の中へ入れる |
| `seal(flap, start, end, closed_deg)` | フラップを回転させて袋を閉じる |
| `attach_label(label, start, end, target_loc)` | 送り状などを貼る位置まで運ぶ |
| `stack_items(items, start, per_item, base_loc)` | 複数アイテムを順番に積み付ける。終了フレームを返す |
| `cage_cart(name, loc)` | カゴ台車を作る |
| `move_cart(cart, start, end, to_loc)` | 台車を水平移動する |
| `frame_camera(objects, lens, margin)` | 対象が収まるようカメラを自動調整 |
| `bend_while_working(worker, start, end)` | 作業員の前かがみ動作 |
| `pallet(name, loc)` | 木製パレット |
| `cardboard_stack(name, loc, rows, cols, levels)` | 段ボール箱の積み上げ |
| `conveyor(name, loc, length)` | ベルトコンベア |

使用例は `generated/examples/motion_parts_demo.py`（袋詰め→封→送り状→
積み付け→台車移動の20秒デモ）を参照してください。

注意: 台車に積んだ荷物を一緒に動かす場合は、荷物にも同じ移動量の
キーフレームを打つか、最初から台車の子オブジェクトとして作ってください。
キーフレームを打った後に親子付けすると位置がずれる場合があります。
