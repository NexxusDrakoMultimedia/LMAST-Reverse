<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Main sponsor negotiation: a feature PAL cut

In the Japanese release the season's Sponsor screen lets you negotiate
with a main sponsor candidate: you name a fee, and the sponsor accepts
or refuses. PAL only offers to sign each candidate at its listed fee.
The negotiation is still in the PAL game. Its text is translated and its
code is compiled in. One check switches it off: a function that returns
0. This doc traces the feature and describes `patch_disc.py --mod
sponsor-negotiation` (also the flag `--sponsor-negotiation`), which
turns it back on. The switch is in the `restorations` group, so every
edition of the LMASTER Mod has it
([`LMASTER_MOD.md`](LMASTER_MOD.md#the-switch-levels)). On a Japanese
disc it does nothing, because that release negotiates already
([`JAPANESE_RELEASE.md`](JAPANESE_RELEASE.md)).

The Japanese release's check has been compared with the rebuilt one: it
is the same loop (see [The restored check](#the-restored-check)).

## The text

Message category 950 (`MESSAGE/MES.PAC`, `950_<lang>.mbb`) is the Sponsor
screen's. The negotiation lines are present in Japanese and in every PAL
language:

| Id | English | Shown by the PAL code |
|---|---|---|
| 61 | "Negotiation" (Japanese: remaining negotiations) | not found in the screen's code |
| 63 | "Bid" (Japanese: negotiated amount) | not found in the screen's code |
| 110 | "Let's negotiate with the main sponsor candidate first." (Japanese: choose a company to sign **or negotiate with**) | `0xc6580` |
| 120 | "Do you want to negotiate with {sponsor}?" | `0xc66ac`, state 0xb |
| 121 | "Set up contract money." | `0xc6798` |
| 122 | "Negotiation successful." | `0xc69d8` |
| 123 | "Negotiation successful; the terms of the contract have changed" | no call found |
| 124 | "Unfortunately negotiations have broken down. {sponsor} cannot do a deal for the season now." | `0xc6a04` |

Only 110 mentions negotiating. The sub-sponsor (111) and supplier (112)
lines only ask you to sign. That matches the code: the check is called
only in the main sponsor part of the screen.

## Confirmed from the game code

All addresses are `SIMPRG.REL`. The Sponsor module (55) is
`SPONSOR_MODULE::pSetupSponsorModule` (`0x39ea0`). It builds the screen
object, `0x13a0` bytes from `FcEuroCalloc` (called at `0x3a004`), with
constructor `0xc4900`. The screen is a state machine on `this+0x240`. It
shows its text through `0xc9288(this, id)` after `SetCategory(950)`
(`0xc9220`).

| Address | Symbol / role | What it shows |
|---|---|---|
| `0xc5ca0` | negotiation check (no symbol) | the stub `jr $ra; move $v0, $zero`: always 0 |
| `0xc6634` | state 8/9, main sponsor list, on a pick | calls `0xc5ca0(this, id at +0x1054)`. 1: state 0xb, or message 160 if the list (`+0x898`) has fewer than 2 entries. Otherwise state 0x17 |
| `0xc66ac` | state 0xb | asks message 120 (yes/no), then state 0xc |
| `0xc6744`-`0xc67cc` | state 0xc, Yes | opens a `WP::CMoney` input (`MakeList`) starting at the candidate's fee (`+0x119c`, ×100) and shows message 121 |
| `0xc68d4`-`0xc6944` | state 0xe, input confirmed | `GetInputValue` to `+0x378`. A bid equal to the listed fee skips the judgement (branch to `0xc82b8`, not traced further). Otherwise `0xc5c58` notes the sponsor, then state 0x10 and `0xc8ee0` |
| `0xc5c58` | note a negotiation | writes the sponsor id into the first free word of a 20-word list at `this+0x12f0`. In PAL nothing else reads this list |
| `0xc62d8` | screen setup | clears the 20 words of the list |
| `0xc8ee0` | judge the bid | `0x16aa98(id, fee × 100, bid)`. The result goes to `+0x2f4`. On success `0x16a9e0(id, bid / 100, term)`, on failure `0x16a980(id)` |
| `0x16aa98` | acceptance test | reads the sponsor's database record (`plSponsor_GetDb`, `0x160dc0`; [`ECONOMY.md`](ECONOMY.md#sponsors)) and the town's economy (`pwkTown_Keiki`). It picks a factor from the byte table at `0x1dad80` and the float table at `0x1dada8`, and accepts if bid ≤ fee × factor. No random numbers ([below](#how-much-a-sponsor-accepts)) |
| `0x16aa58` | factor column | returns byte `0x1dad80`[record `+0x38` × 5 + economy]; 2 if `+0x38` isn't 0–6 or the economy isn't 0–4 |
| `0x16a9e0` | accept | writes the new fee (`+0xc`) and term (`+5`) into the sponsor's candidate entry (list at `0x1da918`) |
| `0x16a980` | refuse | clears the sponsor's candidate entry, so it leaves the list for the season |
| `0xc69c4`-`0xc6a3c` | state 0x11 | message 122 and sound 0xd on success, 124 and sound 0xc on failure |
| `0xc6ab0`-`0xc6bd8` | states 0x15, 0x16 | rebuild the candidate list (`0xc9830`). After a success, go to the contract question (state 0x17, message 150). After a failure, go back to the list (state 9) |
| `0xc6ea8`, `0xc7668` | sub-sponsor and supplier parts | states 0x1c and 0x29 onward. They never call `0xc5ca0` |

So everything after the check works as it did in Japan. Only the check's
body is gone.

## How much a sponsor accepts

**Confirmed** (`0x16aa98`, `0x16aa58`): a bid is accepted when it is at
most the listed fee × a factor between 1.0 and 1.8. The factor comes
from the sponsor's size and operation, the two ratings the Sponsor
screen shows for a company (from Tiny to Huge, and from very bad to
very good; Nexxus's report), and the economy
(`pwkTown_Keiki`, 0–4; 0 is the boom, where fees are 1.25 times the
base, and 4 the slump, 0.75 times, see
[`ECONOMY.md`](ECONOMY.md#sponsors)):

```text
column = byte table 0x1dad80 [operation, record +0x38] [economy]
factor = float table 0x1dada8 [size, record +0x8] [column]
accept if bid <= listed fee × factor
```

The float table, 7 rows by size and 5 columns (an eighth row is all
zero and unused). Size 0, the biggest companies, is the most generous:

| Size (`+0x8`) | Column 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 0 | 1.8 | 1.6 | 1.5 | 1.4 | 1.3 |
| 1 | 1.6 | 1.5 | 1.4 | 1.3 | 1.2 |
| 2 | 1.5 | 1.4 | 1.3 | 1.3 | 1.2 |
| 3 | 1.5 | 1.4 | 1.3 | 1.2 | 1.2 |
| 4 | 1.4 | 1.4 | 1.3 | 1.2 | 1.1 |
| 5 | 1.4 | 1.3 | 1.2 | 1.1 | 1.1 |
| 6 | 1.3 | 1.3 | 1.2 | 1.1 | 1.0 |

The byte table picks the column by operation (rows) and the economy
(columns, boom to slump):

| Operation (`+0x38`) | Boom | 1 | 2 | 3 | Slump |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 1 | 1 |
| 1 | 1 | 1 | 1 | 1 | 1 |
| 2 | 1 | 2 | 2 | 2 | 3 |
| 3 | 0 | 1 | 2 | 3 | 4 |
| 4 | 2 | 2 | 2 | 2 | 2 |
| 5 | 3 | 3 | 3 | 3 | 3 |
| 6 | 3 | 3 | 3 | 4 | 4 |

**Empirical** (all 212 records), checked against each company's
description (message 950:1000 + id) and its main sponsor fee
(`+0x14`):

| Value | Size (`+0x8`): records, fee range (stored) | Operation (`+0x38`): records, description |
|---|---|---|
| 0 | 19, 1,050,000–2,700,000 | 22, "Extremely good" or "Excellent performance" |
| 1 | 27, 450,000–900,000 | 27, "Good performance" |
| 2 | 36, 210,000–501,000 | 35, "Performance swayed by market" |
| 3 | 31, 195,000–270,000 | 36, "Affected by state of market" |
| 4 | 34, 90,000–207,000 | 36, "Stable performance" |
| 5 | 34, 30,000–135,000 | 40, "No longer in its prime. Poor performance" |
| 6 | 31, 0–90,000 | 16, "In slump due to competition" |

**The Sponsor screen's "Operation"** (**confirmed**, `SIMPRG.REL
0xc2600`): the screen does not name the rating. It calls `0x16aa58`
with the rating it copied (`+0x1264` of its own work) and shows
message 950:450 plus the column it returns: 0 "Very Good", 1 "Good",
2 "Standard", 3 "Bad", 4 "Very Bad". So the word follows the economy
for operations 0, 2, 3 and 6, and a poor company (5) is "Bad" in every
economy (seen in PCSX2 with `sponsor-eras`, Nexxus's report,
2026-12-05, [`LMASTER_MOD.md`](LMASTER_MOD.md#sponsor-eras)). The
"Capacity" line is messages 420 to 426, "Huge" to "Tiny", for sizes
0 to 6 (Africmap Airways, size 5, shows "Very small").

So a company "affected by the state of the market" (3) follows the
economy all the way, one "swayed by the market" (2) partly; good,
stable and poor ones ignore it; excellent ones get less generous in a
slump and slumping ones get stingier. The best case, a huge company
with excellent operation in a boom, takes up to 1.8 times its fee; the
worst, a tiny one that is slumping or market-bound in a slump, not a
penny over.

The LMASTER Mod's `sponsor-eras` changes the operation rating every
three seasons, one step at a time, and drops the sentences that name it
from the descriptions ([`LMASTER_MOD.md`](LMASTER_MOD.md#sponsor-eras)).

Africmap Airways (record 170, the first main sponsor of a new career)
is size 5, operation 3: it accepts up to 1.4 times its fee in a boom,
1.3, 1.2, then 1.1 in the two worst economies. The test below fits: a
bid 11% over was accepted, so the economy was one of the first three.

## The restored check

**Confirmed** from the Japanese overlay (`ISO_JP/DLL/SIMPRG.REL`): its
check, at `0xc4b70`, is called from the same place in the main sponsor
list (`0xc551c`, passing the screen and the id at `+0x1054`). It walks
the 20-word list at `this+0x12f0` and returns 0 when the sponsor id is
already in it, otherwise 1. The same list is what `0xc5c58` fills in
PAL. So the Japanese check itself has no other condition: it only
stops a second negotiation with the same sponsor.

The patch makes PAL's `0xc5ca0` do the same. You can negotiate once with
each main sponsor candidate per Sponsor screen. After a success, picking
the sponsor again goes to the contract question at the agreed fee. After
a failure the sponsor is gone from the list.

`0xc5ca0` has room for only two instructions. It becomes a branch to
`0xd3748`, an unreferenced `CStaffContractWindow` method: 24 words, with
no call, branch, pointer or relocation pointing to it. The loop goes
there. The overlay is relocated when it loads, so the new code uses only
branches, and neither spot holds a relocation site that the loader would
patch over.

| Address | New code |
|---|---|
| `0xc5ca0` | `b 0xd3748` / `addiu $v1, $a0, 0x12f0` |
| `0xd3748` | `addiu $t0, $a0, 0x1340` (end of the list) |
| `0xd374c` | `lw $v0, ($v1)` |
| `0xd3750` | `beq $v0, $a1, 0xd3768` (already negotiated) / `addiu $v1, $v1, 4` |
| `0xd3758` | `bne $v1, $t0, 0xd374c` / `nop` |
| `0xd3760` | `jr $ra` / `addiu $v0, $zero, 1` |
| `0xd3768` | `jr $ra` / `move $v0, $zero` |

That's 12 words in all. The rest of the old method at `0xd3770` is left
as it was.

```bash
python SRC/patch_disc.py patch disc.iso nego.iso --mod sponsor-negotiation
```

## Rounding the fees

The "Bid" input moves in steps of £10,000 (€10,000). **Confirmed:**
the screen fills the input's definition at `0xca12c`–`0xca138`: steps
of 40,000, 60,000 and 30,000 in the stored unit (euro, pound, yen; £1
and €1 are 6 and 4 stored), a maximum of 300,000,000 and a start of
3,000,000. A candidate's fee is the sponsor's fee × the economy's
factor ([`ECONOMY.md`](ECONOMY.md#sponsors)), so it is often not a
whole step: £1,350,000 × 1.1 is £1,485,000, and the last £5,000 can't
be bid away. Over the 210 sponsors with a fee and the five economies,
444 of 1,050 main sponsor fees and 790 of 1,050 sub-sponsor and
supplier fees are off the £10,000 step (**empirical**, the factors
and the table read from the overlay).

`--mod sponsor-rounding` (group `club-fixes`, so in every edition)
rounds every candidate's fee, kit suppliers' included, to the nearest
£20,000 (€30,000), half
up, when the candidate list is built (Nexxus's request, 2026-12-05).
£20,000 is a whole step in pounds, euros and yen alike (Nexxus's
choice: £10,000 is €15,000, which the euro input can't reach). No fee
moves more than £10,000; 726 of the 1,050 main sponsor fees, 895 of the
1,025 sub-sponsor fees and 17 of the 25 supplier fees change
(**empirical**, the records and factors read from the overlay). Three
functions set the fee: `0x1690a0` (main sponsor, record `+0x14`) and
`0x1691a8` (sub-sponsors, `+0x18`), the same code `0x108` apart, and
`0x1692b0` (kit suppliers, `+0x18`), which is laid out differently
(below; [`ECONOMY.md`](ECONOMY.md#how-many-candidates-and-which)).
Until 2026-12-05 the switch left the suppliers' function alone, so
supplier fees were not rounded (Nexxus: they should have been). Each converts
the record's fee to a float with a path for negative values that no
fee takes. That path goes, and its words hold the rounding, reached by
a branch placed after the fee has been multiplied and cut to an
integer (`0x176eb0`):

| Address (main; other + `0x108`) | New code |
|---|---|
| `0x1690c0`–`0x1690d0` | `move $s2, $a0` / `mtc1 $v0, $f12` / `nop` / `b 0x1690f8` / `cvt.s.w $f12, $f12` (the old positive path) |
| `0x1690d4` | `addiu $v0, $v0, 600` |
| `0x1690d8` | `addiu $at, $zero, 1200` (£20,000 in hundredths of the stored unit) |
| `0x1690dc` | `divu $v0, $at` |
| `0x1690e0` | `addiu $v1, $zero, 0x18` (the word the branch below replaced) |
| `0x1690e4`–`0x1690f0` | `mflo $v0` / `nop` / `b 0x169138` / `mult $v0, $v0, $at` |
| `0x169130` | `b 0x1690d4` (was `addiu $v1, $zero, 0x18`; its delay slot, the `lui` at `0x169134`, runs as before) |

The kit suppliers' function multiplies in single floats, with its own
factor table (`0x1dace0`, the same 1.25 to 0.75), takes the integer fee
into `$v1` with `mfc1` at `0x169348`, and masks it to 16 bits
(`andi $v1, $v1, 0xffff` at `0x169358`) before storing it. Its
negative path (`0x1692d4`–`0x169308`) holds the rounding the same way,
but the branch goes on the `mfc1`, not the word after: that word,
`addiu $v0, $zero, 0x18`, is read by the `mult $s1, $s1, $v0` in its
delay slot, so it stays as the branch's delay slot and the `mfc1`
moves into the rounding. Supplier fees are 0 to 45,000 (× 1.25), so a
rounded fee (56,400 at most) still fits the mask:

| Address | New code |
|---|---|
| `0x1692d4`–`0x1692e4` | `move $s2, $a0` / `mtc1 $v0, $f20` / `nop` / `b 0x16930c` / `cvt.s.w $f20, $f20` (the old positive path) |
| `0x1692e8` | `mfc1 $v1, $f1` (moved from `0x169348`) |
| `0x1692ec`–`0x1692f4` | `addiu $at, $zero, 1200` / `addiu $v1, $v1, 600` / `divu $v1, $at` |
| `0x1692f8`–`0x169308` | `nop` / `mflo $v1` / `nop` / `b 0x169350` / `mult $v1, $v1, $at` |
| `0x169348` | `b 0x1692e8` (was `mfc1 $v1, $f1`; its delay slot, `addiu $v0, $zero, 0x18`, runs as before) |

Fourteen words in each function, branches only, no relocation sites.
The fee is stored at the candidate's `+0xc` as before, so the Sponsor
screen shows the rounded fee, signing pays it and a negotiation starts
from it. Candidates already in a
saved list keep their fees until the list is next built. On the
Japanese release the three runs are at `0x167140`, `0x167248` and
`0x167354` (the supplier branch at `0x1673c8`), identical.

```bash
python SRC/patch_disc.py patch disc.iso round.iso --mod sponsor-rounding
```

## Tested in PCSX2

On the skip-tutorial disc with `--sponsor-negotiation`, at the first
Sponsor screen of a new career (2006-2007, week 1), picking the main
sponsor candidate Africmap Airways (£1,350,000, 1 year) asked "Do you
want to negotiate with Africmap Airways." (message 120). Yes opened the
"Bid" money input, starting at the listed fee, with "Set up contract
money." (121). Before the patch, the same pick goes straight to the
contract question. A bid of £1,500,000 (11% over the fee) was accepted,
and the screen went on to ask whether to sign Africmap Airways as main
sponsor (state 0x17; Nexxus's report). The signed contract pays the
negotiated fee, not the listed one (Nexxus's report). After a reload, a
higher bid was refused: a "Broken Down" banner and "Unfortunately
negotiations have broken down. Africmap Airways cannot do a deal for the
season now." (message 124). The refused sponsors left the list. With
only Yogurens Milk (£1,000,000) left, picking it gave message 160 ("You
currently have only one sponsor. Proceed with contract...") and no
negotiation, as the `+0x898 < 2` test at `0xc6648` says. A negotiation
can't cost the club its last main sponsor candidate.

`sponsor-rounding` at £20,000 works on `LMAST-test-alltests.iso`
(LMASTER max with the candidate switches, built 2026-12-05; Nexxus's
report, 2026-12-05). That disc was built before the kit suppliers'
rounding was added, so it covers the main sponsor and sub-sponsor
fees. The kit suppliers' fees are whole £20,000s too (Nexxus's report, LMASTER Mod 0.9.0 max, 2026-12-14).

## Still unknown

- Whether the "Bid" input steps from the fee it starts at or by its
  digits.
- Whether the kit suppliers' fees show rounded in the game
  ([`TESTING.md`](../TESTING.md#fixes-and-stadiums)).
- Where messages 61 and 63 show, if anywhere. Neither Sponsor screen
  passes 61 or 63 as a message id: the Japanese overlay's screen
  (SIMPRG.REL `0xc2000`–`0xcb000`) holds 61 only as screen state
  numbers and 63 only as a resource id (`0xc9d6c`), and the Japanese
  check keeps no count. They may be layout text in the screen's CSE
  file, or unused. Either way the Japanese release has no limit on
  negotiations beyond one per sponsor in the code traced.
- What else the size and operation do beyond the acceptance factor
  and the Sponsor screen's two lines; the size's line was not traced
  in the code (the message ids match it).
- Message 123 (success with a changed term) has no caller.
- The "Remaining 1" line on the sponsor panel (seen in the test above) is
  probably message 60, remaining contract slots (1 for the main sponsor),
  not 61. It hasn't been traced in the code.

## Checking the claims

```bash
python SRC/mbb.py dump DAT/MESSAGE/MES.PAC --cat 950 --lang 1
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0xc6630 4 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0xc8ee0 58 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x16aa58 60 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO_JP/DLL/SIMPRG.REL 0xc4b70 12 --sles ISO_JP/SLPM_663.16
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0xca0e4 24 --sles ISO/SLES_541.51
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x1690a0 66 --sles ISO/SLES_541.51
python SRC/snr2.py relocs ISO/DLL/SIMPRG.REL 0x1690a0 0x1692b0
python SRC/snr2.py dis ISO/DLL/SIMPRG.REL 0x1692b0 72 --sles ISO/SLES_541.51
python SRC/snr2.py relocs ISO/DLL/SIMPRG.REL 0x1692d0 0x169360
```
