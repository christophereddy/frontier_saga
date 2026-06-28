"""Frontier Saga (working title) - Pyxel app: scenes, input, rendering."""
import os
import random
import pyxel

import assets
import sprites
from game import content
from game.gamestate import GameState, default_save_path
from game.model import CombatState
from game.dungeon import Dungeon
from game.city import GRID_W, GRID_H

W, H = 256, 208
TILE = 8

# palette shortcuts
INK, SHADOW, DBROWN, WOOD, LEATHER, SKIN, CREAM, WHITE = 0, 1, 2, 3, 4, 5, 6, 7
RED, ORANGE, GOLD, MOSS, DGREEN, BLUE, GREY, LGREY = 8, 9, 10, 11, 12, 13, 14, 15

RACES = ["Elf", "Dwarf", "Human"]
CLASSES = ["Warrior", "Mage", "Rogue"]

ROOM_ICON = {"combat": ("!", RED), "elite": ("E", ORANGE), "chest": ("$", GOLD),
             "rest": ("+", MOSS), "boss": ("B", RED), "start": ("o", LGREY)}


def ctype_color(c):
    return {"attack": RED, "skill": BLUE, "power": GOLD}[c["ctype"]]


def rarity_color(c):
    return {"common": WOOD, "uncommon": BLUE, "rare": GOLD}.get(c.get("rarity"), WOOD)


def two_lines(name, width):
    """Wrap a card name into <=2 lines, breaking on a space when possible."""
    if len(name) <= width:
        return [name]
    if " " in name:
        a, b = name.split(" ", 1)
        return [a[:width], b[:width]]
    return [name[:width], name[width:width * 2]]


def status_str(st):
    out = []
    if st.get("strength"): out.append(f"St{st['strength']}")
    if st.get("weak"): out.append(f"Wk{st['weak']}")
    if st.get("vulnerable"): out.append(f"Vu{st['vulnerable']}")
    p = st.get("poison", 0) + st.get("burn", 0)
    if p: out.append(f"Po{p}")
    return " ".join(out)


def ctext(cx, y, s, col, bg=None):
    x = int(cx - len(s) * 2)
    if bg is not None:
        pyxel.rect(x - 1, y - 1, len(s) * 4 + 1, 7, bg)
    pyxel.text(x, y, s, col)


def panel(x, y, w, h, fill=1, border=WOOD):
    pyxel.rect(x, y, w, h, fill)
    pyxel.rectb(x, y, w, h, border)


def hpbar(x, y, w, hp, mx, col=RED):
    pyxel.rect(x, y, w, 4, DBROWN)
    if mx > 0:
        pyxel.rect(x, y, int(w * max(0, hp) / mx), 4, col)
    pyxel.rectb(x, y, w, 4, INK)


class App:
    def __init__(self):
        pyxel.init(W, H, title=content.WORKING_TITLE,
                   fps=int(os.environ.get("FS_FPS", "30")))
        assets.setup()
        self.rng = random.Random()
        self.scripted = False
        self.script = []
        self._si = 0
        self._cur = 0
        self.frame = 0
        self.toast = ""
        self.toast_t = 0
        self.reset_to_title()

    # -- lifecycle ----------------------------------------------------------
    def reset_to_title(self):
        self.scene = "title"
        self.gs = None
        self.combat = None
        self.dungeon = None
        self.room = None
        self.reward_cards = []
        self.reward_kind = "deck"
        self.reward_after = "dungeon"
        self.sel = 0
        self.target = 0
        self.cursor = [3, 3]
        self.submenu = None
        self.menu_sel = 0
        self.combat_done = False
        self.result = None

    def run(self):
        pyxel.run(self.update, self.draw)

    def say(self, msg):
        self.toast = msg
        self.toast_t = 60

    # -- input --------------------------------------------------------------
    def _collect(self):
        if self.scripted:
            acts = self.script[self._si][0] if self._si < len(self.script) else set()
            self._cur = self._si
            self._si += 1
            return set(acts)
        a = set()
        nav = {"left": pyxel.KEY_LEFT, "right": pyxel.KEY_RIGHT,
               "up": pyxel.KEY_UP, "down": pyxel.KEY_DOWN}
        for name, k in nav.items():
            if pyxel.btnp(k, 8, 3):
                a.add(name)
        single = {"confirm": (pyxel.KEY_Z, pyxel.KEY_RETURN, pyxel.KEY_SPACE),
                  "cancel": (pyxel.KEY_X, pyxel.KEY_ESCAPE),
                  "b": (pyxel.KEY_B,), "u": (pyxel.KEY_U,), "r": (pyxel.KEY_R,),
                  "d": (pyxel.KEY_D,), "s": (pyxel.KEY_S,), "n": (pyxel.KEY_N,),
                  "e": (pyxel.KEY_E,)}
        for name, keys in single.items():
            if any(pyxel.btnp(k) for k in keys):
                a.add(name)
        return a

    def update(self):
        self.frame += 1
        if self.toast_t > 0:
            self.toast_t -= 1
        acts = self._collect()
        getattr(self, f"step_{self.scene}")(acts)

    def draw(self):
        pyxel.cls(INK)
        getattr(self, f"draw_{self.scene}")()
        if self.toast_t > 0:
            ctext(W // 2, H - 68, self.toast, WHITE, INK)

    # ======================================================================
    # TITLE
    # ======================================================================
    def step_title(self, a):
        if "n" in a or "confirm" in a and not GameState.save_exists():
            self.gs = GameState.new_game()
            assets.play(assets.SFX_BUILD)
            self.scene = "city"
        elif "confirm" in a:
            try:
                self.gs = GameState.load()
            except Exception:
                self.gs = GameState.new_game()
            self.scene = "city"

    def draw_title(self):
        for i in range(0, W, 8):
            pyxel.pset(i, 8 + (i // 8 % 3), SHADOW)
        ctext(W // 2, 50, content.WORKING_TITLE.upper(), GOLD)
        ctext(W // 2, 64, "a roguelike of heroes and a city", LEATHER)
        sprites.draw_hero("Warrior", 96, 96)
        sprites.draw_enemy("goblin", 150, 104, big=True)
        if GameState.save_exists():
            ctext(W // 2, 150, "Z: Continue", CREAM)
            ctext(W // 2, 162, "N: New Game", LGREY)
        else:
            ctext(W // 2, 156, "Z: Begin", CREAM)
        ctext(W // 2, 188, "arrows move - Z confirm - X back", DBROWN)

    # ======================================================================
    # CITY
    # ======================================================================
    def step_city(self, a):
        if self.submenu == "build":
            return self._step_build_menu(a)
        gx, gy = self.cursor
        if "left" in a: self.cursor[0] = max(0, gx - 1); assets.play(assets.SFX_MOVE)
        if "right" in a: self.cursor[0] = min(GRID_W - 1, gx + 1); assets.play(assets.SFX_MOVE)
        if "up" in a: self.cursor[1] = max(0, gy - 1); assets.play(assets.SFX_MOVE)
        if "down" in a: self.cursor[1] = min(GRID_H - 1, gy + 1); assets.play(assets.SFX_MOVE)

        if "b" in a:
            self.submenu = "build"; self.menu_sel = 0
        elif "u" in a:
            b = self.gs.city.at(*self.cursor)
            if b and self.gs.upgrade(b):
                assets.play(assets.SFX_BUILD); self.say(f"{b.btype} -> tier {b.tier}")
            elif b:
                self.say("Cannot upgrade")
        elif "r" in a:
            if self.gs.hero is not None:
                self.say("Hero already in service")
            elif self.gs.city.has("Tavern"):
                self.scene = "recruit"; self.menu_sel = 0; self.sel = 0
            else:
                self.say("Need a Tavern")
        elif "d" in a:
            if self.gs.hero is None:
                self.say("Recruit a hero first")
            else:
                self._start_dive()
        elif "s" in a:
            self.gs.save(); self.say("Saved")
        elif "cancel" in a:
            self.gs.save(); self.reset_to_title()

    def _step_build_menu(self, a):
        opts = self.gs.buildable_types()
        if "up" in a: self.menu_sel = (self.menu_sel - 1) % len(opts)
        if "down" in a: self.menu_sel = (self.menu_sel + 1) % len(opts)
        if "cancel" in a or "b" in a:
            self.submenu = None
        elif "confirm" in a:
            bt = opts[self.menu_sel]
            if self.gs.build(bt, *self.cursor):
                assets.play(assets.SFX_BUILD); self.say(f"Built {bt}")
                self.submenu = None
            else:
                self.say("Can't build here / too poor")

    def _city_geo(self):
        cell = 18
        gw = GRID_W * cell
        ox = (W - gw) // 2
        oy = 22
        return cell, ox, oy

    def draw_city(self):
        ctext(W // 2, 4, "THE FRONTIER CITY", GOLD)
        pyxel.text(6, 4, f"Iron:{self.gs.iron}", GOLD)
        pyxel.text(W - 78, 4, f"Score:{self.gs.score()}", CREAM)

        cell, ox, oy = self._city_geo()
        for gy in range(GRID_H):
            for gx in range(GRID_W):
                x, y = ox + gx * cell, oy + gy * cell
                pyxel.rect(x, y, cell, cell, 12 if (gx + gy) % 2 else DGREEN)
                pyxel.rectb(x, y, cell, cell, SHADOW)
                b = self.gs.city.at(gx, gy)
                if b:
                    sprites.draw_building(b.btype, x + 1, y + 1, b.tier)
        # cursor
        cx, cy = ox + self.cursor[0] * cell, oy + self.cursor[1] * cell
        pyxel.rectb(cx - 1, cy - 1, cell + 2, cell + 2, WHITE)

        # info line for cell under cursor
        b = self.gs.city.at(*self.cursor)
        info_y = oy + GRID_H * cell + 3
        if b:
            d = content.BUILDINGS[b.btype]
            up = f"  [U:upgrade {d['upgrade_cost']}]" if b.tier < 2 else "  (max tier)"
            ctext(W // 2, info_y, f"{b.btype} T{b.tier} - {d['desc']}", CREAM)
            ctext(W // 2, info_y + 8, up.strip(), LGREY)
        else:
            ctext(W // 2, info_y, "empty plot", LGREY)
            ctext(W // 2, info_y + 8, "B: build here", DBROWN)

        # hero one-liner
        hy = info_y + 18
        if self.gs.hero:
            h = self.gs.hero
            ctext(W // 2, hy, f"{h.name} the {h.race} {h.klass}  HP {h.hp}/{h.max_hp}  "
                              f"Deck {len(h.deck)}  Depth {h.depth}", WHITE)
        else:
            ctext(W // 2, hy, "No hero in service - R to recruit", DBROWN)

        # action bar
        pyxel.rect(0, H - 9, W, 9, SHADOW)
        ctext(W // 2, H - 8, "B:Build U:Upgrade R:Recruit D:Dive S:Save X:Title", CREAM)

        if self.submenu == "build":
            self._draw_build_menu()

    def _draw_build_menu(self):
        opts = self.gs.buildable_types()
        locked = len(content.BUILDINGS) - len(opts)
        bw, bh = 150, 22 + len(opts) * 16
        bx, by = (W - bw) // 2, 34
        panel(bx, by, bw, bh, INK, GOLD)
        ctext(bx + bw // 2, by + 3, "BUILD", GOLD)
        for i, bt in enumerate(opts):
            info = content.BUILDINGS[bt]
            y = by + 13 + i * 16
            if i == self.menu_sel:
                pyxel.rect(bx + 2, y, bw - 4, 15, DBROWN)
            sprites.draw_building(bt, bx + 4, y, 1)
            col = WHITE if i == self.menu_sel else CREAM
            aff = "" if self.gs.can_afford(info["cost"]) else " (poor)"
            pyxel.text(bx + 24, y + 2, f"{bt}", col)
            pyxel.text(bx + 24, y + 9, f"{info['cost']} iron{aff}", GOLD if not aff else GOLD)
        if locked:
            ctext(bx + bw // 2, by + bh - 8, f"{locked} more via dungeon blueprints", LGREY)

    # ======================================================================
    # RECRUIT
    # ======================================================================
    def step_recruit(self, a):
        if "left" in a: self.sel = (self.sel - 1) % len(RACES)
        if "right" in a: self.sel = (self.sel + 1) % len(RACES)
        if "up" in a: self.menu_sel = (self.menu_sel - 1) % len(CLASSES)
        if "down" in a: self.menu_sel = (self.menu_sel + 1) % len(CLASSES)
        if "cancel" in a:
            self.scene = "city"
        elif "confirm" in a or "r" in a:
            race = RACES[self.sel]
            if race not in self.gs.city.available_races():
                self.say(f"{race}: build the {content.RACE_BUILDING[race]} first")
            else:
                self.gs.recruit(race, CLASSES[self.menu_sel], self.rng)
                assets.play(assets.SFX_WIN)
                self.say(f"{self.gs.hero.name} joins!")
                self.scene = "city"

    def draw_recruit(self):
        ctext(W // 2, 8, "RECRUIT A HERO", GOLD)
        race = RACES[self.sel]
        klass = CLASSES[self.menu_sel]
        avail = self.gs.city.available_races()
        # race row
        pyxel.text(20, 34, "Race:", LGREY)
        for i, r in enumerate(RACES):
            x = 56 + i * 60
            locked = r not in avail
            if i == self.sel:
                col = LGREY if locked else WHITE
            else:
                col = SHADOW if locked else DBROWN
            ctext(x, 34, r + ("*" if locked else ""), col)
        if race not in avail:
            ctext(W // 2, 44, f"* locked - build the {content.RACE_BUILDING[race]}", ORANGE)
        # class column
        pyxel.text(20, 54, "Class:", LGREY)
        for i, c in enumerate(CLASSES):
            y = 54 + i * 12
            col = WHITE if i == self.menu_sel else DBROWN
            pyxel.text(60, y, c, col)

        sprites.draw_hero(klass, 150, 70, scale=3)
        ri = content.RACES[race]
        from game.city import recruit_deck
        deck, hp = recruit_deck(race, klass, self.gs.city)
        if self.gs.city.get("Tavern") and self.gs.city.get("Tavern").tier >= 2:
            deck = deck + ["+1"]
        panel(16, 110, W - 32, 70, SHADOW, WOOD)
        pyxel.text(24, 116, f"{race} {klass}", WHITE)
        pyxel.text(24, 128, f"Max HP: {hp}", RED)
        pyxel.text(24, 138, f"Deck size: {len(deck)}", CREAM)
        pyxel.text(24, 148, f"Passive: {ri['blurb']}", MOSS)
        pyxel.text(24, 162, "Z: Confirm    X: Back", LGREY)

    # ======================================================================
    # DUNGEON
    # ======================================================================
    def _start_dive(self):
        self.dungeon = Dungeon.generate(self.rng, self.gs.hero.depth)
        self.scene = "dungeon"
        self.say("Goblin Caves - find and slay the boss")

    def step_dungeon(self, a):
        d = self.dungeon
        mv = None
        if "left" in a: mv = (-1, 0)
        elif "right" in a: mv = (1, 0)
        elif "up" in a: mv = (0, -1)
        elif "down" in a: mv = (0, 1)
        if mv:
            room = d.try_move(*mv)
            assets.play(assets.SFX_MOVE)
            if room:
                self._enter_room(room)
        if "cancel" in a:
            self.gs.on_dive_retreat()
            self.gs.save()
            self.say("Retreated to the city")
            self.scene = "city"

    def _enter_room(self, room):
        self.room = room
        if room.rtype in ("combat", "elite", "boss"):
            defs = [content.ENEMIES[n] for n in room.enemies]
            self.combat = CombatState(self.gs.hero, defs, self.rng, self.gs.hero.depth)
            self.combat_done = False
            self.sel = 0
            self.target = self.combat.first_target() or 0
            self.scene = "combat"
        elif room.rtype == "chest":
            room.cleared = True
            self.gs.award_iron("chest")
            assets.play(assets.SFX_BUILD)
            self._make_town_reward(after="dungeon")
        elif room.rtype == "rest":
            self.scene = "rest"
            self.menu_sel = 0

    def draw_dungeon(self):
        d = self.dungeon
        ox = (W - d.w * TILE) // 2
        oy = 18
        # HUD
        h = self.gs.hero
        pyxel.rect(0, 0, W, 16, SHADOW)
        pyxel.text(6, 5, f"{h.name}", WHITE)
        hpbar(70, 5, 60, h.hp, h.max_hp)
        pyxel.text(135, 5, f"{h.hp}/{h.max_hp}", CREAM)
        pyxel.text(190, 5, f"Depth {d.depth}", GOLD)
        # tiles
        for ty in range(d.h):
            for tx in range(d.w):
                if d.tiles[ty][tx]:
                    x, y = ox + tx * TILE, oy + ty * TILE
                    pyxel.rect(x, y, TILE, TILE, DBROWN if (tx + ty) % 2 else 2)
        # rooms
        for room in d.rooms.values():
            x, y = ox + room.cx * TILE, oy + room.cy * TILE
            ch, col = ROOM_ICON[room.rtype]
            if room.cleared and room.rtype not in ("start",):
                pyxel.text(x + 2, y + 1, "x", DGREEN)
            else:
                pyxel.text(x + 2, y + 1, ch, col)
        # player
        sprites.draw_walker(h.klass, ox + d.px * TILE, oy + d.py * TILE)
        pyxel.rect(0, H - 9, W, 9, SHADOW)
        ctext(W // 2, H - 8, "arrows: explore   X: retreat to city", CREAM)

    # ======================================================================
    # COMBAT
    # ======================================================================
    def step_combat(self, a):
        cb = self.combat
        if cb.over:
            if "confirm" in a:
                self._resolve_combat_end()
            return
        living = cb.living_enemies
        if "left" in a and cb.hand: self.sel = (self.sel - 1) % len(cb.hand)
        if "right" in a and cb.hand: self.sel = (self.sel + 1) % len(cb.hand)
        if "up" in a and living:
            idx = [cb.enemies.index(e) for e in living]
            self.target = idx[(idx.index(self.target) - 1) % len(idx)] if self.target in idx else idx[0]
        if "down" in a and living:
            idx = [cb.enemies.index(e) for e in living]
            self.target = idx[(idx.index(self.target) + 1) % len(idx)] if self.target in idx else idx[0]
        if "confirm" in a and cb.hand:
            self.sel = min(self.sel, len(cb.hand) - 1)
            if cb.can_play(self.sel):
                cb.play_card(self.sel, self.target)
                assets.play(assets.SFX_CARD)
                assets.play(assets.SFX_HIT, ch=1)
                if cb.hand:
                    self.sel = min(self.sel, len(cb.hand) - 1)
                if not cb.living_enemies:
                    pass
                elif self.target not in [cb.enemies.index(e) for e in cb.living_enemies]:
                    self.target = cb.first_target() or 0
            else:
                self.say("Not enough energy")
        if "e" in a:
            cb.end_player_turn()
            self.sel = 0

    def _resolve_combat_end(self):
        cb = self.combat
        if cb.victory:
            self.room.cleared = True
            kind = {"elite": "elite", "boss": "boss"}.get(self.room.rtype, "combat")
            self.gs.award_iron(kind)
            assets.play(assets.SFX_WIN)
            if self.room.rtype == "boss":
                self.gs.on_dive_complete()
                self.gs.save()
                self.result = ("dive", self.gs.hero)
                self._make_town_reward(after="result")  # boss grants a town card
            else:
                self._make_reward(self.room.rtype)
        else:
            assets.play(assets.SFX_LOSE)
            dead = self.gs.hero
            self.gs.on_hero_death()
            self.gs.save()
            self.result = ("death", dead)
            self.scene = "result"

    def draw_combat(self):
        cb = self.combat
        pyxel.cls(1)
        # background floor
        pyxel.rect(0, 120, W, 88, 2)
        # player
        h = self.gs.hero
        sprites.draw_hero(h.klass, 28, 70, scale=2)
        panel(8, 96, 78, 26, SHADOW, WOOD)
        pyxel.text(12, 99, h.name[:11], WHITE)
        hpbar(12, 108, 56, h.hp, h.max_hp)
        pyxel.text(70, 107, f"{h.hp}", CREAM)
        if cb.block:
            pyxel.rect(12, 114, 12, 7, LGREY); pyxel.text(13, 115, f"{cb.block}", INK)
        ps = status_str(cb.statuses)
        if ps: pyxel.text(28, 115, ps, MOSS)
        # energy orbs
        for i in range(cb.max_energy):
            c = GOLD if i < cb.energy else DBROWN
            pyxel.circ(14 + i * 8, 90, 3, c)
        pyxel.text(14 + cb.max_energy * 8, 87, f"{cb.energy}/{cb.max_energy}", GOLD)

        # enemies
        living = cb.living_enemies
        for i, e in enumerate(cb.enemies):
            ex, ey = 168, 40 + i * 60
            if not e.alive:
                pyxel.text(ex + 6, ey + 20, "x_x", DBROWN)
                continue
            big = not (e.sprite in ("goblin", "archer"))
            sprites.draw_enemy(e.sprite, ex, ey, big=(e.sprite in ("goblin", "archer")) is False or big)
            idx = cb.enemies.index(e)
            if idx == self.target and not cb.over:
                pyxel.tri(ex + 4, ey - 8, ex + 12, ey - 8, ex + 8, ey - 2, RED)
            # name + hp
            pyxel.text(ex - 4, ey - 16, e.name.split()[-1], WHITE)
            hpbar(ex - 4, ey - 8, 48, e.hp, e.max_hp)
            pyxel.text(ex + 46, ey - 9, f"{e.hp}", CREAM)
            if e.block:
                pyxel.rect(ex - 4, ey + 36, 12, 7, LGREY); pyxel.text(ex - 3, ey + 37, f"{e.block}", INK)
            es = status_str(e.statuses)
            if es: pyxel.text(ex + 10, ey + 37, es, ORANGE)
            # intent
            self._draw_intent(e, ex + 18, ey - 26)

        # hand
        self._draw_hand(cb)

        if cb.over:
            txt = "VICTORY!" if cb.victory else "DEFEATED"
            col = GOLD if cb.victory else RED
            pyxel.rect(0, 90, W, 24, INK)
            ctext(W // 2, 94, txt, col)
            ctext(W // 2, 104, "Z: continue", CREAM)

    def _draw_intent(self, e, x, y):
        mv = e.intent
        if mv.get("dmg"):
            from game.model import damage_after_mods
            dmg = damage_after_mods(mv["dmg"], e.statuses, self.combat.statuses)
            hits = mv.get("hits", 1)
            label = f"{dmg}x{hits}" if hits > 1 else f"{dmg}"
            pyxel.tri(x, y + 1, x + 6, y + 1, x + 3, y + 6, RED)
            pyxel.text(x + 9, y, label, RED)
        elif mv.get("type") == "defend":
            pyxel.rect(x, y, 6, 6, LGREY)
            pyxel.text(x + 9, y, "def", LGREY)
        else:
            pyxel.circ(x + 3, y + 3, 3, ORANGE)
            pyxel.text(x + 9, y, "buf", ORANGE)

    def _draw_hand(self, cb):
        n = len(cb.hand)
        cw, chh = 34, 54
        total = n * (cw + 2)
        startx = max(2, (W - total) // 2)
        y = H - chh - 1
        for i, c in enumerate(cb.hand):
            x = startx + i * (cw + 2)
            sel = (i == self.sel)
            yy = y - (8 if sel else 0)
            playable = cb.can_play(i)
            border = WHITE if sel else (rarity_color(c) if playable else DBROWN)
            fill = SHADOW if playable else 1
            panel(x, yy, cw, chh, fill, border)
            pyxel.circ(x + 5, yy + 5, 4, GOLD if playable else DBROWN)
            pyxel.text(x + 3, yy + 2, f"{c['cost']}", INK)
            # art icon top-right
            sprites.draw_card_art(c["art"], x + cw - 9, yy + 7)
            # name (wrapped to 2 lines, breaking on spaces)
            ncol = CREAM if playable else GREY
            for li, ln in enumerate(two_lines(c["name"], 8)):
                pyxel.text(x + 2, yy + 16 + li * 7, ln, ncol)
            # desc
            self._wrap_clip(c.get("desc", ""), x + 2, yy + 32, 8, yy + chh - 4, LGREY)
        ctext(W // 2, H - 6, "<>:card  ^v:target  Z:play  E:end turn", CREAM)

    def _wrap_clip(self, text, x, y, maxc, ymax, col):
        line, ly = "", y
        for wd in text.split():
            if len(line) + len(wd) + 1 > maxc:
                if ly > ymax:
                    return
                pyxel.text(x, ly, line, col); ly += 6; line = wd
            else:
                line = (line + " " + wd).strip()
        if line and ly <= ymax:
            pyxel.text(x, ly, line, col)

    # ======================================================================
    # REWARD
    # ======================================================================
    def _make_reward(self, room_type):
        names = self.gs.reward_cards(room_type, self.rng)
        self.reward_cards = [content.lookup_card(n) for n in names]
        self.reward_kind = "deck"
        self.reward_after = "dungeon"
        self.sel = 0
        self.scene = "reward"

    def _make_town_reward(self, after):
        self.reward_cards = self.gs.town_reward(self.rng)
        self.reward_kind = "town"
        self.reward_after = after
        self.sel = 0
        self.scene = "reward"

    def step_reward(self, a):
        if "left" in a: self.sel = (self.sel - 1) % len(self.reward_cards)
        if "right" in a: self.sel = (self.sel + 1) % len(self.reward_cards)
        if "confirm" in a:
            tc = self.reward_cards[self.sel]
            if self.reward_kind == "deck":
                self.gs.hero.deck.append(tc["name"])
                self.say(f"Added {tc['name']}")
            else:
                self.gs.apply_town_card(tc)
                self.gs.save()
                if tc["kind"] == "blueprint":
                    self.say(f"{tc['target']} unlocked!")
                else:
                    self.say(tc["desc"])
            assets.play(assets.SFX_SELECT)
            self.scene = self.reward_after
        elif "cancel" in a:
            self.say("Skipped")
            self.scene = self.reward_after

    def draw_reward(self):
        pyxel.cls(1)
        if self.reward_kind == "town":
            ctext(W // 2, 18, "A Find for the City", GOLD)
            ctext(W // 2, 30, "choose a boon for the town", CREAM)
        else:
            ctext(W // 2, 18, "Spoils of Battle", GOLD)
            ctext(W // 2, 30, "choose a card for your deck", CREAM)
        n = len(self.reward_cards)
        cw, chh = 50, 66
        total = n * (cw + 6)
        startx = (W - total) // 2
        for i, c in enumerate(self.reward_cards):
            x = startx + i * (cw + 6)
            y = 64 - (8 if i == self.sel else 0)
            if self.reward_kind == "town":
                self._draw_town_face(c, x, y, cw, chh, i == self.sel)
            else:
                self._draw_reward_face(c, x, y, cw, chh, i == self.sel)
        ctext(W // 2, 158, "<>: choose   Z: take   X: skip", CREAM)

    def _draw_reward_face(self, c, x, y, cw, chh, sel):
        border = WHITE if sel else rarity_color(c)
        panel(x, y, cw, chh, SHADOW, border)
        pyxel.circ(x + 6, y + 6, 5, GOLD)
        pyxel.text(x + 4, y + 3, f"{c['cost']}", INK)
        pyxel.text(x + cw - 18, y + 3, c["rarity"][:4], rarity_color(c))
        sprites.draw_card_art(c["art"], x + cw // 2, y + 24)
        for li, ln in enumerate(two_lines(c["name"], 12)):
            ctext(x + cw // 2, y + 34 + li * 7, ln, CREAM)
        self._wrap_clip(c.get("desc", ""), x + 3, y + 48, 12, y + chh - 6, LGREY)

    def _draw_town_face(self, tc, x, y, cw, chh, sel):
        border = WHITE if sel else GOLD
        panel(x, y, cw, chh, SHADOW, border)
        tag = "BLUEPRINT" if tc["kind"] == "blueprint" else "BOON"
        tcol = BLUE if tc["kind"] == "blueprint" else MOSS
        ctext(x + cw // 2, y + 4, tag, tcol)
        sprites.draw_card_art(tc["art"], x + cw // 2, y + 24)
        for li, ln in enumerate(two_lines(tc["name"], 12)):
            ctext(x + cw // 2, y + 34 + li * 7, ln, CREAM)
        self._wrap_clip(tc.get("desc", ""), x + 3, y + 48, 12, y + chh - 6, LGREY)

    def _wrap(self, text, x, y, w, col):
        maxc = max(1, w // 4)
        line, ly = "", y
        for wd in text.split():
            if len(line) + len(wd) + 1 > maxc:
                pyxel.text(x, ly, line, col); ly += 7; line = wd
            else:
                line = (line + " " + wd).strip()
        if line:
            pyxel.text(x, ly, line, col)

    # ======================================================================
    # REST
    # ======================================================================
    def step_rest(self, a):
        if "left" in a or "right" in a:
            self.menu_sel ^= 1
        if "confirm" in a:
            h = self.gs.hero
            if self.menu_sel == 0:
                heal = int(h.max_hp * 0.3)
                h.hp = min(h.max_hp, h.hp + heal)
                self.say(f"Rested: +{heal} HP")
                assets.play(assets.SFX_HEAL)
            else:
                rem = content.hone_pick(h.deck)
                if rem:
                    h.deck.remove(rem)
                    self.say(f"Honed: removed a {rem}")
                    assets.play(assets.SFX_WIN)
                else:
                    h.hp = min(h.max_hp, h.hp + int(h.max_hp * 0.3))
                    self.say("Deck too small - rested instead")
                    assets.play(assets.SFX_HEAL)
            self.room.cleared = True
            self.scene = "dungeon"
        elif "cancel" in a:
            self.room.cleared = True
            self.scene = "dungeon"

    def draw_rest(self):
        pyxel.cls(1)
        ctext(W // 2, 30, "A Quiet Campfire", ORANGE)
        pyxel.elli(W // 2 - 10, 50, 20, 10, RED)
        pyxel.elli(W // 2 - 6, 46, 12, 8, ORANGE)
        opts = [("Rest  (+30% HP)", MOSS), ("Hone  (remove a card)", BLUE)]
        for i, (label, col) in enumerate(opts):
            x = 40 + i * 100
            sel = (i == self.menu_sel)
            panel(x, 90, 90, 30, SHADOW if sel else 1, WHITE if sel else WOOD)
            ctext(x + 45, 102, label, col)
        ctext(W // 2, 150, "<>: choose   Z: confirm", CREAM)

    # ======================================================================
    # RESULT
    # ======================================================================
    def step_result(self, a):
        if "confirm" in a:
            self.scene = "city"

    def draw_result(self):
        kind, hero = self.result
        if kind == "death":
            ctext(W // 2, 40, "A HERO HAS FALLEN", RED)
            ctext(W // 2, 60, f"{hero.name} the {hero.race} {hero.klass}", CREAM)
            ctext(W // 2, 72, "their saga ends here", DBROWN)
            sprites.draw_hero(hero.klass, W // 2 - 16, 90, scale=2)
            pyxel.line(W // 2 - 20, 132, W // 2 + 20, 132, DBROWN)
        else:
            ctext(W // 2, 40, "THE BOSS IS SLAIN", GOLD)
            ctext(W // 2, 60, f"{hero.name} returns victorious!", CREAM)
            ctext(W // 2, 72, f"Now Depth {hero.depth} - veteran grows stronger", MOSS)
            sprites.draw_hero(hero.klass, W // 2 - 16, 88, scale=2)
        ctext(W // 2, 150, f"Score: {self.gs.score()}   Bosses: {self.gs.bosses_killed}", WHITE)
        ctext(W // 2, 175, "Z: return to the city", CREAM)


if __name__ == "__main__":
    App().run()
