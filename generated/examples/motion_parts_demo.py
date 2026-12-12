# -*- coding: utf-8 -*-
"""共通動作部品のデモ：袋詰め→封→送り状→積み付け→台車移動（20秒）。"""
import edu_lib as edu

FPS = 30
FRAME_END = FPS * 20
SUBTITLES = [
    (0, 5, "商品を専用袋に入れます"),
    (5, 10, "袋を閉じて送り状を貼ります"),
    (10, 15, "カゴ台車に積み付けます"),
    (15, 20, "台車を移動します"),
]

edu.setup_scene(fps=FPS, frame_end=FRAME_END)
edu.ground(size=(30, 22))

product_color = edu.mat("product", (0.85, 0.72, 0.40))
bag_color = edu.mat("bag", (0.20, 0.55, 0.48))
white = edu.mat("label_white", (0.95, 0.95, 0.90))
table_color = edu.mat("table", (0.35, 0.40, 0.46))

worker = edu.person("Worker", shirt=(0.20, 0.38, 0.68),
                    pants=(0.18, 0.22, 0.30), hat=True)
edu.key(worker, 1, loc=(-4.3, -1.6, 0))
edu.key(worker, FRAME_END, loc=(-4.3, -1.6, 0))
edu.bend_while_working(worker, 30, 420)

edu.box("WorkTable", (0, 0.6, 0.85), (6.5, 2.0, 0.25), table_color)
edu.box("BagBottom", (-1.5, 0.3, 1.05), (2.0, 1.5, 0.12), bag_color)
edu.box("BagWallBack", (-1.5, 0.98, 1.45), (2.0, 0.12, 0.8), bag_color)
edu.box("BagWallLeft", (-2.44, 0.3, 1.45), (0.12, 1.3, 0.8), bag_color)
edu.box("BagWallRight", (-0.56, 0.3, 1.45), (0.12, 1.3, 0.8), bag_color)
flap = edu.box("BagFlap", (-1.5, -0.35, 1.9), (2.0, 0.08, 0.7), bag_color)

products = []
for i in range(3):
    obj = edu.box("Product{}".format(i + 1),
                  (2.6, 0.3, 1.2 + i * 0.35), (0.72, 0.48, 0.28),
                  product_color)
    products.append(obj)
    edu.put_into(obj, 30 + i * 45, 75 + i * 45,
                 (-1.9 + i * 0.45, 0.3, 1.3))

edu.seal(flap, 180, 240)
shipping = edu.box("ShippingLabel", (2.6, -0.6, 1.7), (1.1, 0.06, 0.75), white)
edu.attach_label(shipping, 240, 300, (-1.5, -0.48, 1.5))

cart = edu.cage_cart("Cart", loc=(5.2, 0.4, 0))
bags = []
for i in range(4):
    bag = edu.box("PackedBag{}".format(i + 1),
                  (1.2, -1.8, 0.55), (0.85, 0.65, 0.5), bag_color)
    bags.append(bag)
end_frame = edu.stack_items(bags, 300, 30, (4.75, 0.05, 0.65))
edu.move_cart(cart, 450, 570, (8.5, 0.4, 0))
for bag in bags:
    loc = tuple(bag.location)
    edu.key(bag, 450, loc=loc)
    edu.key(bag, 570, loc=(loc[0] + 3.3, loc[1], loc[2]))

edu.captions(SUBTITLES, fps=FPS, frame_end=FRAME_END)
edu.frame_camera([worker, cart] + products)
edu.lights()
print("motion_parts_demo ready:", FRAME_END, "frames, stack end", end_frame)
