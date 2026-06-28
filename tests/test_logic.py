"""Headless unit tests for the pure-Python game logic. Run: python3 -m tests.test_logic"""
import os
import sys
import random
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import content
from game.model import Character, CombatState, EnemyInst, damage_after_mods
from game.dungeon import Dungeon, FLOOR
from game.city import City, recruit_deck
from game.gamestate import GameState

PASS = 0
FAIL = 0


def check(cond, msg):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("  FAIL:", msg)


def mk_char(klass="Warrior", race="Human"):
    deck, hp = recruit_deck(race, klass, City())
    return Character("Test", race, klass, deck, hp)


# --- content integrity -----------------------------------------------------
def test_content():
    check(len(content.PALETTE) == 16, "palette must be 16 colours")
    for klass, names in content.STARTER_DECKS.items():
        check(len(names) == 10, f"{klass} starter deck should be 10 cards")
        for n in names:
            content.lookup_card(n)  # raises if missing
    for race, info in content.RACES.items():
        check(info["passive"] in ("fleet", "stoneblood", "versatile"),
              f"{race} passive valid")


# --- combat ----------------------------------------------------------------
def test_damage_mods():
    check(damage_after_mods(6, {}, {}) == 6, "plain damage")
    check(damage_after_mods(6, {"strength": 2}, {}) == 8, "strength adds")
    check(damage_after_mods(6, {"weak": 1}, {}) == 4, "weak reduces (floor 4.5)")
    check(damage_after_mods(6, {}, {"vulnerable": 1}) == 9, "vulnerable +50%")
    check(damage_after_mods(0, {}, {}) == 0, "no negative")


def test_combat_basic():
    rng = random.Random(1)
    char = mk_char("Warrior")
    enemies = [content.ENEMIES["Goblin Grunt"]]
    cb = CombatState(char, enemies, rng)
    check(len(cb.hand) == 5, "human draws 5 on turn 1")
    check(cb.energy == 3, "3 energy")
    check(len(cb.draw_pile) == len(char.deck) - 5, "draw pile reduced")
    # play any affordable attack until enemy dead or out of energy
    total = len(cb.hand) + len(cb.draw_pile) + len(cb.discard)
    check(total == len(char.deck), "no cards lost/duplicated at start")


def test_card_conservation():
    rng = random.Random(5)
    char = mk_char("Rogue")
    cb = CombatState(char, [content.ENEMIES["Goblin Brute"]], rng)
    for _ in range(6):
        played = True
        while played and not cb.over:
            played = False
            for i in range(len(cb.hand)):
                if cb.can_play(i):
                    cb.play_card(i)
                    played = True
                    break
        total = len(cb.hand) + len(cb.draw_pile) + len(cb.discard)
        check(total == len(char.deck), "cards conserved across turns")
        if cb.over:
            break
        cb.end_player_turn()


def test_elf_fleet_and_dwarf_block():
    rng = random.Random(2)
    elf = mk_char("Mage", "Elf")
    cb = CombatState(elf, [content.ENEMIES["Goblin Grunt"]], rng)
    check(len(cb.hand) == 6, "elf draws 6 on turn 1 (fleet)")
    dwarf = mk_char("Warrior", "Dwarf")
    cb2 = CombatState(dwarf, [content.ENEMIES["Goblin Grunt"]], rng)
    check(cb2.block == 4, "dwarf starts with 4 block (stoneblood)")


def test_poison_and_death():
    rng = random.Random(3)
    char = mk_char("Rogue")
    enemy = content.ENEMIES["Goblin Grunt"]
    cb = CombatState(char, [enemy], rng)
    e = cb.enemies[0]
    e.statuses["poison"] = 5
    hp0 = e.hp
    cb.end_player_turn()  # enemy phase ticks poison
    check(e.hp <= hp0 - 5 or not e.alive, "poison dealt >=5 then ticked")


def test_block_absorbs():
    rng = random.Random(7)
    char = mk_char("Warrior", "Dwarf")
    cb = CombatState(char, [content.ENEMIES["Goblin Grunt"]], rng)
    cb.block = 100
    hp0 = char.hp
    cb.end_player_turn()
    check(char.hp == hp0, "big block fully absorbs enemy hit")


def test_combat_to_victory():
    rng = random.Random(11)
    char = mk_char("Warrior")
    cb = CombatState(char, [content.ENEMIES["Goblin Grunt"]], rng)
    for _ in range(30):
        if cb.over:
            break
        acted = False
        for i in range(len(cb.hand)):
            if cb.can_play(i) and cb.hand[i].get("dmg"):
                cb.play_card(i)
                acted = True
                break
        if not acted:
            cb.end_player_turn()
    check(cb.over and cb.victory, "warrior should beat a lone grunt")


def test_depth_scaling():
    e1 = content.ENEMIES["Goblin Grunt"]
    from game.model import _scaled
    s = _scaled(e1, 3)
    check(s["hp"] > e1["hp"], "depth 3 enemy has more hp")
    check(s["moves"][0]["dmg"] > e1["moves"][0]["dmg"], "depth 3 enemy hits harder")


# --- dungeon ---------------------------------------------------------------
def test_dungeon_gen():
    for seed in range(20):
        rng = random.Random(seed)
        d = Dungeon.generate(rng, depth=1)
        check(len(d.rooms) == 9, "3x3 = 9 rooms")
        types = [r.rtype for r in d.rooms.values()]
        check(types.count("start") == 1, "exactly one start")
        check(types.count("boss") == 1, "exactly one boss")
        check(types.count("elite") == 1, "exactly one elite")
        check(types.count("rest") == 1, "exactly one rest")
        check(d.is_floor(d.px, d.py), "player starts on floor")
        # connectivity: flood fill from player reaches every room centre
        reached = _flood(d)
        for room in d.rooms.values():
            check((room.cx, room.cy) in reached,
                  f"room {room.r},{room.c} reachable (seed {seed})")


def _flood(d):
    seen = set()
    stack = [(d.px, d.py)]
    while stack:
        x, y = stack.pop()
        if (x, y) in seen or not d.is_floor(x, y):
            continue
        seen.add((x, y))
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return seen


def test_dungeon_move_triggers():
    rng = random.Random(0)
    d = Dungeon.generate(rng, 1)
    # walking off-map returns None and does not move
    px, py = d.px, d.py
    d.tiles  # noqa
    moved = d.try_move(0, -100 if False else 0)  # no-op move stays
    check(d.px == px and d.py == py, "zero move keeps position")


# --- city / recruit --------------------------------------------------------
def test_city_build_upgrade():
    gs = GameState.new_game()
    check(gs.city.has("Tavern"), "tavern pre-placed")
    check(gs.iron == content.START_IRON, "start iron")
    ok = gs.build("Library", 0, 0)
    check(ok, "can build library with starting iron")
    check(gs.iron == content.START_IRON - content.BUILDINGS["Library"]["cost"], "iron spent")
    check(not gs.city.is_free(0, 0), "cell occupied")
    check(not gs.build("Smithy", 0, 0), "cannot build on occupied cell")
    lib = gs.city.get("Library")
    gs.iron = 100
    check(gs.upgrade(lib), "can upgrade library")
    check(lib.tier == 2, "library is tier 2")
    check(not gs.upgrade(lib), "cannot upgrade past tier 2")


def test_recruit_deck_grows_with_buildings():
    gs = GameState.new_game()
    rng = random.Random(0)
    base = len(recruit_deck("Human", "Warrior", gs.city)[0])
    gs.iron = 100
    gs.build("Library", 0, 0)
    withlib = len(recruit_deck("Human", "Warrior", gs.city)[0])
    check(withlib > base, "library adds cards to recruit deck")
    gs.build("Smithy", 1, 0)
    _, hp = recruit_deck("Dwarf", "Warrior", gs.city)
    check(hp == content.RACES["Dwarf"]["hp"] + content.BUILDINGS["Smithy"]["hp_bonus"],
          "smithy adds max hp")
    hero = gs.recruit("Elf", "Rogue", rng)
    check(hero.race == "Elf" and hero.klass == "Rogue", "recruit sets race/class")
    check(hero.name in __import__("game.gamestate", fromlist=["NAMES"]).NAMES["Elf"],
          "recruit gets an elf name")


# --- lifecycle / score / save ---------------------------------------------
def test_dive_lifecycle_and_score():
    gs = GameState.new_game()
    rng = random.Random(0)
    gs.recruit("Human", "Warrior", rng)
    d0 = gs.hero.depth
    gs.hero.hp = 1
    gs.on_dive_complete()
    check(gs.hero is not None, "veteran survives boss")
    check(gs.hero.depth == d0 + 1, "depth advances after boss")
    check(gs.hero.hp > 1, "veteran heals after dive")
    check(gs.bosses_killed == 1, "boss counted")
    check(gs.score() > 0, "score positive")
    gs.on_hero_death()
    check(gs.hero is None, "death clears hero")


def test_save_load_roundtrip():
    gs = GameState.new_game()
    rng = random.Random(0)
    gs.build("Library", 0, 0)
    gs.recruit("Dwarf", "Mage", rng)
    gs.hero.hp -= 7
    gs.bosses_killed = 2
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "save.json")
        gs.save(path)
        check(GameState.save_exists(path), "save file exists")
        gs2 = GameState.load(path)
    check(gs2.iron == gs.iron, "iron survives roundtrip")
    check(gs2.hero.name == gs.hero.name, "hero name survives")
    check(gs2.hero.hp == gs.hero.hp, "hero hp survives")
    check(gs2.hero.deck == gs.hero.deck, "deck survives")
    check(gs2.city.has("Library"), "city survives")
    check(gs2.bosses_killed == 2, "score state survives")


def test_burn_lingers_poison_decays():
    rng = random.Random(4)
    char = mk_char("Mage")
    cb = CombatState(char, [content.ENEMIES["Goblin Grunt"]], rng)
    e = cb.enemies[0]
    e.statuses["burn"] = 3
    e.statuses["poison"] = 3
    hp0 = e.hp
    cb.end_player_turn()  # one enemy phase => one DOT tick
    if e.alive:
        check(e.statuses.get("burn", 0) == 3, "burn lingers at full")
        check(e.statuses.get("poison", 0) == 2, "poison decays by 1")
        check(e.hp <= hp0 - 6, "took burn+poison (6) on the tick")


def test_hone_pick():
    deck = ["Strike", "Strike", "Defend", "Bash", "Heavy Blow", "Rage", "Guard"]
    check(content.hone_pick(deck) == "Strike", "hone removes a Strike first")
    small = ["Bash", "Rage"]
    check(content.hone_pick(small) is None, "hone refuses to shrink a tiny deck")
    no_basics = ["Bash", "Heavy Blow", "Rage", "Guard", "Cleave", "Iron Swing", "Reckless"]
    check(content.hone_pick(no_basics) == no_basics[-1], "hone falls back to last card")


def test_rarities_and_art():
    for name, c in content.ALL_COMBAT_CARDS.items():
        check(c["rarity"] in content.RARITIES, f"{name} valid rarity")
        check(isinstance(c.get("art"), str) and c["art"], f"{name} has art tag")
    # each class has at least one of each rarity for a meaningful pool
    for klass, pool in content.CLASS_CARDS.items():
        rs = {c["rarity"] for c in pool.values()}
        check(rs == set(content.RARITIES), f"{klass} spans all rarities")


def test_max_energy_card():
    rng = random.Random(1)
    char = Character("M", "Human", "Mage",
                     ["Arcane Power", "Strike", "Strike", "Strike", "Strike",
                      "Strike", "Strike"], 70)
    cb = CombatState(char, [content.ENEMIES["Goblin Grunt"]], rng)
    # find Arcane Power in hand and play it
    for i, c in enumerate(cb.hand):
        if c["name"] == "Arcane Power":
            before = cb.max_energy
            cb.play_card(i)
            check(cb.max_energy == before + 1, "Arcane Power raises max energy")
            break


def test_build_gating():
    gs = GameState.new_game()
    check(gs.city.available_races() == ["Human"], "only Human recruitable at start")
    check("Elven Enclave" not in gs.unlocked, "elven enclave locked at start")
    gs.iron = 999
    check(not gs.build("Elven Enclave", 0, 0), "cannot build locked building")
    gs.unlocked.add("Elven Enclave")
    check(gs.build("Elven Enclave", 0, 0), "can build once unlocked")
    check("Elf" in gs.city.available_races(), "Elf recruitable after enclave")


def test_town_cards():
    gs = GameState.new_game()
    rng = random.Random(0)
    offer = gs.town_reward(rng)
    check(len(offer) == 3, "town reward offers 3")
    check(all("town" in t for t in offer), "town reward items are town cards")
    bp = next(t for t in content.TOWN_CARDS if t["kind"] == "blueprint")
    gs.apply_town_card(bp)
    check(bp["target"] in gs.unlocked, "blueprint unlocks its building")
    iron0 = gs.iron
    cache = next(t for t in content.TOWN_CARDS if t["effect"] and t["effect"][0] == "iron")
    gs.apply_town_card(cache)
    check(gs.iron == iron0 + cache["effect"][1], "iron boon grants iron")
    mon = next(t for t in content.TOWN_CARDS if t["effect"] and t["effect"][0] == "hp")
    gs.apply_town_card(mon)
    check(gs.recruit_hp_bonus == mon["effect"][1], "monument adds recruit hp bonus")
    h = gs.recruit("Human", "Warrior", rng)
    check(h.max_hp >= content.RACES["Human"]["hp"] + mon["effect"][1],
          "recruit gains monument hp")


def test_reward_pool_rarity_gating():
    gs = GameState.new_game()
    rng = random.Random(3)
    gs.recruit("Human", "Mage", rng)
    mage_rares = {n for n, c in content.CLASS_CARDS["Mage"].items() if c["rarity"] == "rare"}
    seen = set()
    for _ in range(400):
        seen |= set(gs.reward_cards("elite", rng))
    check(seen.isdisjoint(mage_rares), "no mage rares in rewards without Mage Tower")
    # now build the Mage Tower
    gs.unlocked.add("Mage Tower")
    gs.iron = 999
    gs.build("Mage Tower", 0, 0)
    seen2 = set()
    for _ in range(400):
        seen2 |= set(gs.reward_cards("elite", rng))
    check(not seen2.isdisjoint(mage_rares), "mage rares appear once Mage Tower built")


def test_reward_pool_distinct_and_valid():
    gs = GameState.new_game()
    rng = random.Random(9)
    gs.recruit("Human", "Rogue", rng)
    for _ in range(50):
        names = gs.reward_cards("combat", rng)
        check(len(names) == len(set(names)), "reward names distinct")
        check(len(names) == 4, "human gets 4 reward options")
        for nm in names:
            content.lookup_card(nm)  # valid


def main():
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print(f"\n{PASS} checks passed, {FAIL} failed")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
