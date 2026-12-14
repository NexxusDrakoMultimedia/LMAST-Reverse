<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Injuries: kinds, lengths and the condition line

How a player gets injured, how long it lasts, how a heavy injury heals
into a light one, and what the condition line under a player's bars
says. The game calls an injury *kega* (怪我). The code is in
`SLES_541.51` and `SIMPRG.REL`, and there is no tool of its own: the
[checking commands](#checking-the-claims) read the tables straight from
the executable and the messages from `MES.PAC`.

A player's injury is stored in his `PlPinfo` record (see
[`SAVE_FORMAT.md`](SAVE_FORMAT.md)):

| Offset | Type | Meaning |
|---|---|---|
| `0x250` | u16 | the injury value: what's left of the injury. Recovery takes from it (below). Not days |
| `0x254` | u32 | the injury kind, 0–8 |
| `0x20c` | u32 flags | `0x200` light injury (`plPinfo_IsLkega`, `0x217490`), `0x100` heavy (`plPinfo_IsHkega`, `0x217468`), `0x400` set by every new injury |

Kinds 0–2 are light and 3–8 heavy (`_plPinfo_SetKega` `0x2172f8` sets
`0x200` for kind < 3). Kind 8 is the "can't recover" injury:
`plPinfo_IsHkegaFunou` (`0x217418`) is heavy and kind 8, and its value is
`0xffff`.

## Short answer: why injuries seem to last three months at most

All **confirmed** below. A heavy injury is kind 3 or worse, and kind 3
always shows "needs three months' treatment". The longer kinds are
picked mostly by the player's **fatigue** at the time of the injury, and
by age. A rested player almost never gets one:

- A heavy match injury rolls a kind from the table by fatigue, and any
  roll of 0–2 becomes kind 3. Kind 3 always shows "three months".
- The chance of kind 4 or worse (six months or more) is 0% for fatigue
  under 100, 1% under 200, 2% under 300, 5% under 400, and only reaches
  39% at fatigue 1000. Ages 30–34 count as 50 more fatigue, ages 35 and
  over as 100 more.
- Fatigue of 700 or more already shows "Seriously fatigued" on the
  condition line (the order of the lines is in
  [`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far)), so most players
  who could get a long injury are resting.

The condition line counts down as the player recovers. A "six months"
injury later shows "three months" and then a light-injury message.
"Three months" is only a label: how many game days an injury value
lasts depends on the recovery rate (below). Worked out from the code,
the labels fit one recovery step a turn: a resting player loses about
180 a step, so a kind-3 injury lasts about 28 turns (three and a half
months, at 8 turns a month) and a "week" one 2–4 turns
([below](#how-long-an-injury-lasts), **empirical**: not timed in the
game).

That is the retail game. The LMASTER Mod's `injury-odds` doubles the
long injuries ([below](#more-long-injuries-injury-odds)) and
`injury-lines` brings back the cut "two months" and "nine months" lines
([below](#the-two-cut-lines-back-injury-lines)).

## Confirmed from the game code

| Address | Symbol | What it shows |
|---|---|---|
| `0x21aa00` | `plPinfo_CheckKega` | the practice injury check. Returns at once for a match (`PlPracNo` −1, `0x21aa38`), so its match branches are dead code. At most 3 injuries until the counter at `0x390840` is reset by `plPinfo_CheckKegaInitialize` (`0x21a9f0`). The chance is `0x219f90`(age, injury resistance `+0x1e6`, fatigue, power, motivation, medical room, practice number) out of 10,000 ([below](#the-injury-chance)) |
| `0x21aad4`–`0x21ab08` | (same) | an injured player who gets a kind no worse than his current one gets his current kind + 1 instead (8 at most) |
| `0x21ab38`–`0x21abb4` | (same) | a heavy practice injury (kind ≥ 3) only happens to a player in your squad, and only if another of your 25 players can play. Otherwise there is no injury |
| `0x21a068` | `judgeKegaKind` | picks the kind: row = (fatigue `+0x23c` + 50 at age 30–34, + 100 at 35+) ÷ 100 of a 9-column percentage table. Practice uses `0x532c28`, matches use `0x532c90` |
| `0x21a120` | `calcKegav` | the injury value: kind 8 gives `0xffff`. Otherwise the kind's row of `0x532cf8` (10 × u16) holds up to five min/max pairs; it picks a pair, then a value in that range |
| `0x111730` | `fcEuroRand_Get0toI` | `(rand16 × n) >> 16`, so 0 to n − 1. `calcKegav` never picks past the last pair |
| SIMPRG.REL `0x163638`–`0x16370c` | (match results) | match injuries: for each of up to 8 injury records in the result, `judgeKegaKind` with the match table, the same +1 rule, then: if the record's word at `+8` is 0, kinds 3+ become 0; otherwise kinds 0–2 become 3. Then `calcKegav` and `_plPinfo_SetKega` |
| `0x211758` | `PlGiTask::Injury` | the match engine's injury report. Its last argument, `PlInjuryType`, sets the light (0) or heavy (non-zero) flag. GAMEPRG.REL calls it with 1 at `0x19cf78` and `0x19eefc`, and with 0 at `0x19d030` and `0x19efa4`. SIMPRG.REL `0x17275c` (the simulated match) takes it from a table |
| GAMEPRG.REL `0x19cee8`, `0x19ee6c` | (match engine) | both report sites, right after the card report, read the word at `+8` of the foul record (match state `+0x891c` + `0x58`, set at `0x19cc98`): 2 reports a heavy injury, 1 a light one, anything else none |
| SIMPRG.REL `0x158c98`, `0x158d50`–`0x158dc8` | (practice) | each practice slot, for your own team's players (`pwkTeam_GetMyTeamData`): the injury check, then for an injured player `plPinfo_CalcKegaDecrease` and `plPinfo_CheckRecover` (`0x21ae30`). A player already injured or recovered in this run is skipped. Practices 26–28 (conditioning, rest, extra rest) and the six at SIMPRG.REL `0x1d9c10` (124, 125, 130, 131, 132, 134: fatigue recovery, early injury recovery, the two therapies, breathing, rehabilitation) skip the injury check |
| SIMPRG.REL `0x158a68`, `0x159908` | (practice) | the two callers of the slot: the team practice (as practice `0x17`, the practice match, on a tour or when a flag is set) and the individual practice (in `0x159548`, which `0x158a8c` calls). So a run gives an injured player up to two recovery steps |
| SIMPRG.REL `0x15a300`, `0x15a4b8` | (practice menu) | a heavily injured player (`plPinfo_IsHkega`) is put on team practice `0x1c`, extra rest; the automatic rest choice returns 27 |
| `0x21ac28` | `plPinfo_CalcKegaDecrease` | recovery per slot: a base by practice number (match −1: 70, or 0–20; `0x1b`/`0x1c` 180; `0x7d`/`0x84` 250; `0x82`/`0x83` 300; `0x86` 400; others 0–60), × (1 + a staff factor from the table at `0x532a28` + 0.0015 × the coaches' points) × (1 + (26 − age) ÷ 52) |
| `0x216dc8` | `plPinfo_KegaRecoverDaysChno` | the condition-line message, below |
| `0x285778`–`0x2857e0` | `WP::CDetailManager::ConvertPlayer_Condition` | shows message `chno + 1` of category 200 for an injured player |

That the word at `+8` of a match injury record is the `PlInjuryType` is
**empirical**: it is the only light/heavy value the match engine reports,
but the copy into the result (`PlGiTask::GetResult`, `0x211dc8`) hasn't
been traced.

### The injury chance

`0x219f90` gives the chance of a practice injury, out of 10,000, as a
random base times one plus three terms (all **confirmed**):

```text
chance = base × (1 + age term + medical room term + practice term)
```

| Term | Function | Value |
|---|---|---|
| base | `0x219e18` | a random value from min to max in the table at `0x532ae8`: 10 rows × 8 columns × (s16 min, s16 max) |
| age | `0x219dd8` | 0 under 23, +0.1 at 23–31, +0.2 at 32 and over |
| medical room | `0x21a288` | −0.05, −0.1 or −0.15 for the best of club-house equipment 33, 34 and 35 (Medical Room 1–3, message 750:833–835) among the 8 slots of `pwkTeam_GetChouse` `+5` |
| practice | `0x219f50` | +0.15 for the practice match (23, `0x17`), +0.05 for practice numbers 0–6, otherwise 0 |

A player who already has a light injury gets `0x21a030`(value) =
value ÷ 300 + 10 more.

The column is the player's injury resistance, `PlPinfo` `+0x1e6`
(0–7, copied from the player database's byte `+0x4e`; see
[`PBDATA_FORMAT.md`](PBDATA_FORMAT.md)). The row is (fatigue × 4 ÷ 10 +
1000 − power + a motivation part) ÷ 120, held to 0–9. The motivation
part (thresholds at `0x532970`, adds at `0x532988`) is 200 for
motivation up to 13,107, 150 up to 19,660, 50 up to 26,214 and 0 above.
So a tired, weak or unmotivated player lands in a later row:

| Row | Column 0 | Column 3 | Column 7 |
|---|---|---|---|
| 0 | 10–90 | 10–85 | 10–80 |
| 1 | 20–90 | 20–85 | 10–80 |
| 2 | 10–100 | 10–90 | 20–85 |
| 3 | 30–100 | 30–90 | 30–85 |
| 4 | 50–100 | 30–100 | 30–90 |
| 5 | 30–110 | 50–100 | 10–100 |
| 6 | 50–150 | 50–110 | 30–100 |
| 7 | 100–200 | 100–180 | 70–150 |
| 8 | 150–300 | 100–300 | 100–200 |
| 9 | 150–350 | 100–350 | 100–250 |

So a rested player risks well under 1% a practice slot, and an
exhausted one up to about 5%; a higher resistance mostly lowers the top
of the range.

### How long an injury lasts

The recovery step (`plPinfo_CalcKegaDecrease`, in the table above) runs
in each practice slot an injured player is in, up to two a run (team
and individual practice). A heavily injured player is put on extra rest
(base 180), and a light one keeps his practice. Assuming one run a turn
(96 turns a year, 8 a month; **empirical**, the call of the run each
turn isn't traced), a resting player with no staff bonus at age 26
loses about 180 a turn:

| Injury | Value | Turns | About |
|---|---|---|---|
| kind 0 | 250–600 | 2–4 | a week to two |
| kind 3 | 4,000–6,000 | 22–33 | three to four months |
| kind 5 | 10,001+ | 56+ | seven months or more |

These fit the labels on the condition line ("a week", "three months"),
which suggests the labels were set for one step a turn. A heavy injury
also turns light on the way down (below), and the light messages then
count the rest. Not timed in the game.

### The kind tables

Match table `0x532c90`, percent per kind (columns 0–8):

| Row (fatigue ÷ 100) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | kind ≥ 4 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 40 | 40 | 20 | – | – | – | – | – | – | 0 |
| 1 | 30 | 34 | 30 | 5 | 1 | – | – | – | – | 1 |
| 2 | 20 | 33 | 40 | 5 | 1 | 1 | – | – | – | 2 |
| 3 | 15 | 30 | 43 | 7 | 3 | 1 | 1 | – | – | 5 |
| 4 | 10 | 25 | 44 | 10 | 7 | 2 | 1 | 1 | – | 11 |
| 5 | 5 | 21 | 44 | 15 | 10 | 3 | 1 | 1 | – | 15 |
| 6 | 5 | 21 | 40 | 15 | 12 | 3 | 2 | 1 | 1 | 19 |
| 7 | – | 15 | 35 | 30 | 12 | 3 | 2 | 2 | 1 | 20 |
| 8 | – | 10 | 30 | 37 | 15 | 3 | 2 | 2 | 1 | 23 |
| 9 | – | 5 | 24 | 40 | 20 | 5 | 3 | 2 | 1 | 31 |
| 10 | – | – | 16 | 45 | 25 | 5 | 4 | 3 | 2 | 39 |

The practice table `0x532c28` has the same shape, starts at 50/40/10 and
never gives kind 8. Its kind ≥ 4 column reads 0, 0, 0, 1, 4, 6, 10, 15,
22, 29, 31. **Empirical:** its row 10 adds up to 99 (0, 5, 23, 40, 20, 5,
3, 3, 0); every other row of both tables adds up to 100.

### More long injuries: `injury-odds`

`patch_disc.py --mod injury-odds` (in `--mod balance` and
`--mod lmaster-max`) doubles kinds 4–8 in every row of both tables, to
at least 2% of a practice row and 5% of a match row (added to kind 4
where the row had none), and takes the extra from kind 3 and then kind 0,
so each row keeps its total. A match turns a light report's kinds 3 and
up into kind 0 and a heavy report's kinds 0–2 into kind 3 (above), so
taking from those two kinds leaves light match injuries exactly as they
were; a heavy match injury is then six months or longer this often:

| Row | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| retail | 0 | 1 | 2 | 5 | 11 | 15 | 19 | 20 | 23 | 31 | 39 |
| `injury-odds` | 5 | 5 | 5 | 10 | 22 | 30 | 38 | 40 | 46 | 62 | 78 |

The practice column becomes 2, 2, 2, 2, 8, 12, 20, 30, 44, 58, 62.
The command in [Checking the claims](#checking-the-claims) prints both
tables before and after. Seen in the game (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-15): a squad trained
hard and left fatigued got a two-year injury; not counted against a
rested squad.

**Row 11 is out of bounds.** Fatigue 1000 with an age of 35 or more gives
row 11, which neither table has. The game then reads the next bytes: for
practice, padding and the match table's row 0 (kinds 5/6/7 at 40/40/20);
for a match, padding and the start of the value table (kind 5 at 250,
kind 7 at 244, kind 8 at 1). What `fcEuroRand_GetProbabilityTblNoAdd`
makes of a row that doesn't add up to 100 hasn't been traced.

`patch_disc.py --mod injury-row` (in `--mod lmaster-lite`) clamps the row to
10 inside `judgeKegaKind`'s own words (`0x21a08c`–`0x21a0a0`): the
divide-by-zero trap after its `div` can't fire (the divisor is 100), and
its compare of the practice number with −1 becomes `bltz` (the match
passes −1, `SIMPRG.REL 0x163678`; practices pass their number,
`0x21aac4`), which frees the room for `slti` and `movz`. Checked by
running the old and new code in a small MIPS simulator for every
fatigue 0–1000 at ages 20, 29, 30, 34, 35 and 40, for the match and two
practices (18,018 cases): they pick the same row in every case except
the six at age 35 or more with fatigue 1000, where row 11 becomes row
10. Not checked in the game: it needs an injury to a player of 35 or
more at full fatigue.

### The value table `0x532cf8`

| Kind | Pairs (min–max) | Condition line when set |
|---|---|---|
| 0 | 250–500, 500–600 | a week |
| 1 | 601–900, 900–1000 | two weeks (a week below 600) |
| 2 | 1001–1250, 1350–1700 | a month |
| 3 | 4000–5000, 5000–6000 | three months |
| 4 | 6001–6750, 6500–8500, 8000–10000, 9000–10000 | six months |
| 5 | 10001–11000, 11000–13000, 12500–14500, 14000–16000, 14000–16000 | a year |
| 6 | **1600**–19000, 20000–25000 | anything from a month to 18 months |
| 7 | 25000–28500, 31000–36000 | two years |
| 8 | `0xffff` (not from the table) | can't recover |

Kinds 4 and 5 each start one above where the kind before ends (6,001
and 10,001), and kind 5 ends at 16,000, so kind 6 should start at
16,001. Its first pair starts at 1600, so a kind-6 injury can be as
short as a light one. It looks like a dropped digit (**empirical**: a
reading of the table, not proven). **Confirmed** how the table is used:
`calcKegav` (`0x21a120`) picks one of the kind's pairs at random and
returns min + random(max − min + 1), so a kind-6 injury runs from 1600
up. `patch_disc.py --mod injury-value` (in `--mod lmaster-lite`) makes that
minimum 16001, one u16 at `0x532d70`. Not checked in the game: kind-6
injuries are rare and their value is random.

### The condition line

`plPinfo_KegaRecoverDaysChno` returns, and the screen shows message
`chno + 1` of category 200:

| Injury | Value | chno | Message (English) |
|---|---|---|---|
| light | < 600 | 0 | 1 "Minor knock - needs a week's treatment." |
| light | < 1000 | 1 | 2 "Minor injury - needs two weeks' treatment." |
| light | else | 2 | 3 "... a month's treatment." |
| heavy | < 6000 | 4 | 5 "Serious injury - needs three months' treatment." |
| heavy | < 10000 | 5 | 6 "... six months' ..." |
| heavy | < 16000 | 7 | 8 "... a year's ..." |
| heavy | < 25000 | 8 | 9 "... 18 months' ..." |
| heavy | else | 9 | 10 "... two years' ..." |

chno 3 and 6 are never returned, so messages 4 ("two months") and 7
("nine months") are never shown in the retail game. They were cut before
either release:
the Japanese build's `plPinfo_KegaRecoverDaysChno` (SLPM_663.16
`0x217618`) is the same code (**confirmed**, see
[`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md)). In PAL French, German,
Italian and Spanish both lines read "See Let's Make revised text 0425".
In Japanese, messages 4 and 7 are real text: a light injury of two
months, which no light kind lasts long enough to be, and a heavy one of
nine months ([`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md)). English
kept text for both.

The Japanese build's kind and value tables (`0x52e998`, `0x52ea00`,
`0x52ea68`) are identical to PAL's, kind 6's 1600 included.

**Confirmed:** a heavy injury that heals doesn't run down to 0 as a heavy
one. After each recovery step `plPinfo_CheckRecover` (`0x21ae30`) asks
`0x21a208`(value, kind), which for kinds 3–7 picks a percentage by the
value's range (`plUty_GetRange` over the table at `0x532aa0`, then a byte
of `0x532d98`, 8 a kind) and with that chance turns the injury light
(flag `0x200`). The line then counts down through the light messages.

### The two cut lines back: `injury-lines`

`patch_disc.py --mod injury-lines` (in `--mod restorations`,
and so in every edition, lite included) rewrites the
heavy part of
`plPinfo_KegaRecoverDaysChno` (`0x216e14`, 15 words) as a count: chno
= 9, less one for each of 4,000, 6,000, 10,000, 12,500, 16,000 and
25,000 the value is under.

| Heavy injury value | chno | Message |
|---|---|---|
| < 4,000 | 3 | 4 "two months" (new) |
| < 6,000 | 4 | 5 "three months" |
| < 10,000 | 5 | 6 "six months" |
| < 12,500 | 6 | 7 "nine months" (new) |
| < 16,000 | 7 | 8 "a year" |
| < 25,000 | 8 | 9 "18 months" |
| else | 9 | 10 "two years" |

A new kind-3 injury (4,000–6,000) still shows "three months", and
"two months" while it heals below 4,000, until it turns light. A new
kind-5 injury shows "nine months" when its value comes out under 12,500
(its first pair, 10,001–11,000, always does). The switch also gives
messages 4 and 7 their own text in French, German, Italian and Spanish,
in `MES.PAC` (`200_2`–`200_5.mbb`) and their copies in
`PRELOAD/SIMFILE`, `TACTICSLARGE` and `TACTICSMATCHLARGE` 2–5. The files
have no spare bytes, so each line fits the 32 bytes of the placeholder:

| Language | Message 4 | Message 7 |
|---|---|---|
| French | Blessure grave. 2 mois de soins. | Blessure grave. 9 mois de soins. |
| German | Schwere Verletzung - 2 Monate. | Schwere Verletzung - 9 Monate. |
| Italian | Infortunio grave: 2 mesi di cure | Infortunio grave: 9 mesi di cure |
| Spanish | Lesión grave: 2 meses de cura. | Lesión grave: 9 meses de cura. |

The Italian lines lack the full stop the others have: with it the file
is 4 bytes over its size. Seen in the game in English (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-15); the
four lines above are not seen.

## Still unknown

- How often the practice run happens: once a turn fits the condition
  line's labels, but the call isn't traced (`0x158330` sits in the
  training module's table at SIMPRG.REL `0x20f3bc`; its caller is
  unknown), and no recovery has been timed in the game.
- What the match engine writes into the foul record's word at `+8` (2
  heavy, 1 light): the chance of a match injury, and of a heavy one.
- Why the practice term counts practice numbers 0–6 and not 7, which
  may be an off-by-one in the game.
- How kind 8 shows on the condition line (`0x285778` skips the
  message for it).
- What the heavy-to-light chances at `0x532aa0` and `0x532d98` are, so
  how long "two months" shows before a healing kind-3 injury turns
  light.

## Checking the claims

```bash
python SRC/sles_disasm.py ISO/SLES_541.51 dis judgeKegaKind calcKegav plPinfo_KegaRecoverDaysChno
python SRC/sles_disasm.py ISO/SLES_541.51 dis plPinfo_CheckKega__
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x163638 60 --sles ISO/SLES_541.51
python SRC/sles_disasm.py ISO/SLES_541.51 addr 0x219f90 40
python SRC/sles_disasm.py ISO/SLES_541.51 addr 0x219e18 50
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x158c98 80 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/GAMEPRG.REL 0x19cee8 40 --sles ISO/SLES_541.51
python SRC/mbb.py dump DAT/MESSAGE/MES.PAC --lang 1 --cat 200
python -c "import sys; sys.path.insert(0, 'SRC'); import patch_disc as p; d = open('ISO/SLES_541.51', 'rb').read(); print(p.injury_odds({a: d[a - p.EXE_BASE:a - p.EXE_BASE + 99] for a in p.INJURY_TABLES}))"
```

The last command prints `(address, retail bytes, injury-odds bytes)` for
the practice and match kind tables, nine bytes a row.
