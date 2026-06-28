"""Top-level game state: city + hero + score + save/load."""
import json
import os
from . import content
from .city import City, recruit_deck
from .model import Character

NAMES = {
    "Elf":   ["Aelar", "Faen", "Thalas", "Cirdan", "Nuala", "Sylvar", "Elowen", "Maeglin"],
    "Dwarf": ["Borin", "Durga", "Thrain", "Brunni", "Kazak", "Dwalin", "Hilda", "Grimm"],
    "Human": ["Aldric", "Mara", "Cedric", "Rowan", "Bram", "Edda", "Garrick", "Lena"],
}

IRON_REWARDS = {"combat": 5, "elite": 12, "chest": 8, "boss": 25, "rest": 0}


def default_save_path():
    base = os.path.expanduser("~/Library/Application Support")
    return os.path.join(base, content.WORKING_TITLE, "save.json")


class GameState:
    def __init__(self):
        self.iron = content.START_IRON
        self.city = City()
        self.hero = None              # Character or None
        self.bosses_killed = 0
        self.survivals = 0
        self.deepest_depth = 0
        self.tutorial_done = False
        # building types the player is allowed to construct (others need a blueprint)
        self.unlocked = {b for b, info in content.BUILDINGS.items() if not info["locked"]}
        self.recruit_hp_bonus = 0     # permanent city buff from boon cards

    # -- new game -----------------------------------------------------------
    @classmethod
    def new_game(cls):
        gs = cls()
        gs.city.place("Tavern", 3, 4)   # Tavern is the guided first building
        return gs

    # -- economy ------------------------------------------------------------
    def can_afford(self, amount):
        return self.iron >= amount

    def buildable_types(self):
        return [b for b in content.BUILDINGS if b in self.unlocked]

    def build(self, btype, gx, gy):
        info = content.BUILDINGS[btype]
        if btype not in self.unlocked:
            return False
        if not self.city.is_free(gx, gy) or not self.can_afford(info["cost"]):
            return False
        self.iron -= info["cost"]
        self.city.place(btype, gx, gy)
        return True

    def upgrade(self, b):
        info = content.BUILDINGS[b.btype]
        if b.tier >= 2 or not self.can_afford(info["upgrade_cost"]):
            return False
        self.iron -= info["upgrade_cost"]
        self.city.upgrade(b)
        return True

    def award_iron(self, kind):
        self.iron += IRON_REWARDS.get(kind, 0)

    # -- recruiting ---------------------------------------------------------
    def recruit(self, race, klass, rng):
        deck, max_hp = recruit_deck(race, klass, self.city, extra_hp=self.recruit_hp_bonus)
        tavern = self.city.get("Tavern")
        if tavern and tavern.tier >= 2:
            deck.append(rng.choice(list(content.CLASS_CARDS[klass].keys())))
        name = rng.choice(NAMES[race])
        self.hero = Character(name, race, klass, deck, max_hp)
        return self.hero

    # -- card rewards (rarity-weighted) ------------------------------------
    def reward_cards(self, room_type, rng):
        """Return a list of distinct combat-card names to offer as a reward."""
        h = self.hero
        n = 4 if h.race == "Human" else 3
        # candidate names: neutral commons + this class's cards (rares gated by
        # the class building) + the hero's race cards.
        names = list(content.COMMON_CARDS.keys())
        has_class_bld = self.city.has(content.CLASS_BUILDING[h.klass])
        for nm, c in content.CLASS_CARDS[h.klass].items():
            if c["rarity"] == "rare" and not has_class_bld:
                continue
            names.append(nm)
        names += list(content.RACE_CARDS[h.race])
        by_r = content.cards_by_rarity(names)

        weights = {"elite": (40, 40, 20), "combat": (65, 28, 7),
                   "chest": (55, 33, 12)}.get(room_type, (65, 28, 7))
        chosen = []
        guard = 0
        while len(chosen) < min(n, len(names)) and guard < 100:
            guard += 1
            r = rng.choices(content.RARITIES, weights=weights)[0]
            # fall back down the rarity ladder if that tier is empty
            for tier in (r, "uncommon", "common", "rare"):
                pool = [x for x in by_r[tier] if x not in chosen]
                if pool:
                    chosen.append(rng.choice(pool))
                    break
        return chosen

    # -- town rewards (blueprints + boons) ---------------------------------
    def town_reward(self, rng, count=3):
        locked_bp = [t for t in content.TOWN_CARDS
                     if t["kind"] == "blueprint" and t["target"] not in self.unlocked]
        boons = [t for t in content.TOWN_CARDS if t["kind"] == "boon"]
        offer = []
        bp = list(locked_bp)
        rng.shuffle(bp)
        offer += bp[:2]                      # favour up to 2 blueprints
        rest = [t for t in boons if t not in offer]
        rng.shuffle(rest)
        for t in rest:
            if len(offer) >= count:
                break
            offer.append(t)
        # if still short (all blueprints unlocked), pad with boons
        i = 0
        while len(offer) < count and boons:
            offer.append(boons[i % len(boons)])
            i += 1
        return offer[:count]

    def apply_town_card(self, tc):
        if tc["kind"] == "blueprint":
            self.unlocked.add(tc["target"])
        elif tc["kind"] == "boon":
            kind, amt = tc["effect"]
            if kind == "iron":
                self.iron += amt
            elif kind == "hp":
                self.recruit_hp_bonus += amt

    # -- dive lifecycle -----------------------------------------------------
    def on_hero_death(self):
        if self.hero:
            self.deepest_depth = max(self.deepest_depth, self.hero.depth)
        self.hero = None

    def on_dive_complete(self):
        """Boss slain. Veteran returns to the city, rests to full, dives deeper.

        Healing to full means each deeper dive is a fresh-HP gauntlet at that
        depth (the wall is whether your grown deck can survive a scaled dive),
        rather than slow cross-dive HP attrition."""
        self.bosses_killed += 1
        self.survivals += 1
        if self.hero:
            self.deepest_depth = max(self.deepest_depth, self.hero.depth)
            self.hero.depth += 1
            self.hero.hp = self.hero.max_hp

    def on_dive_retreat(self):
        """Left the dungeon alive without the boss. Veteran persists as-is."""
        if self.hero:
            self.survivals += 1

    # -- score --------------------------------------------------------------
    def score(self):
        depth = max(self.deepest_depth, self.hero.depth if self.hero else 0)
        city_tier = sum(b.tier for b in self.city.buildings.values())
        return depth * 10 + self.bosses_killed * 100 + city_tier * 25 + self.survivals * 15

    # -- persistence --------------------------------------------------------
    def to_dict(self):
        return {
            "iron": self.iron,
            "city": self.city.to_dict(),
            "hero": self.hero.to_dict() if self.hero else None,
            "bosses_killed": self.bosses_killed,
            "survivals": self.survivals,
            "deepest_depth": self.deepest_depth,
            "tutorial_done": self.tutorial_done,
            "unlocked": sorted(self.unlocked),
            "recruit_hp_bonus": self.recruit_hp_bonus,
        }

    @classmethod
    def from_dict(cls, d):
        gs = cls()
        gs.iron = d["iron"]
        gs.city = City.from_dict(d["city"])
        gs.hero = Character.from_dict(d["hero"]) if d["hero"] else None
        gs.bosses_killed = d["bosses_killed"]
        gs.survivals = d["survivals"]
        gs.deepest_depth = d["deepest_depth"]
        gs.tutorial_done = d.get("tutorial_done", False)
        gs.unlocked = set(d.get("unlocked", [])) | {
            b for b, info in content.BUILDINGS.items() if not info["locked"]}
        gs.recruit_hp_bonus = d.get("recruit_hp_bonus", 0)
        return gs

    def save(self, path=None):
        path = path or default_save_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path=None):
        path = path or default_save_path()
        with open(path) as f:
            return cls.from_dict(json.load(f))

    @staticmethod
    def save_exists(path=None):
        return os.path.exists(path or default_save_path())
