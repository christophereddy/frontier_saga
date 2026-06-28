"""Scripted playthrough that screenshots each scene for visual verification.

Drives the real App with synthetic actions (no keyboard), navigates the
dungeon with BFS, auto-plays combat, and captures a PNG each time the scene
changes. Logs to /tmp/shots/_log.txt (pyxel.quit hard-exits, so stdout is
unreliable). Run: FS_FPS=120 python3 verify/smoke.py
"""
import os
import sys
import random
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pyxel  # noqa: E402
import main   # noqa: E402
from game.gamestate import default_save_path  # noqa: E402

SHOT_DIR = "/tmp/shots"
os.makedirs(SHOT_DIR, exist_ok=True)
for f in os.listdir(SHOT_DIR):
    os.remove(os.path.join(SHOT_DIR, f))
LOG = open(os.path.join(SHOT_DIR, "_log.txt"), "w")

if os.path.exists(default_save_path()):
    os.remove(default_save_path())


def A(*acts):
    return set(acts)


# Deterministic opening: title -> new game -> build Library -> build Smithy
# -> recruit Dwarf Warrior -> dive.
SCRIPT = [
    A("confirm"),                              # title -> city (new game)
    A("b"), A(), A("down"), A("confirm"),      # open build menu, build Library
    A("r"), A(), A("right"), A("right"), A("confirm"),  # recruit Human Warrior (Elf/Dwarf gated)
    A("d"),                                    # dive
]


def log(msg):
    LOG.write(msg + "\n")
    LOG.flush()


class Driver:
    def __init__(self):
        self.app = main.App()
        self.app.rng = random.Random(7)
        self.app.scripted = True
        self.si = 0
        self.frames = 0
        self.max_frames = 6000
        self.last_scene = None
        self.last_submenu = None
        self.shot_n = 0
        self.taken = set()
        self.combat_count = 0
        self.saw_result = False
        self.done_frames = 0
        self.post = None        # queued actions after the dive
        self.post_i = 0

    # -- pathfinding --------------------------------------------------------
    def bfs_step(self, target):
        d = self.app.dungeon
        start = (d.px, d.py)
        if start == target:
            return None
        q = deque([start])
        prev = {start: None}
        while q:
            x, y = q.popleft()
            if (x, y) == target:
                break
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if d.is_floor(nx, ny) and (nx, ny) not in prev:
                    prev[(nx, ny)] = (x, y)
                    q.append((nx, ny))
        if target not in prev:
            return None
        node = target
        while prev[node] != start:
            node = prev[node]
            if node is None:
                return None
        dx, dy = node[0] - start[0], node[1] - start[1]
        return {(1, 0): "right", (-1, 0): "left", (0, 1): "down", (0, -1): "up"}[(dx, dy)]

    def pick_target(self):
        d = self.app.dungeon
        uncleared = [r for r in d.rooms.values()
                     if not r.cleared and r.rtype != "boss"]
        if uncleared:
            uncleared.sort(key=lambda r: abs(r.cx - d.px) + abs(r.cy - d.py))
            return (uncleared[0].cx, uncleared[0].cy)
        return (d.boss.cx, d.boss.cy)

    # -- per-scene auto input ----------------------------------------------
    def auto_actions(self):
        sc = self.app.scene
        if sc == "dungeon":
            tgt = self.pick_target()
            step = self.bfs_step(tgt)
            return A(step) if step else A("cancel")
        if sc == "combat":
            cb = self.app.combat
            if cb.over:
                return A("confirm")
            for i in range(len(cb.hand)):
                if cb.can_play(i):
                    self.app.sel = i
                    return A("confirm")
            return A("e")
        if sc in ("reward", "rest", "result"):
            return A("confirm")
        if sc == "city":
            if self.saw_result:
                # after the dive: open the build menu (to show a freshly
                # unlocked building), then exit to title.
                if self.post is None:
                    self.post = ["b", "wait", "cancel", "cancel"]
                    self.post_i = 0
                if self.post_i < len(self.post):
                    act = self.post[self.post_i]
                    self.post_i += 1
                    return set() if act == "wait" else A(act)
                return A("cancel")
            return A("d")
        return set()

    # -- frame --------------------------------------------------------------
    def update(self):
        self.frames += 1
        if self.frames > self.max_frames:
            log("TIMEOUT")
            self._finish()
            return
        if self.si < len(SCRIPT):
            acts = SCRIPT[self.si]
            self.si += 1
        else:
            acts = self.auto_actions()
        self.app.script = [(acts, None)]
        self.app._si = 0
        try:
            self.app.update()
        except Exception as e:
            import traceback
            log("EXCEPTION: " + repr(e))
            log(traceback.format_exc())
            self._finish()
            return

        if self.app.scene == "combat" and self.last_scene != "combat":
            self.combat_count += 1
        if self.app.scene == "result":
            self.saw_result = True

    def draw(self):
        try:
            self.app.draw()
        except Exception as e:
            import traceback
            log("DRAW EXCEPTION: " + repr(e))
            log(traceback.format_exc())
            self._finish()
            return
        sc = self.app.scene
        if sc != self.last_scene:
            log(f"frame {self.frames}: scene -> {sc}")
            tag = sc
            if sc == "combat":
                tag = f"combat{self.combat_count}"
            elif sc == "reward":
                tag = f"reward_{self.app.reward_kind}"
            self._snap(tag)
            self.last_scene = sc
        # build submenu (a sub-state of the city scene)
        sub = self.app.submenu if sc == "city" else None
        if sub != self.last_submenu:
            if sub == "build":
                self._snap("build_menu" if "build_menu" not in self.taken else "build_menu2")
            self.last_submenu = sub
        # end: returned to title after a completed dive
        if self.saw_result and sc == "title":
            self.done_frames += 1
            if self.done_frames > 2:
                self._finish()

    def _snap(self, tag):
        if tag in self.taken:
            return
        self.shot_n += 1
        pyxel.screenshot(os.path.join(SHOT_DIR, f"{self.shot_n:02d}_{tag}"), scale=2)
        self.taken.add(tag)

    def _finish(self):
        log("FINAL_SCENE: " + str(self.app.scene))
        log("COMBATS: " + str(self.combat_count))
        log("BOSSES: " + str(self.app.gs.bosses_killed if self.app.gs else 0))
        log("HERO: " + (self.app.gs.hero.name if self.app.gs and self.app.gs.hero else "none"))
        log("SHOTS: " + ", ".join(sorted(self.taken)))
        log("DONE")
        LOG.flush()
        pyxel.quit()


if __name__ == "__main__":
    drv = Driver()
    pyxel.run(drv.update, drv.draw)
