"""Static game data: palette, races, classes, card pool, enemies, buildings.

All values here are the committed *starting points* from GAME_DESIGN.md (S3a).
They are meant to be retuned after playtest, not treated as final balance.
"""

# --- 16-colour earthy saga palette (index -> 0xRRGGBB) ---------------------
PALETTE = [
    0x0D0A14,  # 0  ink / background near-black
    0x2A1F33,  # 1  deep shadow purple-brown
    0x4A3B35,  # 2  dark brown
    0x6B4A2F,  # 3  wood brown
    0x9C6B3F,  # 4  leather tan
    0xD9A066,  # 5  light tan / skin
    0xF0D6A8,  # 6  parchment cream (UI)
    0xFFFFFF,  # 7  bright white (highlights/text)
    0xA83232,  # 8  blood red (warrior / damage)
    0xE07B39,  # 9  torch orange (accent)
    0xE8D24A,  # 10 gold / iron-glint
    0x5FA843,  # 11 moss green (rogue / heal)
    0x2F7D4F,  # 12 deep green
    0x3B6EA5,  # 13 steel blue (mage)
    0x5A6988,  # 14 steel grey
    0x8FB0C8,  # 15 light blue-grey
]

# --- Races: max-hp modifier + a single passive ----------------------------
RACES = {
    "Elf":   {"hp": 68, "passive": "fleet",      "blurb": "Draw +1 card every turn"},
    "Dwarf": {"hp": 80, "passive": "stoneblood", "blurb": "Start combat with 4 Block"},
    "Human": {"hp": 74, "passive": "versatile",  "blurb": "Card rewards: 1 of 4"},
}

CLASS_COLOR = {"Warrior": 8, "Mage": 13, "Rogue": 11}

# which building unlocks recruiting each race / deepens each class
RACE_BUILDING = {"Human": "Tavern", "Elf": "Elven Enclave", "Dwarf": "Dwarven Hall"}
CLASS_BUILDING = {"Warrior": "War College", "Mage": "Mage Tower", "Rogue": "Thieves' Guild"}

RARITIES = ("common", "uncommon", "rare")


# --- Cards -----------------------------------------------------------------
# Fields: name, cost, ctype('attack'|'skill'|'power'), rarity, art, + effects:
#   dmg, hits, block, draw, energy, max_energy, self_status, enemy_status, aoe, desc
def card(name, cost, ctype, rarity="common", art="sword", **kw):
    d = {"name": name, "cost": cost, "ctype": ctype, "rarity": rarity,
         "art": art, "hits": 1}
    d.update(kw)
    return d


COMMON_CARDS = {
    "Strike":      card("Strike", 1, "attack", "common", "sword", dmg=7, desc="Deal 7."),
    "Defend":      card("Defend", 1, "skill", "common", "shield", block=5, desc="Gain 5 Block."),
    "Quick Slash": card("Quick Slash", 0, "attack", "common", "sword", dmg=4, desc="Deal 4. Cost 0."),
    "Jab":         card("Jab", 0, "attack", "common", "sword", dmg=5, desc="Deal 5. Cost 0."),
    "Bracing":     card("Bracing", 1, "skill", "common", "shield", block=4, draw=1, desc="Gain 4 Block. Draw 1."),
    "Iron Ration": card("Iron Ration", 0, "skill", "common", "shield", block=3, desc="Gain 3 Block. Cost 0."),
    "Second Wind": card("Second Wind", 1, "skill", "uncommon", "shield", block=8, desc="Gain 8 Block."),
}

CLASS_CARDS = {
    "Warrior": {
        "Cleave":      card("Cleave", 1, "attack", "common", "axe", dmg=8, aoe=True, desc="Deal 8 to ALL."),
        "Iron Swing":  card("Iron Swing", 1, "attack", "common", "sword", dmg=9, desc="Deal 9."),
        "Guard":       card("Guard", 1, "skill", "common", "shield", block=8, desc="Gain 8 Block."),
        "Bash":        card("Bash", 2, "attack", "uncommon", "hammer", dmg=8, enemy_status={"vulnerable": 2}, desc="Deal 8. 2 Vulnerable."),
        "Heavy Blow":  card("Heavy Blow", 2, "attack", "uncommon", "hammer", dmg=14, desc="Deal 14."),
        "Rage":        card("Rage", 1, "power", "uncommon", "fist", self_status={"strength": 3}, desc="Gain 3 Strength."),
        "Reckless":    card("Reckless", 0, "attack", "uncommon", "sword", dmg=10, self_status={"vulnerable": 1}, desc="Deal 10. 1 Vulnerable."),
        "Shield Wall": card("Shield Wall", 2, "skill", "rare", "shield", block=14, desc="Gain 14 Block."),
        "Bloodlust":   card("Bloodlust", 2, "power", "rare", "fist", self_status={"strength": 3}, block=6, desc="Gain 3 Str + 6 Block."),
        "Earthshatter": card("Earthshatter", 3, "attack", "rare", "hammer", dmg=16, aoe=True, desc="Deal 16 to ALL."),
    },
    "Mage": {
        "Spark":       card("Spark", 0, "attack", "common", "bolt", dmg=4, desc="Deal 4. Cost 0."),
        "Firebolt":    card("Firebolt", 1, "attack", "common", "flame", dmg=7, enemy_status={"burn": 3}, desc="Deal 7. 3 Burn."),
        "Frost Touch": card("Frost Touch", 1, "attack", "common", "ice", dmg=4, enemy_status={"weak": 1}, desc="Deal 4. 1 Weak."),
        "Hex":         card("Hex", 1, "skill", "uncommon", "skull", enemy_status={"vulnerable": 3}, desc="Apply 3 Vulnerable."),
        "Channel":     card("Channel", 1, "skill", "uncommon", "scroll", draw=2, energy=1, desc="Draw 2. +1 energy."),
        "Frost Nova":  card("Frost Nova", 2, "skill", "uncommon", "ice", block=6, enemy_status={"weak": 2}, aoe=True, desc="6 Block. ALL: 2 Weak."),
        "Arcane Bolt": card("Arcane Bolt", 2, "attack", "uncommon", "bolt", dmg=12, desc="Deal 12."),
        "Meteor":      card("Meteor", 3, "attack", "rare", "meteor", dmg=10, aoe=True, enemy_status={"burn": 2}, desc="Deal 10 ALL. 2 Burn."),
        "Inferno":     card("Inferno", 2, "attack", "rare", "flame", dmg=6, enemy_status={"burn": 4}, desc="Deal 6. 4 Burn (lingers)."),
        "Arcane Power": card("Arcane Power", 1, "power", "rare", "star", max_energy=1, desc="+1 max energy."),
    },
    "Rogue": {
        "Shiv":         card("Shiv", 0, "attack", "common", "knives", dmg=4, desc="Deal 4. Cost 0."),
        "Backstab":     card("Backstab", 1, "attack", "common", "poison", dmg=6, enemy_status={"poison": 3}, desc="Deal 6. 3 Poison."),
        "Flurry":       card("Flurry", 1, "attack", "common", "knives", dmg=3, hits=3, desc="Deal 3 x3."),
        "Quickstep":    card("Quickstep", 1, "skill", "common", "scroll", block=5, draw=1, desc="5 Block. Draw 1."),
        "Toxin":        card("Toxin", 0, "skill", "uncommon", "poison", enemy_status={"poison": 3}, desc="3 Poison. Cost 0."),
        "Eviscerate":   card("Eviscerate", 2, "attack", "uncommon", "knives", dmg=4, hits=4, desc="Deal 4 x4."),
        "Prepare":      card("Prepare", 0, "skill", "uncommon", "scroll", draw=2, desc="Draw 2. Cost 0."),
        "Deadly Poison": card("Deadly Poison", 1, "skill", "rare", "poison", enemy_status={"poison": 8}, desc="Apply 8 Poison."),
        "Adrenaline":   card("Adrenaline", 1, "skill", "rare", "scroll", draw=2, energy=2, desc="Draw 2. +2 energy."),
        "Thousand Cuts": card("Thousand Cuts", 2, "attack", "rare", "knives", dmg=2, hits=6, desc="Deal 2 x6."),
    },
}

# Per-race signature cards, added to a recruit's deck when that race is chosen.
RACE_CARD_DEFS = {
    "Elven Volley":   card("Elven Volley", 1, "attack", "uncommon", "bow", dmg=3, hits=2, desc="Deal 3 x2."),
    "Moonlit Grace":  card("Moonlit Grace", 1, "skill", "uncommon", "scroll", block=4, draw=1, desc="4 Block. Draw 1."),
    "Forge Strike":   card("Forge Strike", 1, "attack", "uncommon", "hammer", dmg=6, block=4, desc="Deal 6. Gain 4 Block."),
    "Stoneform":      card("Stoneform", 1, "skill", "uncommon", "shield", block=10, desc="Gain 10 Block."),
    "Rally":          card("Rally", 1, "power", "uncommon", "fist", self_status={"strength": 1}, block=4, desc="1 Str + 4 Block."),
    "Resolve":        card("Resolve", 1, "skill", "uncommon", "shield", block=6, draw=1, desc="6 Block. Draw 1."),
}
RACE_CARDS = {
    "Elf":   ["Elven Volley", "Moonlit Grace"],
    "Dwarf": ["Forge Strike", "Stoneform"],
    "Human": ["Rally", "Resolve"],
}

STARTER_DECKS = {
    "Warrior": ["Strike", "Strike", "Strike", "Strike", "Defend", "Defend",
                "Guard", "Bash", "Heavy Blow", "Rage"],
    "Mage":    ["Strike", "Strike", "Defend", "Defend", "Channel",
                "Firebolt", "Firebolt", "Firebolt", "Hex", "Arcane Bolt"],
    "Rogue":   ["Strike", "Strike", "Strike", "Defend", "Defend", "Defend",
                "Backstab", "Flurry", "Toxin", "Prepare"],
}

# merged lookup of every *combat* card (not town cards)
ALL_COMBAT_CARDS = {}
ALL_COMBAT_CARDS.update(COMMON_CARDS)
for _pool in CLASS_CARDS.values():
    ALL_COMBAT_CARDS.update(_pool)
ALL_COMBAT_CARDS.update(RACE_CARD_DEFS)


def lookup_card(name):
    src = ALL_COMBAT_CARDS[name]
    return dict(src, hits=src.get("hits", 1))


# Preference order for which weak basic to remove when "honing" a deck at rest.
HONE_ORDER = ["Strike", "Defend", "Quick Slash", "Jab", "Iron Ration", "Bracing"]


def hone_pick(deck, floor=6):
    """Return the name of the weakest basic to remove (or None if too small)."""
    if len(deck) <= floor:
        return None
    for n in HONE_ORDER:
        if n in deck:
            return n
    return deck[-1]


def cards_by_rarity(names):
    out = {r: [] for r in RARITIES}
    for n in names:
        out[ALL_COMBAT_CARDS[n]["rarity"]].append(n)
    return out


# --- Town cards (blueprints + boons) --------------------------------------
# kind 'blueprint': unlocks BUILDINGS[target]. kind 'boon': applies effect.
def town_card(name, kind, art, rarity="uncommon", target=None, effect=None, desc=""):
    return {"name": name, "kind": kind, "art": art, "rarity": rarity,
            "target": target, "effect": effect, "desc": desc, "town": True}


TOWN_CARDS = [
    town_card("Elven Enclave", "blueprint", "blueprint", "rare",
              target="Elven Enclave", desc="Build in town."),
    town_card("Dwarven Hall", "blueprint", "blueprint", "rare",
              target="Dwarven Hall", desc="Build in town."),
    town_card("War College", "blueprint", "blueprint", "rare",
              target="War College", desc="Build in town."),
    town_card("Mage Tower", "blueprint", "blueprint", "rare",
              target="Mage Tower", desc="Build in town."),
    town_card("Thieves' Guild", "blueprint", "blueprint", "rare",
              target="Thieves' Guild", desc="Build in town."),
    town_card("Iron Cache", "boon", "iron", "uncommon",
              effect=("iron", 20), desc="Gain 20 iron."),
    town_card("Rich Vein", "boon", "iron", "rare",
              effect=("iron", 35), desc="Gain 35 iron."),
    town_card("Monument", "boon", "relic", "rare",
              effect=("hp", 5), desc="+5 recruit HP."),
]

TOWN_BY_NAME = {t["name"]: t for t in TOWN_CARDS}


# --- Enemies ---------------------------------------------------------------
def enemy(name, hp, moves, sprite, elite=False, boss=False):
    return {"name": name, "hp": hp, "moves": moves, "sprite": sprite,
            "elite": elite, "boss": boss}


ENEMIES = {
    "Goblin Grunt": enemy("Goblin Grunt", 16, [
        {"type": "attack", "dmg": 6},
        {"type": "attack", "dmg": 8},
        {"type": "defend", "block": 5},
    ], sprite="goblin"),
    "Goblin Archer": enemy("Goblin Archer", 13, [
        {"type": "attack", "dmg": 7},
        {"type": "attack", "dmg": 5, "hits": 2},
        {"type": "debuff", "status": {"weak": 1}, "dmg": 3},
    ], sprite="archer"),
    "Goblin Brute": enemy("Goblin Brute", 56, [
        {"type": "attack", "dmg": 12},
        {"type": "buff", "status_self": {"strength": 2}, "block": 8},
        {"type": "attack", "dmg": 9, "status": {"vulnerable": 1}},
    ], sprite="brute", elite=True),
    "Goblin Warlord": enemy("Goblin Warlord", 112, [
        {"type": "attack", "dmg": 14},
        {"type": "attack", "dmg": 7, "hits": 2},
        {"type": "buff", "status_self": {"strength": 2}, "block": 10},
        {"type": "attack", "dmg": 10, "status": {"weak": 1}},
    ], sprite="warlord", boss=True),
}

# Normal-combat enemy groups (shared by the dungeon spawner and the sim).
COMBAT_GROUPS = [
    ["Goblin Grunt"],
    ["Goblin Grunt", "Goblin Grunt"],
    ["Goblin Grunt", "Goblin Archer"],
    ["Goblin Archer", "Goblin Archer"],
    ["Goblin Grunt", "Goblin Grunt", "Goblin Archer"],
]


# --- Buildings -------------------------------------------------------------
# locked=True buildings need a blueprint town card before they can be built.
BUILDINGS = {
    "Tavern": {
        "cat": "recruit", "cost": 0, "upgrade_cost": 30, "color": 3, "locked": False,
        "recruits": "Human", "desc": "Recruit Humans.",
        "tier2": "Recruits start with +1 class card",
    },
    "Library": {
        "cat": "card", "cost": 25, "upgrade_cost": 50, "color": 13, "locked": False,
        "desc": "Adds common cards to recruits.",
        "grants": ["Quick Slash", "Bracing"],
        "grants_tier2": ["Second Wind", "Iron Ration"],
    },
    "Smithy": {
        "cat": "gear", "cost": 25, "upgrade_cost": 50, "color": 8, "locked": False,
        "desc": "Recruits gain +max HP.",
        "hp_bonus": 10, "hp_bonus_tier2": 20,
    },
    "Elven Enclave": {
        "cat": "recruit", "cost": 40, "upgrade_cost": 60, "color": 11, "locked": True,
        "recruits": "Elf", "desc": "Recruit Elves.",
        "tier2": "Elf recruits get an extra Elf card",
    },
    "Dwarven Hall": {
        "cat": "recruit", "cost": 40, "upgrade_cost": 60, "color": 14, "locked": True,
        "recruits": "Dwarf", "desc": "Recruit Dwarves.",
        "tier2": "Dwarf recruits get an extra Dwarf card",
    },
    "War College": {
        "cat": "class", "cost": 35, "upgrade_cost": 60, "color": 8, "locked": True,
        "class_pool": "Warrior", "desc": "Warrior rare cards in rewards.",
    },
    "Mage Tower": {
        "cat": "class", "cost": 35, "upgrade_cost": 60, "color": 13, "locked": True,
        "class_pool": "Mage", "desc": "Mage rare cards in rewards.",
    },
    "Thieves' Guild": {
        "cat": "class", "cost": 35, "upgrade_cost": 60, "color": 12, "locked": True,
        "class_pool": "Rogue", "desc": "Rogue rare cards in rewards.",
    },
}

START_IRON = 40
WORKING_TITLE = "Frontier Saga"  # provisional - see GAME_DESIGN.md S10
