# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""The player editor's call names, rebuilt from PAL's spoken surnames
(Let's Make a Soccer Team!, PS2).

The editor (PLAYEREDIT_MODULE, DLL/YRSTPRG.REL) asks which name the
commentator should call your player by. The Japanese release lists 22,539
readings (MES.PAC 2000:10000-32538, four hidden ones to 32542) under 45
kana initials, and its commentary plays each one: GAMEPRG.REL 0x1b7f2c
takes clips WCEP_NAME_F[choice] and WCEP_NAME_S[choice] for the player's
two name calls. PAL kept the list's code and tables but replaced the
names with "dummy", and its commentary (GAMEPRG.REL 0x1b89dc) plays clip 1
(WC0000, the sound every unnamed player gets) whatever you pick.
DOC/EMBLEM_DIR.md#the-call-names holds the details.

PAL's commentary does speak 2,238 names (clips ENG_BA_WCP_*_EV, with the
_EX version one clip on) for the 5,116 players of EU_WCP_NAME_F.TBL that
have one. This tool turns them into the editor's list:

  - each clip gets the word its players share in PBDATA_EU.PAC, or a lone
    player's last word; one clip per word, sorted
  - the names go to MES.PAC 2000:10000 on, in the five European languages
  - the 45 initials (YRSTPRG.REL 0x328b0, {u32 count, u16 start, u16 0})
    become letters, the big letters split ("Ca-Ch"), laid out in the
    editor's 10 x 5 grid (0x32a18, -1 an empty cell) with group labels
    (2000:1094-1103) and initial labels (2000:1104-1148)
  - WCEP_NAME_F (table 13 of SOUNDDAT.PAC) gets each name's _EV clip, 0
    past the list
  - GAMEPRG.REL 0x1b89dc reads it as the Japanese release does: _EV from
    the table, _EX = _EV + 1, both 0 for a row with no clip

The labels come from the players' names, not from listening: where a
clip's players disagree the word is a guess (`list` marks those).

Usage:
    python SRC/callnames.py info <DAT dir>            # the list's layout, checks
    python SRC/callnames.py list <DAT dir> [out.csv]  # row, name, clip, clip file name, players
"""

import collections
import csv
import os
import re
import struct
import sys
import tempfile
import unicodedata

CATEGORY = 2000
NAME_FIRST = 10000
GROUP_FIRST, GROUPS = 1094, 10            # group labels
INITIAL_FIRST, INITIALS = 1104, 45        # initial labels
EU_LANGS = (1, 2, 3, 4, 5)

# YRSTPRG.REL: the initials' {u32 count, u16 start, u16 0} rows (read at
# 0x118f8, passed to the list built at 0x6108) and the 10 x 5 grid of
# initial numbers on the initials screen (read at 0x118cc; -1 an empty
# cell, a number past 44 reads as 0).
INITIAL_TABLE = 0x328b0
GRID_TABLE = 0x32a18
# The group menu: YRSTPRG.REL 0x11310 shows 10 groups (labels from 1094)
# for Localize_GetLanguage 0, Japanese, and 5 for any other; 0x113e0 and
# 0x114d8 open a group only below 10 for Japanese and below 5 for the
# others; 0x11718 takes each group's initials from 0x32838 ({count, first
# label - 1000}, the kana shape, 10 rows) for Japanese and from 0x32888
# (PAL's 5 rows) for the others. The words below give every language the
# Japanese menu, which matches ROW_SHAPE: (offset, retail, new).
GROUP_TABLE = 0x32838
MENU_WORDS = (
    (0x11334, 0x1440000b, 0),            # bnez $v0 -> nop: 10 groups listed
    (0x11464, 0x2a020005, 0x2a02000a),   # slti $v0,$s0,5 -> 10: a group opens
    (0x11514, 0x2a020005, 0x2a02000a),   # the same, the second opener
    (0x1173c, 0x14400011, 0))            # bnez $v0 -> nop: initials from 0x32838
GRID_ROWS, GRID_COLS = 10, 5
ROW_SHAPE = (5, 5, 5, 5, 5, 5, 5, 3, 5, 2)    # initials a row, as on the retail grid

# SOUNDDAT.PAC: table 13 (group B entry 2), WCEP_NAME_F, 22,821 rows x 1.
WCEP_AT = 0x17e4e0
WCEP_ROWS = 22821

# GAMEPRG.REL 0x1b89dc-0x1b8a10: an edited player's name calls. The words
# at 0x1b89e4 and 0x1b89f0 carry J26 relocations and stay local jals.
CODE_AT = 0x1b89dc
CODE_OLD = (0x967001c8, 0x0280202d, 0x0c002a30, 0x24060002, 0x0040202d,
            0x0c06f260, 0x0200282d, 0x10400004, 0x24030001, 0xa6430000,
            0x10000003, 0xa6430002, 0xa6400000, 0xa6400002)
CODE_NEW = (
    0x966701c8,   # lhu   $a3, 0x1c8($s3)    the call-name row
    0x00e0802d,   # move  $s0, $a3           (as PAL left it)
    0x0c002a30,   # jal   0xa8c0             group B table ...
    0x24060002,   # addiu $a2, $zero, 2      ... 2, WCEP_NAME_F
    0x0040202d,   # move  $a0, $v0
    0x0c06e283,   # jal   0x1b8a0c           the stub below
    0x24050001,   # addiu $a1, $zero, 1      one column
    0xa6420000,   # sh    $v0, 0($s2)        _EV clip
    0x0002182b,   # sltu  $v1, $zero, $v0
    0x00431021,   # addu  $v0, $v0, $v1      _EX = _EV + 1, 0 stays 0
    0x10000003,   # b     0x1b8a14           the record's -1, as before
    0xa6420002,   # sh    $v0, 2($s2)
    0x10000fe2,   # b     0x1bc998           table lookup (table, 1, row, column)
    0x0000302d,   # move  $a2, $zero         column 0
)


# What a clip says, heard (Nexxus's listening, 2026-12-03), where the
# players' names don't tell: two players who disagree, and clips that say
# more than one word. These are names of their own in the list.
HEARD = {                 # clip: name   (the clip's file)
    4811: "Manchev",          # ENG_BA_WCP_0368_EV
    5193: "Santa Cruz",       # ENG_BA_WCP_0559_EV
    5517: "Trabelsi",         # ENG_BA_WCP_0721_EV
    5559: "Huysegems",        # ENG_BA_WCP_0742_EV
    5769: "Van Dijk",         # ENG_BA_WCP_0847_EV
    5835: "Rui Costa",        # ENG_BA_WCP_0880_EV
    6427: "De Los Santos",    # ENG_BA_WCP_1176_EV
    6573: "De La Pena",       # ENG_BA_WCP_1249_EV
    6705: "Dario Silva",      # ENG_BA_WCP_1315_EV
    6725: "Curro Torres",     # ENG_BA_WCP_1325_EV
    6781: "Jose Mari",        # ENG_BA_WCP_1353_EV
    6919: "Gabri",            # ENG_BA_WCP_1422_EV
    6959: "De Jong",          # ENG_BA_WCP_1442_EV
    6993: "Paulo Ferreira",   # ENG_BA_WCP_1459_EV
    7391: "Julio Cesar",      # ENG_BA_WCP_1742_EV
    8073: "Di Canio",         # ENG_BA_WCP_2083_EV
    8811: "Luis Garcia",      # ENG_BA_WCP_2510_EV
    9411: "Carrera",          # ENG_BA_WCP_2810_EV
    10155: "Martin",          # ENG_BA_WCP_3182_EV (Martin Palermo)
}
# Words a surname starts with, which the commentary says with it
# ("Van Dijk", "De Jong", "Di Canio", "Santa Cruz": Nexxus's listening).
PARTICLES = {"van", "von", "de", "der", "den", "di", "da", "das", "do", "dos", "del",
             "della", "la", "le", "los", "du", "santa", "ten", "ter"}


def tbl_rows(data):
    """The ids of a .TBL (u16 BE rows, u8 cols, u16 BE ids)."""
    rows, cols = struct.unpack(">H", data[:2])[0], data[2]
    return list(struct.unpack(">%dH" % (rows * cols), data[3:3 + 2 * rows * cols]))


def _words(name):
    return [w for w in re.split(r"[ .]+", name) if len(w) > 1]


def _key(text):
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()


def clip_players(pbdata_bytes, wcp_name_f):
    """{clip: [player names]} for the players with a spoken name. Row 0 of
    EU_WCP_NAME_F is a dummy; row p + 1 is player p."""
    import pbdata
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "PBDATA_EU.PAC")
        with open(path, "wb") as g:
            g.write(pbdata_bytes)
        db = pbdata.PbData(path)
        recs = list(db.records(pbdata.KINDS[0]))
    ids = tbl_rows(wcp_name_f)
    by = collections.defaultdict(list)
    for p, r in enumerate(recs):
        if ids[p + 1] > 1:
            by[ids[p + 1]].append(r.name)
    return by


def label_of(names):
    """(word, doubtful) for a clip's players: the word most of them share,
    or a lone player's last word. Doubtful: the players disagree."""
    distinct = sorted(set(names))
    count = collections.Counter()
    for n in distinct:
        count.update(sorted(set(w.title() for w in _words(n))))
    if len(distinct) > 1:
        # ties go to the first word in order: a set's order changes from
        # run to run, and a build must not
        word, n = min(count.items(), key=lambda kv: (-kv[1], kv[0]))
        if n > 1:
            return word, n < len(distinct)
    w = _words(distinct[0])
    if not w:
        return distinct[0], len(distinct) > 1
    k = len(w) - 1
    while k > 0 and w[k - 1].lower() in PARTICLES:
        k -= 1
    return " ".join(x.title() for x in w[k:]), len(distinct) > 1


def entries(by):
    """[(name, clip, players, doubtful)], sorted, one clip per name (the
    lowest)."""
    seen = {}
    for clip in sorted(by):
        word, doubt = (HEARD[clip], False) if clip in HEARD else label_of(by[clip])
        if word not in seen:
            seen[word] = (word, clip, sorted(set(by[clip])), doubt)
    return sorted(seen.values(), key=lambda e: (_key(e[0]), e[0]))


def layout(names):
    """(initials, grid, groups): initials = [(label, start, count)] in list
    order, 45 of them (every letter, the big ones split); grid = 50 initial
    numbers or -1, five a row; groups = 10 labels."""
    letters = collections.OrderedDict()
    for i, n in enumerate(names):
        letters.setdefault(_key(n)[:1].upper(), []).append(i)
    slots = {k: 1 for k in letters}
    for _ in range(INITIALS - len(slots)):          # D'Hondt: the biggest runs split
        k = max(slots, key=lambda k: len(letters[k]) / (slots[k] + 1))
        slots[k] += 1
    spans = []
    for k, rows in letters.items():
        parts = slots[k]
        for j in range(parts):
            part = rows[len(rows) * j // parts:len(rows) * (j + 1) // parts]
            spans.append((k, parts, part))
    letter = [re.sub(r"[^a-z]", "", _key(n)) for n in names]

    def prefix(word, other):
        # the shortest prefix (2 or 3 letters) that tells word from other:
        # the cells held one letter, so longer labels may not fit
        n = 2
        while n < min(len(word), 3) and word[:n] == other[:n]:
            n += 1
        return word[:n].title()

    initials = []
    for i, (k, parts, part) in enumerate(spans):
        if parts == 1:
            label = k
        else:
            first, last = letter[part[0]], letter[part[-1]]
            before = letter[part[0] - 1] if part[0] else ""
            after = letter[part[-1] + 1] if part[-1] + 1 < len(names) else ""
            a = prefix(first, before) if before[:1] == first[:1] else first[:2].title()
            b = prefix(last, after) if after[:1] == last[:1] else last[:2].title()
            label = "%s-%s" % (a, b)
        initials.append((label, part[0], len(part)))
    # The Japanese release's row shape (ア～オ ... ワ～ン), which the
    # initials screen is known to draw.
    grid, groups, k = [], [], 0
    for size in ROW_SHAPE:
        r = list(range(k, k + size))
        k += size
        grid += r + [-1] * (GRID_COLS - size)
        groups.append(initials[r[0]][0].split("-")[0] + "-" + initials[r[-1]][0].split("-")[-1])
    return initials, grid, groups


def build(pbdata_bytes, wcp_name_f):
    """Everything the switch writes: entries, initials, grid, groups, and
    the bytes of each table and of the code."""
    es = entries(clip_players(pbdata_bytes, wcp_name_f))
    if len(es) > WCEP_ROWS:
        raise ValueError("%d names, the table holds %d" % (len(es), WCEP_ROWS))
    initials, grid, groups = layout([e[0] for e in es])
    if len(initials) != INITIALS:
        raise ValueError("%d initials, expected %d" % (len(initials), INITIALS))
    return {
        "entries": es, "initials": initials, "grid": grid, "groups": groups,
        "initial_bytes": b"".join(struct.pack("<IHH", c, s, 0) for _, s, c in initials),
        "grid_bytes": b"".join(struct.pack("<i", g) for g in grid),
        "wcep": struct.pack(">HB", WCEP_ROWS, 1) + b"".join(
            struct.pack(">H", es[i][1] if i < len(es) else 0) for i in range(WCEP_ROWS)),
        "code_old": b"".join(struct.pack("<I", w) for w in CODE_OLD),
        "code": b"".join(struct.pack("<I", w) for w in CODE_NEW),
    }


def texts(b):
    """{message id: text} in category 2000: names, group and initial labels."""
    out = {NAME_FIRST + i: e[0] for i, e in enumerate(b["entries"])}
    out.update({GROUP_FIRST + i: g for i, g in enumerate(b["groups"])})
    out.update({INITIAL_FIRST + i: s for i, (s, _, _) in enumerate(b["initials"])})
    return out


def set_texts(pack, b):
    """Write the names and labels into an open mbb.MesPack, in every
    European language (adding the labels PAL left out). Returns the number
    of messages changed."""
    changed = 0
    for lang in EU_LANGS:
        for rid, text in texts(b).items():
            if pack.add(CATEGORY, lang, rid, text):
                changed += 1
            elif pack.text(CATEGORY, lang, rid) != text:
                pack.set(CATEGORY, lang, rid, 0, text)
                changed += 1
    return changed


def read_dat(dat):
    with open(os.path.join(dat, "PARAM", "PBDATA_EU.PAC"), "rb") as g:
        pb = g.read()
    with open(os.path.join(dat, "GAME", "EU_WCP_NAME_F.TBL"), "rb") as g:
        wcp = g.read()
    return build(pb, wcp)


def cmd_info(dat):
    b = read_dat(dat)
    es = b["entries"]
    print("%d names from %d players; %d doubtful (the players disagree)" % (
        len(es), sum(len(e[2]) for e in es), sum(1 for e in es if e[3])))
    for g in range(GRID_ROWS):
        cells = [i for i in b["grid"][g * GRID_COLS:(g + 1) * GRID_COLS] if i >= 0]
        print("  %d %-9s %s" % (GROUP_FIRST + g, b["groups"][g], "  ".join(
            "%s(%d)" % (b["initials"][i][0], b["initials"][i][2]) for i in cells)))
    with open(os.path.join(dat, "GAME", "SOUNDDAT.PAC"), "rb") as g:
        g.seek(WCEP_AT)
        head = g.read(3)
    if struct.unpack(">HB", head) != (WCEP_ROWS, 1):
        print("  !! SOUNDDAT.PAC 0x%x is not WCEP_NAME_F (%d x 1)" % (WCEP_AT, WCEP_ROWS))
    return 0


def cmd_list(dat, out=None):
    import sounddat
    b = read_dat(dat)
    fname = sounddat.load_fname(os.path.join(dat, "GAME", "FNAMEEN"))
    g = open(out, "w", encoding="utf-8", newline="") if out else sys.stdout
    w = csv.writer(g)
    w.writerow(("row", "name", "clip", "clip_name", "doubtful", "players"))
    for i, (name, clip, players, doubt) in enumerate(b["entries"]):
        w.writerow((i, name, clip, fname[clip], "yes" if doubt else "", "; ".join(players)))
    if out:
        g.close()
    return 0


def main(argv):
    if len(argv) == 3 and argv[1] == "info":
        return cmd_info(argv[2])
    if len(argv) in (3, 4) and argv[1] == "list":
        return cmd_list(*argv[2:])
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
