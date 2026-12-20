# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""combiwatch.py: which combination each team runs in a match, read from
PCSX2's memory (a save state, or the running game over PINE).

In a match each team holds 11 combinations: 8 basic records drawn from
its set's table and up to 3 of the club's attack patterns. Its
combination controller keeps the record that runs (or the candidate it
tried last) and its state. This tool reads both controllers, so a test match can tell which
records ran: the way to judge records the retail game never loads
(DOC/BPB_FORMAT.md#how-a-team-uses-the-combinations).

Where it reads (PAL addresses; the Japanese release has others):

  registry  u32 count at 0x35ed98, 12-byte slots from 0x35eda0 (name
            pointer, base); GAMEPRG.REL's slot has name - base = 0x2ae54c
  G         [GAMEPRG base + 0x2490fc], the match engine; 0 outside a match.
            G + 0x10c the slot club 0 (home) holds, G + 0x8908 the match
            clock (float, game seconds); G + 0xa7f8 and G + 0xa820 the home
            and away clubs' team objects (empirical, four states)
  P         [0x3906d8]: home team id at P + 0x1fba0, away at P + 0x24540
  team      +0x1788 its combination controller (constructor 0xc07d8, which
            stores the vtable word GAMEPRG base + 0x253108 at +0x161c and
            the team at +0x15bc); the team's side slot is [[team] + 0xc]
            (0xa9d58)
  ctrl      +0x0 the record of the candidate tried last (0xc1af0, called
            for each candidate before its roll, 0xc15b8): the running
            record in state 4, else perhaps one that failed its roll, and
            after half-time the other club's; +0x10 + 0x20k four player
            ids, side << 16 | index, that each test fills (0xc1e70: the
            first from +0x160c), -1 from the constructor; +0x6c0 the
            candidate's entry; +0x6c4 the state (0xc1958): 0 before setup,
            1 idle, 2 select, 4 running, 5 after setup when +0x1610 is set
            (the update has no case for it); +0x6c8 11 combinations of
            0x15c bytes, the record at +0x4c (0xc1180, 0xc2374); +0x160c
            the ball holder the select state was entered for (0xc0e6c,
            0xc1150); +0x1604 the pattern try counter: the try (0xc0ea0)
            adds 1 on each call while idle with the ball, and every Pth
            call (the divu at 0xc10c4) tries the kind 3 records, every
            attack pattern
  P         the low half of the word at GAMEPRG base + 0xc10c0: 60 on
            retail, 6 with --mod force-patterns
  entry     up to 4 participant ids, 0x20 apart, valid when
            (id & 0xfffeffff) < 11 (0xc1b08); +0x80 its combination object

A controller belongs to a side slot, and the clubs swap slots at
half-time (its 11 combinations are refilled with the other club's). Its
side is [[ctrl + 0x15bc] + 0xc], cross-checked against bit 16 of the
player ids it holds, and its club is side != [G + 0x10c] (0 home, 1
away), as GAMEPRG.REL 0xc11ac and 0xdb278 work it out.

Records: 0-59 basic (sets 0-2 draw from the tables at GAMEPRG.REL
0x28c7f0, 0x28c820, 0x28c850); 60 + 16 x (p - 1) + v is attack pattern p
(1-30: LS00-LS05, RS, CT, CA, PO) variant v, and retail loads only v = 0.

A source is `pine` (PCSX2's PINE socket, port 28011), `pine:PORT`, a
PCSX2 save state (.p2s), a folder holding eeMemory.bin, or eeMemory.bin
itself.

Usage (run from the repo root):
  show <source>              both teams: state, the record running or run
                             last, its participants, and the 11 records
                             each holds; !! where a pointer or the
                             controller's vtable does not hold
  watch [pine[:PORT]] [--interval S]
                             poll the running game (every 0.1 s by
                             default) and print a line each time a team
                             starts a combination, then a tally per club
                             at the end of the match, on Ctrl+C or when
                             PINE fails. A start is a poll in state 4
                             after one that was not, or a new record, so
                             the same combination starting again inside
                             one interval counts once. It also counts,
                             per club, the attack pattern tries (the
                             try counter's multiples of P) and the tries
                             whose candidate got to the roll (+0x0
                             turning to a pattern the club holds, or a
                             pattern starting; a pattern tried and
                             turned down by the roll twice in a row
                             counts once), so a match shows whether patterns
                             fail the zone and slot tests or the roll
  selftest                   build a small memory image and check the
                             controller reads, the labels and the watch
                             logic
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

REGISTRY_COUNT = 0x35ED98
REGISTRY = 0x35EDA0
REGISTRY_SLOTS = 0x400
GAMEPRG_NAME_DELTA = 0x2AE54C
G_CELL = 0x2490FC                   # GAMEPRG.REL data
CTRL_VTABLE = 0x253108              # GAMEPRG.REL, the controller's vtable word
P_CELL = 0x3906D8
P_HOME, P_AWAY = 0x1FBA0, 0x24540
G_KEY, G_CLOCK = 0x10C, 0x8908
G_TEAMS = (0xA7F8, 0xA820)
TEAM_CTRL = 0x1788
CTRL_RECORD, CTRL_HOLDER, CTRL_ENTRY, CTRL_STATE = 0x0, 0x10, 0x6C0, 0x6C4
CTRL_COMBIS, COMBI_SIZE, COMBI_RECORD, COMBIS = 0x6C8, 0x15C, 0x4C, 11
CTRL_VT_AT, CTRL_LAST, CTRL_TEAM = 0x161C, 0x160C, 0x15BC
CTRL_TRIES = 0x1604                 # the pattern try counter (0xc10bc)
TRY_PERIOD_WORD = 0xC10C0           # GAMEPRG.REL: addiu v1, zero, P
TEAM_SIDE = 0xC                     # [[team] + 0xc], 0xa9d58
PARTS, PART_STEP, ENTRY_COMBI = 4, 0x20, 0x80
ID_MASK, NO_ID = 0xFFFEFFFF, 0xFFFFFFFF
STATES = {0: "not set up", 1: "idle", 2: "selecting", 4: "running",
          5: "state 5 (+0x1610 set)"}
RAM_LO, RAM_HI = 0x100000, 0x2000000

BASIC_SETS = (
    (3, 4, 6, 7, 8, 9, 12, 12, 14, 15, 16, 19),
    (22, 23, 28, 29, 30, 31, 32, 33, 36, 37, 38, 39),
    (40, 41, 46, 47, 49, 52, 53, 54, 55, 56, 58, 59),
)
PATTERN_KINDS = ("LS", "RS", "CT", "CA", "PO")
FIRST_PATTERN, PATTERN_STEP, PATTERNS = 60, 16, 30


def describe(record):
    """A record's place in the setup, e.g. 'basic, set 1' or 'pattern 16
    CT03' or 'pattern 16 CT03 variant 5 (never loads on retail)'."""
    if record < 0:
        return "none"
    if record < FIRST_PATTERN:
        sets = [str(s) for s, t in enumerate(BASIC_SETS) if record in t]
        return "basic, set %s" % "/".join(sets) if sets else "basic, in no set (never loads on retail)"
    p, v = divmod(record - FIRST_PATTERN, PATTERN_STEP)
    if p >= PATTERNS:
        return "beyond the 540 records"
    name = "pattern %d %s%02d" % (p + 1, PATTERN_KINDS[p // 6], p % 6)
    return name if v == 0 else "%s variant %d (never loads on retail)" % (name, v)


# ---------------------------------------------------------------- sources

class BytesSource:
    """EE memory held in bytes (a save state or a dump): address = offset."""

    def __init__(self, data, name):
        self.data, self.name = data, name

    def read_batch(self, items):
        out = []
        for addr, size in items:
            if addr < 0 or addr + size > len(self.data):
                raise ValueError("address 0x%x is outside the memory" % addr)
            out.append(int.from_bytes(self.data[addr:addr + size], "little"))
        return out

    def close(self):
        pass


def open_source(spec):
    if spec == "pine" or spec.startswith("pine:"):
        import ramcheck
        return ramcheck.open_source(spec)
    import p2state
    data, how = p2state.load_ee(spec)
    return BytesSource(data, "%s (%s)" % (spec, how))


def s32(v):
    return v - (1 << 32) if v & 0x80000000 else v


def in_ram(p):
    return RAM_LO <= p < RAM_HI


def player(pid):
    return "%d:%d" % (pid >> 16 & 1, pid & 0xFFFF)


class Match:
    """One read of both controllers. `problems` holds what did not hold."""

    def __init__(self, src, base=None):
        rd = src.read_batch
        self.problems = []
        self.base = base if base is not None else find_base(src)
        self.teams = []
        if self.base is None:
            self.problems.append("GAMEPRG.REL is not loaded")
            return
        (self.g,) = rd([(self.base + G_CELL, 4)])
        if not in_ram(self.g):
            self.problems.append("no match (G = 0x%x)" % self.g)
            return
        key, clock, t0, t1, p = rd([(self.g + G_KEY, 4), (self.g + G_CLOCK, 4),
                                    (self.g + G_TEAMS[0], 4), (self.g + G_TEAMS[1], 4),
                                    (P_CELL, 4)])
        self.key = key
        self.clock = struct.unpack("<f", struct.pack("<I", clock))[0]
        (word,) = rd([(self.base + TRY_PERIOD_WORD, 4)])
        self.period = word & 0xFFFF if word >> 16 == 0x2403 else None
        if not self.period:
            self.problems.append("the try period's word is 0x%08x, not addiu v1, zero, P" % word)
        self.ids = tuple(rd([(p + P_HOME, 4), (p + P_AWAY, 4)])) if in_ram(p) else (None, None)
        for t in (t0, t1):
            self.teams.append(self._team(rd, t))
        self._sides()

    def _team(self, rd, t):
        team = {"team": t, "ctrl": None, "side": None}
        if not in_ram(t):
            self.problems.append("team pointer 0x%x is outside RAM" % t)
            return team
        (c,) = rd([(t + TEAM_CTRL, 4)])
        if not in_ram(c):
            self.problems.append("team 0x%x: controller 0x%x is outside RAM" % (t, c))
            return team
        vals = rd([(c + CTRL_VT_AT, 4), (c + CTRL_RECORD, 4), (c + CTRL_HOLDER, 4),
                   (c + CTRL_ENTRY, 4), (c + CTRL_STATE, 4), (c + CTRL_LAST, 4),
                   (c + CTRL_TRIES, 4)]
                  + [(c + CTRL_COMBIS + i * COMBI_SIZE + COMBI_RECORD, 4) for i in range(COMBIS)])
        vt, rec, holder, entry, state, last, tries = vals[:7]
        if vt != self.base + CTRL_VTABLE:
            self.problems.append("controller 0x%x: vtable word 0x%x, not 0x%x"
                                 % (c, vt, self.base + CTRL_VTABLE))
            return team
        team.update(ctrl=c, record=s32(rec), holder=holder, entry=entry, state=s32(state),
                    last=last, tries=tries, records=[s32(v) for v in vals[7:]], parts=[],
                    side=None)
        if team["state"] == 4 and in_ram(entry):
            parts = rd([(entry + k * PART_STEP, 4) for k in range(PARTS)])
            team["parts"] = [v for v in parts if (v & ID_MASK) < COMBIS]
        # the side, as 0xa9d58 reads it: [[[ctrl + 0x15bc]] + 0xc]
        (owner,) = rd([(c + CTRL_TEAM, 4)])
        if owner != t:
            self.problems.append("controller 0x%x: its team is 0x%x, not 0x%x" % (c, owner, t))
            return team
        (obj,) = rd([(t, 4)])
        if not in_ram(obj):
            self.problems.append("team 0x%x: side object 0x%x is outside RAM" % (t, obj))
            return team
        (side,) = rd([(obj + TEAM_SIDE, 4)])
        if side > 1:
            self.problems.append("team 0x%x: side %d" % (t, side))
            return team
        team["side"] = side
        return team

    def _sides(self):
        """Each controller's club from its side, cross-checked against the
        player ids it holds (bit 16) and the order of G's team pointers."""
        sides = [t["side"] for t in self.teams if t["side"] is not None]
        if len(sides) == 2 and sides[0] == sides[1]:
            self.problems.append("both controllers say side %d" % sides[0])
        for i, team in enumerate(self.teams):
            side = team.get("side")
            team["club"] = None if side is None else int(side != self.key)
            team["team_id"] = None if team["club"] is None else self.ids[team["club"]]
            if side is None:
                continue
            ids = [v for v in [team["holder"], team["last"]] + team["parts"]
                   if (v & ID_MASK) < COMBIS]
            wrong = [player(v) for v in ids if v >> 16 & 1 != side]
            if wrong:
                self.problems.append("side %d holds player ids of the other side: %s"
                                     % (side, " ".join(wrong)))
            if team["club"] != i:
                self.problems.append("G + 0x%x is club %d, not %s"
                                     % (G_TEAMS[i], team["club"], ("home", "away")[i]))

    def stale(self, team):
        """True when the record in +0x0 is not among the 11 the controller
        holds (left over from the club in this slot before half-time)."""
        return team["record"] >= 0 and team["record"] not in team["records"]

    def label(self, team):
        if team.get("side") is None:
            return "side ? (not read)"
        return "side %d (%s, team %s)" % (team["side"], ("home", "away")[team["club"]],
                                          team["team_id"])


def find_base(src):
    (n,) = src.read_batch([(REGISTRY_COUNT, 4)])
    n = min(n, REGISTRY_SLOTS)
    slots = src.read_batch([(REGISTRY + 12 * i + k, 4) for i in range(n) for k in (0, 4)])
    for i in range(n):
        name, base = slots[2 * i], slots[2 * i + 1]
        if base and name - base == GAMEPRG_NAME_DELTA:
            return base
    return None


def clock_text(seconds):
    m, s = divmod(int(seconds), 60)
    return "%d:%02d" % (m, s)


def cmd_show(spec):
    src = open_source(spec)
    try:
        m = Match(src)
    finally:
        src.close()
    print("%s" % src.name)
    if not m.teams:
        for p in m.problems:
            print("  !! %s" % p)
        return 1
    print("GAMEPRG.REL at 0x%x, match engine 0x%x, clock %s, home team %s, away team %s"
          % (m.base, m.g, clock_text(m.clock), m.ids[0], m.ids[1]))
    for team in m.teams:
        if team["ctrl"] is None:
            continue
        st = team["state"]
        state = STATES.get(st, "state %d" % st)
        if st == 4:
            what = "running %d (%s)" % (team["record"], describe(team["record"]))
        elif st in (0, 5) or team["record"] < 0:
            what = state
        elif m.stale(team):
            what = "%s; last tried %d, the other club's before half-time" % (state, team["record"])
        else:
            what = "%s; last tried %d (%s)" % (state, team["record"], describe(team["record"]))
        print("%s: %s" % (m.label(team), what))
        if team["parts"]:
            print("  participants (side:index): %s" % " ".join(player(v) for v in team["parts"]))
        print("  holds: %s" % ", ".join("%d" % r for r in team["records"]))
        for r in sorted(set(team["records"])):
            print("    %3d  %s%s" % (r, describe(r),
                                     "  (x%d)" % team["records"].count(r)
                                     if team["records"].count(r) > 1 else ""))
    for p in m.problems:
        print("  !! %s" % p)
    return 1 if m.problems else 0


class Watcher:
    """Turns successive reads into combination starts and a tally."""

    def __init__(self):
        self.seen = {}          # controller -> (record, entry) while running
        self.tally = {}         # team id -> {record: count}
        self.counter = {}       # controller -> its try counter at the last read
        self.tried = {}         # controller -> the record in +0x0 at the last read
        self.tries = {}         # team id -> pattern tries
        self.rolls = {}         # team id -> candidates that got to the roll
        self.period = None

    def step(self, m):
        lines = []
        self.period = m.period or self.period
        for team in m.teams:
            c = team.get("ctrl")
            if c is None:
                continue
            key = team["team_id"] if team["team_id"] is not None else "side ?"
            old = self.counter.get(c)
            new = team["tries"]
            if old is not None and m.period and old <= new < old + 0x100000:
                # the try runs on the calls whose count before the add is a multiple of P
                n = (new - 1) // m.period - (old - 1) // m.period
                self.tries[key] = self.tries.get(key, 0) + n
            self.counter[c] = new
            rec = team["record"]
            rolled = (rec >= FIRST_PATTERN and rec != self.tried.get(c) and c in self.tried
                      and rec in team["records"])
            self.tried[c] = rec
            now = (team["record"], team["entry"]) if team["state"] == 4 else None
            if now is not None and self.seen.get(c) != now:
                # a pattern that starts went through the roll, even when +0x0
                # held the same record at the last read
                rolled = rolled or rec >= FIRST_PATTERN
                counts = self.tally.setdefault(key, {})
                counts[team["record"]] = counts.get(team["record"], 0) + 1
                lines.append("%6s  %s  record %d (%s)  participants %s" % (
                    clock_text(m.clock), m.label(team), team["record"], describe(team["record"]),
                    " ".join(player(v) for v in team["parts"]) or "-"))
            if rolled:
                self.rolls[key] = self.rolls.get(key, 0) + 1
            self.seen[c] = now
        return lines

    def report(self):
        lines = []
        for key in sorted(self.tally, key=str):
            counts = self.tally[key]
            lines.append("team %s: %d combinations" % (key, sum(counts.values())))
            for r in sorted(counts):
                lines.append("  %3d x%-3d %s" % (r, counts[r], describe(r)))
        lines = lines or ["no combination started"]
        for key in sorted(set(self.tries) | set(self.rolls), key=str):
            started = sum(n for r, n in self.tally.get(key, {}).items() if r >= FIRST_PATTERN)
            lines.append("team %s: %d attack pattern tries (every %sth call), %d got to "
                         "the roll, %d started" % (key, self.tries.get(key, 0),
                                                    self.period or "?",
                                                    self.rolls.get(key, 0), started))
        return lines


def cmd_watch(spec, interval):
    src = open_source(spec)
    w = Watcher()
    base, started = None, False
    print("watching %s; Ctrl+C to stop" % src.name)
    status = 0
    try:
        while True:
            m = Match(src, base)
            if m.teams:
                base, started = m.base, True
                for line in w.step(m):
                    print(line, flush=True)
            elif started:
                print("the match is over")
                break
            else:
                base = None                 # the overlay may load at another base
            time.sleep(interval)
    except KeyboardInterrupt:
        print("stopped")
    except (OSError, ConnectionError) as e:
        print("!! PINE: %s" % e)
        status = 1
    finally:
        src.close()
    for line in w.report():
        print(line)
    return status


# ---------------------------------------------------------------- selftest

def synthetic(state=4, record=300, key=0, id_bit=None, base=0xC75000, period=60, tries=0):
    """A memory image with one match: the home club's team A, idle, and the
    away club's team B in `state` with `record`. A plays in side slot `key`
    (as the clubs swap slots at half-time), B in the other; B's player ids
    carry bit `id_bit`, by default its side."""
    mem = bytearray(0x2000000)
    put = lambda a, v: struct.pack_into("<I", mem, a, v & 0xFFFFFFFF)
    name = base + GAMEPRG_NAME_DELTA
    put(REGISTRY_COUNT, 3)
    put(REGISTRY + 12 * 2, name)
    put(REGISTRY + 12 * 2 + 4, base)
    g, p = 0x1C0DE90, 0x1500000
    put(base + G_CELL, g)
    put(P_CELL, p)
    put(p + P_HOME, 1)
    put(p + P_AWAY, 120)
    put(g + G_KEY, key)
    put(base + TRY_PERIOD_WORD, 0x24030000 | period)
    put(g + G_CLOCK, struct.unpack("<I", struct.pack("<f", 1604.7))[0])
    b_side = 1 - key
    teams = ((0x1C6D390, 0x1C76FD0, key, key, 1, 14,
              [4, 14, 19, 3, 15, 6, 12, 9, 460, 492, 300]),
             (0x1CA7090, 0x1CAA6D0, b_side, b_side if id_bit is None else id_bit, state,
              record, [31, 33, 37, 30, 38, 28, 29, 32, 300, 412, 412]))
    for (t, c, side, sb, st, rec, recs), off in zip(teams, G_TEAMS):
        put(g + off, t)
        put(t + TEAM_CTRL, c)
        put(t, t + 0x40)                    # the object whose +0xc is the side
        put(t + 0x40 + TEAM_SIDE, side)
        put(c + CTRL_TEAM, t)
        put(c + CTRL_VT_AT, base + CTRL_VTABLE)
        put(c + CTRL_RECORD, rec)
        put(c + CTRL_HOLDER, sb << 16 | 4)
        put(c + CTRL_LAST, sb << 16 | 9)
        put(c + CTRL_STATE, st)
        put(c + CTRL_TRIES, tries)
        entry = c + 0x120
        put(c + CTRL_ENTRY, entry)
        for k, v in enumerate((4, 9, 7, None)):
            put(entry + k * PART_STEP, 0xFFFFFFFF if v is None else sb << 16 | v)
        for i, r in enumerate(recs):
            put(c + CTRL_COMBIS + i * COMBI_SIZE + COMBI_RECORD, r)
    return BytesSource(bytes(mem), "synthetic")


def cmd_selftest():
    problems = []

    def check(what, got, want):
        if got != want:
            problems.append("%s: %r, expected %r" % (what, got, want))

    m = Match(synthetic())
    check("problems", m.problems, [])
    a, b = m.teams
    check("A side", a["side"], 0)
    check("B side", b["side"], 1)
    check("A club (home)", a["club"], 0)
    check("B team id", b["team_id"], 120)
    check("B record", b["record"], 300)
    check("B participants", [player(v) for v in b["parts"]], ["1:4", "1:9", "1:7"])
    check("B records", b["records"][8:], [300, 412, 412])
    check("describe 300", describe(300), "pattern 16 CT03")
    check("describe 301", describe(301), "pattern 16 CT03 variant 1 (never loads on retail)")
    check("describe 12", describe(12), "basic, set 0")
    check("describe 0", describe(0), "basic, in no set (never loads on retail)")
    check("B not stale", m.stale(b), False)
    # after half-time: the home club plays in slot 1, the away club in slot 0
    m2 = Match(synthetic(key=1))
    check("swapped problems", m2.problems, [])
    check("swapped A side", m2.teams[0]["side"], 1)
    check("swapped A club", m2.teams[0]["club"], 0)
    check("swapped B side", m2.teams[1]["side"], 0)
    check("swapped B team id", m2.teams[1]["team_id"], 120)
    # a record left in +0x0 that the controller no longer holds is stale
    m4 = Match(synthetic(state=1, record=380))
    check("stale record", m4.stale(m4.teams[1]), True)
    # player ids that disagree with the side read are reported
    m5 = Match(synthetic(id_bit=0))
    check("id mismatch reported", any("other side" in p for p in m5.problems), True)
    check("id mismatch keeps side", m5.teams[1]["side"], 1)
    # watch: one start per run, a new start when the record changes
    w = Watcher()
    starts = [len(w.step(Match(synthetic(state=s, record=r)))) for s, r in
              ((1, 300), (4, 300), (4, 300), (1, 300), (4, 301), (4, 412))]
    check("watch starts", starts, [0, 1, 0, 0, 1, 1])
    check("tally", w.tally.get(120), {300: 1, 301: 1, 412: 1})
    # tries: the counter's multiples of P passed; a pattern held in +0x0 got to the roll
    check("period read", Match(synthetic()).period, 60)
    check("forced period read", Match(synthetic(period=6)).period, 6)
    w = Watcher()
    for n, r in ((1, 300), (61, 300), (121, 412), (150, 412), (181, 12)):
        w.step(Match(synthetic(state=1, record=r, tries=n)))
    check("tries", w.tries.get(120), 3)
    check("rolls", w.rolls.get(120), 1)
    w = Watcher()
    for n in (0, 6, 12, 13):
        w.step(Match(synthetic(state=1, record=12, tries=n, period=6)))
    check("forced tries", w.tries.get(120), 3)
    # the same pattern starting twice, with +0x0 unchanged, is two rolls
    w = Watcher()
    for st in (1, 4, 1, 4):
        w.step(Match(synthetic(state=st, record=300, tries=0)))
    check("repeated start rolls", w.rolls.get(120), 2)
    # a bad vtable is reported
    bad = bytearray(synthetic().data)
    struct.pack_into("<I", bad, 0x1CAA6D0 + CTRL_VT_AT, 0)
    m3 = Match(BytesSource(bytes(bad), "bad"))
    check("bad vtable reported", any("vtable" in p for p in m3.problems), True)
    for p in problems:
        print("!! %s" % p)
    print("selftest: %d checks failed" % len(problems) if problems else "selftest: all checks passed")
    return 1 if problems else 0


def main(argv):
    args = argv[1:]
    if not args:
        print(__doc__)
        return 1
    cmd, rest = args[0], args[1:]
    if cmd == "show" and len(rest) == 1:
        return cmd_show(rest[0])
    if cmd == "watch":
        interval, spec = 0.1, "pine"
        i = 0
        while i < len(rest):
            if rest[i] == "--interval" and i + 1 < len(rest):
                interval = float(rest[i + 1])
                i += 2
            else:
                spec = rest[i]
                i += 1
        return cmd_watch(spec, interval)
    if cmd == "selftest" and not rest:
        return cmd_selftest()
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
