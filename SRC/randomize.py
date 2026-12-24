# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Game randomizer for Let's Make a Soccer Team! (PS2, PAL): one short string
gives everyone the same randomized game, built on LMASTER full
(DOC/RANDOMIZER.md).

A run string holds everything that decides the result:

    LMR1-0.11.0-S-1234ABCD
    |    |      | +-- the seed, 8 hex digits
    |    |      +---- the parts that are randomized, one letter each
    |    +----------- the LMASTER version the disc is built with
    +---------------- the randomizer's own version: it goes up whenever the
                      same seed would give a different result

The parts (each has its own stream of random numbers, from the seed and
its name, so turning one on or adding a new one never changes another).
Your own club, the rival and the third tier's 18 clubs keep their players,
managers and starting places:

  S squads  every computer club's players: each of the 10,975 squad slots
            of OTEAMMEMBER.TBB (clubs 3-441) gets a random player whose
            main position is that of the player who held it, so each squad
            keeps its shape and every player still has exactly one club.
            His age goes with him; the shirt number and the contract's
            years stay with the slot. Your own club, the free agents and
            the third tier's 18 clubs (442-459) are left alone.
  L leagues every one of the 242 league clubs (3-244) starts in a random
            place of the six nations' first and second divisions, with that
            place's finish last season, and so its promotion, relegation and
            cup places (PLRRSRC_INITTEAMDATA.TBB), and with its club rank and
            world rank points (PLRESOURCESIM.PAC): a computer club plays by
            its rank, so each division starts as strong as it was.
  A abilities  players swap their whole playing profile (PROFILE: rank,
            abilities, positions, skills, styles, potential, growth ...) with
            others of the same main position in PBDATA_EU.PAC: the computer
            clubs' players among themselves and the free agents among
            themselves, so the leagues are as strong as before. Name, age,
            looks and character stay. The players a new club or the rival can
            start with (TEAM_INIT_DATA.TBB) are left alone.
  F fixtures  each league's clubs change places in its fixture list, so they
            meet in another order (patch_disc.py --reroll fixtures).
  P sponsors  the clubs' main sponsors, the grounds' advert boards and the
            sponsors' fortunes are drawn from the seed (--reroll sponsors).
  K kits    the clubs swap kits, and the kits of later seasons are drawn from
            the seed (--reroll kits).
  M managers  the 439 clubs swap managers (PLRESOURCESIM.PAC), and the later
            ones are drawn from the seed (--reroll managers).
  E economy each switch of ECONOMY, the harder economy's and the balance
            group's that change money, is on or off by a coin toss.

`build` writes the randomized files to a copy of the disc first and then
LMASTER full over it, because --mod third-tier makes its own
OTEAMMEMBER.TBB and PLRRSRC_INITTEAMDATA.TBB from the ones the disc holds.
The title screen's banner shows the run string, and careers are saved to
BESLES-54151-Rnnn, apart from every other disc's. The same string, disc and tools
give the same image byte for byte; `build` prints its SHA-256 to compare,
and writes <out>.manifest.json (manifest.py) beside it.

Usage:
    python randomize.py new   [--parts SLAFPKME] [--seed <hex>]  # a run string for this LMASTER version (every part and a random seed unless given)
    python randomize.py show  <run string>                    # what it randomizes, and the economy it draws
    python randomize.py data  <run string> <DAT> <out folder> # only write the randomized files (S, L, A, M), as <out>/PARAM/...
    python randomize.py build <run string> <retail .iso> <out.iso> [--dat DAT] [--font <ttf>] [--realism <folder>] [--logos <folder>]
    python randomize.py info  <DAT>                           # check the results of fixed seeds; !! on any problem

`build` needs LMASTER full's own files (see INSTALL.md): the font, the
Realism pack and the logos, taken from the LMASTER-Mod and LMAST-Realism
clones beside this repository unless they are given.
"""
import copy
import functools
import hashlib
import os
import re
import secrets
import shutil
import subprocess
import sys
import zlib

import initteam
import lmseed
import pbdata
import teaminit
import toolrun

FORMAT = "LMR1"
PARTS = {                       # letter: (name, what it does), in the string's order
    "S": ("squads", "every computer club's players, position for position"),
    "L": ("leagues", "which league and division each club starts in"),
    "A": ("abilities", "players swap abilities with others of their position"),
    "F": ("fixtures", "the order each league's clubs meet in"),
    "P": ("sponsors", "the clubs' sponsors, the advert boards and the sponsors' fortunes"),
    "K": ("kits", "the clubs swap kits, and later seasons' kits are drawn afresh"),
    "M": ("managers", "the clubs swap managers, and later ones are drawn afresh"),
    "E": ("economy", "each harder-economy and money switch on or off"),
}
REROLLED = {"F": "fixtures", "P": "sponsors", "K": "kits", "M": "managers"}   # lmseed.REROLLS
STRING = re.compile(r"^%s-(\d+\.\d+\.\d+)-([A-Z]+)-([0-9A-F]{8})$" % FORMAT)

SRC = os.path.dirname(os.path.abspath(__file__))
BESIDE = os.path.dirname(os.path.dirname(SRC))
MOD_REPO = os.path.join(BESIDE, "LMASTER-Mod")
EDITION = "lmaster-full"        # Nexxus's choice, 2026-12-13
SQUADS = "PARAM/OTEAMMEMBER.TBB"
PLAYERS = "PARAM/PBDATA_EU.PAC"
LEAGUES = "PARAM/PLRRSRC_INITTEAMDATA.TBB"
CLUBS = "PARAM/PLRESOURCESIM.PAC"
NEW_CLUB = "PARAM/TEAM_INIT_DATA.TBB"
# The switches part E tosses for: --mod harder-economy, and those of --mod balance that change
# what things cost or pay. A new switch goes at the end, with a new FORMAT.
ECONOMY = ("facility-tiers", "wider-tickets", "dearer-ads", "sponsor-fees", "tv-fees",
           "season-demand", "overseas-bases", "transfer-fees", "fanbase", "merch-costs",
           "pr-costs", "camp-costs", "tour-costs", "sponsor-offers")
RANKS = ("rank", "world_rank")          # the fields of a club's record that part L moves
# The fields of a player's record that part A moves: how he plays and what follows from it
# (the status he asks of a club). His name, nation, age, body, looks and character stay.
PROFILE = ("rank", "position", "leg", "req_status", "potential", "growth", "explodetype",
           "foul_avoid", "weak_foot", "intelligence", "ball_touch", "dribble_style", "style",
           "skills", "tendency", "ability")


class Run:
    """A parsed run string: `version` (LMASTER's), `parts` (letters) and `seed`."""

    def __init__(self, version, parts, seed):
        bad = [p for p in parts if p not in PARTS]
        if bad or not parts:
            raise ValueError("parts are %s, not %r" % (
                ", ".join("%s (%s)" % (k, v[0]) for k, v in PARTS.items()), parts))
        self.version, self.seed = version, seed
        self.parts = "".join(p for p in PARTS if p in parts)       # one order, no repeats

    @classmethod
    def parse(cls, text):
        m = STRING.match(text.strip().upper())
        if not m:
            raise ValueError("%r isn't a run string like %s-0.11.0-S-1234ABCD" % (text, FORMAT))
        run = cls(m.group(1), m.group(2), int(m.group(3), 16))
        if run.parts != m.group(2):
            raise ValueError("%r: the parts should read %s" % (text, run.parts))
        return run

    def __str__(self):
        return "%s-%s-%s-%08X" % (FORMAT, self.version, self.parts, self.seed)

    def stream(self, part):
        """The random numbers of one part (its letter), apart from every other's."""
        return lmseed.Rng(lmseed.mix(self.seed, zlib.crc32(PARTS[part][0].encode())))


def shuffle_squads(ot, positions, rng):
    """Deal the players of OteamMembers `ot` out again among the slots of the same main
    position (`positions[player]`), with their ages."""
    slots = {}
    for team in sorted(ot.squads):
        if team >= initteam.OTEAM_END:
            continue                                    # the third tier's clubs
        for m in ot.squads[team]:
            slots.setdefault(positions[m.player], []).append(m)
    for pos in sorted(slots):
        members = slots[pos]
        players = [(m.player, m.age) for m in members]
        rng.shuffle(players)
        for m, (player, age) in zip(members, players):
            initteam.set_member(m, "player", player)
            initteam.set_member(m, "age", age)


def shuffle_leagues(init, db, rng):
    """Give the clubs of InitTeamData `init` each other's places in the starting divisions
    and in every past record, as many `initteam.py swap`s would: a place keeps its division
    and its finish last season. In TeamDb `db` a club takes its new place's club rank and world
    rank points. A match scales a computer club's players by its club rank, and the first
    year end would rank it by its division anyway (DOC/SAVE_FORMAT.md#fields-found-so-far),
    so a big club left with its rank would only make the first season lopsided."""
    clubs = sorted(init.league_clubs())
    order = list(clubs)
    rng.shuffle(order)
    new = dict(zip(clubs, order))
    for ids in [d.ids for d in init.divisions] + init.past:
        ids[:] = [new.get(t, t) for t in ids]
    ranks = {t: [db.records[t][f] for f in RANKS] for t in clubs}
    for place, club in new.items():
        for field, value in zip(RANKS, ranks[place]):
            initteam.set_team_field(db.records[club], field, value)


def shuffle_managers(db, rng):
    """Deal the managers of the clubs in TeamDb `db` out again among teams 3-441."""
    teams = range(initteam.OTEAM_FIRST, initteam.OTEAM_END)
    managers = [db.records[t]["manager"] for t in teams]
    rng.shuffle(managers)
    for t, m in zip(teams, managers):
        initteam.set_team_field(db.records[t], "manager", m)


def ability_pools(dat):
    """(the computer clubs' players, the free agents): the ids part A shuffles, less the
    players a new club, its youth team or the rival can start with."""
    own = {t.field(r, "player") for t in teaminit.load(os.path.join(dat, NEW_CLUB))[3]
           if t.kind == "players" for r in t.records}
    clubs = set(squad_ids(initteam.OteamMembers(os.path.join(dat, SQUADS))))
    return (sorted(clubs - own),
            [i for i in range(pbdata.RANKED) if i not in clubs and i not in own])


def shuffle_abilities(players, pools, rng):
    """Swap the PROFILE of the players (pbdata Records) of each pool among those of the same
    main position. Every rank and main position keeps its number of players, which the
    executable's group table fixes (pbdata.GROUP_TABLE), so only the pack changes."""
    for pool in pools:
        groups = {}
        for i in pool:
            groups.setdefault(players[i].fields["position"][0], []).append(i)
        for pos in sorted(groups):
            ids = groups[pos]
            profiles = [[(players[i].raw_fields[f], players[i].fields[f]) for f in PROFILE]
                        for i in ids]
            rng.shuffle(profiles)
            for i, profile in zip(ids, profiles):
                for f, (raw, shown) in zip(PROFILE, profile):
                    players[i].raw_fields[f], players[i].fields[f] = raw, shown


@functools.lru_cache(maxsize=1)
def people(dat):
    """(PbData, {kind: its Records}) of PBDATA_EU.PAC. Decoding them takes seconds, so they
    are read once: change copies, not these."""
    db = pbdata.PbData(os.path.join(dat, PLAYERS))
    return db, {k: list(db.records(k)) for k in pbdata.KINDS}


def copy_record(record):
    new = copy.copy(record)
    new.raw_fields, new.fields = dict(record.raw_fields), dict(record.fields)
    return new


def abilities_pack(dat, rng):
    """(PBDATA_EU.PAC with the abilities shuffled, its PbData, its new players)."""
    db, retail = people(dat)
    records = dict(retail, players=[copy_record(p) for p in retail["players"]])
    table = pbdata.build_ranking(retail["players"], db.entry2)[2]
    shuffle_abilities(records["players"], ability_pools(dat), rng)
    entry2, entry3, new_table = pbdata.build_ranking(records["players"], db.entry2)
    if new_table != table:
        raise ValueError("the abilities' shuffle changed the size of a rank and position group")
    return (pbdata.rebuild(db, pbdata.encode_records(records), entry2, entry3), db,
            records["players"])


def economy(run):
    """The switches of ECONOMY the run turns on."""
    if "E" not in run.parts:
        return []
    rng = run.stream("E")
    return [name for name in ECONOMY if rng.below(2)]


def reroll_text(run):
    """patch_disc.py's --reroll value for the run, or ""."""
    names = [name for part, name in REROLLED.items() if part in run.parts]
    return "%s=%08X" % (",".join(names), run.seed) if names else ""


def main_positions(dat, ids):
    db = pbdata.PbData(os.path.join(dat, PLAYERS))
    return {i: db.record("players", i).fields["position"][0] for i in ids}


def squad_ids(ot):
    return [m.player for t in sorted(ot.squads) for m in ot.squads[t]]


def randomized(run, dat):
    """{path in DAT: new bytes} for the run."""
    out = {}
    if "S" in run.parts:
        ot = initteam.OteamMembers(os.path.join(dat, SQUADS))
        shuffle_squads(ot, main_positions(dat, squad_ids(ot)), run.stream("S"))
        out[SQUADS] = ot.encode()
    db = initteam.TeamDb(os.path.join(dat, CLUBS))      # parts L and M both change it
    if "L" in run.parts:
        init = initteam.InitTeamData(os.path.join(dat, LEAGUES))
        shuffle_leagues(init, db, run.stream("L"))
        out[LEAGUES] = init.encode()
    if "A" in run.parts:
        out[PLAYERS] = abilities_pack(dat, run.stream("A"))[0]
    if "M" in run.parts:
        shuffle_managers(db, run.stream("M"))
    if "L" in run.parts or "M" in run.parts:
        out[CLUBS] = db.encode()
    return out


def lmaster_version():
    """The version of the LMASTER-Mod clone beside this repository."""
    path = os.path.join(MOD_REPO, "VERSION")
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        raise ValueError("no LMASTER version: %s is missing" % path)


def write_files(files, folder):
    paths = {}
    for name, data in sorted(files.items()):
        path = os.path.join(folder, *name.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        paths[name] = path
    return paths


def file_hash(path, kind):
    h = hashlib.new(kind)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def tool(args):
    """Run one of the other tools and return its output; stop if it fails."""
    p = subprocess.run(toolrun.command(args), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=toolrun.environment())
    if p.returncode:
        raise ValueError("%s failed:\n%s" % (args[0], (p.stdout + p.stderr)[-2000:]))
    return p.stdout


def cmd_new(parts, seed):
    print(Run(lmaster_version(), parts.upper(), secrets.randbits(32) if seed is None else seed))
    return 0


def cmd_show(run):
    print("%s\n  LMASTER %s full, seed %08X" % (run, run.version, run.seed))
    for p, (name, what) in PARTS.items():
        print("  %s %-9s %s" % (p, name, what if p in run.parts else "as in LMASTER full"))
    if "E" in run.parts:
        print("  the economy's switches: %s" % (", ".join(economy(run)) or "none"))
    return 0


def cmd_data(run, dat, folder):
    if os.path.abspath(folder) == os.path.abspath(dat):
        raise ValueError("refusing to write over %s" % dat)
    for name, path in write_files(randomized(run, dat), folder).items():
        print("%s: %s, SHA-256 %s" % (path, run, file_hash(path, "sha256")))
    made = [PARTS[p][0] for p in run.parts if p in "FPKE"]
    if made:
        print("not written: %s, which LMASTER's own build makes" % ", ".join(made))
    return 0


def cmd_build(run, image, out, dat, font, realism, logos):
    import tempfile
    import vcdiff
    have = lmaster_version()
    if run.version != have:
        raise ValueError("%s is for LMASTER %s, but the LMASTER-Mod clone is %s: the disc would "
                         "differ. Check out that version of both repositories" % (run, run.version, have))
    if os.path.exists(out):
        raise ValueError("%s exists; give a new file name" % out)
    for path in (font, realism, logos):
        if not os.path.exists(path):
            raise ValueError("LMASTER full needs %s" % path)
    if file_hash(image, "sha1") != vcdiff.REDUMP_SHA1:
        raise ValueError("%s isn't the PAL Redump image, so its build would match nobody else's"
                         % image)
    options = ["--mod", ",".join([EDITION] + economy(run)), "--font", font, "--realism", realism,
               "--logos", logos, "--version", run.version, "--run", str(run)]
    if reroll_text(run):
        options += ["--reroll", reroll_text(run)]
    part = out + ".part"
    try:
        with tempfile.TemporaryDirectory() as tmp:
            files = write_files(randomized(run, dat), tmp)
            print("%s: the randomized files" % run, flush=True)
            if files:
                tool(["patch_disc.py", "patch", image, part]
                     + ["%s=%s" % kv for kv in files.items()] + ["--copies", "--dat", dat])
            else:
                shutil.copyfile(image, part)
            print("%s: LMASTER full over them (about 20 minutes)" % run, flush=True)
            log = tool(["patch_disc.py", "patch", part, "--in-place", "--copies", "--dat", dat]
                       + options)
            # A switch that finds no file for itself is left out with a note: not this disc.
            missing = [x for x in log.splitlines() if re.search(r"[a-z-]+ skipped", x)]
            if missing:
                raise ValueError("the build left something out:\n" + "\n".join(missing))
            log_path = os.path.join(tmp, "build.log")
            with open(log_path, "w", encoding="utf-8") as f:
                f.write(log)
            tool(["manifest.py", "make", out + ".manifest.json", "--no-date", "--log", log_path]
                 + options)
        os.replace(part, out)
    finally:
        if os.path.exists(part):
            os.remove(part)
    print("%s: %s\n  SHA-256 %s" % (out, run, file_hash(out, "sha256")))
    return 0


# The CRC-32 of each part's result for fixed seeds, frozen for LMR1 on 2026-12-24 (K again
# later that day, for club-kits' wider keeper kits, before any release had the randomizer): a
# change here changes every run, and needs a new FORMAT.
SEEDS = (0x00000000, 0x31031996, 0xFFFFFFFF)
KNOWN = {
    "S": (0x3d036e5f, 0x926bfd05, 0x4a7063c4),
    "L": (0x2889539f, 0xbc8b2397, 0x30678684),
    "A": (0x358f137e, 0x1c5aa114, 0x53c26f98),
    "F": (0xce79d34f, 0xc6d97d5e, 0xe028964c),
    "P": (0xf5971147, 0x7f5f7c6b, 0x96414c34),
    "K": (0xc0054b29, 0x5c73cd6c, 0x2392222d),
    "M": (0xcdbe117c, 0xaa2a3fa6, 0xae4dced7),
    "E": (0x2cc2b8c0, 0x0dd2a428, 0x83408aba),
}


def check_squads(run, dat):
    path = os.path.join(dat, SQUADS)
    old = initteam.OteamMembers(path)
    positions = main_positions(dat, squad_ids(old))
    before = [(t, m) for t in sorted(old.squads) for m in old.squads[t]]
    ages = {m.player: m.age for _, m in before}
    new = initteam.OteamMembers(path)
    shuffle_squads(new, positions, run.stream("S"))
    data, bad = new.encode(), []
    after = [m for t in sorted(new.squads) for m in new.squads[t]]
    if len(data) != len(old.buf):
        bad.append("%d bytes, not %d" % (len(data), len(old.buf)))
    if sorted(m.player for m in after) != sorted(ages):
        bad.append("a player is missing or has two clubs")
    if any(positions[a.player] != positions[b.player] for (_, a), b in zip(before, after)):
        bad.append("a slot changed position")
    if any(m.age != ages[m.player] for m in after):
        bad.append("a player's age changed")
    if any((a.shirt, a.contract) != (b.shirt, b.contract) for (_, a), b in zip(before, after)):
        bad.append("a slot's shirt or contract changed")
    home = {m.player: t for t, m in before}
    stayed = sum(home[m.player] == t for (t, _), m in zip(before, after))
    return data, "%d players in %d clubs, %d at their own club" % (
        len(after), len(new.squads), stayed), bad


def check_leagues(run, dat):
    path = os.path.join(dat, LEAGUES)
    old, new = initteam.InitTeamData(path), initteam.InitTeamData(path)
    before, after = (initteam.TeamDb(os.path.join(dat, CLUBS)) for _ in range(2))
    shuffle_leagues(new, after, run.stream("L"))
    data, bad = new.encode(), []
    a, b = old.league_clubs(), new.league_clubs()
    if len(data) != len(old.buf) or sorted(a) != sorted(b):
        bad.append("a club is missing or has two places")
    if [len(d.teams) for d in old.divisions] != [len(d.teams) for d in new.divisions]:
        bad.append("a division changed size")
    if [old.past_record(d) for d in old.divisions] != [new.past_record(d) for d in new.divisions]:
        bad.append("a division isn't its past record's clubs")
    if any((x in a) != (y in a) or x not in a and x != y
           for r, s in zip(old.past, new.past) for x, y in zip(r, s)):
        bad.append("a past record changed a club from outside the leagues")
    for d, e in zip(old.divisions, new.divisions):
        if any(before.records[x][f] != after.records[y][f] for x, y in zip(d.ids, e.ids) if x in a
               for f in RANKS):
            bad.append("a place in league %d, division %d changed its rank" % (d.league, d.div))
    if any(dict(before.records[t], **dict.fromkeys(RANKS)) != dict(after.records[t], **dict.fromkeys(RANKS))
           or t not in a and before.records[t] != after.records[t] for t in before.records):
        bad.append("another club or field changed")
    data += after.encode()
    return data, "%d clubs, %d in their own division, %d in their own nation" % (
        len(b), sum(a[t] == b[t] for t in a), sum(a[t][0] == b[t][0] for t in a)), bad


def check_abilities(run, dat):
    data, db, players = abilities_pack(dat, run.stream("A"))
    pools, bad = ability_pools(dat), []
    old = people(dat)[1]["players"]
    if len(data) != len(db.file):
        bad.append("%d bytes, not %d" % (len(data), len(db.file)))
    keep = [f[0] for f in pbdata.PLAYER_FIELDS if f[0] not in PROFILE]
    if any(p.raw_fields[f] != q.raw_fields[f] for p, q in zip(old, players) for f in keep):
        bad.append("a field outside the profile changed")
    if any(p.fields["position"][0] != q.fields["position"][0] for p, q in zip(old, players)):
        bad.append("a main position changed")
    shuffled = set(pools[0]) | set(pools[1])
    if any(p.encode() != q.encode() for i, (p, q) in enumerate(zip(old, players))
           if i not in shuffled):
        bad.append("a player outside the pools changed")

    def profiles(records, pool):
        return sorted(repr([records[i].raw_fields[f] for f in PROFILE]) for i in pool)
    if any(profiles(old, p) != profiles(players, p) for p in pools):
        bad.append("a profile is missing or used twice")
    return data, "%d club players and %d free agents swap" % tuple(map(len, pools)), bad


def check_fixtures(run, dat):
    import schedule
    with open(os.path.join(dat, "PARAM", schedule.COMPE_PAC), "rb") as f:
        old = schedule.balance_pack(f.read())[0]
    lmseed.reroll(reroll_text(run))
    data, uids = schedule.shuffle_leagues(old, lambda uid: lmseed.stream("fixtures", uid))
    a, b = (schedule.pac.binpac_blobs(x)[1] for x in (old, data))
    bad = []
    for u in uids:
        if schedule.league_stats(schedule.Competition(a[u])) != schedule.league_stats(
                schedule.Competition(b[u])):
            bad.append("UID %d's rounds changed" % u)
    if any(x != y for u, (x, y) in enumerate(zip(a, b)) if u not in uids):
        bad.append("another competition changed")
    return data, "%d league schedules" % len(uids), bad


def check_sponsors(run, dat):
    import patch_disc
    import sponsoreras
    lmseed.reroll(reroll_text(run))
    a = patch_disc.sponsor_mults() + sponsoreras.mults()
    lmseed.reroll("")
    same = a == patch_disc.sponsor_mults() + sponsoreras.mults()
    bad = []
    if same != (run.seed == lmseed.SEED):       # LMASTER's own seed gives LMASTER's sponsors
        bad.append("the multipliers are%s LMASTER's" % ("" if same else " not"))
    return repr(a).encode(), "multipliers %s" % " ".join("%08x" % x for x in a), bad


def check_kits(run, dat):
    import uniform
    with open(os.path.join(dat, "PLAYER", uniform.UNIFORM_LIST), "rb") as f:
        blob = f.read()
    player = os.path.join(dat, "PLAYER")            # with kit-standards, as LMASTER full builds
    lmseed.reroll(reroll_text(run), but=("kit-swap",))      # the same keeper kits, not swapped
    old = uniform.apply_kits(blob, standard=True, player=player)
    lmseed.reroll(reroll_text(run))
    data, bad = uniform.apply_kits(blob, standard=True, player=player), []
    a, b = (uniform._all_rows(x) for x in (old, data))
    if [r[0] for r in a] != [r[0] for r in b]:
        bad.append("a row changed team")
    if sorted(repr(r[1:]) for r in a) != sorted(repr(r[1:]) for r in b):
        bad.append("a kit is missing or used twice")
    if any(x != y for x, y in zip(a, b) if x[1] not in uniform.KEEPER_FLAGS
           or not uniform.FIRST_TEAM <= x[0] <= uniform.KEEPER_LAST):
        bad.append("a licensed or a national team's kit changed")
    return data, "%d of %d teams in another kit" % (sum(x != y for x, y in zip(a, b)), len(a)), bad


def check_managers(run, dat):
    path = os.path.join(dat, CLUBS)
    old, new = initteam.TeamDb(path), initteam.TeamDb(path)
    shuffle_managers(new, run.stream("M"))
    data, bad = new.encode(), []
    if sorted(r["manager"] for r in old.records.values()) != sorted(
            r["manager"] for r in new.records.values()):
        bad.append("a manager is missing or has two clubs")
    if any(dict(old.records[t], manager=0) != dict(new.records[t], manager=0) for t in old.records):
        bad.append("another field changed")
    moved = sum(old.records[t] != new.records[t] for t in old.records)
    if any(old.records[t] != new.records[t] for t in old.records if t >= initteam.OTEAM_END):
        bad.append("a third-tier club changed")
    return data, "%d of %d clubs with another manager" % (moved, len(old.records)), bad


def check_economy(run, dat):
    import patch_disc
    names = economy(run)
    bad = ["%s isn't a difficulty switch" % n for n in ECONOMY if n not in patch_disc.DIFFICULTY]
    return ",".join(names).encode(), ", ".join(names) or "none", bad


CHECKS = {"S": check_squads, "L": check_leagues, "A": check_abilities, "F": check_fixtures,
          "P": check_sponsors, "K": check_kits, "M": check_managers, "E": check_economy}


def cmd_info(dat, parts="".join(PARTS)):
    """Check each part's result for the fixed SEEDS against the retail data, and its CRC-32
    against KNOWN. Every part runs on its own and with all the others in the string: the
    result must be the same."""
    failed = 0
    for part in Run("0.0.0", parts, 0).parts:
        check = CHECKS[part]
        for seed, known in zip(SEEDS, KNOWN[part]):
            run = Run("0.0.0", part, seed)
            data, what, bad = check(run, dat)
            whole = Run("0.0.0", "".join(PARTS), seed)
            if str(Run.parse(str(whole))) != str(whole):
                bad.append("the string doesn't read back")
            if whole.stream(part).next32() != run.stream(part).next32():
                bad.append("the other parts change its numbers")
            lmseed.reroll("")
            crc = zlib.crc32(data)
            if crc != known:
                bad.append("CRC-32 0x%08x, expected 0x%08x" % (crc, known))
            print("%s, seed %08X: %s, CRC-32 0x%08x%s" % (
                PARTS[part][0], seed, what, crc, "  !! " + "; ".join(bad) if bad else ""))
            failed += bool(bad)
    return 1 if failed else 0


def _opt(args, flag, default=None):
    if flag not in args:
        return default
    i = args.index(flag)
    if i + 1 >= len(args):
        raise ValueError("%s needs a value" % flag)
    value = args[i + 1]
    del args[i:i + 2]
    return value


def main(argv):
    code = toolrun.dispatch(argv)
    if code is not None:
        return code
    args = argv[2:]
    cmd = argv[1] if len(argv) > 1 else ""
    try:
        if cmd == "new":
            parts, seed = _opt(args, "--parts", "".join(PARTS)), _opt(args, "--seed")
            if seed is not None:
                seed = int(seed, 16)
                if not 0 <= seed <= lmseed.M32:
                    raise ValueError("the seed is up to 8 hex digits")
            if not args:
                return cmd_new(parts, seed)
        elif cmd == "show" and len(args) == 1:
            return cmd_show(Run.parse(args[0]))
        elif cmd == "data" and len(args) == 3:
            return cmd_data(Run.parse(args[0]), args[1], args[2])
        elif cmd == "info" and len(args) in (1, 2):
            return cmd_info(*args)
        elif cmd == "build":
            dat = _opt(args, "--dat", "DAT")
            font = _opt(args, "--font", os.path.join(MOD_REPO, "fonts", "RobotoCondensed[wght].ttf"))
            realism = _opt(args, "--realism", os.path.join(BESIDE, "LMAST-Realism"))
            logos = _opt(args, "--logos", os.path.join(MOD_REPO, "logos"))
            if len(args) == 3:
                return cmd_build(Run.parse(args[0]), args[1], args[2], dat, font, realism, logos)
    except ValueError as e:
        raise SystemExit(str(e))
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
