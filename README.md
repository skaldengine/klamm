# Die Klamm

![The hero in front of two waterfalls, a dragon passes above the statue between them](.github/media/dragon.jpg)

**A path along a river. A spring that has fallen silent. A guardian who will not let you pass.**

Klamm is a small action game made with the engine [Skald](https://github.com/skaldengine/skald). You walk up a gorge, meet a hermit and a pack of wolves, pass behind a waterfall into the mountain and fight Orun in his temple, first as the guardian of the spring, then as the voice of the dragon. It takes about ten minutes, in German or English, with saved games, two quests and an end. It is the showpiece of the engine: everything in it is a text file that you can read and change.

| | |
|---|---|
| ![The path beside the river](.github/media/river.jpg) | ![Candles and glowing crystals in the passage](.github/media/passage.jpg) |
| ![Orun, a tall figure with a skull and antlers](.github/media/orun.jpg) | ![Orun and the hero exchange blows](.github/media/parry.jpg) |
| ![The dragon breathes green fire across the temple](.github/media/breath.jpg) | ![A green arc of light strikes the floor](.github/media/fight.jpg) |

All pictures are taken from the running game.

> [!IMPORTANT]
> **You cannot play Klamm from this repository yet.** Its models, textures, sounds and motions are too large for Git, 7.2 GB (5.8 GB as archives), and they are not published yet. Here are all texts of the game, its scripts and the programs that made its models. Without the large files `skald play` stops and names the first one that is missing.
>
> To play something today, take [Winterwacht](https://github.com/skaldengine/winterwacht), or make a game of your own with `skald new`.

## Read it

| Look at | To see |
|---|---|
| [`scenes/klamm.toml`](scenes/klamm.toml), [`scenes/klamm/`](scenes/klamm) | A long scene spread over files by topic: rocks, trees, plants, water, the story, the pack |
| [`scripts/klamm.luau`](scripts/klamm.luau), [`scripts/hoehle.luau`](scripts/hoehle.luau) | What happens in the gorge and in the temple |
| [`scripts/gang.luau`](scripts/gang.luau), [`scripts/gang/`](scripts/gang) | One passage that belongs to two scenes, so that the change between them has no cut |
| [`moves/`](moves), [`pairs/kampf.toml`](pairs/kampf.toml), [`werte/`](werte) | The fight: moves, moves of two bodies together, and all numbers |
| [`dialogue/halm.talk`](dialogue/halm.talk), [`quests/`](quests), [`codex/`](codex) | A conversation that changes facts, two quests, inscriptions to find |
| [`moods/`](moods) | The light of five places, blended while you walk |
| [`bots/`](bots) | Bots that play the game: `ganz` from the title to the credits, `rudel` past the wolves |
| [`texts/`](texts), [`ui.toml`](ui.toml) | Two languages and the look of the interface |

File names and comments are German. The [table of German words](https://github.com/skaldengine/skald/blob/main/docs/en/getting-started.md#german-words-you-will-meet) helps.

## Play it, once the files are there

1. Get [Skald 0.2.1](https://github.com/skaldengine/skald/releases/tag/v0.2.1), unpack it and add its folder to your `PATH`. Skald is an early alpha for Windows and needs a graphics card with mesh shaders and ray tracing: GeForce RTX 20, Radeon RX 6000, Intel Arc A or newer. So far it has only been tried on an Intel Arc A750. `skald doctor` says whether your computer can run it.
2. Clone this repository and fetch the large files with Python 3.11 or newer. The script says so as long as they are not published:

   ```sh
   git clone https://github.com/skaldengine/klamm
   cd klamm
   python art/assets.py
   ```
3. Play. The first start prepares the models, which takes some minutes and space in `cache/`:

   ```sh
   skald play
   ```

| Action | Keyboard and mouse |
|---|---|
| Move, look | WASD, mouse |
| Attack, heavy attack | Left, right mouse button |
| Block and parry | F |
| Dodge, jump | Space, Ctrl |
| Read, talk, in a fight the spirit strike | E |
| Drink | R |
| Lock on | Q |
| Run, pause | Shift, Esc |

Gamepads work too.

## Change it

```sh
skald dev                  # every saved file appears in the running game
skald edit                 # or work in the editor
skald dev --scene hoehle   # begin in the passage behind the waterfall
skald check                # is every file valid?
skald test weg             # a bot walks from the title into the temple
```

[AGENTS.md](AGENTS.md) has the same for coding agents, `skald docs` the whole manual.

### How the models were made

The programs in `art/` made most of them. They need Python 3.11 or newer with `numpy`, `scipy` and `pillow`. They write into `models/`, `textures/` and `sounds/`, and keep what lies between in `cache/`.

| Program | Makes |
|---|---|
| `art/scans_holen.py`, `art/scans_einbauen.py` | Downloads rocks, plants, ground and sky from Poly Haven and turns them into files of the game |
| `art/klamm.py`, `art/klamm_weg.py`, `art/klamm_szene.py` | Terrain, path and scene of the gorge |
| `art/gang.py` | The passage between gorge and temple |
| `art/quellen_holen.py`, `art/hoehle*.py` | The temple, with statues from scans of the Smithsonian |
| `art/held*.py` | The hero |
| `art/orun*.py`, `art/glefe.py`, `art/kampfdinge.py` | Orun, his weapon, what appears in the fight |
| `art/lindwurm*.py`, `art/drache_schwer.py`, `art/voegel.py` | Dragons and birds |
| `art/geschichte.py`, `art/bewegung.py`, `art/posen/` | Small things of the story, animations of the fight |
| `art/aufnahmen/` | Recipes for the recorded motions, for `skald import` |

They do not make everything. The capes need Blender. The hermit and the wolves come from the test scenes of the [engine](https://github.com/skaldengine/skald), the sword, the raven and the raw model of the dragon from [Weltenflug](https://github.com/skaldengine/weltenflug), and sounds and music are recordings. For those you need the finished files.

## Sources and licences

The code, the texts and everything the programs compute are under the [Apache License 2.0](LICENSE). What comes from others keeps its own licence, and [`lizenzen/`](lizenzen) names it file by file:

| What | From | Licence |
|---|---|---|
| Rocks, plants, ground, skies | [Poly Haven](https://polyhaven.com), one texture from [ambientCG](https://ambientcg.com) | CC0 |
| Statues in the temple, a vertebra | [Smithsonian Open Access](https://www.si.edu/openaccess) | CC0 |
| Music | Kevin MacLeod, [incompetech.com](https://incompetech.com) | CC BY 4.0 |
| Sounds | Recordings by many people, from freesound.org, Radio Aporee and others | CC0, public domain, CC BY 3.0 |
| Recorded motions | 100STYLE, Touché, ACCAD, Universal Animation Library | CC BY 4.0, CC BY 3.0, CC0 |
| Shape of the hermit's head | [ICT-FaceKit](https://github.com/USC-ICT/ICT-FaceKit) | MIT |
| Font Cinzel | [The Cinzel Project Authors](https://github.com/NDISCOVER/Cinzel) | SIL Open Font License 1.1 |

Whoever passes on the game with its sounds has to pass on `lizenzen/` as well.
