## ============================================================================
## CASHIER MINIGAME (Upgraded: Supermarket Items + Dim Overlay + Hit Zone + Juice)
## ============================================================================

define CASHIER_BPM = 100
define CASHIER_CHART = [
    # Phrase 1: steady pattern
    (4, "a"), (5, "a"), (6, "a"), (7, "a"),
    (8, "p"), (9, "p"), (10, "p"), (11, "p"),
    # Phrase 2: fast items (half beats)
    (12, "a"), (13, "a"), (13.5, "a"), (14, "a"),
    (16, "p"), (17, "p"), (17.5, "p"), (18, "p"),
    # Phrase 3: syncopation
    (20, "a"), (20.5, "a"), (21.5, "a"), (22, "a"),
    (24, "p"), (24.5, "p"), (25.5, "p"), (26, "p"),
]

init -1 python:
    import time
    import math
    import random

    renpy.music.register_channel("scan", mixer="sfx", loop=False)
    renpy.music.register_channel("tick", mixer="sfx", loop=False)

    # --- Generator 8 barang supermarket prosedural ---------------------------
    def make_supermarket_item(kind):
        f = renpy.display.layout.Fixed(xysize=(110, 125))
        f.add(Transform(Solid("#00000044", xysize=(78, 8)), xpos=16, ypos=119))

        if kind == 0:
            # 1. Botol Soda
            f.add(Transform(Solid("#b5172c", xysize=(24, 12)), xpos=43, ypos=10))
            f.add(Transform(Solid("#e63946", xysize=(20, 18)), xpos=45, ypos=22))
            f.add(Transform(Solid("#e63946", xysize=(46, 14)), xpos=32, ypos=38))
            f.add(Transform(Solid("#e63946", xysize=(56, 73)), xpos=27, ypos=50))
            f.add(Transform(Solid("#ffffff", xysize=(56, 26)), xpos=27, ypos=72))
            f.add(Transform(Solid("#ffd23f", xysize=(56, 8)),  xpos=27, ypos=81))
            f.add(Transform(Solid("#ffffff44", xysize=(8, 60)), xpos=33, ypos=54))

        elif kind == 1:
            # 2. Bungkus Snack / Keripik
            f.add(Transform(Solid("#d96b00", xysize=(84, 10)), xpos=13, ypos=18))
            f.add(Transform(Solid("#d96b00", xysize=(84, 10)), xpos=13, ypos=113))
            f.add(Transform(Solid("#f4a261", xysize=(78, 85)), xpos=16, ypos=28))
            f.add(Transform(Solid("#e76f51", xysize=(78, 34)), xpos=16, ypos=54))
            f.add(Transform(Solid("#ffe066", xysize=(46, 20)), xpos=32, ypos=61))
            f.add(Transform(Solid("#ffffff33", xysize=(10, 74)), xpos=22, ypos=33))

        elif kind == 2:
            # 3. Kotak Susu
            f.add(Transform(Solid("#cfe2f3", xysize=(52, 8)),  xpos=29, ypos=16))
            f.add(Transform(Solid("#eaf4fc", xysize=(64, 18)), xpos=23, ypos=24))
            f.add(Transform(Solid("#ffffff", xysize=(68, 81)), xpos=21, ypos=42))
            f.add(Transform(Solid("#d0e3f0", xysize=(14, 81)), xpos=75, ypos=42))
            f.add(Transform(Solid("#3a86ff", xysize=(68, 28)), xpos=21, ypos=68))
            f.add(Transform(Solid("#ffffff", xysize=(34, 12)), xpos=32, ypos=76))

        elif kind == 3:
            # 4. Kaleng Minuman
            f.add(Transform(Solid("#dee2e6", xysize=(52, 8)),  xpos=29, ypos=35))
            f.add(Transform(Solid("#2a9d8f", xysize=(60, 72)), xpos=25, ypos=43))
            f.add(Transform(Solid("#adb5bd", xysize=(52, 8)),  xpos=29, ypos=115))
            f.add(Transform(Solid("#e9c46a", xysize=(60, 22)), xpos=25, ypos=68))
            f.add(Transform(Solid("#ffffff44", xysize=(8, 64)), xpos=31, ypos=47))

        elif kind == 4:
            # 5. Cup Noodle / Mi Instan
            f.add(Transform(Solid("#f8f9fa", xysize=(82, 10)), xpos=14, ypos=38))
            f.add(Transform(Solid("#ffffff", xysize=(76, 40)), xpos=17, ypos=48))
            f.add(Transform(Solid("#e9ecef", xysize=(66, 35)), xpos=22, ypos=88))
            f.add(Transform(Solid("#e63946", xysize=(76, 22)), xpos=17, ypos=58))
            f.add(Transform(Solid("#ffd23f", xysize=(44, 10)), xpos=33, ypos=64))

        elif kind == 5:
            # 6. Teh / Jus Kotak + Sedotan
            f.add(Transform(Solid("#ffffff", xysize=(22, 6)),  xpos=58, ypos=10))
            f.add(Transform(Solid("#ffffff", xysize=(6, 24)),  xpos=58, ypos=14))
            f.add(Transform(Solid("#70e000", xysize=(64, 85)), xpos=23, ypos=38))
            f.add(Transform(Solid("#38b000", xysize=(12, 85)), xpos=75, ypos=38))
            f.add(Transform(Solid("#ffffff", xysize=(42, 34)), xpos=28, ypos=62))
            f.add(Transform(Solid("#ff9f1c", xysize=(18, 18)), xpos=40, ypos=70))

        elif kind == 6:
            # 7. Botol Shampo / Sabun Pump
            f.add(Transform(Solid("#ffffff", xysize=(24, 6)),  xpos=48, ypos=10))
            f.add(Transform(Solid("#dee2e6", xysize=(10, 14)), xpos=50, ypos=16))
            f.add(Transform(Solid("#7209b7", xysize=(26, 10)), xpos=42, ypos=28))
            f.add(Transform(Solid("#9b5de5", xysize=(62, 85)), xpos=24, ypos=38))
            f.add(Transform(Solid("#ffffff", xysize=(44, 38)), xpos=33, ypos=60))
            f.add(Transform(Solid("#f15bb5", xysize=(44, 10)), xpos=33, ypos=75))
            f.add(Transform(Solid("#ffffff33", xysize=(8, 70)), xpos=29, ypos=44))

        else:
            # 8. Kotak Biskuit / Sereal
            f.add(Transform(Solid("#ef476f", xysize=(76, 96)), xpos=17, ypos=27))
            f.add(Transform(Solid("#c9184a", xysize=(14, 96)), xpos=79, ypos=27))
            f.add(Transform(Solid("#ff8fab", xysize=(62, 6)),  xpos=17, ypos=35))
            f.add(Transform(Solid("#ffd166", xysize=(44, 44)), xpos=26, ypos=53))
            f.add(Transform(Solid("#ffffff", xysize=(22, 22)), xpos=37, ypos=64))

        return f

    class BeatGame(object):
        PERFECT = 0.07
        GOOD = 0.15
        SPEED = 520.0
        SCAN_X = 520
        BELT_Y = 740
        OFFSET = 0.0
        MUSIC = "audio/bgm/cashier.ogg"
        SCAN_SFX = "audio/sfx/ui_click.wav"
        TICK_SFX = "audio/sfx/ui_hover.wav"
        MISS_SFX = "audio/sfx/ui_back.wav"

        def __init__(self, bpm, chart):
            self.spb = 60.0 / bpm
            self.targets = [b * self.spb + self.OFFSET for b, w in chart]
            self.who = [w for b, w in chart]
            n = len(chart)
            self.state = [None] * n
            self.at = [0.0] * n
            self.score = 0
            self.combo = 0
            self.best_combo = 0
            self.max_score = 100 * self.who.count("p")
            self.flash_t = -9.0
            self.miss_t = -9.0
            self.judge = None
            self.judge_t = -9.0
            self.particles = []
            self.ticked = -1
            self.t0 = None
            self.has_music = renpy.loadable(self.MUSIC)

            self.imgs = []
            for k in range(8):
                path = "images/cashier/item_%d.png" % (k + 1)
                if renpy.loadable(path):
                    self.imgs.append(renpy.displayable(path))
                else:
                    self.imgs.append(make_supermarket_item(k))

            self.item_order = [random.randint(0, len(self.imgs) - 1) for _ in range(n)]

        def start(self):
            if self.has_music:
                renpy.music.play(self.MUSIC, channel="music", loop=False)
            self.t0 = time.perf_counter()

        def now(self):
            if self.t0 is None:
                return 0.0
            return time.perf_counter() - self.t0

        def finished(self):
            return self.t0 is not None and self.now() > self.targets[-1] + 1.5

        def percent(self):
            if self.max_score == 0:
                return 0.0
            return float(self.score) / self.max_score

        def spawn_burst(self, n, col):
            for _ in range(10):
                ang = random.uniform(0, math.pi * 2)
                spd = random.uniform(140.0, 340.0)
                self.particles.append({
                    "t0": n,
                    "vx": math.cos(ang) * spd,
                    "vy": math.sin(ang) * spd - 60.0,
                    "col": col,
                    "size": random.choice([8, 10, 12]),
                })

        def hit(self):
            if self.t0 is None:
                return
            n = self.now()
            best, diff = None, 999.0
            for i, t in enumerate(self.targets):
                if self.state[i] is None and self.who[i] == "p":
                    d = abs(t - n)
                    if d < diff:
                        best, diff = i, d
            if best is None or diff > self.GOOD:
                self.miss_t = n
                renpy.sound.play(self.MISS_SFX, channel="scan")
                return
            if diff <= self.PERFECT:
                self.state[best] = "perfect"
                self.score += 100
                self.spawn_burst(n, "#ffe066")
            else:
                self.state[best] = "good"
                self.score += 50
                self.spawn_burst(n, "#8ce99a")
            self.at[best] = n
            self.combo += 1
            self.best_combo = max(self.best_combo, self.combo)
            self.judge, self.judge_t = self.state[best], n
            self.scan_fx(n)

        def scan_fx(self, n):
            self.flash_t = n
            renpy.sound.play(self.SCAN_SFX, channel="scan")

        def update(self):
            n = self.now()
            if not self.has_music:
                b = int(n / self.spb)
                if b > self.ticked:
                    self.ticked = b
                    renpy.sound.play(self.TICK_SFX, channel="tick")
            for i, t in enumerate(self.targets):
                if self.state[i] is not None:
                    continue
                if self.who[i] == "a":
                    if n >= t:
                        self.state[i] = "auto"
                        self.at[i] = n
                        self.scan_fx(n)
                elif n - t > self.GOOD:
                    self.state[i] = "miss"
                    self.at[i] = n
                    self.combo = 0
                    self.miss_t = n
                    self.judge, self.judge_t = "miss", n

        def phase_info(self, n):
            if n < 4 * self.spb:
                return (["Ready?", "3", "2", "1"][int(n / self.spb)], "#ffffff", "#ffffff44")
            for i in range(len(self.state)):
                if self.state[i] is None:
                    if self.who[i] == "a":
                        return ("Watch...", "#74c0fc", "#74c0fc88")
                    else:
                        return ("Your turn!", "#ffd23f", "#ffd23fcc")
            return ("", "#ffffff", "#ffffff44")

    def cashier_outlined(txt, size, color, **kw):
        return Text(txt, size=size, color=color, outlines=[(3, "#000000", 0, 0)], **kw)

    def cashier_draw(st, at):
        g = store.cashier_g
        g.update()
        n = g.now()
        f = renpy.display.layout.Fixed()

        f.add(Solid("#00000073", xysize=(1920, 1080)))

        sx = 0
        md = n - g.miss_t
        if md < 0.18:
            sx = int(10 * math.sin(md * 60.0) * (1.0 - md / 0.18))

        phase_txt, phase_col, border_col = g.phase_info(n)

        f.add(Transform(Solid(border_col, xysize=(1920, 10)), xpos=0, ypos=g.BELT_Y - 10))
        f.add(Transform(Solid("#1d1d2bee", xysize=(1920, 170)), xpos=0, ypos=g.BELT_Y))
        shift = (n * g.SPEED) % 160
        for k in range(14):
            f.add(Transform(Solid("#ffffff28", xysize=(80, 8)),
                            xpos=int(k * 160 - shift), ypos=g.BELT_Y + 80))

        fd = n - g.flash_t
        pulse = 1.0 + (0.14 * (1.0 - fd / 0.15)) if fd < 0.15 else 1.0
        f.add(Transform(Solid("#ffffff22", xysize=(124, 134)),
                        xpos=g.SCAN_X + sx, ypos=g.BELT_Y - 62,
                        xanchor=0.5, yanchor=0.5, zoom=pulse))

        for i, t in enumerate(g.targets):
            x = g.SCAN_X + (t - n) * g.SPEED + sx
            if not (-200 < x < 2050):
                continue
            s = g.state[i]
            hop = 0
            if s in ("auto", "perfect", "good"):
                dt = n - g.at[i]
                if dt < 0.22:
                    hop = int(75 * math.sin(math.pi * dt / 0.22))
            alpha = 0.45 if s in ("auto", "perfect", "good") else 1.0
            y = g.BELT_Y + 5 - hop
            img = g.imgs[g.item_order[i]]
            f.add(Transform(img, xpos=int(x), ypos=y,
                            xanchor=0.5, yanchor=1.0, alpha=alpha))
            if g.who[i] == "p" and s is None:
                f.add(Transform(Solid("#ffd23f", xysize=(26, 26)),
                                xpos=int(x), ypos=g.BELT_Y - 165, xanchor=0.5))
            if s == "miss":
                f.add(Transform(cashier_outlined("X", 64, "#ff4d4d"),
                                xpos=int(x), ypos=g.BELT_Y - 185, xanchor=0.5))

        f.add(Transform(Solid("#33334a", xysize=(26, 280)),
                        xpos=g.SCAN_X + sx, ypos=g.BELT_Y - 270, xanchor=0.5))
        f.add(Transform(Solid("#ff3355", xysize=(6, 270)),
                        xpos=g.SCAN_X + sx, ypos=g.BELT_Y - 265, xanchor=0.5, alpha=0.45))
        if fd < 0.15:
            a = 1.0 - fd / 0.15
            f.add(Transform(Solid("#ff3355", xysize=(110, 270)),
                            xpos=g.SCAN_X + sx, ypos=g.BELT_Y - 265, xanchor=0.5, alpha=0.55 * a))

        alive_p = []
        for p in g.particles:
            dt = n - p["t0"]
            if dt < 0.35:
                px = int(g.SCAN_X + p["vx"] * dt)
                py = int((g.BELT_Y - 60) + p["vy"] * dt + 300.0 * dt * dt)
                pa = max(0.0, 1.0 - dt / 0.35)
                f.add(Transform(Solid(p["col"], xysize=(p["size"], p["size"])),
                                xpos=px, ypos=py, alpha=pa))
                alive_p.append(p)
        g.particles = alive_p

        jd = n - g.judge_t
        if g.judge and jd < 0.55:
            label, col = {"perfect": ("Perfect!", "#ffe066"),
                          "good": ("Good", "#8ce99a"),
                          "miss": ("Miss", "#ff6b6b")}[g.judge]
            jzoom = 1.25 - 0.25 * min(1.0, jd / 0.12)
            f.add(Transform(cashier_outlined(label, 68, col),
                            xpos=g.SCAN_X + sx, ypos=int(g.BELT_Y - 335 - 45 * jd),
                            xanchor=0.5, zoom=jzoom, alpha=max(0.0, 1.0 - jd / 0.55)))

        f.add(cashier_outlined("Score %d" % g.score, 44, "#ffffff", xpos=420, ypos=24))
        f.add(cashier_outlined("Combo %d" % g.combo, 44, "#ffd23f" if g.combo >= 4 else "#ffffff", xpos=720, ypos=24))
        f.add(Transform(cashier_outlined(phase_txt, 88, phase_col), xalign=0.5, ypos=130))
        total = g.targets[-1] + 1.5
        f.add(Transform(Solid("#ffd23f", xysize=(int(1920 * min(1.0, n / total)), 8)), xpos=0, ypos=0))
        return f, 0

    def cashier_tick():
        if store.cashier_g.finished():
            return True


## --- Intro screen ------------------------------------------------------------
screen cashier_intro():
    modal True
    key "game_menu" action NullAction()
    add Solid("#000000cc")
    vbox:
        xalign 0.5
        yalign 0.5
        spacing 36
        text "INDOAPRIL CASHIER" size 84 xalign 0.5 color "#ffffff" outlines [(3, "#000000", 0, 0)]
        text "Watch the cashier scan the items, then repeat the rhythm.\nPress {b}SPACE{/b} or {b}click{/b} when an item {b}marked in yellow{/b} crosses the scanner.":
            size 34
            xalign 0.5
            text_align 0.5
            color "#ffffff"
        text "Tip: the scanner beep IS the beat. Listen first, then match it." size 28 xalign 0.5 color "#ffd23f"
        textbutton "START":
            xalign 0.5
            text_size 72
            text_color "#ffffff"
            text_hover_color "#ffd23f"
            action Return(True)


## --- Gameplay screen ---------------------------------------------------------
screen cashier_screen():
    modal True
    key "game_menu" action NullAction()
    key "K_SPACE" action Function(cashier_g.hit, _update_screens=False)
    key "mousedown_1" action Function(cashier_g.hit, _update_screens=False)
    add DynamicDisplayable(cashier_draw)
    timer 0.1 repeat True action Function(cashier_tick, _update_screens=False)


## --- Alur utama Cashier ------------------------------------------------------
label cashier_minigame:
    $ _rollback = False
    $ quick_menu = False

    call screen cashier_intro

    $ cashier_g = BeatGame(CASHIER_BPM, CASHIER_CHART)
    $ cashier_g.start()
    call screen cashier_screen

    stop music fadeout 1.0
    $ quick_menu = True
    $ _rollback = True

    $ pct = cashier_g.percent()
    if pct >= 0.90:
        $ rating = "Best employee!"
    elif pct >= 0.75:
        $ rating = "Almost almost"
    else:
        $ rating = "Worst employee"
    $ tip = (cashier_g.score // 10) * 100
    $ player_money += tip
    $ tip_text = "{:,}".format(tip)

    scene black with dissolve
    n "Shift over! Your rating: [rating]"
    n "Best combo: [cashier_g.best_combo]. You earned Rp[tip_text] in tips."
    return
