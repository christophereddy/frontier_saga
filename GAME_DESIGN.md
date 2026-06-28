# Game Design Document

> **Purpose:** This is the single source of truth for the game we're designing. It is a living document — update it as decisions are made. Any Claude instance or agent picking up work on this project should read this file first before writing code or making suggestions.

> **Status:** 🟢 Playable build with meta-progression (2026-06-11). Design complete (§1–§10); a runnable Pyxel game implements the full loop (title → city → recruit → dive → card combat → rewards/rest → boss → permadeath/veteran-survival → city) **plus a town-growth meta layer**. Run with `python3 main.py`. Logic unit-tested (`tests/`, 557 checks), scenes screenshot-verified (`verify/`).
>
> **Content now:** ~37 combat cards across **3 rarities** (common/uncommon/rare) + 6 per-race signature cards; 8 town cards (5 building **blueprints** + 3 **boons**); 8 buildings (3 starter + 5 blueprint-locked themed halls); 4 goblin enemies; 1 dungeon. **Card rarity** drives reward weighting (elite/boss skew rare; class halls unlock that class's rares). **Themed buildings:** race halls (Elven Enclave/Dwarven Hall) gate recruiting Elves/Dwarves; class halls (War College/Mage Tower/Thieves' Guild) deepen each class's reward pool. **Town cards** found in chests/boss rooms grow the city: blueprints unlock buildings, boons grant iron or a permanent recruit-HP buff. Detailed per-building sprites and per-card art icons.
>
> **Open:** game title, balance pass, guided tutorial, audio music.

---

## 0. How to use this document

- **For Claude / agents:** Read this entire file before doing anything. If a section is marked `TBD`, do not invent answers — ask the user or flag the gap. Update sections in place as decisions get made; do not append "edit history" notes.
- **For the user:** Use this file as the conversation scaffold. Fill in sections in roughly the order they appear — earlier sections constrain later ones.
- **Decision log** (Section 11) captures *why* a choice was made, not just *what*. Keep it terse.

---

## 1. High-Level Concept

**One-sentence pitch:** A fantasy card-collection roguelike where characters die permanently, fueling the growth of a persistent city you build between runs.

**Elevator pitch (rough, pre-refinement):**
Two interlocking loops. **Runs:** send a character (or party — TBD) into a dungeon, fight using a card-based system, die permanently. **City:** between runs, build and upgrade a fantasy settlement that recruits new characters, unlocks gear, and shapes what future runs look like. Setting is classic high fantasy — elves, dwarves, dragons, dungeons. Each death is real for that character, but the city remembers everything.

**Inspirations (working list — to be confirmed):** Slay the Spire (deckbuilding roguelike), Darkest Dungeon (hamlet hub + permadeath roster), Loop Hero (passive run + base building), Monster Train (deckbuilding), Dicey Dungeons.

**What makes it different:** Persistent, *spatial* city builder as the meta-progression layer behind a card roguelike. Hard permadeath (almost nothing carries back) makes the city the *only* persistent thing — death is sting, the city is the reward. Themed-material economy means dungeon choice is a strategic city-planning decision, not just "what's next."

---

## 2. Genre & Audience

- **Primary genre:** Roguelike deckbuilder + base builder
- **Secondary tags:** fantasy, permadeath, retro pixel art, single-player, turn-based
- **Target audience:** Fans of Slay the Spire, Darkest Dungeon, Loop Hero, Monster Train, Into the Breach — players comfortable with permadeath and meta-progression
- **Tone:** Earnest high fantasy — sincere, heroic, weighty. Permadeath feels like the loss of a saga hero, not a cartoon mishap. LOTR / classic D&D reference.
- **Content rating target:** Roughly T / PG-13 — combat violence is implied via numbers/effects, no gore

---

## 3. Core Gameplay

**Two interlocking loops:**

### 3a. The Run (roguelike)
- **Solo character.** One recruited character at a time. Hard permadeath — almost nothing carries back.
- **Top-down tile dungeon crawler.** Explore rooms on a tile grid (Pyxel sprite movement).
- **Card-based combat, Slay-the-Spire energy model.** **3 energy/turn**, cards cost 0–3, hand drawn up to **5 cards** each turn. Unspent energy does not carry; **Block resets each turn**.
  - **Combat baseline numbers (post-balance pass):** Starting deck **10 cards** + 2 race signature cards. Basic strike = **7 damage**, basic defend = **5 Block**. **DoT split:** Poison decays −1/turn; **Burn lingers** at full (the Mage's scaling engine).
  - **Card cost distribution across the full pool:** ~10% cost 0, ~50% cost 1, ~30% cost 2, ~10% cost 3.
  - **Enemy stats (Goblin Caves, depth 1):** Grunt 16 HP (6/8 dmg); Archer 13 HP (7 / 5×2 dmg); elite Brute 56 HP (12 dmg); **Goblin Warlord boss 112 HP** (14 / 7×2 / +2 Str ramp). Deeper depths scale **HP ×1.20/tier and damage ×1.13/tier** (HP grows faster so deep fights are longer, not instantly lethal — see §3c).
- **Deck composition:** city's shared **common pool** (everyone gets these) + character's **personal cards** earned during their life.
- **Veterans persist; death is permanent.** A character who **survives** a dive returns to the city **with their full deck** and can be sent again — growing stronger each dive (the core risk/reward: push a strong veteran deeper, or play it safe). **Death** loses the character and **all their personal cards** forever. Common-pool cards (granted by city buildings) always stay with the city. Iron/materials, city state, and score persist regardless of outcome.
- **Race + class combo identity.** Race grants passive traits + an HP modifier; class defines the card archetype. The combo (e.g., Dwarf Mage, Elf Rogue) is the playstyle unit. **MVP roster: Elf / Dwarf / Human × Warrior / Mage / Rogue (9 combos).**
  - **Races (max HP + passive) — post-balance:**
    - **Elf — 68 HP. "Fleet":** draw **1 extra card every turn**. Agile/ranged-leaning; frail but high-tempo (hardest combos, e.g. Elf Mage, are the game's "hard mode").
    - **Dwarf — 80 HP. "Stoneblood":** start each combat with **4 Block**. Sturdy/forge-leaning; durable (forgiving "easy mode").
    - **Human — 74 HP. "Versatile":** card rewards offer **1 of 4** instead of 1 of 3. Balanced; better deck-shaping.
  - **Classes (card archetypes, frame color):**
    - **Warrior (red)** — aggressive: high-damage attacks, Block, self-buff (Strength).
    - **Mage (blue)** — control: spells, status effects (Burn / Weak / Vulnerable), AoE.
    - **Rogue (green)** — tempo/burst: cheap 0–1 cost cards, multi-hit, card draw, Poison.
- **Hybrid card acquisition during a run:** baseline = choose 1 of 3 cards after each combat (1 of 4 for Humans). Plus occasional special cards found in chests/shrines.
- **Run length target: 10–15 minutes.** Implies ~6–8 encounters per dungeon, ~1 elite, ~1 boss. Snackable; high cycle rate between runs and city visits.

### 3b. The City (persistent base)
- **Spatial placement** on a small tile-based map. **8×8 grid** of placement cells; each building occupies 1 cell at MVP; target ~10–15 buildings.
  - **Buildings can be repositioned freely** (no cost) but **cannot be sold or refunded** — a building is a permanent investment (the city remembers everything).
  - **First building is the Tavern** (guided/auto-placed in the tutorial — you need recruits to run). Every placement after that is the player's free choice.
  - **Upgrade cost curve:** building cost = base iron; **upgrade to tier 2 = 2× base.** (Geometric ×2/tier; conceptual tier 3 = 4× base is post-MVP. MVP ships 2 tiers per building.)
- **Three building categories at MVP:**
  - **Recruitment** (tavern, mage tower, etc.) — unlocks specific races and/or classes for hire
  - **Card-source** (library, training hall) — adds cards to the shared common pool
  - **Equipment** (smithy, alchemist) — provides gear/consumables for pre-run loadout
- **No passive resource generation.** All meta-progress comes from successful runs. (Implication: failed runs are pure loss; the success/failure swing is intentionally large.)
- **Income = themed materials.** Each dungeon drops its own resource (e.g., Goblin Caves → iron, Elven Ruins → essence, Dragon Peak → scales). Specific buildings require specific materials, so dungeon choice is a strategic decision.

### 3c. Endgame model
- **Endless / score-based.** No "win" state. Dragons are still endgame bosses — the hardest encounters — but slaying them doesn't end the game.
- **Long-term goals** (TBD which apply): max all buildings, collect every race×class combo, deepest dungeon dive, score-based city rating, achievements/notable kills.
- **Scaling difficulty = Depth tiers.** Each boss clear advances the veteran one **Depth** and heals them to **full** (they rest in the city), so each deeper dive is a fresh-HP gauntlet at that depth. Depths scale enemy **HP ×1.20/tier, damage ×1.13/tier**. The depth framework is the endless hook; per the sim, developed-city veterans currently climb to ~depth 3–6 by combo/luck.
- **Score formula (MVP):** `score = Σ(deepest depth per dive)×10 + bosses_killed×100 + total_city_tier×25 + veteran_survivals×15`. Simple additive, recomputed on the game-over / city screen.

**Dungeon structure:** **Doored-room layout** (Hades-style), not a Slay-the-Spire node map — explore connected tile rooms on foot. One dive = ~6–8 rooms with branching/optional paths, ending in a boss room. The player routes their own path.
- **No fleeing once combat begins** — fight to win or die. The only way to skip a fight is to route around an *optional* room.
- **Rest rooms exist:** a campfire room lets you **heal 30% max HP OR Hone (remove a card)** — deck-thinning is the key veteran power-scaling tool. At least one per dive.
- **Non-combat room types at MVP:** chest (card / iron loot) and rest/shrine.

**Session length target:** ~10–15 min per dive; a typical sitting is several dives + city visits (open-ended, player-paced).

**Win / loss / progression conditions:** No win. Loss = character permadeath (character + personal cards gone; city/iron/score persist). Survival = character returns with full deck and can dive again.

**Core mechanics:** Defined above — race/class matrix (§3a), deck/energy/draw numbers (§3a), card acquisition (1-of-3 / 1-of-4 post-combat + chests/shrines), doored-room dungeon generation, Depth-tier scaling (§3c).

**Mechanics explicitly NOT in scope:** Multiplayer. Real-time combat. Mouse-required input (will support keyboard primary, possibly mouse for city). Passive resource generation. Any mechanic that requires more than 16 colors or more than ~256×256 px.

---

## 4. World & Narrative

**Setting:** Classic high fantasy. A frontier city — a small but growing settlement at the edge of civilization. Beyond it, monster-haunted dungeons. The player is the steward of this city: recruiting adventurers, building the town, sending heroes into the deep to bring back what's needed.

**Story premise:** Emergent over scripted. No long cutscenes. The city's growth IS the story — buildings unlocked, races recruited, dragons slain, characters remembered.

**Characters:**
- **The Steward (player) —** unseen; the player's role.
- **Recruits —** procedurally generated heroes (name, race, class, trait). Each one is a saga that ends when they die. Their name lives on a memorial in the city (TBD if implemented at MVP).
- **The Dungeon Dwellers —** goblins, kobolds, trolls, undead, eventually dragons. Themed by dungeon.

**Story / narrative scope at MVP:** Minimal. Flavor text on buildings, brief intro scroll, named bosses with one-line introductions. No branching narrative, no dialogue trees, no romance arcs.

**MVP dungeon — Goblin Caves:**
- Themed material: iron (or similar — TBD).
- Tone: scrappy, dangerous, the "first frontier." Cramped tunnels, torchlight, scrap metal armor on goblin enemies.
- Boss: a goblin warlord / chief (final dragon will be in post-MVP content).

---

## 5. Player Experience

**Fantasy:** You are the steward of a small fantasy city, sending brave (and ultimately doomed) heroes into the dungeons below. Every recruit is a story; every death matters; every successful run builds your city into a place worth remembering.

**Emotional beats:**
- **Hope** — naming a new recruit, designing their loadout, watching them descend.
- **Tension** — the run itself; every encounter could be their last.
- **Grief or pride** — death (most of the time) or return (rare and earned).
- **Renewal** — visiting the city, placing a new building, the cycle resumes.

**Difficulty philosophy:** Roguelike-honest. The game is hard. Deaths are expected and frequent. Skill expression comes from deckbuilding, dungeon choice, recruitment strategy, and city planning. Difficulty scales with city progress — the more powerful your meta, the deeper/harder the dungeons get.

**Accessibility considerations (MVP):**
- Keyboard-first controls; mouse optional for city placement.
- Color-blind palette consideration when picking the 16-color palette.
- Run length under 15 min reduces commitment cost of a single death.
- No timing-based mechanics — pure turn-based.

---

## 6. Visual & Audio Direction

**Hard constraint: Claude generates ALL assets.** No external art, audio, fonts, or third-party asset packs. This includes graphics, sprites, backgrounds, UI, sound effects, and music. Style choices in this section must be achievable by Claude through code/generation.

Visual approach (Pyxel):
- 16-color palette, 256×256 max resolution — embrace the retro pixel-art aesthetic
- Sprites defined as 2D arrays of palette indices, written into Pyxel image banks at startup
- Tilemaps for static world geometry; sprites for actors/effects
- Drawing primitives (`pyxel.rect`, `pyxel.circ`, `pyxel.line`, `pyxel.tri`) for UI, particles, procedural visuals
- Text rendering via Pyxel's built-in font

Audio approach (Pyxel):
- Pyxel's 4-channel sound system, notes/tones defined in code via `pyxel.sound()` and `pyxel.music()`
- Chiptune-style by nature — no other option, and that's a feature

- **Art style:** Retro 16-color pixel art (Pyxel-native). Earnest high-fantasy framing — sprites should read as heroic and grounded, not cartoony or chibi. Influence: classic SNES JRPGs / early roguelike tilesets.
- **Perspective:**
  - **Dungeons:** top-down tile-based.
  - **Combat:** static screen, character sprite on left, enemy sprite(s) on right, hand of cards at bottom (Slay the Spire layout).
  - **City:** top-down, possibly with slight pseudo-isometric building art (16-color allows fake depth via shading). TBD — needs a quick sprite test.
- **Color / mood palette:** Custom 16-color palette skewing earthy and saga-like — deep browns, mossy greens, steel greys, torch-orange accents, parchment cream for UI. Avoid neon/vaporwave/saturated palettes.
- **Audio direction:** Chiptune fantasy. Sparse, slightly melancholic motifs for the city; tense looping percussion for dungeons; sharp punchy SFX for cards/hits. All Pyxel-synthesized.
- **Card visual style:** Each card has a unique ~32×32 pixel illustration. Card frames color-coded by class (e.g., Warrior=red, Mage=blue, Rogue=green). Common-pool cards in a neutral frame.

---

## 7. Technical Direction

> ⚠️ Do not commit to these until gameplay is roughly defined — the design should drive the tech, not the reverse.

- **Platform(s):** macOS (runs anywhere Python runs, but primary target is the user's Mac)
- **Language:** Python 3
- **Engine / framework:** **Pyxel** (retro game engine)
- **Audio:** Pyxel's built-in 4-channel sound system (`pyxel.sound`, `pyxel.music`) — chiptune-style synthesis
- **Single-player / multiplayer:** **Single-player only.** Multiplayer is explicitly cut (§8).
- **Persistence / save system:** Plain **JSON**, **single save slot** (no multiple profiles at MVP). Location: `~/Library/Application Support/<WorkingTitle>/save.json` (macOS app-support dir; working title provisional — see §10).
- **Performance budget:** Pyxel targets 30 or 60 FPS; default 30
- **Asset pipeline:** All assets defined in Python source. Sprites as code-defined pixel arrays written into `pyxel.image()` banks, sounds as code-defined note sequences in `pyxel.sound()`. No `.pyxres` resource file imports, no external PNG/WAV.
- **Verification approach:** Claude can run the game headlessly via `pyxel.run()` with an early-exit hook, dump screen state via `pyxel.screenshot()` or `pyxel.image(0).save()`, and Read the resulting PNG to actually inspect what was rendered. Sufficient for static state and short scripted sequences; not a substitute for the user playtesting feel.

### Pyxel hard constraints (these shape the entire design — don't fight them)

- **Resolution:** up to 256×256 pixels (recommended); higher possible but breaks the retro vibe
- **Palette:** 16 colors (the palette itself can be customized, but only 16 simultaneous colors)
- **Sprite banks:** 3 image banks, 256×256 each
- **Tilemaps:** 8 tilemaps, 256×256 tiles each, 8×8 px tiles
- **Sound:** 4 channels, 64 sound definitions, 8 music tracks
- **Input:** keyboard, mouse, gamepad — no touch
- **No 3D, no shaders, no alpha blending** (one transparent color per sprite)

Any mechanic that requires more than the above (e.g. dynamic lighting, hundreds of unique sprites, large maps with smooth scroll) needs to be redesigned to fit, not bolted on.

---

## 8. Scope & MVP

**MVP definition — "the loop is playable end to end":**

A player can boot the game, complete a tutorial run, die, return to a tiny city, build a building, recruit a new character, run again, and feel the loop. Not balanced, not content-rich — *complete*.

### MVP feature checklist

**Run side:**
- [ ] 1 dungeon (Goblin Caves) with procedurally arranged rooms
- [ ] Top-down tile movement and basic room exploration
- [ ] Card combat: energy, hand, deck, draw/discard pile, target selection, end turn
- [ ] ~6–8 encounters per run, ~1 elite, 1 boss (Goblin Warlord)
- [ ] Choose-1-of-3 card reward after combat
- [ ] At least 1 non-combat room type (chest or shrine)
- [ ] Permadeath: when HP hits 0, character is gone forever

**Card side:**
- [ ] Common pool: ~15 cards
- [ ] Per class (Warrior / Mage / Rogue): ~10 cards each → 30 class cards
- [ ] Per race flavor: ~3 race cards each → 9 race cards
- [ ] Total at MVP: ~55 cards, each with 32×32 pixel art

**Character side:**
- [ ] 3 races × 3 classes = 9 combos selectable
- [ ] One starter character pre-rolled for the tutorial run
- [ ] Recruit flow: pick race+class, generate name, pick personal cards (TBD whether players choose or it's pre-set)
- [ ] Sprite + portrait per combo (9 + 9 = 18 unique character art assets at minimum)

**City side:**
- [ ] Spatial grid (small — TBD exact dimensions, target ~6×6 or 8×8 tile slots)
- [ ] At least 1 building of each category: Tavern (recruitment), Library (card-source), Smithy (equipment)
- [ ] Building placement on the grid
- [ ] Building upgrade (at least 2 tiers per building)
- [ ] Themed material economy: iron (Goblin Caves drop)

**Meta side:**
- [ ] Tutorial run on first boot
- [ ] Save/load (JSON file)
- [ ] Title screen
- [ ] Game over → city → recruit → run flow
- [ ] Score tracking (basic — runs survived, deepest depth, gold collected)

### Stretch goals (post-MVP, in rough priority order)
1. Second dungeon (Elven Ruins) + second material (essence)
2. Third dungeon (Dragon Peak) + final dragon boss + scales material
3. Memorial wall for dead characters
4. More buildings per category, more upgrade tiers
5. Ascension / difficulty modifiers for replayability
6. Events / NPC encounters (story flavor)
7. Music & polished SFX pass
8. More races (Halfling, Orc) or classes (Cleric, Ranger)

### Explicitly cut from MVP
- Multiplayer of any kind
- Multiple dungeons (only 1 ships)
- The final dragon (no win condition at MVP, but no dragon either — endgame is just "see how long you survive")
- Memorials, achievements, statistics screens
- Music (SFX yes, music possibly no)
- Story / dialogue / events
- Difficulty modes
- Mouse-required UI (must be playable keyboard-only)

---

## 9. Milestones

| # | Milestone | Definition of done | Status |
|---|-----------|--------------------|--------|
| 0 | Design doc agreed | This file's §1–§8 confirmed by user; major `TBD`s closed | 🟢 Done — all §10 design questions resolved 2026-06-11; only game title + playtest tuning remain |
| 1 | Pyxel scaffold + palette test | `main.py` runs, custom 16-color palette loaded, "hello world" sprite renders, headless-screenshot path works for Claude self-verification | 🟢 Done — 16-col palette, primitive sprites, `pyxel.screenshot()` verification loop in `verify/` |
| 2 | Combat prototype | One character, one enemy, ~10 cards, energy/draw/discard/turn loop, win/lose state. No dungeon, no city. Playable as a standalone scene. | 🟢 Done — `game/model.py`: energy/draw/discard, statuses (block/str/weak/vuln/poison/burn), enemy intents, win/lose |
| 3 | Dungeon prototype | Goblin Caves procgen: rooms, corridors, doors, encounter triggers. Combat hooks into exploration. No card rewards yet. | 🟢 Done — `game/dungeon.py`: 3×3 room procgen, corridors, tile movement, typed-room triggers |
| 4 | Card rewards + permadeath | Choose-1-of-3 after combat; HP/death tracking; "you died" → title screen. | 🟢 Done — 1-of-3 (1-of-4 Human) rewards, permadeath, death/victory result screens |
| 5 | City prototype | Spatial placement grid, 3 buildings (Tavern/Library/Smithy), iron currency, upgrade flow. Buildings actually affect the next run. | 🟢 Done — 8×8 grid, 3 buildings, iron, build+upgrade; Library grows decks, Smithy adds HP, Tavern recruits |
| 6 | Race × class system | 9 combos implemented with distinct cards. Recruit flow. Pre-run loadout. | 🟢 Done — 9 combos, race passives (fleet/stoneblood/versatile), per-class starter decks, recruit screen |
| 7 | Tutorial + first-boot flow | Fresh save → tutorial run → death → city unlocks → first build → second run. Save/load works. | 🟡 Partial — first-boot new game (Tavern pre-placed) + JSON save/load work; no guided tutorial script yet |
| 8 | Art pass + audio SFX | All MVP assets generated; SFX for hits/cards/UI; palette finalized. | 🟡 Partial — all actor sprites + 8 SFX + final palette done; card art is procedural frames (no per-card 32×32), no music |
| 9 | **MVP done** | Full loop is playable, fun-debatable, ready for user to playtest end-to-end | 🟡 Playable vertical slice — full loop runs error-free end to end; content is a slice (~24 cards, 4 enemies) vs the ~55-card full MVP |

---

## 10. Open Questions

> Live list of things we haven't resolved yet. Move items into the relevant section once decided, and log the decision in §11.

**The §10 combat / race / city / run / persistence / endgame questions resolved on 2026-06-11** — moved into §3 and §7, logged in §11. Remaining open items:

- **Game title.** No title chosen yet. The save path currently uses a provisional `<WorkingTitle>` placeholder (§7). Needs a user decision before M7 (save/load) ships — purely creative, not blocking earlier milestones.
- **Numerical fine-tuning is playtest-dependent.** The §3a starting numbers (HP, energy, deck size, enemy HP, the 1.25×/depth curve, score weights) are committed *starting points*, not final balance. Expect to retune after the M2 combat prototype and M9 playtest. Adjusting these values is normal iteration, not a reopened design question.

---

## 11. Decision Log

> Append-only. One line per decision: **date — decision — why.**

- **2026-06-10 — All assets generated by Claude (no external art/audio/fonts).** Why: user requirement. Constrains art style to code-renderable options and audio to procedural synthesis or none.
- **2026-06-10 — ~~Swift, native macOS app~~ REVERSED.** Reason for reversal: Claude cannot run a SwiftUI/SpriteKit app in this environment to self-verify visuals, which the user does not want.
- **2026-06-10 — Python + Pyxel.** Why: user wants Claude to self-verify visual output without "build in Xcode and report back." Pyxel runs via Python which Claude can execute directly via Bash, render frames to PNG, and Read them as images. Accepted constraints: 16-color palette, 256×256 max resolution, 4 audio channels, retro-only aesthetic. These constraints will shape gameplay scope — not a bug, a feature.
- **2026-06-10 — Two-loop game: card roguelike + spatial city builder.** Why: user's vision. The two loops are the core differentiator from Slay the Spire (no persistent city) and Darkest Dungeon (no deckbuilding).
- **2026-06-10 — Hybrid card economy.** Why: solves the "permadeath + collection" contradiction. Common pool persists in city; personal cards die with the character.
- **2026-06-10 — Dungeon crawler + cards, solo character.** Why: clearest scope, tightest UI fit for 256×256, sharpest permadeath stakes.
- **2026-06-10 — Spatial city placement.** Why: user picked it. Tradeoff: tighter Pyxel screen budget; harder to fit lots of buildings. Mitigation: small grid + simple building art.
- **2026-06-10 — Hard permadeath, themed materials, no passive resource generation.** Why: maximum stakes per run, strategic dungeon choice. Risk acknowledged: failed runs are pure loss; we may need to soften later if playtesting shows it's too punishing.
- **2026-06-10 — Slay-the-Spire energy model.** Why: well-understood, well-loved, fits short runs and small UI.
- **2026-06-10 — 3 races × 3 classes (Elf/Dwarf/Human × Warrior/Mage/Rogue), 1 dungeon at MVP, tutorial-first onboarding, endless score-based endgame.** Why: smallest viable scope that still proves the two-loop concept. Tradeoff: limited launch content but achievable asset budget.
- **2026-06-10 — Earnest high-fantasy tone, ~32×32 unique pixel art per card.** Why: matches the saga-of-heroes emotional pitch. Tradeoff: significant per-card art budget (~55 cards × 32×32 at MVP) but it's the right call for the tone.
- **2026-06-11 — Veterans persist; death is permanent.** Survivors return to the city with their full deck and can dive again, growing stronger; death loses the character + all personal cards. Why: resolves the §3a/§10 contradiction in favor of §3a/§5 ("return — rare and earned"). Creates the core push-your-luck tension and makes the common-pool/personal-card split meaningful. User-confirmed.
- **2026-06-11 — Combat baseline numbers.** 3 energy/turn, 5-card hand, 10-card starter, base 70 HP, strike 6 / defend 5; pool cost mix ~10/50/30/10% for 0/1/2/3; Goblin Caves enemies 10–16 HP, Warlord ~90 HP. Why: standard, well-loved StS-adjacent values that fit short runs and the 256×256 UI. Committed as starting points; retune after M2/M9 playtest.
- **2026-06-11 — Race traits: Elf 60HP/draw+1 turn 1, Dwarf 85HP/4 Block at combat start, Human 70HP/choose-1-of-4 rewards.** Why: distinct, simple, code-cheap passives; HP budget balances power (frail-tempo vs durable vs balanced-deckshaper).
- **2026-06-11 — Doored-room dungeon (Hades-style), no fleeing, rest rooms (heal 30% or upgrade a card).** Why: matches §3a "top-down tile dungeon crawler"; no-flee preserves permadeath stakes; rest rooms give a StS-campfire decision point. Optional rooms are the only way to avoid fights.
- **2026-06-11 — City: 8×8 grid, buildings repositionable but not sellable, upgrade cost 2× base/tier, Tavern is the guided first building.** Why: fits Pyxel screen budget; no-sell keeps city investment permanent ("the city remembers everything"); Tavern-first because recruits are a prerequisite to run.
- **2026-06-11 — Endless scaling = Depth tiers (×1.25 HP/dmg per tier), MVP ships Depth 1.** Score = Σ(depth)×10 + bosses×100 + city_tier×25 + survivals×15. Why: gives an endless hook and a concrete score without building the full ascension UI at MVP (that's stretch #5).
- **2026-06-11 — Single-player, JSON save, single slot, macOS app-support dir.** Why: matches scope cuts (no multiplayer); single slot keeps the permadeath/one-city framing clean; multiple profiles deferred. Game title still TBD (provisional path placeholder).
- **2026-06-11 — Card rarities (common/uncommon/rare) + class halls gate rares.** Why: gives reward drafts texture and ties card power growth to city investment — building the Mage Tower is what makes Mage rares appear in dives. Rarity also weights reward odds (elite/boss skew rare).
- **2026-06-11 — Race recruiting is gated by themed race buildings.** Tavern recruits Humans from the start; Elves/Dwarves need the Elven Enclave/Dwarven Hall built first. Why: turns the 9-combo roster into an earned progression arc instead of an all-at-once menu. User-confirmed over the doc's original "all 9 from start."
- **2026-06-11 — Town cards (blueprints + boons) are the dive→city bridge.** Found in chests and boss rooms, they go to the CITY not the deck: blueprints unlock locked themed buildings (then built with iron), boons give iron or a permanent recruit-HP buff. Why: gives diving a meta payoff beyond personal power and makes the city visibly grow from dungeon spoils. User-chosen over currency-card and in-deck alternatives.
- **2026-06-11 — Data-driven balance pass via `verify/balance.py`.** A headless simulator (decent combat AI + draft policy, 300+ trials/combo) drove the numbers below. Targets: every combo winnable on a bare first dive, comfortable with a developed city, difficulty living in the depth climb rather than trivial first dives. Resulting curve (good-AI win%): bare first dive ranges ~26% (Elf Mage, hardest) to ~100% (Dwarf, forgiving tank); developed-city 83–100%; veterans climb to ~depth 3–6. Why this shape: races are an intentional difficulty spectrum (Dwarf easy / Elf hard), so first-dive parity is deliberately uneven while the *developed* floor stays high.
- **2026-06-11 — Key balance levers changed from the v1 starting points.** Strike 6→7; Elf/Dwarf/Human HP 60/85/70 → 68/80/74 (compressed so HP is less deterministic); Elf "Fleet" now draws +1 **every** turn (was turn 1) to offset frailty; **Burn lingers** (no decay) while Poison decays, giving Mage a real scaling engine; depth scaling 1.25× → **HP 1.20× / dmg 1.13×** per tier (gentler, HP-weighted) so deep fights are attrition not one-shots; veteran heals to **full** between dives; rest "upgrade a card" became **Hone (remove a card)** for deck-thinning; enemy stats retuned (Grunt 6/8, Brute 56 HP, Warlord 112 HP / +2 Str). All remain playtest-adjustable.

---

## 12. Instructions for Future Claude Instances / Agents

If you are an agent or fresh Claude session picking up this project:

1. **Read this entire file first.** Do not skim.
2. **Do not write code if Section 8 (MVP) is still `TBD`.** Ask the user to finalize scope first.
3. **Treat `TBD` as a hard stop.** If a task depends on a `TBD` field, surface the gap to the user instead of guessing.
4. **Keep this doc in sync with reality.** When a decision changes, update the relevant section *and* log it in §11. Don't leave stale answers in place.
5. **Scope discipline.** Anything outside the MVP (§8) is out of scope unless the user explicitly expands it. Don't preemptively build stretch goals.
6. **Tech follows design.** Don't pick an engine, language, or architecture before §3 (Core Gameplay) is settled.
7. **When in doubt, ask.** The user prefers conversation over assumptions at this stage.
8. **All assets are generated by Claude.** No downloading sprites, fonts, audio, or asset packs. No `<img src="external.png">`. No referencing files that don't exist. If a visual or sound is needed, generate it via code (Canvas, SVG, programmatic pixel arrays, Web Audio synthesis, etc.).
