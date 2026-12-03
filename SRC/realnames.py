# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Real club, national team and competition names for Let's Make a Soccer
Team! (PS2): the LMASTER real-names switch's data and writer.

The game's names are message text in DAT/MESSAGE/MES.PAC (DOC/MBB_FORMAT.md,
the name lists). Category 3 is every team's name (id 2000 + team), 4 a
copy (3000 + team), 100003 a long-form list (2000 + team) and 5 the
three-letter forms (4000 + team). Category 9 names the competitions
(10000 +), 100009 gives the same in capitals in every language, 11 and
100011 name their stages and groups (1000 +), 10 holds each club's
stadium (11000 + team, "<club> Stadium" in the game), and 6 and its copy
7 name the nations (5000 + PlNati). PRELOAD/STATIONMES<lang>.PAC holds
each language's copy of categories 1 and 3-11 (patch_disc.py --copies).

realnames.csv, next to this script, holds only the real names: one row
per name to change, keyed by category (3, 10, 9, 11 or 6) and id, with the
English, French, German, Italian and Spanish names and, for a team, its
three-letter form. An empty cell keeps the game's name. A stadium is
named as of 2005-06; a club with a real name and no stadium row gets
"<real name> Stadium" in its language. `apply` writes the names into
every list above. It also puts a competition's real name in place of its
game name in the other messages that mention it (the rules and the news;
names of 6 or more characters, outside {tags}), in English.
realnames_phrases.csv holds the other languages' mentions, edited by
hand: per row a message (category, id, language), a phrase of its game
text and what replaces it (empty to keep it). Club names in other
messages are left: many are city names too. The Japanese release's text
(slot 0, names in katakana) gets the real names in half-width katakana
from realnames_ja_draft.csv, in the same lists, with no mentions changed:
its category 7 numbers the nations from 6000, and it has no categories
100003, 100009 or 100011. The draft is Claude's and unchecked (nobody on
the project reads Japanese; Nexxus's choice, 2026-12-03, to use it until
someone reports a mistake); a filled-in `correction` cell wins over it.
Each draft row carries `jah`, the first 16 bytes of the SHA-256 of the
retail message it replaces: a row whose message no longer matches (one
edited in the mod editor) is left out. A name the Japanese disc already
has right has no draft row and stays as it is; every club still gets its
three-letter form, in ASCII. See DOC/LMASTER_MOD.md#real-names for how
the names were chosen.

Players keep their names, which only the player database holds
(PARAM/PBDATA_EU.PAC, DOC/PBDATA_FORMAT.md#player-names), but for the
made-up names that stand for a real player (PLAYERS: Cahwan, Bayern's
keeper, is Oliver Kahn). `apply_players` gives those their real name in
the club record and the national-team copy. The Japanese release reads
PBDATA_JP.PAC, whose names are surnames in katakana, and gets the real
surname in katakana.

Usage:
    python realnames.py info   <DAT/MESSAGE/MES.PAC>       # check the names against the disc
    python realnames.py import <table.csv> [out.csv]      # from mbb.py names' table, filled in
    python realnames.py apply  <MES.PAC> <out.PAC>        # write the real names
    python realnames.py apply  <PBDATA_EU.PAC> <out.PAC>  # the players' (or PBDATA_JP.PAC)

`import` takes the table `mbb.py names` writes, with its "real name"
columns filled in (a name ending in "?" isn't taken), and writes
realnames.csv (or out.csv). Letters the European text's encoding (cp850)
has no code for lose their accent ("Željezničar" -> "Zeljeznicar"), as
the game's own names do ("Besiktas"). The short form is the name's first
three letters in capitals, as the game forms them (DOC/MBB_FORMAT.md), or
the one SHORT_OVERRIDES gives where two clubs would share one.

`info` checks the table against the disc: every id exists, every name
encodes, and every short form is three letters. It also reports the names
past the game's length limits, the short forms two clubs would share, and
the mentions the hand-edited phrases leave open. `apply` writes a new
MES.PAC and refuses to overwrite its input.
"""
import csv
import os
import re
import sys
import tempfile

import mbb

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "realnames.csv")
PHRASES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "realnames_phrases.csv")
JA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "realnames_ja_draft.csv")
LANGS = (1, 2, 3, 4, 5)                 # en, fr, de, it, es
JP = 0                                  # the Japanese release's only text slot
JP_NATION_SHIFT = 1000                  # its category 7 is 6000 + PlNati, PAL's 5000 +
LANG_CODES = tuple(mbb.LANGS[l] for l in LANGS)
TEAM_CAT, TEAM_BASE = 3, 2000
TEAM_COPY, TEAM_COPY_BASE = 4, 3000
TEAM_LONG = 100003
SHORT_CAT, SHORT_BASE = 5, 4000
COMP_CAT, COMP_CAPS = 9, 100009
STAGE_CAT, STAGE_VARIANT = 11, 100011
NATION_CAT, NATION_COPY = 6, 7       # the nations (5000 + PlNati), and a copy
STADIUM_CAT, STADIUM_BASE = 10, 11000
CLUB_END = 460                          # teams 3-459 are clubs, with stadiums; 460-542 nations
NAME_CATS = (TEAM_CAT, STADIUM_CAT, COMP_CAT, STAGE_CAT, NATION_CAT)
NAME_LIMIT = 18                         # the player's own club name (Nexxus's report)
STADIUM_LIMIT = 30                      # the game's longest ("Athletic Club de Bilbao Stadio")
MENTION_MIN = 6
# Mentions are rewritten in English only. The other languages' game names
# are often plain phrases ("monter en première division"), and a proper
# name in their place needs its article and gender changed ("nel
# campionato italiano B" -> "nella Serie B"), which a swap can't do;
# those are edited by hand in realnames_phrases.csv, and `info` counts
# any it doesn't cover.
MENTION_LANGS = (1,)
# Lists of names and places, where a competition's name isn't a mention.
LIST_CATS = {3, 4, 5, 6, 7, 8, 9, 10, 11, 960, 961, 100003, 100006, 100009, 100011,
             100960, 100961}
# Short forms where the first three letters would match another club's.
SHORT_OVERRIDES = {"Manchester City": "MCI", "Manchester United": "MUN",
                   "Sheffield Wed": "SHW", "Sheffield United": "SHU"}
TAG = re.compile(r"(\{[^}]*\})")
# Made-up names that stand for a real player (DOC/PBDATA_FORMAT.md#player-names):
# the player records (his club's and his national-team copy) and, per
# player database, the game's name and the real one. The Japanese
# database names players by surname, in half-width katakana.
PLAYERS = [((2100, 26087), {"PBDATA_EU.PAC": ("Cahwan", "Oliver Kahn"),
                            "PBDATA_JP.PAC": ("\uff76\uff70\uff9c\uff9d",      # Kawan
                                              "\uff76\uff70\uff9d")})]         # Kan


# Letters with no cp850 code (the European text's encoding, DOC/MBB_FORMAT.md)
# and no accent to drop: the game writes such names without them too
# ("Besiktas").
FOLD = {"ł": "l", "Ł": "L", "ı": "i", "đ": "d", "Đ": "D", "ß": "ss"}


def fold(name):
    """`name` with each letter cp850 has no code for replaced by its plain
    letter: "Željezničar" -> "Zeljeznicar", "Wisła" -> "Wisla". Letters cp850
    has ("é", "ü", "ø", "ñ") stay."""
    import unicodedata
    out = []
    for c in name:
        try:
            c.encode("cp850")
            out.append(c)
            continue
        except UnicodeEncodeError:
            pass
        if c in FOLD:
            out.append(FOLD[c])
            continue
        base = "".join(ch for ch in unicodedata.normalize("NFKD", c)
                       if not unicodedata.combining(ch))
        out.append(base)
    return "".join(out)


def ascii_name(name):
    """`name` in plain ASCII, for the Japanese text (cp932 has no accented
    Latin letters): "Željezničar" -> "Zeljeznicar", "Brøndby" -> "Brondby"."""
    import unicodedata
    name = fold(name).translate(str.maketrans({"ø": "o", "Ø": "O", "æ": "ae", "Æ": "AE",
                                               "œ": "oe", "Œ": "OE", "ß": "ss", "ð": "d",
                                               "Ð": "D", "þ": "th", "Þ": "Th"}))
    return "".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c))


def is_japanese(pack):
    """True for the Japanese release's text. Both builds hold the names in
    slot 0 in katakana, but only the Japanese category 7 (the nations'
    copy) is numbered from 6000; PAL's starts at 5000 (checked on both
    discs: 147 messages each)."""
    try:
        pack.text(NATION_COPY, 1, JP_NATION_SHIFT + 5001)
    except ValueError:
        return False
    return True


def load_japanese(path=JA_FILE):
    """{(category, id): (katakana name, jah)} from the Japanese draft; a
    `correction` wins over `ja_game_form`."""
    out = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            out[(int(r["category"]), int(r["id"]))] = (
                r["correction"].strip() or r["ja_game_form"], r["jah"])
    return out


def message_hash(pack, cat, rid):
    """`jah`: the first 16 bytes, in hex, of the SHA-256 of a slot-0
    message's raw bytes."""
    import hashlib
    m, k = pack.record(cat, JP, rid)
    return hashlib.sha256(m.records[k][1]).hexdigest()[:32]


def japanese_rows(rows, pack, ja=None, report=None):
    """`rows` for the Japanese text (slot 0, `JP`): a row with a draft name
    gets it, when its message still hashes to the row's `jah`; any other
    row keeps the game's name. The Japanese release has the same ids as
    PAL (checked for every row). A club keeps its three-letter form,
    which the game writes in Latin letters ("BIR"), in ASCII. `report`, a
    list, gets the rows left out for a changed message."""
    ja = load_japanese() if ja is None else ja
    out = []
    for cat, rid, names, short in rows:
        if 1 not in names:
            continue
        name = ja.get((cat, rid))
        if name and message_hash(pack, cat, rid) != name[1]:
            if report is not None:
                report.append("%d:%d isn't the message the draft was made for: left as it is"
                              % (cat, rid))
            name = None
        out.append((cat, rid, {JP: name[0]} if name else {}, ascii_name(short)))
    return out


def short_form(name):
    """The game's three-letter form: the name's first three letters, in
    capitals, accents kept (category 5 holds this for every club)."""
    if name in SHORT_OVERRIDES:
        return SHORT_OVERRIDES[name]
    return "".join(c for c in name if c.isalpha())[:3].upper()


def load(path=FILE):
    """[(category, id, {lang: name}, short)]; short "" for a competition."""
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            names = {l: r[c] for l, c in zip(LANGS, LANG_CODES) if r[c]}
            rows.append((int(r["category"]), int(r["id"]), names, r.get("short", "")))
    return rows


def load_phrases(path=PHRASES):
    """{(category, lang, id): [(old, new)]}; new "" keeps the phrase (a
    generic one, such as "première division", decided on and left)."""
    out = {}
    codes = {c: l for l, c in zip(LANGS, LANG_CODES)}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            key = (int(r["category"]), codes[r["lang"]], int(r["id"]))
            out.setdefault(key, []).append((r["old"], r["new"]))
    return out


def phrased(pack, phrases, missing=None):
    """{(category, lang, id): text} with the hand edits made, before the
    automatic mentions. A phrase that isn't in its message is skipped:
    in a build, retail-text and the third tier rewrite point 2 of the
    Game Over conditions first (patch_disc.py), so a message may hold
    either wording, and a row for each is given. `missing`, a list,
    collects the messages none of whose rows matched (`info` marks them)."""
    out = {}
    for (cat, l, rid), pairs in sorted(phrases.items()):
        text = pack.text(cat, l, rid)
        found = False
        for old, new in pairs:
            if old in text:
                found = True
                if new:
                    text = text.replace(old, new)
        if not found and missing is not None:
            missing.append("%d:%d %s" % (cat, rid, mbb.LANGS[l]))
        out[(cat, l, rid)] = text
    return out


def open_pack(data):
    """A mbb.MesPack of MES.PAC bytes."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        return mbb.MesPack(path)


def same_case(game, name):
    """`name` in capitals where the game's text is (category 9 in French,
    Italian and Spanish)."""
    letters = [c for c in game if c.isalpha()]
    return name.upper() if letters and game == game.upper() else name


# A competition entry for a qualifying round comes just before its
# competition (9:10003 English Cup Qualifying, 10004 English Cup), so in
# the other messages ("we'll qualify for European League Round") it takes
# the competition's own real name.
QUALIFYING = re.compile(r" (Qualifying|Round)$")


def edits(pack, rows, mention_langs=MENTION_LANGS, phrases=None):
    """[(category, lang, id, text)] the names make: every list, the hand
    edits of `phrases` (load_phrases()), and the competitions' mentions
    in other messages in `mention_langs`."""
    texts = phrased(pack, load_phrases() if phrases is None else phrases)
    out = []
    mention = {l: {} for l in LANGS + (JP,)}  # lang -> {game name, lower case: real name}
    comps = {rid: names for cat, rid, names, _ in rows if cat == COMP_CAT}
    # A stadium row with no name (the Japanese text's, where the game's is
    # already right) still names the ground: no "<club> Stadium" over it.
    stadiums = {(rid, l) for cat, rid, names, _ in rows if cat == STADIUM_CAT
                for l in (names or (JP,))}
    for cat, rid, names, short in rows:
        if cat == TEAM_CAT:
            team = rid - TEAM_BASE
            for l, name in names.items():
                out += [(TEAM_CAT, l, rid, name), (TEAM_COPY, l, TEAM_COPY_BASE + team, name)]
                long_list = (TEAM_LONG, l) in pack.files        # the Japanese text has none
                if long_list:
                    out.append((TEAM_LONG, l, rid, name))
                # A stadium with no name of its own is "<club> Stadium" with
                # the club's real name (every one is the club's game name,
                # or its long form, and the language's word).
                sid = STADIUM_BASE + team
                if team < CLUB_END and (sid, l) not in stadiums:
                    stadium = pack.text(STADIUM_CAT, l, sid)
                    for game in (pack.text(TEAM_CAT, l, rid),) + (
                            (pack.text(TEAM_LONG, l, rid),) if long_list else ()):
                        game = game.strip()
                        if stadium.startswith(game + " "):
                            out.append((STADIUM_CAT, l, sid,
                                        name + " " + stadium[len(game):].lstrip()))
                            break
            if short:
                out += [(SHORT_CAT, l, SHORT_BASE + team, short) for l in (JP,) if JP in names or not names]                     or [(SHORT_CAT, l, SHORT_BASE + team, short) for l in LANGS]
        elif cat == STADIUM_CAT:
            out += [(cat, l, rid, name) for l, name in names.items()]
        elif cat == COMP_CAT:
            qualifying = QUALIFYING.search(pack.text(cat, 1, rid))
            for l, name in names.items():
                game = pack.text(cat, l, rid)
                out.append((cat, l, rid, same_case(game, name)))
                said = comps.get(rid + 1, {}).get(l, name) if qualifying else name
                if len(game) >= MENTION_MIN and not said.endswith("?"):
                    mention[l][game.lower()] = said
            if 1 in names:
                out += [(COMP_CAPS, l, rid, names[1].upper()) for l in LANGS]
        elif cat == NATION_CAT:
            # The Japanese text numbers the copy 6000 + PlNati (PAL: 5000 +).
            out += [(c, l, rid + (JP_NATION_SHIFT if c == NATION_COPY and l == JP else 0), name)
                    for l, name in names.items() for c in (NATION_CAT, NATION_COPY)]
        elif cat == STAGE_CAT:
            english = pack.text(cat, 1, rid)
            for l, name in names.items():
                game = pack.text(cat, l, rid)
                out.append((cat, l, rid, name))
                # 100011 repeats 11, or the English name (once run together:
                # "European LeagueGroup A").
                if (STAGE_VARIANT, l) not in pack.files:
                    continue
                variant = pack.text(STAGE_VARIANT, l, rid)
                if variant == game:
                    out.append((STAGE_VARIANT, l, rid, name))
                elif variant.replace(" ", "") == english.replace(" ", "") and 1 in names:
                    out.append((STAGE_VARIANT, l, rid, names[1]))
        else:
            raise ValueError("category %d isn't a name list (3, 10, 9, 11 or 6)" % cat)
    said = mentions(pack, mention, mention_langs, texts)
    done = {(cat, l, rid) for cat, l, (rid, k), _ in said if k == 0}
    return out + said + [(cat, l, (rid, 0), text) for (cat, l, rid), text in sorted(texts.items())
                         if (cat, l, rid) not in done and text != pack.text(cat, l, rid)]


def mentions(pack, mention, langs, texts={}):
    """[(category, lang, (id, copy), text)]: the messages outside the name
    lists with a competition's game name in `mention` replaced, in the
    text of `texts` ({(category, lang, id): text}) where it has one."""
    out = []
    for l in langs:
        if not mention[l]:
            continue
        # One pass, longest name first, outside {tags}, in any case: French,
        # Italian and Spanish keep category 9 in capitals, their text doesn't.
        pat = re.compile("|".join(re.escape(g) for g in sorted(mention[l], key=len, reverse=True)),
                         re.IGNORECASE)
        for (cat, lang), (_, _, _, _, m) in sorted(pack.files.items()):
            if lang != l or cat in LIST_CATS:
                continue
            seen = {}
            for rid, _ in m.records:
                k = seen[rid] = seen.get(rid, -1) + 1
                text = pack.text(cat, l, rid, k)
                parts = TAG.split(texts.get((cat, l, rid), text) if k == 0 else text)
                new = "".join(p if i % 2 else pat.sub(lambda x: mention[l][x.group(0).lower()], p)
                              for i, p in enumerate(parts))
                if new != text:
                    out.append((cat, l, (rid, k), new))
    return out


def apply(data, rows=None):
    """MES.PAC bytes with the real names; (bytes, report lines). An entry
    that outgrows its slot moves the later ones (patch_disc.py handles a
    MES.PAC that grows). The Japanese release's text (slot 0) gets the
    English names in ASCII and none of the mentions."""
    pack = open_pack(data)
    changed = 0
    rows = load() if rows is None else rows
    left = []
    if is_japanese(pack):
        todo = edits(pack, japanese_rows(rows, pack, report=left), mention_langs=(), phrases={})
    else:
        todo = edits(pack, rows)
    for cat, l, rid, text in todo:
        rid, copy = rid if isinstance(rid, tuple) else (rid, 0)
        changed += pack.set(cat, l, rid, copy, text)
    out, report, _, errors = pack.build()
    if errors:
        raise ValueError("real-names: " + "; ".join(errors))
    return out, ["%d messages changed" % changed] + left + report


def apply_players(file, data):
    """A player database's bytes (PBDATA_EU.PAC or PBDATA_JP.PAC, by the
    file name) with PLAYERS' real names; (bytes, report lines). A record
    that holds neither name (renamed in the editor, or the Japanese disc's
    other European database) is left as it is."""
    import pbdata
    base = os.path.basename(file).upper()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, base)
        with open(path, "wb") as g:
            g.write(data)
        db = pbdata.PbData(path)
    entry1, changed, report = bytearray(db.data), 0, []
    size = db.sizes[pbdata.KINDS.index("players")]
    for ids, names in PLAYERS:
        if base not in names or not db.data:
            continue
        game, real = names[base]
        for i in ids:
            r = db.record("players", i)
            if r.name == game:
                r.set_name(real)
                entry1[i * size:(i + 1) * size] = r.encode()
                changed += 1
            elif r.name != real:
                report.append("player %d is %r, not %r: left as it is" % (i, r.name, game))
    if not changed:
        return data, ["0 players renamed"] + report
    return pbdata.rebuild(db, bytes(entry1)), ["%d players renamed" % changed] + report


def cmd_info(mes_path):
    with open(mes_path, "rb") as f:
        pack = open_pack(f.read())
    rows = load()
    if is_japanese(pack):
        return cmd_info_japanese(pack, rows)
    problems = []
    counts = {}
    long = []
    for cat, rid, names, short in rows:
        counts[cat] = counts.get(cat, 0) + 1
        for l, name in names.items():
            try:
                pack.text(cat, l, rid)
            except ValueError as e:
                problems.append(str(e))
            if name.endswith("?") or name != name.strip():
                problems.append("%d:%d %s: %r" % (cat, rid, mbb.LANGS[l], name))
            try:
                mbb.encode(name, l)
            except ValueError as e:
                problems.append("%d:%d %s: %s" % (cat, rid, mbb.LANGS[l], e))
            # The limit is the player's own club name's; national teams'
            # names run to 22 in the game's own lists.
            if cat == TEAM_CAT and rid < TEAM_BASE + CLUB_END and len(name) > NAME_LIMIT \
                    or cat == STADIUM_CAT and len(name) > STADIUM_LIMIT:
                long.append("%s (%d)" % (name, len(name)))
        if cat == TEAM_CAT and short and len(short) != 3:
            problems.append("%d:%d short form %r isn't three letters" % (cat, rid, short))
    print("%s: %d names (%s)%s" % (FILE.replace("\\", "/").split("/")[-1], len(rows), ", ".join(
        "%d in category %d" % (n, c) for c, n in sorted(counts.items())),
        "  !! " + "; ".join(problems) if problems else ""))
    # Short forms that two clubs share once the names are in.
    shorts = {}
    for t in range(3, 460):
        shorts.setdefault(pack.text(SHORT_CAT, 1, SHORT_BASE + t), []).append(t)
    for cat, rid, names, short in rows:
        if cat == TEAM_CAT and short:
            t = rid - TEAM_BASE
            old = pack.text(SHORT_CAT, 1, SHORT_BASE + t)
            shorts[old].remove(t)
            shorts.setdefault(short, []).append(t)
    shared = {s: ts for s, ts in shorts.items() if len(ts) > 1}
    print("  short forms shared by two clubs or more: %d (%s)" % (
        len(shared), ", ".join("%s %s" % (s, "/".join(map(str, ts))) for s, ts in
                               sorted(shared.items())[:20])))
    print("  club names over %d characters, stadiums over %d: %d%s" % (
        NAME_LIMIT, STADIUM_LIMIT, len(long), " (%s)" % ", ".join(long) if long else ""))
    try:
        e = edits(pack, rows)
    except ValueError as err:
        print("  !! %s" % err)
        return
    lists = sum(1 for cat, _, _, _ in e if cat in LIST_CATS)
    # A message with a hand edit is settled, kept phrases included.
    phrases = load_phrases()
    hand = sum(1 for (_, l, _) in phrases if l not in MENTION_LANGS)
    kept = sum(1 for pairs in phrases.values() for _, new in pairs if not new)
    left = [x for x in edits(pack, rows, LANGS) if x[0] not in LIST_CATS and x[1] not in MENTION_LANGS
            and (x[0], x[1], x[2][0]) not in phrases]
    print("  %d list messages, %d mentions in English; %d messages in the other languages "
          "edited by hand (%d phrases kept as they are); %d mentions left (%s)%s" % (
              lists, sum(1 for x in e if x[0] not in LIST_CATS and x[1] in MENTION_LANGS),
              hand, kept, len(left), ", ".join(
                  "%s %d" % (mbb.LANGS[l], sum(x[1] == l for x in left)) for l in LANGS[1:]),
              ": " + ", ".join("%d:%d %s" % (x[0], x[2][0], mbb.LANGS[x[1]]) for x in left)
              if left else ""))
    # Every hand-edited message must match one of its rows in the game's
    # own text (the other wording is the one retail-text leaves).
    missing = []
    phrased(pack, phrases, missing)
    if missing:
        print("  !! no phrase of theirs in %s" % ", ".join(missing))


def cmd_info_japanese(pack, rows):
    """`info` for the Japanese release's text: every row's id must be in
    slot 0 (and in its copy lists), every draft row must belong to a row
    of realnames.csv and still match its retail message (`jah`), and every
    katakana name and ASCII short form must encode."""
    ja = load_japanese()
    problems = []
    keys = {(cat, rid) for cat, rid, _, _ in rows}
    problems += ["%d:%d is in %s but not in %s" % (cat, rid, os.path.basename(JA_FILE),
                                                  os.path.basename(FILE))
                 for cat, rid in sorted(set(ja) - keys)]
    present = []
    for row in rows:
        try:
            pack.text(row[0], JP, row[1])
            present.append(row)
        except ValueError as e:
            problems.append(str(e))
    left = []
    jp = japanese_rows(present, pack, ja, report=left)
    problems += left
    for cat, rid, names, short in jp:
        for text in list(names.values()) + ([short] if short else []):
            try:
                mbb.encode(text, JP)
            except ValueError as e:
                problems.append("%d:%d %s: %s" % (cat, rid, mbb.LANGS[JP], e))
    edited = edits(pack, jp, mention_langs=(), phrases={})
    counts = {}
    for cat, _, _, _ in edited:
        counts[cat] = counts.get(cat, 0) + 1
    named = sum(1 for _, _, names, _ in jp if names)
    print("%s (Japanese text): %d of %d names in katakana from %s (unchecked), %d left as the "
          "game has them; %d list messages (%s)%s" % (
              os.path.basename(FILE), named, len(rows), os.path.basename(JA_FILE),
              len(jp) - named, len(edited),
              ", ".join("%d in category %d" % (n, c) for c, n in sorted(counts.items())),
              "  !! " + "; ".join(problems) if problems else ""))
    missing = [r[1] for r in rows if 1 not in r[2]]
    if missing:
        print("  rows with no English name, left as the game has them: %d" % len(missing))


def cmd_import(table, out_path):
    rows = list(csv.DictReader(open(table, encoding="utf-8-sig", newline="")))
    out = []
    for r in rows:
        if r["section"] not in ("club", "national team", "competition", "competition stage"):
            continue
        names = [r["real name (fill in)"]] + [r.get("real " + c, "") for c in LANG_CODES[1:]]
        names = [fold(n.strip()) if n and not n.strip().endswith("?") else "" for n in names]
        if not any(names):
            continue
        short = short_form(names[0]) if r["section"] == "club" and names[0] else ""
        out.append([r["category"], r["id"]] + names + [short])
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["category", "id"] + list(LANG_CODES) + ["short"])
        w.writerows(out)
    print("%d names -> %s" % (len(out), out_path))


def cmd_apply(mes_path, out_path):
    if os.path.abspath(out_path) == os.path.abspath(mes_path):
        raise SystemExit("refusing to overwrite the input; write to a new file")
    with open(mes_path, "rb") as f:
        data = f.read()
    if os.path.basename(mes_path).upper().startswith("PBDATA"):
        out, report = apply_players(mes_path, data)
    else:
        out, report = apply(data)
    with open(out_path, "wb") as f:
        f.write(out)
    for line in report:
        print(line)
    print("wrote %s" % out_path)


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = argv[2:]
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "info" and len(args) == 1:
        cmd_info(args[0])
    elif cmd == "import" and len(args) in (1, 2):
        cmd_import(args[0], args[1] if len(args) == 2 else FILE)
    elif cmd == "apply" and len(args) == 2:
        cmd_apply(*args)
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
