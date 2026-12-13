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
  plays in midfield: rows 78, 88, 90, 91, 92, 93, 94 or 99, and a GK
  one of rows 79 to 82.

## Members

| Discord name | Legend's name | Strings (surname, full name, third) | Position | Row | Agreed |
|---|---|---|---|---|---|
| Cloughie | Luís A. Cardoso | `"cardoso"`, `"luís a. cardoso"`, `"cloughie"` | MF | 78 | yes, implicitly, by Discord DM (Nexxus's report, 2026-12-13) |
| Nexxus Drako | Vyktory Drake | `"drake"`, `"vyktory drake"`, `"nexxus drako"` | GK | 79 | yes (Nexxus's own entry, 2026-12-13) |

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

Cloughie's full name, Luís Alberto Cardoso, is 20 characters, one over
the limit, so the legend's full name is Luís A. Cardoso (Nexxus's
choice, 2026-12-13). The game's name keyboard, the same on every name
screen, has the small í on its Special page and the full stop on its
Normal page, so the name can be typed as written (Nexxus's report,
2026-12-13). The í must be typed small: the game lower-cases only A–Z
before matching (the keyboard and the lower-casing are in
[`PLAYER_EDITOR.md`](DOC/PLAYER_EDITOR.md#how-a-name-is-matched)).
