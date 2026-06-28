"""Render every actor sprite once to confirm none raise / look broken."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pyxel  # noqa
import assets  # noqa
import sprites  # noqa

f = [0]


def update():
    f[0] += 1
    if f[0] >= 3:
        pyxel.screenshot("/tmp/shots/gallery", scale=2)
        pyxel.quit()


def draw():
    pyxel.cls(1)
    pyxel.text(8, 4, "HEROES", 7)
    for i, k in enumerate(["Warrior", "Mage", "Rogue"]):
        sprites.draw_hero(k, 20 + i * 60, 20, scale=2)
        pyxel.text(20 + i * 60, 60, k, 6)
    pyxel.text(8, 80, "ENEMIES", 7)
    sprites.draw_enemy("goblin", 20, 100)
    sprites.draw_enemy("archer", 60, 100)
    sprites.draw_enemy("brute", 110, 96, big=True)
    sprites.draw_enemy("warlord", 170, 96, big=True)
    pyxel.text(20, 150, "goblin archer  brute   warlord", 6)
    pyxel.text(8, 170, "WALKERS", 7)
    for i, k in enumerate(["Warrior", "Mage", "Rogue"]):
        sprites.draw_walker(k, 70 + i * 16, 182)


pyxel.init(256, 208)
assets.setup()
pyxel.run(update, draw)
