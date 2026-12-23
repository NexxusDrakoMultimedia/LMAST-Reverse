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
its name, so turning one on or adding a new one never changes another):

  S squads  every computer club's players: each of the 10,975 squad slots
            of OTEAMMEMBER.TBB (clubs 3-441) gets a random player whose
            main position is that of the player who held it, so each squad
            keeps its shape and every player still has exactly one club.
            His age goes with him; the shirt number and the contract's
            years stay with the slot. Your own club, the free agents and
            the third tier's 18 clubs (442-459) are left alone.

`build` writes the randomized files to a copy of the disc first and then
LMASTER full over it, because --mod third-tier makes its own
OTEAMMEMBER.TBB from the one the disc holds. The same string, disc and tools
give the same image byte for byte; `build` prints its SHA-256 to compare,
and writes <out>.manifest.json (manifest.py) beside it.

Usage:
    python randomize.py new   [--parts S] [--seed <hex>]      # a run string for this LMASTER version (a random seed without --seed)
    python randomize.py show  <run string>                    # what it randomizes
    python randomize.py data  <run string> <DAT> <out folder> # only write the randomized files, as <out>/PARAM/...
    python randomize.py build <run string> <retail .iso> <out.iso> [--dat DAT] [--font <ttf>] [--realism <folder>] [--logos <folder>]
    python randomize.py info  <DAT>                           # check the results of fixed seeds; !! on any problem

`build` needs LMASTER full's own files (see INSTALL.md): the font, the
Realism pack and the logos, taken from the LMASTER-Mod and LMAST-Realism
clones beside this repository unless they are given.
"""
import hashlib
import os
import re
import secrets
import subprocess
import sys
import zlib

import initteam
import lmseed
import pbdata

FORMAT = "LMR1"
PARTS = {"S": ("squads", "every computer club's players, position for position")}
STRING = re.compile(r"^%s-(\d+\.\d+\.\d+)-([A-Z]+)-([0-9A-F]{8})$" % FORMAT)

SRC = os.path.dirname(os.path.abspath(__file__))
BESIDE = os.path.dirname(os.path.dirname(SRC))
MOD_REPO = os.path.join(BESIDE, "LMASTER-Mod")
EDITION = "lmaster-full"        # Nexxus's choice, 2026-12-13
SQUADS = "PARAM/OTEAMMEMBER.TBB"
PLAYERS = "PARAM/PBDATA_EU.PAC"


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
    p = subprocess.run([sys.executable, os.path.join(SRC, args[0])] + args[1:],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    if p.returncode:
        raise ValueError("%s failed:\n%s" % (args[0], (p.stdout + p.stderr)[-2000:]))
    return p.stdout


def cmd_new(parts, seed):
    print(Run(lmaster_version(), parts.upper(), secrets.randbits(32) if seed is None else seed))
    return 0


def cmd_show(run):
    print("%s\n  LMASTER %s full, seed %08X" % (run, run.version, run.seed))
    for p, (name, what) in PARTS.items():
        print("  %s %-8s %s" % (p, name, what if p in run.parts else "as in LMASTER full"))
    return 0


def cmd_data(run, dat, folder):
    if os.path.abspath(folder) == os.path.abspath(dat):
        raise ValueError("refusing to write over %s" % dat)
    for name, path in write_files(randomized(run, dat), folder).items():
        print("%s: %s, SHA-256 %s" % (path, run, file_hash(path, "sha256")))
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
    options = ["--mod", EDITION, "--font", font, "--realism", realism, "--logos", logos,
               "--version", run.version]
    part = out + ".part"
    try:
        with tempfile.TemporaryDirectory() as tmp:
            files = write_files(randomized(run, dat), tmp)
            tool(["patch_disc.py", "patch", image, part]
                 + ["%s=%s" % kv for kv in files.items()] + ["--copies", "--dat", dat])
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


# The CRC-32 of each part's file for fixed seeds, frozen for LMR1 on 2026-12-24: a change
# here changes every run, and needs a new FORMAT.
KNOWN = {0x00000000: 0x3d036e5f, 0x31031996: 0x926bfd05, 0xFFFFFFFF: 0x4a7063c4}


def cmd_info(dat):
    """Check the randomized files of the KNOWN seeds against the retail ones."""
    path = os.path.join(dat, SQUADS)
    old = initteam.OteamMembers(path)
    positions = main_positions(dat, squad_ids(old))
    before = [(t, m) for t in sorted(old.squads) for m in old.squads[t]]
    ages = {m.player: m.age for _, m in before}
    failed = 0
    for seed, known in KNOWN.items():
        run = Run("0.0.0", "S", seed)
        bad = []
        if str(Run.parse(str(run))) != str(run):
            bad.append("the string doesn't read back")
        new = initteam.OteamMembers(path)
        shuffle_squads(new, positions, run.stream("S"))
        data = new.encode()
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
        crc = zlib.crc32(data)
        if crc != known:
            bad.append("CRC-32 0x%08x, expected %s" % (crc, "0x%08x" % known if known else "none yet"))
        home = {m.player: t for t, m in before}
        stayed = sum(home[m.player] == t for (t, _), m in zip(before, after))
        print("squads, seed %08X: %d players in %d clubs, %d at their own club, CRC-32 0x%08x%s" % (
            seed, len(after), len(new.squads), stayed, crc, "  !! " + "; ".join(bad) if bad else ""))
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
        elif cmd == "info" and len(args) == 1:
            return cmd_info(args[0])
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
