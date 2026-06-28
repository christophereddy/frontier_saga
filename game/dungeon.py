"""Goblin Caves dungeon: 3x3 room grid + corridors, tile-based movement."""
from . import content

WALL, FLOOR = 0, 1
RW, RH, GAP, MARGIN = 7, 5, 3, 1
GRID = 3


def _room_origin(r, c):
    return MARGIN + c * (RW + GAP), MARGIN + r * (RH + GAP)


class Room:
    def __init__(self, r, c, rtype):
        self.r, self.c = r, c
        self.rtype = rtype            # start/combat/elite/chest/rest/boss
        self.cleared = (rtype == "start")
        self.enemies = []             # list of enemy-def names
        x0, y0 = _room_origin(r, c)
        self.x0, self.y0 = x0, y0
        self.cx, self.cy = x0 + RW // 2, y0 + RH // 2


class Dungeon:
    def __init__(self):
        self.w = MARGIN * 2 + GRID * RW + (GRID - 1) * GAP
        self.h = MARGIN * 2 + GRID * RH + (GRID - 1) * GAP
        self.tiles = [[WALL] * self.w for _ in range(self.h)]
        self.rooms = {}               # (r,c) -> Room
        self.px = self.py = 0
        self.depth = 1

    # -- generation ---------------------------------------------------------
    @classmethod
    def generate(cls, rng, depth=1):
        d = cls()
        d.depth = depth
        types = cls._assign_types(rng)
        for (r, c), t in types.items():
            room = Room(r, c, t)
            d.rooms[(r, c)] = room
            d._carve_room(room)
            room.enemies = cls._spawn(t, rng)
        d._carve_corridors()
        start = next(rm for rm in d.rooms.values() if rm.rtype == "start")
        d.px, d.py = start.cx, start.cy
        return d

    @staticmethod
    def _assign_types(rng):
        coords = [(r, c) for r in range(GRID) for c in range(GRID)]
        types = {(2, 0): "start", (0, 2): "boss"}
        middle = [xy for xy in coords if xy not in types]
        rng.shuffle(middle)
        specials = ["elite", "rest", "chest"]
        for i, sp in enumerate(specials):
            types[middle[i]] = sp
        for xy in middle[len(specials):]:
            types[xy] = "combat"
        return types

    @staticmethod
    def _spawn(rtype, rng):
        if rtype == "combat":
            return list(rng.choice(content.COMBAT_GROUPS))
        if rtype == "elite":
            return ["Goblin Brute"]
        if rtype == "boss":
            return ["Goblin Warlord"]
        return []

    def _carve_room(self, room):
        for y in range(room.y0, room.y0 + RH):
            for x in range(room.x0, room.x0 + RW):
                self.tiles[y][x] = FLOOR

    def _carve_h(self, y, x1, x2):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.tiles[y][x] = FLOOR

    def _carve_v(self, x, y1, y2):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.tiles[y][x] = FLOOR

    def _carve_corridors(self):
        # horizontal links within each row
        for r in range(GRID):
            for c in range(GRID - 1):
                a, b = self.rooms[(r, c)], self.rooms[(r, c + 1)]
                self._carve_h(a.cy, a.x0 + RW - 1, b.x0)
        # vertical links down the middle column
        for r in range(GRID - 1):
            a, b = self.rooms[(r, 1)], self.rooms[(r + 1, 1)]
            self._carve_v(a.cx, a.y0 + RH - 1, b.y0)

    # -- movement -----------------------------------------------------------
    def is_floor(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h and self.tiles[y][x] == FLOOR

    def room_at_center(self, x, y):
        for room in self.rooms.values():
            if room.cx == x and room.cy == y:
                return room
        return None

    def try_move(self, dx, dy):
        """Move one tile if possible. Return the Room if we stepped onto an
        uncleared room centre (caller triggers its event), else None."""
        nx, ny = self.px + dx, self.py + dy
        if not self.is_floor(nx, ny):
            return None
        self.px, self.py = nx, ny
        room = self.room_at_center(nx, ny)
        if room and not room.cleared:
            return room
        return None

    @property
    def cleared_count(self):
        return sum(1 for rm in self.rooms.values()
                   if rm.cleared and rm.rtype not in ("start",))

    @property
    def boss(self):
        return next(rm for rm in self.rooms.values() if rm.rtype == "boss")
