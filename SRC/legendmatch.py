# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Legend names with accents: the checks behind `patch_disc.py --mod
legend-accents` (LMASTER classic and up, the players group; Nexxus's
request, 2026-12-13), for Let's Make a Soccer Team! (PS2). See
DOC/PLAYER_EDITOR.md#how-a-name-is-matched.

Player Edit's legend check (YRSTPRG.REL 0x1acd0) copies the name typed,
lower-cases it with CSE_FONT_UTIL::ChangeSmallLetter (SLES 0x1224a0, called
at 0x1ad4c), which changes only A-Z (bytes 0x41-0x5a get bit 0x20), and
strcmps it with the legends' strings, 2000:9000-9299. So an accented capital
(cp850 0x80 and up) stays as typed, and a legend whose string holds an
accented letter matched only when that letter was typed small.

The switch turns `move $s3, $s0` at YRSTPRG.REL 0x1ad54 (after the call)
into a jal to a routine in the LMASTER code segment that turns each of the
keyboard's accented capitals in the lower-cased name into its small letter
(a table of cp850 pairs), then does the `move` it replaced. The Japanese
release matches names in kana (plMisc_HanZenKana), so the switch leaves it
alone.

Usage:
    python legendmatch.py info     <ISO dir> [retail ISO dir]   # the hook's state; !! on a problem
    python legendmatch.py selftest                              # run the switch's machine code against fold()

<ISO dir> is ISO/. To read a built disc, extract it (extract_disc.py extract
<disc> <dir>) and give the retail ISO/ as [retail ISO dir]: the hook's
address is found in the retail file, and the word is read from the built one.
"""
import os
import random
import struct
import sys

S4 = 20                             # $s4: set in the hook's delay slot; the routine must keep it

# The name keyboard's letters (DOC/PLAYER_EDITOR.md#how-a-name-is-matched; Nexxus's
# screenshots, 2026-12-13): Normal, Special, then Symbol and SPACE.
KEYBOARD = ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz."
            "ÁÉÍÓÚÀÈÌÒÙÂÊÎÔÛÄÏÖÜÑáéíóúàèìòùâêîôûäïöüñßÇç"
            "0123456789/-+=_~¦^!?#%()<>[]{}@,.:;Ñ'\"&*£€$\\¡¿º ")


def encode(text):
    """The game's European bytes for `text`: cp850, but the euro sign is 0xb3 (fontmod.CHARS)."""
    return b"".join(b"\xb3" if ch == "€" else ch.encode("cp850") for ch in text)


def change_small_letter(raw):
    """CSE_FONT_UTIL::ChangeSmallLetter, as the retail code does it: A-Z only."""
    return bytes(b | 0x20 if 0x41 <= b <= 0x5A else b for b in raw)


def fold(raw):
    """What the legend check compares with the switch: A-Z and the keyboard's accented capitals
    in small letters."""
    import patch_disc as pd
    small = {c.encode("cp850")[0]: c.lower().encode("cp850")[0] for c in pd.LEGEND_ACCENTS}
    return bytes(small.get(b, b) for b in change_small_letter(raw))


def cmd_info(iso, retail=None):
    import gamever
    import patch_disc as pd
    if gamever.exe_name(iso) != gamever.PAL_EXE:
        print("legend-accents: the Japanese release matches names in kana; nothing to check")
        return 0
    rel = os.path.join(iso, "DLL", "YRSTPRG.REL")
    data = open(rel, "rb").read()
    ref = rel if retail is None else os.path.join(retail, "DLL", "YRSTPRG.REL")
    try:
        at = gamever.at(ref, pd.LEGEND_FOLD_HOOK, 0x10)
    except ValueError as e:
        print("  !! can't place the hook: %s; for a built disc, give the retail ISO dir too" % e)
        return 1
    held = struct.unpack_from("<I", data, at)[0]
    call = struct.unpack_from("<I", data, at - 8)[0]
    note = "" if call >> 26 == 3 else "  !! no jal two words before (ChangeSmallLetter's call)"
    print("ChangeSmallLetter's call at 0x%x: %08x%s" % (at - 8, call, note))
    state = {pd.LEGEND_FOLD_HOOK_OLD: "retail", pd.jal(pd.LEGEND_FOLD): "legend-accents"}.get(held)
    bad = bool(note)
    if state == "legend-accents":
        exe = os.path.join(iso, gamever.PAL_EXE)
        blob = open(exe, "rb").read()
        code = pd.words(*pd.legend_fold_words())
        table = pd.legend_fold_table()
        off = pd.CAVE_FILE + pd.LEGEND_FOLD - pd.CAVE
        toff = pd.CAVE_FILE + pd.LEGEND_FOLD_TABLE - pd.CAVE
        if blob[off:off + len(code)] != code or blob[toff:toff + len(table)] != table:
            bad = True
            state += "  !! the code segment doesn't hold the routine and its table"
    elif state is None:
        bad = True
        state = "%08x  !! neither retail nor legend-accents" % held
    print("the hook at 0x%x: %s" % (at, state))
    print("%d accented capitals folded: %s" % (len(pd.LEGEND_ACCENTS),
                                              " ".join("%02x>%02x" % (c.encode("cp850")[0],
                                                                       c.lower().encode("cp850")[0])
                                                       for c in pd.LEGEND_ACCENTS)))
    return 1 if bad else 0


def cmd_selftest():
    """Run the routine on cluberas.emulate over every byte alone, the keyboard's letters in
    names of 1-19 characters, and an empty name, against fold()."""
    import cluberas
    import patch_disc as pd
    code = pd.legend_fold_words()
    table = pd.legend_fold_table()
    rng = random.Random(2026)
    names = [b""] + [bytes([b]) for b in range(1, 256)]
    names += [encode("luís a. cardoso"), encode("LUÍS A. CARDOSO"),
              encode("LuÍs A. CaRdOsO")]
    for _ in range(400):
        n = rng.randint(1, 19)
        names.append(encode("".join(rng.choice(KEYBOARD) for _ in range(n))))
    runs = bad = 0
    buf = 0x1F10050
    for name in names:
        typed = change_small_letter(name)           # what ChangeSmallLetter left at $s0
        mem = {pd.LEGEND_FOLD_TABLE + i: b for i, b in enumerate(table)}
        mem.update({buf + i: b for i, b in enumerate(typed + b"\0")})
        kind, target, reg = cluberas.emulate(
            code, pd.LEGEND_FOLD,
            {pd.S0: buf, pd.S3: 0x5A5A5A5A, S4: 0, pd.SP: 0x1F00000, pd.RA: 0x1AD5C},
            mem, {}, limit=40 + 120 * len(name))
        got = bytes(mem.get(buf + i, 0) for i in range(len(name) + 1))
        runs += 1
        if (kind, target) != ("jr", 0x1AD5C) or got != fold(name) + b"\0" or reg[pd.S3] != buf \
                or reg[pd.S0] != buf or reg[S4] != 0 or reg[pd.SP] != 0x1F00000:
            bad += 1
            if bad <= 5:
                print("%r: got %r, want %r (%s %#x)" % (name, got, fold(name) + b"\0", kind, target))
    print("selftest: %d names%s" % (runs, "  !! %d wrong" % bad if bad else ""))
    return 1 if bad else 0


def main(argv):
    cmds = {"info": (cmd_info, 1, 2), "selftest": (cmd_selftest, 0, 0)}
    if len(argv) < 2 or argv[1] not in cmds or not cmds[argv[1]][1] <= len(argv) - 2 <= cmds[argv[1]][2]:
        print(__doc__)
        return 1
    return cmds[argv[1]][0](*argv[2:])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
