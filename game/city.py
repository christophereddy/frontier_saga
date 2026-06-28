"""City: 8x8 placement grid, buildings, and recruit-deck assembly."""
from . import content

GRID_W = GRID_H = 8


class Building:
    def __init__(self, btype, gx, gy, tier=1):
        self.btype = btype
        self.gx, self.gy = gx, gy
        self.tier = tier

    def to_dict(self):
        return {"btype": self.btype, "gx": self.gx, "gy": self.gy, "tier": self.tier}

    @classmethod
    def from_dict(cls, d):
        return cls(d["btype"], d["gx"], d["gy"], d.get("tier", 1))


class City:
    def __init__(self):
        self.buildings = {}           # (gx,gy) -> Building

    # -- queries ------------------------------------------------------------
    def at(self, gx, gy):
        return self.buildings.get((gx, gy))

    def has(self, btype):
        return any(b.btype == btype for b in self.buildings.values())

    def available_races(self):
        """Races recruitable given which recruit buildings are built."""
        races = []
        for race, btype in content.RACE_BUILDING.items():
            if self.has(btype):
                races.append(race)
        return races

    def get(self, btype):
        for b in self.buildings.values():
            if b.btype == btype:
                return b
        return None

    def in_bounds(self, gx, gy):
        return 0 <= gx < GRID_W and 0 <= gy < GRID_H

    def is_free(self, gx, gy):
        return self.in_bounds(gx, gy) and (gx, gy) not in self.buildings

    # -- mutations ----------------------------------------------------------
    def place(self, btype, gx, gy):
        self.buildings[(gx, gy)] = Building(btype, gx, gy)

    def move(self, b, gx, gy):
        del self.buildings[(b.gx, b.gy)]
        b.gx, b.gy = gx, gy
        self.buildings[(gx, gy)] = b

    def upgrade(self, b):
        b.tier += 1

    # -- serialisation ------------------------------------------------------
    def to_dict(self):
        return [b.to_dict() for b in self.buildings.values()]

    @classmethod
    def from_dict(cls, lst):
        c = cls()
        for d in lst:
            b = Building.from_dict(d)
            c.buildings[(b.gx, b.gy)] = b
        return c


def recruit_deck(race, klass, city, extra_hp=0):
    """Assemble (deck_card_names, max_hp) for a new recruit given the city."""
    deck = list(content.STARTER_DECKS[klass])
    deck += list(content.RACE_CARDS[race])          # race signature cards
    max_hp = content.RACES[race]["hp"] + extra_hp

    lib = city.get("Library")
    if lib:
        info = content.BUILDINGS["Library"]
        deck += list(info["grants"])
        if lib.tier >= 2:
            deck += list(info["grants_tier2"])

    smith = city.get("Smithy")
    if smith:
        info = content.BUILDINGS["Smithy"]
        max_hp += info["hp_bonus"]
        if smith.tier >= 2:
            max_hp += info["hp_bonus_tier2"]

    # tier-2 race hall: an extra copy of a race card
    race_hall = city.get(content.RACE_BUILDING[race])
    if race_hall and race_hall.tier >= 2:
        deck.append(content.RACE_CARDS[race][0])

    return deck, max_hp
