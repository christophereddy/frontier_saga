"""Headless balance simulator.

Plays many full dives with a reasonable combat AI + card-draft policy and
reports win-rates, veteran depth, HP remaining and iron economy. No pyxel.
Run: python3 verify/balance.py
"""
import os
import sys
import random
from statistics import mean

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import content
from game.model import CombatState, damage_after_mods
from game.gamestate import GameState, IRON_REWARDS
from game.city import recruit_deck
from game.model import Character

# A full dive's combat sequence (rest heals between elite and boss).
DIVE = [("combat", "combat"), ("combat", "combat"), ("combat", "combat"),
        ("elite", "elite"), ("rest", None), ("boss", "boss")]

COMBAT_GROUPS = content.COMBAT_GROUPS


# --------------------------------------------------------------------------
# Combat AI: each turn, remove attackers with lethal damage, cover incoming
# with block, dig with card-draw, spend leftover energy on damage.
# --------------------------------------------------------------------------
def predicted_incoming(cb):
    total = 0
    for e in cb.living_enemies:
        mv = e.intent
        if mv.get("dmg"):
            total += damage_after_mods(mv["dmg"], e.statuses, cb.statuses) * mv.get("hits", 1)
    return total


def card_damage(cb, c, e):
    return damage_after_mods(c.get("dmg", 0), cb.statuses, e.statuses) * c.get("hits", 1)


def best_target(cb, c):
    living = cb.living_enemies
    if not living:
        return None
    # prefer an enemy we can kill, else the biggest attacker
    killable = [e for e in living if card_damage(cb, c, e) >= e.hp + e.block]
    pool = killable or living
    pool.sort(key=lambda e: (e.intent.get("dmg", 0) * e.intent.get("hits", 1)), reverse=True)
    return cb.enemies.index(pool[0])


def choose_action(cb):
    need_block = max(0, predicted_incoming(cb) - cb.block)
    best_idx, best_tgt, best_val = None, None, 0.0
    for i, c in enumerate(cb.hand):
        if not cb.can_play(i):
            continue
        val = 0.0
        tgt = None
        if c.get("draw") or c.get("energy") or c.get("max_energy"):
            val = 30 + c.get("max_energy", 0) * 25 + c.get("energy", 0) * 4
        if c.get("block"):
            val = max(val, c["block"] * (3.0 if need_block > 0 else 0.4))
        if c.get("self_status", {}).get("strength"):
            val = max(val, 6 + c["self_status"]["strength"] * 6)
        if c.get("dmg"):
            tgt = best_target(cb, c)
            if tgt is not None:
                e = cb.enemies[tgt]
                dmg = card_damage(cb, c, e)
                if c.get("aoe"):
                    dmg = sum(card_damage(cb, c, en) for en in cb.living_enemies)
                v = dmg * 1.4
                if card_damage(cb, c, e) >= e.hp + e.block:
                    v += 25  # kills an attacker -> removes its incoming
                val = max(val, v)
        if c.get("enemy_status"):
            st = c["enemy_status"]
            tgt = tgt if tgt is not None else best_target(cb, c)
            val = max(val, st.get("poison", 0) * 1.2 + st.get("burn", 0) * 2.5
                     + st.get("vulnerable", 0) * 4 + st.get("weak", 0) * 3)
        # slight preference for spending less energy when values tie
        val -= c["cost"] * 0.1
        if val > best_val:
            best_idx, best_tgt, best_val = i, tgt, val
    return best_idx, best_tgt


def play_combat(char, enemy_defs, rng, depth):
    cb = CombatState(char, enemy_defs, rng, depth)
    safety = 0
    while not cb.over and safety < 200:
        safety += 1
        idx, tgt = choose_action(cb)
        if idx is None:
            cb.end_player_turn()
        else:
            cb.play_card(idx, tgt)
    return cb.victory


# --------------------------------------------------------------------------
# Draft policy: score offered cards, keep the best.
# --------------------------------------------------------------------------
def draft_score(c):
    s = c.get("dmg", 0) * c.get("hits", 1) * 1.3
    s += c.get("block", 0) * 0.7
    s += (c.get("draw", 0) + c.get("energy", 0)) * 4
    s += c.get("max_energy", 0) * 18
    es = c.get("enemy_status", {})
    s += (es.get("poison", 0) * 1.2 + es.get("burn", 0) * 2.5
          + es.get("vulnerable", 0) * 3 + es.get("weak", 0) * 2)
    ss = c.get("self_status", {})
    s += ss.get("strength", 0) * 7
    s -= c["cost"] * 1.5
    return s


def run_dive(gs, depth, rng):
    """Play a full dive at `depth`. Returns (won, hp_left, iron_gained)."""
    h = gs.hero
    iron = 0
    for room_kind, enc in DIVE:
        if room_kind == "rest":
            # hone the deck when healthy, otherwise heal
            rem = content.hone_pick(h.deck)
            if h.hp > h.max_hp * 0.6 and rem:
                h.deck.remove(rem)
            else:
                h.hp = min(h.max_hp, h.hp + int(h.max_hp * 0.3))
            continue
        if enc == "elite":
            defs = [content.ENEMIES["Goblin Brute"]]
        elif enc == "boss":
            defs = [content.ENEMIES["Goblin Warlord"]]
        else:
            defs = [content.ENEMIES[n] for n in rng.choice(COMBAT_GROUPS)]
        won = play_combat(h, defs, rng, depth)
        iron += IRON_REWARDS.get(room_kind, 5)
        if not won:
            return False, 0, iron
        if room_kind != "boss":
            opts = gs.reward_cards(room_kind, rng)
            if opts:
                best = max(opts, key=lambda n: draft_score(content.lookup_card(n)))
                h.deck.append(best)
    return True, h.hp, iron


def fresh_hero(gs, race, klass, rng):
    deck, hp = recruit_deck(race, klass, gs.city, extra_hp=gs.recruit_hp_bonus)
    gs.hero = Character(rng.choice(["A", "B", "C"]), race, klass, deck, hp)
    return gs.hero


def make_city(developed):
    gs = GameState.new_game()
    if developed:
        gs.iron = 999
        for bt, (gx, gy) in [("Library", (0, 0)), ("Smithy", (1, 0)),
                             ("War College", (2, 0)), ("Mage Tower", (3, 0)),
                             ("Thieves' Guild", (4, 0)), ("Elven Enclave", (5, 0)),
                             ("Dwarven Hall", (6, 0))]:
            gs.unlocked.add(bt)
            gs.build(bt, gx, gy)
    return gs


def sim_first_dive(race, klass, developed, n=400):
    wins, hps = 0, []
    for s in range(n):
        rng = random.Random(s * 31 + hash((race, klass)) % 1000)
        gs = make_city(developed)
        fresh_hero(gs, race, klass, rng)
        won, hp, _ = run_dive(gs, 1, rng)
        if won:
            wins += 1
            hps.append(hp)
    return wins / n, (mean(hps) if hps else 0)


def sim_veteran_depth(race, klass, developed, n=300):
    depths = []
    for s in range(n):
        rng = random.Random(s * 17 + 7)
        gs = make_city(developed)
        fresh_hero(gs, race, klass, rng)
        depth = 1
        while True:
            won, hp, _ = run_dive(gs, depth, rng)
            if not won:
                break
            gs.on_dive_complete()      # heal + depth+1 on the hero
            depth += 1
            if depth > 25:
                break
        depths.append(depth - 1)       # cleared boss count = depth reached - 1... record max boss depth
    return mean(depths), max(depths)


def main():
    races = ["Elf", "Dwarf", "Human"]
    classes = ["Warrior", "Mage", "Rogue"]
    print("=== FIRST-DIVE BOSS WIN-RATE (fresh recruit) ===")
    for dev in (False, True):
        print(f"\n  city = {'developed' if dev else 'bare'}")
        print("  race   class    win%   avgHPleft")
        allw = []
        for r in races:
            for k in classes:
                wr, hp = sim_first_dive(r, k, dev, n=300)
                allw.append(wr)
                print(f"  {r:6} {k:8} {wr*100:5.1f}%   {hp:5.1f}")
        print(f"  -> spread {min(allw)*100:.0f}-{max(allw)*100:.0f}%  mean {mean(allw)*100:.0f}%")

    print("\n=== VETERAN DEPTH (developed city, keep diving until death) ===")
    print("  race   class   avgDepth  maxDepth")
    for r in races:
        for k in classes:
            avg, mx = sim_veteran_depth(r, k, True, n=200)
            print(f"  {r:6} {k:8} {avg:6.2f}    {mx}")

    print("\n=== IRON / full clear ===")
    gs = make_city(False)
    rng = random.Random(1)
    fresh_hero(gs, "Human", "Warrior", rng)
    _, _, iron = run_dive(gs, 1, rng)
    print(f"  full-clear iron ~= {iron}  (buildings cost 25-40, upgrades 50-60)")


if __name__ == "__main__":
    main()
