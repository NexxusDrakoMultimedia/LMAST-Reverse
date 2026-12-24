<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Using the editors

This project has two editor windows:

- The **mod editor** (`editor.py`) changes the game's own data, such as
  players, clubs, kits and text, and builds a modded disc or a patch from
  your edits. Its changes apply to careers started on that disc.
- The **save editor** (`saveedit.py`) changes one career that has already
  started, in a save on a PCSX2 memory card: money, players, staff and
  the rest.

Neither needs any coding. This guide shows how to open each one and
what to do in it. To play a patch someone else made, see
[`INSTALL.md`](INSTALL.md) instead.

## Before you start

Both editors need the project set up as the [README](README.md#setup)
says: Python 3, and your disc extracted into `ISO/` and `DAT/` with
`extract_disc.py`. They read the game's data from there (the save
editor reads its names and runs the game's own save code from it).
Nothing else needs installing: the windows use `tkinter`, which comes
with Python. If the disc isn't extracted yet, either editor first opens
a window that does it: choose your disc image, press **Copy the files**
and wait for the bar to fill.

Run every command from the project folder (the one holding `SRC/`,
`DAT/` and this file).

### Without Python

The mod editor, the save editor and the randomizer also come as Windows
programs that run on a PC with no Python. They will be a download of
their own beside each LMASTER Mod release, from the version after
0.11.0. To make them yourself from the project:

```bash
pip install pyinstaller pillow capstone
python SRC/makeexe.py build dist
```

Keep everything in that folder together: the three programs share the
files in `_internal/`. It takes the place of
the project folder in this guide:

1. Double-click `editor.exe` or `saveeditor.exe`.
2. The first time, a window asks for your disc image (the original
   `.iso`; not a compressed or patched one). Choose it and press **Copy
   the files**. It checks the image, then copies the game's files into
   the programs' folder, which takes about 7 GB and a few minutes. You
   can stop it: the next start goes on from there. The editor opens by
   itself at the end, the mod editor with the mod folder `mod/` beside
   it.
3. `randomizer.exe` has no window of its own (the editor's
   [Randomizer tab](#building-a-randomized-disc) has the same builds).
   In a terminal it takes the commands of `randomize.py`.

Any other command of this guide works too, with
`.\randomizer.exe --tool` in place of `python` and without the `SRC/`.
To add the Japanese disc, run `.\randomizer.exe --tool discsetup.py open`.
Building an edition needs the same extra files as before
([`INSTALL.md`](INSTALL.md#4-building-a-patch)); the `LMASTER-Mod` and
`LMAST-Realism` folders go beside the programs' folder (the download has
them there already).

## The mod editor

### Opening it

```bash
python SRC/editor.py open
```

opens the mod folder `mod/`. To keep several mods apart, give each its
own folder:

```bash
python SRC/editor.py open mods/terry
```

The folder is made the first time you save into it. Opening the same
folder again carries on where you left off: the editor reads your
edited copy of a file when there is one, so edits build up over
sessions.

For the Japanese release (`SLPM-66316`, extracted to `ISO_JP/` and
`DAT_JP/` with `extract_disc.py`) give both folders, and use a mod folder
of its own, since its files are not the PAL ones:

```bash
python SRC/editor.py open mods/jp --dat DAT_JP --iso ISO_JP
```

The tabs read the Japanese names (message slot 0). The People tab edits
`PBDATA_JP.PAC`, the pack the Japanese game loads (PAL loads
`PBDATA_EU.PAC`), edits to the executable go to `disc/SLPM_663.16`, the
Free agents tab says the Japanese release has no free-agent list, the
Text tab opens on the Japanese slot, and Build disc looks for the Japanese Redump image
(`Pro Soccer Club o Tsukurou! Europe Championship (Japan).iso`,
redump.info/disc/30266) and passes `--dat DAT_JP`
([`JAPANESE_RELEASE.md`](DOC/JAPANESE_RELEASE.md#the-editors-on-the-japanese-release)).

### The window

Each kind of data has a tab along the top:

| Tab | What you edit there |
|---|---|
| People | players, managers and scouts: search by name, id, nationality or club, then change any named field |
| Clubs | each club's rank, manager, stadium, city and transfer policy, and the computer teams' squads (player, age, shirt, contract) |
| New club | what a new career starts with, for each league and team style: squad, staff, scouts, youth team, candidate lists and the rival club |
| Season | the starting divisions with last season's table: swap two clubs' places, or change a first division's size (the schedules and the club ranking's rows follow). The sizes allowed are those whose game days fit the season (England 20–24); the leagues never play on the national-team dates |
| National calendar | when the national squads are called up and released, and which call-ups are for a finals tournament, in each year of the four-year cycle |
| Free agents | the players with no club at the start of a career |
| Player links | the clubs each player is affiliated with, each scout's exclusive players, and the hidden good and bad combinations of players and managers |
| Nations & stadiums | each nation's UEFA rank and points and world rating, and each stadium's roof, level and capacity |
| Stadiums | each of the 119 grounds' look and advert boards. Pick a stadium on the left: the right shows its model, its roof, level and capacity (the **Edit in Nations & stadiums** button goes there to change them), the clubs that play there and whether it is the rival's ground (114). **Built like** copies another stadium's model, stands and crowd (as the file was when loaded); the 12 boards stay the stadium's own. Each **board** is a sponsor logo, 1–205; the adidas board is added by the match on every ground. To move a club to another ground, change its stadium in the Clubs tab. The LMASTER `stadiums` group keeps your edited rows. Not yet checked in the game |
| Overseas bases | what a club base costs to set up in each of the 13 overseas regions, with the investment and upkeep that follow |
| Regulations | each competition's match rules, win bonus, prize money, promotion and relegation places, and how it reports a final place |
| Club ranking | how clubs earn their ranking at the end of each season: the points each competition gives for each final place, and which club rank each position in a league gets |
| Training | what each practice, camp type and youth practice trains, and how tiring it is; match growth, facility bonuses, coaching and decline with age |
| Camps | each training camp's type, with a preview of what it trains |
| Tours | the clubs a tour can play in each region |
| Facilities | build costs, upkeep, build times and stadium capacities |
| PR events | the Publicity Department's events: when each is offered, what it costs, its chance of success and what success brings |
| Tactics | the tactics screen's eight Set Formation presets |
| Kits | every club's home, away and keeper kits, shown as colour swatches, and the licensed clubs' numbers, name, collar and captain mark |
| Crests | the crests a new club can pick, the rival's crest and the crest editor's samples and presets, part by part with colour swatches, and the flag patterns and where the crest sits on a flag. Pick what to show from the drop-down at the top. A colour can be one of the club's own three ("club colour 1" to "3"), which follow whatever colours the player gives the club. A new club's starting crest is checked in the game (it follows the club's main colour, so an edit to row *n* shows on a club of colour *n*); the other crest tables aren't yet |
| Player editor | the tables the game's player editor makes a new player from: base abilities by position and nation, the personality, ability, tendency and growth ranges, and the overrides for the editor's choices. Pick a table at the top and a row on the left; each byte of the row has its own box. Abilities take 0–99, tendencies 0–4, the rest 0–255, and an edit that would put a minimum above its maximum, or make a cumulative row fall, is refused. Nothing here is checked in the game yet |
| Text | any message in the game, in all its language slots |
| Comments | the comment lines on the player, manager, coach and scout detail screens |
| Randomizer | a randomized disc from a seed ([below](#building-a-randomized-disc)) |
| Log | the commands your saves stood for (below) |

Most tabs work the same way: search or pick from the list on the left,
and the record opens on the right. Fields the project hasn't worked out
yet are shown greyed out and can't be changed.

### Changing a value

- A **drop-down** takes effect as soon as you pick an entry.
- A **number box** takes effect when you press Enter or click away from
  it. The arrows step through the values it allows.

A value the game can't use is refused with a message, and the box goes
back to the old value. For example, the Clubs tab refuses a player who
is already in another club's squad.

An edited tab shows a `*` after its name, and the title bar lists the
tabs with unsaved edits.

### Saving

**File > Save** (Ctrl+S) writes every tab's edits into the mod folder.
Each file goes under its own path, so `mod/PARAM/PBDATA_EU.PAC` is your
edited copy of `DAT/PARAM/PBDATA_EU.PAC`. Your disc and `DAT/` are never
changed. Closing the window with unsaved edits asks whether to save
them.

Each save also writes the matching commands to `editor.log` in the mod
folder, and the Log tab shows them. You don't need them, but they
record exactly what you changed, and running them again gives the same
files.

### Undo and export

The editor keeps every save's history in the mod folder's `.history`
folder: the files the save replaced, and its commands. Build disc leaves
it out. The Log tab has two buttons for it:

- **Undo last save** puts back the files the last save replaced, and
  removes the ones it made, after showing you which. Press it again to
  undo the save before. Unsaved edits in the tabs are lost, and it says
  so first.
- **Export as commands** writes your saves as a list of commands, with
  the mod folder written as `{mod}`. It is your mod as a recipe: share
  it, or rebuild the same files in a new folder:

```bash
python SRC/editor.py replay mymod.commands.txt mods/rebuilt --check mod
```

`--check` compares the rebuilt folder with the original, file by file.
Files saved before the history began (or copied into the folder by
hand) aren't in the list: the export names them. The same export from
the command line: `python SRC/editor.py export mod mymod.commands.txt`.

To start a mod again from scratch, delete its folder, or open a new
one.

### Building a disc or a patch

**File > Build disc** (Ctrl+B) turns the mod folder into something you
can play or share.

1. **Original disc image**: your unmodified Redump `.iso` (see
   [`INSTALL.md`](INSTALL.md#1-check-your-disc) for the hashes it must
   match). It is only read. If it sits in the project folder under its
   Redump name, the editor finds it for you.
2. Tick what to write:
   - **Write a modded disc image**: an `.iso` to play in PCSX2.
   - **Write an xdelta patch**: the `.xdelta` file to share. Other
     players apply it to their own disc, as `INSTALL.md` explains.

   Either or both. A patch on its own still needs room for a full
   temporary image while it is made.
3. Optionally, add the project's ready-made changes, the LMASTER Mod.
   There is a button for each edition (LMASTER lite, classic, full and
   max, and max for Nexxus Drako streams). Each ticks exactly the
   groups of that edition, and **None** clears them;
   neither touches the test tools. Each group has a box that ticks all
   its switches (it shows partly ticked when only some are on); press
   its **+** to see the switches and tick them one by one. The line
   beside the buttons names the edition your ticks make. The command
   the window shows names the highest levels that fit, such as
   `--mod lmaster-full,balance`. What each group does is in
   [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#the-switch-levels), and
   [`INSTALL.md`](INSTALL.md#4-building-a-patch) has a line on each.
   Five groups need a note:
   - **Separate saves** (the `saves` group) keeps the modded disc's
     careers apart from the original game's. LMASTER full and max always
     have it, and the line beside the buttons shows the letters the
     saves get: careers in `-F`, or `-M` with any difficulty switch, and
     VS data in `-V`.
   - **Graphics** holds `modern-font` (the game's main text in Roboto
     Condensed, and on the Japanese release the kana and kanji in Noto
     Sans JP, which the build finds itself, as
     [`INSTALL.md`](INSTALL.md#4-building-a-patch) says, since the
     window has no box for it), `modern-badges` (the
     position, staff, captain and set-piece badges in Roboto Condensed,
     and a player's main position in detail on his page, both
     releases), `realism`, which puts LMAST Realism's crests and match
     pictures on the disc, and `wide-money` (up to 12 digits of euros
     and pounds). The **Font file** box holds the font's file, filled in
     when the editor finds it, and goes to the build when
     `modern-font` or `modern-badges` is ticked (the build then turns
     `modern-font` on too). The **LMAST Realism pack
     folder** box holds the pack's folder (a clone at `../LMAST-Realism`
     is filled in for you; change either box with Browse). If a ticked
     switch has no file, the window asks before it builds without it,
     and the switch is left out.
   - **Club and sponsor eras** holds `club-eras` (the computer clubs'
     managers), `club-kits` (their kits, suppliers and sponsors),
     `sponsor-eras` (the sponsors' operation ratings); with
     `third-tier` on, the first two take its clubs in too. What each
     does is in [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#club-eras) and
     [`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#sponsor-eras).
     It has no boxes to fill in.
   - **Title screen** holds `title-banner`, a banner naming the LMASTER
     Mod, its version and its edition, and `credits`, the project's
     contributors and Ko-fi supporters after the retail credits
     ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#credits)), and `intro`,
     the LMASTER screens before the title
     ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#intro-screens)); every
     edition has all three. `intro` also needs the NDM logo of
     LMASTER-Mod's `logos` folder. The banner is
     drawn with the same font file as `modern-font`. The editor passes
     the Font file box to the build only when `modern-font` or
     `modern-badges` is ticked;
     with the banner alone, the build looks for the font itself and
     leaves the banner out, with a note, if it finds none. Where it
     looks, and where the version comes from, is in
     [`INSTALL.md`](INSTALL.md#4-building-a-patch).
   - **Easter eggs** (LMASTER full and max) holds `nexxus-sponsors`,
     two new main sponsors, Nexxus Drako Multimedia and Nexxus Drako
     Gaming ([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#nexxus-sponsors)).
     The **Nexxus logos folder** box holds the folder of their six
     pictures, LMASTER-Mod's `logos` (a clone beside this project is
     filled in for you; change it with Browse). The editor passes it to
     the build only when the switch is ticked and the folder holds the
     pictures; without them the window asks before it builds, and the
     switch is left out.

   The **test tools** (the tutorial skip and the debug menu) are in no
   edition. They sit below a divider and are ticked by hand.
4. Check the list of edited files, then press **Build**.

The output of each step shows in the window. If you have unsaved edits,
it asks to save them first, since the disc is built from the saved
files. A build takes a few minutes. When it ends with "Built ...", the
files are ready; if it says the build failed, don't use them.

The dialog remembers its paths and boxes for this mod folder
(`build.json`).

**The build manifest:** each build also writes `<name>.manifest.json`
beside the patch (or the image, when there is no patch): the edition,
every switch, the options, the seed, the patch's size and checksum, and
every write the build made, by file. The build's own output goes beside
it as `<name>.build.log`. Send the manifest with a bug report so others
know which build you were on. `python SRC/manifest.py show <file>`
prints what the build changes from the retail game in plain words, and
`python SRC/manifest.py changes <file>` lists what each switch wrote
([`LMASTER_MOD.md`](DOC/LMASTER_MOD.md#build-manifests)).

**Sharing a mod:** share only the `.xdelta`, never the disc image or
files from it. Build the patch from the unmodified Redump image, or it
only applies to your own file; the dialog warns you if the original
looks wrong.

### Building a randomized disc

The Randomizer tab builds LMASTER full with parts of the game shuffled.
Everyone who builds the same **run string** with the same LMASTER
version gets the same disc, so it suits races and challenge runs.

1. Tick the parts to randomize. The boxes say what each does;
   [`RANDOMIZER.md`](DOC/RANDOMIZER.md#the-parts) has the details.
2. Press **New seed**, or type a seed of up to 8 hex digits. To play
   someone else's run, paste their run string instead: it sets the boxes
   and the seed. **Copy** copies yours.
3. Choose the original disc image and a new file name, and press
   **Build**. It takes about 20 minutes, and the box at the bottom ends
   with the disc's SHA-256, which two players can compare.

The tab works on the PAL release only and needs the LMASTER-Mod and
LMAST-Realism folders beside this one. It builds from the original disc
and leaves out the edits in your mod folder. The title screen shows the
run string, and careers are saved in `-R`. Start a new game for each
run: every randomized disc shares those saves, and a career from another
run holds that run's leagues and squads.

## The save editor

### Close the game first

**Close the game in PCSX2 before you save an edit.** PCSX2 can write the
memory card while the game runs, which would put the old save back
over your edit. If PCSX2 is running when you save, the editor warns you
and asks whether to save anyway; choose Yes only if the game isn't using
that card. The editor also refuses to save if the save changed on the
card after you opened it.

### Opening a save

PCSX2 keeps memory cards in its memcards folder (Settings > Memory
Cards shows where). A card is either:

- a **folder card**: a folder named like `Mcd001.ps2`, with one folder
  per save inside it, or
- a **card file**: a single file named like `Mcd001.ps2`.

Career saves are named `BESLES-54151-G000`, `-G001` and so on. A
modded disc with its own saves uses `-F000` and up (LMASTER full) or
`-M000` and up (LMASTER max, or any build with a difficulty switch), and
a randomized disc `-R000` and up.
The editor opens these too: a career from LMASTER full or max has a
bigger save (the third tier), and the title bar then says
"LMASTER full/max save". If a save sits in the wrong kind of folder
for its layout (a max career moved into a `-G` folder, say), a warning
says the game won't load it there.

```bash
python SRC/saveedit.py open
```

opens an empty window. Then:

- **File > Open save** (Ctrl+O) for a folder card: choose the save's
  folder, such as `Mcd001.ps2/BESLES-54151-G003`.
- **File > Open save on a card file** for a card file: choose the
  `.ps2` file, then the career from the list.

Or give the save straight away:

```bash
python SRC/saveedit.py open <card>/BESLES-54151-G003
```

A Japanese career is a folder `BISLPM-66316-G000` and so on: the window
takes its release from the folder's name, reads it with `ISO_JP/` and
`DAT_JP/` (Japanese names), and a PAL and a Japanese save can be opened one
after the other in the same window. The command each save logs then ends
with `--iso ISO_JP`, so replaying it reads the Japanese layout.

```bash
python SRC/saveedit.py open Mcd001.ps2
```

The first save you open takes about 10 seconds while the editor
prepares; later ones open in about a second.

### The pages

| Page | What you can change |
|---|---|
| Club | money, club status and its rank |
| Finances | the season plan: advertising budget, ticket price, season-ticket rate and season tickets. The accounts are shown only |
| Squad | for each player in the squad or youth team: the 64 abilities (one at a time, or all at once), fatigue, condition, motivation, power, form, age, the injury value, captain and keyman experience, the two policy points (the team's vision: possession to counter-attack, individual to organisation), salary and contract years |
| Combinations | how well each pair of players works together, shown as the tactics screen's icons: one pair, or all of a player's pairs |
| Staff | the abilities of the manager, youth manager, coaches and scouts; the manager's, youth manager's and coaches' dissatisfaction and popularity |
| Other clubs | the other 440 clubs' friendship with your club, and their rank (458 on an LMASTER full or max save, with the third tier's clubs 442-459) |
| Candidates | the scouted players, youth and staff candidates: pick one to change how many more turns it stays listed (1 to 8); a scouted player's club, value, contract years and loan are shown only |
| Edit player | the Virtua Pro Football player the career imported, if it has one: the name, the database fields and the abilities |

Money shows in pounds next to the value the save stores (the stored
value is six times the pounds). Edits work as in the mod editor: a
number box takes effect on Enter or when you click away, and a value
the save can't hold is refused with a message and put back. Some edits
raise a hidden value as they go: setting an ability also raises its
growth limit and cap, so setting it back down doesn't undo that part.

The title bar counts your unsaved changes.

### Saving

There are two ways to save:

- **File > Save** (Ctrl+S) writes the edit over the save. First it
  copies the save as it was to a backup folder beside the card,
  `<card>.bak` (for a card file, the whole card too), so you can always
  go back. Each save makes a new backup, named with the date and time.
- **File > Save to new slot** leaves the original career as it is: it
  copies the save to the card's first free slot (`-G004`, say), writes
  the edit into the copy and opens it. In the game it shows as another
  career in the load list.

Save to new slot is the safest choice when you try something out. The
backup folder is outside the card on purpose: anything inside a folder
card shows up in the game's save list.

Before either kind of save, the editor checks the new file the way the
game will load it: it decodes it again and compares every byte, checks
that it still belongs to the same disc, and checks that no value has
gone out of its range. If a check fails, nothing is written and a
message names the problem.

To undo a File > Save, with PCSX2 closed, copy a backup back by hand
and drop its `.<date>-<time>.bak` ending:

- On a folder card, the file in `<card>.bak/<save folder>/` from the
  time you want goes back into the save folder, over the file of the
  same name.
- On a card file, the whole card's backup is in `<card>.bak` itself,
  for example `Mcd001.ps2.bak/Mcd001.ps2.20261025-143000.bak`; it goes
  back over `Mcd001.ps2`.

`<card>.bak/saveedit.log` records the command each save stood for, as
the mod editor's log does.

### Carrying a career to a modded disc

A disc built with **Separate saves** doesn't see the original game's careers.
To carry one over, copy it to the modded name: see
[`INSTALL.md`](INSTALL.md#taking-a-career-over-to-a-modded-disc).

## What isn't covered yet

- The candidate lists can't be edited yet.
- Edits to the Club page, the season plan, a player's fatigue,
  condition, motivation and abilities, a manager's dissatisfaction, a
  coach's abilities, pair combinations and other clubs' friendship and
  rank have been loaded in the game. The Squad page's age, salary,
  contract years, injury value, captain and keyman experience and
  policy points, and the Edit player page, have been checked in the
  editor but not yet loaded. The list is in
  [`SAVE_EDITOR_PLAN.md`](DOC/SAVE_EDITOR_PLAN.md#steps).

What each field means, and how it was found, is in the format docs
the [README](README.md#documentation-index) lists, such as
[`SAVE_FORMAT.md`](DOC/SAVE_FORMAT.md) for saves and
[`PBDATA_FORMAT.md`](DOC/PBDATA_FORMAT.md) for the player database.
