# Code Farm

A farming simulation game designed for learning Python. All farm activities (clearing land, planting, watering, etc.) are executed through **Python code** written by the player in the left panel. When the code runs, the farmer walks to the plots, barns, or market and performs each action with animations.

## How to Run

```bash
py -3.12 -m pip install pygame
py -3.12 main.py
```

(On Mac/Linux: `python3 -m pip install pygame` then `python3 main.py`.)
If `pygame` fails to install on Python 3.14, use Python 3.12 or run `pip install pygame-ce`.

The window size automatically adjusts to your screen and can be resized by dragging its edges.
Press **F11** to toggle fullscreen mode.

## Language / Bahasa

When the game launches, you can choose between **Bahasa Indonesia** or **English** (click, or press `1` / `2`, then `Enter`).
All UI text switches accordingly: interface labels, missions, error messages, and host dialogues. Your last selected language is automatically highlighted and saved in `bahasa.json`. Game progress (`save.json`) is unaffected by language changes.
Command names follow the selected language, **but both versions can always be used** regardless of the active language:

| Indonesia | English | | Indonesia | English |
| :--- | :--- | :--- | :--- | :--- |
| `buka_lahan` | `open_land` | | `bangun_kandang` | `build_barn` |
| `tanam` | `plant` | | `beri_makan` | `feed` |
| `pupuk` | `fertilize` | | `tunggu` | `wait` |
| `siram` | `water` | | `cek_uang` / `cek_stok` | `get_money` / `get_stock` |
| `panen` | `harvest` | | `cek_petak` / `cek_kandang` | `get_plot_status` / `get_barn_status` |
| `jual` | `sell` | | `daftar_petak` / `hari_ini` | `plot_list` / `today` |
| `jual_panen` / `jual_ternak` | `sell_crops` / `sell_livestock` | | `status` | `status` |

Crop and animal names are also bilingual: `wortel`/`carrot`, `bit`/`beet`, `kubis`/`cabbage`, `labu`/`pumpkin`, `lobak`/`radish`, `gandum`/`wheat`, `bunga`/`sunflower`; `sapi`/`cow`, `domba`/`sheep`, `ayam`/`chicken`; `susu`/`milk`, `wol`/`wool`, `telur`/`egg`.
The plot status returned by `cek_petak` / `get_plot_status` matches the active language (e.g., `"siap"` or `"ready"`).

## Controls

| Action | Control |
| :--- | :--- |
| Run code | **Run** (**Jalankan**) button or **F5** / **Ctrl+Enter** |
| Insert plot number / barn name into code | **Click** a plot or barn on the map |
| View plot, barn, market price, or inventory details | Hover cursor over the item (tooltip appears) |
| Insert code snippets | **Functions** (**Fungsi**) button, then click an option |
| Request a hint | **Clue** button, or click one of the hosts below the map (3 clues per host per day) |
| Dialogue navigation | **Click / Enter / Space** to continue, **1–4** to pick a reply, **Esc** to skip |
| Speed up animations | **x1 / x2 / x3** buttons at the top right |
| Code editor | Click, drag to select, `Ctrl+A/C/X/V/Z`, `Tab`, `Home`/`End`, mouse scroll wheel |

## Available Code Functions

Start your code with `from farm import *`.

| Activity | Function | Cost / Output |
| :--- | :--- | :--- |
| Clear land | `open_land(plot)` / `buka_lahan(petak)` | Rp 50,000 per plot |
| Plant crops | `plant(plot, "carrot")` / `tanam(petak, "wortel")` | Seed cost varies by crop |
| Fertilize | `fertilize(plot)` / `pupuk(petak)` | Rp 15,000, increases harvest yield by 1.5x |
| Water crops | `water(plot)` / `siram(petak)` | Free. Crops only grow on days they are watered |
| Harvest | `harvest(plot)` or `harvest("cow")` | Plot: crops. Barn: milk / wool / eggs |
| Sell items | `sell("carrot")`, `sell("milk", 2)` | Omitting quantity sells all stock of that item |
| Sell all | `sell_crops()`, `sell_livestock()` | Sells all harvested crops / livestock products |
| Build barn | `build_barn("cow", 2)` / `bangun_kandang("sapi", 2)` | Rp 200,000 + animal price × quantity (1 to 5) |
| Feed livestock | `feed("cow")` / `beri_makan("sapi")` | Feed cost × number of animals, once per day |
| Advance days | `wait(days)` / `tunggu(hari)` | Advances time by 1 to 7 days |
| Check status | `get_money()`, `get_stock("beet")`, `get_plot_status(1)`, `get_barn_status("chicken")`, `plot_list()`, `today()`, `status()` | Useful for `if` conditions and `for` loops |

Crops: `carrot`, `beet`, `cabbage`, `pumpkin`, `radish`, `wheat`, `sunflower`. Livestock: `cow` (milk), `sheep` (wool), `chicken` (egg).
Standard `print()` statements also output directly to the in-game console.

## The Three Hosts

Nayla (wearing a hijab), Letisia (long hair), and Polin appear across **all levels** and interact with each other.
- **Interactive cutscenes** (dimmed screen, typewriter text effect, dialogue choices): triggered when a level starts or finishes, when asking for a clue, after failing 3 times in a row, and when clicking a host.
- **Spontaneous speech bubbles** (appear and fade automatically above hosts): triggered on new missions, successful or erroneous code runs, ready or wilted crops, reaching 25%/50%/75% of the money goal, and idle moments (tips and casual banter).
- **Clues** come in three distinct styles: Nayla gives subtle hints, Letisia provides clearer guidance, and Polin practically gives away the answer. Each host has a daily limit of 3 clues.
All dialogue scripts are stored in `percakapan.py` and `percakapan_en.py`, making them easy to expand or customize.

## Levels

| Level | Dream Owner | Coding Mode | Money Goal | Escalating Rules |
| :--- | :--- | :--- | :--- | :--- |
| 1 Starter Farm | Nayla (Harvest Wheelbarrow) | Fill in the blanks (`___`) | Rp 2,000,000 | 3 plots, crops never wilt |
| 2 Growing Farm | Letisia (Small Greenhouse) | Write code from scratch | Rp 5,000,000 | 5 plots + cow/sheep barns, crops wilt if unwatered for 3 days |
| 3 Grand Farm | Polin (Mini Tractor) | Debug broken code | Rp 10,000,000 | 8 plots + chicken coop, crops wilt in 2 days, hungry animals reset production |

Each level features 4 sequential missions followed by **Free Mode** until you reach the target money goal. Every time you click **Run**, your code is tested from the initial mission state, making it safe to retry. Code that throws an error or fails the objective will not alter your farm.

## Project Structure

| File | Description |
| :--- | :--- |
| `main.py` | Main application: game window, code panel, HUD, host cards, inventory, execution animations |
| `world.py` | Farm world: map rendering, crop growth, wandering animals, farmer character, particle effects |
| `editor.py` | Built-in code editor (cursor, text selection, copy-paste, undo, auto-indent, syntax highlighting) |
| `assets.py` | Sprite and host portrait loader |
| `percakapan.py` | Indonesian dialogue scripts for Nayla, Letisia, and Polin |
| `obrolan.py` | Dialogue engine: interactive cutscenes and spontaneous speech bubbles |
| `bahasa.py` | Bilingual localization tables and crop/animal name mappings |
| `levels_en.py` | English level and mission descriptions |
| `percakapan_en.py` | English host dialogue scripts |
| `engine.py` | Core game rules, player actions, sandboxed code runner, daily clues, save system |
| `levels.py` | Host metadata, 3 levels, and mission definitions (starter code, solutions, clues) |
| `uji_mandiri.py` | Headless automated test script for all missions: `python uji_mandiri.py` |
| `assets/sprites/` | Cropped sprite assets (crops, animals, buildings, decorations, etc.) |
| `assets/hosts.png`, `icons.png` | Host character expressions and inventory icons |

`save.json` (game progress) and `kuota_clue.json` (daily clue quota) are generated automatically. Delete both files—or press **Reset** (**Ulang**)—to start fresh from the beginning.

## Customizing the Game

- **Add / edit missions:** Modify `levels.py` (and `levels_en.py` for English). Adjust crop/animal prices, yields, and growth times via the `TANAMAN` and `TERNAK` dictionaries in `engine.py`.
- **Replace graphics:** Overwrite PNG files in `assets/sprites/` using the exact same filenames (crops: `carrot`, `beet`, `cabbage`, `pumpkin`, `radish`, `wheat`, `sunflower`; animals: `cow`, `sheep`, `hen_white`, etc.).
- **Host names & dialogues:** Edit `HOSTS` in `levels.py` and `NAMA` in `percakapan.py` / `percakapan_en.py`.
- **Money goals:** Update the `impian` value for each level in `levels.py`.
- **Map layout:** Modify `DEKOR_*`, `KANDANG`, and `rect_petak` in `world.py` to reposition buildings, fences, and plots.
