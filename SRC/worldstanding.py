# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""World standing: the checks behind `patch_disc.py --mod world-standing`
and `--mod transfer-stars` (LMASTER max, the balance group),
for Let's Make a Soccer Team! (PS2). Nexxus's choices, 2026-12-11
(DOC/LMASTER_MOD.md#world-standing).

Every check that reads your club status (pwkTeam_Status, 0x26e2f0,
0-65,535; the list is in DOC/ECONOMY.md#who-reads-your-club-status):

  PR events     0x20df20: status over 49,999 adds the event's bonus byte 7
  scouts        a candidate who needs more status than yours is left out:
                players 0x260cf4, managers 0x26184c, coaches 0x261f7c, youth
                0x263108 and 0x263490, the automatic manager list 0x2636d0
                and 0x263918
  complaints    supporter complaint kinds 2, 3 and 5 (0x2586f8, 0x2587d0,
                0x258a60)
  club rank     pwkTeam_GetMyClubRank (0x259b68), status / 2,047: salaries
                asked, renewals, the crowd, contract years, the visiting
                trainers, the release rate
  tickets       pwkUnkei_GetClubStatus (0x271bc0), pwkUnkei_GetExpectSeat
                (0x272838): season tickets and the rental office
  Transfer List 0x25c168: your club rank (min(status >> 11, 31)) halved picks
                the band of player ranks shown (jump table 0x553170)
  SIMPRG.REL    0x1671a0: a player whose +0x1cc is above your status
                refuses your scouts' approach (DOC/EVS_PROCEDURES.md);
                0x1617b8 and 0x161800, the growth sponsors' tests; 0x161c28,
                the sponsor conditions' status

world-standing makes them read the lower of your status and a status
worked out from your club's world ranking position (PlTeamData +0x41fc,
1 = best, 0 before the first ranking) once it has one (Nexxus's choice,
2026-12-19):

  status = 65,535 - (position - 1) * 65,536 / ranked   (ranked: 441, 459 with the third tier)

and your real status before the first ranking. transfer-stars makes the
Transfer List bands' tops steeper, 3, 5, 7, 9, 11, 13 and 15 (retail 5
to 11), so only the biggest clubs see free agents and out-of-plan players
of ranks 12-15, and the smallest see fewer good ones; the bottoms stay.

Usage:
    python worldstanding.py info      <ISO dir> [retail ISO dir]   # every hook: retail, patched or !!
    python worldstanding.py positions [ranked]     # the position each status check needs (441 by default)
    python worldstanding.py selftest               # run the switch's machine code against rank_status()

<ISO dir> is ISO/ (or ISO_JP/: the addresses are found through gamever.py).
To read a built disc, extract it (extract_disc.py extract <disc> <dir>) and
give the retail folder of the same release as [retail ISO dir]: the hooks'
addresses are found in the retail files, since the switches change the
bytes gamever.py compares, and the words are read from the built ones.
"""
import os
import struct
import sys

REQ_STATUS = (0, 200, 1000, 3000, 5000, 7500, 10000, 15000, 20000, 25000, 30000, 35000,
              40000, 45000, 50000, 55000)      # the required-status table (0x55b970)
PR_BONUS = 49999                               # 0x20df20: status over this gets the bonus
BAND_CASE = (0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6)     # the band's case by status >> 12 (0x553170)
M32 = 0xFFFFFFFF
JUNK = (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 24, 25)     # $v1, $a0-$a3, $t0-$t9


def rank_status(position, ranked):
    """The status world-standing gives a world ranking position, or None (your real status)
    when the club isn't ranked 1..ranked."""
    if not 1 <= position <= ranked:
        return None
    return 0xFFFF - (position - 1) * 0x10000 // ranked


def last_position(status, ranked):
    """The last position whose status is at least `status` (0: none)."""
    return max([p for p in range(1, ranked + 1) if rank_status(p, ranked) >= status] or [0])


# --- commands ----------------------------------------------------------------------------------

def cmd_info(iso, retail=None):
    import gamever
    import patch_disc as pd
    import sles_disasm
    from sponsoroffers import _retail_file
    exe = gamever.exe_path(iso)
    elf = sles_disasm.Elf(exe)
    rel = os.path.join(iso, "DLL", "SIMPRG.REL")
    rdata = open(rel, "rb").read()
    bad = 0

    pal = os.path.basename(exe).upper() == "SLES_541.51"
    try:
        ref_exe = _retail_file(iso, retail, os.path.basename(exe))
        ref_rel = _retail_file(iso, retail, os.path.join("DLL", "SIMPRG.REL"))
        band_at = pd.TRANSFER_BAND if pal else gamever.at(ref_exe, pd.TRANSFER_BAND)
        refuse = pd.REFUSE_HOOK if pal else gamever.at(ref_rel, pd.REFUSE_HOOK, 0x10)
        if not pal:                     # every other address the check reads, so a miss is a !!
            for addr in set(pd.STATUS_CALLS + (pd.PWK_STATUS, pd.MY_TEAM_DATA)) - set(pd.PAL_ONLY_CALLS):
                gamever.at(ref_exe, addr, 0x10)       # as gamever.py checks them
        hooks = [(a if pal else gamever.at(ref_rel, a, 0x10)) for a in pd.STATUS_HOOKS]
    except ValueError as e:
        print("  !! can't place the hooks: %s; for a built disc, give the retail ISO dir too" % e)
        return 1

    def at(addr):
        """The build's address; the band's words by their place in its function, which the
        switches change (gamever compares the bytes around an address)."""
        if pal:
            return addr
        if pd.TRANSFER_BAND <= addr < pd.TRANSFER_BAND + 0x100:
            return band_at + addr - pd.TRANSFER_BAND
        return gamever.at(ref_exe, addr, 0x10)

    def exe_word(addr):
        return struct.unpack_from("<I", elf.data, elf.v2f(at(addr)))[0]

    def show(where, held, states):
        nonlocal bad
        state = states.get(held)
        bad += state is None
        print("  %-34s %s" % (where, state or "%08x  !! neither retail nor patched" % held))
        return state

    print("world-standing:")
    seen = set()
    for addr in pd.STATUS_CALLS:
        if not pal and addr in pd.PAL_ONLY_CALLS:
            print("  %-34s not on this build (reads a stored value, not your status)" % ("0x%x" % addr))
            continue
        seen.add(show("0x%x (exe 0x%x)" % (addr, at(addr)), exe_word(addr),
                      {pd.jal(at(pd.PWK_STATUS)): "retail: jal pwkTeam_Status",
                       pd.jal(pd.RANK_STATUS): "world-standing"}))
    band = pd.TRANSFER_BAND
    held = tuple(exe_word(band + k) for k in (0, 8, 0xC))
    seen.add(show("Transfer List band 0x%x" % band, held,
                  {(pd.jal(at(pd.MY_TEAM_DATA)), pd.lbu(pd.V1, 0x41F8, pd.V0), pd.srl(pd.V1, pd.V1, 1)): "retail",
                   (pd.jal(pd.RANK_STATUS), pd.srl(pd.V1, pd.V0, 12), pd.NOP): "world-standing"}))
    held = struct.unpack_from("<2I", rdata, refuse)
    seen.add(show("SIMPRG.REL 0x%x" % refuse, held,
                  {pd.REFUSE_OLD: "retail", (pd.jal(pd.RANK_REFUSE), pd.NOP): "world-standing"}))
    for hook in hooks[:-1]:
        held = struct.unpack_from("<4I", rdata, hook)
        seen.add(show("SIMPRG.REL 0x%x (growth test)" % hook, held,
                      {pd.GROW_OLD: "retail", pd.grow_hook_words(): "world-standing"}))
    held = struct.unpack_from("<I", rdata, hooks[-1])[0]
    seen.add(show("SIMPRG.REL 0x%x (conditions)" % hooks[-1], held,
                  {pd.COND_OLD: "retail", pd.jal(pd.STATUS_PUT): "world-standing"}))
    if len({t.split(":")[0] for t in seen - {None}}) > 1:
        bad += 1
        print("  !! some hooks are retail and some patched")
    print("transfer-stars:")
    tops = set()
    for addr, r, top, new in pd.TRANSFER_TOPS:
        if new == top:
            continue
        tops.add(show("band top 0x%x (exe 0x%x)" % (addr, at(addr)), exe_word(addr),
                      {pd.addiu(r, pd.ZERO, top): "retail: %d" % top,
                       pd.addiu(r, pd.ZERO, new): "transfer-stars: %d" % new}))
    kinds = {t.split(":")[0] for t in tops - {None}}
    if len(kinds) > 1:
        bad += 1
        print("  !! some tops are retail and some patched")
    return 1 if bad else 0


def cmd_positions(ranked="441"):
    ranked = int(ranked)
    print("With world-standing, your status is at most 65,535 - (position - 1) * 65,536 / %d once you are ranked."
          % ranked)
    print("PR events' bonus (status over %d): positions 1-%d" % (PR_BONUS, last_position(PR_BONUS + 1, ranked)))
    print("Required status (the scouts' finds, and who will talk to you): the positions that reach it")
    for need in REQ_STATUS:
        print("  %6d  positions 1-%d" % (need, last_position(need, ranked)))
    import patch_disc as pd
    bottoms = (0, 0, 1, 1, 2, 2, 3)
    print("Transfer List band (player ranks shown): retail, and with transfer-stars")
    start = 1
    for p in range(1, ranked + 2):
        case = BAND_CASE[rank_status(start, ranked) >> 12]
        if p > ranked or BAND_CASE[rank_status(p, ranked) >> 12] != case:
            _, _, top, new = pd.TRANSFER_TOPS[case]
            print("  positions %3d-%-3d  %d-%-2d  %d-%d" % (start, p - 1, bottoms[case], top, bottoms[case], new))
            start = p
    return 0


def _code(pd, ranked, build=None):
    """WORLD_POS to the end of RANK_STATUS as one run of words (zeros between), and its base."""
    runs = [(pd.WORLD_POS, pd.world_pos_words(ranked=ranked)),
            (pd.RANK_REFUSE, pd.rank_refuse_words()),
            (pd.RANK_MIN, pd.rank_min_words()),
            (pd.STATUS_PUT, pd.status_put_words()),
            (pd.RANK_STATUS, pd.rank_status_words(build, ranked))]
    base = runs[0][0]
    end = max(a + 4 * len(w) for a, w in runs)
    out = [0] * ((end - base) // 4)
    for a, w in runs:
        k = (a - base) // 4
        if any(out[k:k + len(w)]):
            raise RuntimeError("the routines overlap at %#x" % a)
        out[k:k + len(w)] = w
    return base, out


def _mem(pd, p_root, block, position):
    import sponsortiers
    hi, lo = sponsortiers.PWORK_PAL
    root = (hi << 16) + (lo - 0x10000 if lo & 0x8000 else lo)
    mem = {}
    if p_root is not None:
        mem.update({root + i: b for i, b in enumerate(struct.pack("<I", p_root))})
        mem.update({p_root + 0x1C + i: b for i, b in enumerate(struct.pack("<I", 0x100000))})
        mem.update({p_root + pd.PWORK_BLOCK1 + i: b for i, b in enumerate(struct.pack("<I", block & M32))})
        if block != -1:
            at = 0x100000 + block + pd.MY_WORLD_POS
            mem.update({at + i: b for i, b in enumerate(struct.pack("<H", position))})
    return mem


def cmd_selftest():
    """Run RANK_STATUS (with WORLD_POS) for every position of a 441- and a 459-club ranking,
    unranked and with no pwork or block 1, against the lower of the real status and
    rank_status(); RANK_MIN on a given status the same way; STATUS_PUT's store; and
    RANK_REFUSE for each required status, ranked and not."""
    import random
    import cluberas
    import patch_disc as pd
    rng = random.Random(11)
    runs = bad = 0
    ret, sp = 0x260CFC, 0x1F00000
    keep = {16: 0x11111111, 17: 0x22222222, 18: 0x33333333, 19: 0x44444444}  # $s0-$s3

    def status_stub(real):
        def call(reg):
            for k in JUNK:
                reg[k] = rng.getrandbits(32)
            reg[pd.V0] = real
        return call

    for ranked in (441, 459):
        base, code = _code(pd, ranked)
        cases = [(None, 0, 0), (0x1F80000, -1, 5)] + [(0x1F80000, 0x10000, p) for p in range(0, ranked + 3)]
        for p_root, block, position in cases:
            real = rng.randrange(0x10000)
            gate = rank_status(position, ranked) if p_root is not None and block != -1 else None
            want = real if gate is None else min(real, gate)
            # RANK_STATUS, as a call of pwkTeam_Status
            regs = dict(keep); regs.update({pd.SP: sp, pd.RA: ret})
            kind, target, reg = cluberas.emulate(code, base, regs, _mem(pd, p_root, block, position),
                                                 {pd.PWK_STATUS: status_stub(real)}, limit=200,
                                                 start=pd.RANK_STATUS)
            runs += 1
            if (kind, target) != ("jr", ret) or reg[pd.V0] != want or reg[pd.SP] != sp \
                    or any(reg[k] != v for k, v in keep.items()):
                bad += 1
                if bad <= 5:
                    print("status: ranked %d position %s: %s %#x $v0 %d, want %d"
                          % (ranked, position, kind, target, reg[pd.V0], want))
            # RANK_MIN, in a growth sponsor's test: $v0 the status, $s0 the argument kept
            regs = dict(keep); regs.update({pd.SP: sp, pd.RA: 0x1617E8, pd.V0: real})
            kind, target, reg = cluberas.emulate(code, base, regs, _mem(pd, p_root, block, position),
                                                 limit=200, start=pd.RANK_MIN)
            runs += 1
            if (kind, target) != ("jr", 0x1617E8) or reg[pd.V0] != want or reg[pd.SP] != sp \
                    or any(reg[k] != v for k, v in keep.items()):
                bad += 1
                if bad <= 5:
                    print("min: ranked %d position %s: %s %#x $v0 %d, want %d"
                          % (ranked, position, kind, target, reg[pd.V0], want))
            # STATUS_PUT, from SIMPRG.REL 0x161c3c: the store 0xac6294a0 (sw $v0, -0x6b60($v1))
            # before $ra, the condition word at $v1 - 0x6b60, the function's $ra saved at $sp
            ret_at, hi, caller = 0x1C61C44, 0x1D50000, 0x169DD8
            mem = _mem(pd, p_root, block, position)
            mem.update({ret_at - 4 + i: b for i, b in enumerate(struct.pack("<I", 0xAC6294A0))})
            mem.update({hi - 0x6B60 + i: b for i, b in enumerate(struct.pack("<I", real))})
            regs = dict(keep); regs.update({pd.SP: sp, pd.RA: ret_at, pd.V0: real, pd.V1: hi})
            kind, target, reg = cluberas.emulate(
                code, base, regs, mem, limit=200, start=pd.STATUS_PUT,
                stack={sp + i: b for i, b in enumerate(struct.pack("<Q", caller))})
            runs += 1
            stored = struct.unpack("<I", bytes(mem.get(hi - 0x6B60 + i, 0) for i in range(4)))[0]
            if (kind, target) != ("jr", caller) or stored != want or reg[pd.SP] != sp + 0x10 \
                    or reg[pd.V1] != hi or any(reg[k] != v for k, v in keep.items()):
                bad += 1
                if bad <= 5:
                    print("put: ranked %d position %s: %s %#x stored %d, want %d"
                          % (ranked, position, kind, target, stored, want))
            # RANK_REFUSE, in SIMPRG.REL's compare: $s1 the candidate
            if position % 7 and block != -1:
                continue
            for need in REQ_STATUS + (0xFFFF,):
                cand = 0x1E00000
                mem = _mem(pd, p_root, block, position)
                mem.update({cand + 0x1CC + i: b for i, b in enumerate(struct.pack("<H", need))})
                regs = dict(keep); regs.update({pd.SP: sp, pd.RA: 0x1671F4, pd.S1: cand})
                kind, target, reg = cluberas.emulate(code, base, regs, mem,
                                                     {pd.PWK_STATUS: status_stub(real)}, limit=200,
                                                     start=pd.RANK_REFUSE)
                runs += 1
                refuse = 1 if want < need else 0
                if (kind, target) != ("jr", 0x1671F4) or reg[pd.V0] != refuse or reg[pd.SP] != sp \
                        or reg[pd.S1] != cand:
                    bad += 1
                    if bad <= 5:
                        print("refuse: ranked %d position %s need %d: %s %#x $v0 %d, want %d"
                              % (ranked, position, need, kind, target, reg[pd.V0], refuse))
    print("selftest: %d runs%s" % (runs, "  !! %d wrong" % bad if bad else ""))
    return 1 if bad else 0


def main(argv):
    cmds = {"info": (cmd_info, 1, 2), "positions": (cmd_positions, 0, 1), "selftest": (cmd_selftest, 0, 0)}
    if len(argv) < 2 or argv[1] not in cmds or not cmds[argv[1]][1] <= len(argv) - 2 <= cmds[argv[1]][2]:
        print(__doc__)
        return 1
    return cmds[argv[1]][0](*argv[2:])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
