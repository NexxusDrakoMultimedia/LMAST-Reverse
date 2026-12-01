# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Player database reader (PBDATA_EU.PAC / PBDATA_JP.PAC) for Let's Make a
Soccer Team! (PS2).

A BINPAC of 4 entries (see DOC/PBDATA_FORMAT.md):

  0  46-byte header: record counts (27,950 players, 3,000 managers and
     coaches, 1,000 scouts) and record sizes (98, 81, 71 bytes)
  1  the records, players then managers then scouts. Each record is a
     fixed-size, MSB-first bit stream: a char[19] name, then bit fields
  2  27,950 u16: the player ids, players 0-25,590 sorted by rank (highest
     first), main position and nationality, then the rest in order.
     serchPinfo (0x20d470) searches it, e.g. for national call-ups
  3  27,950 u16, entry 2's inverse: each player's place in that ranking,
     which getPinfoRank uses as the rank for players below id 0x63f7

Database ids: players 0-27,949, managers from 0x6d2e (27,950), scouts from
0x78e6 (30,950). Ids from 0x7cce (31,950) are edit-mode players.
PBDATA_JP.PAC on the European disc has an empty entry 1.

Confirmed from SLES_541.51: plBp_Create's caller (0x11034c) passes the
entries in order, PlBpinfoTask::initBpmaster (0x20da58) reads the header,
getPbase/getMbase/getSbase (0x20c700, 0x20c808, 0x20c9b8) seek to a
record, PlBitsClass::readBits (0x20bd28) reads MSB first, and
plBits_DecPlPbaseEx/MbaseEx/SbaseEx (0x2e8568, 0x2e8a70, 0x2e8ec8) give
every field's width, order and adjustment. Field names come from the
functions that read them (plPinfo_IsForeigner, plPinfo_IsEU,
plPinfo_IsSkill, getPinfoRank, getPinfoApos0, pwkTeam_SetUnumberOpinfo)
and from the developers' player, manager and scout editors in DEBUGPRG.REL,
which label the 64 player abilities ({label, number} table at 0x11128),
the 48 manager and 45 scout abilities (0x103d8, 0x13240) and most fields.
The kit style at +0x57-+0x5d (sleeves, wristband, gloves, goalkeeper's
gloves and pants, boots) is named from the game's own Dressing and GK
Style labels: GAMEPRG.REL 0x1e468 copies it to the player model, which
clamps each byte (set_player_uniform_style_info, 0x2cd9c8); `info` flags
values above those limits. The rest are the developers' own names, from the
field table at 0x53dfe8 (players), 0x53fdd8 (managers) and 0x53f900
(scouts): {offset, kind, name, setter, getter, min, max, ?, count, ...},
0x2c bytes a row. Every field has a name now. An unknown one would be
called f_<offset> (edit_spec treats those as read-only).

The player detail screen's 14 bars (SPEED ... MARK, or SAVIN ... JUMP for
goalkeepers) are averages of the first 33 abilities (ConvertPlayer_Bar,
0x285380); `show` and `csv` compute them from the database values. `show`
also names the play styles (+0x5e, message 1:150 + style, AddPlate_
PLAYSTYLE 0x289e50) and the 64 abilities. Most ability names come from
Virtua Pro Football, which uses the same engine; the doc says which. For
staff it names the job, abilities, attack patterns, formations and the
scouts' special searches.

Usage:
    python pbdata.py info <PBDATA_*.PAC> ...                         # layout checks + counts
    python pbdata.py list <PBDATA.PAC> [players|managers|scouts] [--find TEXT] [--mes MES.PAC]
    python pbdata.py show <PBDATA.PAC> <id> ... [--mes MES.PAC]      # every field of some records
    python pbdata.py csv  <PBDATA.PAC> <players|managers|scouts> <out.csv>
    python pbdata.py roundtrip <PBDATA_*.PAC> ... [--sles SLES_541.51]  # re-encode everything, !! if not identical
    python pbdata.py set    <in.PAC> <out.PAC> <id> <field>=<value> ... [<id> <field>=<value> ...] [--sles <SLES> <out SLES>]
    python pbdata.py import <in.PAC> <out.PAC> <players|managers|scouts> <edited.csv> [--sles <SLES> <out SLES>]

Writing: records are re-encoded bit for bit (every record on the disc
round-trips) and entry 1 is patched in a copy of the pack; nothing else
moves. Values are given as shown (age=30, height=185, ability.15=99,
req_status=15000, position.0=3), names up to 18 characters (name=J.Smith).
`import` takes a CSV from `csv`, edited in a spreadsheet, and writes only
the values that changed; the bar columns are derived and ignored.

Rank, main position (position.0) and nationality of players 0-25,590 only
take effect with --sles: it re-sorts entries 2 and 3 and writes a copy of
the executable with the group table at 0x52fbf8 to match (the input must be
the executable that goes with the input pack). Put both files on the disc
together. roundtrip --sles checks that rebuilding the ranking from the
unedited records gives back entries 2, 3 and the executable's table.

<id> is a database id (players 0-27,949, managers 27,950-30,949, scouts
30,950-31,949), or kind:index such as m:0. Nationality
names come from MES.PAC (default: ../MESSAGE/MES.PAC next to the pack's
folder) through PLRESOURCECOMMON.PAC's nation -> national-team table.
"""
import csv
import os
import struct
import sys

import pac
import tbb

HEADER_SIZE = 46
NAME_LEN = 0x13             # readBitsStr(name, 0x13)
FIRST_MANAGER = 0x6d2e      # getMbase: id - 0x6d2e
FIRST_SCOUT = 0x78e6        # getSbase: id - 0x78e6
RANK_FROM_ENTRY3 = 0x63f7   # getPinfoRank: ids below this use entry 3
KINDS = ("players", "managers", "scouts")

# Entry 2 is a ranking of players 0 to 0x63f6: sorted by rank (highest
# first), then main position, then nationality. Ids from 0x63f7 follow it
# unsorted, in id order. Entry 3 is its inverse (each player's place).
# serchPinfo (0x20d470) finds a rank and position group through the start
# table at 0x52fbf8 (16 ranks x 13 positions), which is fixed in the
# executable, so the groups' sizes must not change.
RANKED = 0x63f7


def ranking_key(r):
    return (-r.fields["rank"], r.fields["position"][0], r.fields["nation"])


def ranking_problems(db):
    """Ways entries 2 and 3 fail to be a ranking and its inverse."""
    e2, e3 = db.entry2, db.rank_values
    if sorted(e2) != list(range(len(e2))):
        return ["entry 2 is not a permutation of the player ids"]
    p = []
    if any(e3[e2[k]] != k for k in range(len(e2))):
        p.append("entry 3 is not the inverse of entry 2")
    if list(e2[RANKED:]) != list(range(RANKED, len(e2))):
        p.append("entry 2 doesn't list ids from %d in order" % RANKED)
    return p


def ranking_breaks(entry2, players):
    """Places where entry 2 is out of (rank, position, nation) order."""
    keys = [ranking_key(players[i]) for i in entry2[:RANKED]]
    return sum(1 for k in range(RANKED - 1) if keys[k] > keys[k + 1])


# The group table: 16 x 13 s32 at SLES 0x52fbf8. The row is 15 - rank, the
# column is the main position, and each value is the first place of that
# group in entry 2 (-1 if the group is empty). It is fixed in the executable.
# PlBpinfoTask's set-up (0x20c4a8) builds getPinfoRank's 16 rank ranges at
# 0x5eac08 from it at load, and serchPinfo ends a group where the next
# non-empty one starts (or at 0x63f7).
GROUP_TABLE = 0x52fbf8
GROUP_ROWS, GROUP_COLS = 16, 13


def build_ranking(players, entry2):
    """Entries 2 and 3 and the group table for these records. Players keep
    their order within a group: entry 2 has no other order inside one."""
    for i in range(RANKED):
        f = players[i].fields
        if not 0 <= f["rank"] < GROUP_ROWS or not 0 <= f["position"][0] < GROUP_COLS:
            raise ValueError("player %d (%s): rank %d / main position %d can't be ranked "
                             "(0-15 / 0-12)" % (i, players[i].name, f["rank"], f["position"][0]))
    order = sorted(entry2[:RANKED], key=lambda i: ranking_key(players[i]))  # stable
    order += range(RANKED, len(entry2))
    inverse = [0] * len(order)
    for place, i in enumerate(order):
        inverse[i] = place
    table = [-1] * (GROUP_ROWS * GROUP_COLS)
    for place in range(RANKED - 1, -1, -1):
        f = players[order[place]].fields
        table[(GROUP_ROWS - 1 - f["rank"]) * GROUP_COLS + f["position"][0]] = place
    return order, inverse, table


def group_table_address(sles):
    """The group table's address in this executable (GROUP_TABLE on PAL)."""
    import gamever
    return gamever.at(sles, GROUP_TABLE)


def sles_group_table(sles):
    """(file offset, the 208 values) of the group table in an executable."""
    import sles_disasm
    off = sles_disasm.Elf(sles).v2f(group_table_address(sles))
    with open(sles, "rb") as f:
        f.seek(off)
        return off, list(struct.unpack("<%di" % (GROUP_ROWS * GROUP_COLS),
                                       f.read(4 * GROUP_ROWS * GROUP_COLS)))


# plBits_* post-processing tables in SLES_541.51.
# Required status: the developers' editor (DEBUGPRG.REL) labels the field
# 必要ステータス for players, managers and scouts.
STATUS = (0, 200, 1000, 3000, 5000, 7500, 10000, 15000, 20000, 25000,
          30000, 35000, 40000, 45000, 50000, 55000)         # 0x55b970, [v & 0xf]
ABILITY = tuple(range(38, 98, 2)) + (98, 99)                # 0x55b950 via 0x2e8540
assert len(ABILITY) == 32

# (name, struct offset, bits, count, conversion). The order is the order of
# the readBits calls; the offset is where the game stores the value in its
# PlPbase/PlMbase/PlSbase, kept so fields can be matched to game code.
# Conversions: None, ("add", n), "status", "ability", "ability7", "signed".
# Player field names from +0x32 (face) on come from the developers' player
# editor in DEBUGPRG.REL, whose label for each field is followed by the read
# of that field (DOC/PBDATA_FORMAT.md#the-developers-player-editor).
PLAYER_FIELDS = (
    ("nation", 0x14, 8, 1, None),        # plPinfo_IsForeigner/IsEU read +0x14
    ("rank", 0x18, 5, 1, None),          # getPinfoRank (ids >= 0x63f7)
    ("position", 0x1c, 4, 3, None),      # grid cells 0-12 (POSITION_NAMES); 13 = none
    ("age", 0x28, 7, 1, ("add", 16)),    # decoder adds 0x10
    ("height", 0x29, 8, 1, ("add", 150)),  # adds 0x96; the sum is a byte, so 255 cm at most
    ("weight", 0x2a, 7, 1, ("add", 45)),   # adds 0x2d
    ("shirt", 0x2b, 7, 1, None),         # pwkTeam_SetUnumberOpinfo's preferred number
    ("leg", 0x2c, 3, 1, None),           # bit 0: right foot, else left; bit 1: two-footed (empirical)
    ("castno", 0x30, 16, 1, None),       # always 0; no reader found
    ("face", 0x32, 16, 1, None),         # CDetailFace::Request (0x2869b4)
    ("req_status", 0x34, 16, 1, "status"),  # pwkTeam_UpdatePlayerCandidates vs pwkTeam_Status
    ("tone", 0x36, 3, 1, None),          # speech tone in events
    ("dissatis", 0x37, 2, 8, None),      # pwkDissatis_*: x1.0-1.3 per cause (DISSATIS)
    ("professionalism", 0x3f, 4, 1, None),  # plPinfo_InitPower's range
    ("pressure", 0x40, 4, 1, None),      # pressure resistance
    ("loyalty", 0x41, 4, 1, None),       # club loyalty; pwkTeam_GetYouthPromoteConyear
    ("star", 0x42, 4, 1, None),          # star quality; popularity changes
    ("explodetype", 0x43, 4, 4, None),   # no reader found; pwkExplo_* uses the growth types
    ("moti_type", 0x47, 3, 1, None),     # plPinfo_CalcMotiYear, affinity column
    ("cond_type", 0x48, 3, 1, None),     # condition type
    ("potential", 0x49, 5, 1, None),
    ("growth", 0x4a, 4, 3, None),        # physical, skill, mental (pwkGUtl_Get*GrowCoe)
    ("travel", 0x4d, 3, 1, None),        # travel tolerance; plPinfo_CalcMatchMovePowerDecline
    ("injury_res", 0x4e, 3, 1, None),    # injury resistance; plPinfo_CheckKega
    ("recovery", 0x4f, 3, 1, None),      # plPinfo_CalcGTired/CalcRecover multipliers
    ("foul_avoid", 0x50, 4, 1, None),    # foul avoidance
    ("weak_foot", 0x51, 4, 1, None),     # weak-foot accuracy
    ("policy", 0x52, 5, 1, None),        # pwkTeamType_PolicyInit, plCombi_*
    ("adapt", 0x53, 3, 1, None),         # adaptability; pwkTeamType_GetFit
    ("intelligence", 0x54, 4, 1, None),
    ("ball_touch", 0x55, 2, 1, None),    # ball-touch type
    ("dribble_style", 0x56, 2, 1, None),
    # +0x57-+0x5d are how the player wears the kit: GAMEPRG.REL 0x1e468
    # copies them to bytes 0-6 of player::SPlayerUniformStyleInfo
    # (KIT_STYLE_MAX). Names from the game's Dressing and GK Style labels
    # (messages 2000:1074-1082) and the common pack's texture names.
    ("sleeves", 0x57, 2, 1, None),       # 0 by season, 1 short, 2 long (refresh_uniform_style)
    ("wristband", 0x58, 3, 1, None),     # 0 none, 1-4 colour of the "wristband" texture
    ("gloves", 0x59, 3, 1, None),        # outfield gloves: 0 none, 1-4 fpglv_00-03 (0x3a1dc8); career matches below 10 degrees (0x2130d4)
    ("gk_cap", 0x5a, 2, 1, None),        # nicknack_gkcap; non-zero caps an edit player's face (CFaceLoader 0x103594)
    ("gk_gloves", 0x5b, 3, 1, None),     # gkglv_00-05 (0x3a1de0)
    ("gk_pants", 0x5c, 1, 1, None),      # goalkeeper only: 1 long
    ("boots", 0x5d, 4, 1, None),         # 15 palette pairs for "spk_00" (0x3a2238)
    ("style", 0x5e, 5, 5, None),         # play styles 1-22 (STYLES), 0 = none; pwkPlayStyle_Init
    ("flags", 0x63, 3, 1, None),         # bit 1: EU passport (plPinfo_IsEU)
    ("skills", 0x64, 16, 1, None),       # bit mask, plPinfo_IsSkill
    # How readily the match AI picks each kind of play, 0-4 (2 neutral):
    # match parameters 128-138, read by the fb::Intention/Play classes in
    # GAMEPRG.REL (TENDENCY). +0x67 is also the affinity row.
    ("tendency", 0x66, 3, 11, None),
    ("ability", 0x74, 5, 64, "ability"),
)
MANAGER_FIELDS = (
    ("nation", 0x14, 8, 1, None),
    ("rank", 0x18, 5, 1, None),
    ("job", 0x1c, 3, 1, None),           # PlMinfo +0xa0: which bars CalcManagerAbil shows
    ("face", 0x20, 16, 1, None),         # faceno; continues the players' faces
    ("age", 0x22, 6, 1, None),           # stored as is; shown as the age (TEAM_INIT_DATA tests)
    ("req_status", 0x24, 16, 1, "status"),
    ("appeartype", 0x26, 4, 4, None),
    ("comptype", 0x2a, 2, 5, None),      # like the players' dissatis; no reader found
    # From moti_type on, names come from the developers' manager editor
    # (MinfoEditorTask, DEBUGPRG.REL 0x1c98-0x2214), which reads each
    # field after drawing its label.
    ("moti_type", 0x2f, 3, 1, None),     # also the affinity column (pwkDissatis_GetAffintyType)
    ("select_policy", 0x30, 3, 1, None),  # weights of plTeam_RegSel's player score (0x22f910); the match reads it too
    ("match_policy", 0x31, 3, 1, None),   # shown only; no reader found
    ("training_policy", 0x32, 3, 1, None),  # row of the Training screen's coach plan (SIMPRG.REL 0xf06a8)
    ("rest_policy", 0x33, 2, 1, None),    # rest days in that plan
    ("policy", 0x34, 6, 1, None),        # 0-24: 5 x 5 grid, row counter-possession, column individual-organisation (0x555340)
    ("policy_range", 0x35, 3, 4, None),  # 許容範囲: half-cell reach toward counter, possession, individual, organisation (0x2708f0)
    ("policy_best", 0x39, 3, 4, None),   # 得意範囲: the same for the inner diamond; inside it the fit starts at 75 (0x2703d0)
    ("formation", 0x3d, 8, 3, None),     # FORMATIONS
    ("attacking", 0x40, 3, 1, None),     # the 7 tactical leanings, 1-5
    ("possession", 0x41, 3, 1, None),
    ("centre_side", 0x42, 3, 1, None),   # attack through the centre or the sides
    ("left_right", 0x43, 3, 1, None),
    ("press_line", 0x44, 3, 1, None),    # where pressing starts
    ("press", 0x45, 3, 1, None),         # pressing strength
    ("offside", 0x46, 3, 1, None),       # offside trap strength
    ("attack_pattern", 0x47, 5, 5, None),  # ATTACK_PATTERNS, 0 = none
    ("manager_drill", 0x4c, 9, 2, "signed"),  # DRILLS, -1 = none; sign-extended from bit 8
    ("coach_drill", 0x54, 9, 4, "signed"),
    ("real_name", 0x64, 1, 1, None),
    ("model_pattern", 0x65, 1, 1, None),
    ("ability", 0x66, 5, 48, "ability"),
)
SCOUT_FIELDS = (
    ("nation", 0x14, 8, 1, None),
    ("age", 0x18, 8, 1, None),           # stored as is; shown as the age (TEAM_INIT_DATA tests)
    ("rank", 0x1c, 5, 1, None),
    ("face", 0x20, 16, 1, None),         # faceno; continues the managers' faces
    ("req_status", 0x22, 16, 1, "status"),
    ("appeartype", 0x24, 4, 4, None),
    # Names from the developers' scout editor (SinfoEditorTask, DEBUGPRG.REL
    # 0x97a0-0x98b0).
    ("real_name", 0x28, 1, 1, None),
    ("search", 0x29, 7, 4, None),        # special searches, SEARCHES; 36 = none
    ("ability", 0x2d, 7, 45, "ability7"),  # 7-bit, clamped to 31 before the table
)
FIELDS = dict(zip(KINDS, (PLAYER_FIELDS, MANAGER_FIELDS, SCOUT_FIELDS)))

# PlayerAssemblerBase::set_player_uniform_style_info (0x2cd9c8) clamps each
# kit-style byte to these maximums, so a larger stored value can't show.
KIT_STYLE_MAX = (("sleeves", 2), ("wristband", 4), ("gloves", 4), ("gk_cap", 3),
                 ("gk_gloves", 5), ("gk_pants", 1), ("boots", 14))

# plPinfo_Abil2PSM (0x216f10): the growth group of each of the 64 player
# abilities. InitAbil scales an ability's random start offset by +0x4a, +0x4b
# or +0x4c for groups P, S and M.
def ability_group(n):
    return "S" if n < 0x13 else ("P" if n < 0x1a else "M")

# The 14 bars of the player detail screen, WP::CDetailManager::
# ConvertPlayer_Bar (0x285380). Each is a list of ability numbers whose
# levels are averaged (integer division). The first 7 are shared; the last
# 7 depend on whether the player is a goalkeeper (PlPinfo +4 == 0, the main
# position). Labels are messages 0x2774+ of the detail category.
BARS_COMMON = (("SPEED", (0, 20, 22)), ("PHYSI", (24, 25)), ("STAMI", (23,)),
               ("MENTA", (26, 27)), ("SUPPO", (30, 31)),
               ("SYSTE", tuple(range(8))), ("TACTI", tuple(range(11))))
BARS_FIELD = (("DRIBB", (0, 1)), ("SHOT", (2, 3, 24)), ("PASS", (4, 5, 6)),
              ("FK", (14,)), ("HEAD", (7, 25, 21)), ("INTER", (11,)), ("MARK", (13,)))
BARS_GK = (("SAVIN", (15,)), ("HANDL", (16,)), ("CROSS", (17,)), ("GO FW", (18,)),
           ("DISTR", (4, 5, 24)), ("AGILI", (22,)), ("JUMP", (21,)))


# Player skills, the bits of +0x64 (plPinfo_IsSkill 0x218748). Bit n is
# described by message 6000 + n of category 2000; the short labels here
# are summaries of those texts. Empirical: across the database bits 3, 5
# and 10 are held by goalkeepers only, 0 and 1 mostly by defenders, 2, 4
# and 11-14 mostly by forwards. The tactics substitution menu tests bit 7
# (0x2f6558), the super sub.
SKILL_MESSAGE = (2000, 6000)
SKILLS = ("covering", "offside line", "penalty taker", "penalty stopper",
          "one-on-one finisher", "one-on-one keeper", "long throw", "super sub",
          "through balls", "positioning", "reflex saves", "acrobatic shot",
          "one-touch shot", "goal machine", "poacher", "playmaker")


def skill_names(mask):
    return [SKILLS[b] for b in range(16) if mask >> b & 1]


# Play styles, the 5 bytes of +0x5e (PlPinfo +0x1f6). pwkPlayStyle_Init
# (0x24d8a8) lists the non-zero ones and adds random ones for the position;
# styles run 1-22 (slti 0x17). The detail screen names the current one with
# Msg::GetString type 5, whose base id is 150 in category 1 (0x52f708).
STYLE_MESSAGE = (1, 150)
STYLES = ("none", "Centre Forward", "Moving", "Postplayer", "Dash out",
          "Second Striker", "Wing", "Play maker", "Shadow striker", "Attacker",
          "Dynamo", "Man marker", "Covering", "Centre MF", "Winger",
          "Threaten to cut in", "Full back", "Sweeper", "Defensive Sweeper",
          "Stopper", "CB", "GK", "Attacking GK")


# The 8 values of +0x37, one per cause of dissatisfaction: the pwkDissatis_*
# function for each cause multiplies it by 1.0 + 0.1 x value (e.g. Money
# 0x237420, table 0x391150).
DISSATIS = ("money", "players", "staff", "position", "matches", "policy",
            "competition end", "facilities")


def style_names(styles):
    return [STYLES[s] if s < len(STYLES) else str(s) for s in styles if s]


# Names for the 64 player abilities. The developers' player editor in
# DEBUGPRG.REL pairs a label with each ability number ({label, n} table at
# 0x11128); these are English renderings of those labels, using Virtua Pro
# Football's English names where it has the same parameter.
# DOC/PBDATA_FORMAT.md#ability-names lists the original labels.
# SYSTEMS (just below) names the 8 formation systems that abilities 45-52
# use.
SYSTEMS = ("3-4-3", "3-5-2", "3-6-1", "4-3-3", "4-4-2", "4-5-1", "5-3-2", "5-4-1")
ABILITY_NAMES = (
    "dribble pace", "dribble skill", "shot skill", "shot technique",
    "short pass", "long pass", "cross", "header", "trap", "ball keeping",
    "tackle", "intercept", "ball winning", "marking", "placekick",
    "saving", "catching", "aerial ability", "rushing out",
    "pace", "acceleration", "jump", "agility", "stamina", "kick strength",
    "contact strength",
    "leadership", "nerve", "attack minded", "defence minded",
    "supportiveness", "vision", "concentration",
    "GK", "SB", "CB", "WB", "DM", "SM", "OM", "WG", "FW",
    "centre", "left side", "right side",
) + tuple("system " + s for s in SYSTEMS) + (
    "counterattack", "possession", "attacks down wings",
    "attacks through middle", "line DF", "pressing") + tuple("attack pattern " + c for c in "ABCDE")
assert len(ABILITY_NAMES) == 64


def ability_name(n):
    return ABILITY_NAMES[n] or "?"


def bars(abilities, goalkeeper):
    """[(label, value)] as the detail screen computes them. With database
    values this is the player before InitAbil's random start offset and
    before any growth, so a save will differ."""
    out = []
    for label, src in BARS_COMMON + (BARS_GK if goalkeeper else BARS_FIELD):
        out.append((label, sum(abilities[a] for a in src) // len(src)))
    return out


def hexagon(abilities, weights, goalkeeper):
    """The 6 hexagon values, plPinfo_CalcHexagon (0x217ce0) through
    plPinfo_CalcHexAbil (0x217850): for hexagon h, the weighted average of the
    abilities whose {u8 hexagon, u8 weight} pairs name h. `weights` is
    PLRESOURCECOMMON.PAC entry 2, table 0: 8 bytes per ability, the field
    variant at +4 and the goalkeeper variant at +0. CalcHexagonNG uses the
    field variant for all six; CalcHexagon redoes 0 and 1 with the
    goalkeeper variant for goalkeepers."""
    def calc(h, var):
        total = wsum = 0
        for a in range(64):
            for k in range(2):
                o = a * 8 + var + k * 2
                if weights[o] == h and weights[o + 1]:
                    total += abilities[a] * weights[o + 1]
                    wsum += weights[o + 1]
        return total // wsum if wsum else 0
    vals = [calc(h, 4) for h in range(6)]
    if goalkeeper:
        vals[0], vals[1] = calc(0, 0), calc(1, 0)
    return vals


# Manager and coach bars, WP::CDetailManager::CalcManagerAbil (0x286cd0).
# PlMinfo is 4 bytes and then the PlMbase, so PlMinfo +0x6a is ability 0.
# 12 shared bars, then a set chosen by the job (PlMinfo +0xa0 = PlMbase
# +0x1c) through the jump table at 0x557630.
STAFF_BARS = (("ATTST", (45,)), ("TEAMW", (46,)), ("FK", (47,)), ("TRAIN", (5,)),
              ("ATKDF", (22,)), ("CENTA", (28,)), ("FLANK", (29, 30)), ("MOTIV", (0,)),
              ("PHYSC", (1,)), ("COMMU", (3,)), ("POPUL", (2,)), ("ASSES", (4,)))
JOB_BARS = {
    "coach": (("DRIBB", (10,)), ("SHOT", (11,)), ("PASS", (12,)), ("HEAD", (13,)),
              ("INTER", (14,)), ("MARK", (15,))),                      # jobs 0-2
    "physical coach": (("SPEED", (18,)), ("PHYSI", (20,)), ("STAMI", (19,)),
                       ("MENTA", (21,))),                               # job 3
    "GK coach": (("SAVIN", (16,)), ("HND", (17,))),                    # job 4
    "manager": (("FASTB", (39,)), ("SLOWB", (40,)), ("WINGP", (41,)), ("DIREC", (42,)),
                ("OFFSI", (43,)), ("CLOSD", (44,))),                    # job 5 and up
}
# Jobs, named by the developers' manager editor ("coach type", list at
# DEBUGPRG.REL 0x10940): 0 balanced, 1 attacking and 2 defensive
# assistant, 3 physical coach, 4 GK coach, 5 manager, 6 youth manager. The
# game titles 0-2 "Assistant Coach" and shows them the same coaching bars.
# The database holds 0-4 only; hired staff get 5 or 6 (pwkTeam_SetYManager
# 0x26bd28). Balanced assistants (and others) can become managers.
JOB_ROLE = {0: "coach", 1: "coach", 2: "coach", 3: "physical coach", 4: "GK coach"}
JOB_NAMES = ("balanced assistant", "attacking assistant", "defensive assistant",
             "physical coach", "GK coach", "manager", "youth manager")

# The 48 manager and coach abilities, from the manager editor's {label,
# number} table (DEBUGPRG.REL 0x103d8). Most are "<x> coaching" (指導力).
STAFF_ABILITY_NAMES = (
    "motivation care", "physical care", "respect", "dissatisfaction care",
    "judging players", "ability development", "youth coaching",
    "young player coaching", "mid-career coaching", "veteran coaching",
    "dribble", "shot", "pass", "heading", "intercept", "marking", "saving",
    "rushing out", "speed", "stamina", "physical", "mental",
    "attack/defence awareness", "GK", "DF", "DM", "OM", "FW",
    "centre aptitude", "left side aptitude", "right side aptitude") + tuple(
    s + " system" for s in ("3-4-3", "3-5-2", "3-6-1", "4-3-3", "4-4-2",
                            "4-5-1", "5-3-2", "5-4-1")) + (
    "counter attack", "possession", "side attack", "centre attack",
    "offside", "pressing", "attack patterns", "teamwork", "set plays")
assert len(STAFF_ABILITY_NAMES) == 48

# The 45 scout abilities, from the scout editor's table (DEBUGPRG.REL
# 0x13240), which numbers them 4-48. They are values 4-48 of the 49 seven-bit
# values from +0x29, whose first 4 are the special searches (SEARCHES).
SCOUT_ABILITY_NAMES = (
    "club negotiation", "player negotiation", "money negotiation",
    "search: professionals", "search: youth", "search: newcomers",
    "search: mid-career", "search: veterans",
    "GK", "LSB", "RSB", "CB", "LWB", "RWB", "DM", "LSM", "RSM", "OM", "LWG",
    "RWG", "FW", "managers", "assistant coaches", "physical coaches",
    "GK coaches", "youth managers",
    "England", "France", "Germany", "Italy", "Spain", "Netherlands",
    "Western Europe", "Central Europe", "Eastern Europe", "Northern Europe",
    "South America A", "South America B", "North Africa", "West Africa",
    "East and South Africa", "North/Central America", "East Asia",
    "South Asia and Middle East", "Oceania")
assert len(SCOUT_ABILITY_NAMES) == 45

# Scout +0x29: up to 4 special searches, each a play-style type from the
# scout editor's list (DEBUGPRG.REL 0x13428); 36 and up is none.
SEARCHES = (
    "Centre Forward", "Moving", "Post Player", "Attacker", "Dynamo",
    "Crusher", "Covering", "Central MF", "Side Attacker", "Cut-in",
    "Defensive Side", "Sweeper", "Libero", "Stopper", "Centre Back",
    "Orthodox", "Libero GK", "Playmaker", "Second Striker", "Operaio",
    "Shadow Striker", "Wing", "Estremo", "Dash Out", "Last Fort",
    "High Tower", "Attacking GK", "Ace Striker", "Crosser", "Speed Star",
    "Line Conductor", "All-rounder", "Ace Killer", "Wall", "Super Dribbler",
    "Regista")

# Manager +0x47: the attack patterns, list at DEBUGPRG.REL 0x107e8 (0 =
# none). The letters are the tactics screen's five kinds: left flank,
# right flank, centre, counter attack, possession.
ATTACK_PATTERNS = ("none",) + tuple("%s%02d" % (k, n) for k in ("LS", "RS", "CT", "CA", "PO")
                                    for n in range(6))
# Manager +0x3d: formations, list at DEBUGPRG.REL 0x10868, as labelled there
# (34 repeats 31's label).
FORMATIONS = (
    "3-4-3 1v 1", "3-4-3 1v 1", "3-4-3 dv 2", "3-4-3 dv 2", "3-4-3 tv 1",
    "3-4-3 tv 2", "3-5-2 1v 1", "3-5-2 1v 2", "3-5-2 dv 1", "3-5-2 dv 2",
    "3-5-2 tv 1", "3-6-1 1v 1", "3-6-1 dv 1", "3-6-1 dv 2", "3-6-1 tv 1",
    "3-6-1 tv 2", "4-3-3 1v 1", "4-3-3 dv 1", "4-3-3 tv 1", "4-4-2 1v 1",
    "4-4-2 dv 1", "4-4-2 dv 2", "4-4-2 dv 3", "4-4-2 tv 1", "4-5-1 1v 1",
    "4-5-1 1v 2", "4-5-1 dv 1", "4-5-1 tv 1", "4-5-1 tv 2", "5-3-2 1v 1",
    "5-3-2 dv 1", "5-3-2 tv 1", "5-4-1 1v 1", "5-4-1 dv 1", "5-3-2 tv 1")
# Manager +0x4c/+0x54: the drills he can teach, indices into the editor's
# list of 139 training menu items (DEBUGPRG.REL 0x105b8). 52-73 are play
# styles and 74-138 individual drills; the database's coaches use 52-138.
DRILL_COUNT = 139


def listed(names, v):
    return names[v] if 0 <= v < len(names) else str(v)

# Scout bars, WP::CDetailManager::ConvertScout (0x287c60): single abilities.
# PlSinfo is 4 bytes and then the PlSbase. A 12th value (ability 25) is
# computed as well but has no label on the screen.
SCOUT_BARS = (("CLB", (0,)), ("PLAYE", (1,)), ("FINDP", (3,)), ("YOUTH", (4,)),
              ("YOUNG", (5,)), ("OLDER", (6,)), ("VETER", (7,)), ("MANAG", (21,)),
              ("ACOAC", (22,)), ("PCOAC", (23,)), ("GCOAC", (24,)))


def average_bars(abilities, spec):
    return [(label, sum(abilities[a] for a in src) // len(src)) for label, src in spec]


def staff_bars(abilities, role):
    """The 12 shared bars plus the set for `role` ("manager", "coach", ...)."""
    return average_bars(abilities, STAFF_BARS + JOB_BARS[role])


# Position aptitude, plPinfo_CalcAptPos (0x217f70). The 13 cells of the
# detail screen's pitch grid are the 13 position numbers. A cell's fit is
# a weighted sum of abilities (plPinfo_GetPositionFitValue 0x217e48, table
# at 0x532610): 33 is goalkeeper, 34-41 are row aptitudes (side, centre),
# and 42/43/44 add a centre / left / right leaning. Which of 43 and 44 is
# the left is empirical (the screen's orientation).
APT_CELLS = (
    ((33, 1.0),),
    ((34, 0.7), (43, 0.3)), ((34, 0.7), (44, 0.3)),
    ((35, 0.7), (42, 0.2), (43, 0.05), (44, 0.05)),
    ((36, 0.7), (43, 0.3)), ((36, 0.7), (44, 0.3)),
    ((37, 0.7), (42, 0.2), (43, 0.05), (44, 0.05)),
    ((38, 0.7), (43, 0.3)), ((38, 0.7), (44, 0.3)),
    ((39, 0.7), (42, 0.2), (43, 0.05), (44, 0.05)),
    ((40, 0.7), (43, 0.3)), ((40, 0.7), (44, 0.3)),
    ((41, 0.7), (42, 0.2), (43, 0.05), (44, 0.05)),
)
# 0x5327b0: {u8 min, u8 enough, f32 share of the best cell}. The first row
# a cell passes gives level 4, 3, 2 or 1; none gives 0.
APT_LEVELS = ((70, 80, 1.0), (60, 70, 0.95), (50, 60, 0.9), (40, 50, 0.8))
# Position numbers, the grid cells: rows from the goal up, each left,
# right, centre. The row names are descriptive, not from the game.
POSITION_NAMES = ("GK", "DF-L", "DF-R", "DF-C", "DM-L", "DM-R", "DM-C",
                  "AM-L", "AM-R", "AM-C", "FW-L", "FW-R", "FW-C")


def position_name(p):
    return POSITION_NAMES[p] if p < len(POSITION_NAMES) else "-"


def aptitude(abilities, positions):
    """([fit value], [level 0-4]) per cell, as plPinfo_CalcAptPos computes
    them: levels relative to the best cell, then +1 (to at most 4) for each
    of the player's listed positions. Database values, before the game's
    random start offset."""
    # The game sums in floats and converts each fit to an integer byte.
    fits = [int(sum(abilities[a] * w for a, w in cell)) for cell in APT_CELLS]
    best = max(fits)
    levels = []
    for fit in fits:
        level = 0
        for i, (low, enough, share) in enumerate(APT_LEVELS):
            if fit >= low and (fit >= best * share or fit >= enough):
                level = 4 - i
                break
        levels.append(level)
    for p in positions:
        if p < len(levels) and levels[p] < 4:
            levels[p] += 1
    return fits, levels


def aptitude_grid(levels):
    """The grid as the screen draws it: forwards at the top, left to right."""
    rows = []
    for row in range(3, -1, -1):
        left, right, centre = 1 + row * 3, 2 + row * 3, 3 + row * 3
        rows.append("%d %d %d" % (levels[left], levels[centre], levels[right]))
    return " | ".join(rows) + " | GK %d" % levels[0]


def hex_weights(pac_path):
    common = os.path.join(os.path.dirname(pac_path), "PLRESOURCECOMMON.PAC")
    if not os.path.exists(common):
        return None
    h = pac.load_header(common)
    with open(pac.data_path(common, h), "rb") as f:
        buf = f.read()
    off, size, _, _ = h.entries[2]
    _, tables = tbb.parse(buf[off:off + size])
    return tables[0].data


def field_bits(fields):
    return NAME_LEN * 8 + sum(bits * count for _, _, bits, count, _ in fields)


def convert(conv, v, bits):
    if conv is None:
        return v
    if conv == "status":
        return STATUS[v & 0xf]
    if conv == "ability":
        return ABILITY[v]
    if conv == "ability7":
        return ABILITY[min(v, 31)]
    if conv == "signed":
        return v - (1 << bits) if v & (1 << (bits - 1)) else v
    return v + conv[1]


def unconvert(conv, value, bits, old_raw=None):
    """The stored value for `value`, the inverse of convert(). If the old
    stored value already converts to `value` it is kept, so lossy fields
    (req_status uses only the low 4 bits) round-trip unchanged."""
    if old_raw is not None and convert(conv, old_raw, bits) == value:
        return old_raw
    if conv is None:
        raw = value
    elif conv == "status":
        if value not in STATUS:
            raise ValueError("req_status must be one of %s" % ", ".join(map(str, STATUS)))
        raw = STATUS.index(value)
    elif conv in ("ability", "ability7"):
        if value not in ABILITY:
            raise ValueError("ability must be one of %s" % ", ".join(map(str, ABILITY)))
        raw = ABILITY.index(value)
    elif conv == "signed":
        if not -(1 << (bits - 1)) <= value < 1 << (bits - 1):
            raise ValueError("%d does not fit a signed %d-bit field" % (value, bits))
        raw = value & ((1 << bits) - 1)
    else:
        # plBits_DecPlPbaseEx stores the sum in a byte (sb at 0x2e8a14), so
        # anything above 255 wraps: 313 cm shows as 57 cm.
        if value > 0xff:
            raise ValueError("%d is above 255; the game keeps this value in a byte" % value)
        raw = value - conv[1]
    if not 0 <= raw < 1 << bits:
        lo, hi = convert(conv, 0, bits), convert(conv, (1 << bits) - 1, bits)
        raise ValueError("%d is out of range (%d-%d)" % (value, lo, hi))
    return raw


class BitWriter:
    """The inverse of BitReader: MSB first."""
    def __init__(self):
        self.out, self.acc, self.n = bytearray(), 0, 0

    def write(self, value, bits):
        for i in range(bits - 1, -1, -1):
            self.acc = (self.acc << 1) | ((value >> i) & 1)
            self.n += 1
            if self.n == 8:
                self.out.append(self.acc)
                self.acc = self.n = 0

    def data(self):
        assert self.n == 0, "record is not a whole number of bytes"
        return bytes(self.out)


class BitReader:
    """PlBitsClass::readBits: MSB first, bytes in order."""
    def __init__(self, buf):
        self.buf, self.pos = buf, 0

    def read(self, n):
        v = 0
        for _ in range(n):
            byte = self.buf[self.pos >> 3]
            v = (v << 1) | ((byte >> (7 - (self.pos & 7))) & 1)
            self.pos += 1
        return v


def decode_name(raw, lang=1):
    """A name's bytes up to its NUL as text: cp850, or for the Japanese
    database (lang 0) cp932 with the voiced-kana bytes 0x02-0x1F
    (mbb.JP_KANA)."""
    raw = raw.split(b"\0")[0]
    if lang == 0:
        import mbb
        return mbb.decode(raw, 0)
    return raw.decode("cp850")


def encode_name(text, lang=1):
    if lang == 0:
        import mbb
        return mbb.encode(text, 0)
    return text.encode("cp850")


class Record:
    def __init__(self, kind, index, raw, lang=1):
        self.kind, self.index, self.raw, self.lang = kind, index, raw, lang
        name = raw[:NAME_LEN]
        self.name = decode_name(name, lang)
        self.name_tail = name[len(name.split(b"\0")[0]):]
        r = BitReader(raw)
        r.pos = NAME_LEN * 8
        self.raw_fields, self.fields = {}, {}
        for fname, _, bits, count, conv in FIELDS[kind]:
            vals = [r.read(bits) for _ in range(count)]
            self.raw_fields[fname] = vals if count > 1 else vals[0]
            conv_vals = [convert(conv, v, bits) for v in vals]
            self.fields[fname] = conv_vals if count > 1 else conv_vals[0]
        self.used_bits = r.pos
        # The rest of the record is padding; readBits never gets there.
        self.spare_bits = len(raw) * 8 - r.pos
        self.spare = r.read(self.spare_bits) if self.spare_bits > 0 else 0
        self.name_raw = bytes(name)

    def encode(self):
        """The record's bytes: name, fields in readBits order, padding."""
        w = BitWriter()
        for byte in self.name_raw:
            w.write(byte, 8)
        for fname, _, bits, count, _ in FIELDS[self.kind]:
            v = self.raw_fields[fname]
            for x in (v if count > 1 else [v]):
                w.write(x, bits)
        w.write(self.spare, self.spare_bits)
        return w.data()

    def set_name(self, text):
        b = encode_name(text, self.lang)
        if len(b) > NAME_LEN - 1:
            raise ValueError("name %r is longer than %d bytes" % (text, NAME_LEN - 1))
        self.name_raw = b + bytes(NAME_LEN - len(b))
        self.name, self.name_tail = text, self.name_raw[len(b):]

    def set(self, fname, value, index=None):
        """Set a field by its shown (converted) value. Returns the old value."""
        spec = next((f for f in FIELDS[self.kind] if f[0] == fname), None)
        if spec is None:
            raise ValueError("%s have no field %r" % (self.kind, fname))
        _, _, bits, count, conv = spec
        if (count > 1) != (index is not None):
            raise ValueError("%s needs an index 0-%d" % (fname, count - 1) if count > 1
                             else "%s takes no index" % fname)
        if count > 1 and not 0 <= index < count:
            raise ValueError("%s index %d out of range 0-%d" % (fname, index, count - 1))
        raws, shown = self.raw_fields, self.fields
        if count > 1:
            raws, shown, key = raws[fname], shown[fname], index
        else:
            key = fname
        old = shown[key]
        raws[key] = unconvert(conv, value, bits, raws[key])
        shown[key] = convert(conv, raws[key], bits)
        return old

    @property
    def db_id(self):
        return self.index + (0, FIRST_MANAGER, FIRST_SCOUT)[KINDS.index(self.kind)]


class PbData:
    def __init__(self, path):
        self.path = path
        # The Japanese database's names are Japanese text (on the Japanese
        # disc; PAL's PBDATA_JP.PAC has no records).
        self.lang = 0 if os.path.basename(path).upper() == "PBDATA_JP.PAC" else 1
        h = pac.load_header(path)
        if not isinstance(h, pac.BinPac):
            raise ValueError("not a BINPAC")
        with open(pac.data_path(path, h), "rb") as f:
            buf = f.read()
        self.file = buf
        self.entry_spans = [(off, size) for off, size, _, _ in h.entries]
        self.entries = [buf[off:off + size] for off, size, _, _ in h.entries]
        if len(self.entries) != 4:
            raise ValueError("%d entries, expected 4" % len(self.entries))
        hdr = self.entries[0]
        if len(hdr) != HEADER_SIZE:
            raise ValueError("header is %d bytes, expected %d" % (len(hdr), HEADER_SIZE))
        # initBpmaster: +0 version text (skipped if it starts with '0'),
        # +8 3 x u32 counts, +0x14 u32, +0x18 3 x u16 record sizes (u32
        # apart), +0x24 u16.
        self.version = hdr[:4]
        self.counts = struct.unpack_from("<3I", hdr, 8)
        self.field_14 = struct.unpack_from("<I", hdr, 0x14)[0]
        self.sizes = tuple(struct.unpack_from("<H", hdr, 0x18 + 4 * i)[0] for i in range(3))
        self.field_24 = struct.unpack_from("<H", hdr, 0x24)[0]
        self.data = self.entries[1]
        self.rank_values = self._u16s(self.entries[3])
        self.entry2 = self._u16s(self.entries[2])

    @staticmethod
    def _u16s(b):
        return list(struct.unpack("<%dH" % (len(b) // 2), b[:len(b) // 2 * 2]))

    def offset(self, kind):
        k = KINDS.index(kind)
        return sum(self.counts[i] * self.sizes[i] for i in range(k))

    def expected_size(self):
        return self.offset("scouts") + self.counts[2] * self.sizes[2]

    def record(self, kind, index):
        k = KINDS.index(kind)
        if not 0 <= index < self.counts[k]:
            raise ValueError("%s index %d out of range" % (kind, index))
        start = self.offset(kind) + index * self.sizes[k]
        return Record(kind, index, self.data[start:start + self.sizes[k]], self.lang)

    def records(self, kind):
        if not self.data:
            return
        for i in range(self.counts[KINDS.index(kind)]):
            yield self.record(kind, i)


def encode_records(records):
    """Entry 1 rebuilt from {kind: [Record]} (players, managers, scouts)."""
    return b"".join(r.encode() for kind in KINDS for r in records[kind])


def rebuild(db, entry1, entry2=None, entry3=None):
    """The whole pack with entry 1 (and entries 2 and 3, given as lists of
    ids) replaced. Every entry keeps its size, so nothing moves."""
    out = bytearray(db.file)
    for n, data in ((1, entry1), (2, entry2), (3, entry3)):
        if data is None:
            continue
        if n > 1:
            data = struct.pack("<%dH" % len(data), *data)
        off, size = db.entry_spans[n]
        if len(data) != size:
            raise ValueError("entry %d would be %d bytes, it is %d" % (n, len(data), size))
        out[off:off + size] = data
    return bytes(out)


def parse_id(text):
    """Database id, or kind:index (p:12, m:0, s:3)."""
    if ":" in text:
        k, i = text.split(":", 1)
        kind = {"p": "players", "m": "managers", "s": "scouts"}[k[0].lower()]
        return kind, int(i, 0)
    n = int(text, 0)
    if n >= FIRST_SCOUT:
        return "scouts", n - FIRST_SCOUT
    if n >= FIRST_MANAGER:
        return "managers", n - FIRST_MANAGER
    return "players", n


# --- names -------------------------------------------------------------------

def nation_names(pac_path, mes_path, lang=1):
    """{nation: name}: plMisc_Nati2NatiTeam (0x215a00: PLRESOURCECOMMON entry
    3, table 2, u16 per nation) gives the national team, whose name is a
    team name (initteam.team_names)."""
    common = os.path.join(os.path.dirname(pac_path), "PLRESOURCECOMMON.PAC")
    if not (os.path.exists(common) and mes_path and os.path.exists(mes_path)):
        return {}
    import initteam
    teams = initteam.team_names(mes_path, lang)
    h = pac.load_header(common)
    with open(pac.data_path(common, h), "rb") as f:
        buf = f.read()
    off, size, _, _ = h.entries[3]
    _, tables = tbb.parse(buf[off:off + size])
    t = tables[2]
    nati_team = struct.unpack("<%dH" % (t.size // 2), t.data)
    return {n: teams[team] for n, team in enumerate(nati_team) if team and team in teams}


def default_mes(pac_path):
    return os.path.join(os.path.dirname(os.path.abspath(pac_path)), os.pardir,
                        "MESSAGE", "MES.PAC")


# --- editing -----------------------------------------------------------------
# What an editor (SRC/editor.py) may offer for each field, so that it keeps
# no copy of its own. Values are as shown, the same as `set` takes. Fields
# with no name yet (f_<offset>) are read-only. A range here is the
# documented one where that is narrower than the field's bits; `set`
# itself only checks the bits.

NATION_COUNT = 145          # pwkRec_GetWorldNation: nations 1-145 (INITNATIDATA)
LEGS = ("left", "right", "left, two-footed", "right, two-footed")   # +0x2c, empirical
SLEEVES = ("by season", "short", "long")
GROWTH = ("physical", "skill", "mental")

# The manager's four policies, as the manager detail screen names them
# (category 201, messages 10300 + n, 10310 + n, 10320 + n, 10330 + n),
# translated from the Japanese: PAL's English calls selection 5
# "Tactically-Fit" and gives match 2 and 5 the same name.
SELECT_POLICIES = ("balanced", "player ability", "team strength", "young players",
                   "experience", "condition", "motivation", "team fit")
MATCH_POLICIES = ("act boldly", "change tactics a lot", "use subs a lot", "adapt as needed",
                  "like tactic changes", "use subs a lot (2)", "like subs", "rarely change")
TRAINING_POLICIES = ("centre attack", "side attack", "line defence", "man-marking defence",
                     "physical", "formation", "condition", "match practice")
REST_POLICIES = ("rarely rest", "rest now and then", "rest moderately", "rest often")

# The 11 tendencies (+0x66-+0x70), named after the GAMEPRG.REL classes that
# read each one through the parameter getter 0x9bdb8. Most pick one of five
# entries of the overlay's tuning table (0x270000), from 0x519 on.
TENDENCY = ("dribble", "shoot", "carry", "feed pass", "side change", "back pass",
            "killer pass", "one-two", "clear", "press", "goalkeeping")

EDIT_RANGES = {
    ("players", "rank"): (0, GROUP_ROWS - 1),       # build_ranking: 16 rank groups
    ("managers", "rank"): (0, 15),                  # the database's range, like the players'
    ("scouts", "rank"): (0, 15),
    ("players", "height"): (150, 255),              # unconvert: the sum is a byte
    ("players", "shirt"): (1, 99),                  # the database's range, initteam SET_LIMITS
    ("players", "policy"): (0, 24),                 # the 25 policies (manager +0x34)
    ("players", "tendency"): (0, 4),                # the match reads 5 or more as 4
    ("managers", "policy"): (0, 24),
    ("managers", "manager_drill"): (-1, DRILL_COUNT - 1),
    ("managers", "coach_drill"): (-1, DRILL_COUNT - 1),
}
EDIT_RANGES.update((("managers", f), (1, 5)) for f in (
    "attacking", "possession", "centre_side", "left_right", "press_line", "press", "offside"))
EDIT_RANGES.update((("players", f), (0, top)) for f, top in KIT_STYLE_MAX)

# Fields whose values have names: value n is names[n].
EDIT_NAMES = {
    ("players", "position"): POSITION_NAMES + ("none",),
    ("players", "leg"): LEGS,
    ("players", "style"): STYLES,
    ("players", "sleeves"): SLEEVES,
    ("players", "gk_pants"): ("short", "long"),
    ("managers", "job"): JOB_NAMES,
    ("managers", "select_policy"): SELECT_POLICIES,
    ("managers", "match_policy"): MATCH_POLICIES,
    ("managers", "training_policy"): TRAINING_POLICIES,
    ("managers", "rest_policy"): REST_POLICIES,
    ("managers", "formation"): FORMATIONS,
    ("managers", "attack_pattern"): ATTACK_PATTERNS,
    ("scouts", "search"): SEARCHES + ("none",),
}

# Multi-value fields whose items have names: item i is names[i].
ITEM_NAMES = {
    ("players", "dissatis"): DISSATIS,
    ("players", "growth"): GROWTH,
    ("players", "tendency"): TENDENCY,
    ("players", "ability"): ABILITY_NAMES,
    ("managers", "ability"): STAFF_ABILITY_NAMES,
    ("scouts", "ability"): SCOUT_ABILITY_NAMES,
}


def field_spec(kind, fname):
    """(name, offset, bits, count, conversion) of a field."""
    spec = next((f for f in FIELDS[kind] if f[0] == fname), None)
    if spec is None:
        raise ValueError("%s have no field %r" % (kind, fname))
    return spec


def edit_spec(kind, fname):
    """How an editor may change a field: ("choice", [values]) for a field
    with listed or named values, ("bits", n) for a bit mask of n named bits,
    ("range", low, high), or None for a field with no name yet."""
    _, _, bits, _, conv = field_spec(kind, fname)
    if fname.startswith("f_"):
        return None
    if fname == "skills":
        return ("bits", len(SKILLS))
    if conv == "status":
        return ("choice", list(STATUS))
    if conv in ("ability", "ability7"):
        return ("choice", list(ABILITY))
    if fname == "nation":
        return ("choice", list(range(1, NATION_COUNT + 1)))
    if (kind, fname) in EDIT_NAMES:
        return ("choice", list(range(len(EDIT_NAMES[kind, fname]))))
    if (kind, fname) in EDIT_RANGES:
        return ("range",) + EDIT_RANGES[kind, fname]
    lo, hi = convert(conv, 0, bits), convert(conv, (1 << bits) - 1, bits)
    if conv == "signed":
        lo, hi = -(1 << (bits - 1)), (1 << (bits - 1)) - 1
    return ("range", lo, hi)


def value_label(kind, fname, value, nations=None):
    """A shown value with its name, if it has one: "3 DF-C"."""
    if fname == "nation" and nations and value in nations:
        return "%d %s" % (value, nations[value])
    names = EDIT_NAMES.get((kind, fname))
    if names and 0 <= value < len(names):
        return "%d %s" % (value, names[value])
    if fname in ("manager_drill", "coach_drill") and value == -1:
        return "-1 none"
    return str(value)


def item_label(kind, fname, i):
    """The name of item i of a multi-value field, or the index."""
    names = ITEM_NAMES.get((kind, fname))
    return names[i] if names and i < len(names) else str(i)


# --- commands ----------------------------------------------------------------

def check(db):
    """Problems with the layout, as a list of strings."""
    probs = []
    if db.version[:1] == b"0":
        probs.append("header starts with '0': initBpmaster would skip it")
    for kind, fields, size in zip(KINDS, (PLAYER_FIELDS, MANAGER_FIELDS, SCOUT_FIELDS), db.sizes):
        if field_bits(fields) > size * 8:
            probs.append("%s: %d bits of fields in a %d-byte record" % (kind, field_bits(fields), size))
    if db.data and len(db.data) != db.expected_size():
        probs.append("records entry is %d bytes, header says %d" % (len(db.data), db.expected_size()))
    for name, arr in (("entry 2", db.entry2), ("entry 3", db.rank_values)):
        if len(arr) != db.counts[0]:
            probs.append("%s has %d values for %d players" % (name, len(arr), db.counts[0]))
    if len(db.entry2) == len(db.rank_values) == db.counts[0]:
        probs += ranking_problems(db)
    return probs


def cmd_info(paths):
    for path in paths:
        try:
            db = PbData(path)
        except (ValueError, struct.error) as e:
            print("%s  !! %s" % (path, e))
            continue
        probs = check(db)
        print("%s  version %r  counts %s  sizes %s  header +0x14 %d  +0x24 %d%s" % (
            path, db.version.decode("latin-1"), "/".join(map(str, db.counts)),
            "/".join(map(str, db.sizes)), db.field_14, db.field_24,
            "  !! " + "; ".join(probs) if probs else ""))
        if not db.data:
            print("  records entry is empty (no player data in this pack)")
            continue
        for kind in KINDS:
            recs = list(db.records(kind))
            bad_names = sum(1 for r in recs if r.name_tail.strip(b"\0"))
            spare = sum(1 for r in recs if r.spare)
            empty = sum(1 for r in recs if not r.name)
            nations = [r.fields["nation"] for r in recs]
            line = "  %-8s %6d records  %d/%d bits used  %d unnamed  nations %d-%d" % (
                kind, len(recs), recs[0].used_bits if recs else 0,
                db.sizes[KINDS.index(kind)] * 8, empty, min(nations), max(nations))
            p = []
            if bad_names:
                p.append("%d names with bytes after the terminator" % bad_names)
            if spare:
                p.append("%d records with non-zero padding bits" % spare)
            if kind == "players":
                pos = [x for r in recs for x in r.fields["position"]]
                if max(pos) > 13:
                    p.append("position above 13")
                if max(s for r in recs for s in r.fields["style"]) >= len(STYLES):
                    p.append("play style above %d" % (len(STYLES) - 1))
                for fname, top in KIT_STYLE_MAX:
                    if max(r.fields[fname] for r in recs) > top:
                        p.append("%s above %d" % (fname, top))
            print(line + ("  !! " + "; ".join(p) if p else ""))
        players = list(db.records("players"))
        breaks = ranking_breaks(db.entry2, players)
        print("  entry 2 ranks players 0-%d by rank, position, nation%s" % (
            RANKED - 1, "  !! %d places out of order" % breaks if breaks else ""))
        for fname in ("age", "height", "weight", "shirt", "rank"):
            vals = [r.fields[fname] for r in players]
            print("  players %-7s %d-%d" % (fname, min(vals), max(vals)))
        ab = [a for r in players for a in r.fields["ability"]]
        print("  players ability %d-%d over %d values" % (min(ab), max(ab), len(ab)))
        print("  players kit style  %s" % "  ".join(
            "%s %d-%d" % (f, min(r.fields[f] for r in players), max(r.fields[f] for r in players))
            for f, _ in KIT_STYLE_MAX))
        for kind in ("managers", "scouts"):
            vals = [r.fields["age"] for r in db.records(kind)]
            print("  %-8s age     %d-%d" % (kind, min(vals), max(vals)))


def summary(r, nations):
    f = r.fields
    nat = nations.get(f["nation"], str(f["nation"]))
    if r.kind == "players":
        pos = "/".join(position_name(p) for p in f["position"] if p != 13) or "-"
        leg = ("R" if f["leg"] & 1 else "L") + ("+" if f["leg"] & 2 else " ")
        return "%5d  %-19s %-16s age %2d  %3dcm %3dkg  %s  pos %-14s shirt %2d  rank %2d" % (
            r.db_id, r.name, nat, f["age"], f["height"], f["weight"], leg, pos, f["shirt"], f["rank"])
    if r.kind == "managers":
        return "%5d  %-19s %-16s age %2d  %-14s status %5d" % (
            r.db_id, r.name, nat, f["age"], JOB_ROLE.get(f["job"], "manager"), f["req_status"])
    return "%5d  %-19s %-16s age %2d  status %5d" % (r.db_id, r.name, nat, f["age"], f["req_status"])


def cmd_list(path, kind, find, nations):
    db = PbData(path)
    for r in db.records(kind):
        if find and find.lower() not in r.name.lower():
            continue
        print(summary(r, nations))


def cmd_show(path, ids, nations):
    db = PbData(path)
    weights = hex_weights(path)
    for text in ids:
        kind, index = parse_id(text)
        r = db.record(kind, index)
        print(summary(r, nations))
        for fname, off, bits, count, conv in FIELDS[kind]:
            v = r.fields[fname]
            raw = r.raw_fields[fname]
            shown = " ".join(map(str, v)) if isinstance(v, list) else str(v)
            if conv not in (None, "ability", "ability7") and v != raw:
                shown += "  (stored %s)" % (" ".join(map(str, raw)) if isinstance(raw, list) else raw)
            print("    +%#04x %-15s %2d bit%s  %s" % (off, fname, bits,
                                                   " x%-2d" % count if count > 1 else "    ", shown))
        if kind == "managers":
            f = r.fields
            print("    job       %s" % listed(JOB_NAMES, f["job"]))
            print("    patterns  %s" % ", ".join(listed(ATTACK_PATTERNS, p) for p in f["attack_pattern"]))
            print("    formation %s" % ", ".join(listed(FORMATIONS, p) for p in f["formation"]))
            print("    drills    manager %s, coach %s  (training menu items)" % tuple(
                " ".join(str(d) for d in f[k] if d >= 0) or "none" for k in ("manager_drill", "coach_drill")))
            ab = f["ability"]
            for row in range(0, 48, 4):
                print("    " + "  ".join("%2d %-26s %2d" % (n, STAFF_ABILITY_NAMES[n], ab[n])
                                         for n in range(row, row + 4)))
            role = JOB_ROLE.get(f["job"], "manager")
            print("    as %-14s %s" % (role, "  ".join("%s %d" % lv for lv in staff_bars(ab, role))))
            if role != "manager":
                print("    as manager        %s" % "  ".join(
                    "%s %d" % lv for lv in average_bars(ab, JOB_BARS["manager"])))
        if kind == "scouts":
            print("    searches  %s" % (", ".join(listed(SEARCHES, s) for s in r.fields["search"]
                                               if s < len(SEARCHES)) or "none"))
            ab = r.fields["ability"]
            for row in range(0, 45, 3):
                print("    " + "  ".join("%2d %-26s %2d" % (n, SCOUT_ABILITY_NAMES[n], ab[n])
                                         for n in range(row, row + 3)))
            print("    screen    %s" % "  ".join("%s %d" % lv for lv in average_bars(ab, SCOUT_BARS)))
        if kind == "players":
            gk = r.fields["position"][0] == 0
            print("    skills    %s" % (", ".join(skill_names(r.fields["skills"])) or "none"))
            print("    styles    %s" % (", ".join(style_names(r.fields["style"])) or "none"))
            print("    dissatis  %s" % "  ".join(
                "%s %d" % kv for kv in zip(DISSATIS, r.fields["dissatis"])))
            ab = r.fields["ability"]
            for row in range(0, 64, 4):
                print("    " + "  ".join("%2d %-22s %2d" % (n, ability_name(n), ab[n])
                                         for n in range(row, row + 4)))
            print("    screen    %s" % "  ".join("%s %d" % lv for lv in bars(r.fields["ability"], gk)))
            print("    positions %s  (levels 0-4, forwards at the top, left centre right)" % aptitude_grid(
                aptitude(r.fields["ability"], r.fields["position"])[1]))
            if weights:
                print("    hexagon   %s" % "  ".join(
                    "%d:%d" % hv for hv in enumerate(hexagon(r.fields["ability"], weights, gk))))
            print("    entry 2 %d, entry 3 %d%s" % (
                db.entry2[index], db.rank_values[index],
                "" if index < RANK_FROM_ENTRY3 else " (rank read from +0x18 instead)"))


def cmd_csv(path, kind, out_path):
    db = PbData(path)
    header = ["id", "name"]
    for fname, _, _, count, _ in FIELDS[kind]:
        header += [fname] if count == 1 else ["%s_%d" % (fname, i) for i in range(count)]
    if kind == "players":
        header += ["entry2", "entry3"]
        header += [label for label, _ in BARS_COMMON]
        header += ["%s/%s" % (f, g) for (f, _), (g, _) in zip(BARS_FIELD, BARS_GK)]
    elif kind == "managers":
        header += [label for label, _ in STAFF_BARS + JOB_BARS["manager"]]
        header += ["job_bar_%d" % i for i in range(6)]
    else:
        header += [label for label, _ in SCOUT_BARS]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        n = 0
        for r in db.records(kind):
            row = [r.db_id, r.name]
            for fname, _, _, count, _ in FIELDS[kind]:
                v = r.fields[fname]
                row += v if count > 1 else [v]
            if kind == "players":
                row += [db.entry2[r.index], db.rank_values[r.index]]
                row += [v for _, v in bars(r.fields["ability"], r.fields["position"][0] == 0)]
            elif kind == "managers":
                role = JOB_ROLE.get(r.fields["job"], "manager")
                row += [v for _, v in staff_bars(r.fields["ability"], "manager")]
                job = [v for _, v in average_bars(r.fields["ability"], JOB_BARS[role])]
                row += job + [""] * (6 - len(job))
            else:
                row += [v for _, v in average_bars(r.fields["ability"], SCOUT_BARS)]
            w.writerow(row)
            n += 1
    print("%s: %d %s" % (out_path, n, kind))


def cmd_roundtrip(paths, sles=None):
    for path in paths:
        try:
            db = PbData(path)
        except (ValueError, struct.error) as e:
            print("%s  !! %s" % (path, e))
            continue
        if not db.data:
            print("%s  records entry is empty, nothing to rebuild" % path)
            continue
        records = {k: list(db.records(k)) for k in KINDS}
        bad = [r.db_id for k in KINDS for r in records[k] if r.encode() != r.raw]
        out = rebuild(db, encode_records(records))
        probs = []
        if bad:
            probs.append("records differ: %s%s" % (", ".join(map(str, bad[:10])),
                                                  " ..." if len(bad) > 10 else ""))
        if out != db.file:
            probs.append("rebuilt pack is not byte-identical")
        print("%s  %d records re-encoded, %d differ; pack %s%s" % (
            path, sum(len(v) for v in records.values()), len(bad),
            "identical" if out == db.file else "differs",
            "  !! " + "; ".join(probs) if probs else ""))
        if sles:
            # Re-sorting the unedited records must give back entries 2 and 3
            # and the executable's group table exactly.
            entry2, entry3, table = build_ranking(records["players"], db.entry2)
            _, held = sles_group_table(sles)
            p = [name for name, a, b in (("entry 2", entry2, db.entry2),
                                         ("entry 3", entry3, db.rank_values),
                                         ("group table", table, held)) if list(a) != list(b)]
            print("%s  ranking rebuilt: entries 2 and 3, %s group table at %#x %s%s" % (
                path, sles, group_table_address(sles), "differ" if p else "identical",
                "  !! %s differ" % ", ".join(p) if p else ""))


def _parse_assign(text):
    """name=Foo, age=30, ability.15=99 -> (field, index, value text)."""
    key, value = text.split("=", 1)
    index = None
    if "." in key:
        key, idx = key.split(".", 1)
        index = int(idx, 0)
    return key, index, value


def apply_value(r, fname, index, text):
    """Set one field from its text. Returns (old, new) shown values."""
    if fname == "name":
        old = r.name
        r.set_name(text)
        return old, r.name
    old = r.set(fname, int(text, 0), index)
    return old, (r.fields[fname][index] if index is not None else r.fields[fname])


def _load_for_edit(src, out_path):
    if os.path.abspath(out_path) == os.path.abspath(src):
        raise SystemExit("refusing to overwrite the input; write to a new file")
    db = PbData(src)
    if not db.data:
        raise SystemExit("%s has no records" % src)
    return db, {k: list(db.records(k)) for k in KINDS}


def write_pack(out_path, db, records, sles=None):
    """Write the edited pack. With sles = (in, out), also re-sort entries 2
    and 3 and write a copy of the executable with the matching group table;
    without it, entries 2 and 3 stay as they were."""
    players = records["players"]
    entry2 = entry3 = None
    if sles:
        sles_in, sles_out = sles
        if os.path.abspath(sles_out) == os.path.abspath(sles_in):
            raise SystemExit("refusing to overwrite the input executable; write to a new file")
        off, held = sles_group_table(sles_in)
        _, _, before = build_ranking(list(db.records("players")), db.entry2)
        if held != before:
            raise SystemExit("%s: the group table at %#x doesn't match %s's ranking; give the "
                             "executable that goes with this pack"
                             % (sles_in, group_table_address(sles_in), db.path))
        try:
            entry2, entry3, table = build_ranking(players, db.entry2)
        except ValueError as e:
            raise SystemExit(str(e))
        with open(sles_in, "rb") as f:
            exe = bytearray(f.read())
        exe[off:off + 4 * len(table)] = struct.pack("<%di" % len(table), *table)
        with open(sles_out, "wb") as f:
            f.write(exe)
        moved = sum(1 for a, b in zip(entry2, db.entry2) if a != b)
        print("%s: group table at %#x, %d of %d starts changed; entries 2 and 3 re-sorted, "
              "%s" % (sles_out, group_table_address(sles_in), sum(1 for a, b in zip(table, held) if a != b),
                      len(table), _plural(moved, "place") + " changed"))
    else:
        breaks = ranking_breaks(db.entry2, players)
        if breaks:
            print("note: the edits put entry 2's ranking out of (rank, main position,\n"
                  "      nationality) order in %s. The game takes these players' rank and\n"
                  "      main position from their old place, so it still treats them as\n"
                  "      before. Add --sles <SLES_541.51> <out SLES> to re-sort the ranking\n"
                  "      and write the executable that goes with it\n"
                  "      (DOC/PBDATA_FORMAT.md#entries-2-and-3)." % _plural(breaks, "place"))
    with open(out_path, "wb") as f:
        f.write(rebuild(db, encode_records(records), entry2, entry3))


def _plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


def cmd_set(src, out_path, args, sles=None):
    db, records = _load_for_edit(src, out_path)
    r, changes = None, 0
    for a in args:
        if "=" not in a:
            kind, index = parse_id(a)
            if not 0 <= index < len(records[kind]):
                raise SystemExit("%s: no such record" % a)
            r = records[kind][index]
            continue
        if r is None:
            raise SystemExit("give a record id before %r" % a)
        fname, index, text = _parse_assign(a)
        try:
            old, new = apply_value(r, fname, index, text)
        except ValueError as e:
            raise SystemExit("%d %s: %s" % (r.db_id, r.name, e))
        label = fname if index is None else "%s.%d" % (fname, index)
        print("%5d  %-19s %s: %s -> %s" % (r.db_id, r.name, label, old, new))
        changes += 1
    write_pack(out_path, db, records, sles)
    print("%s: %s" % (out_path, _plural(changes, "change")))


def cmd_import(src, out_path, kind, csv_path, sles=None):
    """Apply a CSV written by `csv`, possibly edited. Only values that differ
    from the pack are written. Other columns (the bars, entry2/entry3) are
    derived and ignored."""
    db, records = _load_for_edit(src, out_path)
    columns = {"name": ("name", None)}
    for fname, _, _, count, _ in FIELDS[kind]:
        if count == 1:
            columns[fname] = (fname, None)
        else:
            columns.update(("%s_%d" % (fname, i), (fname, i)) for i in range(count))
    changed_records = changes = 0
    with open(csv_path, newline="", encoding="utf-8") as f:
        for line_no, row in enumerate(csv.DictReader(f), 2):
            row_kind, index = parse_id(row["id"])
            if row_kind != kind or not 0 <= index < len(records[kind]):
                raise SystemExit("%s line %d: id %s is not one of the %s" % (
                    csv_path, line_no, row["id"], kind))
            r = records[kind][index]
            touched = False
            for col, text in row.items():
                if col not in columns or not text:
                    continue
                fname, i = columns[col]
                current = r.name if fname == "name" else (
                    r.fields[fname][i] if i is not None else r.fields[fname])
                if str(current) == text:
                    continue
                try:
                    old, new = apply_value(r, fname, i, text)
                except ValueError as e:
                    raise SystemExit("%s line %d, %s: %s" % (csv_path, line_no, col, e))
                print("%5d  %-19s %s: %s -> %s" % (r.db_id, r.name, col, old, new))
                changes += 1
                touched = True
            changed_records += touched
    write_pack(out_path, db, records, sles)
    print("%s: %s in %s" % (out_path, _plural(changes, "change"),
                            _plural(changed_records, "record")))


def _opt2(args, flag):
    """A flag with two values (--sles IN OUT), as a tuple, or None."""
    if flag in args:
        i = args.index(flag)
        if len(args) < i + 3:
            raise SystemExit("%s needs two paths" % flag)
        value = (args[i + 1], args[i + 2])
        del args[i:i + 3]
        return value
    return None


def _opt(args, flag, default=None):
    if flag in args:
        i = args.index(flag)
        value = args[i + 1]
        del args[i:i + 2]
        return value
    return default


def main(argv):
    args = argv[2:]
    cmd = argv[1] if len(argv) > 1 else ""
    find = _opt(args, "--find")
    mes = _opt(args, "--mes")
    # --sles takes the executable to check against (roundtrip), or the
    # executable and where to write the patched copy (set, import).
    sles = _opt(args, "--sles") if cmd == "roundtrip" else _opt2(args, "--sles")
    if cmd == "info" and args:
        cmd_info(args)
        return 0
    if cmd in ("list", "show") and args:
        nations = nation_names(args[0], mes or default_mes(args[0]))
        if cmd == "list" and len(args) <= 2:
            kind = args[1] if len(args) == 2 else "players"
            if kind not in KINDS:
                raise SystemExit("kind must be one of %s" % ", ".join(KINDS))
            cmd_list(args[0], kind, find, nations)
            return 0
        if cmd == "show" and len(args) >= 2:
            cmd_show(args[0], args[1:], nations)
            return 0
    if cmd == "csv" and len(args) == 3 and args[1] in KINDS:
        cmd_csv(args[0], args[1], args[2])
        return 0
    if cmd == "roundtrip" and args:
        cmd_roundtrip(args, sles)
        return 0
    if cmd == "set" and len(args) >= 4:
        cmd_set(args[0], args[1], args[2:], sles)
        return 0
    if cmd == "import" and len(args) == 4 and args[2] in KINDS:
        cmd_import(args[0], args[1], args[2], args[3], sles)
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
