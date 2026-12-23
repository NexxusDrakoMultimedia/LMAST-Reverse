<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (C) 2026 Nexxus Drako Multimedia -->

# Community legends

The members of the LMAST Discord community who become legends in the
player editor, for LMASTER 1.0.0 (Nexxus's idea, 2026-12-03). Each one
takes one of the 22 *Captain Tsubasa* rows (78 to 99): you give a new
player the member's name in Player Edit and he is built from that row's
template. Nexxus picks the members (Nexxus's choice, 2026-12-04). How a
name picks a legend is in
[`PLAYER_EDITOR.md`](DOC/PLAYER_EDITOR.md#the-legends); the rows as the
retail disc has them are in [`LEGEND_LIST.md`](DOC/LEGEND_LIST.md#the-list).
The TODO task is under [the LMASTER Mod](TODO.md#the-lmaster-mod).

No tool reads this file yet. Rules each entry must meet before it goes
on a disc:

- The member has agreed to be in the game under the name listed.
- Each name a player can type is at most 19 characters (the name field
  holds 19, and the match compares the first 19), written in lower
  case, using only letters the European font has (cp850). A row has
  three strings (messages 2000:9000 to 9299): a surname, a full name and
  a third spelling, which can be the member's Discord name.
- The five European languages share the strings. The Japanese release
  needs a katakana name too.
- The position fits the row's template. Positions match by group (GK;
  DF; MF, LWB to OM; FW), so an MF member takes a row whose template
  plays in midfield: rows 78, 83, 88 to 94 or 99, and a GK one of
  rows 79 to 82.

## Members

| Discord name | Legend's name | Strings (surname, full name, third) | Position | Row | Agreed |
|---|---|---|---|---|---|
| Cloughie | Luís A. Cardoso | `"cardoso"`, `"luís a. cardoso"`, `"cloughie"` | MF | 78 | yes, implicitly, by Discord DM (Nexxus's report, 2026-12-13) |
| Nexxus Drako | Vyktory Drake | `"drake"`, `"vyktory drake"`, `"nexxus drako"` | GK | 79 | yes (Nexxus's own entry, 2026-12-13) |
| Nexxus Drako | Jarlu Drako | `"jarlu drako"` | MF | 88 | yes (Nexxus's own entry, 2026-12-23) |
| Nexxus Drako | Celeste Drako | `"celeste drako"` | MF | 90 | yes (Nexxus's own entry, 2026-12-23) |
| Nexxus Drako | Vega Drako | `"vega drako"` | MF | 91 | yes (Nexxus's own entry, 2026-12-23) |
| Nexxus Drako | Zyvir Drako | `"zyvir drako"` | MF | 94 | yes (Nexxus's own entry, 2026-12-23) |
| Nexxus Drako | Zeta Drako | `"zeta drako"` | FW | 95 | yes (Nexxus's own entry, 2026-12-23) |

An open call for members is posted on the LMAST Discord (Nexxus's
report, 2026-12-13). A member's implicit yes, such as a reply by
Discord DM, is enough (Nexxus's choice, 2026-12-13). The rows no
member takes by 1.0.0 get fictional, masculine names that Nexxus
writes from their own characters and the Nexxus Drako universe
(Nexxus's choice, 2026-12-13), so no *Captain Tsubasa* name
stays on the disc.

Each member takes the first free row whose template fits their
position (Nexxus's choice, 2026-12-13): row 78 (Oliver Atton, an OM)
and row 79 (Benjamin Price, a GK) on the retail disc.

The five Drako legends are Nexxus's own, limited to names that could
be a man's or either (Nexxus's choices, 2026-12-23 and 24). Their rows
were drawn at random, mostly in midfield. Nexxus's own entries always
leave the community at least three free rows in each group: GK, DF, MF
and FW. Rows already taken, Vyktory Drake's and Cloughie's included,
don't count towards the three (Nexxus's choice, 2026-12-24).

Each of the five has one string, the first name and surname, and no
surname or third spelling: the first match wins, so a shared `"drako"`
would only ever give one of them. When the names go on a disc, that
string fills all three of the row's messages.

Free for the community, 15 rows:

| Position | Free rows |
|---|---|
| GK | 80, 81, 82 |
| DF | 84, 85, 86, 87 |
| MF | 83, 89, 92, 93, 99 |
| FW | 96, 97, 98 |

Cloughie's full name, Luís Alberto Cardoso, is 20 characters, one over
the limit, so the legend's full name is Luís A. Cardoso (Nexxus's
choice, 2026-12-13). The game's name keyboard, the same on every name
screen, has the small í on its Special page and the full stop on its
Normal page, so the name can be typed as written (Nexxus's report,
2026-12-13). The í must be typed small: the game lower-cases only A–Z
before matching (the keyboard and the lower-casing are in
[`PLAYER_EDITOR.md`](DOC/PLAYER_EDITOR.md#how-a-name-is-matched)).
