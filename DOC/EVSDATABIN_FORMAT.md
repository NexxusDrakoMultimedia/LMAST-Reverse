<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Event, news and mail tables: `EVSDATABIN_{EVENT,NEWS,MAIL}.BIN`

The three files in `DAT/EVENT/` decide what happens around your club
between matches: the scripted scenes in the office, the locker room and
meetings (EVENT), the newspaper items (NEWS) and the mail in your inbox
(MAIL). They replaced the string-based `EVENTDATA_TURN.TBB` prototype
([`EVENTDATA_TURN.md`](EVENTDATA_TURN.md)). All three are headerless
arrays of fixed-size little-endian records, loaded whole by
`DLL/SIMPRG.REL`. `python SRC/evsdatabin.py` reads them into CSV with
named columns (see [Checking the claims](#checking-the-claims)); there is
no writer. The LMASTER Mod edits the EVENT table with a patch, in the
`salesman-coach` switch ([`LMASTER_MOD.md`](LMASTER_MOD.md#status)).

| File | Record size | Records | Getter (SIMPRG) | `EvsWork` slot | ID type byte |
|---|---|---|---|---|---|
| `EVSDATABIN_EVENT.BIN` | 272 (`0x110`) | 382 | `0x12e000` | `+0x0` | 1 |
| `EVSDATABIN_NEWS.BIN`  | 192 (`0xc0`)  | 368 | `0x12c458` | `+0x4` | 3 |
| `EVSDATABIN_MAIL.BIN`  | 112 (`0x70`)  | 444 | `0x128e78` | `+0x8` | 2 |

Addresses below are `SIMPRG.REL` file offsets (the overlay is linked at 0).
`python SRC/snr2.py dis ISO/DLL/SIMPRG.REL <addr> <n> --sles ISO/SLES_541.51`
shows them with imports resolved.

**The Japanese release** (**empirical**, `DAT_JP/EVENT/`):
`EVSDATABIN_NEWS.BIN` and `EVSDATABIN_MAIL.BIN` are byte for byte the
PAL files, and `EVSDATABIN_EVENT.BIN` differs in 12 records: PAL's
records 352 and 353 (handler type 6, dialogue categories 36029 and
36030, a player loaned out and a player back from loan, timing 4 and 9)
are inactive stubs there, and the check type of ten later
records is 2 higher. No other record differs. The details are in the
`EVENT/` row of [`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md).

## Common rules (confirmed in code)

- **Loading.** `0x1291d8` opens the three files with
  `CDataHandle::OpenReq` (`"EvsDataBin_EVENT.bin"` etc. at `0x238730`) and
  stores the data pointers in the global `EVS::EvsWork` at `+0x0`
  (EVENT), `+0x4` (NEWS) and `+0x8` (MAIL).
- **IDs.** An event ID is `type << 24 | index`. `0x12e8f8`/`0x12e908`/`0x12e918`
  test `id >> 24 == 1/2/3`. `0x12dff0` builds `index | 0x01000000`.
  `EVS::GetEventName` formats the full ID with `"%08x"`.
  The function at `0x12b580` (unnamed, after `EVS::CEvsManager::Req`)
  switches on the type byte (jump
  table `0x238860`): 1 EVENT (factory `0x12d758`), 2 MAIL (`0x128c48`),
  3 NEWS (`0x12c4a0`), and 4 for "procedures" that have no table record
  (`0x12caf0`, below). Type 0 does nothing.
- **Procedures (type 4).** `0x12caf0` builds one class per index 9–29
  (`index − 9` into the jump table `0x238970`). They're the transfer,
  scouting and loan procedures. Each constructor registers related MAIL
  records through `0x124f50` (e.g. 10, 11, 13 → MAIL 420–423 "Player
  acquisition to cancel", 12 → MAIL 400 "Negotiating players", 14–17 →
  "Player acquisition report", 27 → MAIL 362 "Loaning player
  negotiation", 29 → MAIL 356 "Contacting other club players").
  Procedure 27, and by the position of the call sites 10–17, start a Move
  talk: talk type 1, the face-to-face transfer negotiation. See
  [`EVS_PROCEDURES.md`](EVS_PROCEDURES.md) for all of them.
- **Getters.** Each getter masks the ID to 24 bits and clamps it with
  `0x12e1e0`: negative or `>= count` becomes 0. Then it returns
  `EvsWork[slot] + index * size`. The clamp limits (`0x17e`, `0x170`,
  `0x1bc`) equal the file record counts.
- **Record 0** is all zeros in every file. It's the null record that
  out-of-range IDs fall back to.
- **`+0x00`** of every record is its own index (true for all records in
  all three files).
- **Message references.** Text is referenced by a u32
  `category << 16 | id` into `MESSAGE/MES.PAC` (see
  [`MBB_FORMAT.md`](MBB_FORMAT.md)). Every non-zero reference in all three
  files resolves to an existing message.
- **Weight.** `0x12b0b8` returns the "weight" of any event by type:
  EVENT `+0x6c`, MAIL `+0x5c`, NEWS `+0x78`, default 100.

## EVENT record (272 bytes)

Field names come from how `SIMPRG.REL` uses each field. **Confirmed**
means read in code with a clear meaning; **empirical** means inferred
from the value distribution only.

### Identity and presentation

| Offset | Type | Field | Evidence | Values |
|---|---|---|---|---|
| `0x00` | u32 | index | empirical (all rows) | = record index |
| `0x04` | u32 | check type (`always_key` in the CSV) | confirmed: the check switch `0x142e38` has 117 types, table `0x23b110` (type 58: [the salesman items](#the-salesmans-items)). If every condition field below is 0, the event is eligible only when this is non-zero | 0–116, non-zero in 126 |
| `0x08` | u32 | handler type | confirmed: `0x12d7d8` switches on it (80 cases), each case allocates a different handler object | 0–78 |
| `0x0c` | u32 | ? | empirical | 0–9 (3 ×182) |
| `0x10` | u32 | speaker/actor class | confirmed: indexes a 90-entry flag table at `0x23a3c8` (via `0x139718`) that picks the scene-type override | 0–89 |
| `0x18` | u32 | second actor? | confirmed: indexes the flag table at `0x23a428` (same call) | 0–123 |
| `0x1c` | u32 | ? | empirical | 0–18 |
| `0x24`–`0x5c` | 5 × {u32, u32, u32} | ? | empirical | five groups at `0x24`/`0x30`/`0x3c`/`0x48`/`0x54`: (0–322, {0,2,46,47}, 0 or ~2000/3000/4000) |
| `0x64` | u32 | dialogue (message ref) | confirmed: `0x1393d0` fetches the record with the EVENT getter, copies it to the stack and stores `+0x64` in the scene object at `+0x44` (unless the object's `+0x48` overrides it) | id is always 0; category 35000–36030 in 373 records, 0 in the null record 0 and in 8 more (256, 311–315, 359, 361). The whole category is the scene's script |
| `0xe0` | u32 | scene type | confirmed: `0x12a578` returns it; `0x12a690` switches on it (29 cases). What happens after the scene: see [Scene types](#scene-types) | 0–28 |
| `0xe8`, `0xec` | u32 | scene type override A/B | confirmed: used instead of `0xe0` when the actor flag has bit `0x02`, picked by `EvsWork+0x1f8 == 1` | – |
| `0xf0`–`0x104` | 6 × u32 | scene type by variant | confirmed: used when the actor flag has bits `0x1c`, indexed by `EvsWork+0x1fc` (0–5) | – |

### Trigger conditions: `CheckCondition` at `0x12d530`

Checked in this order; any failure means the event can't fire.

| Offset | Type | Field | Check |
|---|---|---|---|
| `0x68` | s32 | timing | must equal the timing the scan runs for (`0x12df08`'s 2nd arg). −1 never matches. The values are the moments the root scripts run the Event module for (**confirmed**, [`GAME_FLOW.md`](GAME_FLOW.md#event-timings)): 0 year start, 4 turn start, 5/6 before/after a match, 8 end of the main menu, 9 turn end, 16 before the Sponsor screen, ... (the counts per timing are in that table). |
| `0x7c` | u32 | earliest season | 0 = any, else `year − 2005 >= value` (`0x12e3b8`) |
| `0x80` | u32 | season pattern | 0 = any, else `pattern[value][year − 2005]` (`0x12e3e0`) |
| `0x84` | u32 | date pattern A | 0 = any, else `pattern[value][date[3]]` (`0x12e450`) |
| `0x88` | u32 | date pattern B | 0 = any, else `pattern[value][(date[2] & 7) + 1]` (`0x12e4b0`) |
| `0x70` | u32 | once only | non-zero: fails if the event's runtime slot shows it has fired (`0x12e220`) |
| `0x78` | u32 | cooldown class | 0 = none; 1–9 = minimum gap since last firing. Most classes are 8/24/48/96/288/480 turns; class 1 compares dates (`0x12e220`, jump table `0x238ba0`) |
| `0x8c`, `0x90` | u32, u32 | condition 1 (kind, arg) | `0x123898(kind, arg)`: switch over 170 kinds |
| `0x94`, `0x98` | u32, u32 | condition 2 (kind, arg) | same |
| `0x9c` | u32 | required flag 1 | `IsEventFlag`: 0 = none, else flag byte must be set |
| `0xa0` | u32 | required flag 2 | same |
| `0x74` | u32 | forbidden flag | `0x1243c0`: 0 = none, else flag byte must be clear (checked twice) |
| `0xa8`, `0xa4` | s32, u32 | extra date rule | skipped when `0xa8 < 0` or `0xa4 == 0`, else `0x13c1d0(date, …)` must return 0 |
| `0xb0` | u32 | chance % | `rand(0..99) < value`. 100 in 282 records |

The pattern table is signed bytes at `0x1d88a0`, 48 rows × 21 columns.
The date struct passed in starts with a u16 year (2005 = season 0).

Condition kind 6 (**confirmed**, `0x123924` in the jump table at
`0x237df0`, calling `0x121798`) passes when your club rank
(`pwkTeam_GetMyClubRank`, status ÷ 2,047) is at least the argument.
Two records use it, both as condition 2 (condition 1 is kind 164 at
70): EVENT 185, the teamwork lecturer, at 26, and EVENT 189, the
special training coach, at 27 ([below](#the-salesmans-items)); no NEWS
or MAIL record does
([`ECONOMY.md`](ECONOMY.md#the-club-rank-status--2047)).

### On firing: `0x12d758`

| Offset | Type | Field | Action |
|---|---|---|---|
| `0xd8` | u32 | flag to set | `SetEventFlag(value)` if non-zero |
| `0xb4`, `0xb8` | u32, s32 | effect 1 (kind, value) | `0x1213d0(kind, value)`: switch over 20 kinds |
| `0xbc`, `0xc0` | – | effect 2 | same |
| `0xc4`, `0xc8` | – | effect 3 | same |
| `0xcc`, `0xd0` | – | effect 4 | same |
| `0x08` | u32 | handler type | then selects the handler (see above) |

### Effect kinds: `0x1213d0`

A jump table at `0x237d30` sends each kind (0–19) to its own handler at
`0x1210c0`–`0x1213c8`, called as `(kind, value)`. Kinds ≥ 20 do nothing.
Money values are in units of **10,000** (the handler multiplies by
`0x2710`), so `600` means 6,000,000.

| Kind | Handler | Effect | Used by (event: value) |
|---|---|---|---|
| 0 | `0x1210c0` | nothing | – |
| 1 | `0x1210c8` | income: `pwkGen_Income(value × 10000, PlIncomeType 11)`; skipped if value < 0 | 257: 900, 260: 300 |
| 2 | `0x1210f8` | expense: `pwkGen_Pay(value × 10000, PlPaymentType 22)`; skipped if value < 0 | 166…189 (stadium, handler 33): 600/1500/3000; 255: 300 |
| 3 | `0x121128` | popularity +value in region 0 (`pwkTeam_ChangePopByRegion(0, value)`) | 102, 103, 199, 262, 263, 308 |
| 4 | `0x121148` | popularity +value in regions 1–13 (`PlTeam_Region` *n* is display region *n* − 1, as the camp code reads it: [`CAMP_FORMAT.md`](CAMP_FORMAT.md#when-a-camp-is-open)) | 102, 103, 199, 308 |
| 5 | `0x121198` | popularity −value in region 0 | 242–254 (handler 6): 500 / 10 |
| 6 | `0x1211b8` | popularity −value in regions 1–13 | – |
| 7 | `0x121288` | captain gains `value` exp in ability 26, leadership (`pwkGUtl_AddExp`), unless the captain is unused/unplayable | 194: 1000 |
| 8 | `0x121208` | for each of the 25 squad slots in use, clears `PlPinfo+0x23c` (u16), the player's fatigue ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#fields-found-so-far)): the whole squad is rested. The value is ignored | 179, 190: 65535 |
| 9 | `0x121310` | nothing in the dispatcher (see below) | 167: 500 |
| 10 | `0x121318` | popularity +value for the squad player with ID `0x7cce` (31950), the edit player imported from Virtua Pro Football ([`SAVE_FORMAT.md`](SAVE_FORMAT.md#the-edit-player-from-virtua-pro-football)) (`plPinfo_ChangePop`, kind 0) | 308: 50 |
| 11 | `0x121358` | same, −value | 307: 50 |
| 12 | `0x121258` | season-ticket income: season-ticket price × season tickets sold × your division's home league matches (17–25, by competition), as `PlIncomeType 3` ([`ECONOMY.md`](ECONOMY.md#season-tickets)). The value is ignored | – |
| 13–19 | `0x121398`–`0x1213c8` | nothing in the dispatcher | 16: 261; 18: 102, 103, 241, 257, 262, 263; 19: 287 |

**Handler-read values.** Some handler modules read `effect1_value`
themselves instead of relying on the dispatcher. That's why kinds 9, 16,
18 and 19 carry values even though the dispatcher ignores them:

- **`0x132180`** stages `effect1_value × 10000` in `EvsWork+0xc0`.
  `0x1321d8` pays it (`PlPaymentType 22`) only if the player answered
  Yes (`EvsWork+0x1f8 == 1`).
- **`0x1327ec`** stages `effect1_value × 10000` in `EvsWork+0xc8`.
- **`0x132538`** finds the first effect of kind 1 or 2 and stores its
  `value × 10000` at `0x249a00`. This is probably the amount shown in
  the dialogue.
- **`0x1353dc`** adds `effect1_value` to a chosen squad player's
  popularity.

Which handler types own these functions isn't traced yet.

### Other

- **Weight.** `0x6c` is the weight/priority, default 100: 100 in 234
  records, 200 in 38, and 27 other values from 0 to 250 in the rest.
  100 and 200 are also the two common values of the TBB prototype's
  priority byte.
- **`0xdc`** (**empirical**): 31 in records 109–114, the six
  training-camp follow-ups that scene types 19–24 chain, 32 in record
  214, the rival-manager follow-up that scene type 18 chains, and 0 in
  the other 375. No reader is traced.
- **Unused columns.** These are 0 in every record: `0x14`, `0x20`,
  `0x60`, `0x74`, `0xa0`, `0xac`, `0xcc`, `0xd0`, `0xd4`, `0xe4`,
  `0xec`, `0x108`, `0x10c`. `0x74`, `0xa0`, `0xac`, `0xcc`, `0xd0` and
  `0xec` are still read by code, so they're real fields with no data.
- **Flags.** There are 342 (`0x156`) of them, one byte each, at
  `*(EvsWork + 0x20)`. Flag 0 means "none" and is always true.
- **Runtime patches.** Code at `0x12e928` overwrites `+0x08`, `+0x68`
  and `+0x9c` for fixed lists of event IDs (tables at `0x238d58`…).
  Some events are retargeted at runtime, so the file isn't the
  whole story.

### The salesman's items

From season 5 (season 8 for the last two) a travelling salesman can
offer your club an item. Each item is a chain of EVENT records: the
pitch (handler type 33; the price, `effect1_value` × 10,000, is paid by
`EVS::CEvsJob_ResultSales` `0x1321d8` only if you say Yes, as above),
a follow-up that says
the item works (handler type 34, `EVS::CEvsJob_SuccessSales`
`SIMPRG.REL 0x132318`), a fraud notice ("That salesman … has been
arrested for fraud", no handler type) and a later "has worn off" event
(handler type 35, `EVS::CEvsJob_EndSales` `0x1323e0`).

**Confirmed from the code.** `CEvsJob_SuccessSales` looks its event up
in a table of `{flag, event}` pairs (`SIMPRG.REL 0x1d8c98`) and sets
that event flag; `CEvsJob_EndSales` clears it through a second table
(`0x1d8cc8`). When a match sets up its teams, `PlGiTask::SetTeamData`
(`SLES 0x210970`) copies each team, and for your club (team data `+0`
= 1) calls `0x210870`, which adds the team combos
([`PBDATA_FORMAT.md`](PBDATA_FORMAT.md#explodetype-and-team-combos))
and then `0x2102d0`. That checks flags 331–336 (`0x390788`); the
highest one set picks a boost (jump table `0x5313c0`), applied to the
match's copy of the squad only. Each boost adds 40% of an ability's
current experience (`pwkGUtl_AddExp`, so the growth limit still
holds) for every squad player:

| Item (pitch, follow-up, end) | Flag | Boost | Code |
|---|---|---|---|
| Opaque Sunglasses (166, 167, 169) | 331 | abilities 2, 4, 5, 6, 7, 14, 11, 12, 31 (shooting, passing, crosses, heading, placekicks, interception, ball winning, vision; list `0x3907a0`) | `0x210364` |
| The Gloves of a Legend (170, 171, 173) | 332 | goalkeepers only (main position 0): abilities 15–18 | `0x210418` |
| Football Theory Headphones (174, 175, 177) | 333 | abilities 24, 10 and 25 (kick strength, tackle, contact strength), 33 times over | `0x2104e0` |
| Fatigue-Buster Oxygen Machine (178, 179, –) | – | none: the follow-up's effect kind 8 rests the squad | – |
| Lead-Spike Boots (181, 182, 184) | 334 | ability 6 (cross) | `0x2105d0` |
| a teamwork lecturer (185, 186, 188) | 335 | every pair combination in the squad (team data `+0x4354`) | `0x210654` |
| a special training coach (189, 190, –) | – | none: the follow-up's effect kind 8 rests the squad | – |
| – | 336 | abilities 59–63, the attack patterns | `0x21070c` |

Flag 336's entry in both tables pairs it with event 0, which doesn't
exist, so its boost never runs. It looks meant for the special training
coach, whose follow-up has no flag of its own. Two boosts don't match
the follow-up's Japanese text: the headphones' says the players are
growing mentally, and the spikes' says their power is clearly up. The
headphones' abilities are physical and fit the spikes better, and the
spikes raise only crosses. The repeat count of 33 is the number of
mental abilities (26–58), so the two cases may have been mixed up.
`--mod salesman-coach` (full and max) gives the coach flag 336, and
`--mod salesman-items` (lite) fixes the two items
([`LMASTER_MOD.md`](LMASTER_MOD.md#status)).

**The "worn off" events (confirmed).** Each item's end event has check
type 58 in its `+0x04` (the check switch `SIMPRG.REL 0x142e38`, 117
types, table `0x23b110`; the column `evsdatabin.py` calls
`always_key`). Type 58 (`0x141018`) looks the event up in the
`{end, follow-up}` pairs at `0x1d9288` and passes only on the turn
8 turns after the follow-up last fired. The sixth pair is empty. A
purchase queues the pitch's event + 1 (the follow-up) or + 2 (the fraud
notice) in `CEvsJob_ResultSales` (`0x132278`–`0x1322b4`): the fraud
when a random byte (`EvsWork+0x30`) is at least the pitch's `+0x90`.

**The flags are saved (confirmed).** The event flags are one byte each
at block 0 `+0x49b0`, and the save writes all 342 of them
([`RAM_CAREER.md`](RAM_CAREER.md)), so an item's flag that is set when
you save is set when the career is loaded. That matters for the
coach's fix and the retail disc: a career saved in the 8 turns
after the special coach's follow-up holds flag 336, and nothing on the
retail disc clears it: its `EndSales` table pairs flag 336 with event 0
(`0x1d8cf0`), and its check-58 pairs have no turn check after the coach
(`0x1d92a8`). Loaded there, the flag stays set for good. As the highest
flag, it then picks the boost before every match: abilities 59–63, in
place of any later item's (2026-12-05). So the coach's fix is a switch
of its own, `salesman-coach`, in full and max, whose careers have their
own saves, and lite keeps only the two items, which store nothing new
(Nexxus's choice, 2026-12-05).

The follow-ups (categories 35100–35106) have full English text from
entry 1 on ("Those "Opaque Sunglasses" you bought the other day are
fantastic!"); entry 0 is only a label, `HOGEHOGE` in English and 本文
("body") in Japanese. **Seen in the game:** the follow-up after a
purchase shows its English lines (Nexxus's report, 2026-10-31).

```bash
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x132318 30 --sles ISO/SLES_541.51   # SuccessSales
python SRC/sles_disasm.py ISO/SLES_541.51 addr 2102d0 300                      # the boosts
python SRC/mbb.py dump DAT/MESSAGE/MES.PAC --lang 0 --cat 35100               # a follow-up, Japanese
```

### Scene types

The scene type says what happens once the event's dialogue ends. `0x12a578`
picks it from the record: `+0xe8` or `+0xec` when the actor's flag has bit
`0x02` (by the Yes/No answer in `EvsWork+0x1f8`), `+0xf0`–`+0x104` when it
has bits `0x1c` (by `EvsWork+0x1fc`, 0–5), otherwise `+0xe0`. The function
at `SIMPRG.REL 0x12a670` then switches on it (jump table `0x2387a0`). There
are three kinds of case (**confirmed**; the "used by" column and the
meanings are from the records' dialogue):

- **Open a screen** through the wild-card module (see
  [`SNR2_FORMAT.md`](SNR2_FORMAT.md)).
- **Set up a talk scene**: `jmTalk_SetTalkType(N)` plus a set-up call, then
  open Talk (module 31).
- **Chain another event**: `0x12a518(0x01000000 | record)` builds
  `{event id, 0x12e5a8(), -1000}` and passes it to `0x12ba38`. The same
  `0x01000000 | index` form is what the event object holds at `+0x18`.

| Type | Action | Used by (record: dialogue) |
|---|---|---|
| 0 | nothing | 341 records |
| 1 | open SelectCaptain (51) | 66, 67, 367, 368: "The club doesn't have a captain…" |
| 2, 3, 7 | StaffRetire talk (type 8). 2 and 7 require byte `+0x27` = `0x12` / `0x11` | 50, 49, 51: "{visitor} is here…" |
| 4, 6 | Withdraw talk (type 4). 6 requires `+0x27` = `0x0d` | 57, 56 |
| 5 | PlayerRetire talk (type 9). Requires `+0x27` = `0x0d` | 48 |
| 8, 10, 13, 28 | open Talk (31) with whatever talk type is already set. For 58 and 61 (handler types 10 and 13) the handler's constructor (`0x134198`) sets 6, PromiseLv2. For the others it's 0, Normal: none of the 11 `jmTalk_SetTalkType` calls is on their path | 53, 55, 58, 61, 372 |
| 9 | reset `EvsWork+0x1ec`–`+0x200`, then open Talk | 54 |
| 11 | open PlayerEdit (63) | 52 (`+0xe8`, after Yes): "We currently don't have any edited players…" |
| 12, 14 | PromiseResult talk (type 7). Requires `+0x27` = `0x27`. Unless the event is record 63 / 62, `0x12eef8(+0x2a)` must succeed first | 60, 63 / 59, 62: "{visitor} is here… He doesn't look happy." |
| 15 | open SelectUniformNumber (54) | 65: "Not all the players' team numbers have been decided"; 294, 360: youth players join the first team |
| 16 | open SelectSecretary (28) | 64 (`+0xe8`): the secretary is unhappy in the job |
| 17 | open TicketSet (61) | no record |
| 18 | chain EVENT 214 (a rival-manager follow-up) | 208–211, 264–270 |
| 19–24 | chain EVENT 109–114 | 108 (`+0xf0`–`+0x104`): the six training-camp choices; 109–114 are the matching follow-ups |
| 25 | open News (41) | 349–351: "The results of today's matches are in the paper" |
| 26 | open News with argument word 7 = 1 | 348: "This season's awards are in the paper" |
| 27 | open ForcedDismissPlayer (66) | 316, 369, 370: "There's no space left in the squad. Select players to release…" (handler type 65, whose constructor also queues this module) |

**Talk types (confirmed).** `jmTalk_SetTalkType` (`SIMPRG.REL 0x15cc28`)
stores an `eTALKTYPE` in a global (`0x249408`). When the Talk module (31)
starts, it reads it with `jmTalk_GetTalkType` (which clears it back to 0)
and builds a manager through the jump table at `0x2150e0`:

| Type | Manager | Posture (see [`MBB_FORMAT.md`](MBB_FORMAT.md#reactions-esc-0xc3)) |
|---|---|---|
| 0 | `CTalkNormalManager` | standing |
| 1 | `CTalkMoveManager` | sitting |
| 2, 3 | `CTalkContractManager` | sitting |
| 4 | `CTalkWithdrawManager` | sitting |
| 5 | `CTalkDismissManager` | sitting |
| 6 | `CTalkPromiseLv2Manager` | sitting |
| 7 | `CTalkPromiseResult` | sitting |
| 8 | `CTalkStaffRetire` | sitting |
| 9 | `CTalkPlayerRetire` | sitting, standing on one path |
| 10 and up | none | – |

All 11 calls of `jmTalk_SetTalkType` are accounted for: 8 in the
scene-type switch, 1 in handler types 10 and 13 (type 6), and 2 in the
type-4 transfer procedures (type 1: `0x128790`, a method in procedure
27's vtable `0x20a878`, and the helper `0x1258e8`, whose 8 call sites lie
among the methods of procedures 10–17). The talk text
comes from the matching `PRELOAD/TALK_*.PAC` packs (for example
`TALK_PROMISE_RESULT*.PAC`, categories 1150–1154).

For editing: changing a record's scene type changes what the game does
after the scene. Values 1, 11, 15–17 and 25–27 open a screen that has to
make sense at that point (a captain or number to choose, players to
release).

### The scene's kind

Each EVENT record also has a word that lives outside the file: a
table of 382 words at `SIMPRG.REL 0x23a4a8`, one per record, in
record order (**confirmed**). The scene player's set-up
(`EVS::ED_ScenePlayer`, `0x1395c0`) reads it through `0x1398e8`, a
9-word function that masks the event id to its record index and
returns that word with no bound check, and keeps it at the scene
object's `+0x94`. The talk callbacks of the dialogue window
(`entry__TAckStream` at `0x138d18`) are registered only when the kind
is 0 (and then by the actor flags at `+0x90`) or 1 to 13 (the jump
table at `0x23a0e0`). Any other kind plays the scene's animation with
no window, and the scene waits at state 3 for a stream that never
ends, so the game hangs. The retail records hold values in that
range (record 301 holds 0, 309 holds 6, 376 holds 2). A record added
after 382 reads the words past the table (-1, then 25 to 29), so it
needs a kind of its own: `cut-scenes` gives each new record its
base's kind
([`LMASTER_MOD.md`](LMASTER_MOD.md#restored-scenes)). The Japanese
release has the same function at `0x137c68` and the same 382 words
at `0x2364c8`.

| Address | Symbol | What it shows |
|---|---|---|
| `SIMPRG.REL 0x1398e8` | – | `lui`/`addiu` name the table, `and` with `0xffffff`, `sll 2`, `addu`, `lw`: no bound |
| `SIMPRG.REL 0x1395c0` | – | the scene player's set-up, the only call; the result goes to `+0x94` (stored at `0x1395e8`) |
| `SIMPRG.REL 0x138d18` | – | the `entry__TAckStream` calls of the talk callbacks, made for kind 0 or 1 to 13 only |

### The scene's title

The header above a scene's window (for example "Injury report") is
message N of category 40000 in `MES.PAC`, where N is the record's
index (the id is **confirmed**; that the title's resource is category
40000 is **empirical**: its ids 0 to 381 name the retail records'
scenes one to one, and the place that loads the resource was not
traced). The scene player's set-up (`SIMPRG.REL
0x138514`) masks the event id to its record index and builds a
`WP::CEventTitle` with it (`0x138530`, the constructor at `0x55b08`,
which keeps the id at `+0x344`). The title's execute step (`0x55dc0`)
then reads that message of its category (`SetMessage` at `0x55e1c`)
and shows it (`SetTitle` at `0x55e30`). Category 40000 holds ids 0 to
381, one title per retail record, in all seven language slots, and
ids 1000 to 1007, which another caller (`0x1fd20`) uses ("Briefing",
"First appearance of …"). Ids 382 to 999 are absent, so a record
added after 382 shows no header unless a message is added for it.
`cut-scenes` adds one for each new record
([`LMASTER_MOD.md`](LMASTER_MOD.md#restored-scenes)).

| Address | Symbol | What it shows |
|---|---|---|
| `SIMPRG.REL 0x138514` | – | `+0x28` (the event id) `and 0xffffff`, passed as the title's id |
| `SIMPRG.REL 0x55b08` | – | `WP::CEventTitle`'s constructor: the id goes to `+0x344`, `+0x340` = 0 |
| `SIMPRG.REL 0x55dc0` | – | while `+0x340` is 0: the category from resource 0, `SetMessage` with `+0x344`, `SetTitle`, then `+0x340` = 1 |

### Dialogue categories

The EVENT message reference names a whole category, and the scene plays it
from message 0. Categories are shared: records 1–47 and 366 all use
`35682` (the tournament-start speech, with a different `actor2` each), and
13 records use `35511`. 39 of the 327 categories in 35000–36999 aren't
referenced by any record. 7 of them are chosen by handler code, and the
other 32 aren't referenced anywhere.

**Season results: chosen in code (confirmed).** The handler-type jump table
at `SIMPRG.REL 0x238a40` sends type 18 to `0x133770` and type 19 to
`0x133950`. Records 72 (`35508`, "…brings in prize money of…") and 73
(`35509`, "Hats off to the players…") are the only ones with those types.
Each handler loads its record's category as a default (`lui $s1, 0x8ab4` /
`0x8ab5`). If the handler object's byte `+0x1b` is 20, the handler calls
`0x167f38(+0x1c)`, reads `+0x24` and `+0x28`, and replaces the default
with a speech from 36000–36008. It then plays the result with
`0x12d350(object, 0x1c6150, message ref)`.

`0x167f38` returns `CLUBRESULT.TBB`'s `kind` for the schedule UID at
`+0x1c` (**confirmed**,
[`CLUBRESULT_FORMAT.md`](CLUBRESULT_FORMAT.md#who-reads-it)):
0 a league, 1 a cup, 2 not ranked.

| Handler | `0x167f38` result | `+0x28` | `+0x24` | Category |
|---|---|---|---|---|
| type 18 | 0 | – | 2 | `36000` finished {2001}, "our share of the prize money" |
| – | 0 | – | other | `35508` (default) |
| – | 1 | ≠ 1 | 1 / 2 | `36001` / `36002` finished {4077}, "in prize money" / "our share" |
| – | 1 | 1 | 1 / 2 | `36006` / `36007` "knocked out in the first round", same prize wording |
| – | not 0 or 1 | – | – | `35508` (default) |
| type 19 | 1 | ≠ 1 / 1 | – | `36003` finished {4077} / `36008` knocked out in the first round (no prize) |
| – | other | – | – | `35509` (default) |

So a cup (result 1) is reported with `{var:1:4077}`, a cup round's name,
and a league (0) with `{var:1:2001}`, a place number. The other meanings
are **empirical**, read from the message text: `+0x28 == 1` is a
first-round exit, and `+0x24` picks between a whole prize (1) and a
shared one (2). The type-18 handler also pays
`+0x22 × 10000` as `pwkGen_Income(…, PlIncomeType 6)`, the prize money.

For editing, the dialogue reference on records 72 and 73 is only the
fallback. The season-result speeches can't be changed through the table.

**Unreferenced: 32 categories (empirical).** These are `35400`–`35402`,
`35405`, `35406`, `35414`–`35418`, `35529`, `35640`, `35649`, `35657`,
`35658`, `35666`, `35674`, `35675`, `35681`, `35693`, `35901`, `35903`,
`35908`, `35909`, `35911`, `35912` and `35915`–`35920`. Nothing references
them: no `ori`/`lui` immediate in `SLES_541.51` or any `.REL`, no stored
message reference or category number in data, and no match in `DAT/`
outside `MES.PAC` except coincidences (offsets in `FNAME*.TOC`, model
data, and a table of round numbers at `0x3992a0`). The other hits are
in a `{u32 category, u32 language, u32 offset, u32 size}` table in
`SLES_541.51` `.data` (rows around `0x351368`), which lists each category
once per language slot, used or not. It's a copy of the `MES.PAC`
directory, not a trigger.

The English text is almost all placeholders (`HOGEHOGE`, `TEXT_GAME001_01`,
`DUMMY`, `-`; at most 4 real messages per category). The Japanese
(language slot 0) holds the real text, and set against every category the
event tables use, it sorts the 32 into five groups (**empirical**, from
the text, 2026-12-18: each real message compared with every live one,
tags and spaces left out; every live category named below is a dialogue
reference of an EVENT record):

| Group | Categories | What they are |
|---|---|---|
| Drafts of live scenes (12) | `35414`–`35418`; `35675`; `35681`; `35909`; `35911`; `35917`, `35918`; `35919` | the same text as `35702`–`35706` (the match-day interviews of records 201–207: the manager before a derby, the speaker `{name:2045}` after a match, the manager after a win or a loss); `35673` (three players hurt in a match); `36021` and `36005` (a visitor at the door); `35907` (an agent offers a player); `36017` and `36019` (the squad is full); `35914` (a national team's loss); `35913` (its win). The live copies add the speaker and portrait tags and fix a typo (`35417`'s できましね is `35705`'s できました). Restoring these adds nothing the game lacks |
| Copies of another cut category (2) | `35912` (of `35405`), `35915` (of `35903`) | the same four lines word for word |
| An empty template (1) | `35529` | only the template's placeholders (本文, the four voices, YES and NO replies) |
| Opening lines only (4) | `35400`, `35401`, `35402`, `35693` | a player asks for a word ("sorry to call unannounced, there's something I must tell you"), in four voices, with no body or answers after it |
| Scenes the game has no version of (13) | `35405`, `35406`, `35901`, `35903`, `35916`, `35920`; `35640`; `35649`; `35657`; `35658`; `35666`; `35674`; `35908` | a player's word on the national team: called up (`35406`), back from a match (`35901`) or a tournament (`35903`), did his duty (`35405`), through qualifying (`35916`), runner-up (`35920`), each in four voices, beside the live win and loss (`35913`, `35914`); a good player on the Transfer List, see Personnel (`35640`); the team policy at its limit (`35649`, a sibling of `35685`'s squad fit); an important mail (`35657`); the off-season starting next month, when the players leave and training and talks stop (`35658`); a tour of the office's facilities department (`35666`); two players hurt in one match (`35674`, between `35671`/`35672`'s one and `35673`'s three); an agent's return visit (`35908`, `35907`'s second meeting) |

So the "derby interviews" are drafts of scenes the game plays. The
13 in the last group are the only ones a restoration could add.
Code that builds a category arithmetically (base + offset) wouldn't show
up in this search, so "unused" isn't confirmed. The same search over the
Japanese release (SLPM_663.16 and its overlays) finds no reference
either, so if they were cut, it was before both releases. Editing their
text has no
known effect in game.

**Restoring one** needs an EVENT record to play it, and a record needs
a saved 8-byte "last requested" slot (`block0 + 0x21b0 + 8*i`,
[`RAM_CAREER.md`](RAM_CAREER.md)), which the once-only and cooldown
checks read. The save has room to spare, so new records go after the
retail 382 without changing it. **Confirmed** from `SIMPRG.REL`: the
save writes every slot of each area, used or not: 384 EVENT slots at
`EvData + 0xc08` (382 used), 384 NEWS slots at `EvData + 0x1808` (368
used) and 512 MAIL slots at `EvData + 0x2408` (444 used). Records 382
and 383 take the two spare EVENT slots. Record 384 and up would take
the spare MAIL slots, from slot 444 at `EvData + 0x31e8` (68 slots),
which no MAIL record reaches. The retail disc never runs the new
records and never touches those slots, so a career's save stays
retail both ways.

The 382 limit (`0x17e`) stands in four places, all in the EVENT path:

| Address (`SIMPRG.REL`) | Instruction | What it limits |
|---|---|---|
| `0x12dfbc` | `slti v0,s1,0x17e` | the turn's scan over the records |
| `0x12e014` | `li a1,0x17e` | the record getter's clamp |
| `0x12e378` | `sltiu v0,a2,0x17e` | the id check of a queued event |
| `0x12e6f0` | `li a1,0x17e` | the slot map's clamp (`0x12e670`) |

The `0x17e` at `0x125810` and `0x125814` limits MAIL ids and is not an
EVENT count. Two places turn an EVENT index into its slot: the slot
map's EVENT path (`0x12e6e8` to `0x12e700`) and `CheckCondition`
(`0x12d530`, `sll v1,s2,3` at `0x12d5b0`), which hands the slot to the
once-only check `0x12e220`. The `cut-scenes` switch of the LMASTER Mod
raises the four limits and sends both index sites through one routine
that adds `0x19e0` for an index of 384 or more
([`LMASTER_MOD.md`](LMASTER_MOD.md#restored-scenes)).

Taking over a retail record that seems never to play was set aside:
records with timing `-1` (as the match interviews 201 to 207) are still
queued by code paths no scan has found, so none of them is provably
unused.

### The moments of the cut scenes

The scenes with no date of their own hang on the **player flags**, 15
bytes for each of the 25 squad slots at `EvsWork + 0x24` (32 bytes a
slot). **Confirmed** from `SIMPRG.REL`: `SetPlayerFlag` (`0x12ce50`, by
player; `0x12ce18` by slot) sets one, `0x12ce90` clears one and
`0x12cec0` tests one.

| Flag | Set at | Meaning |
|---|---|---|
| 0 | – | injured in training today (read by condition kind 53 and check types 18, 19) |
| 1 | `0x163748` | injured in today's match (condition kind 54, check types 20, 21) |
| 9 | `0x160b68` (`pwkSche_IsNationalConvene`) | called up to the national team |
| 10 | `0x160d68` | back from a national break that had no final-stage match |
| 13 | `0x160d3c` | back, and his nation won (`getChampionTeam` is his nation) |
| 14 | `0x160d4c` | back from a final stage that his nation did not win |

**The national team.** Check type 103 (`0x141ad0`) picks one called-up
squad player at random (flag 9, not on loan) and queues record 346
(`35404`, leaving for the national team) for him. Check type 104
(`0x141d68`) always returns 0 itself: for each player it runs
`0x141c68`, which queues a fixed record by flag: 10 gives 347 (`35902`,
back from the tournament), 13 gives 375 (`35913`, won it) and 14 gives
376 (`35914`, a poor result). That is why 375 and 376 have chance 0:
the scan never picks them. Four cut lines are other wordings of these
moments: `35406` (called up) of 346, and `35405`, `35901` and `35903`
(back) of 347. The other two are outcomes the code doesn't tell apart:
`35916` (through the qualifiers) needs a test for a nation that went
through, inside the flag 10 case ([below](#the-qualifiers)), and
`35920` (just missed the title) a test for the losing finalist, inside
the flag 14 case. Neither test exists in the retail code, and flags
11 and 12 are never set. **Confirmed**: the flag 13/14 choice
(`0x160d24`) reads only the first of the two teams `getChampionTeam`
(`SLES_541.51 0x204020`) gives back: it ranks the entries with
`getEntryTeamRankFromIndex` and returns the team of rank 0 and the
team of rank 1, each only when one team alone holds that rank. The
`cut-scenes` switch reads the second to play `35920`
([`LMASTER_MOD.md`](LMASTER_MOD.md#restored-scenes)).

#### The qualifiers

`35916` is a player back from the qualifiers, saying his nation came
through and he hopes to be picked for the finals (the Japanese text;
the English is `DUMMY`). The game already works out who went through,
in its schedule data and in a news item, but no event asks.

- **Who goes through (empirical, from the team-entry records,
  [`SCHEDULE_FORMAT.md`](SCHEDULE_FORMAT.md)).** Euro qualifying
  (competition 44) is ten groups, UIDs 87 to 96, and a play-off,
  UID 97. The finals' groups (UIDs 98 to 101) take rank 1 of each
  qualifying group, ranks 1 to 5 of the play-off and the host
  nation; the play-off takes rank 2 of each group. World qualifying
  (46) has the same shape: groups 103 to 112, play-off 113.
- **When qualifying is over (empirical, from the calendar and the
  UIDs' game days).** The groups end in June of the qualifying season
  (turn 89) and the play-off on turn 36 (November) of the next. Both
  are release turns ([`PARAM_DIR.md`](PARAM_DIR.md#schedule_listtbb-the-national-team-calendar)).
- **The order at turn end (confirmed).** The executable's
  `FC_EURO_EVENT_CALLBACK::EventCallbackCommand_TurnEnd` calls, in
  order, `EVS::ExecuteCompeFlag_TurnEnd` (`0x10c8f8`),
  `EVS::jmEvent_DaihyouNews` (`0x10c918`), `jmNT_FreeCheck`
  (`0x10c920`, the release, which sets flags 10, 13 and 14) and
  `jmScheEuro_CheckUpDown_TurnEnd` (`0x10c928`); the timing 9 scan,
  which plays record 347, comes after. So a competition that ends on
  a release turn is already marked finished when the players come
  back.

| Address | Symbol | What it shows |
|---|---|---|
| `SIMPRG.REL 0x120650`, `0x120680`, `0x1206b0` | – | set, test and clear byte *k* of competition *c* in the array at `EvsWork + 0x28` (72 competitions × 8 bytes) |
| `SIMPRG.REL 0x120858` | `EVS::ExecuteCompeFlag_TurnStart` | a competition whose open UID is loaded and opens today gets bytes 0 (just started) and 1 (running) |
| `SIMPRG.REL 0x120908` | `EVS::ExecuteCompeFlag_TurnEnd` | a running competition whose close UID `AppScheCtrl::isCompetetionFinish` reports gets byte 1 cleared and bytes 2 (just finished) and 3 (finished) set |
| `SIMPRG.REL 0x1206d8`, tables `0x1d82a0`, `0x1d82b0` | – | clears the bytes of a timing: byte 0 at timing 4, bytes 2 and 3 at timing 9, so a finish shows from its turn end to the next |
| `SIMPRG.REL 0x15ec68` | `EVS::jmEvent_DaihyouNews` | for NEWS records 255 to 258 (table `0x23d868`), whose `+0xb0` is the competition (44 to 47), builds the news when byte 2 is set: 255 and 257 are the qualified items (`832:488`, `832:490`) |
| `SIMPRG.REL 0x130390` | – | builds that news from the close UID's `AppScheCtrl::getEntryTeamResultList` (sort 1) and names its first team |
| `SLES_541.51 0x20a5e0` | `ScheEuro_TeamEntry::NowRank_TeamEntryProc` | a `NOW_RANK` slot takes the team of entry *rank* − 1 of the same list, so "rank 1 of UID 90" is that list's first team |
| `SIMPRG.REL 0x160a48` | – | the competition a call-up or release is for: by `pwkGen_Keika` mod 4, 44 or 46, or 45 or 47 on a finals match day |

The competition bytes alone can't tell a group winner: byte 2 of
competition 44 is set only when its close UID, the play-off, finishes
in November. So the `cut-scenes` switch tests the UIDs themselves, in
check type 104's flag 10 case, when record 347 would play: for each
UID of the break's competition that is loaded, has the player's
national team entered, is finished and whose last game day
(`CScheEuro::getCloseTurnFromUID`, `SLES_541.51 0x2057a8`) is today,
the team must be first in its list (a group) or among the first half
(the play-off, five of ten). The finals take exactly those places, as
the `NOW_RANK` slots above show
([`LMASTER_MOD.md`](LMASTER_MOD.md#restored-scenes)). Built and read
back, not yet seen in the game.

**Injuries.** Condition kinds 53 and 54 (`0x123170`, `0x1231d0`) count
the squad players with flag 0 or flag 1 and pass when the count
**equals** the argument. Kind 52 passes when either does, and kind 55
when any player has flag 2. Check types 18 to 21 (`0x142408`) queue one
notice per injured player, light or heavy. The notices for two or three
players at once can't name them: variables 2093, 2096 and 2099 (the
first player's name, recovery time and injury) read the current
event's player (`0x249b60`, `0x249b6c`, `0x249b68`), but 2094, 2097
and 2100 (the second player's) and 2095 (the third's name) go to stubs
that return 0 (`0x16ddf8`, `0x16de20`, `0x16de48`, `0x16de00`). So the
retail three-injury records 127 (training) and 130 (match), timing
`-1`, were cut with them, as was `35674` (two in a match), which has
no record. The `cut-scenes` switch writes the missing variables and
plays all three
([`LMASTER_MOD.md`](LMASTER_MOD.md#restored-scenes)). Variable ids
2084 to 2092 are training's (three names, three times, three
injuries) and 2093 to 2101 the match's, in the same order.
**Confirmed**: each is a row of the global variable table at
`0x1dae50` that `GetGlobalVarIndex` (`0x171f88`, through
`SearchGlobalVarHeader` at `0x171ff0`) sends to a getter by its
switch at `0x1706d8`. Handler 30 (`0x134570`) copies the playing
notice's request to `0x249b60` to `0x249b6c`. Flag 0 clears after
timing 21's scenes and flag 1 after timing 4's (`0x12d038` with the
table at `0x1d8858`), so both still hold when their notices play.

**The agent's return.** `35908` is the agent's greeting on a later
visit; record 309 (`35907`, check type 95, handler 58) is his first.
No condition kind reads another record's slot, so "he has been here
before" takes an event flag: 309 setting one (`+0xd8`) and being
barred by it (`+0x74`), and a copy requiring it (`+0x9c`), as the
`cut-scenes` switch does with flag 280
([`LMASTER_MOD.md`](LMASTER_MOD.md#restored-scenes)). Check type 95
(`0x140e60`) builds its request from the record's own index, and the
flag is set when `EVS::CEvsManager::exec` (`0x12ad38`) builds the
scene's job (the EVENT factory `0x12d758`), after the scan.

**Which flags are named (empirical, PAL).** 280 of the 341 flags are
named somewhere. Counted: the flag fields of every EVENT, NEWS and
MAIL record (EVENT `+0x74`, `+0x9c`, `+0xa0`, `+0xd8`; NEWS `+0x80`,
`+0xa8`; MAIL `+0x58`), every constant passed to `IsEventFlag`,
`0x1243c0`, `SetEventFlag` and `0x124448`, the facilities' mirror
(`Inst_SetEventFlag` `0x1565a0`, 2 to 113), the PR events' flags
(114 to 209, set from the cases of the jump table at `0x241620`), the
salesman's tables (`0x1d8c98`, `0x1d8cc8`: 331 to 335) and the three
tables `0x15edd8` reads (`0x1d9d10`, `0x1d9d38`, `0x1d9d48`: 232 to
240). Those are all 25 calls whose flag isn't a constant, and only
`SIMPRG.REL` refers to `EvsWork`. The 61 left are 1, 215, 216, 230,
231, 241, 248 to 251, 253, 267 to 291, 293, 296 to 304, 311 to 316,
323 to 330, and 336, which `salesman-coach` now uses. Code that
computes a flag some other way would not show in this count.

**When a flag clears (confirmed).** Each flag has a group, its row
of the 342 words at `0x1d82e0`: 4 for 323 flags, 11 for ten (217 to
220, 225, 289, 290, 295, 340, 341), 20 for eight (221 to 224, 226 to
229) and 10 for one (294). The Event module (constructor `0x6a00`,
built by `EVENT_MODULE::pSetupEventModule` `0x6988` with a timing its
sequence controller gives, stored at `+0x198`) passes its timing to
`0x12a348` from its destructor (`0x6b30`, at `0x6b94`), which clears
the player flags of that timing (`0x12d038`) and every event flag of
that group (`0x124488`).

**Mail and the Transfer List.** `35657` ("an important mail has
arrived") and `35640` ("a promising player has been put on the
Transfer List") have no trigger, and both of their English texts
are placeholders (`TEXT_MAIL_01`, `TEXT_LIST000_01`). Each has a
picture of its own in `ACROBATAPACKFILE.PAC`, drawn in every
language ([`ACROBATA_DIR.md`](ACROBATA_DIR.md)): `GM_IMPORTANT_MAIL`
(scene 494) and `EV_PICT_GOOD_LISTING` (scene 324).
**Confirmed**: the important mail's picture is live. The job class
whose method `0x136348` requests scene `0x1ee` (`TAckStream::req`
at `0x1363b0`; vtable `0x20ba80`, factory `0x136210`) is attached to
every mail a procedure registers (`0x124f50`, at `0x125054`) and by
the mail open handler (`0x131db0`, at `0x131e74`). The picture shows
in the game when such a mail arrives (Nexxus's report, 2026-12-18),
so `35657` would only say that moment again. No
code in `SIMPRG.REL` names scene 324 as a constant, NEWS pictures are
another id space (547 to 636, the table at `0x238de8`), and how the
listing picture is reached, if at all, isn't traced.

**Confirmed**: the game already tells you of `35640`'s moment, as a
mail. MAIL record 365, from the Personnel Manager (`563:20008`), is
"Look at Transfer List" (`563:11280`): "Some talented new players have
been added to the Transfer List" (`563:1376`, and the same in
Japanese). It has check type 21, timing 4 and chance 100; the MAIL scan
(`0x128bd0`) sends it through the MAIL check dispatcher (`0x13d538`, 39
types, table `0x23ae30`, type 21 at `0x23ae84`) to `0x13d298`, which
builds the Transfer List for each position 0 to 8
(`pwkTeam_GetMoveListData`, `0x25c440`, into a 40 KB stack buffer of
60 `PlPinfo` records) and queues the mail when a listed player's rank
(`PlPinfo +0x1b0`) is 11 to 13. `35640`'s Japanese ("an excellent
player seems to have been listed on the Transfer List; please check at
Personnel") is the same moment in a dialogue scene.

The Transfer List (移籍リスト) is built on the fly from the free agents and
the clubs' out-of-plan players
([`PLRESOURCESIM_FORMAT.md`](PLRESOURCESIM_FORMAT.md#which-free-agents-the-transfer-list-shows)).
Those sources change when `CComTransfer::YearStart` (`0x2295e8`) runs
`CMakeDataBase::MakeDB` (`0x223038`, through step `0x2260f0` of the
table at `0x390e00`), and whenever a player is released
(`pwkDb_addFreePlayer` `0x235f08`, five callers). None of these raises
an event itself; mail 365 reads the list as it stands.
`pwkTeam_AutoListUpPlayerCandidates` (`0x263c08`) has no caller, but it
fills the scouts' player candidates, not the Transfer List: its
siblings for managers, coaches and scouts run at year start and month
start (`0x111048`, `0x11119c` on). As a repeat of mail 365, `35640`
stays out of the `cut-scenes` switch (Nexxus's choice, 2026-12-19,
[`LMASTER_MOD.md`](LMASTER_MOD.md#restored-scenes)).

## Shared condition block

NEWS and MAIL run the same trigger checks as EVENT, in the same order and
through the same helpers, but from their own offsets. The scan loops are
`0x12c398` (NEWS, 368 records) and `0x128b78` (MAIL, 444). Each calls the
condition check, then a type-specific check, before queueing the item.

| Check | Helper | EVENT | NEWS (`0x12c220`) | MAIL (`0x128a48`) |
|---|---|---|---|---|
| timing (must equal the scan's timing) | – | `0x68` | `0x74` | `0x2c` |
| earliest season | `0x12e3b8` | `0x7c` | `0x88` | `0x38` |
| season pattern | `0x12e3e0` | `0x80` | `0x8c` | `0x3c` |
| date pattern A | `0x12e450` | `0x84` | `0x90` | `0x40` |
| date pattern B | `0x12e4b0` | `0x88` | `0x94` | `0x44` |
| once only, cooldown class | `0x12e220` | `0x70`, `0x78` | `0x7c`, `0x84` | `0x30`, `0x34` |
| condition 1 (kind, arg) | `0x123898` | `0x8c`, `0x90` | `0x98`, `0x9c` | `0x48`, `0x4c` |
| condition 2 (kind, arg) | `0x123898` | `0x94`, `0x98` | `0xa0`, `0xa4` | `0x50`, `0x54` |
| required flag | `IsEventFlag` | `0x9c`, `0xa0` | `0xa8` | `0x58` |
| forbidden flag | `0x1243c0` | `0x74` | `0x80` | none |
| extra date rule (kind, arg) | `0x12e518` | `0xa8`, `0xa4` | `0xb0`, `0xac` | none |
| chance % | `0x12e570` | `0xb0` | `0xb8` | `0x60` |

The runtime slots for once-only/cooldown are `EvsWork+0x14` (EVENT),
`+0x18` (NEWS) and `+0x1c` (MAIL), 8 bytes per record.

In MAIL, 174 of 443 records have chance 0, so the random scan can never
pick them. Other code presumably sends them directly.

## NEWS record (192 bytes)

| Offset | Type | Field | Evidence | Values |
|---|---|---|---|---|
| `0x00` | u32 | index | empirical | = record index |
| `0x04` | u32 | check type | confirmed: `0x13f3f0` switches on it (48 cases, table `0x23b000`) after the condition check; each case tests game state. Types 14 and 34/35 also read `+0x9c` / `+0xb0` | 0–47, non-zero in 196 |
| `0x08` | u32 | handler type | confirmed: `0x12c4a0` switches on `value - 1` (32 cases, table `0x2388c0`), each allocating a 0x44-byte handler. 0 gets the default handler (`0x12fb40`) | 0–32 |
| `0x0c` | u32 | content type (`Param::PlNewsContentType`) | confirmed: `0x14c1ac` copies it to `PlNewsBody+0x8`, which `pwkGenNews_SearchStockNum` (`0x245b58`) compares with a `PlNewsContentType` | 2 ×201, 3 ×105, 0 ×40, 1 ×21 |
| `0x10` | u32 | layout flag | confirmed as a boolean: `0x14d098` returns `+0x10 != 0` for the current article, and the news screen (`0x863b8`) takes a different layout path when it's set | 3 in 17 placeholder records, else 0 |
| `0x14` | u32 | picture mode | confirmed: at `0x14c1c4`, 1 picks the article picture with `+0x18`, anything else with `+0x1c` | 1 in 130 |
| `0x18` | u32 | picture selector A | confirmed: `0x14bc10` (76 cases, table `0x23c7e0`); the result goes to article `+0x134`, which `NEWS::CFactory` reads (`0x24db0`) | 0–75 |
| `0x1c` | u32 | picture selector B | confirmed: `0x12ec50` (62-entry table at `0x238de8`), result at article `+0x134` | 0–61 |
| `0x20` | u32 | ? | empirical; no traced NEWS consumer reads it | 0–14, non-zero in 204 |
| `0x24`–`0x5c` | 5 × {u32, u32, u32} | article variables 1–5: kind, arg1, arg2 | confirmed: `0x14c4d8` copies the five triplets into kind/arg1/arg2 arrays and fills variable slot *n* from triplet *n*, switching on the kind (e.g. 23) | kinds 23, 25, 26, 99, 188, 203, 257, 264–268; arg1 2/40/43/46/47; arg2 e.g. 1100, 4067–4122 |
| `0x60` | u32 | ? | empirical | 0–2, non-zero in 31 |
| `0x64` | u32 | article body (message ref) | confirmed: `0x14c388`, `lhu +0x64` → `PlNewsBody+0x18` | category always 832 |
| `0x68` | u32 | caption (message ref) | empirical: a valid message ref, but no traced code reads it | 10 records (44–53), category 833, e.g. `Clear skies over {var:1:8}` |
| `0x6c` | u32 | headline (message ref) | confirmed: `0x14c394`, `lhu +0x6c` → `PlNewsBody+0x16` | category always 833 |
| `0x70` | s16 | ? | confirmed copied: `0x14c194` stores it at `PlNewsBody+0x10`; meaning unknown | 0, 4 ×20, 6 ×5 |
| `0x74` | s32 | timing | see the condition block | 4 ×237, -1 ×55, 0 ×40, 9 ×32, 21 ×3 |
| `0x78` | u32 | weight | confirmed (`0x12b0b8`); its low byte is also copied to `PlNewsBody+0x4` (`0x14c1a0`) | 100 ×164, 200 ×57, 140, 220, 180, … |
| `0x7c`–`0xb8` | – | condition block | see above | `0x80` and `0xb4` are 0 in every record |

`0x14c0b0` builds a `Param::PlNewsBody` (at article `+0xc`) from the record.
It takes the message categories from a table at `0x1d9b10` (`50833`,
`50832`, ...) rather than from the record. `50832`/`50833` have the same
ids as `832`/`833`, but their text only lists each message's variables
(`W{var:1:3}{var:1:3}`), which the game uses to build variable lists. The
readable text is in `832`/`833`. 42 records (1–31, 307 and 331–340, in
the English text) have a label as the body (`TEXT_NP_MONTH_00`,
`TEXT_NP_OFF_00`, …). Records 1–31 also have the headline `Dummy` and
record 331 has `DUMMY`; the other 10 have real headlines. The game probably fills the bodies in from
code.

`+0xb0` has a second use: besides the date rule, check types 34/35 and the
functions at `0x12fe20`, `0x130390`, `0x130960`, `0x130a50` and `0x15ec68`
read it.

## MAIL record (112 bytes)

| Offset | Type | Field | Evidence | Values |
|---|---|---|---|---|
| `0x00` | u32 | index | empirical | = record index |
| `0x04` | u32 | check type | confirmed: `0x13d538` switches on it (39 cases, table `0x23ae30`) after the condition check | 0–38, non-zero in 39 |
| `0x08` | u32 | handler type | confirmed: `0x128c48` switches on `value - 1` (11 cases, table `0x2386d0`) when the mail is processed | 0–11, non-zero in 40 |
| `0x0c` | u32 | direction | empirical: 2 marks mail the player sends (sender `{var:1:7}`, recipient a manager); 1 is received mail | 1 ×411, 2 ×32 |
| `0x10` | u32 | sender (message ref) | confirmed: `0x156da0` returns `lhu +0x10` of the current mail (MAIL getter `0x128e78`) | category 563, ids 20001–20019 (e.g. `Youth team Manager`, or `{var:1:101}`) |
| `0x14` | u32 | recipient (message ref) | confirmed: `0x156dd0`, `lhu +0x14` | category 563, ids 20001–20008, 3 distinct (mostly 20001 = `{var:1:7}`, the player) |
| `0x18` | u32 | open handler | confirmed: when non-zero, `0x128de8` creates a 0xc8-byte object (`0x131db0`, which reads the subject and body) | 1 ×257 |
| `0x1c` | u32 | question | confirmed: at `0x124fbc`, when non-zero the mail asks a yes/no question. The value (clamped to 0–4) indexes a table at `0x238678` of message refs `3000:2`–`3000:5`: "Make an offer?", "Accept the offer?", "Send a reply?", "Continue negotiations?" | 1 ×16 (player search reports) |
| `0x20` | u32 | subject (message ref) | confirmed: `0x156d70`, `lhu +0x20` | category 563, ids 11000–11309 |
| `0x24` | u32 | body (message ref) | confirmed: `0x156d40`, `lhu +0x24` | category 563, ids 1000–1442 |
| `0x28` | u32 | sender group | copied to the mail object's `+0x14` (`0x156c68`); empirical: groups mail by department (1 accounts, 2 facilities, 3 personnel/sales, 4 PR/sponsor, 5 secretary/other) | 0–5 |
| `0x2c` | s32 | timing | see the condition block | 4 ×386, 0 ×41, -1 ×10, 2 ×6 |
| `0x30`–`0x58` | – | condition block | see above | `0x54` is 0 in every record |
| `0x5c` | u32 | weight | confirmed (`0x12b0b8`) | 100 in every record |
| `0x60` | u32 | chance % | see the condition block | 100 ×269, 0 ×174 |

As with NEWS, `50563` is the variable-list companion of `563`. Every MAIL
column that holds data has a name.

## Still unknown

- Names for the 170 condition kinds (jump table `0x237df0`; kind 6 is
  your club rank, [above](#trigger-conditions-checkcondition-at-0x12d530)) and the 80
  handler types (`0x238a40`). The timings and the effect kinds are
  decoded above.
- Which handler types consume `effect1_value` directly, and so what
  kinds 9/16/18/19 mean.
- What EVENT `+0x0c`, `+0x1c`, `+0xdc` and the five triplets at
  `+0x24`–`+0x5c` are. They aren't read through the getter in the
  functions traced so far; the 32-byte unaligned copies of
  `+0x00`–`+0x1f` (e.g. at `0x13578c`) are a lead. The triplets may be variable specs like
  NEWS's (same offsets, same arg1 values 2/46/47); their third value
  also matches speaker-name ids used in `ESC 0xC1` (e.g. 3110).
- The meaning of `date[2]` and `date[3]` in the date struct.
- How the 48×21 pattern table is laid out.
- NEWS `+0x20`, `+0x60` and `+0x70`; the NEWS/MAIL check types, handler
  types and article-variable kinds; and why no code reads NEWS `+0x68`
  (caption).
- What sets the season-result handlers' `+0x1c` (the schedule UID),
  `+0x24` and `+0x28`.
- Whether any of the 32 unreferenced dialogue categories is reached by an
  arithmetic category (base + offset), which the immediate/data search
  can't see.
- For the cut scenes still to restore
  ([The moments of the cut scenes](#the-moments-of-the-cut-scenes)):
  what reaches `EV_PICT_GOOD_LISTING`.
- Which turns run an Event module of timing 4, and so clear group 4.
  If every turn start did, the salesman's follow-ups (timing 4) would
  lose their flags (331 to 335, group 4) before the week's matches
  read them, and their `EndSales` 8 turns later would have nothing
  to clear.
- Whether the cut notices for two or three injured players fit their
  window with three long names and injuries (not yet seen in the
  game).
- What player flags 2 to 8 and 11 and 12 mean (2 is read by condition
  kind 55; 11 and 12 are never set).
- What PAL's records 352 and 353 are for, and why the Japanese disc holds
  them as inactive stubs (see the Japanese release note at the start of this file). The English
  dialogue says that a player is loaned out from today (352) or has
  just got back from loan (353).

## Checking the claims

`evsdatabin.py` has no `info` command. It stops with an error if a file
isn't a whole number of records. The record counts and value ranges
above come from its CSV. Columns that are 0 in every record are left out
unless you pass `--all`; columns without a name are called by offset
(`u_0c`). `--text` adds the message
text of every reference, in the language `--lang` picks (default 1,
English; 2 is French, see [`MBB_FORMAT.md`](MBB_FORMAT.md#languages)).
Write the CSV outside the repo.

```bash
python SRC/evsdatabin.py DAT/EVENT/EVSDATABIN_EVENT.BIN out/events.csv   # named EVENT columns
python SRC/evsdatabin.py DAT/EVENT/EVSDATABIN_NEWS.BIN  out/news.csv --text DAT/MESSAGE/MES.PAC
python SRC/evsdatabin.py DAT/EVENT/EVSDATABIN_MAIL.BIN  out/mail.csv --text DAT/MESSAGE/MES.PAC --lang 2
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x12b0b8 40 --sles ISO/SLES_541.51   # the weight getter
```
