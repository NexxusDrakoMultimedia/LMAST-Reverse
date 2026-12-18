# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Symbol recovery + MIPS disassembler for SLES_541.51 (PS2).

The executable has no .symtab, but .sndata holds a runtime export table
used to link the DLL/*.REL overlays: 12-byte entries
{u32 name_ptr, u32 address, u32 hash} with mangled GCC 2.x names. This
script scans for those entries (name pointer into .sndata at the start
of a string, address inside .text) and uses them to label a capstone
disassembly.

Calls into the overlays are `jal 0` in the file. The same table is a full
symbol table (imports included), and a relocation table just before it
lists every site the loader patches: {u32 site, u32 sym << 8 | type,
u32 addend}. The disassembly labels those sites with the import's name
(see DOC/SNR2_FORMAT.md).

Note: capstone has no R5900 mode, so a few EE-specific opcodes (lq/sq,
MMI) are shown as unrelated MSA/DSP instructions (e.g. `addu.qb`,
`aver_u.h`). Treat those as 128-bit stack saves/loads.

Requires: pip install capstone (only for `dis` and `addr`)

Usage:
    python sles_disasm.py <SLES_541.51> syms   <substring> ...   # list matching symbols
    python sles_disasm.py <SLES_541.51> dis    <substring> ...   # disassemble matching functions
    python sles_disasm.py <SLES_541.51> addr   <hex_addr> [n]    # disassemble n instructions at address
    python sles_disasm.py <SLES_541.51> relocs [substring ...]   # sites patched to overlay imports
    python sles_disasm.py <SLES_541.51> fields [substring ...]   # the developers' field names
    python sles_disasm.py <SLES_541.51> callers <name | hex_addr> ...  # every call and reference
    python sles_disasm.py <SLES_541.51> ghidra <outdir>              # the names for Ghidra (.tsv)

`callers` lists, for a function in .text, every jal and j to it, every
lui/addiu (or ori) pair that loads its address, every data word that
holds it, and every relocation to its name in the overlays (the DLL/
folder beside the executable). Each site in the executable is named by
the function it sits in. A function starts at a symbol, a jal target or
a prologue (addiu $sp, $sp, -n), so a site past an unnamed start is
shown as "unnamed <start>", not as the symbol below it. A name given
exactly is that symbol; otherwise every symbol containing the text.

`fields` lists the field table of the developers' structure editor
(PwkEdit): each member's offset, original name, size, range and count,
one structure per block. See DOC/PBDATA_FORMAT.md#the-developers-field-names.
"""
import bisect
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snr2 import name_hash  # noqa: E402


class Elf:
    """A loaded ELF image: self.data is the whole file, self.segments the
    PT_LOAD (address, file offset, size) triples that v2f / f2v convert
    between, and self.sections {name: (address, size)}."""

    def __init__(self, path):
        with open(path, "rb") as f:
            self.data = f.read()
        d = self.data
        if d[:4] != b"\x7fELF":
            raise ValueError("not an ELF file")
        phoff, shoff = struct.unpack_from("<II", d, 0x1C)
        phentsize, phnum, shentsize, shnum, shstrndx = struct.unpack_from("<HHHHH", d, 0x2A)
        self.segments = []
        for i in range(phnum):
            p_type, p_off, p_vaddr, _, p_filesz = struct.unpack_from("<5I", d, phoff + i * phentsize)
            if p_type == 1:  # PT_LOAD
                self.segments.append((p_vaddr, p_off, p_filesz))
        raw = [struct.unpack_from("<10I", d, shoff + i * shentsize) for i in range(shnum)]
        strtab_off = raw[shstrndx][4]
        self.sections = {}
        for sh in raw:
            name_end = d.index(b"\0", strtab_off + sh[0])
            name = d[strtab_off + sh[0]:name_end].decode("latin1")
            self.sections[name] = (sh[3], sh[5])  # (addr, size)

    def v2f(self, vaddr):
        for va, off, size in self.segments:
            if va <= vaddr < va + size:
                return vaddr - va + off
        return None

    def f2v(self, off):
        for va, seg_off, size in self.segments:
            if seg_off <= off < seg_off + size:
                return off - seg_off + va
        return None

    def cstr(self, vaddr, limit=512):
        o = self.v2f(vaddr)
        if o is None:
            return None
        e = self.data.find(b"\0", o, o + limit)
        return self.data[o:e].decode("latin1") if e > o else None


def recover_symbols(elf):
    """Return {name: address} from the .sndata export table. An entry is
    a pointer into .sndata at the first character of a printable string
    (the byte before it is NUL), followed by a word-aligned .text address."""
    d = elf.data
    sn_lo, sn_size = elf.sections[".sndata"]
    tx_lo, tx_size = elf.sections[".text"]
    sn_hi, tx_hi = sn_lo + sn_size, tx_lo + tx_size
    words = struct.unpack_from("<%dI" % (len(d) // 4 - 1), d, 0)
    syms = {}
    for i in range(len(words) - 1):
        n, a = words[i], words[i + 1]
        if sn_lo <= n < sn_hi and tx_lo <= a < tx_hi and a % 4 == 0:
            o = elf.v2f(n)
            if o and d[o - 1] == 0 and 32 < d[o] < 127:
                s = elf.cstr(n)
                if s and len(s) > 2 and all(32 < ord(c) < 127 for c in s):
                    syms[s] = a
    return syms


FIELD_ROW = 0x2C


def edit_fields(elf):
    """The developers' field table for PwkEdit (pwkEdit_CallPwkEdit): rows
    of 0x2c bytes {u32 offset, u32 kind, u32 name, u32 setter, u32 getter,
    s32 min, s32 max, u32, u32 count, ...} naming the members of most of
    the game's structures. Kind's low half is the member's size; its top
    half is 0xffff for a number, 0xfffe for a string, or for a member
    that is itself a structure, that structure's number (such members
    have no setter or getter, and their names start with "_"). Found by
    that pattern, not by address, so it works on any build. Returns
    [(row address, offset, size, type, name, min, max, count)], type
    None for a number or string."""
    d = elf.data
    tx_lo, tx_size = elf.sections[".text"]

    def code(v):
        return v == 0 or tx_lo <= v < tx_lo + tx_size

    def is_row(w, name):
        kind, size = w[1] >> 16, w[1] & 0xFFFF
        if not (name and all(c.isalnum() or c == "_" for c in name)):
            return False
        if kind in (0xFFFF, 0xFFFE):
            return size in (1, 2, 4, 8) and code(w[3]) and code(w[4])
        return kind < 0x200 and 0 < size and w[3] == w[4] == 0 and name[0] == "_"

    rows = []
    for va, off, size in elf.segments:
        a = va
        while a + FIELD_ROW <= va + size:
            if tx_lo <= a < tx_lo + tx_size:
                a = tx_lo + tx_size
                continue
            w = struct.unpack_from("<9I", d, off + a - va)
            name = elf.cstr(w[2], 64) if elf.v2f(w[2]) is not None else None
            if is_row(w, name):
                mn, mx = struct.unpack("<ii", struct.pack("<II", w[5], w[6]))
                kind = w[1] >> 16
                rows.append((a, w[0], w[1] & 0xFFFF, None if kind >= 0xFFFE else kind,
                             name, mn, mx, w[8]))
                a += FIELD_ROW
            else:
                a += 4
    return rows


SYM_KINDS = {1: "import", 2: "export", 3: "weak", 4: "abs"}
R_32, R_26, R_HI16, R_LO16 = 2, 4, 5, 6
REL_TYPES = {R_32: "WORD", R_26: "J26", R_HI16: "HI16", R_LO16: "LO16"}


class Links:
    """The .sndata symbol table and the relocation table before it.

    symbols[i] = (name, value, kind); symbol 0 is null. relocs maps each
    patched site to (type, symbol index, addend)."""

    def __init__(self, elf):
        self.symbols, self.relocs = [], {}
        self.symtab_addr = self.reloc_addr = None
        start = self._find_symtab(elf)
        if start is None:
            return
        d = elf.data
        o = elf.v2f(start)
        while True:
            name_ptr, value, hk = struct.unpack_from("<3I", d, o + 12 * len(self.symbols))
            if self.symbols and not self._valid(elf, name_ptr, hk):
                break
            name = elf.cstr(name_ptr) if self.symbols else ""
            self.symbols.append((name, value, hk >> 16))
        # Walk back over {site, sym << 8 | type, addend} while they make sense.
        o -= 12
        while o >= 0:
            site, info, addend = struct.unpack_from("<3I", d, o)
            t, s = info & 0xFF, info >> 8
            if t not in REL_TYPES or not 0 < s < len(self.symbols) or elf.v2f(site) is None:
                break
            self.relocs[site] = (t, s, addend)
            o -= 12
        self.symtab_addr = start
        self.reloc_addr = elf.f2v(o + 12)

    @staticmethod
    def _valid(elf, name_ptr, hk):
        s = elf.cstr(name_ptr, 1024)
        return bool(s) and name_hash(s) == (hk & 0xFFFF)

    def _find_symtab(self, elf):
        """Start of the longest run of hash-valid 12-byte entries in
        .sndata, minus one entry for the null symbol 0."""
        lo, size = elf.sections[".sndata"]
        d, base = elf.data, elf.v2f(lo)
        words = struct.unpack_from("<%dI" % (size // 4), d, base)
        best, i = (0, None), 0
        while i + 2 < len(words):
            if lo <= words[i] < lo + size and self._valid(elf, words[i], words[i + 2]):
                j = i
                while j + 2 < len(words) and lo <= words[j] < lo + size \
                        and self._valid(elf, words[j], words[j + 2]):
                    j += 3
                if (j - i) // 3 > best[0]:
                    best = ((j - i) // 3, lo + 4 * i - 12)
                i = j
            else:
                i += 1
        return best[1]

    def label(self, site):
        """'name' / 'name+0x10' for a relocated site, else None."""
        r = self.relocs.get(site)
        if r is None:
            return None
        t, s, addend = r
        name = self.symbols[s][0]
        return name + ("+%#x" % addend if addend else "")


_GPR = ["zero", "at", "v0", "v1", "a0", "a1", "a2", "a3", "t0", "t1", "t2", "t3",
        "t4", "t5", "t6", "t7", "s0", "s1", "s2", "s3", "s4", "s5", "s6", "s7",
        "t8", "t9", "k0", "k1", "gp", "sp", "fp", "ra"]


class _RawInsn:
    """Stand-in for a capstone insn capstone couldn't decode."""

    def __init__(self, address, word):
        self.address = address
        op, rs, rt = word >> 26, (word >> 21) & 31, (word >> 16) & 31
        if op in (0x1E, 0x1F):  # R5900 lq / sq
            imm = word & 0xFFFF
            imm -= 0x10000 if imm & 0x8000 else 0
            self.mnemonic = "lq" if op == 0x1E else "sq"
            self.op_str = "$%s, %s($%s)" % (_GPR[rt], hex(imm), _GPR[rs])
        else:
            self.mnemonic, self.op_str = ".word", "%#010x" % word


class Disassembler:
    """Capstone MIPS64 disassembly of the executable. A jal or j target is
    named from the recovered symbols. A relocated site (an overlay call or
    a hi/lo pair) is named from `links` instead, since the file holds a
    placeholder there."""

    def __init__(self, elf, syms, links=None):
        from capstone import Cs, CS_ARCH_MIPS, CS_MODE_MIPS64, CS_MODE_LITTLE_ENDIAN
        self.elf = elf
        self.links = links
        self.md = Cs(CS_ARCH_MIPS, CS_MODE_MIPS64 | CS_MODE_LITTLE_ENDIAN)
        self.by_addr = {}
        for name, addr in syms.items():
            self.by_addr.setdefault(addr, name)

    def _insns(self, addr, count):
        """Decode one word at a time so an opcode capstone rejects doesn't
        end the listing. A rejected lq/sq is decoded by hand and any other
        rejected word is shown as .word. (Capstone decodes some lq/sq as DSP
        instructions instead, see the note at the top.)"""
        o = self.elf.v2f(addr)
        for k in range(count):
            a, w = addr + k * 4, self.elf.data[o + k * 4:o + k * 4 + 4]
            if len(w) < 4:
                return
            got = list(self.md.disasm(w, a, 1))
            yield got[0] if got else _RawInsn(a, struct.unpack("<I", w)[0])

    def _fmt(self, i):
        ops = i.op_str
        # A relocated site is patched at load time; its name beats the
        # placeholder operand (`jal 0`, `lui $x, 0`).
        label = self.links.label(i.address) if self.links else None
        if i.mnemonic in ("jal", "j"):
            ops += " <%s>" % (label or self.by_addr.get(int(ops, 16), "?"))
            label = None
        line = "  %08x: %-8s %s" % (i.address, i.mnemonic, ops)
        if label:
            t = self.links.relocs[i.address][0]
            note = {R_HI16: "%%hi(%s)", R_LO16: "%%lo(%s)"}.get(t, "%s") % label
            line = "%-50s ; %s" % (line, note)
        return line

    def function(self, addr, max_insns=400):
        """Disassemble until `jr $ra` plus its delay slot."""
        for i in self._insns(addr, max_insns):
            print(self._fmt(i))
            if i.mnemonic == "jr" and "ra" in i.op_str:
                for slot in self._insns(i.address + 4, 1):
                    print(self._fmt(slot))
                break

    def range(self, addr, count):
        for i in self._insns(addr, count):
            print(self._fmt(i))


OP_J, OP_JAL, OP_ADDIU, OP_ORI, OP_LUI = 0x02, 0x03, 0x09, 0x0D, 0x0F
PAIR_REACH = 8                      # instructions after a lui to look for its low half


class Callers:
    """Every reference in the executable to an address in its .text: the
    jal and j that reach it, the lui/addiu (or ori) pairs that load it (a
    callback or task function), and the data words that hold it (vtables,
    jump and function tables).

    Each site is named by the function it sits in. Functions start at a
    recovered symbol, a jal target or a stack-frame prologue (addiu $sp,
    $sp, -n), and a site belongs to the nearest start at or below it. A
    site whose nearest start is not a symbol is in an unnamed function,
    so it is never given the name of a symbol further down: that is what
    gave 0x24b3b8 the wrong reader before (DOC/PBDATA_FORMAT.md#a-computer-clubs-players-in-a-match)."""

    def __init__(self, elf, syms):
        self.elf, self.syms = elf, syms
        self.tx_lo, tx_size = elf.sections[".text"]
        self.tx_hi = self.tx_lo + tx_size
        o = elf.v2f(self.tx_lo)
        self.words = struct.unpack_from("<%dI" % (tx_size // 4), elf.data, o)
        self.name = {}
        for n, a in sorted(syms.items()):
            self.name.setdefault(a, n)
        self.jumps = {}                 # site -> (mnemonic, target)
        starts = set(self.name)
        for k, w in enumerate(self.words):
            pc = self.tx_lo + 4 * k
            op = w >> 26
            if op in (OP_J, OP_JAL):
                t = ((pc + 4) & 0xF0000000) | ((w & 0x03FFFFFF) << 2)
                self.jumps[pc] = ("jal" if op == OP_JAL else "j", t)
                if op == OP_JAL and self.tx_lo <= t < self.tx_hi:
                    starts.add(t)
            elif w >> 16 == 0x27BD and w & 0x8000:
                starts.add(pc)          # addiu $sp, $sp, -n
        self.starts = sorted(starts)

    def where(self, site):
        """'name+0x10', or 'unnamed 0x24b1e8 (after name+0x2a0)'."""
        i = bisect.bisect_right(self.starts, site) - 1
        if i < 0:
            return "before .text's first function"
        f = self.starts[i]
        if f in self.name:
            return self.name[f] + ("+%#x" % (site - f) if site != f else "")
        named = [a for a in self.starts[:i] if a in self.name]
        after = " (after %s+%#x)" % (self.name[named[-1]], f - named[-1]) if named else ""
        return "unnamed %#x+%#x%s" % (f, site - f, after)

    def loads(self, addr):
        """Sites of a lui whose register gets addr from the next addiu or ori."""
        hi, lo = addr >> 16, addr & 0xFFFF
        out = []
        for k, w in enumerate(self.words):
            if w >> 26 != OP_LUI:
                continue
            reg, imm = (w >> 16) & 0x1F, w & 0xFFFF
            if imm not in (hi, (hi + 1) & 0xFFFF):
                continue
            for n in self.words[k + 1:k + 1 + PAIR_REACH]:
                op, rs, rt = n >> 26, (n >> 21) & 0x1F, (n >> 16) & 0x1F
                if op in (OP_ADDIU, OP_ORI) and rs == reg:
                    low = n & 0xFFFF
                    v = (imm << 16) + (low - 0x10000 if op == OP_ADDIU and low & 0x8000 else low)
                    if v & 0xFFFFFFFF == addr:
                        out.append(self.tx_lo + 4 * k)
                    break
                if op == OP_LUI and rt == reg:
                    break
        return out

    def pointers(self, addr):
        """(address, section) of every aligned word outside .text equal to
        addr, but the export table's own entries {name, addr, hash}."""
        d, out = self.elf.data, []
        names = {n for n, a2 in self.syms.items() if a2 == addr}
        sn_lo, sn_size = self.elf.sections[".sndata"]
        key = struct.pack("<I", addr)
        for va, off, size in self.elf.segments:
            o = d.find(key, off, off + size)
            while o >= 0:
                a = o - off + va
                export = (sn_lo <= a < sn_lo + sn_size and o >= 4
                          and self.elf.cstr(struct.unpack_from("<I", d, o - 4)[0]) in names)
                if (o - off) % 4 == 0 and not self.tx_lo <= a < self.tx_hi and not export:
                    sec = next((n for n, (s, z) in self.elf.sections.items()
                                if n and s <= a < s + z), "?")
                    out.append((a, sec))
                o = d.find(key, o + 1, off + size)
        return out

    def refs(self, addr):
        """[(site, kind, where)] for addr in the executable, in address order."""
        out = [(s, m, self.where(s)) for s, (m, t) in self.jumps.items() if t == addr]
        out += [(s, "lui", self.where(s)) for s in self.loads(addr)]
        out += [(a, "word", sec) for a, sec in self.pointers(addr)]
        return sorted(out)


def overlay_refs(dll_dir, name):
    """[(file, site, type, function start)] of every overlay relocation to
    the imported symbol `name` (DLL/*.REL); the function start is the
    nearest jal target or prologue at or below the site, as in Callers."""
    import glob
    import snr2
    out = []
    for path in sorted(glob.glob(os.path.join(dll_dir, "*.REL"))):
        m = snr2.Snr2(path)
        idx = {i for i, s in enumerate(m.syms) if s[0] == name and s[3] == snr2.SYM_IMPORT}
        if not idx:
            continue
        tg, kinds = m.targets(), dict(m.local)
        starts = {t for s, t in tg.items() if kinds.get(s) == snr2.L_J26}
        starts |= {o for o in range(0, m.h["name_off"] - 3, 4)
                   if m.word(o) >> 16 == 0x27BD and m.word(o) & 0x8000}
        starts = sorted(starts)
        for site, t, s, _ in m.ext:
            if s in idx:
                i = bisect.bisect_right(starts, site) - 1
                out.append((os.path.basename(path), site, snr2.R_NAMES.get(t, t),
                            starts[i] if i >= 0 else None))
    return out


def cmd_callers(path, elf, syms, args):
    """Every reference to each target: a hex address, an exact symbol name,
    or else every symbol containing the text."""
    c = Callers(elf, syms)
    dll_dir = os.path.join(os.path.dirname(os.path.abspath(path)), "DLL")
    for arg in args:
        try:
            targets = [(c.name.get(int(arg, 16)), int(arg, 16))]
        except ValueError:
            targets = ([(arg, syms[arg])] if arg in syms else
                       sorted((n, a) for n, a in syms.items() if arg in n))
            if not targets:
                print("no symbol matches %r" % arg)
        for name, addr in targets:
            print("\n### %s @ %#x" % (name or "(no symbol)", addr))
            refs = c.refs(addr)
            for site, kind, where in refs:
                print("  %#08x  %-4s  %s" % (site, kind, where))
            over = overlay_refs(dll_dir, name) if name and os.path.isdir(dll_dir) else []
            for f, site, t, start in over:
                func = "function %#x" % start if start is not None else "before any function"
                print("  %s %#08x  %s  %s" % (f, site, t, func))
            calls = sum(1 for _, k, _ in refs if k == "jal")
            print("  %d calls, %d other references in the executable; %d overlay relocations"
                  % (calls, len(refs) - calls, len(over)))


def cmd_ghidra(path, elf, outdir):
    """Write <outdir>/<exe>.tsv: the executable's names for Ghidra, one
    per line (kind, hex address, name, note), as SRC/ghidra/ApplySnr2.java
    reads them. Every defined symbol of the .sndata table is a `func` in
    .text and a `label` elsewhere; the imports (value 0, the overlays'
    names) have no address in the executable and are left out, and so
    are link-time values outside .text to .bss (_stack_size)."""
    links = Links(elf)
    if not links.symbols:
        raise SystemExit("%s: no .sndata symbol table found" % path)
    tx_lo, tx_size = elf.sections[".text"]
    bss_lo, bss_size = elf.sections[".bss"]
    rows, seen, outside = [], set(), 0
    for name, value, kind in links.symbols[1:]:
        if not name or not value or (name, value) in seen:
            continue
        if not tx_lo <= value < bss_lo + bss_size:
            outside += 1                          # a link-time value such as _stack_size
            continue
        seen.add((name, value))
        code = tx_lo <= value < tx_lo + tx_size and value % 4 == 0
        rows.append(("func" if code else "label", value, name, ""))
    stem = os.path.basename(path)
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, stem + ".tsv")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("# %s: the .sndata symbol table's names\n" % stem)
        for kind, addr, name, note in sorted(rows, key=lambda r: (r[1], r[0], r[2])):
            f.write("%s\t%#x\t%s\t%s\n" % (kind, addr, name, note))
    funcs = sum(1 for r in rows if r[0] == "func")
    print("%s: %d names (%d functions in .text, %d labels); left out %d imports and "
          "%d values outside the image"
          % (stem, len(rows), funcs, len(rows) - funcs,
             sum(1 for s in links.symbols[1:] if s[0] and not s[1]), outside))
    print("import the ELF with Ghidra's own loader (-processor r5900:LE:32:default), "
          "then -preScript ApplySnr2.java %s.tsv" % stem)


def main(argv):
    if len(argv) < 3 or (argv[2] not in ("relocs", "fields") and len(argv) < 4):
        print(__doc__)
        return 1
    elf = Elf(argv[1])
    syms = recover_symbols(elf)
    cmd, args = argv[2], argv[3:]
    if cmd == "syms":
        for name, addr in sorted(syms.items(), key=lambda x: x[1]):
            if any(p in name for p in args):
                print("%#x %s" % (addr, name))
    elif cmd == "dis":
        dis = Disassembler(elf, syms, Links(elf))
        for pat in args:
            for name, addr in sorted(syms.items()):
                if pat in name:
                    print("\n### %s @ %#x" % (name, addr))
                    dis.function(addr)
    elif cmd == "addr":
        count = int(args[1]) if len(args) > 1 else 64
        Disassembler(elf, syms, Links(elf)).range(int(args[0], 16), count)
    elif cmd == "fields":
        # Rows that follow each other are one structure; a gap starts the next.
        prev = None
        for a, off, size, kind, name, mn, mx, count in edit_fields(elf):
            if prev is not None and a != prev + FIELD_ROW and not args:
                print()
            prev = a
            if args and not any(p in name for p in args):
                continue
            what = "%d-%d" % (mn, mx) if kind is None else "structure %d" % kind
            print("%#x  +%#-6x %-40s size %d  %s%s" % (
                a, off, name, size, what, "  x%d" % count if count else ""))
    elif cmd == "callers":
        cmd_callers(argv[1], elf, syms, args)
    elif cmd == "ghidra":
        cmd_ghidra(argv[1], elf, args[0])
    elif cmd == "relocs":
        links = Links(elf)
        if not links.symbols:
            raise SystemExit("%s: no .sndata symbol table found" % argv[1])
        by_addr = sorted((a, n) for n, a in syms.items())
        starts = [a for a, _ in by_addr]
        print("symbols @%#x: %d, relocations @%#x: %d" % (
            links.symtab_addr, len(links.symbols), links.reloc_addr, len(links.relocs)))
        for site, (t, s, addend) in sorted(links.relocs.items()):
            name, _, kind = links.symbols[s]
            if args and not any(p in name for p in args):
                continue
            j = bisect.bisect_right(starts, site) - 1
            where = "%s+%#x" % (by_addr[j][1], site - by_addr[j][0]) if j >= 0 and t != R_32 else ""
            print("%#08x %-4s %-6s %s  %s" % (
                site, REL_TYPES[t], SYM_KINDS.get(kind, kind), links.label(site), where))
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
