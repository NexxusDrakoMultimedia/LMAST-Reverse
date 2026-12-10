# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""A modern face for the game's main font (both releases).

The game draws all text of the languages 1-6 from FONT_20_A, a 256x256
picture, through glyph records in the executable (font 0: rectangle,
advance, 26 rows tall). This tool draws a TrueType face (Roboto Condensed
is the one it is tuned for) into that picture and rewrites the 214 records
to the new rectangles and widths, so the text keeps the game's own layout
code and the glyphs get the face's own proportional spacing. The two small
8x8 pixel fonts stay as they are. DOC/FONT_FORMAT.md has the format and
the rules a replacement face must keep; DOC/LMASTER_MOD.md#modern-font has
the switch.

What it does, glyph by glyph:
  * the character a record draws comes from the game's own character list
    (cp850, with the few bytes the game draws differently);
  * the face is drawn four times too large and reduced, for smooth edges,
    in white, with the 16 alpha levels of the picture's own palette;
  * the baseline sits at one row for every glyph; an accented capital
    keeps its letter at full height and only its mark is pressed into
    the rows above, and any other glyph that would leave rows 2-23 (long
    descenders) is squeezed vertically, only as much as it needs;
  * the picture keeps a blank margin around every rectangle: ink only in
    rows 2-23, and neighbours in a row share a blank column where both
    edges carry ink. The game filters bilinearly and reads the texel just
    outside a rectangle's edge; ink there would show as stray pixels in
    the neighbouring glyph. `info` reports any rectangle that has some;
  * the width is the face's advance rounded to whole pixels (widened when
    ink reaches past it), because a glyph's advance is its rectangle's
    width;
  * the pad buttons, the euro sign with a small s and the blank
    placeholders keep the game's own pictures (the face has no such
    shapes); the 17 empty records all point at one blank cell.

The Japanese release (an <exe> of the Japanese build, its 0SYSTEM folder) draws its
text from fixed cells with no records: FONT_ASCII (11 x 26, advance 10) and FONT_KANJI
(20 x 26, two planes of four levels in one 4-bit picture; DOC/FONT_FORMAT.md). There
every cell is redrawn in place: Latin, Greek and Cyrillic in <font.ttf>, everything else
in the Japanese face (--cjk, Noto Sans JP), its em box fitted to the retail kanji's ink
box; a voiced half-width katakana keeps its letter and sets its mark small in the top
right corner; the cells the game drew as other signs (the euro and pound signs in the
dakuten cells) take those signs, and the boxed pound sign and the two cells of a sign the
Japanese face lacks keep the game's art. Every cell's ring (row 0, row 25, its edge
columns) stays blank.

Usage:
    python fontmod.py info    <exe> <0SYSTEM dir> <font.ttf> [options] [--cjk <font.ttf>]
    python fontmod.py preview <exe> <0SYSTEM dir> <font.ttf> <out.png> [options] [--cjk <font.ttf>]
    python fontmod.py render  <exe> <0SYSTEM dir> <font.ttf> <out dir> [options] [--cjk <font.ttf>]

Options (each takes a value): --size N (default 24, the face's pixel
size), --weight N (default 450, for a variable face's weight axis),
--baseline N (the baseline row, default 21), --gamma G (default 1.0,
alpha ** G), --tracking T (default 0.0, pixels added to every advance).

`info` builds the new picture and records and checks them; `preview`
saves the old and new pictures and sample lines as the game scales them;
`render` writes FONT_20_A.SVR and records.bin (the 214 new records, for
the executable at the font's table) into <out dir>, or for the Japanese
release FONT_ASCII.SVR and FONT_KANJI.SVR (--cjk is needed there, and
--size, --weight and --baseline apply to the Latin face).
"""
import os
import struct
import sys

import font
import svr

PIXEL_SCALE = 4             # the face is drawn this many times too large
ROWS = 26                   # the font's height (descriptor +8)
FIRST, LAST = 2, 23         # rows a glyph may ink. Rectangle rows are PITCH
                            # apart, so rows 0-1 of one meet rows 24-25 of the
                            # one above (they overlap by one). The game samples
                            # with bilinear filtering and reads the texel just
                            # outside a rectangle's edge, so that texel must be
                            # blank: ink in rows 1 or 24 would bleed into the
                            # neighbouring rectangle row as stray pixels.
PITCH = 25                  # rows between rectangle rows
PAD = 6                     # columns of room each side of a drawn glyph
DESCENT = 3                 # rows below the baseline (to row LAST)
DEFAULT_SIZE = 24
DEFAULT_WEIGHT = 450
# Bytes the game draws differently from cp850 (DOC/FONT_FORMAT.md).
CHARS = {0xfb: "¹", 0xfc: "²", 0xfd: "³", 0xb3: "€",
         0xcd: "ć", 0xcc: "Ć", 0xbb: "Š", 0xbc: "š",
         0xca: "Ž", 0xcb: "ž", 0xce: "Č", 0xd9: "č",
         0xb2: "·", 0xee: "¯",
         0xbf: "¥"}                 # shares the yen sign's place; cp850 has a box corner
# Records that keep the game's own art: the pad buttons, the euro sign
# with a small s.
KEEP = {0x10, 0x11, 0x12, 0x13, 0xba}


def char_of(byte):
    """The character the game draws for a byte of font 0."""
    if byte in CHARS:
        return CHARS[byte]
    return bytes([byte]).decode("cp850")


def byte_of(ch):
    """The byte that draws `ch`: the reverse of char_of."""
    for b, c in CHARS.items():
        if c == ch:
            return b
    return ch.encode("cp850")[0]


def levels(tex):
    """The picture's palette as (index, alpha 0-255), faintest first."""
    pal = tex.palette()
    return sorted((p[3], i) for i, p in enumerate(pal))


def to_index(table, coverage):
    """The palette index whose alpha is nearest to `coverage` (0-255)."""
    best = min(table, key=lambda t: abs(t[0] - coverage))
    return best[1]


def blank_columns(rows, w, table):
    """(left, right): the blank columns at each side of a cell of `rows`
    (0-255 coverage), counted as the picture will hold it (a coverage that
    rounds to the transparent palette entry is no ink)."""
    cols = [any(to_index(table, r[x]) for r in rows) for x in range(w)]
    if True not in cols:
        return w, w
    return cols.index(True), cols[::-1].index(True)


class Face:
    """A TrueType face at one size and weight."""

    def __init__(self, path, size=DEFAULT_SIZE, weight=DEFAULT_WEIGHT):
        from PIL import ImageFont
        self.path, self.size, self.weight = path, size, weight
        self.big = ImageFont.truetype(path, size * PIXEL_SCALE,
                                      layout_engine=ImageFont.Layout.BASIC)
        try:
            self.big.set_variation_by_axes([weight])
        except (OSError, AttributeError):
            pass                                    # a face without a weight axis

    def draw(self, ch, baseline):
        """(cell, advance): `ch` drawn four times too large on a canvas of
        ROWS rows (supersampled) with its baseline at row `baseline` and
        PAD columns of room on each side, and the face's advance in pixels."""
        from PIL import Image, ImageDraw
        s = PIXEL_SCALE
        adv = self.big.getlength(ch) / s
        w = int(adv) + 2 * PAD
        img = Image.new("L", (w * s, ROWS * s * 2), 0)
        d = ImageDraw.Draw(img)
        base = ROWS * s                             # room above and below
        d.text((PAD * s, base), ch, font=self.big, fill=255, anchor="ls")
        top = base - baseline * s
        return img.crop((0, top, img.width, top + ROWS * s)), adv

    def cell(self, ch, baseline):
        """(cell, advance, how): the glyph for `ch`, fitted into rows
        FIRST to LAST. An accented capital keeps its letter at full height
        and only its mark is pressed into the rows above it; anything else
        that is still too tall or deep is squeezed (`how` says which)."""
        import unicodedata
        from PIL import Image, ImageChops
        s = PIXEL_SCALE
        cell, adv = self.draw(ch, baseline)
        how = ""
        nfd = unicodedata.normalize("NFD", ch)
        if len(nfd) > 1 and nfd[0].isupper():
            letter, _ = self.draw(nfd[0], baseline)
            cap = letter.getbbox()[1]               # the letter's top row
            up = cell.crop((0, 0, cell.width, cap))
            mark_box = up.getbbox()
            if mark_box:
                m0, m1 = mark_box[1], mark_box[3]
                mark = up.crop((0, m0, up.width, m1))
                gap = max(min(cap - m1, 1.0 * s), 0.5 * s)
                bottom = cap - gap
                room = bottom - FIRST * s
                if mark.height > room:
                    mark = mark.resize((mark.width, max(1, round(room))), Image.BOX)
                canvas = Image.new("L", cell.size, 0)
                canvas.paste(mark, (0, round(bottom - mark.height)))
                cell = ImageChops.lighter(letter, canvas)
                how = "accent"
        before = cell
        cell = squeeze(cell, baseline * s, (baseline - FIRST) * s, (LAST + 1 - baseline) * s)
        if cell is not before:
            how = "squeezed"
        return cell, adv, how


def squeeze(img, base, top_rows, bottom_rows):
    """`img` (a supersampled glyph, baseline at row `base`) with the part
    above the baseline pressed into `top_rows` rows and the part below into
    `bottom_rows`, only where it is taller than that (in supersampled
    rows, which the caller multiplies out)."""
    from PIL import Image
    box = img.getbbox()
    if not box:
        return img
    top, bottom = base - box[1], box[3] - base
    out = img
    if top > top_rows or bottom > bottom_rows:
        parts = []
        up = img.crop((0, 0, img.width, base))
        dn = img.crop((0, base, img.width, img.height))
        if top > top_rows:
            keep = max(1, round(up.height * top_rows / top))
            up = up.resize((up.width, keep), Image.BOX)
            canvas = Image.new("L", (img.width, base), 0)
            canvas.paste(up, (0, base - keep))
            up = canvas
        if bottom > bottom_rows:
            keep = max(1, round(dn.height * bottom_rows / bottom))
            dn = dn.resize((dn.width, keep), Image.BOX)
            canvas = Image.new("L", (img.width, img.height - base), 0)
            canvas.paste(dn, (0, 0))
            dn = canvas
        out = Image.new("L", img.size, 0)
        out.paste(up, (0, 0))
        out.paste(dn, (0, base))
    return out


def build(exe_path, zero_dir, ttf, size=DEFAULT_SIZE, weight=DEFAULT_WEIGHT,
          baseline=None, gamma=1.0, tracking=0.0):
    """The new font 0: a dict with `pixels` (the picture's palette indices,
    256 x 256, row-major), `records` (five floats each, in the old order),
    `old`, `tex`, `lines` (what to report) and `problems`."""
    from PIL import Image
    exe = font.Exe(exe_path)
    f = font.Euro(exe, 0)
    tex = font.load_texture(zero_dir, f.name)
    W, H = tex.width, tex.height
    table = levels(tex)
    ink = font.ink_mask(tex)
    old_px = tex.pixels()
    face = Face(ttf, size, weight)
    s = PIXEL_SCALE
    # The baseline row: descenders get the DESCENT rows from it down to
    # row LAST, caps the rows above it.
    if baseline is None:
        baseline = LAST + 1 - DESCENT
    cells = []                                      # (k, byte, w, rows of 0-255, adv) per record
    problems, notes = [], []
    squeezed = []
    for k, (b, rec) in enumerate(zip(f.chars, f.records)):
        x0, y0, x1, y1 = [round(v) for v in font.rect_px(rec, W, H)]
        w_old = x1 - x0
        n_ink = sum(ink[y * W + x] for y in range(y0, min(y1, H)) for x in range(x0, x1))
        if b in KEEP or n_ink == 0:
            rows = [[old_px[y * W + x][3] for x in range(x0, x1)] if y < H else [0] * w_old
                    for y in range(y0, y0 + ROWS)]
            cells.append((k, b, w_old, rows, rec[4], "kept" if n_ink else "blank"))
            continue
        ch = char_of(b)
        cell, adv, how = face.cell(ch, baseline)
        if how:
            squeezed.append(ch)
        box = cell.getbbox()
        if box is None:
            cells.append((k, b, w_old, [[0] * w_old for _ in range(ROWS)], rec[4], "blank"))
            continue
        # The ink's extent in pixels from the start of the advance box,
        # the advance with the tracking, and the whole pixels the glyph gets:
        # the advance box centred in them, widened where ink reaches out.
        left, right = box[0] / s - PAD, box[2] / s - PAD
        want = adv + tracking
        w = max(1, round(want))
        offset = (w - adv) / 2
        if left + offset < 0:
            offset = -left
        w = max(w, -int(-(right + offset) // 1))
        canvas = Image.new("L", (w * s, ROWS * s), 0)
        canvas.paste(cell, (round((offset - PAD) * s), 0))
        small = canvas.resize((w, ROWS), Image.BOX)
        px = small.load()
        rows = [[px[x, y] for x in range(w)] for y in range(ROWS)]
        if gamma != 1.0:
            rows = [[int(255 * (v / 255) ** gamma) for v in r] for r in rows]
        cells.append((k, b, w, rows, float(w), "drawn"))
    # --- pack the rectangles: rows of PITCH, with the blank cell (for every
    # record without ink) at the end. The game's own art goes first: it inks
    # rows 1-22, so it takes the top rectangle row, where no row lies above.
    # The texel just outside a rectangle is read by the game's bilinear
    # filter, so it must be blank: a drawn glyph's rows 0, 1, 24 and 25 are
    # (FIRST, LAST), and neighbours in a row share a column of blank texels,
    # a spare one between them only where both edges carry ink.
    placed = {}
    blank_w = max((c[2] for c in cells if c[5] == "blank"), default=0)
    x = y = 0
    order = [c for c in cells if c[5] == "kept"] + [c for c in cells if c[5] == "drawn"]
    prev_right = None
    for c in order:
        left, right = blank_columns(c[3], c[2], table)
        gap = 0 if prev_right is None or (prev_right >= 1 and left >= 1) else 1
        if x + gap + c[2] > W:
            x, y, gap = 0, y + PITCH, 0
        x += gap
        placed[c[0]] = (x, y)
        x += c[2]
        prev_right = right
    bx, by = x + 1, y
    if bx + blank_w > W:
        bx, by = 0, y + PITCH
    blank_at = (bx, by)
    if y + ROWS > H:
        problems.append("the glyphs need %d rows, the picture has %d" % (y + ROWS, H))
    # --- draw the new picture
    new = bytearray(W * H)                              # palette index 0 = transparent
    records = []
    for c in cells:
        k, b, w, rows, adv, kind = c
        if kind == "blank":
            xx, yy = blank_at
        else:
            xx, yy = placed[k]
            for ry in range(ROWS):
                if yy + ry >= H:
                    break
                for rx in range(w):
                    v = rows[ry][rx]
                    if v:
                        new[(yy + ry) * W + xx + rx] = to_index(table, v)
        # an empty rectangle keeps its old width and advance
        ww = w if kind != "blank" else round(f.records[k][2] * W - f.records[k][0] * W)
        records.append((xx / W, yy / H, (xx + ww) / W, (yy + ROWS) / H, adv if kind != "blank" else f.records[k][4]))
    # --- checks: a drawn glyph inks only rows FIRST to LAST, and no rectangle
    # has ink in the ring of texels just outside it (what the game's bilinear
    # filter reads past the rectangle's edge).
    for c in cells:
        k, b, w, rows, adv, kind = c
        if kind == "drawn":
            if any(any(rows[r]) for r in list(range(FIRST)) + list(range(LAST + 1, ROWS))):
                problems.append("glyph %#04x %r inks a row outside the band %d-%d"
                                % (b, char_of(b), FIRST, LAST))
    for r in sorted({(round(u0 * W), round(v0 * H), round(u1 * W)) for u0, v0, u1, _, _ in records}):
        x0, y0, x1 = r
        y1 = y0 + ROWS
        sides = []
        if y0 > 0 and any(new[(y0 - 1) * W + x] for x in range(x0, x1)):
            sides.append("above")
        if y1 < H and any(new[y1 * W + x] for x in range(x0, x1)):
            sides.append("below")
        if x0 > 0 and any(new[y * W + x0 - 1] for y in range(y0, min(y1, H))):
            sides.append("left")
        if x1 < W and any(new[y * W + x1] for y in range(y0, min(y1, H))):
            sides.append("right")
        if sides:
            who = [char_of(c[1]) for c, rec in zip(cells, records)
                   if (round(rec[0] * W), round(rec[1] * H), round(rec[2] * W)) == r]
            problems.append("%s: ink just outside the rectangle at (%d, %d), %s"
                            % ("".join(who), x0, y0, " and ".join(sides)))
    lines = ["%d records: %d drawn, %d kept, %d blank; picture rows used %d of %d; squeezed %s"
             % (len(cells), sum(c[5] == "drawn" for c in cells), sum(c[5] == "kept" for c in cells),
                sum(c[5] == "blank" for c in cells), y + ROWS, H, "".join(squeezed) or "none")]
    return {"pixels": new, "records": records, "old": f.records, "tex": tex, "face": face,
            "lines": lines, "problems": problems, "baseline": baseline, "table": table,
            "cells": cells, "euro": f}


def records_bytes(result):
    """The 214 new glyph records as the executable holds them."""
    return b"".join(font.RECORD.pack(*r) for r in result["records"])


def svr_bytes(result):
    """The new FONT_20_A.SVR: the picture's header, palette and padding as
    they were, with the new indices as its pixels (swizzled)."""
    tex = result["tex"]
    palette, _, pads, tail = tex.split()
    body = tex.join(palette, [svr.pack_indices(list(result["pixels"]), 4)], pads, tail)
    return svr.encode_svr(tex, body)


def verify(result, exe_path, zero_dir):
    """Lines that check the new files by reading them back the way the
    game does: the picture and the records are written to a scratch copy
    and `font.py` checks the glyph table against the picture, then every
    rectangle is compared with the glyph that was drawn into it. Each
    problem starts with `!!`."""
    import shutil
    import tempfile
    out = []
    f = result["euro"]
    with tempfile.TemporaryDirectory() as tmp:
        for name in font.EURO:
            shutil.copyfile(os.path.join(zero_dir, name + ".SVR"), os.path.join(tmp, name + ".SVR"))
        data = svr_bytes(result)
        with open(os.path.join(tmp, f.name + ".SVR"), "wb") as g:
            g.write(data)
        exe = font.Exe(exe_path)
        patched = bytearray(exe.data)
        off = exe.va(f.table)
        patched[off:off + 20 * len(f.records)] = records_bytes(result)
        new_exe = os.path.join(tmp, "exe")
        with open(new_exe, "wb") as g:
            g.write(patched)
        out += font.check_euro(font.Exe(new_exe), tmp, 0)
        back = svr.load(os.path.join(tmp, f.name + ".SVR"))[0]
        W, H = back.width, back.height
        alpha = [p[3] for p in back.pixels()]
        table = {i: a for a, i in result["table"]}
        bad = 0
        for c, rec in zip(result["cells"], result["records"]):
            k, b, w, rows, adv, kind = c
            if kind == "blank":
                continue
            x0, y0 = round(rec[0] * W), round(rec[1] * H)
            for ry in range(ROWS):
                for rx in range(w):
                    want = table[to_index(result["table"], rows[ry][rx])]
                    if alpha[(y0 + ry) * W + x0 + rx] != want:
                        bad += 1
        if bad:
            out.append("  !! %d pixels of the new picture differ from the glyphs drawn" % bad)
    out += ["  !! " + p for p in result["problems"]]
    return out


# --- the Japanese release (language 0): FONT_ASCII and FONT_KANJI -----------------------------
# The Japanese text is drawn from fixed cells, with no records to rewrite
# (DOC/FONT_FORMAT.md#the-japanese-builds-fonts-language-0): FONT_ASCII's 11 x 26 cells
# (cell n draws T0[n], advance 10) and FONT_KANJI's 20 x 26 cells, two planes of four
# levels each in one 4-bit picture. Every retail cell inks only rows 1-24 and columns
# 1 to width - 2 (empirical, all 3,658 inked cells), and the cells touch, so that ring
# stays blank here too (the game filters bilinearly; see FIRST and LAST above).
# Latin, Greek and Cyrillic are drawn in the Latin face (Roboto Condensed), the rest in
# the Japanese one (Noto Sans JP; Nexxus's choice, 2026-12-10).
JP_FACE_NAME = "NotoSansJP[wght].ttf"
JP_FIRST, JP_LAST = 1, 24       # rows a cell may ink
JP_WEIGHT = 450                 # the Japanese face's weight axis, as the Latin face's
JP_ASCII, JP_KANJI = "FONT_ASCII", "FONT_KANJI"
JP_SIZES = 0x3a7260             # u8 {width, height} of FONT_ASCII; +8 FONT_KANJI (font.CELL_SIZES)
# Cells the game drew as something else than their code (empirical, the cells read
# against Noto Sans JP's own glyphs): the dakuten marks hold the euro and pound signs
# (half-width cells 156 and 157 alike), and 0x87a0-0x87a2, which aren't cp932, repeat
# NEC's 0x879a-0x879c.
JP_CHARS = {0x814A: "€", 0x814B: "£", 0x87A0: "∵", 0x87A1: "∩", 0x87A2: "∪"}
# Cells that keep the game's art: ￡ drawn white on a block (a highlight of the game's
# own), and ≒ (both codes), which Noto Sans JP lacks.
JP_KEEP = {0x8192, 0x81E0, 0x8790}
# The half-width cells' shapes, where the code isn't a full-width form of one: the
# quotes, the yen sign and the overline as the retail cells show them.
JP_HALF = {"　": " ", "”": '"', "’": "'", "‘": "`", "￥": "¥",
           "￣": "¯", "€": "€", "£": "£"}


def jp_char(code):
    """The character cell `code` draws."""
    if code in JP_CHARS:
        return JP_CHARS[code]
    return bytes((code >> 8, code & 0xFF)).decode("cp932")


def _halfwidth_table():
    import unicodedata
    out = {}
    for c in range(0xFF61, 0xFFA0):
        out[unicodedata.normalize("NFKC", chr(c))] = chr(c)
    return out


def jp_half(ch, table=None):
    """The half-width string the half-width cell of full-width `ch` shows: ASCII for the
    full-width ASCII forms, the half-width katakana (a voiced one as its letter and mark)."""
    import unicodedata
    table = table or _halfwidth_table()
    if ch in JP_HALF:
        return JP_HALF[ch]
    if 0xFF01 <= ord(ch) <= 0xFF5E:
        return chr(ord(ch) - 0xFEE0)
    if ch in table:
        return table[ch]
    nfd = unicodedata.normalize("NFD", ch)
    if len(nfd) == 2 and nfd[0] in table and nfd[1] in "゙゚":
        return table[nfd[0]] + ("ﾞ" if nfd[1] == "゙" else "ﾟ")
    raise ValueError("no half-width form for %r" % ch)


def jp_latin(text):
    """True when `text` is drawn in the Latin face: Latin, Greek and Cyrillic letters,
    digits, and in a half-width cell any ASCII sign."""
    import unicodedata
    for ch in text:
        if ord(ch) < 0x80 or ch in "€£¥¯":
            continue
        name = unicodedata.name(ch, "")
        if not any(w in name for w in ("LATIN", "GREEK", "CYRILLIC", "FULLWIDTH DIGIT")):
            return False
        if "ANGSTROM" in name:
            return False
    return True


class CjkFace:
    """The Japanese face, drawn by its em square: Noto Sans JP's ideographic em box runs
    from 0.88 em above the baseline to 0.12 below it (the face's design; its kanji sit
    inside it)."""
    SIZE = 160                  # pixels per em while drawing
    TOP, BOTTOM = 0.88, 0.12

    def __init__(self, path, weight=JP_WEIGHT):
        from PIL import ImageFont
        self.path, self.weight = path, weight
        self.big = ImageFont.truetype(path, self.SIZE, layout_engine=ImageFont.Layout.BASIC)
        try:
            self.big.set_variation_by_axes([weight])
        except (OSError, AttributeError):
            pass
        self.notdef = self._raw("")

    def _raw(self, text):
        from PIL import Image, ImageDraw
        e = self.SIZE
        adv = self.big.getlength(text)
        img = Image.new("L", (int(adv) + e, 2 * e), 0)
        ImageDraw.Draw(img).text((e // 2, e + round(self.TOP * e)), text, font=self.big,
                                 fill=255, anchor="ls")
        return img, adv

    def has(self, text):
        img, _ = self._raw(text)
        return all(ch.isspace() for ch in text) or img.tobytes() != self.notdef[0].tobytes() \
            or img.size != self.notdef[0].size

    def em(self, text):
        """(the string drawn in its em boxes: its advance wide and one em tall, advance in em)."""
        img, adv = self._raw(text)
        e = self.SIZE
        x0, y0 = e // 2, e
        return img.crop((x0, y0, x0 + round(adv), y0 + e)), adv / e


def _fit_window(img, window):
    """`img` (supersampled) with its ink moved and, only when it doesn't fit, shrunk into
    `window` (x0, y0, x1, y1), keeping the ink's centre where it was as far as it can."""
    from PIL import Image
    box = img.getbbox()
    if not box:
        return img
    wx0, wy0, wx1, wy1 = window
    bw, bh = box[2] - box[0], box[3] - box[1]
    sx = min(1.0, (wx1 - wx0) / bw)
    sy = min(1.0, (wy1 - wy0) / bh)
    if sx == 1.0 and sy == 1.0 and box[0] >= wx0 and box[1] >= wy0 and box[2] <= wx1 and box[3] <= wy1:
        return img
    ink = img.crop(box)
    if sx < 1.0 or sy < 1.0:
        ink = ink.resize((max(1, round(bw * sx)), max(1, round(bh * sy))), Image.BOX)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    x = min(max(round(cx - ink.width / 2), wx0), wx1 - ink.width)
    y = min(max(round(cy - ink.height / 2), wy0), wy1 - ink.height)
    out = Image.new("L", img.size, 0)
    out.paste(ink, (x, y))
    return out


def jp_cell_latin(face, text, cw, baseline):
    """A cell `cw` wide (supersampled) holding `text` in the Latin face: its ink centred
    in columns 1 to cw - 2, narrowed only when wider than that, the baseline at
    `baseline` and anything past rows JP_FIRST-JP_LAST squeezed."""
    from PIL import Image
    s = PIXEL_SCALE
    img, _ = face.draw(text, baseline)
    img = squeeze(img, baseline * s, (baseline - JP_FIRST) * s, (JP_LAST + 1 - baseline) * s)
    out = Image.new("L", (cw * s, ROWS * s), 0)
    box = img.getbbox()
    if not box:
        return out
    ink = img.crop((box[0], 0, box[2], img.height))
    room = (cw - 2) * s
    if ink.width > room:
        ink = ink.resize((room, ink.height), Image.BOX)
    out.paste(ink, (s + (room - ink.width) // 2, 0))
    return out


class JpMap:
    """Where the Japanese face's em boxes go in a cell, from the face itself: the median
    ink box of a sample of kanji (full-width) and of the half-width katakana is put on the
    retail cells' median ink box, columns 1-19 and rows 1-25 for the kanji, columns 1-10
    for the half-width katakana (empirical, the retail cells: kanji 18 x 24 from (1, 1),
    half-width katakana 9 wide from column 1)."""
    KANJI = "亜愛悪握圧扱安暗案以位依偉囲委威尉意慰易異移維緯胃衣違遺医井域育一壱逸稲芋印員因引"
    HALF = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ"

    def __init__(self, cjk):
        import statistics

        def median_box(text):
            boxes = []
            for ch in text:
                img, adv = cjk.em(ch)
                b = img.getbbox()
                if b:
                    w, h = img.size
                    boxes.append((b[0] / w * adv, b[1] / h, b[2] / w * adv, b[3] / h))
            return [statistics.median(b[i] for b in boxes) for i in range(4)]
        k = median_box(self.KANJI)
        h = median_box(self.HALF)
        # Pixel = a + b * (em units), per axis.
        self.fy = self._line(k[1], k[3], 1, 25)
        self.full_x = self._line(k[0], k[2], 1, 19)
        self.half_x = self._line(h[0], h[2], 1, 10)

    @staticmethod
    def _line(e0, e1, p0, p1):
        b = (p1 - p0) / (e1 - e0)
        return p0 - b * e0, b


JP_MARK_ROWS = 7                # a voiced half-width cell's mark: its height in rows
JP_VOICED_WIDTH = 0.8           # and the letter's share of the cell's width beside it


def jp_cell_cjk(cjk, jmap, text, cw):
    """A cell `cw` wide (supersampled) holding `text` in the Japanese face, its em boxes
    placed by `jmap`. A voiced half-width katakana (a letter and its mark) keeps its letter
    at JP_VOICED_WIDTH of the width and sets the mark, made small, in the cell's top right
    corner, as the retail cells do."""
    from PIL import Image, ImageChops
    s = PIXEL_SCALE
    if cw <= 11 and len(text) == 2 and text[1] in "\uff9e\uff9f":
        letter = jp_cell_cjk(cjk, jmap, text[0], cw)
        box = letter.getbbox()
        if box:
            ink = letter.crop(box)
            ink = ink.resize((max(1, round(ink.width * JP_VOICED_WIDTH)), ink.height), Image.BOX)
            letter = Image.new("L", letter.size, 0)
            letter.paste(ink, (box[0], box[1]))
        mark = jp_cell_cjk(cjk, jmap, text[1], cw)
        mb = mark.getbbox()
        if mb:
            ink = mark.crop(mb)
            h = JP_MARK_ROWS * s
            ink = ink.resize((max(1, round(ink.width * h / ink.height)), h), Image.BOX)
            mark = Image.new("L", letter.size, 0)
            mark.paste(ink, ((cw - 1) * s - ink.width, JP_FIRST * s))
            letter = ImageChops.lighter(letter, mark)
        return letter
    img, adv = cjk.em(text)
    ax, bx = jmap.full_x if cw > 11 else jmap.half_x
    ay, by = jmap.fy
    width = max(1, round(bx * adv * s))
    height = max(1, round(by * s))
    em = img.resize((width, height), Image.BOX)
    out = Image.new("L", (cw * s, ROWS * s), 0)
    out.paste(em, (round(ax * s), round(ay * s)))
    return _fit_window(out, (s, JP_FIRST * s, (cw - 1) * s, (JP_LAST + 1) * s))


def _nibbles(tex):
    w, h = tex.width, tex.height
    raw = tex.split()[1][0]
    idx = bytearray(w * h)
    idx[0::2] = bytes(b & 15 for b in raw)
    idx[1::2] = bytes(b >> 4 for b in raw)
    return idx


def _levels(alphas):
    """{alpha: level} for a palette's distinct alphas, faintest first, and the levels'
    share of full (0 to 1)."""
    vals = sorted(set(alphas))
    return {a: k for k, a in enumerate(vals)}, [a / vals[-1] for a in vals]


def _quantise(cov, shares):
    """The level whose share of full is nearest to coverage `cov` (0-255)."""
    c = cov / 255
    return min(range(len(shares)), key=lambda k: abs(shares[k] - c))


def build_jp(exe_path, zero_dir, latin_ttf, cjk_ttf, size=DEFAULT_SIZE, weight=DEFAULT_WEIGHT,
             baseline=None):
    """The Japanese release's new FONT_ASCII and FONT_KANJI: a dict with `ascii` and
    `kanji` (each {tex, pixels: palette indices}), `lines` and `problems`."""
    from PIL import Image
    exe = font.Exe(exe_path)
    d = exe.data
    sizes = exe.here(JP_SIZES, 0x10)
    t0, t1, t2 = (font.read_codes(exe, a, n) for a, n in zip(font.CODE_TABLES, font.ZEN_COUNTS))
    face = Face(latin_ttf, size, weight)
    cjk = CjkFace(cjk_ttf)
    jmap = JpMap(cjk)
    s = PIXEL_SCALE
    if baseline is None:
        baseline = LAST + 1 - DESCENT
    problems, counts = [], {"latin": 0, "japanese": 0, "kept": 0, "blank": 0}
    half = _halfwidth_table()

    def draw(code, cw, half_cell):
        """(coverage rows (cw x 26, 0-255), how) for one cell, or (None, 'kept')."""
        if code in JP_KEEP:
            return None, "kept"
        ch = jp_char(code)
        text = jp_half(ch, half) if half_cell else ch
        if text.isspace():
            return Image.new("L", (cw, ROWS), 0), "blank"
        if jp_latin(text):
            # The Latin face has no full-width forms: their ASCII letters, centred.
            text = "".join(chr(ord(c) - 0xFEE0) if 0xFF01 <= ord(c) <= 0xFF5E else c for c in text)
            big = jp_cell_latin(face, text, cw, baseline)
            how = "latin"
        else:
            if not cjk.has(text):
                problems.append("%#06x %r: not in %s; the game's art kept" % (code, text,
                                                                            os.path.basename(cjk_ttf)))
                return None, "kept"
            big = jp_cell_cjk(cjk, jmap, text, cw)
            how = "japanese"
        return big.resize((cw, ROWS), Image.BOX), how

    # FONT_ASCII: 16 alpha levels, as the European picture.
    tex = font.load_texture(zero_dir, JP_ASCII)
    cw, ch = d[sizes], d[sizes + 1]
    cols = tex.width // cw
    table = levels(tex)
    old = _nibbles(tex)
    new = bytearray(old)
    for n, code in enumerate(t0):
        cell, how = draw(code, cw, True)
        counts[how] += 1
        if cell is None:
            continue
        x0, y0 = (n % cols) * cw, (n // cols) * ch
        px = cell.load()
        for y in range(ch):
            for x in range(cw):
                new[(y0 + y) * tex.width + x0 + x] = to_index(table, px[x, y])
    ascii_part = {"tex": tex, "pixels": new, "old": old, "cell": (cw, ch), "codes": t0}

    # FONT_KANJI: plane A (T1) through the picture's palette, plane B (T2) through
    # CLUT_B; every index is a pair of levels, one per plane.
    tex = font.load_texture(zero_dir, JP_KANJI)
    cw, ch = d[sizes + 8], d[sizes + 9]
    cols = tex.width // cw
    alpha_a = [p[3] for p in tex.palette()]
    clut = exe.here(font.CLUT_B)
    alpha_b = [d[clut + 4 * k + 3] for k in range(16)]
    lv_a, share_a = _levels(alpha_a)
    lv_b, share_b = _levels(alpha_b)
    pair_index = {(lv_a[alpha_a[i]], lv_b[alpha_b[i]]): i for i in range(16)}
    if len(pair_index) != len(share_a) * len(share_b):
        raise ValueError("FONT_KANJI: the 16 indices don't cover every pair of levels")
    old = _nibbles(tex)
    W = tex.width
    level_a = bytearray(lv_a[alpha_a[i]] for i in old)
    level_b = bytearray(lv_b[alpha_b[i]] for i in old)
    for plane, codes, levels_out, shares in (("A", t1, level_a, share_a), ("B", t2, level_b, share_b)):
        for n, code in enumerate(codes):
            cell, how = draw(code, cw, False)
            counts[how] += 1
            if cell is None:
                continue
            x0, y0 = (n % cols) * cw, (n // cols) * ch
            px = cell.load()
            for y in range(ch):
                for x in range(cw):
                    levels_out[(y0 + y) * W + x0 + x] = _quantise(px[x, y], shares)
    new = bytearray(pair_index[(a, b)] for a, b in zip(level_a, level_b))
    kanji_part = {"tex": tex, "pixels": new, "old": old, "cell": (cw, ch), "codes": (t1, t2),
                  "alpha": (alpha_a, alpha_b)}
    lines = ["%d cells: %d in %s, %d in %s, %d kept, %d blank" % (
        sum(counts.values()), counts["latin"], os.path.basename(latin_ttf), counts["japanese"],
        os.path.basename(cjk_ttf), counts["kept"], counts["blank"])]
    return {"ascii": ascii_part, "kanji": kanji_part, "lines": lines, "problems": problems,
            "face": face, "cjk": cjk, "baseline": baseline, "jp": True}


def jp_svr_bytes(part):
    """FONT_ASCII.SVR or FONT_KANJI.SVR with `part`'s indices as its pixels."""
    tex = part["tex"]
    palette, _, pads, tail = tex.split()
    body = tex.join(palette, [svr.pack_indices(list(part["pixels"]), 4)], pads, tail)
    return svr.encode_svr(tex, body)


def verify_jp(result, exe_path):
    """Lines that check the new pictures: written to a scratch folder and read back
    through font.py's checks of the 2-byte fonts, then every pixel compared with what
    was drawn, and every cell's ring (row 0, row 25, its first and last column) blank."""
    import tempfile
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        for key, name in (("ascii", JP_ASCII), ("kanji", JP_KANJI)):
            with open(os.path.join(tmp, name + ".SVR"), "wb") as g:
                g.write(jp_svr_bytes(result[key]))
        exe = font.Exe(exe_path)
        out += font.check_zen(exe, tmp)
        for key, name in (("ascii", JP_ASCII), ("kanji", JP_KANJI)):
            back = _nibbles(font.load_texture(tmp, name))
            if back != result[key]["pixels"]:
                out.append("  !! %s: the pixels read back differ" % name)
    # The ring of every cell.
    for key in ("ascii", "kanji"):
        part = result[key]
        tex = part["tex"]
        W = tex.width
        cw, ch = part["cell"]
        cols, rows = W // cw, tex.height // ch
        if key == "ascii":
            table = {i: a for a, i in levels(tex)}
            ink = [table[i] > 0 for i in part["pixels"]]
        else:
            aa, ab = part["alpha"]
            ink = [aa[i] > 0 or ab[i] > 0 for i in part["pixels"]]
        bad = 0
        for n in range(cols * rows):
            x0, y0 = (n % cols) * cw, (n // cols) * ch
            ring = [(x0 + x, y0) for x in range(cw)] + [(x0 + x, y0 + ch - 1) for x in range(cw)] + \
                [(x0, y0 + y) for y in range(ch)] + [(x0 + cw - 1, y0 + y) for y in range(ch)]
            if any(ink[y * W + x] for x, y in ring):
                bad += 1
        out.append("%s: %d cells with ink in their ring" % (JP_ASCII if key == "ascii" else JP_KANJI, bad)
                   + ("  !! the game's filter would show it beside the neighbours" if bad else ""))
    return out


def jp_planes(result, which="new"):
    """{name: L image of the coverage} for FONT_ASCII, FONT_KANJI plane A and plane B."""
    from PIL import Image
    out = {}
    part = result["ascii"]
    tex = part["tex"]
    alphas = {i: a for a, i in levels(tex)}
    img = Image.new("L", (tex.width, tex.height))
    img.putdata([alphas[i] for i in part["pixels" if which == "new" else "old"]])
    out["FONT_ASCII"] = img
    part = result["kanji"]
    tex = part["tex"]
    aa, ab = part["alpha"]
    top_b = max(ab)
    for label, al in (("A", aa), ("B", [min(255, a * 255 // top_b) for a in ab])):
        img = Image.new("L", (tex.width, tex.height))
        img.putdata([al[i] for i in part["pixels" if which == "new" else "old"]])
        out["FONT_KANJI " + label] = img
    return out


def jp_sample(result, text, which="new", zoom=20 / 26, ground=(40, 40, 90)):
    """Japanese `text` laid out as sbZenFontPrint does (a half-width cell advances 10,
    a full-width one 20) and scaled by `zoom` with bilinear sampling from the whole
    picture, as a PIL image."""
    from PIL import Image
    planes = jp_planes(result, which)
    t0 = result["ascii"]["codes"]
    t1, t2 = result["kanji"]["codes"]
    half = _halfwidth_table()
    rev0 = {}
    for n, code in enumerate(t0):
        rev0.setdefault(jp_half(jp_char(code), half), n)
    rev1 = {jp_char(c): n for n, c in enumerate(t1) if c not in JP_CHARS or c in (0x814A, 0x814B)}
    rev2 = {jp_char(c): n for n, c in enumerate(t2)}
    x = 2.0
    out = Image.new("RGB", (int(len(text) * 20 * zoom) + 8, int(ROWS * zoom) + 4), ground)
    tokens, i = [], 0
    while i < len(text):              # a half-width letter and its mark are one cell
        n = 2 if text[i:i + 2] in rev0 and len(text[i:i + 2]) == 2 else 1
        tokens.append(text[i:i + n])
        i += n
    for c in tokens:
        if c in rev0 and (len(c) == 2 or ord(c) < 0x80 or 0xFF61 <= ord(c) <= 0xFF9F):
            pic, n, cw, adv = planes["FONT_ASCII"], rev0[c], 11, 10
        elif c in rev1:
            pic, n, cw, adv = planes["FONT_KANJI A"], rev1[c], 20, 20
        elif c in rev2:
            pic, n, cw, adv = planes["FONT_KANJI B"], rev2[c], 20, 20
        else:
            x += 10 * zoom
            continue
        cols = pic.width // cw
        x0, y0 = (n % cols) * cw, (n // cols) * ROWS
        gw, gh = max(1, round(cw * zoom)), round(ROWS * zoom)
        scaled = pic.transform((gw, gh), Image.AFFINE, (1 / zoom, 0, x0, 0, 1 / zoom, y0), Image.BILINEAR)
        out.paste(Image.new("RGB", (gw, gh), (255, 255, 255)), (int(round(x)), 2), scaled)
        x += adv * zoom
    return out


JP_SAMPLES = ["マンチェスター・ユナイテッド　３－１　レアル・マドリード",
              "クラブを作ろう！ 監督の采配で試合が決まる。",
              "Manchester United 3-1 Real Madrid ﾏﾝﾁｪｽﾀｰ ｶﾞｷﾞｸﾞ",
              "資金：£1,250,000　€100　（１２／３４）　①②③　㈱"]


def picture(result, which="new"):
    """A PIL image (white text on a dark blue ground) of the old or new picture."""
    from PIL import Image
    tex = result["tex"]
    W, H = tex.width, tex.height
    img = Image.new("RGB", (W, H), (40, 40, 90))
    alphas = {i: a for a, i in result["table"]}
    if which == "new":
        idx = result["pixels"]
        data = [alphas[i] for i in idx]
    else:
        data = [p[3] for p in tex.pixels()]
    px = img.load()
    for i, a in enumerate(data):
        t = a / 255
        px[i % W, i // W] = tuple(int(c + (255 - c) * t) for c in (40, 40, 90))
    return img


def sample(result, text, which="new", zoom=20 / 26, ground=(40, 40, 90)):
    """`text` laid out the way sbFontPuts does and scaled by `zoom` with
    bilinear sampling, as a PIL image."""
    from PIL import Image
    f = result["euro"]
    remap = f.remap()
    tex = result["tex"]
    W, H = tex.width, tex.height
    alphas = {i: a for a, i in result["table"]}
    if which == "new":
        atlas_a = [alphas[i] for i in result["pixels"]]
        recs = result["records"]
    else:
        atlas_a = [p[3] for p in tex.pixels()]
        recs = result["old"]
    atlas = Image.new("L", (W, H))
    atlas.putdata(atlas_a)
    codes = [remap[byte_of(c)] for c in text]
    width = sum(recs[code - 4][4] if code >= 4 else f.space for code in codes) * zoom + 8
    out = Image.new("RGB", (int(width) + 4, int(ROWS * zoom) + 4), ground)
    x = 2.0
    for code in codes:
        if code < 4:
            x += f.space * zoom
            continue
        u0, v0, u1, v1, adv = recs[code - 4]
        x0, y0, x1, y1 = round(u0 * W), round(v0 * H), round(u1 * W), round(v0 * H) + ROWS
        # Sample from the whole picture, not a crop of the rectangle: the
        # game's filter reads the texels just outside the rectangle too, and
        # that is where stray pixels from neighbouring glyphs come from.
        gw, gh = max(1, round(adv * zoom)), round(ROWS * zoom)
        scaled = atlas.transform((gw, gh), Image.AFFINE, (1 / zoom, 0, x0, 0, 1 / zoom, y0),
                                 Image.BILINEAR)
        ink = Image.new("RGB", (gw, gh), (255, 255, 255))
        out.paste(ink, (int(round(x)), 2), scaled)
        x += adv * zoom
    return out


SAMPLES = ["Manchester United 3-1 Real Madrid", "Zinedine Zidane   Ronaldinho   Raúl",
           "ÄÖÜ ÅÆØ Çéèêë Šćžč ñÑ ß £1,250,000 € 100% (12/34)",
           "The quick brown fox jumps over the lazy dog. 0123456789"]


def cmd_preview_jp(exe, zero, ttf, out, opts):
    """The old and new FONT_ASCII and FONT_KANJI plane A (its first 14 rows of cells), and
    JP_SAMPLES as the game scales them, old above new."""
    from PIL import Image
    r = _build_jp(exe, zero, ttf, opts)
    print("\n".join(r["lines"]))
    for p in r["problems"]:
        print("  !! " + p)
    parts = []
    for which in ("old", "new"):
        pl = jp_planes(r, which)
        parts.append((pl["FONT_ASCII"].crop((0, 0, 253, 234)).resize((506, 468), Image.NEAREST),
                      pl["FONT_KANJI A"].crop((0, 0, 1020, 26 * 14))))
    lines = [jp_sample(r, t, which, zoom) for zoom in (20 / 26, 1.0) for t in JP_SAMPLES
             for which in ("old", "new")]
    sheet_w = max(1020, 2 * 506 + 8, max(l.width for l in lines))
    h = 468 + 2 * (26 * 14 + 4) + sum(l.height + 2 for l in lines) + 8
    sheet = Image.new("RGB", (sheet_w, h), (40, 40, 90))
    sheet.paste(parts[0][0], (0, 0))
    sheet.paste(parts[1][0], (514, 0))
    y = 472
    for k in (0, 1):
        sheet.paste(parts[k][1], (0, y))
        y += 26 * 14 + 4
    for l in lines:
        sheet.paste(l, (0, y))
        y += l.height + 2
    sheet.save(out)
    print("wrote", out)


def cmd_preview(exe, zero, ttf, out, opts):
    from PIL import Image
    if _japanese(exe, opts):
        return cmd_preview_jp(exe, zero, ttf, out, opts)
    r = build(exe, zero, ttf, **opts)
    print("\n".join(r["lines"]))
    for p in r["problems"]:
        print("  !! " + p)
    parts = [picture(r, "old").resize((512, 512), Image.NEAREST),
             picture(r, "new").resize((512, 512), Image.NEAREST)]
    sheet_w = 1024
    lines = []
    for zoom in (20 / 26, 1.0):
        for t in SAMPLES:
            for which in ("old", "new"):
                lines.append(sample(r, t, which, zoom))
    h = 512 + sum(l.height + 2 for l in lines)
    sheet = Image.new("RGB", (sheet_w, h), (40, 40, 90))
    sheet.paste(parts[0], (0, 0))
    sheet.paste(parts[1], (512, 0))
    y = 512
    for l in lines:
        sheet.paste(l, (0, y))
        y += l.height + 2
    sheet.save(out)
    print("wrote", out)


def parse_opts(args):
    opts = {}
    rest = []
    it = iter(args)
    for a in it:
        if a == "--size":
            opts["size"] = int(next(it))
        elif a == "--weight":
            opts["weight"] = int(next(it))
        elif a == "--baseline":
            opts["baseline"] = int(next(it))
        elif a == "--gamma":
            opts["gamma"] = float(next(it))
        elif a == "--tracking":
            opts["tracking"] = float(next(it))
        elif a == "--cjk":
            opts["cjk"] = next(it)
        else:
            rest.append(a)
    return rest, opts


def _japanese(exe, opts):
    """True for an executable of the Japanese build, which then needs --cjk."""
    import gamever
    jp = gamever.build_of(exe) != "PAL"
    if jp and "cjk" not in opts:
        raise SystemExit("%s is the Japanese release's: give --cjk <%s> (the kana and kanji face)"
                         % (exe, JP_FACE_NAME))
    if not jp and "cjk" in opts:
        raise SystemExit("--cjk is for the Japanese release's executable")
    return jp


def _build_jp(exe, zero, ttf, opts):
    o = {k: v for k, v in opts.items() if k in ("size", "weight", "baseline")}
    return build_jp(exe, zero, ttf, opts["cjk"], **o)


def cmd_info_jp(exe, zero, ttf, opts):
    r = _build_jp(exe, zero, ttf, opts)
    print("faces %s (size %s, weight %s, baseline row %d) and %s (weight %d)" % (
        os.path.basename(ttf), r["face"].size, r["face"].weight, r["baseline"],
        os.path.basename(opts["cjk"]), r["cjk"].weight))
    print(r["lines"][0])
    for p in r["problems"]:
        print("  !! " + p)
    for line in verify_jp(r, exe):
        print(line)


def cmd_info(exe, zero, ttf, opts):
    if _japanese(exe, opts):
        return cmd_info_jp(exe, zero, ttf, opts)
    r = build(exe, zero, ttf, **opts)
    print("face %s, size %s, weight %s, baseline row %d" % (
        os.path.basename(ttf), r["face"].size, r["face"].weight, r["baseline"]))
    print(r["lines"][0])
    for line in verify(r, exe, zero):
        print(line)


def cmd_render(exe, zero, ttf, out_dir, opts):
    if _japanese(exe, opts):
        r = _build_jp(exe, zero, ttf, opts)
        os.makedirs(out_dir, exist_ok=True)
        for key, name in (("ascii", JP_ASCII), ("kanji", JP_KANJI)):
            with open(os.path.join(out_dir, name + ".SVR"), "wb") as g:
                g.write(jp_svr_bytes(r[key]))
        print(r["lines"][0])
        print("wrote %s.SVR and %s.SVR" % (JP_ASCII, JP_KANJI))
        return
    r = build(exe, zero, ttf, **opts)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, r["euro"].name + ".SVR"), "wb") as g:
        g.write(svr_bytes(r))
    with open(os.path.join(out_dir, "records.bin"), "wb") as g:
        g.write(records_bytes(r))
    print(r["lines"][0])
    print("wrote %s and records.bin (%d records, for the table at %#x)"
          % (r["euro"].name + ".SVR", len(r["records"]), r["euro"].table))


def main(argv):
    args = argv[1:]
    if not args or args[0] not in ("info", "preview", "render"):
        print(__doc__)
        return 1
    cmd, rest = args[0], args[1:]
    rest, opts = parse_opts(rest)
    if cmd == "preview" and len(rest) == 4:
        cmd_preview(*rest, opts)
    elif cmd == "info" and len(rest) == 3:
        cmd_info(*rest, opts)
    elif cmd == "render" and len(rest) == 4:
        cmd_render(*rest, opts)
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
