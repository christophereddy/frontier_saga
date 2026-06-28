"""Palette + chiptune SFX setup. Call setup() once after pyxel.init()."""
import pyxel
from game.content import PALETTE

# sound slot ids
SFX_MOVE, SFX_SELECT, SFX_CARD, SFX_HIT, SFX_WIN, SFX_LOSE, SFX_HEAL, SFX_BUILD = range(8)


def setup():
    for i, rgb in enumerate(PALETTE):
        pyxel.colors[i] = rgb

    pyxel.sounds[SFX_MOVE].set("c2", "n", "3", "f", 18)
    pyxel.sounds[SFX_SELECT].set("e3", "p", "4", "n", 16)
    pyxel.sounds[SFX_CARD].set("g3e3", "s", "5", "f", 14)
    pyxel.sounds[SFX_HIT].set("f2c2", "n", "6", "f", 12)
    pyxel.sounds[SFX_WIN].set("c3e3g3c4", "s", "6", "n", 10)
    pyxel.sounds[SFX_LOSE].set("c3g2e2c2", "t", "6", "f", 14)
    pyxel.sounds[SFX_HEAL].set("c3e3g3", "t", "4", "n", 12)
    pyxel.sounds[SFX_BUILD].set("c2e2g2", "s", "5", "n", 12)


def play(sfx, ch=0):
    pyxel.play(ch, sfx)
