## ============================================================================
## BARISTA MINIGAME (Upgraded: Sand-Art Cup + Risk-Reward Recipe Book + Juice)
## ============================================================================

init -1 python:
    import time
    import math
    import random

    BARISTA_RECIPES = [
        ("Espresso",              ["espresso"]),
        ("Americano",             ["espresso", "water"]),
        ("Latte",                 ["espresso", "milk"]),
        ("Cappuccino",            ["espresso", "milk", "foam"]),
        ("Iced Palm Sugar Latte", ["espresso", "milk", "palm", "ice"]),
    ]
    BARISTA_LABELS = {"espresso": "Espresso", "water": "Water", "milk": "Milk",
                      "foam": "Foam", "palm": "Palm Sugar", "ice": "Ice"}

    # (warna utama, warna butiran terang, warna butiran gelap) untuk tekstur pasir
    BARISTA_SAND_PALETTE = {
        "espresso": ("#3b2314", "#5c3a21", "#241309"),
        "water":    ("#7bc4eb", "#b8e3fa", "#4fa0cc"),
        "milk":     ("#f2e6d5", "#ffffff", "#d9c6ad"),
        "foam":     ("#f7f7f7", "#ffffff", "#dcdcdc"),
        "palm":     ("#c27a2c", "#e09c4c", "#8f5314"),
        "ice":      ("#c9ecff", "#ffffff", "#8fd0f2"),
    }

    BARISTA_INGS = [
        ("espresso", "1  Espresso",   "#4a2c17"),
        ("water",    "2  Water",      "#2b7fb0"),
        ("milk",     "3  Milk",       "#8a7968"),
        ("foam",     "4  Foam",       "#6c757d"),
        ("palm",     "5  Palm Sugar", "#a0541b"),
        ("ice",      "6  Ice",        "#4f9bbd"),
    ]
    BARISTA_BOOK_LINES = ["%s: %s" % (name, " + ".join([BARISTA_LABELS[i] for i in rec]))
                          for name, rec in BARISTA_RECIPES]

    class BaristaGame(object):
        MAX_LAYERS = 6
        ADD_SFX = "audio/sfx/ui_click.wav"
        GOOD_SFX = "audio/glass_chime.wav"
        BAD_SFX = "audio/sfx/ui_back.wav"

        def __init__(self, n_orders=5):
            self.n = n_orders
            self.orders = []
            for i in range(n_orders):
                pool = BARISTA_RECIPES[:min(len(BARISTA_RECIPES), 2 + i)]
                self.orders.append(renpy.random.choice(pool))
            self.idx = 0
            self.cup = []
            self.cup_layers = []
            self.falling_grains = []
            self.score = 0
            self.served = 0
            self.msg = ""
            self.msg_good = True
            self.msg_t = -9.0
            self.bounce_t = -9.0
            self.shake_t = -9.0
            self.peeked = False
            self.patience = self.patience_for(0)
            self.t_order = None
            self.end_t = None

        # --- waktu -----------------------------------------------------------
        def patience_for(self, i):
            return max(14.0, 26.0 - 3.0 * i)

        def start(self):
            self.t_order = time.perf_counter()

        def remaining(self):
            if self.t_order is None:
                return self.patience
            return self.patience - (time.perf_counter() - self.t_order)

        def ratio(self):
            return max(0.0, min(1.0, self.remaining() / self.patience))

        def msg_visible(self):
            return bool(self.msg) and (time.perf_counter() - self.msg_t) < 1.6

        def say(self, text, good):
            self.msg, self.msg_good, self.msg_t = text, good, time.perf_counter()

        # --- status ----------------------------------------------------------
        def current(self):
            if self.idx < self.n:
                return self.orders[self.idx]
            return None

        def percent(self):
            return float(self.score) / (150 * self.n)

        def mark_peeked(self):
            self.peeked = True

        # --- aksi pemain -----------------------------------------------------
        def add(self, ing):
            if self.current() is None or self.end_t is not None:
                return
            if len(self.cup) >= self.MAX_LAYERS:
                self.shake_t = time.perf_counter()
                self.say("The cup is full!", False)
                return

            now = time.perf_counter()
            self.cup.append(ing)
            self.bounce_t = now

            grains = []
            for _ in range(38):
                gx = random.randint(6, 256)
                gy = random.randint(4, 50)
                gsize = random.choice([4, 5, 6])
                gtype = random.choice([1, 2])
                grains.append((gx, gy, gsize, gtype))

            mounds = []
            for mx in range(0, 268, 12):
                mh = random.randint(2, 7)
                mounds.append((mx, mh))

            self.cup_layers.append({
                "ing": ing,
                "t": now,
                "grains": grains,
                "mounds": mounds,
            })

            for _ in range(18):
                self.falling_grains.append({
                    "ing": ing,
                    "t0": now + random.uniform(0.0, 0.14),
                    "x": random.randint(110, 210),
                    "size": random.choice([5, 6, 7]),
                    "speed": random.uniform(680.0, 950.0),
                    "target_idx": len(self.cup) - 1,
                })

            renpy.sound.play(self.ADD_SFX)

        def trash(self):
            if self.cup:
                self.cup = []
                self.cup_layers = []
                self.falling_grains = []
                self.shake_t = time.perf_counter()
                renpy.sound.play(self.BAD_SFX)

        def serve(self):
            cur = self.current()
            if cur is None or not self.cup or self.end_t is not None:
                return
            name, recipe = cur
            if sorted(self.cup) == sorted(recipe):
                pts = 100 + int(50 * self.ratio())
                bonus_txt = ""
                if not self.peeked:
                    pts += 50
                    bonus_txt = " (Memory +50!)"
                self.score += pts
                self.served += 1
                self.bounce_t = time.perf_counter()
                self.say("Perfect! +%d%s" % (pts, bonus_txt), True)
                renpy.sound.play(self.GOOD_SFX)
            else:
                self.shake_t = time.perf_counter()
                self.say("Wrong order...", False)
                renpy.sound.play(self.BAD_SFX)
            self.next_order()

        def next_order(self):
            self.cup = []
            self.cup_layers = []
            self.falling_grains = []
            self.peeked = False
            self.idx += 1
            if self.idx >= self.n:
                self.end_t = time.perf_counter() + 1.3
            else:
                self.patience = self.patience_for(self.idx)
                self.t_order = time.perf_counter()

        def tick(self):
            if self.end_t is not None:
                if time.perf_counter() >= self.end_t:
                    return True
                return None
            if self.remaining() <= 0:
                self.shake_t = time.perf_counter()
                self.say("The customer left!", False)
                renpy.sound.play(self.BAD_SFX)
                self.next_order()
            return None

    def barista_tick():
        return store.barista_g.tick()

    # --- Renderer Gelas Pasir 60 FPS -----------------------------------------
    def barista_cup_draw(st, at):
        g = store.barista_g
        now = time.perf_counter()
        f = renpy.display.layout.Fixed(xysize=(320, 440))

        ox, oy = 0, 0
        bd = now - g.bounce_t
        if bd < 0.18:
            oy = int(-14 * math.sin(math.pi * bd / 0.18))
        sd = now - g.shake_t
        if sd < 0.24:
            ox = int(12 * math.sin(sd * 55.0) * (1.0 - sd / 0.24))

        f.add(Transform(Solid("#ffffff18", xysize=(276, 390)), xpos=22 + ox, ypos=30 + oy))

        layer_h = 58
        base_y = 414 + oy
        for idx, layer in enumerate(g.cup_layers):
            main_col, light_col, dark_col = BARISTA_SAND_PALETTE[layer["ing"]]
            dt = now - layer["t"]
            fill = min(1.0, dt / 0.20)
            cur_h = max(4, int(layer_h * fill))
            ly = base_y - (idx * layer_h) - cur_h
            lx = 26 + ox

            f.add(Transform(Solid(main_col, xysize=(268, cur_h)), xpos=lx, ypos=ly))

            for mx, mh in layer["mounds"]:
                f.add(Transform(Solid(main_col, xysize=(14, mh)), xpos=lx + mx, ypos=ly - mh + 1))

            for gx, gy, gsize, gtype in layer["grains"]:
                if gy < cur_h - 4:
                    gcol = light_col if gtype == 1 else dark_col
                    f.add(Transform(Solid(gcol, xysize=(gsize, gsize)), xpos=lx + gx, ypos=ly + gy))

            if dt < 0.16:
                stream_a = 1.0 - (dt / 0.16)
                stream_h = max(10, ly - (10 + oy))
                f.add(Transform(Solid(main_col, xysize=(14, stream_h)),
                                xpos=153 + ox, ypos=10 + oy, alpha=0.85 * stream_a))

        alive = []
        for p in g.falling_grains:
            dt = now - p["t0"]
            if dt < 0:
                alive.append(p)
                continue
            target_y = base_y - (p["target_idx"] * layer_h) - 20
            py = int(15 + oy + dt * p["speed"])
            if py < target_y:
                main_col, light_col, _ = BARISTA_SAND_PALETTE[p["ing"]]
                f.add(Transform(Solid(light_col, xysize=(p["size"], p["size"])),
                                xpos=p["x"] + ox, ypos=py))
                alive.append(p)
        g.falling_grains = alive

        # Bingkai kaca gelas + kilau
        f.add(Transform(Solid("#ffffff88", xysize=(8, 396)), xpos=18 + ox, ypos=26 + oy))
        f.add(Transform(Solid("#ffffff88", xysize=(8, 396)), xpos=294 + ox, ypos=26 + oy))
        f.add(Transform(Solid("#ffffffaa", xysize=(284, 12)), xpos=18 + ox, ypos=414 + oy))
        f.add(Transform(Solid("#ffffffcc", xysize=(296, 8)), xpos=12 + ox, ypos=22 + oy))
        f.add(Transform(Solid("#ffffff33", xysize=(14, 340)), xpos=38 + ox, ypos=48 + oy))

        return f, 0


transform barista_msg_pop:
    zoom 0.6 alpha 0.0
    easein 0.12 zoom 1.12 alpha 1.0
    easeout 0.12 zoom 1.0


## --- Layar pembuka -----------------------------------------------------------
screen barista_intro():
    modal True
    key "game_menu" action NullAction()
    add Solid("#000000cc")
    vbox:
        xalign 0.5
        yalign 0.5
        spacing 26
        text "CAFE BARISTA" size 84 xalign 0.5 color "#ffffff" outlines [(3, "#000000", 0, 0)]
        text "Add the right ingredients to the cup, then press SERVE before they lose patience.\nServe without opening the Recipe Book for a {b}+50 Memory Bonus{/b}!":
            size 30
            xalign 0.5
            text_align 0.5
            color "#ffffff"
        text "RECIPE BOOK" size 36 xalign 0.5 color "#ffd23f"
        for line in BARISTA_BOOK_LINES:
            text line size 30 xalign 0.5 color "#ffffff"
        text "Keys: 1-6 add ingredients, Enter = serve, Backspace = trash, R = peek recipe." size 26 xalign 0.5 color "#cccccc"
        textbutton "START":
            xalign 0.5
            text_size 72
            text_color "#ffffff"
            text_hover_color "#ffd23f"
            action Return(True)


## --- Layar permainan ---------------------------------------------------------
screen barista_screen():
    modal True
    default show_book = False

    key "game_menu" action NullAction()
    key "1" action Function(barista_g.add, "espresso")
    key "2" action Function(barista_g.add, "water")
    key "3" action Function(barista_g.add, "milk")
    key "4" action Function(barista_g.add, "foam")
    key "5" action Function(barista_g.add, "palm")
    key "6" action Function(barista_g.add, "ice")
    key "K_RETURN" action Function(barista_g.serve)
    key "K_BACKSPACE" action Function(barista_g.trash)
    key "r" action [ToggleScreenVariable("show_book"), Function(barista_g.mark_peeked)]
    timer 0.1 repeat True action Function(barista_tick)

    add Solid("#00000066")

    $ cur = barista_g.current()
    $ score_label = "Score %d" % barista_g.score
    $ cup_text = " + ".join([BARISTA_LABELS[i] for i in barista_g.cup])
    if not cup_text:
        $ cup_text = "(empty cup)"

    text score_label size 48 xpos 60 ypos 30 color "#ffffff" outlines [(3, "#000000", 0, 0)]

    if cur:
        $ order_label = "ORDER %d / %d" % (barista_g.idx + 1, barista_g.n)
        $ r = barista_g.ratio()
        if r > 0.5:
            $ bar_col = "#6bd36b"
        elif r > 0.25:
            $ bar_col = "#ffd23f"
        else:
            $ bar_col = "#ff5555"

        fixed:
            xpos 80
            ypos 130
            xysize (560, 420)
            add Solid("#00000055", xysize=(560, 420)) xpos 8 ypos 8
            add Solid("#fff8e7")
            vbox:
                xalign 0.5
                ypos 24
                spacing 18
                text order_label size 34 xalign 0.5 color "#7a6a55"
                text "Customer wants:" size 36 xalign 0.5 color "#333333"
                text cur[0] size 56 xalign 0.5 color "#8a3b12" text_align 0.5
            text "Patience" size 28 xpos 40 ypos 300 color "#333333"
            add Solid("#00000033", xysize=(480, 28)) xpos 40 ypos 345
            add Solid(bar_col, xysize=(max(1, int(480 * r)), 28)) xpos 40 ypos 345

    add DynamicDisplayable(barista_cup_draw) xpos 800 ypos 150
    text cup_text size 30 xpos 960 ypos 610 xanchor 0.5 color "#ffffff" outlines [(2, "#000000", 0, 0)]

    if show_book:
        frame:
            xpos 1260
            ypos 130
            xsize 600
            padding (28, 22)
            background Solid("#000000cc")
            vbox:
                spacing 12
                text "RECIPE BOOK" size 36 color "#ffd23f"
                for line in BARISTA_BOOK_LINES:
                    text line size 28 color "#ffffff"
    else:
        frame:
            xpos 1260
            ypos 130
            xsize 600
            padding (28, 22)
            background Solid("#00000055")
            vbox:
                spacing 8
                text "RECIPE BOOK CLOSED" size 32 color "#ffd23f"
                text "Press (R) to peek.\nKeep it closed for +50 Memory Bonus!" size 26 color "#dddddd"

    if barista_g.msg_visible():
        $ msg_col = "#8ce99a" if barista_g.msg_good else "#ff6b6b"
        text barista_g.msg size 58 xalign 0.5 ypos 40 color msg_col outlines [(3, "#000000", 0, 0)] at barista_msg_pop

    hbox:
        xalign 0.5
        ypos 700
        spacing 20
        for ing, lbl, col in BARISTA_INGS:
            textbutton lbl:
                xysize (280, 120)
                background Solid(col)
                hover_foreground Solid("#ffffff33")
                text_size 38
                text_color "#ffffff"
                text_xalign 0.5
                text_yalign 0.5
                action Function(barista_g.add, ing)

    hbox:
        xalign 0.5
        ypos 860
        spacing 40
        textbutton "SERVE (Enter)":
            xysize (440, 110)
            background Solid("#2f9e44")
            hover_foreground Solid("#ffffff33")
            text_size 42
            text_color "#ffffff"
            text_xalign 0.5
            text_yalign 0.5
            action Function(barista_g.serve)
        textbutton "TRASH (Backspace)":
            xysize (440, 110)
            background Solid("#c92a2a")
            hover_foreground Solid("#ffffff33")
            text_size 42
            text_color "#ffffff"
            text_xalign 0.5
            text_yalign 0.5
            action Function(barista_g.trash)
        textbutton ("CLOSE BOOK (R)" if show_book else "PEEK RECIPE (R)"):
            xysize (440, 110)
            background Solid("#495057")
            hover_foreground Solid("#ffffff33")
            text_size 40
            text_color "#ffffff"
            text_xalign 0.5
            text_yalign 0.5
            action [ToggleScreenVariable("show_book"), Function(barista_g.mark_peeked)]


## --- Alur utama Barista ------------------------------------------------------
label barista_minigame:
    $_rollback = False
    $ quick_menu = False

    call screen barista_intro

    $ barista_g = BaristaGame(5)
    $ barista_g.start()
    call screen barista_screen

    $quick_menu = True
    $ _rollback = True

    $ pct = barista_g.percent()
    if pct >= 0.90:
        $ rating = "So amazing!"
    elif pct >= 0.75:
        $ rating = "Ah Almost Almost"
    else:
        $ rating = "Man you suck"
    $ tip = (barista_g.score // 10) * 100
    $player_money += tip
    $ tip_text = "{:,}".format(tip)

    scene black with dissolve
    n "Shift over! Your rating: [rating]"
    n "You served [barista_g.served] of [barista_g.n] orders and earned Rp[tip_text] in tips."
    return
