# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""The credits roll: the lines behind `patch_disc.py --mod credits` (every
LMASTER edition, the title-screen group), for Let's Make a Soccer Team!
(PS2). Nexxus's idea and choices, 2026-12-08 (DOC/CREDITS.md,
DOC/LMASTER_MOD.md#credits).

The roll that follows an ending (winning the 1st Division or the Champions
League) is message category 493 of MESSAGE/MES.PAC, one line per id, read
in id order by WP::CScrollPlate_Task (SIMPRG.REL 0xab718; its update
0xab9b0 compares each line with "PAUSE", "END" and "SPACE", the strings at
0x226218-0x226228). "SPACE" is an empty line and "END" stops the roll; a
heading starts at the left and a name is indented four spaces. Every
language's file has 500 lines. The European roll ends at id 391 and the
Japanese one at 281; the lines after END are spare "SPACE" lines.

The switch writes the repository's own credits after the retail ones, where
the retail END was: two empty lines, "LMAST Reverse", then a heading for
each section of CONTRIBUTORS.md whose table lists people (its first column
headed Name or Contributor) with the first bold name of each row, then
"LMASTER Special Thanks" with the LMAST/SFCC Discord, then "LMASTers"
with the holders of the Discord's LMASTer role, then "Ko-fi Supporters";
both lists are SPONSORS.md's, under its "## LMASTers" and
"## Ko-fi supporters" headings (a line "- <name>" each). Then END. The retail credits are left as they are. A line may be
at most 30 characters with its indent, the longest the retail roll has,
and must be in the language's character set.

PAL's languages 1-6 get the lines; its slot 0 (Japanese text the PAL game
never shows) is left alone. The Japanese release's roll is slot 0.

Usage:
    python credits.py info <DAT> [--contributors <file>] [--sponsors <file>]
        # the roll each language would get; !! on a problem

The files default to the repository's CONTRIBUTORS.md and SPONSORS.md.
"""
import os
import re
import sys
import tempfile

import mbb

CATEGORY = 493
SPACE, END, PAUSE = "SPACE", "END", "PAUSE"
INDENT = "    "                 # a name's indent in the retail roll
WIDTH = 30                      # the longest retail line ("Director of European Marketing")
GAP = 2                         # empty lines between sections, as the retail roll has them
PAL_LANGS, JP_LANGS = tuple(range(1, 7)), (0,)
TITLE = "LMAST Reverse"
SPONSORS_HEADING = "Ko-fi Supporters"
SPONSORS_SECTION = "Ko-fi supporters"      # SPONSORS.md's section of them
# The LMASTer role on the LMAST/SFCC Discord, Nexxus's token of appreciation
# (2026-12-19): its holders follow the Discord under Special Thanks.
LMASTERS_HEADING = LMASTERS_SECTION = "LMASTers"
# The community, by Nexxus's wording (2026-12-08): CONTRIBUTORS.md lists it
# as a bullet, and its full name there is longer than a line may be.
SPECIAL_THANKS = ("LMASTER Special Thanks", ("LMAST/SFCC Discord",))
PEOPLE_COLUMNS = ("Name", "Contributor")    # a table of people in CONTRIBUTORS.md
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTRIBUTORS_FILE = os.path.join(ROOT, "CONTRIBUTORS.md")
SPONSORS_FILE = os.path.join(ROOT, "SPONSORS.md")

_BOLD = re.compile(r"\*\*(.+?)\*\*")
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def contributor_sections(text):
    """[(section, [names])] of CONTRIBUTORS.md: each `## ` section with a table of
    people, and the first bold name of each of its rows."""
    out, section, columns = [], None, None
    for line in text.splitlines():
        if line.startswith("## "):
            section, columns = line[3:].strip(), None
            continue
        if section is None or not line.startswith("|"):
            columns = None if not line.strip() else columns
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if columns is None:
            columns = cells
            continue
        if set(line.replace("|", "").strip()) <= set("-: "):
            continue                                        # the separator row
        if columns[0] not in PEOPLE_COLUMNS:
            continue
        bold = _BOLD.search(cells[0])
        if not bold:
            continue
        name = _LINK.sub(r"\1", bold.group(1)).strip()
        if not out or out[-1][0] != section:
            out.append((section, []))
        out[-1][1].append(name)
    return out


def section_names(text, section):
    """The names SPONSORS.md lists under its `## <section>` heading (case ignored), one
    `- <name>` line each, in its order."""
    names, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower() == section.lower()
        elif inside and line.startswith("- ") and line[2:].strip():
            names.append(line[2:].strip())
    return names


def lines_of(contributors, sponsors):
    """(lines, problems): the roll lines for the two files' texts."""
    lines, problems = [TITLE], []
    for section, names in contributor_sections(contributors):
        lines += [SPACE, section] + [INDENT + n for n in names]
    heading, names = SPECIAL_THANKS
    lines += [SPACE, heading] + [INDENT + n for n in names]
    names = section_names(sponsors, LMASTERS_SECTION)
    if names:
        lines += [SPACE, LMASTERS_HEADING] + [INDENT + n for n in names]
    names = section_names(sponsors, SPONSORS_SECTION)
    if names:
        lines += [SPACE] * GAP + [SPONSORS_HEADING] + [INDENT + n for n in names]
    for line in lines:
        if line != SPACE and line.strip() in (SPACE, END, PAUSE):
            problems.append("%r is one of the roll's markers" % line.strip())
        if len(line) > WIDTH:
            problems.append("%r: %d characters with its indent, more than the roll's %d"
                            % (line.strip(), len(line), WIDTH))
    if len(lines) == 1 + 2 + len(SPECIAL_THANKS[1]):
        problems.append("no names in either file")
    return lines, problems


def block(lines):
    """What goes where the retail END was: the gap, the lines, END."""
    return [SPACE] * GAP + list(lines) + [END]


def roll(pack, lang):
    """[(id, text)] of a language's roll."""
    if (CATEGORY, lang) not in pack.files:
        raise ValueError("%d_%d.mbb: no such file" % (CATEGORY, lang))
    m = pack.files[(CATEGORY, lang)][4]
    return [(rid, mbb.decode(t, lang)) for rid, t in m.records]


def place(rows, new):
    """(start, already): the id the block starts at, and whether it is there already.
    ValueError when the roll has no END, or has text after it, or no room."""
    texts = [t for _, t in rows]
    ends = [k for k, t in enumerate(texts) if t.strip() == END]
    if not ends:
        raise ValueError("no END line")
    end = ends[0]
    start = end - (len(new) - 1)
    if start >= 0 and texts[start:end + 1] == new:
        return rows[start][0], True                  # written before
    if any(t.strip() != SPACE for t in texts[end + 1:]):
        raise ValueError("text after END (id %d)" % rows[end][0])
    if end + len(new) > len(texts):
        raise ValueError("%d lines to add, but %d spare after END (id %d)" % (
            len(new) - 1, len(texts) - end - 1, rows[end][0]))
    ids = [r for r, _ in rows[end:end + len(new)]]
    if ids != list(range(ids[0], ids[0] + len(ids))):
        raise ValueError("the ids after END are not consecutive")
    return rows[end][0], False


def apply(pack, lines, langs):
    """Write the block into each language of `langs` in the MesPack `pack`; [problems]."""
    new = block(lines)
    problems = []
    for lang in langs:
        bad = []
        for line in lines:
            try:
                mbb.encode(line.replace("{", "{{"), lang)
            except ValueError as e:
                bad.append("%r: %s" % (line.strip(), e))
        if bad:
            problems += ["%d_%d: %s" % (CATEGORY, lang, b) for b in bad]
            continue
        try:
            rows = roll(pack, lang)
            start, already = place(rows, new)
            if already:
                continue
            for k, text in enumerate(new):
                pack.set(CATEGORY, lang, start + k, 0, text.replace("{", "{{"))
        except ValueError as e:
            problems.append("%d_%d: %s" % (CATEGORY, lang, e))
    return problems


def read_lines(contributors_path=CONTRIBUTORS_FILE, sponsors_path=SPONSORS_FILE):
    """(lines, problems) from the two files (SPONSORS.md may be missing: no supporters)."""
    with open(contributors_path, encoding="utf-8") as f:
        contributors = f.read()
    sponsors = ""
    if os.path.isfile(sponsors_path):
        with open(sponsors_path, encoding="utf-8") as f:
            sponsors = f.read()
    return lines_of(contributors, sponsors)


def rewrite(data, lines, langs):
    """(MES.PAC bytes with the lines in the roll, whether a file moved); ValueError on a
    problem."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        pack = mbb.MesPack(path)
    problems = apply(pack, lines, langs)
    if problems:
        raise ValueError("credits: " + "; ".join(problems))
    out, _, _, errors = pack.build()
    if errors:
        raise ValueError("credits: " + "; ".join(errors))
    return out, pack.moved


def is_japanese(dat):
    """Whether `dat` is the Japanese release's folder (DAT_JP)."""
    return os.path.basename(os.path.normpath(os.path.abspath(dat))).upper().endswith("_JP")


def cmd_info(dat, contributors_path, sponsors_path):
    print("credits: %s and %s%s" % (
        os.path.basename(contributors_path), os.path.basename(sponsors_path),
        "" if os.path.isfile(sponsors_path) else " (missing: no supporters)"))
    lines, problems = read_lines(contributors_path, sponsors_path)
    for p in problems:
        print("  !! %s" % p)
    mes = os.path.join(dat, "MESSAGE", "MES.PAC")
    pack = mbb.MesPack(mes)
    langs = JP_LANGS if is_japanese(dat) else PAL_LANGS
    new = block(lines)
    for lang in langs:
        try:
            rows = roll(pack, lang)
            start, already = place(rows, new)
            texts = [t.strip() for _, t in rows]
            spare = len(rows) - 1 - texts.index(END)
            print("%d_%d: %d lines, END at id %d, %d spare after it; the block at ids %d-%d%s" % (
                CATEGORY, lang, len(rows), rows[texts.index(END)][0], spare, start,
                start + len(new) - 1, " (there already)" if already else ""))
        except ValueError as e:
            print("%d_%d  !! %s" % (CATEGORY, lang, e))
    for k, line in enumerate(new):
        print("  +%d %s" % (k, line))
    try:
        with open(mes, "rb") as g:
            out, moved = rewrite(g.read(), lines, langs)
        print("MES.PAC: %d bytes%s" % (len(out), ", a file outgrows its slot" if moved else ""))
    except ValueError as e:
        print("MES.PAC  !! %s" % e)
    return 0


def _opt(args, flag, default):
    if flag not in args:
        return default
    k = args.index(flag)
    if k + 1 >= len(args):
        raise SystemExit(__doc__)
    value = args[k + 1]
    del args[k:k + 2]
    return value


def main(argv):
    args = argv[1:]
    contributors = _opt(args, "--contributors", CONTRIBUTORS_FILE)
    sponsors = _opt(args, "--sponsors", SPONSORS_FILE)
    if len(args) == 2 and args[0] == "info":
        return cmd_info(args[1], contributors, sponsors)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
