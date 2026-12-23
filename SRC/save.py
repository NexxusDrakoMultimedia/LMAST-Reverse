# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Reader / writer for the memory-card saves of Let's Make a Soccer Team! (PS2).

A save is a folder BESLES-54151-Gnnn on the memory card. Its main file
(same name as the folder, 646,184 bytes) holds the game's parameter work
(Param::PlPworkTask, ten blocks), bit-packed and Blowfish encrypted:

  file    = Blowfish-ECB(key "sakatsukue", 8-byte blocks, words little-endian)
  plain   = 16-byte header, then the bit stream from +0x10 + header[0]
  header  = u32 data offset (0), u32 0, u32 layout CRC, u32 version (0x69)
  stream  = the ten Pwork blocks, each written field by field with
            PlBitsClass (MSB first) by generated code in SAVEPRG.REL

The layout CRC is CRC-16 (reflected 0x8408, init and xorout 0xFFFF) over
the ten block sizes as u32s. It checks that the save matches the build,
not the data: there is no checksum over the contents.

The per-block serializers are about 100 KB of generated MIPS code (one
_plBits_BitRead / _plBits_BitWrite call per field, loops for arrays). This
tool doesn't copy that layout: it runs the game's own read and write
functions from ISO/DLL/SAVEPRG.REL in a small R5900 interpreter, so a save
decodes into the ten blocks exactly as the game would load them, and
encodes back bit for bit. One run of the read functions records the field
list (604,078 fields: bits, signedness, where each is stored), which is
cached in .cache/ and replayed after that; `fields` checks the replay
against the interpreter on random data both ways.

Confirmed from the game code:
  SAVEPRG.REL 0x32158   Blowfish key schedule (P/S constants at 0x4bd78, 0x4bdc0)
  SAVEPRG.REL 0x32358   decrypt(buf, size, key, keylen); 0x32478 encrypt
  SAVEPRG.REL 0x331f8   load: decrypt with the key at 0x536a8, length 10
  SAVEPRG.REL 0x33204   version 0x69 loaded for the compare at 0x3322c (0x68 goes to the
                        older reader 0xe618)
  SAVEPRG.REL 0x32ce0   layout CRC over getSize(0..9); CRC-16 at 0x31470, table 0x53408
  SAVEPRG.REL 0x32d50   per-block loop: read 0x2b9b0 (table 0x4bd28), write 0x2ba08 (table 0x4bd50)
  0x21d908              PlPworkTask::getSize(i) = table 0x533ac8[i] - 8
  0x20f638, 0x20f6b0    plCombi_Get/Set: pair combinations, 25 x 25 u16 at
                        PlTeamData +0x4354 (value above the diagonal, cap below)
  0x2e6fb0              calculateCombinationLevel: levels 1-5 at 0x55b850

See DOC/SAVE_FORMAT.md.

Usage:
    python save.py info      <save> ...                   # header, CRC, stream length
    python save.py show      <save>                       # date, money, squad
    python save.py player    <save> <slot>                # one player in full (youth: y<slot>)
    python save.py staff     <save>                       # manager, youth manager, coaches, scouts
    python save.py finances  <save>                       # season plan, accounts by income/payment type
    python save.py candidates <save>                      # scouted players and youth, staff candidates
    python save.py editplayer <save>                      # the edit player from Virtua Pro Football
    python save.py set       <save> <out> money=N         # edit into a new main file
    python save.py set       <save> <out> status=30000 status_rank=4  # your club's standing
    python save.py set       <save> <out> plan:ticket_price=120 plan:season_tickets=5000
                                   (plan: ad_budget 0-30000000, ticket_price 60-300,
                                    season_ticket_rate 50-150, season_tickets up to 80%
                                    of capacity; stored unit, pounds x 6, euros x 4)
    python save.py set       <save> <out> 3:all=99 3:15=80  #  slot:ability=level (0-99)
    python save.py set       <save> <out> 3:fatigue=0 3:condition=65535  #  slot:field=value
                                   (fields: age, fatigue, condition, motivation, power, form,
                                    injury_value, captain_exp, keyman_exp, policy_counter,
                                    policy_organisation, salary, contract_years)
    python save.py set       <save> <out> manager:dissat.4=0 coach1:abil.3=90 scout0:abil.all=80
                                   (staff: manager, ymanager, coach0-3, scout0-2; fields
                                    dissat.0-4 and pop_supporters/pop_players 0-65535 for
                                    managers and coaches, abil.<n>|all 38-99 for all)
    python save.py spec      [<save>]                     # what `set` accepts; with a save, checked
    python save.py combi     <save> [slot ...]            # pair combinations (tactics screen hearts)
    python save.py clubs     <save> [team ...]            # other clubs: friendship, ranks, players
    python save.py set       <save> <out> club:7:friendship=100 club:7:rank=31  # 0-100, 0-31
    python save.py set       <save> <out> combi:3:7=60000 combi:5:all=60000  # 0-65535
    python save.py set       <save> <out> cand:coaches:0:turns=8  # a candidate's turns left, 1-8
    python save.py set       <save> <out> edit:name=V.Drake edit:height=190 edit:ability.all=80
                                   (the imported edit player's PlPbase fields; `spec` lists them)
    python save.py decode    <save> <out.bin>             # the ten blocks, concatenated
    python save.py encode    <in.bin> <save> <out>        # re-encode edited blocks (<save> is the template)
    python save.py roundtrip <save> ...                   # decode + encode, compare
    python save.py convert   <save> <out> <ISO dir>       # re-encode for another layout (--mod third-tier)
    python save.py blocks                                 # block sizes and offsets in .bin
    python save.py fields    [rounds]                     # re-record and check the field list
    python save.py rename    <save folder> <parent> [F|M|R|V|G|C]  # copy a save between -G/-C and a modded disc's -F/-M/-R/-V
    python save.py copy      <save folder> [slot]          # copy a save to the card's next free slot (0-100)

<save> is a BESLES-54151-Gnnn folder (a modded disc's saves are -Fnnn or
-Mnnn) or the main file inside it; on a PCSX2 folder memory card these
are plain files. Each run decodes the whole save from the cached field
list, which takes about a second (the first run records the list, about
10 seconds). Every command except rename and copy needs
ISO/DLL/SAVEPRG.REL and ISO/SLES_541.51.

Every command takes --iso <folder> (default ISO) for the build whose
saves it reads, and --dat <folder> for names (default DAT, or DAT_JP
with ISO_JP); rename and copy accept them but ignore them. With --iso
ISO_JP it reads and writes the Japanese release's saves
(BISLPM-66316-Gnnn): the same blocks, except that block 1 is 16 bytes
shorter and a player's wristband and gloves are kept in 2 bits; names
are cp932 and come from PBDATA_JP.PAC and the Japanese messages. `set`
refuses a value the build's save can't hold. See
DOC/SAVE_FORMAT.md#the-japanese-release.

A modded disc patched with patch_disc.py --mod-saves keeps its career
saves in BESLES-54151-Fnnn (LMASTER full), -Mnnn (LMASTER max) or -Rnnn
(a randomized disc, randomize.py) and its VS data in BESLES-54151-Vnnn instead of -G and -C, so the original game
never loads them (discs built before 2026-10-27 used -M and -D). `rename`
copies a save from one name to another, to carry a career into a mod
that keeps the save layout (or back): a modded save goes back to -G or
-C unless a letter is given, retail VS data goes to -V, and a retail
career needs F or M.

A career saved on LMASTER full or max has the bigger save of --mod
third-tier (layout CRC 0x6ca1 on PAL, 0xd85e on the Japanese release).
Every command that reads a save picks its layout from the save's header:
for the bigger one it applies third-tier's save words (patch_disc.save_code:
the code segment, the block sizes, block 2's loops and block 5's wrappers)
to copies of the retail files in --iso, once, in .cache/save_code/.
`clubs` lists the bigger save's clubs 442-459 too. `convert` into it
takes a save made on turn 95, the season's last, and seeds what a new
career on such a disc starts with: the records of clubs 442-459 and the
tiers' past records, your nation's two extra second-division clubs sent
down (DOC/SAVE_FORMAT.md#converting-a-career-to-the-third-tier).

`set` (and the save editor, through Save.encode) checks the new file
before writing it: decoded again it must give back every byte of the
blocks, its header and size must be the opened save's (so it loads on the
same disc), and no field `spec` lists may have left its range unless the
opened save already held that value (the game itself writes some: a youth
player's salary 0, a Japanese save's season-ticket rate 0).
"""
import array
import hashlib
import os
import random
import struct
import sys

from sles_disasm import Elf
import snr2

SAVEPRG = "ISO/DLL/SAVEPRG.REL"
SLES = "ISO/SLES_541.51"

# SAVEPRG.REL
BF_P, BF_S = 0x4bd78, 0x4bdc0
KEY_OFF, KEY_LEN = 0x536a8, 10
CRC_TABLE = 0x53408
READ_BLOCK, WRITE_BLOCK = 0x2b9b0, 0x2ba08
# SLES_541.51
PWORK_SIZES = 0x533ac8

NBLOCKS = 10
HEADER = 0x10
VERSION = 0x69                  # PAL; Game.version holds the build's
# The load (0x331f8) compares the header's version with the immediate of
# the addiu at this address (0x69 in PAL, 0x68 in the Japanese release).
VERSION_AT = 0x33204
FILE_SIZE = 646184              # PAL; Game.file_size() is the build's

M32, M64 = 0xFFFFFFFF, (1 << 64) - 1


# --- Blowfish ----------------------------------------------------------------

class Blowfish:
    """Standard Blowfish; the game loads each 8-byte block as two native
    (little-endian) words, left then right."""

    def __init__(self, rel, key, p=BF_P, s=BF_S):
        self.P = list(struct.unpack_from("<18I", rel, p))
        S = struct.unpack_from("<1024I", rel, s)
        self.S = [list(S[i * 256:(i + 1) * 256]) for i in range(4)]
        j = 0
        for i in range(18):
            w = 0
            for _ in range(4):
                w = (w << 8) | key[j % len(key)]
                j += 1
            self.P[i] ^= w
        l = r = 0
        for i in range(0, 18, 2):
            l, r = self._enc(l, r)
            self.P[i], self.P[i + 1] = l, r
        for s in self.S:
            for i in range(0, 256, 2):
                l, r = self._enc(l, r)
                s[i], s[i + 1] = l, r

    def _f(self, x):
        s0, s1, s2, s3 = self.S
        return (((s0[x >> 24] + s1[(x >> 16) & 255]) & M32) ^ s2[(x >> 8) & 255]) + s3[x & 255] & M32

    def _enc(self, l, r):
        P = self.P
        for i in range(16):
            l ^= P[i]
            r ^= self._f(l)
            l, r = r, l
        return r ^ P[17], l ^ P[16]

    def _dec(self, l, r):
        P = self.P
        for i in range(17, 1, -1):
            l ^= P[i]
            r ^= self._f(l)
            l, r = r, l
        return r ^ P[0], l ^ P[1]

    def _run(self, data, fn):
        if len(data) % 8:
            raise ValueError("length %d is not a multiple of 8" % len(data))
        out = bytearray(len(data))
        for o in range(0, len(data), 8):
            struct.pack_into("<II", out, o, *fn(*struct.unpack_from("<II", data, o)))
        return bytes(out)

    def decrypt(self, data):
        return self._run(data, self._dec)

    def encrypt(self, data):
        return self._run(data, self._enc)


# --- bit streams (PlBitsClass, MSB first) ------------------------------------

class BitReader:
    def __init__(self, buf, pos=0):
        self.buf, self.pos = buf, pos

    def read(self, n):
        if self.pos + n > len(self.buf) * 8:
            raise ValueError("bit stream ends at bit %d, %d more wanted" % (self.pos, n))
        v = 0
        for _ in range(n):
            v = (v << 1) | ((self.buf[self.pos >> 3] >> (7 - (self.pos & 7))) & 1)
            self.pos += 1
        return v


class BitWriter:
    def __init__(self):
        self.out, self.acc, self.n = bytearray(), 0, 0
        self.bits = 0

    def write(self, value, n):
        for i in range(n - 1, -1, -1):
            self.acc = (self.acc << 1) | ((value >> i) & 1)
            self.n += 1
            if self.n == 8:
                self.out.append(self.acc)
                self.acc = self.n = 0
        self.bits += n

    def data(self):
        if self.n:
            return bytes(self.out) + bytes([self.acc << (8 - self.n)])
        return bytes(self.out)


# --- R5900 interpreter -------------------------------------------------------

def s32(v):
    """Sign-extend the low 32 bits into a 64-bit register value."""
    v &= M32
    return v | 0xFFFFFFFF00000000 if v & 0x80000000 else v


def i64(v):
    return v - (1 << 64) if v >> 63 else v


def i32(v):
    v &= M32
    return v - (1 << 32) if v & 0x80000000 else v


class Cpu:
    """Just enough of the EE to run the save serializers: integer ops, loads
    and stores, branches with delay slots, R5900 three-operand mult/madd,
    and lq/sq for the register saves. Import calls go to Python hooks."""

    MEM_SIZE = 0x400000
    RETURN = 0x3FFFFF0      # a return address outside memory ends run()
    IMPORT = 0x3000000      # jal to an import jumps here + 4 * import index

    # The bit-stream functions by their PAL address, for code that calls
    # them directly rather than through an import (patch_disc.py's code
    # segment, --mod third-tier). Game passes the build's own addresses
    # (the Japanese executable's code segment calls its own functions).
    DIRECT = {0x20C200: "_plBits_BitRead__5ParamPQ25Param11PlBitsClassii",
              0x20C1C0: "_plBits_BitWrite__5ParamPQ25Param11PlBitsClasslii"}

    def __init__(self, rel_path, segments=(), direct=None):
        self.direct = direct or self.DIRECT
        self.rel = snr2.Snr2(rel_path)
        img = self.rel.data
        self.mem = bytearray(self.MEM_SIZE)
        self.mem[:len(img)] = img
        # Extra loadable segments of the executable that fit below the
        # blocks (the code segment, at 0xe0000 since 2026-11-19, 0xf8000 before), where the overlay calls them.
        for vaddr, data in segments:
            if len(img) <= vaddr and vaddr + len(data) <= Game.block_base():
                self.mem[vaddr:vaddr + len(data)] = data
        self.r = [0] * 32
        self.rq = [0] * 32          # upper 64 bits, only moved by lq/sq
        self.lo = self.hi = 0
        self.hooks = {}
        self.imports = {}           # jal site -> import name
        for off, t, sym, _ in self.rel.ext:
            if t == 4:              # R_MIPS_26
                self.imports[off] = self.rel.syms[sym][0]
        self.names = sorted(set(self.imports.values()) | set(self.direct.values()))
        self.code = {}
        self.steps = 0
        self.on_store = None        # f(addr, width) after every store

    # memory
    def ld(self, a, n):
        return int.from_bytes(self.mem[a:a + n], "little")

    def st(self, a, v, n):
        self.mem[a:a + n] = (v & ((1 << (8 * n)) - 1)).to_bytes(n, "little")
        if self.on_store:
            self.on_store(a, n)

    def call(self, pc, *args, sp=0x3F0000):
        r = self.r
        for i, a in enumerate(args):
            r[4 + i] = a & M64
        r[29], r[31] = sp, self.RETURN
        self.run(pc)
        return r[2]

    def run(self, pc):
        r, mem = self.r, self.mem
        npc = pc + 4
        while pc != self.RETURN:
            if pc >= self.IMPORT:
                name = self.names[(pc - self.IMPORT) >> 2]
                hook = self.hooks.get(name)
                if hook is None:
                    raise ValueError("call to %s, which has no hook" % name)
                r[2] = hook(r[4], r[5], r[6], r[7]) & M64
                pc, npc = r[31], r[31] + 4
                continue
            self.steps += 1
            w = int.from_bytes(mem[pc:pc + 4], "little")
            op = w >> 26
            rs, rt = (w >> 21) & 31, (w >> 16) & 31
            imm = w & 0xFFFF
            simm = imm - 0x10000 if imm & 0x8000 else imm
            target = None       # taken branch or jump
            skip = False        # likely branch not taken: annul the delay slot
            if op == 0:
                rd, sa, fn = (w >> 11) & 31, (w >> 6) & 31, w & 63
                a, b = r[rs], r[rt]
                if fn == 0x00: v = s32(b << sa)
                elif fn == 0x02: v = s32((b & M32) >> sa)
                elif fn == 0x03: v = s32(i32(b) >> sa)
                elif fn == 0x04: v = s32(b << (a & 31))
                elif fn == 0x06: v = s32((b & M32) >> (a & 31))
                elif fn == 0x07: v = s32(i32(b) >> (a & 31))
                elif fn == 0x08: target, v, rd = a, None, 0
                elif fn == 0x09: target, v = a, pc + 8
                elif fn == 0x0A: v = a if b == 0 else r[rd]
                elif fn == 0x0B: v = a if b != 0 else r[rd]
                elif fn == 0x0F: v, rd = None, 0
                elif fn == 0x10: v = self.hi
                elif fn == 0x11: self.hi, v, rd = a, None, 0
                elif fn == 0x12: v = self.lo
                elif fn == 0x13: self.lo, v, rd = a, None, 0
                elif fn == 0x14: v = (b << (a & 63)) & M64
                elif fn == 0x16: v = b >> (a & 63)
                elif fn == 0x17: v = (i64(b) >> (a & 63)) & M64
                elif fn in (0x18, 0x19):
                    p = i32(a) * i32(b) if fn == 0x18 else (a & M32) * (b & M32)
                    self.lo, self.hi = s32(p), s32(p >> 32)
                    v = self.lo
                elif fn in (0x1A, 0x1B):
                    x, y = (i32(a), i32(b)) if fn == 0x1A else (a & M32, b & M32)
                    if y:
                        q = abs(x) // abs(y) * (1 if (x < 0) == (y < 0) else -1)
                        self.lo, self.hi = s32(q), s32(x - q * y)
                    v, rd = None, 0
                elif fn in (0x20, 0x21): v = s32(a + b)
                elif fn in (0x22, 0x23): v = s32(a - b)
                elif fn == 0x24: v = a & b
                elif fn == 0x25: v = a | b
                elif fn == 0x26: v = a ^ b
                elif fn == 0x27: v = ~(a | b) & M64
                elif fn == 0x2A: v = int(i64(a) < i64(b))
                elif fn == 0x2B: v = int(a < b)
                elif fn in (0x2C, 0x2D): v = (a + b) & M64
                elif fn in (0x2E, 0x2F): v = (a - b) & M64
                elif fn == 0x38: v = (b << sa) & M64
                elif fn == 0x3A: v = b >> sa
                elif fn == 0x3B: v = (i64(b) >> sa) & M64
                elif fn == 0x3C: v = (b << (sa + 32)) & M64
                elif fn == 0x3E: v = b >> (sa + 32)
                elif fn == 0x3F: v = (i64(b) >> (sa + 32)) & M64
                else:
                    raise ValueError("%#x: SPECIAL %#x not supported" % (pc, fn))
                if rd and v is not None:
                    r[rd] = v
            elif op == 1:
                a = i64(r[rs])
                cond = a < 0 if rt in (0, 2) else a >= 0
                if rt > 3:
                    raise ValueError("%#x: REGIMM %#x not supported" % (pc, rt))
                if cond:
                    target = npc + (simm << 2)
                elif rt in (2, 3):
                    skip = True
            elif op in (2, 3):
                if op == 3:
                    r[31] = pc + 8
                if op == 3 and pc in self.imports:
                    target = self.IMPORT + 4 * self.names.index(self.imports[pc])
                else:
                    target = (w & 0x3FFFFFF) << 2
                    if op == 3 and target in self.direct:
                        target = self.IMPORT + 4 * self.names.index(self.direct[target])
            elif op in (4, 5, 6, 7, 0x14, 0x15, 0x16, 0x17):
                a, b = r[rs], r[rt]
                k = op & 3
                cond = (a == b, a != b, i64(a) <= 0, i64(a) > 0)[k]
                if cond:
                    target = npc + (simm << 2)
                elif op >= 0x14:
                    skip = True
            elif op in (8, 9):
                if rt: r[rt] = s32(r[rs] + simm)
            elif op == 0x0A:
                if rt: r[rt] = int(i64(r[rs]) < simm)
            elif op == 0x0B:
                if rt: r[rt] = int(r[rs] < (simm & M64))
            elif op == 0x0C:
                if rt: r[rt] = r[rs] & imm
            elif op == 0x0D:
                if rt: r[rt] = r[rs] | imm
            elif op == 0x0E:
                if rt: r[rt] = r[rs] ^ imm
            elif op == 0x0F:
                if rt: r[rt] = s32(imm << 16)
            elif op in (0x18, 0x19):
                if rt: r[rt] = (r[rs] + simm) & M64
            elif op == 0x1C:
                fn, rd = w & 63, (w >> 11) & 31
                if fn not in (0, 1):
                    raise ValueError("%#x: MMI %#x not supported" % (pc, fn))
                a, b = r[rs], r[rt]
                p = i32(a) * i32(b) if fn == 0 else (a & M32) * (b & M32)
                acc = ((self.hi & M32) << 32 | (self.lo & M32)) + p
                self.lo, self.hi = s32(acc), s32(acc >> 32)
                if rd:
                    r[rd] = self.lo
            else:
                addr = (r[rs] + simm) & M32
                if op == 0x20: v = self.ld(addr, 1); v = v - 256 if v & 0x80 else v
                elif op == 0x21: v = self.ld(addr, 2); v = v - 0x10000 if v & 0x8000 else v
                elif op == 0x23: v = i32(self.ld(addr, 4))
                elif op == 0x24: v = self.ld(addr, 1)
                elif op == 0x25: v = self.ld(addr, 2)
                elif op == 0x27: v = self.ld(addr, 4)
                elif op == 0x37: v = self.ld(addr, 8)
                elif op == 0x1E:
                    addr &= ~15
                    v, self.rq[rt] = self.ld(addr, 8), self.ld(addr + 8, 8)
                elif op == 0x28: self.st(addr, r[rt], 1); v = None
                elif op == 0x29: self.st(addr, r[rt], 2); v = None
                elif op == 0x2B: self.st(addr, r[rt], 4); v = None
                elif op == 0x3F: self.st(addr, r[rt], 8); v = None
                elif op == 0x1F:
                    addr &= ~15
                    self.st(addr, r[rt], 8)
                    self.st(addr + 8, self.rq[rt] if rt else 0, 8)
                    v = None
                elif op == 0x2F: v = None      # cache
                else:
                    raise ValueError("%#x: opcode %#x not supported" % (pc, op))
                if v is not None and rt:
                    r[rt] = v & M64
            r[0] = 0
            if skip:
                pc, npc = npc + 4, npc + 8
            elif target is not None:
                pc, npc = npc, target
            else:
                pc, npc = npc, npc + 4


# --- save files --------------------------------------------------------------

def crc16(rel, data, table=CRC_TABLE):
    tab = struct.unpack_from("<256H", rel, table)
    c = 0xFFFF
    for b in data:
        c = (c >> 8) ^ tab[(b ^ c) & 0xFF]
    return c ^ 0xFFFF


def extra_segments(sles_path):
    """[(address, bytes)] of the executable's loadable segments after the
    first: none in the retail game, the LMASTER code segment on a disc
    patched with --mod third-tier (patch_disc.py)."""
    with open(sles_path, "rb") as f:
        data = f.read()
    phoff, = struct.unpack_from("<I", data, 0x1C)
    phnum, = struct.unpack_from("<H", data, 0x2C)
    out = []
    for k in range(1, phnum):
        typ, off, vaddr, _, filesz, _, _, _ = struct.unpack_from("<8I", data, phoff + 32 * k)
        if typ == 1:
            out.append((vaddr, data[off:off + filesz]))
    return out


def block_sizes(sles_path=SLES):
    import gamever
    elf = Elf(sles_path)
    raw = struct.unpack_from("<%dI" % NBLOCKS, elf.data, elf.v2f(gamever.at(sles_path, PWORK_SIZES)))
    return [v - 8 for v in raw]


CACHE_DIR = ".cache"            # git-ignored
FIELDS_MAGIC = b"LMSF"
BYTE_MASK = {1: 0xFF, 2: 0xFFFF, 4: M32, 8: M64}


class Fields:
    """The serializers' field list, in stream order: bits, signed, and the
    offset and width in the blocks it is stored to. Recorded once from a run
    of the read functions (Game.unpack_cpu) and cached in .cache/, keyed by
    SAVEPRG.REL and the block sizes. Replaying it reads or writes a save
    without the interpreter. `check` compares both ways against the
    interpreter on random data, which also shows that the list doesn't
    depend on what the save holds."""

    def __init__(self):
        self.n, self.signed = array.array("B"), array.array("B")
        self.off, self.width = array.array("I"), array.array("B")

    def add(self, n, signed):
        self.n.append(n)
        self.signed.append(signed)
        self.off.append(0)
        self.width.append(0)
        return len(self.n) - 1

    def place(self, i, off, width):
        self.off[i], self.width[i] = off, width

    def __len__(self):
        return len(self.n)

    @property
    def bits(self):
        return sum(self.n)

    # cache

    @staticmethod
    def path(game):
        return os.path.join(CACHE_DIR, "save_fields_%s.bin" % game.cache_key)

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(FIELDS_MAGIC + struct.pack("<I", len(self)))
            for a in (self.n, self.signed, self.width, self.off):
                f.write(a.tobytes())

    @classmethod
    def load(cls, path):
        with open(path, "rb") as f:
            d = f.read()
        if d[:4] != FIELDS_MAGIC:
            raise ValueError("%s: not a field list" % path)
        count = struct.unpack_from("<I", d, 4)[0]
        self, pos = cls(), 8
        for a in (self.n, self.signed, self.width, self.off):
            size = count * a.itemsize
            a.frombytes(d[pos:pos + size])
            pos += size
        return self

    @classmethod
    def trace(cls, game):
        """Run the read functions over random bits and record the fields."""
        self = cls()
        game.unpack_cpu(random_plain(game, random.Random(1)), trace=self)
        if any(w not in BYTE_MASK for w in self.width):
            raise ValueError("a field is stored with an unexpected width")
        return self

    @classmethod
    def load_or_trace(cls, game):
        path = cls.path(game)
        if os.path.exists(path):
            return cls.load(path)
        print("(recording the save field list once; about 10 seconds)", file=sys.stderr)
        self = cls.trace(game)
        self.save(path)
        return self

    # replay

    def read(self, buf, pos, total):
        """(blocks, bits used) from the stream in buf at bit pos."""
        out = bytearray(total)
        end = len(buf) * 8
        start = pos
        for n, sg, off, w in zip(self.n, self.signed, self.off, self.width):
            if n:
                if pos + n > end:
                    raise ValueError("bit stream ends at bit %d, %d more wanted" % (pos, n))
                b0, b1 = pos >> 3, (pos + n + 7) >> 3
                v = (int.from_bytes(buf[b0:b1], "big") >> ((b1 << 3) - pos - n)) & ((1 << n) - 1)
                pos += n
                if sg and v >> (n - 1):
                    v -= 1 << n
            else:
                v = 0
            out[off:off + w] = (v & BYTE_MASK[w]).to_bytes(w, "little")
        return bytes(out), pos - start

    def write(self, blocks):
        """(stream, bits) for the blocks."""
        out = bytearray()
        acc = nb = total = 0
        for n, sg, off, w in zip(self.n, self.signed, self.off, self.width):
            if not n:
                continue
            v = int.from_bytes(blocks[off:off + w], "little")
            if sg and n > 8 * w and v >> (8 * w - 1):
                v -= 1 << (8 * w)
            acc = (acc << n) | (v & ((1 << n) - 1))
            nb += n
            total += n
            if nb >= 64:
                keep = nb & 7
                out += (acc >> keep).to_bytes((nb - keep) >> 3, "big")
                acc &= (1 << keep) - 1
                nb = keep
        if nb:
            pad = -nb & 7
            out += (acc << pad).to_bytes((nb + pad) >> 3, "big")
        return bytes(out), total

    def check(self, game, rounds=1):
        """Replay against the interpreter on random streams and blocks."""
        rng = random.Random(2)
        for _ in range(rounds):
            plain = random_plain(game, rng)
            a = game.unpack_cpu(plain)
            b = self.read(plain, game.check_header(plain), game.offsets[-1])
            if a != b:
                raise ValueError("reading random data: the field list differs from the game code")
            blocks = bytes(rng.getrandbits(8) for _ in range(game.offsets[-1]))
            if game.pack_cpu(blocks) != self.write(blocks):
                raise ValueError("writing random blocks: the field list differs from the game code")


def random_plain(game, rng):
    """A decrypted save with a valid header and random bits after it: as
    many bytes as the blocks hold, which no stream exceeds (each field
    takes at most its stored bytes' worth of bits), so this needs no
    field list."""
    size = (HEADER + game.offsets[-1] + 7) // 8 * 8
    body = rng.getrandbits(8 * (size - HEADER)).to_bytes(size - HEADER, "little")
    return struct.pack("<4I", 0, 0, game.crc, game.version) + body


class Game:
    """The pieces of the game code a save needs."""

    def __init__(self, rel_path=SAVEPRG, sles_path=SLES, dat=None):
        with open(rel_path, "rb") as f:
            self.rel = f.read()
        self.rel_path, self.sles_path = rel_path, sles_path
        # What differs by build besides the code: the data folder for names,
        # the message language, the text encoding of names, and the player
        # database (the Japanese disc's PBDATA_JP.PAC holds the Japanese
        # names; its PBDATA_EU.PAC romanised ones).
        import gamever
        self.build = gamever.build_of(sles_path)
        jp = self.build == "JP"
        self.dat = dat or ("DAT_JP" if jp else "DAT")
        self.lang = 0 if jp else 1
        self.pbdata_path = os.path.join(self.dat, "PARAM",
                                        "PBDATA_JP.PAC" if jp else "PBDATA_EU.PAC")
        self.mes_path = os.path.join(self.dat, "MESSAGE", "MES.PAC")
        # SAVEPRG.REL addresses for this build (gamever: PAL ones as they are).
        key, p, s, crc_table, self.read_block, self.write_block = (gamever.at(rel_path, a) for a in (
            KEY_OFF, BF_P, BF_S, CRC_TABLE, READ_BLOCK, WRITE_BLOCK))
        self.key = self.rel[key:key + KEY_LEN]
        at = gamever.at(rel_path, VERSION_AT)
        word = struct.unpack_from("<I", self.rel, at)[0]
        if word >> 16 != 0x2403:                       # addiu $v1, $zero, version
            raise ValueError("%s 0x%x: not the version check" % (rel_path, at))
        self.version = word & 0xFFFF
        self.bf = Blowfish(self.rel, self.key, p, s)
        self.sizes = block_sizes(sles_path)
        self.crc = crc16(self.rel, struct.pack("<%dI" % NBLOCKS, *self.sizes), crc_table)
        self.offsets = [sum(self.sizes[:i]) for i in range(NBLOCKS + 1)]
        self.segments = extra_segments(sles_path)
        # The code segment calls the bit-stream functions at this build's
        # addresses (gamever: PAL's as they are).
        self.direct = {gamever.at(sles_path, a): name for a, name in Cpu.DIRECT.items()} \
            if self.segments else None
        self.cache_key = hashlib.sha1(self.rel + struct.pack("<%dI" % NBLOCKS, *self.sizes)
                                      + b"".join(d for _, d in self.segments)).hexdigest()[:12]
        self._fields = None
        self._bigger = None         # for_save: the third tier's save code, once built

    def cpu(self):
        return Cpu(self.rel_path, self.segments, self.direct)

    def header(self, data):
        """(layout CRC, version) of a main file's header."""
        _, _, crc, ver = struct.unpack_from("<4I", self.decrypt(data[:HEADER]))
        return crc, ver

    def for_save(self, path):
        """The Game that reads the save at `path`: this one, or, when the
        save's header holds the layout of LMASTER full and max (--mod
        third-tier, the bigger save), this build's save code with that
        switch applied (patch_disc.save_code, built once into .cache/).
        Any other layout gives this Game back, which then refuses the
        save naming both CRCs."""
        with open(save_path(path), "rb") as f:
            crc, _ = self.header(f.read(HEADER))
        if crc == self.crc:
            return self
        if self._bigger is None:
            import patch_disc
            iso = os.path.dirname(os.path.dirname(os.path.abspath(self.rel_path)))
            try:
                self._bigger = Game(*patch_disc.save_code(iso), dat=self.dat)
            except (ValueError, OSError):
                self._bigger = self          # already the bigger save's code, or not a retail disc's
        return self._bigger if crc == self._bigger.crc else self

    def check_header(self, plain):
        """The bit offset of the stream in a decrypted file."""
        off, _, crc, ver = struct.unpack_from("<4I", plain)
        if ver != self.version:
            raise ValueError("version %#x; this build's saves are %#x" % (ver, self.version))
        if crc != self.crc:
            raise ValueError("layout CRC %#06x, this build expects %#06x" % (crc, self.crc))
        return 8 * (HEADER + off)

    # The game's serializers, run in the interpreter.

    def unpack_cpu(self, plain, trace=None):
        """Bit stream -> (the ten blocks, bits used), by running the read
        functions. With `trace` (a Fields), record every field: its width
        and signedness from the _plBits_BitRead call, and where it goes
        from the first store into the blocks that follows."""
        start = self.check_header(plain)
        cpu = self.cpu()
        bits = BitReader(plain, start)
        base, total = self.block_base(), self.offsets[-1]
        pending = []

        def bit_read(_, n, signed, __):
            n = i32(n)
            if trace is not None:
                if pending:
                    raise ValueError("field %d is never stored" % pending[0])
                pending.append(trace.add(n, int(bool(signed))))
            if n == 0:
                return 0
            v = bits.read(n)
            if signed and n < 64 and v >> (n - 1) & 1:
                v |= (M64 >> 4) << n     # as _plBits_BitRead (0x20c200)
            return v

        def bit_read_str(_, p, n, __):
            for i in range(i32(n)):
                c = bits.read(8)
                if p:
                    cpu.mem[p + i] = c
                if trace is not None:
                    if not base <= p + i < base + total:
                        raise ValueError("string byte outside the blocks")
                    trace.place(trace.add(8, 0), p + i - base, 1)
            return 0

        def on_store(a, w):
            if pending and base <= a < base + total:
                trace.place(pending.pop(), a - base, w)

        cpu.hooks["_plBits_BitRead__5ParamPQ25Param11PlBitsClassii"] = bit_read
        cpu.hooks["_plBits_BitReadStr__5ParamPQ25Param11PlBitsClassPci"] = bit_read_str
        if trace is not None:
            cpu.on_store = on_store
        for i in range(NBLOCKS):
            cpu.call(self.read_block, 0x3F8000, base + self.offsets[i], i)
        if pending:
            raise ValueError("field %d is never stored" % pending[0])
        return bytes(cpu.mem[base:base + total]), bits.pos - start

    def pack_cpu(self, blocks):
        """The ten blocks -> (the bit stream, bits), by running the write
        functions."""
        if len(blocks) != self.offsets[-1]:
            raise ValueError("blocks are %d bytes, expected %d" % (len(blocks), self.offsets[-1]))
        cpu = self.cpu()
        base = self.block_base()
        cpu.mem[base:base + len(blocks)] = blocks
        out = BitWriter()

        def bit_write(_, value, n, __):
            n = i32(n)
            if n:
                out.write(value & ((1 << n) - 1), n)
            return 0

        def bit_write_str(_, p, n, __):
            for i in range(i32(n)):
                out.write(cpu.mem[p + i] if p else 0, 8)
            return 0

        cpu.hooks["_plBits_BitWrite__5ParamPQ25Param11PlBitsClasslii"] = bit_write
        cpu.hooks["_plBits_BitWriteStr__5ParamPQ25Param11PlBitsClassPci"] = bit_write_str
        for i in range(NBLOCKS):
            cpu.call(self.write_block, 0x3F8000, base + self.offsets[i], i)
        return out.data(), out.bits

    # The same, replayed from the recorded field list.

    def fields(self):
        if self._fields is None:
            self._fields = Fields.load_or_trace(self)
        return self._fields

    def name(self, raw):
        """A name's bytes as text, as the build writes them (pbdata.py)."""
        import pbdata
        return pbdata.decode_name(bytes(raw), self.lang)

    def file_size(self):
        """The main file's size: the header and the stream, whole Blowfish
        blocks (646,184 bytes in PAL, 646,152 in the Japanese release)."""
        n = HEADER + (self.fields().bits + 7) // 8
        return (n + 7) // 8 * 8

    def unpack(self, plain):
        """Bit stream -> (the ten blocks as one bytes object, bits used)."""
        return self.fields().read(plain, self.check_header(plain), self.offsets[-1])

    def pack(self, blocks):
        """The ten blocks -> (the bit stream without header, bits)."""
        if len(blocks) != self.offsets[-1]:
            raise ValueError("blocks are %d bytes, expected %d" % (len(blocks), self.offsets[-1]))
        return self.fields().write(blocks)

    @staticmethod
    def block_base():
        return 0x100000

    def decrypt(self, data):
        return self.bf.decrypt(data)

    def encrypt(self, plain):
        return self.bf.encrypt(plain)


# --- what's in the blocks ----------------------------------------------------

# Block 0: general state. pwkGen_GetSikin (0x2444e0) reads the club's money
# as an s64 at +0; pwkGen_GetDate (0x244368) copies the PlDate at +0x88.
MONEY_OFF = 0x0
DATE_OFF = 0x88
# Block 1: your club. pwkTeam_GetMyTeamData (0x259898) returns +0x4b4, a
# PlTeamData whose +0x20 holds 25 PlPinfo of 0x2a0 bytes
# (pwkTeam_GetForeignCitizenNumber 0x266450 walks them).
TEAM_OFF = 0x4b4
SQUAD_OFF, SQUAD_SLOTS, PINFO_SIZE = 0x20, 25, 0x2a0
# Block 1 +0x11264: s32 status rank 0-8, lower is better (titles lower it,
# pwkTeam_StatusChangeRank 0x26dc50); +0x1126a: u16 club status
# (pwkTeam_Status 0x26e2f0), which pwkTeam_StatusChange (0x26dbb8) keeps
# within 0 and the status rank's cap (9 u16 at 0x555150). After each match
# and at year end, 0x26dd40 sets your club rank (PlTeamData +0x41f8) to
# status >> 11 and the rival's to the byte at 0x555168 + your club rank.
STATUS_RANK_OFF, STATUS_OFF = 0x11264, 0x1126a
STATUS_RANK_MAX, STATUS_SHIFT = 8, 11
STATUS_CAPS, RIVAL_RANKS = 0x555150, 0x555168
MY_RANK_OFF = TEAM_OFF + 0x41f8
# Block 1 +0x12470: the season plan (pwkUnkei_GetWork 0x271cf8; pwkUnkei_Init
# 0x271be0 gives the new-career values). u32 ad budget per season (+0x0,
# GetPR; paid as payment 17 each month), u32 league ticket price (+0x4),
# u32 season-ticket rate (+0x8, GetSeatRate), u32 season-ticket price
# (+0xc), u32 season tickets (+0x10), u8 +0x14, u16 +0x16 (7000 at the
# start), then 8 u32 ticket prices for other competitions (+0x18,
# GetOtherTicket) and their 8 u16 competition ids (+0x38, 0xffff = none).
PLAN_OFF = 0x12470
PLAN_FIELDS = (("ad budget", 0x0), ("ticket price", 0x4), ("season-ticket rate", 0x8),
               ("season-ticket price", 0xc), ("season tickets", 0x10))
PLAN_OTHER, PLAN_OTHER_IDS, PLAN_OTHERS = 0x18, 0x38, 8
PLAN_MONEY = ("ad budget", "ticket price", "season-ticket price")   # stored unit
# The plan screen's limits (Nexxus's report: £0-5,000,000 in steps of £10,000,
# tickets £10-50, rate 50-150 in steps of 10, season tickets in steps of
# 100 up to 80% of capacity; euros are 1.5 times the pound values). In the
# stored unit the ranges are the same in either currency; the money steps
# are not (60,000 for pounds, 40,000 for euros), so only ranges are checked.
# On "Finish" the screen sets the season-ticket price to ticket price x
# rate / 100 (SIMPRG.REL 0x3ec28).
PLAN_EDITS = {"ad_budget": (0x0, 0, 30000000, 1), "ticket_price": (0x4, 60, 300, 1),
              "season_ticket_rate": (0x8, 50, 150, 10), "season_tickets": (0x10, 0, None, 100)}
PLAN_TICKET, PLAN_RATE, PLAN_SEAT_PRICE, SEASON_TICKET_SHARE = 0x4, 0x8, 0xc, 80
# Block 1: the candidate lists the scouts and the staff search fill. Each
# entry has a database id (-1 = empty) and a count of turns it stays listed,
# which pwkTeam_CandidatesDecrement (0x2643c8) lowers each turn, dropping
# the entry at 0. (name, offset, entries, entry size, id offset, turns offset)
CANDIDATE_LISTS = (
    # players: PlCandidate records (pwkTeam_AddPlayerCandidate 0x25b988), see PCAND_FIELDS.
    ("players", 0x9438, 30, 0x20, 0x8, 0xb),
    ("youth", 0x97f8, 30, 0xc, 0x0, 0x9),       # pwkTeam_AddYouthCandidate 0x25bdf0
    ("managers", 0x9960, 30, 0xc, 0x4, 0x8),    # pwkTeam_AddManagerCandidate 0x269658
    ("coaches", 0x9ac8, 30, 0xc, 0x4, 0x8),     # pwkTeam_AddCoachCandidate 0x269710
    ("scouts", 0x9c30, 13, 0xc, 0x4, 0x8))      # pwkTeam_AddScoutCandidate 0x2697c8
# A youth candidate (PlYCandidate, filled at 0x26316c): s16 id, u32 main
# position (getPinfoApos0) at +0x4, u8 age at +0x8 (16), u8 turns at +0x9 (8).
YCAND_POS, YCAND_AGE = 0x4, 0x8
# A scouted player (PlCandidate, 32 bytes), as the scouts' list builds it (0x260e10-0x260e70,
# from the player's PlPinfo and the list entry's club at +0x2a0) and plPinfo_GetContractInfo
# (0x216e68) reads its contract terms: {name: (offset, struct format)}. The other 13 bytes
# (+0x10, +0x15-0x1b, +0x1d-0x1f) are never written: they hold what was on the stack.
PCAND_FIELDS = {"club": (0x0, "<I"), "position": (0x4, "<I"), "age": (0xA, "<B"),
                "value": (0xC, "<I"),      # pwkMoney_CalcPlayerBaseMoney, the stored unit
                "years": (0x14, "<B"),     # 1-3 at random: the contract years offered
                "loan": (0x1C, "<B")}      # 1: can come on loan (0x260590, CheckRentalMoveEnable)
# The turns a candidate stays listed: every Add*Candidate lists it for 8 (7 for some staff
# searches), and CandidatesDecrement drops it at 0, so `set` takes 1-8.
CAND_TURNS = (1, 8)
# Block 1 +0x4e99: your stadium (pwkTeam_GetStadium 0x25d910): s8 stadium,
# s8 the one being built, u8 building flag, s8 stand level, ...
# pwkUnkei_GetStandAllCapacity (0x271b48) reads the capacity as the u32 at
# +0x38 of PLRESOURCECOMMON.PAC entry 0 table 7, stadium x 0x80 + level x 0x10.
STADIUM_OFF, STADIUM_ROW, STADIUM_LEVEL, STADIUM_CAPACITY = 0x4e99, 0x80, 0x10, 0x38
# Block 5: the accounts. s64 per income type (12) at +0x0 and per payment
# type (23) at +0x60 for this month (pwkRec_AddMonthlyIncome 0x252d88,
# AddMonthlyPayment 0x252de0); the same at +0x130/+0x190 for the season
# (pwkRec_AfterMonthlyReport 0x252c98 adds the month in and clears it;
# AfterAnnualReport 0x253020 clears the season). A balance is the incomes
# minus the payments (pwkRec_GetBalanceFromReport 0x253118).
INCOME_TYPES, PAYMENT_TYPES = 12, 23
MONTH_OFF, SEASON_OFF, PAYMENTS_OFF = 0x0, 0x130, 0x60
# The report screen (SIMPRG.REL 0x997c8) shows 7 income and 5 payment lines,
# each the sum of these types (plRec_GetIncomer/GetPaymentr 0x21e390/0x21e3c0,
# lists at 0x3909b0/0x3909d0), labelled with messages 204 + line of category
# 550 (the loop at SIMPRG.REL 0x98818). Messages 217 + type and 229 + type
# name the single types (empirical: they match every type traced in code).
INCOME_GROUPS = ((0,), (1, 2), (3, 4), (5, 6), (7, 8), (9, 10), (11,))
PAYMENT_GROUPS = (tuple(range(8)), tuple(range(8, 17)), (17,), (18, 19), (20, 21, 22))
REPORT_CATEGORY, REPORT_LINES, INCOME_NAME, PAYMENT_NAME = 550, 204, 217, 229
# PlPinfo: +0 s16 database id (negative = empty slot, 0x2664d0);
# +0xa 64 x {u16 exp, u16 limit, u16 cap} abilities (plPinfo_ConvAbilLv 0x216c90;
# pwkGUtl_AddExp 0x246028 clamps exp to the limit on every gain).
ABIL_OFF, ABIL_COUNT = 0xa, 64
PINFO_POS, PINFO_AGE, PINFO_NAME, NAME_LEN = 0x4, 0x8, 0x198, 0x13
# +0x198 holds a copy of the player's PlPbase header (0x74 bytes, pbdata.py's
# struct offsets): plPinfo_IsForeigner reads +0x1ac (PlPbase +0x14),
# plPinfo_SetUnumber +0x1c3 (+0x2b), plPinfo_IsEU +0x1fb (+0x63),
# plPinfo_IsSkill +0x1fc (+0x64).
PBASE_COPY, PBASE_COPY_SIZE = 0x198, 0x74
# Game state after it. (name, offset, struct format, settable range, source)
PINFO_FIELDS = (
    ("position", 0x4, "<I", None, "grid cell; 0 = GK (ConvertPlayer_Bar)"),
    ("age", 0x8, "<B", (16, 40),
     "current age; the decline-with-age table is read at age - 16 and only below 41 "
     "(TRAINING_FORMAT.md); plPinfo_kanLowLimit 0x21c488 clamps to 15-32"),
    ("team", 0x190, "<I", None, "plPinfo_Team 0x218358"),
    ("fatigue", 0x23c, "<H", (0, 1000), "ChangeGtired clamps 0-1000; GetGTiredLevel 0x21b090"),
    ("status", 0x23e, "<H", None, "plPinfo_ChangeStatus"),
    ("condition", 0x240, "<H", (0, 65535), "plPinfo_Cond5 0x217800"),
    ("motivation", 0x242, "<H", (0, 65535), "plPinfo_Moti2Lv 0x217b88: / 0x3333"),
    ("power", 0x24c, "<H", (0, 1000), "plPinfo_ChangePower 0x21c8c0 clamps 0-1000"),
    ("form", 0x24e, "<H", (0, 1000),
     "the game's 'kan': ChangeKan 0x21c840 clamps to an age limit-1000; below 400 the "
     "condition line says he has lost form (ConvertPlayer_Condition 0x285728)"),
    ("injury_value", 0x250, "<H", (0, 0xffff),
     "what's left of an injury, not days (INJURIES.md); plPinfo_CheckRecover 0x21ae30 "
     "heals the player when recovery takes it to 0, so 0 heals him at the next practice; "
     "no effect on a fit player"),
    ("injury", 0x254, "<I", None,
     "kind 0-8; read-only: _plPinfo_SetKega 0x2172f8 sets flags at +0x20c with it"),
    ("captain_exp", 0x25a, "<H", (0, 10000),
     "plPinfo_ChangeCaptainExp clamps 0-10000 (plMisc_OFcheck 0x21c97c)"),
    ("keyman_exp", 0x25c, "<H", (0, 10000),
     "plPinfo_ChangeKeymanExp clamps 0-10000 (0x21c9e4)"),
    ("play_style", 0x278, "<I", None, "plPinfo_GetPStyle / SetPStyle"),
    ("policy_type", 0x294, "<B", None, "pwkTeamType_PolicyInit 0x270328: from PlPbase +0x52"),
    ("policy_counter", 0x296, "<H", (0, 65535),
     "team vision: 0 possession - 65535 counter (l_calculate_policy_rect_player 0x300ba8)"),
    ("policy_organisation", 0x298, "<H", (0, 65535),
     "team vision: 0 individual - 65535 organisation"),
    ("team_fit", 0x29a, "<B", None,
     "T-FIT bar, 0-100 (ConvertPlayer_Bar 0x285380 / 100); recomputed by pwkTeamType_FitCalc "
     "0x270b58 from the policy point and the manager's, so move the policy point instead"),
    ("styles_learned", 0x290, "<B", None,
     "how many of the style path at +0x27c are learned (ConvertPlayer_PlayStyle 0x285238)"),
    ("style_progress", 0x292, "<H", None, "towards the next style (pwkPlayStyle_GetExp)"),
    ("salary", 0x218, "<I", "salary",
     "annual salary / 100 in the stored unit (pounds x 600); pwkTeam_SetSalary 0x266350 "
     "keeps it within the salary limits for the save's currency (TEAMINIT_FORMAT.md)"),
    ("contract_years", 0x21d, "<B", (1, 5),
     "years left; 1-5 in every save (empirical). At 0 or less the year end opens renewal "
     "talks (pwkTeam_ContractUpdatePlayers 0x266060), which add the years agreed"),
)
PINFO_OFFSET = {name: off for name, off, _, _, _ in PINFO_FIELDS}
# Block 7, the options: pwkOpt_GetMoney (0x24a4c8) reads the u32 at +0x3c,
# which the options' init sets to 2 for language 0, else 1 (0x24a360).
OPTIONS_BLOCK, MONEY_OPTION_OFF = 7, 0x3c


def salary_range(s=None):
    """(low, high, step) of PlPinfo +0x218, in its units of 100: the salary
    limits (teaminit.SALARY_LIMITS) for the save's currency. Without a
    save the low end and step are None; the high end is the same in every
    currency."""
    import teaminit
    if s is None:
        return None, teaminit.SALARY_LIMITS[0][1] // 100, None
    cur = s.currency()
    if not 0 <= cur < len(teaminit.SALARY_LIMITS):
        raise ValueError("money option %d isn't 0-3" % cur)
    lo, hi, step = teaminit.SALARY_LIMITS[cur]
    return lo // 100, hi // 100, step // 100
# Staff, block 1. PlMinfo (0xbc bytes) and PlSinfo (0x94) are 4 bytes and
# then a copy of the PlMbase / PlSbase (pbdata.py's struct offsets, + 4).
# (role, offset, count, kind): the manager is PlTeamData +0x4854
# (pwkTeam_GetCoachManager 0x26cdc8), the youth manager YteamData (+0x4f00,
# pwkTeam_GetYteamData) +0x3f00 (pwkTeam_GetYManager 0x26bdd8), coaches
# pwkTeam_GetCoaches (0x26a7b8), scouts pwkTeam_GetScouts (0x26d098).
STAFF = (("manager", TEAM_OFF + 0x4854, 1, "M"), ("youth manager", 0x8e00, 1, "M"),
         ("coach", 0x9148, 4, "M"), ("scout", 0x8f8c, 3, "S"))
# kind: (size, id offset (-1 = empty, plMinfo/plSinfo_CloseContract 0x216ef0/0x218a10),
# contract years offset (pwkTeam_SignManager 0x269e20 stores them), salary / 100
# offset (empirical: the record's last word), job offset (PlMinfo +0xa0),
# abilities offset, ability count)
STAFF_KIND = {"M": (0xbc, 0x9c, 0x9e, 0xb8, 0xa0, 4 + 0x66, 48),
              "S": (0x94, 0x60, 0x62, 0x90, None, 4 + 0x2d, 45)}
# More of PlMinfo: +0xa4 one u16 per PlMCompKind, the manager's
# dissatisfaction (pwkDissatis_MAddComp 0x237090 adds to +0xa4 + 2 * kind and
# clamps to 0-65535). The kinds are named after the functions that add to
# them (empirical). +0xae and +0xb0 his popularity with the supporters and
# the players (plMinfo_ChangePop_Supporter / _Player 0x21c6a0 / 0x21c6f8,
# clamped to 0-65535); bit 0 of +0xb6 a salary discount (GetManagerSalary
# 0x218838 multiplies by 0.8, SetManagerDiscount 0x218898).
M_DISSAT, M_DISSAT_KINDS = 0xa4, (
    "players and staff",    # pwkDissatis_Player, _Staff, _PlayerResign, _StaffResign
    "signings",             # pwkDissatis_PlayerSign, _PlayerResignAfter
    "policy",               # pwkDissatis_MPolicy
    "results",              # pwkDissatis_Club, _CompeEnd, _MplayerMatch
    "facilities")           # pwkDissatis_MFacility, _NewFacility*
M_POP_SUPPORTERS, M_POP_PLAYERS, M_DISCOUNT = 0xae, 0xb0, 0xb6
STAFF_ABIL_RANGE = (38, 99)     # the database's ability scale (pbdata.ABILITY)
# Play styles: +0x278 the current one, +0x27c five u32 (the style path),
# +0x290 how many of them are learned. ConvertPlayer_PlayStyle (0x285238)
# draws the current style and the learned ones, skipping repeats and 0;
# the tactics Playing Style menu offers the learned ones. Names: message
# category 100001, 150 + style (empirical, matches the screens).
STYLE_PATH, STYLE_PATH_LEN = 0x27c, 5
STYLES = ("none", "Centre Forward", "Moving", "Postplayer", "Dash out", "Second Striker",
          "Wing", "Play maker", "Shadow striker", "Attacker", "Dynamo", "Man marker",
          "Covering", "Centre MF", "Winger", "Threaten to cut in", "Full back", "Sweeper",
          "Defensive Sweeper", "Stopper", "CB", "GK", "Attacking GK")
# Block 1 +0xec90 + slot * 0x11e is what pwkTeam_GetPlayerStats (0x265810)
# indexes. The rows start 2 bytes before it: four tables of five
# competitions, 14 bytes a row, then 6 bytes not traced.
STATS_OFF, STATS_SIZE = 0xec8e, 0x11e
# The youth team: pwkTeam_GetYteamData (0x270c18) returns block 1 +0x4f00;
# pwkTeamType_FitCalc (0x270b58) walks its PlPinfo up to +0x3f00, where the
# youth manager is (pwkTeam_GetYManager): 24 slots.
YOUTH_OFF, YOUTH_SLOTS = 0x4f00, 0x3f00 // PINFO_SIZE
# Pair combinations, PlTeamData +0x4354: 25 x 25 u16 by squad slot, rows
# 0x32 bytes apart. For slots i < j, plCombi_Get (0x20f638, through
# 0x20ed98) reads [i][j] as the pair's value and [j][i] as its cap;
# plCombi_Set (0x20f6b0) only stores a new value below the cap.
# CTacticsTeam::calculateCombinationLevel (0x2e6fb0) turns a value into the
# tactics screen's level 1-5 with the thresholds at SLES 0x55b850.
COMBI_OFF = TEAM_OFF + 0x4354
COMBI_THRESHOLDS = (13107, 26214, 39322, 52430)
COMBI_ICONS = ("skull", "...", "blue heart", "red heart", "big red heart")  # levels 1-5
# Block 2: the other clubs, one 0xa8-byte record each (pwkOteam_GetPointer
# 0x24b788). pwkOteam_Team2Otindex (0x24b7e8) maps the rival (team 2) to
# record 0 and teams 3-441 to team - 2; clubs from 0x1ba on are
# "non-resident" and kept elsewhere. +0 u32 team; +4 the PlOpinfo
# (GetOpinfoPointer 0x24b920): 25 players of 6 bytes, which the expander
# at 0x24b1e8 turns into PlPinfo: s16 database id (-1 empty), u8 age (->
# +8), s8 shirt (-> +0x1c3, -1 keeps the database's), u8 contract years (->
# +0x21d), u8 flags (-> +0x20c). +0x9a u8 friendship with your club, 0-100,
# capped at 20 for the rival and 70 for a club in your city or abroad
# without your branch (0x24a760, the pwkOteam_ChangeFS_* functions);
# +0x9c u32 main league (plTeam_GetTeamMainLeague 0x22bf00);
# +0xa0 u8 club rank 0-31 (pwkOteam_GetRank 0x24bec8), +0xa2 u16 world rank
# points (both started by pwkOteam_Init2 from the club records), +0xa4
# u16 world club rank, the position (pwkOteam_GetWorldClubRank 0x24bf70).
CLUBS_OFF, CLUB_SIZE, CLUBS = 0x0, 0xa8, 440
CLUB_PLAYERS, CLUB_PLAYER = 4, "<hBbBB"
CLUB_FRIENDSHIP, CLUB_LEAGUE = 0x9a, 0x9c
CLUB_RANK, CLUB_POINTS, CLUB_WORLD_RANK = 0xa0, 0xa2, 0xa4
CLUB_RANK_MAX = 31
# Block 5 +0x260: the past records (last season's tables), 0x98 bytes per
# competition, u32 team ids from +0x8, 32 slots (pwkRec_GetCompePastRecord
# 0x253590). The bigger save of --mod third-tier adds the records of
# competitions 49-55 at block 5's old end, where that switch sends them.
PAST_OFF, PAST_SIZE, PAST_TEAMS, PAST_SLOTS = 0x260, 0x98, 0x8, 32
PAST_GROWN = 49
# The third tier (patch_disc.py --mod third-tier): each nation's second
# division (competitions 1, 7, 12, 17, 23, 28, the table at 0x51ad70) and
# its tier (competitions 50-55, England to the Netherlands), 3 clubs, 5 in
# your nation. Its clubs are 442-459, with the tutorial's squads
# (initteam.TIER_PLAYERS onward) and 2-year contracts.
SECOND_COMPE = (1, 7, 12, 17, 23, 28)
TIER_COMPE = 50
TIER_CLUBS, TIER_OWN_CLUBS = 3, 5
TIER_FIRST_CLUB, TIER_CONTRACT = 442, 2
TUTORIAL_ENTRY = 142            # SCHEDULE_TEAM_ENTRY: the tutorial's playoff, one per nation
# The last turn of a season (late June): every table is written and the
# July roll-over, which builds the next season from them, is still to come.
SEASON_LAST_TURN = 95
# Block 1 +0x12600: the edit player imported from Virtua Pro Football
# (PMPLAYER_FORMAT.md), 0x100 bytes (SLES 0x25d478). s16 id at +0 (-1 none,
# pwkTeam_InitEditWork 0x25d558; 0x7cce in a career, pwkTeam_IsEditWork
# 0x25d818), then the player's decoded PlPbase (pwkTeam_GetEditWorkPBase
# 0x25d768), which getPbase (0x20c700) returns for that id instead of a
# PBDATA record. Its first 0x74 bytes are also in the squad player's copy
# at PlPinfo +0x198, so edits go to both.
EDIT_WORK, EDIT_ID, EDIT_PBASE = 0x12600, 0x7cce, 0x4
# Fields `set` leaves alone: the import sets castno (>= 22,542) and face for
# Virtua Pro Football's model, and req_status is a candidate-list rule.
EDIT_READ_ONLY = ("castno", "face", "req_status")
EDIT_ABIL_RANGE = (1, 99)       # the import copies VPF's 1-99 as they are
TEXT_KEYS = ("edit:name",)      # the `set` keys that take text, not a number


def edit_fields():
    """[(key, struct offset, size, low, high, note)] for the edit player's
    PlPbase: pbdata.PLAYER_FIELDS with their decoded ranges; key is
    "edit:<field>", with ".<i>" for each item of a multi-value field."""
    import pbdata
    out = []
    for fname, off, bits, count, _ in pbdata.PLAYER_FIELDS:
        spec = pbdata.edit_spec("players", fname)
        if spec is None or fname in EDIT_READ_ONLY:
            continue
        size = 2 if bits > 8 else 1
        if fname == "ability":
            lo, hi = EDIT_ABIL_RANGE
        elif spec[0] == "bits":
            lo, hi = 0, (1 << spec[1]) - 1
        elif spec[0] == "choice":
            lo, hi = min(spec[1]), max(spec[1])
        else:
            lo, hi = spec[1], min(spec[2], 0xff if size == 1 else 0xffff)
        for i in range(count):
            key = "edit:%s" % fname + (".%d" % i if count > 1 else "")
            out.append((key, off + i * size, size, lo, hi, fname))
    return out
# SLES_541.51: the club's reputation text (message 203:n) is n = how many of
# these 6 s32 thresholds the club rank reaches (CDetailManager::ConvertTeam,
# 0x288a9c). National teams use 203:100+n instead.
REPUTATION_TABLE, REPUTATION_CATEGORY = 0x557710, 203
STATS_TABLES = ("table 1 (unknown)", "season", "table 3 (last season?)", "career")
COMPETITIONS = ("pre-season", "domestic league", "overseas league", "Euro", "international")
STATS_ROW = "<6H2B"     # goals, assists, games, games2, mom, points x 100, red, yellow
# SLES_541.51: ability experience per level 0-100, plMisc_AbilExp2Lv (0x2153c0)
# and plMisc_AbilLv2Exp (0x215438).
ABIL_EXP = 0x531c70
# Money is an s64. pwkGen_Pay (0x2445f8) subtracts with no floor (debt is
# negative), and pwkGen_Income (0x244570) only resets it to 0x7fffffff
# when the s64 itself overflows.
MONEY_MIN, MONEY_MAX = -(1 << 63), (1 << 63) - 1
POUND = 6                      # the stored money unit per pound (SAVE_FORMAT.md)
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def exp_table(sles_path=SLES):
    import gamever
    elf = Elf(sles_path)
    return struct.unpack_from("<101H", elf.data, elf.v2f(gamever.at(sles_path, ABIL_EXP)))


def reputation_table(sles_path=SLES):
    import gamever
    elf = Elf(sles_path)
    return struct.unpack_from("<6i", elf.data, elf.v2f(gamever.at(sles_path, REPUTATION_TABLE)))


def status_tables(sles_path=SLES):
    """(status cap per status rank, rival club rank per your club rank)."""
    import gamever
    elf = Elf(sles_path)
    o = elf.v2f(gamever.at(sles_path, RIVAL_RANKS))
    return (struct.unpack_from("<%dH" % (STATUS_RANK_MAX + 1), elf.data,
                               elf.v2f(gamever.at(sles_path, STATUS_CAPS))),
            elf.data[o:o + CLUB_RANK_MAX + 1])


def reputation(table, rank):
    """The message id in category 203 for a club rank (0x288a9c)."""
    return sum(rank >= t for t in table)


def exp2lv(table, exp):
    """plMisc_AbilExp2Lv: one less than the first level whose threshold
    reaches exp, searching 1-50 or 51-100."""
    lv, top = (1, 50) if exp < table[51] else (51, 100)
    while lv <= top and table[lv] < exp:
        lv += 1
    return lv - 1


class Save:
    """A decoded save: the ten blocks plus the file it came from."""

    def __init__(self, game, path):
        self.game, self.path = game, save_path(path)
        with open(self.path, "rb") as f:
            self.file = f.read()
        self.blocks = bytearray(game.unpack(game.decrypt(self.file))[0])
        self.original = bytes(self.blocks)
        self.exp = exp_table(game.sles_path)

    def at(self, block, off):
        return self.game.offsets[block] + off

    @property
    def clubs_kept(self):
        """How many club records block 2 holds: 440 (teams 2-441), or 458
        in the bigger save of --mod third-tier, whose records 440-457 are
        clubs 442-459 (pwkOteam_Team2Otindex maps club - 2 there)."""
        return self.game.sizes[2] // CLUB_SIZE

    def club_teams(self):
        """The teams with a record in block 2, the rival (2) first."""
        return [2] + list(range(3, self.clubs_kept + 2))

    @property
    def money(self):
        return struct.unpack_from("<q", self.blocks, self.at(0, MONEY_OFF))[0]

    @money.setter
    def money(self, v):
        struct.pack_into("<q", self.blocks, self.at(0, MONEY_OFF), v)

    def stadium_capacity(self):
        import initteam
        import tbb
        buf, off, size = initteam.read_pac_entry(
            os.path.join(self.game.dat, "PARAM", "PLRESOURCECOMMON.PAC"), 0)
        table = tbb.parse(buf[off:off + size])[1][7].data
        st = struct.unpack_from("<bbBb", self.blocks, self.at(1, STADIUM_OFF))
        stadium = st[1] if st[2] else st[0]
        return struct.unpack_from("<I", table, stadium * STADIUM_ROW + st[3] * STADIUM_LEVEL
                                  + STADIUM_CAPACITY)[0]

    def set_plan(self, field, value):
        if field not in PLAN_EDITS:
            raise ValueError("plan fields are %s" % ", ".join(PLAN_EDITS))
        off, lo, hi, step = PLAN_EDITS[field]
        if hi is None:
            hi = self.stadium_capacity() * SEASON_TICKET_SHARE // 100 // step * step
        if not lo <= value <= hi or value % step:
            raise ValueError("%s is %d-%d%s" % (field, lo, hi,
                             " in steps of %d" % step if step > 1 else ""))
        o = self.at(1, PLAN_OFF)
        struct.pack_into("<I", self.blocks, o + off, value)
        ticket, rate = struct.unpack_from("<II", self.blocks, o + PLAN_TICKET)
        struct.pack_into("<I", self.blocks, o + PLAN_SEAT_PRICE, ticket * rate // 100)

    def status(self):
        """(status rank 0-8, its status cap, club status, your club rank)."""
        b = self.blocks
        srank = struct.unpack_from("<i", b, self.at(1, STATUS_RANK_OFF))[0]
        caps, _ = status_tables(self.game.sles_path)
        return (srank, caps[min(max(srank, 0), STATUS_RANK_MAX)],
                struct.unpack_from("<H", b, self.at(1, STATUS_OFF))[0],
                b[self.at(1, MY_RANK_OFF)])

    def set_status(self, status=None, srank=None):
        """Set the status rank and/or the club status, then the two club
        ranks the way 0x26dd40 does, so the save matches what the game
        would hold after its next match check."""
        caps, rivals = status_tables(self.game.sles_path)
        b = self.blocks
        if srank is not None:
            if not 0 <= srank <= STATUS_RANK_MAX:
                raise ValueError("status rank is 0-%d" % STATUS_RANK_MAX)
            struct.pack_into("<i", b, self.at(1, STATUS_RANK_OFF), srank)
        srank, cap, cur, _ = self.status()
        if status is None:
            status = cur
        if not 0 <= status <= cap:
            raise ValueError("status is 0-%d at status rank %d (lower the rank "
                             "with status_rank=)" % (cap, srank))
        struct.pack_into("<H", b, self.at(1, STATUS_OFF), status)
        rank = min(status >> STATUS_SHIFT, CLUB_RANK_MAX)
        b[self.at(1, MY_RANK_OFF)] = rank
        b[self.club(2)["offset"] + CLUB_RANK] = rivals[rank]

    def date(self):
        """(season, turn of season 0-95, month 1-12, turn of month 0-7).
        The year is the season's first (2019 for 2019-20, January to June
        too): plMisc_PlDate2TotalTurn (0x214d08) only counts upwards that
        way. A turn is half a week: week = turn of month // 2 + 1, then
        midweek (even) or weekend (odd); see plMisc_SetTurn2Date."""
        o = self.at(0, DATE_OFF)
        year, turn, month = struct.unpack_from("<HBB", self.blocks, o)
        return year, turn, month, struct.unpack_from("<I", self.blocks, o + 4)[0]

    def squad(self):
        """[(slot label, offset of the PlPinfo in blocks)] for filled slots:
        "0"-"24" for the squad, "y0"-"y23" for the youth team."""
        out = []
        for prefix, off, count in (("", TEAM_OFF + SQUAD_OFF, SQUAD_SLOTS),
                                   ("y", YOUTH_OFF, YOUTH_SLOTS)):
            base = self.at(1, off)
            for i in range(count):
                o = base + i * PINFO_SIZE
                if struct.unpack_from("<h", self.blocks, o)[0] >= 0:
                    out.append(("%s%d" % (prefix, i), o))
        return out

    def pinfo(self, o):
        b = self.blocks
        name = self.game.name(b[o + PINFO_NAME:o + PINFO_NAME + NAME_LEN])
        abil = [struct.unpack_from("<3H", b, o + ABIL_OFF + 6 * k) for k in range(ABIL_COUNT)]
        p = {"id": struct.unpack_from("<h", b, o)[0], "name": name,
             "pos": b[o + PINFO_POS], "age": b[o + PINFO_AGE], "abil": abil}
        for fname, off, fmt, _, _ in PINFO_FIELDS:
            p[fname] = struct.unpack_from(fmt, b, o + off)[0]
        return p

    def pbase_copy(self, o):
        """{field: value} from the PlPbase copy, as pbdata.py names them."""
        import pbdata
        b, base, out = self.blocks, o + PBASE_COPY, {}
        for fname, off, bits, count, _ in pbdata.PLAYER_FIELDS:
            if off >= PBASE_COPY_SIZE:
                continue
            size = 2 if bits > 8 else 1
            vals = [int.from_bytes(b[base + off + size * i:base + off + size * (i + 1)], "little")
                    for i in range(count)]
            out[fname] = vals if count > 1 else vals[0]
        return out

    def staff(self):
        """[(role, index, dict)] for every filled staff slot."""
        b, out = self.blocks, []
        for role, off, count, kind in STAFF:
            size, id_off, con_off, sal_off, job_off, ab_off, ab_n = STAFF_KIND[kind]
            for i in range(count):
                o = self.at(1, off) + i * size
                sid = struct.unpack_from("<h", b, o + id_off)[0]
                if sid < 0:
                    continue
                st = {
                    "id": sid, "offset": o, "kind": kind,
                    "name": self.game.name(b[o + 4:o + 4 + NAME_LEN]),
                    "contract_years": b[o + con_off],
                    "salary": struct.unpack_from("<I", b, o + sal_off)[0],
                    "job": struct.unpack_from("<I", b, o + job_off)[0] if job_off else None,
                    "abil": list(b[o + ab_off:o + ab_off + ab_n])}
                if kind == "M":
                    st["dissat"] = list(struct.unpack_from("<5H", b, o + M_DISSAT))
                    st["pop_supporters"], st["pop_players"] = struct.unpack_from(
                        "<2H", b, o + M_POP_SUPPORTERS)
                    st["discount"] = b[o + M_DISCOUNT] & 1
                out.append((role, i, st))
        return out

    def staff_labels(self):
        """[(label, role, index, dict)] for every filled staff slot; the
        label is what `set` takes: manager, ymanager, coach0-3, scout0-2."""
        counts = {role: count for role, _, count, _ in STAFF}
        return [(("ymanager" if role == "youth manager" else role) +
                 (str(i) if counts[role] > 1 else ""), role, i, st)
                for role, i, st in self.staff()]

    def set_staff(self, label, field, value):
        """Edit a staff member: label is manager, ymanager, coach0-3 or
        scout0-2; field is dissat.<kind>, pop_supporters, pop_players,
        abil.<n> or abil.all."""
        labels = {lb: st for lb, _, _, st in self.staff_labels()}
        st = labels.get(label)
        if st is None:
            raise ValueError("no staff member %r (filled: %s)" % (label, ", ".join(labels)))
        o = st["offset"]
        name, _, which = field.partition(".")
        if name == "abil":
            lo, hi = STAFF_ABIL_RANGE
            if not lo <= value <= hi:
                raise ValueError("staff abilities are %d-%d" % (lo, hi))
            n = len(st["abil"])
            ks = range(n) if which == "all" else [int(which)]
            ab_off = STAFF_KIND[st["kind"]][5]
            for k in ks:
                if not 0 <= k < n:
                    raise ValueError("ability must be 0-%d" % (n - 1))
                self.blocks[o + ab_off + k] = value
            return
        if st["kind"] != "M":
            raise ValueError("%s is a scout: only abil.<n> can be set" % label)
        if not 0 <= value <= 0xffff:
            raise ValueError("%s is 0-65535" % field)
        if name == "dissat":
            k = int(which)
            if not 0 <= k < len(M_DISSAT_KINDS):
                raise ValueError("dissatisfaction kinds are 0-%d" % (len(M_DISSAT_KINDS) - 1))
            struct.pack_into("<H", self.blocks, o + M_DISSAT + 2 * k, value)
        elif name in ("pop_supporters", "pop_players"):
            off = M_POP_SUPPORTERS if name == "pop_supporters" else M_POP_PLAYERS
            struct.pack_into("<H", self.blocks, o + off, value)
        else:
            raise ValueError("unknown staff field %r" % field)

    def edit_player(self):
        """The edit player: {"name", "slot" (its squad slot or None), and
        every edit_fields() key}, or None when the career has none."""
        o = self.at(1, EDIT_WORK)
        if struct.unpack_from("<h", self.blocks, o)[0] != EDIT_ID:
            return None
        base = o + EDIT_PBASE
        out = {"name": self.game.name(bytes(self.blocks[base:base + NAME_LEN])),
               "slot": next((label for label, po in self.squad()
                             if struct.unpack_from("<h", self.blocks, po)[0] == EDIT_ID), None)}
        for key, off, size, _, _, _ in edit_fields():
            out[key] = int.from_bytes(self.blocks[base + off:base + off + size], "little")
        return out

    def _edit_targets(self, off):
        """Where a PlPbase offset lives: the edit work, and the squad
        player's copy when the offset is inside it."""
        out = [self.at(1, EDIT_WORK) + EDIT_PBASE + off]
        ep = self.edit_player()
        if ep["slot"] is not None and off < PBASE_COPY_SIZE:
            out.append(dict(self.squad())[ep["slot"]] + PBASE_COPY + off)
        return out

    def set_edit(self, key, value):
        """Set an edit_fields() key, or edit:ability.all for all 64."""
        if self.edit_player() is None:
            raise ValueError("this career has no edit player")
        fields = {f[0]: f for f in edit_fields()}
        keys = ([k for k in fields if k.startswith("edit:ability.")]
                if key == "edit:ability.all" else [key])
        for k in keys:
            if k not in fields:
                raise ValueError("unknown edit player field %r (save.py spec lists them)" % k)
            _, off, size, lo, hi, _ = fields[k]
            if not lo <= value <= hi:
                raise ValueError("%s must be %d-%d" % (k, lo, hi))
            for o in self._edit_targets(off):
                self.blocks[o:o + size] = value.to_bytes(size, "little")

    def set_edit_name(self, text):
        """The edit player's name (cp850, or cp932 on the Japanese release;
        up to 19 bytes), in the edit work and the squad player's copy."""
        if self.edit_player() is None:
            raise ValueError("this career has no edit player")
        import pbdata
        raw = pbdata.encode_name(text, self.game.lang)
        if not raw or len(raw) > NAME_LEN:
            raise ValueError("the name is 1-%d characters" % NAME_LEN)
        for o in self._edit_targets(0):
            self.blocks[o:o + NAME_LEN + 1] = raw.ljust(NAME_LEN + 1, b"\0")

    def stats(self, slot):
        """{table: [(goals, assists, games, games2, mom, points x 100, red,
        yellow) per competition]} for a squad slot."""
        base = self.at(1, STATS_OFF) + slot * STATS_SIZE
        return {name: [struct.unpack_from(STATS_ROW, self.blocks, base + 70 * t + 14 * c)
                       for c in range(len(COMPETITIONS))]
                for t, name in enumerate(STATS_TABLES)}

    def currency(self):
        """The money option: 0 stored unit, 1 euro, 2 pound, 3 yen."""
        return struct.unpack_from("<I", self.blocks, self.at(OPTIONS_BLOCK, MONEY_OPTION_OFF))[0]

    def set_field(self, o, fname, value):
        for name, off, fmt, rng, _ in PINFO_FIELDS:
            if name == fname:
                if rng is None:
                    raise ValueError("%s is read-only (save.py spec lists what set takes)" % fname)
                if rng == "salary":
                    rng = salary_range(self)[:2]
                if not rng[0] <= value <= rng[1]:
                    raise ValueError("%s must be %d-%d" % (fname, rng[0], rng[1]))
                struct.pack_into(fmt, self.blocks, o + off, value)
                return
        raise ValueError("unknown field %r" % fname)

    def set_ability(self, o, k, level):
        """Set ability k to `level` (0-99): its experience becomes
        plMisc_AbilLv2Exp(level, 50), halfway into the level (a value on a
        threshold reads back one level lower). The growth limit and the cap
        are raised to match if they were lower: pwkGUtl_AddExp (0x246028)
        clamps experience to the limit on every gain, so a value above it
        would fall back at the next training."""
        if not 0 <= level <= 99:
            raise ValueError("level must be 0-99")
        t = self.exp
        exp = t[level] + (t[level + 1] - t[level]) * 50 // 100
        a = o + ABIL_OFF + 6 * k
        cur, limit, cap = struct.unpack_from("<3H", self.blocks, a)
        struct.pack_into("<3H", self.blocks, a, exp, max(limit, exp), max(cap, exp))

    def _combi_offsets(self, a, b):
        """Offsets of a pair's value and cap: [min][max] and [max][min]."""
        i, j = sorted((a, b))
        if i == j or not 0 <= i < SQUAD_SLOTS or not 0 <= j < SQUAD_SLOTS:
            raise ValueError("a pair needs two different squad slots 0-%d" % (SQUAD_SLOTS - 1))
        base = self.at(1, COMBI_OFF)
        return base + i * 2 * SQUAD_SLOTS + j * 2, base + j * 2 * SQUAD_SLOTS + i * 2

    def combi(self, a, b):
        """(value, cap) of the pair of squad slots a and b."""
        v, c = self._combi_offsets(a, b)
        return struct.unpack_from("<H", self.blocks, v)[0], struct.unpack_from("<H", self.blocks, c)[0]

    def set_combi(self, a, b, value):
        """Set a pair's value; the cap is raised to match if it was lower,
        since plCombi_Set (0x20f6b0) ignores any later value at or above it."""
        if not 0 <= value <= 0xffff:
            raise ValueError("a combination value is 0-65535")
        v, c = self._combi_offsets(a, b)
        cap = struct.unpack_from("<H", self.blocks, c)[0]
        struct.pack_into("<H", self.blocks, v, value)
        struct.pack_into("<H", self.blocks, c, max(cap, value))

    def club(self, team):
        """{team, offset, friendship, rank, world_rank, players: [(slot, id,
        age, shirt, years, flags)]} for a club with a record: teams 2-441,
        and 442-459 in the bigger save."""
        i = 0 if team == 2 else team - 2
        if not 0 <= i < self.clubs_kept or team < 2:
            raise ValueError("teams 2-%d are kept in the save" % (self.clubs_kept + 1))
        o = self.at(2, CLUBS_OFF) + i * CLUB_SIZE
        b = self.blocks
        players = []
        for k in range(SQUAD_SLOTS):
            p = struct.unpack_from(CLUB_PLAYER, b, o + CLUB_PLAYERS + 6 * k)
            if p[0] >= 0:
                players.append((k,) + p)
        return {"team": struct.unpack_from("<I", b, o)[0], "offset": o,
                "friendship": b[o + CLUB_FRIENDSHIP],
                "league": struct.unpack_from("<i", b, o + CLUB_LEAGUE)[0],
                "rank": b[o + CLUB_RANK],
                "points": struct.unpack_from("<H", b, o + CLUB_POINTS)[0],
                "world_rank": struct.unpack_from("<H", b, o + CLUB_WORLD_RANK)[0],
                "players": players}

    def set_club(self, team, field, value):
        c = self.club(team)
        if field == "friendship":
            if not 0 <= value <= 100:
                raise ValueError("friendship is 0-100")
            self.blocks[c["offset"] + CLUB_FRIENDSHIP] = value
        elif field == "rank":
            if not 0 <= value <= CLUB_RANK_MAX:
                raise ValueError("rank is 0-%d" % CLUB_RANK_MAX)
            self.blocks[c["offset"] + CLUB_RANK] = value
        else:
            raise ValueError("only friendship and rank can be set for a club")

    def plan(self):
        """[(name, value)] of the season plan (PLAN_FIELDS)."""
        o = self.at(1, PLAN_OFF)
        return [(name, struct.unpack_from("<I", self.blocks, o + off)[0])
                for name, off in PLAN_FIELDS]

    def get_plan(self, field):
        """A season plan field by its `set` name (PLAN_EDITS)."""
        return struct.unpack_from("<I", self.blocks,
                                  self.at(1, PLAN_OFF) + PLAN_EDITS[field][0])[0]

    def other_tickets(self):
        """[(competition, ticket price)] for the plan's other competitions
        in use (id 0xffff is a free entry)."""
        b, o = self.blocks, self.at(1, PLAN_OFF)
        out = []
        for i in range(PLAN_OTHERS):
            compe = struct.unpack_from("<H", b, o + PLAN_OTHER_IDS + 2 * i)[0]
            if compe != 0xffff:
                out.append((compe, struct.unpack_from("<I", b, o + PLAN_OTHER + 4 * i)[0]))
        return out

    def accounts(self):
        """[(label, incomes, payments)] for this month and this season:
        the s64 totals by income type 0-11 and payment type 0-22."""
        out = []
        for label, base in (("this month", MONTH_OFF), ("this season", SEASON_OFF)):
            o = self.at(5, base)
            out.append((label, struct.unpack_from("<%dq" % INCOME_TYPES, self.blocks, o),
                        struct.unpack_from("<%dq" % PAYMENT_TYPES, self.blocks,
                                           o + PAYMENTS_OFF)))
        return out

    def candidates(self):
        """[(list name, slots, [entry])] for the CANDIDATE_LISTS. An entry is a dict: k (its
        place in the game's list, the `cand:` key's), id, turns, and for youth candidates
        position and age, for scouted players the PCAND_FIELDS."""
        b, out = self.blocks, []
        for name, off, count, size, id_off, turns_off in CANDIDATE_LISTS:
            o = self.at(1, off)
            rows = []
            for i in range(count):
                r = o + i * size
                pid = struct.unpack_from("<h", b, r + id_off)[0]
                if pid < 0:
                    continue
                row = {"k": i, "id": pid, "turns": b[r + turns_off]}
                if name == "youth":
                    row["position"] = struct.unpack_from("<I", b, r + YCAND_POS)[0]
                    row["age"] = b[r + YCAND_AGE]
                elif name == "players":
                    for field, (at, fmt) in PCAND_FIELDS.items():
                        row[field] = struct.unpack_from(fmt, b, r + at)[0]
                rows.append(row)
            out.append((name, count, rows))
        return out

    def _cand_turns_at(self, name, k):
        """The block offset of entry k's turns in candidate list `name`; ValueError for an
        unknown list, a place outside it or an empty place."""
        for lname, off, count, size, id_off, turns_off in CANDIDATE_LISTS:
            if lname == name:
                if not 0 <= k < count:
                    raise ValueError("%s has places 0-%d" % (name, count - 1))
                r = self.at(1, off) + k * size
                if struct.unpack_from("<h", self.blocks, r + id_off)[0] < 0:
                    raise ValueError("%s place %d is empty" % (name, k))
                return r + turns_off
        raise ValueError("no candidate list %r (%s)" % (
            name, ", ".join(c[0] for c in CANDIDATE_LISTS)))

    def set_candidate_turns(self, name, k, turns):
        """How many more turns entry k of candidate list `name` stays listed (CAND_TURNS)."""
        at = self._cand_turns_at(name, k)
        if not CAND_TURNS[0] <= turns <= CAND_TURNS[1]:
            raise ValueError("turns left is %d-%d" % CAND_TURNS)
        self.blocks[at] = turns

    def style_path(self, o):
        """(learned, still to learn): the style ids of the player at `o`,
        0s left out."""
        path = struct.unpack_from("<%dI" % STYLE_PATH_LEN, self.blocks, o + STYLE_PATH)
        n = self.blocks[o + PINFO_OFFSET["styles_learned"]]
        return [x for x in path[:n] if x], [x for x in path[n:] if x]

    def get(self, key):
        """The current value of a concrete `set` key (as edit_spec lists
        them, placeholders filled). An `all` key gives the rounded mean of
        the values it sets."""
        def mean(values):
            values = list(values)
            return round(sum(values) / len(values)) if values else 0
        if key == "money":
            return self.money
        if key in ("status", "status_rank"):
            srank, _, status, _ = self.status()
            return status if key == "status" else srank
        if key.startswith("plan:"):
            return self.get_plan(key[5:])
        if key.startswith("combi:"):
            _, a, b = key.split(":")
            if b == "all":
                filled = [int(i) for i, _ in self.squad() if i.isdigit()]
                return mean(self.combi(int(a), x)[0] for x in filled if x != int(a))
            return self.combi(int(a), int(b))[0]
        if key.startswith("club:"):
            _, team, field = key.split(":")
            return self.club(int(team, 0))[field]
        if key.startswith("cand:"):
            _, name, k, _ = key.split(":")
            return self.blocks[self._cand_turns_at(name, int(k))]
        if key.startswith("edit:"):
            ep = self.edit_player()
            if key == "edit:name":
                return ep["name"]
            if key == "edit:ability.all":
                return mean(v for k, v in ep.items() if k.startswith("edit:ability."))
            return ep[key]
        who, _, field = key.partition(":")
        staff = {lb: st for lb, _, _, st in self.staff_labels()}
        if who in staff:
            st = staff[who]
            name, _, which = field.partition(".")
            if name == "abil":
                return mean(st["abil"]) if which == "all" else st["abil"][int(which)]
            if name == "dissat":
                return st["dissat"][int(which)]
            return st[name]
        o = dict(self.squad())[who]
        p = self.pinfo(o)
        if field == "all":
            return mean(exp2lv(self.exp, a[0]) for a in p["abil"])
        if field.isdigit():
            return exp2lv(self.exp, p["abil"][int(field)][0])
        return p[field]

    def out_of_range(self):
        """{key: (value, low, high)} for every concrete `set` key of this
        save whose value lies outside the range edit_spec gives it: money,
        status, the season plan, each player's abilities and fields, each
        staff member's, each club's and the edit player's (its name aside).
        `all` keys and ranges with an open end are skipped."""
        import re
        spec = []
        for template, lo, hi, _, _ in edit_spec(self):
            if lo is None or hi is None:
                continue
            pattern = re.escape(template)
            for ph, rx in SPEC_PATTERNS.items():
                pattern = pattern.replace(re.escape(ph), rx)
            spec.append((re.compile(pattern), lo, hi))
        keys = ["money", "status", "status_rank"] + ["plan:" + f for f in PLAN_EDITS]
        pfields = [name for name, _, _, rng, _ in PINFO_FIELDS if rng is not None]
        for slot, _ in self.squad():
            keys += ["%s:%d" % (slot, k) for k in range(ABIL_COUNT)]
            keys += ["%s:%s" % (slot, f) for f in pfields]
        for label, _, _, st in self.staff_labels():
            keys += ["%s:abil.%d" % (label, n) for n in range(len(st["abil"]))]
            if st["kind"] == "M":
                keys += ["%s:dissat.%d" % (label, n) for n in range(len(st["dissat"]))]
                keys += ["%s:%s" % (label, n) for n in ("pop_supporters", "pop_players")]
        for team in self.club_teams():
            keys +=["club:%d:friendship" % team, "club:%d:rank" % team]
        for name, _, rows in self.candidates():
            keys += ["cand:%s:%d:turns" % (name, r["k"]) for r in rows]
        ep = self.edit_player()
        if ep is not None:
            keys += [k for k in ep if k.startswith("edit:")]
        out = {}
        for key in keys:
            rng = next(((lo, hi) for rx, lo, hi in spec if rx.fullmatch(key)), None)
            if rng is None:
                continue
            v = self.get(key)
            if not rng[0] <= v <= rng[1]:
                out[key] = (v,) + rng
        return out

    def encode(self):
        """The edited main file, checked as the game will load it. Raises
        ValueError, naming the problem, unless:
        - decoded again it gives back every byte of the blocks, edited or
          not: a value wider than the build's field (the Japanese save keeps
          a player's wristband and gloves in 2 bits, PAL in 3) or a byte the
          save doesn't store fails;
        - its header (layout CRC, version) and size are the opened file's, so
          it loads on the disc it was saved on (a retail or a modded one,
          whose save folders the game keeps apart by their letter);
        - no `set` field lies outside its range (out_of_range) unless it
          already did, with the same value, in the opened file."""
        data = build(self.game, bytes(self.blocks), self.file)[0]
        if len(data) != len(self.file) or self.game.header(data) != self.game.header(self.file):
            raise ValueError("the new file's size or header differs from the opened save's; "
                             "it wouldn't load on the same disc")
        back = self.game.unpack(self.game.decrypt(data))[0]
        if back != bytes(self.blocks):
            i = next(i for i, (a, b) in enumerate(zip(back, self.blocks)) if a != b)
            block = max(k for k in range(NBLOCKS) if self.game.offsets[k] <= i)
            raise ValueError("block %d +0x%x: %d %s (it reads back as %d)" % (
                block, i - self.game.offsets[block], self.blocks[i],
                "doesn't fit this build's save" if self.original[i] != self.blocks[i]
                else "wasn't edited but changed in the encoding", back[i]))
        bad = self.out_of_range()
        if bad and bytes(self.blocks) != self.original:
            now = bytes(self.blocks)
            self.blocks[:] = self.original
            try:
                was = self.out_of_range()
            finally:
                self.blocks[:] = now
            bad = {k: v for k, v in bad.items() if was.get(k) != v}
        else:
            bad = {}
        if bad:
            raise ValueError("out of range after the edits: " + "; ".join(
                "%s=%d (%d to %d)" % ((k,) + v) for k, v in sorted(bad.items())))
        return data


def plan_key(name):
    """The `set` key ("plan:<field>") for a PLAN_FIELDS line, or None for
    the one set doesn't take (the season-ticket price follows the others)."""
    off = dict(PLAN_FIELDS)[name]
    for field, (o, _, _, _) in PLAN_EDITS.items():
        if o == off:
            return "plan:" + field
    return None


def pounds(value):
    """Stored money as the game shows it in pounds."""
    return "£%s" % format(value // POUND, ",")


def style_name(x):
    return STYLES[x] if x < len(STYLES) else str(x)


def combi_level(value):
    """calculateCombinationLevel (0x2e6fb0): 1 up to the first threshold, ... 5."""
    return 1 + sum(value > t for t in COMBI_THRESHOLDS)


def save_path(p):
    """A save folder -> its main file."""
    if os.path.isdir(p):
        return os.path.join(p, os.path.basename(os.path.normpath(p)))
    return p


# --- commands ----------------------------------------------------------------

def cmd_info(game, paths):
    retail = game
    for p in paths:
        f = save_path(p)
        try:
            game = retail.for_save(f)
            with open(f, "rb") as fh:
                data = fh.read()
            probs = []
            if len(data) != game.file_size():
                probs.append("size %d, expected %d" % (len(data), game.file_size()))
            plain = game.decrypt(data[:len(data) & ~7])
            off, zero, crc, ver = struct.unpack_from("<4I", plain)
            if off or zero:
                probs.append("header words %#x %#x, expected 0 0" % (off, zero))
            _, used = game.unpack(plain)
            tail = plain[HEADER + off + (used + 7) // 8:]
            print("%s: version %#x, layout CRC %#06x, stream %d bits (%d bytes), %d bytes spare%s" % (
                f, ver, crc, used, (used + 7) // 8, len(tail),
                "  !! " + "; ".join(probs) if probs else ""))
        except (ValueError, struct.error, OSError) as e:
            print("%s  !! %s" % (f, e))


def cmd_decode(game, src, out):
    with open(save_path(src), "rb") as f:
        plain = game.decrypt(f.read())
    blocks, used = game.unpack(plain)
    with open(out, "wb") as f:
        f.write(blocks)
    print("%s: %d bytes, 10 blocks, from %d bits" % (out, len(blocks), used))


def build(game, blocks, template):
    """Encode blocks into a save the size of `template`, keeping its header."""
    stream, bits = game.pack(blocks)
    plain = bytearray(game.decrypt(template))
    off = struct.unpack_from("<I", plain)[0]
    start = HEADER + off
    if start + len(stream) > len(plain):
        raise ValueError("the stream is %d bytes; the file has room for %d" % (
            len(stream), len(plain) - start))
    # The game doesn't clear its buffer, so the bits after the stream are
    # leftover memory. Keep the template's, so an unedited save comes back
    # byte for byte.
    end = start + len(stream)
    if bits % 8:
        keep = 0xFF >> (bits % 8)
        stream = stream[:-1] + bytes([stream[-1] & ~keep | plain[end - 1] & keep])
    plain[start:end] = stream
    return game.encrypt(bytes(plain)), bits


def cmd_encode(game, src, template, out):
    with open(src, "rb") as f:
        blocks = f.read()
    with open(save_path(template), "rb") as f:
        tmpl = f.read()
    data, bits = build(game, blocks, tmpl)
    with open(out, "wb") as f:
        f.write(data)
    print("%s: %d bytes, stream %d bits" % (out, len(data), bits))


def fresh_file(game, blocks):
    """A main file for `blocks` with no template: the header, the stream
    and zero bits to the file's size, encrypted."""
    stream, bits = game.pack(blocks)
    plain = struct.pack("<4I", 0, 0, game.crc, game.version) + stream
    return game.encrypt(plain.ljust(game.file_size(), b"\0")), bits


def tier_seed_plan(dat):
    """[(seeded size of the second division, [the tier's 3 clubs])] per
    nation, England to the Netherlands, as --mod third-tier seeds them
    (patch_disc.tier_uids_words): the size is the second division's record
    in PLRRSRC_INITTEAMDATA.TBB table 1, the clubs the tutorial playoff's
    opponents (team 1 left out), in that entry's order."""
    import initteam
    import pac
    import schedule
    init = initteam.InitTeamData(os.path.join(dat, "PARAM", "PLRRSRC_INITTEAMDATA.TBB"))
    with open(os.path.join(dat, "PARAM", "SCHEDULE_TEAM_ENTRY.PAC"), "rb") as f:
        _, entries = pac.binpac_blobs(f.read())
    plan = []
    for k, d in enumerate(SECOND_COMPE):
        e = schedule.TeamEntry(entries[TUTORIAL_ENTRY + k])
        real = [struct.unpack_from("<H", r, 4)[0] for r in e.records["plteamid"]]
        real = [c for c in real if c != 1]
        if len(real) != TIER_CLUBS:
            raise ValueError("the tutorial's entry %d has %d clubs, not %d"
                             % (TUTORIAL_ENTRY + k, len(real), TIER_CLUBS))
        plan.append((len([c for c in init.past[d] if c]), real))
    return plan


def seed_tiers(target, blocks, seed):
    """Fill the records the bigger save adds (`blocks`, a bytearray in
    `target`'s layout) for a career played on a disc without the third
    tier, so that the next July roll-over builds the tiers' first season.
    Returns lines saying what was written.

    Clubs 442-459 get what a new career gives them: pwkOteam_Init
    (0x24a6a0) writes the team, the squad and friendship (0x24a630: a
    random 0-10, plus (32 - rank) x 10 / 32, plus 25; `seed` draws it), and
    pwkOteam_Init2 (0x24a5b0) the rank and points of the club record.
    Main league -1 (the roll-over's club ranking sets it), world rank
    positions 442-459 after the clubs already ranked.

    The tiers' past records (competitions 50-55) are seeded as a new
    career's are, for the roll-over's movements (UID_LIMITS.md): a second
    division takes its ranks but the last plus its tier's rank 1, a tier
    its ranks 2-3 (your nation: 2-5) plus the second division's last. In
    the other nations the tier's record is its three clubs. In your nation
    the retail second division has two clubs more (the places the retail
    game keeps for your club and the rival); they go down to the tier's
    record behind the three, as ScheCallback_ProcPromotion (0x1131c8) moves
    two clubs at a new career's start, so the tier has 5."""
    import initteam
    import pbdata
    dat = target.dat
    db = pbdata.PbData(target.pbdata_path)
    teams = initteam.TeamDb(os.path.join(dat, "PARAM", initteam.SIM_PAC))
    rng = random.Random(seed)
    b2, b5 = target.offsets[2], target.offsets[5]
    if target.sizes[2] // CLUB_SIZE != CLUBS + initteam.TIER_END - initteam.TIER_FIRST:
        raise ValueError("block 2 holds %d club records, not the bigger save's"
                         % (target.sizes[2] // CLUB_SIZE))
    added = b2 + CLUBS * CLUB_SIZE
    if any(blocks[added:b2 + target.sizes[2]]):
        raise ValueError("the records of clubs 442-459 aren't empty")
    for team in range(initteam.TIER_FIRST, initteam.TIER_END):
        o = b2 + (team - 2) * CLUB_SIZE
        struct.pack_into("<I", blocks, o, team)
        for k in range(SQUAD_SLOTS):
            pid = initteam.TIER_PLAYERS + SQUAD_SLOTS * (team - initteam.TIER_FIRST) + k
            r = db.record("players", pid).fields
            struct.pack_into(CLUB_PLAYER, blocks, o + CLUB_PLAYERS + 6 * k,
                             pid, r["age"], r["shirt"], TIER_CONTRACT, 0)
        rank = teams.records[team]["rank"]
        blocks[o + CLUB_FRIENDSHIP] = rng.randint(0, 10) + (32 - rank) * 10 // 32 + 25
        struct.pack_into("<i", blocks, o + CLUB_LEAGUE, -1)
        blocks[o + CLUB_RANK] = rank
        struct.pack_into("<H", blocks, o + CLUB_POINTS, teams.records[team]["world_rank"])
        struct.pack_into("<H", blocks, o + CLUB_WORLD_RANK, team)

    def past(compe):
        if compe < PAST_GROWN:
            return b5 + PAST_OFF + compe * PAST_SIZE
        return b5 + target.sizes[5] - (TIER_COMPE + len(SECOND_COMPE) - compe) * PAST_SIZE

    def clubs(compe):
        return [c for c in struct.unpack_from("<%dI" % PAST_SLOTS, blocks, past(compe) + PAST_TEAMS)
                if c]

    def write(compe, teams_):
        struct.pack_into("<%dI" % PAST_SLOTS, blocks, past(compe) + PAST_TEAMS,
                         *(teams_ + [0] * (PAST_SLOTS - len(teams_))))

    plan = tier_seed_plan(dat)
    sizes = [len(clubs(d)) for d in SECOND_COMPE]
    own = [k for k, ((size, _), n) in enumerate(zip(plan, sizes)) if n == size + 2]
    if len(own) != 1 or any(n != size for k, ((size, _), n) in enumerate(zip(plan, sizes))
                            if k not in own):
        raise ValueError("the second divisions' tables have %s clubs; a retail career's are "
                         "%s, with 2 more in your nation" % (sizes, [s for s, _ in plan]))
    lines = []
    for k, (d, (size, real)) in enumerate(zip(SECOND_COMPE, plan)):
        t = TIER_COMPE + k
        if any(blocks[past(t):past(t) + PAST_SIZE]):
            raise ValueError("competition %d's past record isn't empty" % t)
        second = clubs(d)
        tier = real + second[size:]
        write(d, second[:size])
        write(t, tier)
        lines.append("competition %d: %s%s" % (t, tier, ", from competition %d's last two"
                                               % d if k in own else ""))
    return lines


def cmd_convert(game, path, out, to_iso):
    """Re-encode a save for another layout of the same game, as a disc with
    --mod third-tier has: each block keeps its bytes, and a block that
    grew is padded with zeros. Into the bigger save the third tier's clubs
    and past records are seeded (seed_tiers), which needs a save made on
    the season's last turn."""
    import gamever
    target = Game(os.path.join(to_iso, "DLL", "SAVEPRG.REL"), gamever.exe_path(to_iso), game.dat)
    with open(save_path(path), "rb") as f:
        raw = f.read()
    blocks, _ = game.unpack(game.decrypt(raw))
    new = bytearray()
    for i in range(NBLOCKS):
        old = blocks[game.offsets[i]:game.offsets[i + 1]]
        if len(old) > target.sizes[i]:
            raise SystemExit("block %d shrinks from %d to %d bytes; not converted"
                             % (i, len(old), target.sizes[i]))
        new += old.ljust(target.sizes[i], b"\0")
    if target.sizes[2] > game.sizes[2]:
        year, turn, _, _ = struct.unpack_from("<HBBI", blocks, game.offsets[0] + DATE_OFF)
        if turn != SEASON_LAST_TURN:
            raise SystemExit("the save is on turn %d of %d-%d; the third tier's first season "
                             "starts at a July roll-over, so convert a save made on turn %d "
                             "(late June), after the season's last game"
                             % (turn, year, year + 1, SEASON_LAST_TURN))
        try:
            lines = seed_tiers(target, new, hashlib.sha1(raw).digest())
        except ValueError as e:
            raise SystemExit("not converted: %s" % e)
        print("seeded clubs %d-%d and the tiers' past records:" % (
            TIER_FIRST_CLUB, TIER_FIRST_CLUB + 17))
        for line in lines:
            print("  " + line)
    new = bytes(new)
    data, bits = fresh_file(target, new)
    back, _ = target.unpack(target.decrypt(data))
    if back != new:
        raise SystemExit("the converted save doesn't read back the same")
    with open(out, "wb") as f:
        f.write(data)
    print("%s: layout CRC %#06x -> %#06x, %d bytes, stream %d bits; read back the same"
          % (out, game.crc, target.crc, len(data), bits))


def cmd_roundtrip(game, paths):
    bad, retail = 0, game
    for p in paths:
        f = save_path(p)
        game = retail.for_save(f)
        with open(f, "rb") as fh:
            data = fh.read()
        blocks, used = game.unpack(game.decrypt(data))
        again, bits = build(game, blocks, data)
        same = again == data
        bad += not same
        print("%s: %s (%d bits)" % (f, "identical" if same else "DIFFERENT", bits))
    return 1 if bad else 0


def cmd_show(game, path):
    import initteam
    import pbdata
    s = Save(game, path)
    year, turn, month, week = s.date()
    print("%s" % s.path)
    print("  date   %d-%d Week %d %s %s. (turn %d of the season)" % (
        year, year + 1, week // 2 + 1, ("Midweek", "Weekend")[week & 1], MONTHS[month - 1], turn))
    print("  money  %d" % s.money)
    srank, cap, status, rank = s.status()
    rep = initteam.category_names(game.mes_path, REPUTATION_CATEGORY, game.lang)
    n = reputation(reputation_table(game.sles_path), rank)
    print("  status %d (status rank %d, cap %d), club rank %d (%s), rival's club rank %d" % (
        status, srank, cap, rank, rep.get(n, "203:%d" % n), s.club(2)["rank"]))
    print("  squad (youth team slots start with y)")
    for slot, o in s.squad():
        p = s.pinfo(o)
        lv = [exp2lv(s.exp, a[0]) for a in p["abil"]]
        print("    %3s  id %5d  %-18s %-5s age %2d  mean ability %d" % (
            slot, p["id"], p["name"], pbdata.position_name(p["pos"]), p["age"],
            round(sum(lv) / len(lv))))


def cmd_player(game, path, slot):
    s = Save(game, path)
    hit = [o for i, o in s.squad() if i == slot]
    if not hit:
        raise SystemExit("squad slot %s is empty (see `show`)" % slot)
    import pbdata
    o = hit[0]
    p, db = s.pinfo(o), s.pbase_copy(o)
    print("%s: slot %s, id %d, %s" % (s.path, slot, p["id"], p["name"]))
    print("  position %s, age %d, shirt %d, %d cm, %d kg, %s foot, nation %d, team %d" % (
        pbdata.position_name(p["position"]), p["age"], db["shirt"], db["height"], db["weight"],
        "right" if db["leg"] & 1 else "left", db["nation"], p["team"]))
    print("  fatigue %d/1000, condition %d%%, motivation %d%%, team fit %d%%, form %d/1000, "
          "power %d/1000" % (p["fatigue"], p["condition"] * 100 // 65535,
                             p["motivation"] * 100 // 65535, p["team_fit"], p["form"], p["power"]))
    print("  injury kind %d, value %d; captain exp %d, keyman exp %d; play style %d; status %d" % (
        p["injury"], p["injury_value"], p["captain_exp"], p["keyman_exp"], p["play_style"],
        p["status"]))
    learned, later = ([style_name(x) for x in xs] for xs in s.style_path(o))
    print("  style %s; learned: %s; still to learn: %s (progress %d)" % (
        style_name(p["play_style"]), ", ".join(learned) or "-", ", ".join(later) or "-",
        p["style_progress"]))
    print("  skills: %s" % (", ".join(pbdata.skill_names(db["skills"])) or "none"))
    print("  policy type %d: %d%% towards counter (vs possession), %d%% towards organisation "
          "(vs individual)" % (p["policy_type"], (p["policy_counter"] + 1) * 100 // 65536,
                               (p["policy_organisation"] + 1) * 100 // 65536))
    print("  contract %d year%s left, salary %d a year (stored unit; GBP %d)" % (
        p["contract_years"], "" if p["contract_years"] == 1 else "s", p["salary"] * 100,
        p["salary"] * 100 // 6))
    for table, rows in (s.stats(int(slot)) if slot.isdigit() else {}).items():
        if not any(r[2] for r in rows):
            continue
        print("  %s: games/goals/assists/mom/yellow/red/points" % table)
        for comp, (gol, ast, games, games2, mom, pnt, red, ylw) in zip(COMPETITIONS, rows):
            if games:
                print("    %-16s %3d %3d %3d %3d %3d %3d  %.2f   (second count %d)" % (
                    comp, games, gol, ast, mom, ylw, red, pnt / 100, games2))
    lv = [exp2lv(s.exp, a[0]) for a in p["abil"]]
    print("  bars    " + "  ".join("%s %d" % b for b in pbdata.bars(lv, p["position"] == 0)))
    print("  database copy: age %d at the start, rank %d, positions %s, skills %#06x" % (
        db["age"], db["rank"], "/".join(pbdata.position_name(x) for x in db["position"]),
        db["skills"]))
    print("  ability  level  limit  cap   (exp, limit exp, cap exp)")
    for k, (cur, mid, cap) in enumerate(p["abil"]):
        print("  %7d  %5d  %5d  %3d   (%d, %d, %d)" % (k, lv[k], exp2lv(s.exp, mid), exp2lv(s.exp, cap), cur, mid, cap))


def cmd_staff(game, path):
    import pbdata
    s = Save(game, path)
    print(s.path)
    for role, i, st in s.staff():
        job = st["job"]
        job = "" if job is None else "%d %s" % (
            job, pbdata.JOB_NAMES[job] if job < len(pbdata.JOB_NAMES) else "?")
        print("  %-13s %d  id %5d  %-18s %-19s %d year%s left, GBP %d a year" % (
            role, i, st["id"], st["name"], job,
            st["contract_years"], "" if st["contract_years"] == 1 else "s",
            st["salary"] * 100 // 6))
        if st["kind"] == "M":
            print("      dissatisfaction %s; popularity: supporters %d, players %d%s" % (
                ", ".join("%s %d" % kv for kv in zip(M_DISSAT_KINDS, st["dissat"])),
                st["pop_supporters"], st["pop_players"],
                "; salary discount" if st["discount"] else ""))
        if st["job"] is None:
            bars = pbdata.average_bars(st["abil"], pbdata.SCOUT_BARS)
        else:
            bars = pbdata.staff_bars(st["abil"], pbdata.JOB_ROLE.get(st["job"], "manager"))
        print("      " + "  ".join("%s %d" % b for b in bars))


def cmd_editplayer(game, path):
    """The edit player's PlPbase, as `set` takes it (edit:<field>)."""
    s = Save(game, path)
    ep = s.edit_player()
    if ep is None:
        print("no edit player in this career")
        return
    print("edit player %r, id %#x, %s" % (ep["name"], EDIT_ID, "squad slot %s" % ep["slot"]
                                           if ep["slot"] is not None else "not in your squad"))
    import pbdata
    line = []
    for key, _, _, _, _, fname in edit_fields():
        if fname == "ability":
            continue
        line.append("%s=%d" % (key[5:], ep[key]))
    print("  " + "  ".join(line))
    abil = [ep["edit:ability.%d" % k] for k in range(ABIL_COUNT)]
    for k in range(0, ABIL_COUNT, 8):
        print("  " + "  ".join("%2d %-16s %2d" % (i, pbdata.ABILITY_NAMES[i][:16], abil[i])
                               for i in range(k, k + 8)))


def cmd_candidates(game, path):
    """The candidate lists: players, youth players, managers, coaches, scouts."""
    import pbdata
    s = Save(game, path)
    db = pbdata.PbData(game.pbdata_path)
    names = {r.db_id: r.name for kind in pbdata.KINDS for r in db.records(kind)}
    print(s.path)
    for name, count, rows in s.candidates():
        print("  %s: %d of %d" % (name, len(rows), count))
        for r in rows:
            extra = ""
            if "position" in r:
                extra = "  %-5s age %d" % (pbdata.position_name(r["position"]), r["age"])
            if "club" in r:
                extra += "  club %d  value %d  %d year%s%s" % (
                    r["club"], r["value"], r["years"], "" if r["years"] == 1 else "s",
                    "  loan" if r["loan"] else "")
            print("    %2d  id %5d  %-20s %d turn%s left%s" % (
                r["k"], r["id"], names.get(r["id"], "?"), r["turns"],
                "" if r["turns"] == 1 else "s", extra))


def cmd_finances(game, path):
    """The season plan and the accounts for this month and this season."""
    s = Save(game, path)
    print("%s" % s.path)
    print("  money  %d (amounts are in the stored unit; euros are 1/4 of it)" % s.money)
    print("  season plan: %s" % ", ".join("%s %d" % nv for nv in s.plan()))
    print("  stadium capacity %d" % s.stadium_capacity())
    others = ["competition %#x: %d" % cp for cp in s.other_tickets()]
    print("  other ticket prices: %s" % (", ".join(others) or "none"))
    import initteam
    msg = initteam.category_names(game.mes_path, REPORT_CATEGORY, game.lang)
    for label, inc, pay in s.accounts():
        print("  %s: income %d, payments %d, balance %d" % (
            label, sum(inc), sum(pay), sum(inc) - sum(pay)))
        line = REPORT_LINES
        for kind, values, groups, first in (("income", inc, INCOME_GROUPS, INCOME_NAME),
                                            ("payment", pay, PAYMENT_GROUPS, PAYMENT_NAME)):
            for group in groups:
                print("    %-28s %14d" % (msg.get(line, "line %d" % line).strip(),
                                          sum(values[i] for i in group)))
                line += 1
                for i in group:
                    if values[i]:
                        print("      %-7s %2d  %-26s %14d" % (
                            kind, i, msg.get(first + i, "").strip(), values[i]))


def cmd_combi(game, path, slots):
    """Each filled squad slot's pairs (or only the given slots'), with the
    value, cap and the tactics screen's level and icon."""
    s = Save(game, path)
    filled = [(int(i), s.pinfo(o)["name"]) for i, o in s.squad() if i.isdigit()]
    names = dict(filled)
    for a in slots or [i for i, _ in filled]:
        if a not in names:
            raise SystemExit("squad slot %d is empty (see `show`)" % a)
        print("%2d %s" % (a, names[a]))
        for b, name in filled:
            if b == a:
                continue
            value, cap = s.combi(a, b)
            lv = combi_level(value)
            print("     %2d %-18s %5d / cap %5d  level %d %s" % (
                b, name, value, cap, lv, COMBI_ICONS[lv - 1]))


def cmd_clubs(game, path, teams):
    """The other clubs (or the given teams) with friendship, ranks and
    players. Player names are the database's: the save keeps only ids."""
    import initteam
    import pbdata
    s = Save(game, path)
    names = initteam.team_names(game.mes_path, game.lang)
    db = pbdata.PbData(game.pbdata_path)
    pnames = {r.db_id: r.name for r in db.records("players")}
    rep_table = reputation_table(game.sles_path)
    rep_names = initteam.category_names(game.mes_path, REPUTATION_CATEGORY, game.lang)
    for team in teams or s.club_teams():
        c = s.club(team)
        if c["team"] != team:
            print("%3d  !! record holds team %d" % (team, c["team"]))
            continue
        rep = reputation(rep_table, c["rank"])
        print("%s  friendship %d, rank %d (%s), world rank %d (%d points), league %d, %d players" % (
            initteam.label(names, team), c["friendship"], c["rank"],
            rep_names.get(rep, "203:%d" % rep), c["world_rank"], c["points"],
            c["league"], len(c["players"])))
        if teams:
            for k, pid, age, shirt, years, flags in c["players"]:
                print("    %2d  id %5d  %-20s age %2d  shirt %3s  %d year%s%s" % (
                    k, pid, pnames.get(pid, "?"), age, "-" if shirt < 0 else shirt,
                    years, "" if years == 1 else "s", "  flags %#x" % flags if flags else ""))


def apply_assigns(s, assigns):
    """Apply `set`'s field=value assignments to the decoded save `s`:
    money=N; status=N and status_rank=N (your club's standing); plan:<field>;
    for a squad player slot:ability=level, slot:all=level, or
    slot:field=value for the settable PINFO_FIELDS (fatigue, condition, ...);
    combi:a:b=value for a pair of squad slots, combi:a:all=value for all of
    a slot's pairs; club:<team>:<field>; <staff>:<field>. Raises
    ValueError naming the assignment on the first one it can't apply."""
    squad = dict(s.squad())
    filled = [int(i) for i in squad if i.isdigit()]
    status_edits = {}
    for a in assigns:
        key, _, val = a.partition("=")
        if not val:
            raise ValueError("expected field=value, got %r" % a)
        if key == "edit:name":
            try:
                s.set_edit_name(val)
            except ValueError as e:
                raise ValueError("%s: %s" % (a, e))
            continue
        try:
            value = int(val, 0)
        except ValueError:
            raise ValueError("%s: the value must be a number" % a)
        if key == "money":
            if not MONEY_MIN <= value <= MONEY_MAX:
                raise ValueError("%s: money is %d to %d" % (a, MONEY_MIN, MONEY_MAX))
            s.money = value
            continue
        if key.startswith("edit:"):
            try:
                s.set_edit(key, value)
            except ValueError as e:
                raise ValueError("%s: %s" % (a, e))
            continue
        if key.startswith("plan:"):
            try:
                s.set_plan(key[5:], value)
            except ValueError as e:
                raise ValueError("%s: %s" % (a, e))
            continue
        if key in ("status", "status_rank"):
            status_edits[key] = value
            continue
        if key.startswith("combi:"):
            _, x, y = (key.split(":") + [""])[:3]
            if not x.isdigit() or int(x) not in filled or (y != "all" and (
                    not y.isdigit() or int(y) not in filled)):
                raise ValueError("%r: use combi:<slot>:<slot>=value or combi:<slot>:all=value "
                                 "(filled squad slots, see `show`)" % a)
            others = [b for b in filled if b != int(x)] if y == "all" else [int(y)]
            try:
                for b in others:
                    s.set_combi(int(x), b, value)
            except ValueError as e:
                raise ValueError("%s: %s" % (a, e))
            continue
        if key.startswith("cand:"):
            parts = key.split(":")
            if len(parts) != 4 or parts[3] != "turns" or not parts[2].isdigit():
                raise ValueError("%r: use cand:<list>:<place>:turns=1-%d (lists and places: "
                                 "see `candidates`)" % (a, CAND_TURNS[1]))
            try:
                s.set_candidate_turns(parts[1], int(parts[2]), value)
            except ValueError as e:
                raise ValueError("%s: %s" % (a, e))
            continue
        if key.startswith("club:"):
            _, team, field = (key.split(":") + ["", ""])[:3]
            try:
                s.set_club(int(team, 0), field, value)
            except ValueError as e:
                raise ValueError("%s: %s (use club:<team>:friendship=0-100 or rank=0-%d)"
                                 % (a, e, CLUB_RANK_MAX))
            continue
        slot, _, which = key.partition(":")
        if slot.rstrip("0123456789") in ("manager", "ymanager", "coach", "scout"):
            try:
                s.set_staff(slot, which, value)
            except ValueError as e:
                raise ValueError("%s: %s" % (a, e))
            continue
        if slot not in squad or not which:
            raise ValueError("%r: use money=N, <slot>:<ability>=level, <slot>:all=level or "
                             "<slot>:<field>=value (slot = a filled squad slot, see `show`)" % a)
        o = squad[slot]
        if not which.isdigit() and which != "all":
            try:
                s.set_field(o, which, value)
            except ValueError as e:
                raise ValueError("%s: %s" % (a, e))
            continue
        for k in range(ABIL_COUNT) if which == "all" else [int(which)]:
            if not 0 <= k < ABIL_COUNT:
                raise ValueError("ability must be 0-%d" % (ABIL_COUNT - 1))
            try:
                s.set_ability(o, k, value)
            except ValueError as e:
                raise ValueError("%s: %s" % (a, e))
    if status_edits:
        try:
            s.set_status(status_edits.get("status"), status_edits.get("status_rank"))
        except ValueError as e:
            raise ValueError("status: %s" % e)


def cmd_set(game, path, out, assigns):
    """Apply the assignments (apply_assigns) and write the edited main file."""
    s = Save(game, path)
    try:
        apply_assigns(s, assigns)
    except ValueError as e:
        raise SystemExit(str(e))
    data = s.encode()
    with open(out, "wb") as f:
        f.write(data)
    print("%s: %d bytes written" % (out, len(data)))


def edit_spec(s=None):
    """[(key, low, high, step, note)]: every assignment `set` takes, with
    the values it accepts. Keys use placeholders: <slot> a filled squad or
    youth slot, <a>/<b> filled squad slots, <ability> 0-63, <staff> a filled
    staff label (<mstaff>: manager, ymanager or a coach), <team> 2-441,
    <kind> 0-4. With a decoded save `s`, the ranges that depend on it are
    filled in (the ends of status, status_rank and plan:season_tickets);
    without one they are None."""
    out = [("money", MONEY_MIN, MONEY_MAX, 1,
            "stored unit (pounds x 6), an s64; below 0 is debt")]
    cap = srank_hi = None
    if s is not None:
        # The caps fall as the rank number rises (rank 0 is the top), so a
        # rank is allowed while its cap still holds the current status.
        caps, _ = status_tables(s.game.sles_path)
        _, cap, cur, _ = s.status()
        srank_hi = max(r for r in range(STATUS_RANK_MAX + 1) if caps[r] >= cur)
    out.append(("status", 0, cap, 1, "club status, up to the cap of the status rank"))
    out.append(("status_rank", 0, srank_hi, 1,
                "status rank, 0 the top; up to the last whose cap holds the status"))
    for field, (_, lo, hi, step) in PLAN_EDITS.items():
        if hi is None and s is not None:
            hi = s.stadium_capacity() * SEASON_TICKET_SHARE // 100 // step * step
        out.append(("plan:" + field, lo, hi, step, "season plan"))
    out.append(("<slot>:<ability>", 0, 99, 1, "ability level; <slot>:all sets all 64"))
    for name, _, _, rng, note in PINFO_FIELDS:
        if rng == "salary":
            lo, hi, step = salary_range(s)
            out.append(("<slot>:" + name, lo, hi, step or 1, note))
        elif rng is not None:
            out.append(("<slot>:" + name, rng[0], rng[1], 1, note))
    out.append(("combi:<a>:<b>", 0, 0xffff, 1,
                "pair combination; combi:<a>:all sets a slot's pairs"))
    out.append(("<staff>:abil.<n>", STAFF_ABIL_RANGE[0], STAFF_ABIL_RANGE[1], 1,
                "staff ability; abil.all sets all"))
    out.append(("<mstaff>:dissat.<kind>", 0, 0xffff, 1,
                "dissatisfaction, managers and coaches"))
    for name in ("pop_supporters", "pop_players"):
        out.append(("<mstaff>:" + name, 0, 0xffff, 1, "popularity, managers and coaches"))
    out.append(("club:<team>:friendship", 0, 100, 1, "another club's friendship"))
    out.append(("club:<team>:rank", 0, CLUB_RANK_MAX, 1, "another club's rank"))
    out.append(("cand:<list>:<k>:turns", CAND_TURNS[0], CAND_TURNS[1], 1,
                "turns a candidate stays listed (players, youth, managers, coaches, scouts)"))
    if s is None or s.edit_player() is not None:
        # The edit player (edit:name=<text> sets the name, 1-19 characters).
        seen = set()
        for key, _, _, lo, hi, fname in edit_fields():
            if fname == "ability":
                key = "edit:ability.<n>"
            elif "." in key:
                key = "edit:%s.<i>" % fname
            if key in seen:
                continue
            seen.add(key)
            out.append((key, lo, hi, 1, "edit player, PlPbase %s%s" % (
                fname, "; edit:ability.all sets all 64" if fname == "ability" else "")))
    return out


SPEC_PATTERNS = {"<slot>": r"(?:\d+|y\d+)", "<ability>": r"(?:\d+|all)", "<a>": r"\d+",
                 "<b>": r"(?:\d+|all)", "<staff>": r"(?:manager|ymanager|coach\d|scout\d)",
                 "<mstaff>": r"(?:manager|ymanager|coach\d)", "<n>": r"(?:\d+|all)",
                 "<kind>": r"\d+", "<team>": r"\d+", "<i>": r"\d+",
                 "<list>": r"(?:players|youth|managers|coaches|scouts)", "<k>": r"\d+"}


def edit_range(s, key):
    """(low, high, step, note) of edit_spec(s) for a concrete key, such
    as 3:fatigue, y0:12, combi:3:all or coach0:abil.5."""
    import re
    for template, lo, hi, step, note in edit_spec(s):
        pattern = re.escape(template)
        for ph, rx in SPEC_PATTERNS.items():
            pattern = pattern.replace(re.escape(ph), rx)
        if re.fullmatch(pattern, key):
            return lo, hi, step, note
    raise KeyError(key)


def spec_keys(s, key):
    """Concrete keys of the save `s` for a spec key with placeholders."""
    squad = [label for label, _ in s.squad()]
    filled = [x for x in squad if x.isdigit()]
    staff, mstaff = [], []
    for label, _, _, st in s.staff_labels():
        staff.append(label)
        if st["kind"] == "M":
            mstaff.append(label)
    subs = {"<slot>": filled[:1] + [x for x in squad if x.startswith("y")][:1],
            "<ability>": ["0", str(ABIL_COUNT - 1)], "<a>": filled[:1], "<b>": filled[1:2],
            "<staff>": staff, "<mstaff>": mstaff, "<n>": ["0"], "<kind>": ["0", "4"],
            "<team>": ["3"], "<i>": ["0"]}
    if "<list>" in key:
        # The first listed candidate of the save, if any.
        for name, _, rows in s.candidates():
            if rows:
                return [key.replace("<list>", name).replace("<k>", str(rows[0]["k"]))]
        return []
    keys = [key]
    for ph, values in subs.items():
        if ph in key:
            keys = [k.replace(ph, v) for k in keys for v in values]
    return keys


def cmd_spec(game, path=None):
    """Print edit_spec; with a save, also apply each range's ends and the
    values just outside them through apply_assigns: the ends must be
    accepted and the outside values refused."""
    s = Save(game, path) if path else None
    original = bytes(s.blocks) if s else None
    for key, lo, hi, step, note in edit_spec(s):
        line = "%-26s %10s - %-10s%s  %s" % (key, "?" if lo is None else lo,
                                            "?" if hi is None else hi,
                                            "  step %d" % step if step > 1 else "", note)
        problems = []
        if s is not None:
            keys = spec_keys(s, key)
            if not keys:
                problems.append("nothing in this save to try it on")
            for k in keys:
                for v, ok in ((lo, True), (hi, True), (lo - step, False), (hi + step, False)):
                    s.blocks[:] = original
                    try:
                        apply_assigns(s, ["%s=%d" % (k, v)])
                        took = True
                    except ValueError:
                        took = False
                    if took != ok:
                        problems.append("%s=%d %s" % (k, v, "refused" if ok else "accepted"))
            s.blocks[:] = original
        print(line + ("  !! " + "; ".join(problems) if problems else ""))


# MC::CFcEuroIF::initialize (0x12ad38) picks the memory-card name for each
# eCATEGORY: 0 game saves ("-G" + %03d), 1 VS data ("-C"), 2
# "BESLES-54153FASYS" (Virtua Pro Football's save). patch_disc.py
# --mod-saves moves a modded disc's career saves to "-F" (LMASTER full) or
# "-M" (max; "-R" for a randomized disc) and its VS data to "-V" (patch_disc.mod_saves); discs built
# before 2026-10-27 used "-M" and "-D". `rename` copies a save between them.
# The Japanese release names them BISLPM-66316-G and -C.
CAREER_LETTERS, VS_LETTERS = "GFMR", "CVD"       # the first of each is the retail game's
SAVE_NAME = r"(BESLES-54151-|BISLPM-66316-)([GFMRCVD])(\d*)"
# MC::CFcEuroIF::setNo (0x12aea0) takes slots 0-100 (0x65 and up become 0).
SLOT_MAX = 100


def save_name(folder):
    """The (prefix, letter, slot digits) of a save folder's name."""
    import re
    name = os.path.basename(os.path.normpath(folder))
    m = re.fullmatch(SAVE_NAME, name)
    if not m:
        raise ValueError("expected a BESLES-54151- or BISLPM-66316-G/F/M/R/C/V/Dnnn folder, got %s"
                         % name)
    return m.groups()


def free_slot(card, letter="G", prefix="BESLES-54151-"):
    """The lowest game save slot 0-SLOT_MAX with no folder on the card."""
    for n in range(SLOT_MAX + 1):
        if not os.path.exists(os.path.join(card, "%s%s%03d" % (prefix, letter, n))):
            return n
    raise ValueError("no free %s slot on %s (0-%d are taken)" % (letter, card, SLOT_MAX))


def copy_save(src, dst):
    """Copy the save folder src to the folder dst, main file included. The
    game opens <folder>/<folder>, so both names change. PCSX2 folder memory
    cards also keep the name in _pcsx2_meta_directory (+0x40) and
    _pcsx2_index. Raises ValueError when dst exists."""
    import shutil
    src = os.path.normpath(src)
    old, new = os.path.basename(src), os.path.basename(os.path.normpath(dst))
    if os.path.exists(dst):
        raise ValueError("%s already exists" % dst)
    shutil.copytree(src, dst)
    if os.path.exists(os.path.join(dst, old)):
        os.rename(os.path.join(dst, old), os.path.join(dst, new))
    meta = os.path.join(dst, "_pcsx2_meta_directory")
    if os.path.exists(meta):
        with open(meta, "r+b") as f:
            f.seek(0x40)
            if f.read(32).split(b"\0")[0] == old.encode():
                f.seek(0x40)
                f.write(new.encode().ljust(32, b"\0"))
    index = os.path.join(dst, "_pcsx2_index")
    if os.path.exists(index):
        with open(index, encoding="latin1") as f:
            text = f.read()
        with open(index, "w", encoding="latin1", newline="") as f:
            f.write(text.replace(old + ":", new + ":"))


def rename_letter(letter, to=None):
    """The letter `rename` gives a save of `letter`: `to`, of the same kind
    (career or VS), or by default the retail game's for a modded disc's
    save, V for retail VS data, and for a retail career the letter `to`
    must name (F for LMASTER full, M for max)."""
    kind = CAREER_LETTERS if letter in CAREER_LETTERS else VS_LETTERS
    if to is None:
        if letter != kind[0]:
            return kind[0]
        if kind == VS_LETTERS:
            return "V"
        raise ValueError("a retail career save goes to F (LMASTER full) or M (LMASTER max); "
                         "give the letter")
    to = to.upper()
    if to not in kind or to == letter:
        raise ValueError("a -%s save can go to %s" % (letter, ", ".join(
            "-" + k for k in kind if k != letter)))
    return to


def cmd_rename(src, parent, to=None):
    """Copy a save folder between the original game's names and a modded
    disc's (patch_disc.py --mod-saves): BESLES-54151-G003 becomes
    <parent>/BESLES-54151-F003 (or M003) and back, -C and -V likewise;
    rename_letter says which letter."""
    try:
        prefix, letter, digits = save_name(src)
        dst = os.path.join(parent, prefix + rename_letter(letter, to) + digits)
        copy_save(src, dst)
    except ValueError as e:
        raise SystemExit(str(e))
    print("%s -> %s" % (os.path.normpath(src), dst))


def cmd_copy(src, slot=None):
    """Copy a game save to another slot on the same card: the next free one,
    or `slot`. The letter (-G, or a modded disc's -F or -M) stays."""
    try:
        prefix, letter, _ = save_name(src)
        if letter not in CAREER_LETTERS:
            raise ValueError("only career saves (-G, -F, -M, -R) have slots")
        card = os.path.dirname(os.path.normpath(src))
        n = free_slot(card, letter, prefix) if slot is None else slot
        if not 0 <= n <= SLOT_MAX:
            raise ValueError("slot %d is outside 0-%d" % (n, SLOT_MAX))
        dst = os.path.join(card, "%s%s%03d" % (prefix, letter, n))
        copy_save(src, dst)
    except ValueError as e:
        raise SystemExit(str(e))
    print("%s -> %s" % (os.path.normpath(src), dst))


def cmd_fields(game, rounds):
    """Record the field list afresh, check it against the game code, cache it."""
    fields = Fields.trace(game)
    print("recorded %d fields, %d bits" % (len(fields), fields.bits))
    widths = {}
    for n in fields.n:
        widths[n] = widths.get(n, 0) + 1
    print("  bits per field: " + ", ".join("%d x%d" % (n, c) for n, c in sorted(widths.items())))
    print("  signed fields: %d" % sum(fields.signed))
    covered = sum(fields.width)
    print("  bytes stored: %d of %d in the blocks" % (covered, game.offsets[-1]))
    fields.check(game, rounds)
    print("matches the game code on %d random stream%s and block set%s" % (
        rounds, "" if rounds == 1 else "s", "" if rounds == 1 else "s"))
    fields.save(Fields.path(game))


def cmd_blocks(game):
    print("layout CRC %#06x" % game.crc)
    for i, s in enumerate(game.sizes):
        print("  block %d  offset %#08x  size %#07x (%d)" % (i, game.offsets[i], s, s))
    print("  total %d bytes" % game.offsets[-1])


def _opt(args, flag, default=None):
    if flag in args:
        i = args.index(flag)
        value = args[i + 1]
        del args[i:i + 2]
        return value
    return default


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    cmd, args = argv[1], argv[2:]
    iso = _opt(args, "--iso", "ISO")
    dat = _opt(args, "--dat")
    if cmd == "rename" and len(args) in (2, 3):
        cmd_rename(*args)
        return 0
    if cmd == "copy" and len(args) in (1, 2):
        cmd_copy(args[0], int(args[1]) if len(args) == 2 else None)
        return 0
    import gamever
    try:
        game = Game(os.path.join(iso, "DLL", "SAVEPRG.REL"), gamever.exe_path(iso), dat)
    except (ValueError, OSError) as e:
        raise SystemExit("%s: %s" % (iso, e))
    # A command on one save reads it with the code of the layout it was saved
    # in: the retail one, or LMASTER full and max's bigger save (Game.for_save).
    if cmd in ("decode", "convert", "candidates", "editplayer", "finances", "show", "staff",
               "clubs", "combi", "player", "spec", "set") and args:
        game = game.for_save(args[0])
    if cmd == "info" and args:
        cmd_info(game, args)
    elif cmd == "decode" and len(args) == 2:
        cmd_decode(game, *args)
    elif cmd == "encode" and len(args) == 3:
        cmd_encode(game, *args)
    elif cmd == "convert" and len(args) == 3:
        cmd_convert(game, *args)
    elif cmd == "roundtrip" and args:
        return cmd_roundtrip(game, args)
    elif cmd == "candidates" and len(args) == 1:
        cmd_candidates(game, args[0])
    elif cmd == "editplayer" and len(args) == 1:
        cmd_editplayer(game, args[0])
    elif cmd == "finances" and len(args) == 1:
        cmd_finances(game, args[0])
    elif cmd == "show" and len(args) == 1:
        cmd_show(game, args[0])
    elif cmd == "staff" and len(args) == 1:
        cmd_staff(game, args[0])
    elif cmd == "clubs" and len(args) >= 1:
        cmd_clubs(game, args[0], [int(a, 0) for a in args[1:]])
    elif cmd == "combi" and len(args) >= 1:
        cmd_combi(game, args[0], [int(a) for a in args[1:]])
    elif cmd == "player" and len(args) == 2:
        cmd_player(game, args[0], args[1])
    elif cmd == "spec" and len(args) <= 1:
        cmd_spec(game, args[0] if args else None)
    elif cmd == "set" and len(args) >= 3:
        cmd_set(game, args[0], args[1], args[2:])
    elif cmd == "fields" and len(args) <= 1:
        cmd_fields(game, int(args[0]) if args else 1)
    elif cmd == "blocks" and not args:
        cmd_blocks(game)
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
