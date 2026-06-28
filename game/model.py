"""Combat + character models. Pure logic, deterministic given an RNG."""
import math
from . import content

HAND_SIZE = 5
MAX_ENERGY = 3
DOT_STATUSES = ("poison", "burn")
TEMP_STATUSES = ("weak", "vulnerable")  # decrement at end of owner's turn


class Character:
    def __init__(self, name, race, klass, deck, max_hp):
        self.name = name
        self.race = race
        self.klass = klass
        self.deck = list(deck)            # list of card names (persistent)
        self.max_hp = max_hp
        self.hp = max_hp
        self.depth = 1                    # deepest depth this veteran has reached

    def to_dict(self):
        return {"name": self.name, "race": self.race, "klass": self.klass,
                "deck": self.deck, "max_hp": self.max_hp, "hp": self.hp,
                "depth": self.depth}

    @classmethod
    def from_dict(cls, d):
        c = cls(d["name"], d["race"], d["klass"], d["deck"], d["max_hp"])
        c.hp = d["hp"]
        c.depth = d.get("depth", 1)
        return c


class EnemyInst:
    def __init__(self, edef):
        self.name = edef["name"]
        self.max_hp = edef["hp"]
        self.hp = edef["hp"]
        self.moves = edef["moves"]
        self.sprite = edef["sprite"]
        self.elite = edef["elite"]
        self.boss = edef["boss"]
        self.block = 0
        self.statuses = {}
        self.intent_idx = 0

    @property
    def alive(self):
        return self.hp > 0

    @property
    def intent(self):
        return self.moves[self.intent_idx % len(self.moves)]


def _scaled(edef, depth):
    """Depth-scaled copy of an enemy. HP grows faster than damage so deeper
    fights get longer (more attrition) without becoming instantly lethal."""
    hp_mult = 1.20 ** (depth - 1)
    dmg_mult = 1.13 ** (depth - 1)
    e = dict(edef)
    e["hp"] = max(1, int(round(edef["hp"] * hp_mult)))
    moves = []
    for m in edef["moves"]:
        m2 = dict(m)
        if "dmg" in m2:
            m2["dmg"] = max(1, int(round(m2["dmg"] * dmg_mult)))
        moves.append(m2)
    e["moves"] = moves
    return e


def damage_after_mods(base, attacker_statuses, defender_statuses):
    dmg = base + attacker_statuses.get("strength", 0)
    if attacker_statuses.get("weak", 0) > 0:
        dmg = math.floor(dmg * 0.75)
    if defender_statuses.get("vulnerable", 0) > 0:
        dmg = math.floor(dmg * 1.5)
    return max(0, dmg)


class CombatState:
    """One combat encounter. Player is the Character; enemies are EnemyInsts."""

    def __init__(self, char, enemy_defs, rng, depth=1):
        self.char = char
        self.rng = rng
        self.depth = depth
        self.enemies = [EnemyInst(_scaled(e, depth)) for e in enemy_defs]
        self.block = 0
        self.statuses = {}                # player statuses
        self.energy = MAX_ENERGY
        self.max_energy = MAX_ENERGY
        self.draw_pile = [content.lookup_card(n) for n in char.deck]
        self.rng.shuffle(self.draw_pile)
        self.hand = []
        self.discard = []
        self.turn = 0
        self.log = []
        self.over = False
        self.victory = False
        self.start_player_turn(first=True)

    # -- helpers ------------------------------------------------------------
    def _say(self, msg):
        self.log.append(msg)
        if len(self.log) > 40:
            self.log = self.log[-40:]

    @property
    def living_enemies(self):
        return [e for e in self.enemies if e.alive]

    def first_target(self):
        le = self.living_enemies
        return self.enemies.index(le[0]) if le else None

    # -- deck ---------------------------------------------------------------
    def _draw(self, n):
        for _ in range(n):
            if not self.draw_pile:
                if not self.discard:
                    return
                self.draw_pile = self.discard
                self.discard = []
                self.rng.shuffle(self.draw_pile)
            self.hand.append(self.draw_pile.pop())

    # -- turn flow ----------------------------------------------------------
    def start_player_turn(self, first=False):
        self.turn += 1
        self.block = 0
        if first and content.RACES[self.char.race]["passive"] == "stoneblood":
            self.block += 4
        self._tick_dot(self, is_player=True)
        if self.over:
            return
        self.energy = self.max_energy
        draw = HAND_SIZE
        if content.RACES[self.char.race]["passive"] == "fleet":
            draw += 1                      # Elf: +1 card every turn
        self._draw(draw)

    def end_player_turn(self):
        if self.over:
            return
        self._decrement_temp(self.statuses)
        self.discard.extend(self.hand)
        self.hand = []
        self._enemy_phase()
        if not self.over:
            self.start_player_turn()

    def _enemy_phase(self):
        for e in self.enemies:
            if not e.alive:
                continue
            e.block = 0
            self._tick_dot(e, is_player=False, owner=e)
            if not e.alive:
                continue
            self._resolve_enemy_move(e)
            if self.over:
                return
            self._decrement_temp(e.statuses)
            e.intent_idx += 1
        self._check_player_dead()

    def _resolve_enemy_move(self, e):
        mv = e.intent
        if mv.get("block"):
            e.block += mv["block"]
        if mv.get("status_self"):
            for k, v in mv["status_self"].items():
                e.statuses[k] = e.statuses.get(k, 0) + v
        if mv.get("status"):
            for k, v in mv["status"].items():
                self.statuses[k] = self.statuses.get(k, 0) + v
        if mv.get("dmg"):
            hits = mv.get("hits", 1)
            for _ in range(hits):
                dmg = damage_after_mods(mv["dmg"], e.statuses, self.statuses)
                self._damage_player(dmg)
                if self.over:
                    return

    # -- damage / status ----------------------------------------------------
    def _damage_player(self, dmg):
        absorbed = min(self.block, dmg)
        self.block -= absorbed
        self.char.hp -= (dmg - absorbed)
        if self.char.hp <= 0:
            self.char.hp = 0
            self._lose()

    def _damage_enemy(self, e, dmg):
        absorbed = min(e.block, dmg)
        e.block -= absorbed
        e.hp -= (dmg - absorbed)
        if e.hp <= 0:
            e.hp = 0

    def _tick_dot(self, target, is_player, owner=None):
        st = self.statuses if is_player else owner.statuses
        total = st.get("poison", 0) + st.get("burn", 0)
        if total > 0:
            if is_player:
                self._damage_player_dot(total)
            else:
                self._damage_enemy(owner, total)
            # Poison decays by 1 each tick; Burn lingers at full (Mage engine).
            if st.get("poison", 0) > 0:
                st["poison"] -= 1
        self._prune(st)

    def _damage_player_dot(self, dmg):
        # DOT ignores block.
        self.char.hp -= dmg
        if self.char.hp <= 0:
            self.char.hp = 0
            self._lose()

    @staticmethod
    def _decrement_temp(st):
        for k in TEMP_STATUSES:
            if st.get(k, 0) > 0:
                st[k] -= 1

    @staticmethod
    def _prune(st):
        for k in list(st.keys()):
            if st[k] <= 0 and k != "strength":
                del st[k]

    # -- playing cards ------------------------------------------------------
    def can_play(self, hand_idx):
        if hand_idx < 0 or hand_idx >= len(self.hand):
            return False
        return self.hand[hand_idx]["cost"] <= self.energy

    def play_card(self, hand_idx, target_idx=None):
        if self.over or not self.can_play(hand_idx):
            return False
        c = self.hand[hand_idx]
        self.energy -= c["cost"]
        if target_idx is None or not self.enemies[target_idx].alive:
            target_idx = self.first_target()

        if c.get("draw"):
            self._draw(c["draw"])
        if c.get("max_energy"):
            self.max_energy += c["max_energy"]
            self.energy += c["max_energy"]
        if c.get("energy"):
            self.energy += c["energy"]
        if c.get("block"):
            self.block += c["block"]
        if c.get("self_status"):
            for k, v in c["self_status"].items():
                self.statuses[k] = self.statuses.get(k, 0) + v

        targets = self.living_enemies if c.get("aoe") else (
            [self.enemies[target_idx]] if target_idx is not None else [])
        if c.get("dmg"):
            for _ in range(c.get("hits", 1)):
                for e in list(targets):
                    if e.alive:
                        dmg = damage_after_mods(c["dmg"], self.statuses, e.statuses)
                        self._damage_enemy(e, dmg)
        if c.get("enemy_status"):
            for e in targets:
                if e.alive:
                    for k, v in c["enemy_status"].items():
                        e.statuses[k] = e.statuses.get(k, 0) + v

        # card may have been drawn into hand index shifts; remove by identity
        self.discard.append(c)
        self.hand.pop(hand_idx)
        self._check_victory()
        return True

    # -- end states ---------------------------------------------------------
    def _check_victory(self):
        if not self.living_enemies and not self.over:
            self.over = True
            self.victory = True

    def _check_player_dead(self):
        if self.char.hp <= 0 and not self.over:
            self.char.hp = 0
            self._lose()

    def _lose(self):
        self.over = True
        self.victory = False
