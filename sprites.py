"""Actor sprites drawn with Pyxel primitives (no external art)."""
import pyxel

# palette indices (see game/content.PALETTE)
INK, SHADOW, DBROWN, WOOD, LEATHER, SKIN, CREAM, WHITE = 0, 1, 2, 3, 4, 5, 6, 7
RED, ORANGE, GOLD, MOSS, DGREEN, BLUE, GREY, LGREY = 8, 9, 10, 11, 12, 13, 14, 15


def _shadow(cx, by, w):
    pyxel.elli(cx - w // 2, by - 2, w, 4, SHADOW)


def draw_goblin(x, y, scale=1):
    """x,y = top-left of a ~16x18 box (scaled)."""
    s = scale
    cx = x + 8 * s
    _shadow(cx, y + 18 * s, 12 * s)
    # body
    pyxel.elli(x + 3 * s, y + 8 * s, 10 * s, 9 * s, MOSS)
    pyxel.rect(x + 5 * s, y + 14 * s, 6 * s, 4 * s, WOOD)  # loincloth
    # ears
    pyxel.tri(x + 1 * s, y + 3 * s, x + 4 * s, y + 5 * s, x + 2 * s, y + 7 * s, MOSS)
    pyxel.tri(x + 15 * s, y + 3 * s, x + 12 * s, y + 5 * s, x + 14 * s, y + 7 * s, MOSS)
    # head
    pyxel.circ(cx, y + 5 * s, 4 * s, MOSS)
    pyxel.circ(cx, y + 5 * s, 4 * s, MOSS)
    # eyes
    pyxel.pset(cx - 2 * s, y + 5 * s, RED) if s == 1 else pyxel.rect(cx - 3 * s, y + 4 * s, 2 * s, 2 * s, RED)
    pyxel.pset(cx + 1 * s, y + 5 * s, RED) if s == 1 else pyxel.rect(cx + 1 * s, y + 4 * s, 2 * s, 2 * s, RED)


def draw_archer(x, y, scale=1):
    s = scale
    draw_goblin(x, y, scale)
    # bow
    pyxel.elli(x + 12 * s, y + 4 * s, 4 * s, 12 * s, WOOD)
    pyxel.rect(x + 13 * s, y + 5 * s, 1 * s, 10 * s, INK)
    pyxel.line(x + 13 * s, y + 5 * s, x + 13 * s, y + 15 * s, CREAM)


def draw_brute(x, y, scale=2):
    s = scale
    cx = x + 8 * s
    _shadow(cx, y + 19 * s, 16 * s)
    pyxel.elli(x + 1 * s, y + 7 * s, 14 * s, 12 * s, DGREEN)
    pyxel.elli(x + 2 * s, y + 8 * s, 12 * s, 9 * s, MOSS)
    pyxel.rect(x + 2 * s, y + 9 * s, 12 * s, 3 * s, GREY)  # armor band
    pyxel.circ(cx, y + 5 * s, 5 * s, MOSS)
    pyxel.rect(cx - 4 * s, y + 1 * s, 8 * s, 2 * s, GREY)  # helm
    pyxel.rect(cx - 3 * s, y + 4 * s, 2 * s, 2 * s, RED)
    pyxel.rect(cx + 1 * s, y + 4 * s, 2 * s, 2 * s, RED)
    # club
    pyxel.rect(x + 13 * s, y + 2 * s, 2 * s, 10 * s, WOOD)
    pyxel.rect(x + 12 * s, y + 1 * s, 4 * s, 4 * s, GREY)


def draw_warlord(x, y, scale=2):
    s = scale
    cx = x + 8 * s
    _shadow(cx, y + 20 * s, 18 * s)
    # cape
    pyxel.tri(cx, y + 6 * s, x - 1 * s, y + 19 * s, x + 17 * s, y + 19 * s, RED)
    pyxel.elli(x + 1 * s, y + 7 * s, 14 * s, 12 * s, DGREEN)
    pyxel.elli(x + 2 * s, y + 8 * s, 12 * s, 9 * s, MOSS)
    pyxel.rect(x + 2 * s, y + 9 * s, 12 * s, 3 * s, GOLD)  # belt
    pyxel.circ(cx, y + 5 * s, 5 * s, MOSS)
    # crown
    pyxel.rect(cx - 4 * s, y + 0 * s, 8 * s, 2 * s, GOLD)
    pyxel.tri(cx - 4 * s, y, cx - 3 * s, y - 2 * s, cx - 2 * s, y, GOLD)
    pyxel.tri(cx - 1 * s, y, cx, y - 3 * s, cx + 1 * s, y, GOLD)
    pyxel.tri(cx + 2 * s, y, cx + 3 * s, y - 2 * s, cx + 4 * s, y, GOLD)
    pyxel.rect(cx - 3 * s, y + 4 * s, 2 * s, 2 * s, ORANGE)
    pyxel.rect(cx + 1 * s, y + 4 * s, 2 * s, 2 * s, ORANGE)
    # axe
    pyxel.rect(x + 14 * s, y + 2 * s, 2 * s, 14 * s, WOOD)
    pyxel.tri(x + 14 * s, y + 2 * s, x + 14 * s, y + 8 * s, x + 19 * s, y + 5 * s, GREY)


def draw_hero(klass, x, y, scale=2, facing=1):
    s = scale
    cx = x + 8 * s
    _shadow(cx, y + 20 * s, 14 * s)
    cloth = {"Warrior": RED, "Mage": BLUE, "Rogue": DGREEN}[klass]
    # legs
    pyxel.rect(cx - 3 * s, y + 14 * s, 2 * s, 5 * s, DBROWN)
    pyxel.rect(cx + 1 * s, y + 14 * s, 2 * s, 5 * s, DBROWN)
    # torso
    pyxel.elli(x + 3 * s, y + 7 * s, 10 * s, 10 * s, cloth)
    # head
    pyxel.circ(cx, y + 5 * s, 4 * s, SKIN)
    if klass == "Warrior":
        pyxel.rect(cx - 4 * s, y + 1 * s, 8 * s, 2 * s, GREY)        # helm
        pyxel.rect(x + 12 * s, y + 2 * s, 2 * s, 14 * s, LGREY)      # sword
        pyxel.tri(x + 11 * s, y + 1 * s, x + 14 * s, y + 1 * s, x + 12 * s + s, y - 2 * s, LGREY)
    elif klass == "Mage":
        pyxel.tri(cx - 4 * s, y + 3 * s, cx + 4 * s, y + 3 * s, cx, y - 4 * s, BLUE)  # hat
        pyxel.rect(cx - 2 * s, y + 6 * s, 4 * s, 3 * s, WHITE)       # beard
        pyxel.rect(x + 12 * s, y - 2 * s, 2 * s, 18 * s, WOOD)       # staff
        pyxel.circ(x + 13 * s, y - 2 * s, 2 * s, ORANGE)            # staff gem
    else:  # Rogue
        pyxel.tri(cx - 5 * s, y + 5 * s, cx + 5 * s, y + 5 * s, cx, y - 2 * s, DGREEN)  # hood
        pyxel.circ(cx, y + 5 * s, 3 * s, SKIN)
        pyxel.rect(x + 12 * s, y + 8 * s, 2 * s, 6 * s, LGREY)       # dagger
        pyxel.rect(x + 1 * s, y + 8 * s, 2 * s, 6 * s, LGREY)


ENEMY_DRAW = {
    "goblin": draw_goblin,
    "archer": draw_archer,
    "brute": draw_brute,
    "warlord": draw_warlord,
}


def draw_enemy(sprite, x, y, big=False):
    fn = ENEMY_DRAW[sprite]
    if sprite in ("goblin", "archer"):
        fn(x, y, scale=2 if big else 1)
    else:
        fn(x, y, scale=2)


def draw_walker(klass, x, y):
    """Tiny 8px dungeon avatar."""
    cloth = {"Warrior": RED, "Mage": BLUE, "Rogue": DGREEN}[klass]
    pyxel.rect(x + 2, y + 3, 4, 4, cloth)
    pyxel.circ(x + 3, y + 2, 2, SKIN)
    pyxel.pset(x + 2, y + 6, DBROWN)
    pyxel.pset(x + 5, y + 6, DBROWN)


# ===========================================================================
# BUILDINGS (drawn in a 16x16 box anchored at x,y)
# ===========================================================================
def _house(x, y, wall, roof):
    pyxel.rect(x + 2, y + 7, 12, 9, wall)
    pyxel.tri(x + 1, y + 7, x + 14, y + 7, x + 8, y + 1, roof)


def _b_tavern(x, y):
    _house(x, y, WOOD, RED)
    pyxel.rect(x + 6, y + 10, 4, 6, DBROWN)        # door
    pyxel.rect(x + 11, y + 9, 3, 3, GOLD)          # mug sign
    pyxel.pset(x + 13, y + 9, CREAM)


def _b_library(x, y):
    _house(x, y, BLUE, GREY)
    pyxel.rect(x + 5, y + 10, 6, 5, CREAM)         # open book
    pyxel.line(x + 8, y + 10, x + 8, y + 14, BLUE)
    pyxel.line(x + 6, y + 12, x + 7, y + 12, GREY)


def _b_smithy(x, y):
    _house(x, y, GREY, DBROWN)
    pyxel.rect(x + 11, y + 2, 3, 6, DBROWN)        # chimney
    pyxel.rect(x + 11, y + 1, 3, 2, ORANGE)        # forge glow
    pyxel.rect(x + 5, y + 11, 5, 2, LGREY)         # anvil
    pyxel.rect(x + 6, y + 13, 3, 2, GREY)


def _b_enclave(x, y):
    pyxel.rect(x + 7, y + 9, 2, 7, DBROWN)         # trunk
    pyxel.circ(x + 8, y + 6, 5, DGREEN)
    pyxel.circ(x + 5, y + 8, 3, MOSS)
    pyxel.circ(x + 11, y + 8, 3, MOSS)
    pyxel.pset(x + 8, y + 5, GOLD)                 # glimmer


def _b_dwarven(x, y):
    pyxel.tri(x + 1, y + 15, x + 15, y + 15, x + 8, y + 2, GREY)   # mountain
    pyxel.tri(x + 4, y + 15, x + 12, y + 15, x + 8, y + 6, LGREY)
    pyxel.rect(x + 6, y + 10, 4, 5, INK)           # gate
    pyxel.rect(x + 5, y + 9, 6, 1, GOLD)           # lintel


def _b_warcollege(x, y):
    _house(x, y, RED, DBROWN)
    pyxel.line(x + 4, y + 9, x + 11, y + 15, LGREY)   # crossed swords
    pyxel.line(x + 11, y + 9, x + 4, y + 15, LGREY)
    pyxel.line(x + 8, y + 1, x + 8, y + 6, WOOD)      # banner pole
    pyxel.tri(x + 8, y + 1, x + 8, y + 5, x + 12, y + 3, GOLD)


def _b_magetower(x, y):
    pyxel.rect(x + 5, y + 4, 6, 12, BLUE)
    pyxel.tri(x + 3, y + 4, x + 13, y + 4, x + 8, y - 1, GREY)
    pyxel.circ(x + 8, y + 8, 2, GOLD)              # arcane orb
    pyxel.pset(x + 8, y + 5, CREAM)
    pyxel.rect(x + 7, y + 12, 2, 4, INK)           # door


def _b_thieves(x, y):
    _house(x, y, DGREEN, SHADOW)
    pyxel.tri(x + 5, y + 13, x + 11, y + 13, x + 8, y + 7, INK)   # hood
    pyxel.pset(x + 7, y + 11, RED)
    pyxel.pset(x + 9, y + 11, RED)
    pyxel.line(x + 8, y + 12, x + 8, y + 15, LGREY)               # dagger


_BUILDING_DRAW = {
    "Tavern": _b_tavern, "Library": _b_library, "Smithy": _b_smithy,
    "Elven Enclave": _b_enclave, "Dwarven Hall": _b_dwarven,
    "War College": _b_warcollege, "Mage Tower": _b_magetower,
    "Thieves' Guild": _b_thieves,
}


def draw_building(btype, x, y, tier=1):
    _BUILDING_DRAW[btype](x, y)
    if tier >= 2:
        pyxel.circ(x + 14, y + 2, 2, GOLD)
        pyxel.pset(x + 14, y + 2, WHITE)


# ===========================================================================
# CARD ART ICONS (drawn centred at cx,cy within a ~14x12 box)
# ===========================================================================
def _i_sword(cx, cy):
    pyxel.rect(cx - 1, cy - 6, 2, 9, LGREY)
    pyxel.line(cx - 3, cy + 2, cx + 3, cy + 2, GOLD)
    pyxel.rect(cx - 1, cy + 3, 2, 4, WOOD)


def _i_axe(cx, cy):
    pyxel.rect(cx, cy - 5, 2, 11, WOOD)
    pyxel.tri(cx, cy - 6, cx, cy + 1, cx - 6, cy - 3, LGREY)
    pyxel.tri(cx + 2, cy - 6, cx + 2, cy + 1, cx + 8, cy - 3, LGREY)


def _i_hammer(cx, cy):
    pyxel.rect(cx - 1, cy - 1, 2, 8, WOOD)
    pyxel.rect(cx - 4, cy - 6, 9, 5, GREY)
    pyxel.rectb(cx - 4, cy - 6, 9, 5, LGREY)


def _i_shield(cx, cy):
    pyxel.rect(cx - 4, cy - 5, 9, 7, GREY)
    pyxel.tri(cx - 4, cy + 1, cx + 4, cy + 1, cx, cy + 6, GREY)
    pyxel.rect(cx - 1, cy - 4, 2, 8, GOLD)
    pyxel.line(cx - 3, cy - 1, cx + 3, cy - 1, GOLD)


def _i_flame(cx, cy):
    pyxel.tri(cx - 4, cy + 5, cx + 4, cy + 5, cx, cy - 6, RED)
    pyxel.tri(cx - 3, cy + 5, cx + 3, cy + 5, cx, cy - 1, ORANGE)
    pyxel.circ(cx, cy + 3, 2, GOLD)


def _i_ice(cx, cy):
    for dx, dy in ((0, -6), (0, 6), (-5, -3), (5, 3), (-5, 3), (5, -3)):
        pyxel.line(cx, cy, cx + dx, cy + dy, LGREY)
    pyxel.circ(cx, cy, 2, BLUE)


def _i_bolt(cx, cy):
    pyxel.line(cx - 3, cy - 6, cx + 1, cy - 1, GOLD)
    pyxel.line(cx + 1, cy - 1, cx - 2, cy + 1, GOLD)
    pyxel.line(cx - 2, cy + 1, cx + 3, cy + 6, GOLD)
    pyxel.pset(cx, cy, WHITE)


def _i_poison(cx, cy):
    pyxel.circ(cx, cy + 2, 4, MOSS)
    pyxel.tri(cx - 3, cy + 1, cx + 3, cy + 1, cx, cy - 6, MOSS)
    pyxel.pset(cx - 1, cy + 1, INK)
    pyxel.pset(cx + 1, cy + 1, INK)
    pyxel.pset(cx, cy + 3, DGREEN)


def _i_knives(cx, cy):
    pyxel.line(cx - 5, cy - 5, cx + 4, cy + 4, LGREY)
    pyxel.line(cx + 5, cy - 5, cx - 4, cy + 4, LGREY)
    pyxel.line(cx - 5, cy + 4, cx - 3, cy + 6, WOOD)
    pyxel.line(cx + 5, cy + 4, cx + 3, cy + 6, WOOD)


def _i_scroll(cx, cy):
    pyxel.rect(cx - 4, cy - 4, 9, 9, CREAM)
    pyxel.line(cx - 2, cy - 1, cx + 2, cy - 1, WOOD)
    pyxel.line(cx - 2, cy + 1, cx + 2, cy + 1, WOOD)
    pyxel.rect(cx - 5, cy - 4, 1, 9, WOOD)
    pyxel.rect(cx + 5, cy - 4, 1, 9, WOOD)


def _i_skull(cx, cy):
    pyxel.circ(cx, cy - 1, 4, CREAM)
    pyxel.rect(cx - 2, cy + 2, 5, 3, CREAM)
    pyxel.pset(cx - 2, cy - 1, INK)
    pyxel.pset(cx + 2, cy - 1, INK)
    pyxel.pset(cx, cy + 1, INK)


def _i_fist(cx, cy):
    pyxel.rect(cx - 4, cy - 2, 9, 6, SKIN)
    pyxel.rect(cx - 4, cy + 4, 9, 2, LEATHER)
    for dx in (-2, 0, 2):
        pyxel.pset(cx + dx, cy - 2, DBROWN)


def _i_star(cx, cy):
    for dx, dy in ((0, -6), (0, 6), (-6, 0), (6, 0)):
        pyxel.line(cx, cy, cx + dx, cy + dy, GOLD)
    pyxel.circ(cx, cy, 2, WHITE)


def _i_bow(cx, cy):
    pyxel.elli(cx - 4, cy - 6, 6, 13, WOOD)
    pyxel.rect(cx - 1, cy - 6, 1, 13, INK)
    pyxel.line(cx, cy - 5, cx, cy + 5, CREAM)
    pyxel.line(cx - 4, cy, cx + 5, cy, LGREY)      # arrow


def _i_meteor(cx, cy):
    pyxel.line(cx - 6, cy - 6, cx + 1, cy + 1, ORANGE)
    pyxel.line(cx - 4, cy - 7, cx + 2, cy, GOLD)
    pyxel.circ(cx + 2, cy + 2, 3, RED)
    pyxel.circ(cx + 2, cy + 2, 1, GOLD)


def _i_blueprint(cx, cy):
    pyxel.rect(cx - 5, cy - 5, 11, 11, BLUE)
    pyxel.rectb(cx - 5, cy - 5, 11, 11, LGREY)
    for d in (-2, 1):
        pyxel.line(cx + d, cy - 5, cx + d, cy + 5, LGREY)
        pyxel.line(cx - 5, cy + d, cx + 5, cy + d, LGREY)
    pyxel.rect(cx + 2, cy + 2, 3, 3, CREAM)


def _i_iron(cx, cy):
    pyxel.tri(cx - 5, cy + 5, cx + 5, cy + 5, cx + 3, cy, GREY)
    pyxel.tri(cx - 5, cy + 5, cx + 5, cy + 5, cx - 3, cy, LGREY)
    pyxel.tri(cx - 3, cy, cx + 3, cy, cx, cy - 4, GREY)
    pyxel.pset(cx, cy - 3, GOLD)


def _i_relic(cx, cy):
    pyxel.line(cx - 4, cy - 5, cx, cy - 1, GOLD)
    pyxel.line(cx + 4, cy - 5, cx, cy - 1, GOLD)
    pyxel.circ(cx, cy + 2, 4, GOLD)
    pyxel.circ(cx, cy + 2, 2, RED)


_CARD_ART = {
    "sword": _i_sword, "axe": _i_axe, "hammer": _i_hammer, "shield": _i_shield,
    "flame": _i_flame, "ice": _i_ice, "bolt": _i_bolt, "poison": _i_poison,
    "knives": _i_knives, "scroll": _i_scroll, "skull": _i_skull, "fist": _i_fist,
    "star": _i_star, "bow": _i_bow, "meteor": _i_meteor,
    "blueprint": _i_blueprint, "iron": _i_iron, "relic": _i_relic,
}


def draw_card_art(art, cx, cy):
    fn = _CARD_ART.get(art)
    if fn:
        fn(cx, cy)
    else:
        pyxel.circ(cx, cy, 2, LGREY)
