# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Sponsor offers: the checks behind `patch_disc.py --mod sponsor-offers`
(LMASTER max, the balance group) and `--mod sponsor-shuffle` (LMASTER
classic and up, the sponsor-variety group), for Let's Make a Soccer
Team! (PS2). Nexxus's plan "A + C", and choice that the sub-sponsors take
the same band, 2026-12-11; the shuffle split off as a switch of its own,
2026-12-13 (DOC/LMASTER_MOD.md#sponsor-offers).

When the game draws the sponsors it offers you (pwkSponsor_UpdateStatus,
SIMPRG.REL 0x16af40), it:

  band     counts the status thresholds at SIMPRG.REL 0x1dab78 (9 u32s) that
           are below your status (pwkTeam_Status), clamped to 8 at 0x168f18,
           and takes that row of the main list's sizes (0x1da938) or the
           sub-sponsors' (0x1da9c8): one band for both lists (0x168ea0)
  shuffle  shuffles the eligible list with 20 random swaps (0x1689a8: list
           $a0, element size $a1, count $a2), then fills the offers from
           its front

sponsor-offers sets the band from your club's world ranking position once it
has one (PlTeamData +0x41fc, 1 = best, 0 before the first ranking):

  band = 8 - (position - 1) * 8 / ranked      (ranked: 441, 459 with the third tier)

eight equal slices, 8 at the top. Before the first ranking the band comes
from your status, as in the retail game, and the sponsors' own conditions
always read your status. With sponsor-shuffle the shuffle becomes a whole one (Fisher-Yates,
through the game's fcEuroRand_Get0toI and g_paramSeed) for the three calls
with 4-byte elements, the offer draw's; the fourth call (0x16c4dc, 2-byte
elements, a competition's broadcast sponsors) keeps the retail shuffle.

Usage:
    python sponsoroffers.py info     <ISO dir> [retail ISO dir]   # the thresholds, the shuffle's callers, the hooks; !! on a problem
    python sponsoroffers.py bands    [ranked]      # which positions take which band (441 by default)
    python sponsoroffers.py selftest               # run both switches' machine code against band() and shuffle()

<ISO dir> is ISO/ (or ISO_JP/: the addresses are found through gamever.py).
To read a built disc, extract it (extract_disc.py extract <disc> <dir>) and
give the retail folder of the same release as [retail ISO dir]: the hooks'
addresses are found in the retail files, since the switches change the
bytes gamever.py compares, and the words are read from the built ones.
"""
import os
import random
import struct
import sys

THRESHOLDS = 0x1DAB78               # SIMPRG.REL: the 9 status thresholds of the band count
RETAIL_THRESHOLDS = (0, 4370, 8739, 13108, 21846, 30584, 39322, 52429, 61167)
SHUFFLE = 0x1689A8                  # the 20-swap shuffle
CALLERS = {0x16A40C: 4, 0x16A560: 4, 0x16A584: 4, 0x16C4DC: 2}   # its calls and their element sizes
BAND_WORD = 0x168F18                # sltiu $v1, $s1, 9: the clamp
M32 = 0xFFFFFFFF
JUNK = (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 24, 25)   # $v1, $a0-$a3, $t0-$t9: a call may change them


def band(position, ranked):
    """The switch's band for a world ranking position, or None (the status band) when the club
    isn't ranked 1..ranked."""
    if not 1 <= position <= ranked:
        return None
    return 8 - (position - 1) * 8 // ranked


def status_band(status, thresholds=RETAIL_THRESHOLDS):
    """The retail band of a status (0x168ea0): the thresholds below it, at most 8."""
    return min(8, sum(1 for t in thresholds if t < status))


def shuffle(items, rand):
    """The switch's whole shuffle of a list, rand(n) giving 0..n-1 as fcEuroRand_Get0toI does."""
    out = list(items)
    i = len(out)
    while i >= 2:
        k = rand(i)
        i -= 1
        out[i], out[k] = out[k], out[i]
    return out


# --- commands ----------------------------------------------------------------------------------

def cmd_info(iso, retail=None):
    import gamever
    import patch_disc as pd
    rel = os.path.join(iso, "DLL", "SIMPRG.REL")
    data = open(rel, "rb").read()
    bad = 0
    try:
        ref = _retail_file(iso, retail, os.path.join("DLL", "SIMPRG.REL"))
        at = gamever.at(ref, THRESHOLDS, 0x24)
        shuffle_at = gamever.at(ref, SHUFFLE, 0x10)
        callers = [(gamever.at(ref, pal, 0x10), size) for pal, size in sorted(CALLERS.items())]
        clamp = gamever.at(ref, BAND_WORD, 0x10)
    except ValueError as e:
        print("  !! can't place the hooks: %s; for a built disc, give the retail ISO dir too" % e)
        return 1

    def word(addr):
        return struct.unpack_from("<I", data, addr)[0]
    held = struct.unpack_from("<9I", data, at)
    note = "" if held == RETAIL_THRESHOLDS else "  !! not the retail thresholds"
    bad += bool(note)
    print("status thresholds at 0x%x: %s%s" % (at, " ".join(str(t) for t in held), note))
    call = 0x0C000000 | shuffle_at >> 2
    found = [k for k in range(0, len(data) - 3, 4) if word(k) == call]
    print("the shuffle at 0x%x: %d calls" % (shuffle_at, len(found)))
    for k, size in callers:
        sizes = [word(k - 4 * n) & 0xFFFF for n in range(-1, 4) if word(k - 4 * n) >> 16 == 0x2405]
        why = []
        if k not in found:
            why.append("no jal to the shuffle")
        if sizes[:1] != [size]:
            why.append("element size %s, not %d" % (sizes[:1] or "unset", size))
        bad += bool(why)
        print("  0x%x  element size %d%s" % (k, size, "  !! " + "; ".join(why) if why else ""))
    if len(found) != len(CALLERS):
        bad += 1
        print("  !! %d calls, not %d" % (len(found), len(CALLERS)))
    head = shuffle_at
    # sponsor-offers writes the band's hook, sponsor-shuffle the shuffle's (split 2026-12-13).
    for at_, held, retail_words, patched, name in (
            (clamp, (word(clamp),), (pd.sltiu(pd.V1, pd.S1, 9),), (pd.jal(pd.OFFER_BAND),),
             "sponsor-offers"),
            (head, (word(head), word(head + 4)), pd.SHUFFLE_HEAD, (pd.j(pd.OFFER_SHUFFLE), pd.NOP),
             "sponsor-shuffle")):
        state = {retail_words: "retail", patched: name}.get(held)
        if state is None:
            bad += 1
        print("the %s hook at 0x%x: %s" % (name, at_, state or "%s  !! neither retail nor %s"
                                         % (" ".join("%08x" % w for w in held), name)))
    return 1 if bad else 0


def _retail_file(iso, retail, name):
    """The retail file to find addresses in: `name` under `retail`, after checking it is the
    same release as `iso`; the file under `iso` when no retail folder is given."""
    import gamever
    if retail is None:
        return os.path.join(iso, name)
    if gamever.exe_name(iso) != gamever.exe_name(retail):
        raise ValueError("%s and %s are different releases" % (iso, retail))
    return os.path.join(retail, name)


def cmd_bands(ranked="441"):
    ranked = int(ranked)
    print("position     band   (retail: the band of your status; thresholds %s)"
          % " ".join(str(t) for t in RETAIL_THRESHOLDS))
    start = 1
    for p in range(1, ranked + 2):
        if p > ranked or band(p, ranked) != band(start, ranked):
            print("%4d-%-4d    %d" % (start, p - 1, band(start, ranked)))
            start = p
    print("0 (not yet ranked): the status band")
    return 0


def _rand_mock(seed_addr, rng, calls):
    """fcEuroRand_Get0toI's stand-in for the emulator: checks $a0 is g_paramSeed, records n,
    returns (r * n) >> 16 as the game does, and leaves junk in the registers a call may change."""
    import patch_disc as pd

    def call(reg):
        if reg[pd.A0] != seed_addr:
            raise RuntimeError("rand called with $a0 %#x, not g_paramSeed" % reg[pd.A0])
        n = reg[pd.A1] & 0xFFFF
        r = rng.getrandbits(16)
        calls.append(n)
        for k in JUNK:
            reg[k] = rng.getrandbits(32)
        reg[pd.V0] = 0 if n < 2 else (r * n) >> 16
    return call


def band_code(pd, ranked):
    """The band routine and the world position routine it calls, as one run of words from
    OFFER_BAND (the gap between them zero)."""
    band_words = pd.offer_band_words(ranked=ranked)
    gap = (pd.WORLD_POS - pd.OFFER_BAND) // 4 - len(band_words)
    if gap < 0:
        raise RuntimeError("the band routine runs into the world position routine")
    return band_words + [0] * gap + pd.world_pos_words(ranked=ranked)


def _selftest_band(pd, cluberas):
    runs = bad = 0
    import sponsortiers
    hi, lo = sponsortiers.PWORK_PAL
    root = (hi << 16) + (lo - 0x10000 if lo & 0x8000 else lo)
    for ranked in (441, 459):
        code = band_code(pd, ranked)
        cases = [(None, 0, None)] + [(0x1F80000, -1, 5)] + \
                [(0x1F80000, 0x10000, p) for p in list(range(0, 60)) + list(range(ranked - 60, ranked + 3))]
        for p_root, block, position in cases:
            for counted in range(0, 10):
                mem = {}
                if p_root is not None:
                    mem.update({root + i: b for i, b in enumerate(struct.pack("<I", p_root))})
                    mem.update({p_root + 0x1C + i: b for i, b in enumerate(struct.pack("<I", 0x100000))})
                    mem.update({p_root + pd.PWORK_BLOCK1 + i: b
                                for i, b in enumerate(struct.pack("<I", block & M32))})
                    if block != -1:
                        at = 0x100000 + block + pd.MY_WORLD_POS
                        mem.update({at + i: b for i, b in enumerate(struct.pack("<H", position))})
                kind, target, reg = cluberas.emulate(
                    code, pd.OFFER_BAND, {pd.S1: counted, pd.V0: 8, pd.SP: 0x1F00000, pd.RA: 0x168F20},
                    mem, {}, limit=200)
                runs += 1
                want = band(position, ranked) if p_root is not None and block != -1 else None
                s1 = counted if want is None else want
                v1 = 1 if s1 < 9 else 0
                if (kind, target) != ("jr", 0x168F20) or reg[pd.S1] != s1 or reg[pd.V1] != v1 \
                        or reg[pd.V0] != 8 or reg[pd.SP] != 0x1F00000:
                    bad += 1
                    if bad <= 5:
                        print("band: ranked %d position %s counted %d: $s1 %d $v1 %d (%s %#x), want %d %d"
                              % (ranked, position, counted, reg[pd.S1], reg[pd.V1], kind, target, s1, v1))
    return runs, bad


def _selftest_shuffle(pd, cluberas):
    runs = bad = 0
    seed = pd.OFFER_SEED
    for back in (pd.OFFER_SHUFFLE_HOOK + 8 - pd.OFFER_BROADCAST_RET, 0x166A30 - 0x16A564):
        code = pd.offer_shuffle_words(back=back)
        for size in (1, 2, 3, 8):            # not 4 bytes: back to the retail shuffle
            ra = 0x1000000 + 0x16C4E4
            kind, target, reg = cluberas.emulate(
                code, pd.OFFER_SHUFFLE, {pd.A0: 0x1F10000, pd.A1: size, pd.A2: 30, pd.SP: 0x1F00000,
                                         pd.RA: ra}, {}, {}, limit=50)
            runs += 1
            if (kind, target) != ("jr", (ra + back) & M32) or reg[pd.SP] != 0x1F00000 - 0xA0:
                bad += 1
                print("shuffle: size %d: %s %#x, $sp %#x" % (size, kind, target, reg[pd.SP]))
    code = pd.offer_shuffle_words()
    for count in list(range(0, 41)) + [100, 199, 255]:
        for trial in range(3):
            rng = random.Random(count * 7 + trial)
            items = [rng.getrandbits(32) for _ in range(count)]
            base = 0x1F10001 + trial                 # any alignment: the swap goes a byte at a time
            mem = {base + 4 * i + k: b for i, v in enumerate(items) for k, b in enumerate(struct.pack("<I", v))}
            calls = []
            sub = random.Random(1000 + count * 3 + trial)
            kind, target, reg = cluberas.emulate(
                code, pd.OFFER_SHUFFLE,
                {pd.A0: base, pd.A1: 4, pd.A2: count, pd.SP: 0x1F00000, pd.RA: 0x16A414,
                 pd.S0: 0x5A5A5A5A, pd.S2: 0x3C3C3C3C},
                mem, {pd.OFFER_RAND: _rand_mock(seed, sub, calls)}, limit=100 + 60 * count)
            replay = random.Random(1000 + count * 3 + trial)     # the mock's stream again, for the model

            def model_rand(n):
                r = replay.getrandbits(16)
                for _ in range(len(JUNK)):
                    replay.getrandbits(32)
                return 0 if n < 2 else (r * n) >> 16
            want = shuffle(items, model_rand)
            got = [struct.unpack("<I", bytes(mem.get(base + 4 * i + k, 0) for k in range(4)))[0]
                   for i in range(count)]
            runs += 1
            if (kind, target) != ("jr", 0x16A414) or got != want or reg[pd.SP] != 0x1F00000 \
                    or reg[pd.S0] != 0x5A5A5A5A or reg[pd.S2] != 0x3C3C3C3C \
                    or calls != list(range(count, 1, -1)):
                bad += 1
                if bad <= 5:
                    print("shuffle: count %d trial %d: %s %#x, %d calls, list %s" % (
                        count, trial, kind, target, len(calls), "as shuffle()" if got == want else "differs"))
    return runs, bad


def cmd_selftest():
    """Run both routines on cluberas.emulate: the band for positions around both ends of the
    ranking (441 and 459 clubs), unranked, with no pwork or block 1, and every counted band
    0-9; the shuffle for 0-40, 100, 199 and 255 entries at any alignment against shuffle(), and
    its way back to the retail shuffle for other element sizes."""
    import cluberas
    import patch_disc as pd
    r1, b1 = _selftest_band(pd, cluberas)
    r2, b2 = _selftest_shuffle(pd, cluberas)
    bad = b1 + b2
    print("selftest: %d band runs, %d shuffle runs%s" % (r1, r2, "  !! %d wrong" % bad if bad else ""))
    return 1 if bad else 0


def main(argv):
    cmds = {"info": (cmd_info, 1, 2), "bands": (cmd_bands, 0, 1), "selftest": (cmd_selftest, 0, 0)}
    if len(argv) < 2 or argv[1] not in cmds or not cmds[argv[1]][1] <= len(argv) - 2 <= cmds[argv[1]][2]:
        print(__doc__)
        return 1
    return cmds[argv[1]][0](*argv[2:])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
