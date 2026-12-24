# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Real players as good as the made-up greats, for Let's Make a Soccer Team!
(PAL): the real-levels switch of LMASTER max.

The game hides made-up players of all-time-great level around the world.
This raises the real players to match, best to best, and never lowers one
(DOC/LMASTER_MOD.md#real-levels, which says how the levels were chosen).

SRC/reallevels.csv holds a row per player with only the new values:

    id, name    the player's record in PBDATA_EU.PAC, and who he is
    check       CRC-32 of the retail record's fields this tool may change,
                so a player edited since is left alone
    rank        his new rank (0-15)
    status      the club status he asks for
    position    his main and other positions (grid cells), when corrected
    growth      his growth types (physical/skill/mental), when changed
    abilities   the abilities that rise, as <number>:<level>
    vs          his copy in VS mode's national squads (26,041 up), if it is
                the same as the record: it takes the abilities and the rank

A player's rank and main position come from his place in the pack's ranking
and the group table in the executable (0x52fbf8, DOC/PBDATA_FORMAT.md
#entries-2-and-3), so both are rebuilt here.

Usage:
    python reallevels.py info  <PBDATA_EU.PAC>      # check the table against the retail pack
    python reallevels.py list  [text]               # the players and what changes
    python reallevels.py apply <in.PAC> <out.PAC> --sles <SLES_541.51> <out SLES>
"""

import collections
import csv
import os
import struct
import sys
import tempfile
import zlib

import pbdata

TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reallevels.csv")
COLUMNS = ["id", "name", "check", "rank", "status", "position", "growth", "abilities", "vs"]
NO_POSITION = 13

Row = collections.namedtuple("Row", "id name check rank status position growth abilities vs")


def load(path=TABLE):
    """[Row] of the table."""
    def cells(text):
        return [int(x) for x in text.split("/")] if text else None
    rows = []
    with open(path, encoding="utf-8", newline="") as f:
        for x in csv.DictReader(f):
            abilities = dict(tuple(map(int, a.split(":"))) for a in x["abilities"].split())
            rows.append(Row(int(x["id"]), x["name"], int(x["check"], 16), int(x["rank"]),
                            int(x["status"]), cells(x["position"]), cells(x["growth"]),
                            abilities, int(x["vs"]) if x["vs"] else None))
    return rows


def fingerprint(record):
    """CRC-32 of the fields a row may change, as the record holds them."""
    f = record.fields
    return zlib.crc32(struct.pack("<64B4BI3B", *f["ability"], f["rank"], *f["position"],
                                  f["req_status"], *f["growth"]))


def raise_record(record, row):
    """Give the record the row's values (through set, which keeps the raw fields encode writes)."""
    for n, level in row.abilities.items():
        record.set("ability", level, n)
    record.set("rank", row.rank)
    record.set("req_status", row.status)
    for name, values in (("position", row.position), ("growth", row.growth)):
        for k, v in enumerate(values or ()):
            record.set(name, v, k)


def read_pack(data):
    """PbData of a PBDATA_EU.PAC held in memory."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "PBDATA_EU.PAC")
        with open(path, "wb") as f:
            f.write(data)
        return pbdata.PbData(path)


class Place:
    """The fields of a player's record that place him in the ranking. Decoding all 27,950
    records whole takes ten seconds or more, and the ranking needs three fields of each."""
    SPANS = {}
    _pos = 8 * pbdata.NAME_LEN
    for _name, _, _bits, _count, _ in pbdata.FIELDS["players"]:
        if _name in ("nation", "rank", "position"):
            SPANS[_name] = (_pos, _bits, _count)
        _pos += _bits * _count

    def __init__(self, index, raw):
        self.index, self.name, self.fields = index, str(index), {}
        r = pbdata.BitReader(raw)
        for name, (pos, bits, count) in self.SPANS.items():
            r.pos = pos
            values = [r.read(bits) for _ in range(count)]
            self.fields[name] = values if count > 1 else values[0]


def places(entry1, db):
    """[Place] of every player in these records."""
    start, size = db.offset("players"), db.sizes[0]
    return [Place(i, entry1[start + i * size:start + (i + 1) * size])
            for i in range(db.counts[0])]


def group_table(db):
    """The executable's group table for this pack, as its 832 bytes."""
    return table_bytes(pbdata.build_ranking(places(db.data, db), db.entry2)[2])


def table_bytes(table):
    return struct.pack("<%di" % len(table), *table)


def apply(data, rows=None):
    """(the pack's bytes with the levels, the group table's bytes for it,
    the names of the players left alone because their record isn't retail's)."""
    db = read_pack(data)
    start, size = db.offset("players"), db.sizes[0]
    entry1 = bytearray(db.data)
    skipped = []

    def store(r):
        entry1[start + r.index * size:start + (r.index + 1) * size] = r.encode()

    for row in rows or load():
        r = db.record("players", row.id)
        if fingerprint(r) != row.check:
            skipped.append(row.name)
            continue
        before = list(r.fields["ability"])
        raise_record(r, row)
        store(r)
        copy = db.record("players", row.vs) if row.vs is not None else None
        if copy is not None and copy.fields["ability"] == before:
            for n, level in row.abilities.items():
                copy.set("ability", level, n)
            copy.set("rank", row.rank)
            store(copy)
    entry2, entry3, table = pbdata.build_ranking(places(entry1, db), db.entry2)
    return pbdata.rebuild(db, bytes(entry1), entry2, entry3), table_bytes(table), skipped


def cmd_info(path):
    rows = load()
    with open(path, "rb") as f:
        data = f.read()
    db = read_pack(data)
    players = {i: db.record("players", i)
               for r in rows for i in (r.id, r.vs) if i is not None}
    count = collections.Counter()
    problems = 0
    if len({r.id for r in rows}) != len(rows):
        print("  !! a player is listed twice")
    for row in rows:
        r, p = players[row.id], []
        f = r.fields
        if fingerprint(r) != row.check:
            p.append("the record isn't the retail one")
        falls = [n for n, v in row.abilities.items() if v <= f["ability"][n]]
        if falls:
            p.append("abilities %s don't rise" % falls)
        if any(v not in pbdata.ABILITY for v in row.abilities.values()):
            p.append("a level the game has no code for")
        if not f["rank"] <= row.rank < pbdata.GROUP_ROWS or row.status < f["req_status"]:
            p.append("the rank or status falls")
        if row.position:
            kept = {c for c in f["position"] if c != NO_POSITION}
            if not 0 <= row.position[0] < pbdata.GROUP_COLS or \
                    f["position"][0] not in row.position or \
                    not set(row.position) - {NO_POSITION, row.position[0]} <= kept:
                p.append("the positions don't keep the old ones")
        if row.vs is not None and (row.vs < pbdata.RANKED or
                                   list(players[row.vs].fields["ability"]) != list(f["ability"])):
            p.append("VS copy %d isn't the same player" % row.vs)
        for k, on in (("position", row.position), ("growth", row.growth),
                      ("rank", row.rank != f["rank"]), ("vs", row.vs is not None),
                      ("abilities", row.abilities)):
            count[k] += bool(on)
        if p:
            problems += 1
            print("%d %s  !! %s" % (row.id, row.name, "; ".join(p)))
    new, table, skipped = apply(data, rows)
    again = read_pack(new)
    size = db.sizes[0]
    stray = [i for i in range(db.counts[0]) if i not in players and
             db.data[i * size:(i + 1) * size] != again.data[i * size:(i + 1) * size]]
    lower = missed = 0
    for row in rows:
        f, g = players[row.id].fields, again.record("players", row.id).fields
        lower += sum(y < x for x, y in zip(f["ability"], g["ability"]))
        want = [row.abilities.get(n, v) for n, v in enumerate(f["ability"])]
        missed += (g["ability"], g["rank"], g["req_status"], g["position"], g["growth"]) != (
            want, row.rank, row.status, row.position or f["position"], row.growth or f["growth"])
        if row.vs is not None:
            missed += again.record("players", row.vs).fields["ability"] != want
    print("%d players: %d with abilities that rise, %d with a new rank, %d with a corrected "
          "position, %d with new growth types, %d with a VS mode copy%s"
          % (len(rows), count["abilities"], count["rank"], count["position"], count["growth"],
             count["vs"], "" if not problems else "  !! %d with problems" % problems))
    fine = len(new) == len(data) and not (skipped or lower or stray or missed)
    print("applied: %d bytes, %d left alone, %d records not as the table says, %d abilities "
          "lower, %d other players changed%s"
          % (len(new), len(skipped), missed, lower, len(stray), "" if fine else "  !! see above"))
    print("ranking: %s; the group table matches the new pack%s"
          % ("in order" if not pbdata.ranking_breaks(again.entry2, places(again.data, again)) else "out of order  !!",
             "" if group_table(again) == table and not pbdata.ranking_problems(again) else "  !! no"))


def cmd_list(text=""):
    for r in load():
        if text.lower() not in r.name.lower():
            continue
        print("%d %s: rank %d, status %d%s%s%s; %s" % (
            r.id, r.name, r.rank, r.status,
            ", positions " + " ".join(pbdata.position_name(c) for c in r.position
                                      if c != NO_POSITION) if r.position else "",
            ", growth " + "/".join(map(str, r.growth)) if r.growth else "",
            ", VS copy %d" % r.vs if r.vs is not None else "",
            ", ".join("%s %d" % (pbdata.ability_name(n), v)
                      for n, v in sorted(r.abilities.items())) or "abilities as they were"))


def cmd_apply(src, out, sles, sles_out):
    for a, b in ((src, out), (sles, sles_out)):
        if os.path.abspath(a) == os.path.abspath(b):
            raise SystemExit("refusing to overwrite the input; write to a new file")
    with open(src, "rb") as f:
        data = f.read()
    off, held = pbdata.sles_group_table(sles)
    if table_bytes(held) != group_table(read_pack(data)):
        raise SystemExit("%s's group table doesn't belong to %s; give the executable that goes "
                         "with this pack" % (sles, src))
    new, table, skipped = apply(data)
    with open(sles, "rb") as f:
        exe = bytearray(f.read())
    exe[off:off + len(table)] = table
    with open(out, "wb") as f:
        f.write(new)
    with open(sles_out, "wb") as f:
        f.write(exe)
    print("%s, %s: %d players raised, %d left alone%s" % (
        out, sles_out, len(load()) - len(skipped), len(skipped),
        " (edited): " + ", ".join(skipped) if skipped else ""))


def main(argv):
    args = argv[1:]
    if len(args) == 2 and args[0] == "info":
        cmd_info(args[1])
    elif args and args[0] == "list" and len(args) <= 2:
        cmd_list(*args[1:])
    elif len(args) == 6 and args[0] == "apply" and args[3] == "--sles":
        cmd_apply(args[1], args[2], args[4], args[5])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
