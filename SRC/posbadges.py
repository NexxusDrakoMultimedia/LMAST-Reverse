# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Modern badges: the data behind `patch_disc.py --mod modern-badges` (LMASTER
classic, full and max, the graphics group; both releases), for Let's Make a
Soccer Team! (PS2). Nexxus's idea and choices, 2026-12-06
(DOC/LMASTER_MOD.md#modern-badges, DOC/ICON_SHEET.md).

The badges are cells of the icon sheet `gp_icn_00<n>`, entry 1 of
CSE/GP_ICON<n>.CSP (256x256, 8 bits, 256 colours; one pack a language slot:
0 Japanese, 1 English, 2 French, 3 German, 4 Italian, 5 Spanish, 6 Dutch,
never chosen). This tool redraws their letters in Roboto Condensed
ExtraBold, the face of modern-font, given as a font file when the disc is
built (nothing drawn is stored in this repository):

  - the 19 position badges (rows y 37 and 55, cells of 24x18 from x 1; the
    letters fill an 11-row tile, x0+1 to x0+22, y0+1 to y0+11) at a 10 px
    cap height, 1 px apart, squeezed sideways to fit 22 px;
  - the six staff badges (row y 139: M AC PC GC YM SC in English);
  - the captain badge (CPT, CAP or KPT) and the five set-piece badges (PK,
    LFK, SFK, LCK, RCK in English) at a 12 px cap height, each slot's own
    letters; a lower-case letter in LABELS is drawn as a 9 px small capital,
    as the retail badges draw it;
  - the 20 digits of the shirt numbers (icon type 0): the one-digit row
    (UV group 2, 14x16 cells from (81,20)) at weight 700 and the two-digit
    row (group 3, 7x16 cells at x 1 + 8k) at weight 600, strictly inside
    each retail digit: the same 12 rows (y 22 to 33, the same baseline and
    figure height), every digit's ink within the columns of the retail
    digit's ink in its cell, one sideways squeeze a row (0.79 for the
    two-digit row), and each digit centred on its own: its optical centre
    (halfway between its ink box's centre and its ink's weighted centre) on
    the row's middle retail one.

Every new pixel takes a palette index the cell already uses, on the ramp
from its background to its ink (for the digits, the navy ink's opacity
ramp over each cell's own transparent background), so the palette never
changes and the pack keeps its length. The one-pixel retail leftovers in
the frame next to a redrawn tile (English GK, MF, YM, Italian TQ ...) take the frame's index.
English (slot 1) takes slot 6's redrawn sheet whole: the same labels, with
the drawing Nexxus preferred. On the Japanese release all seven packs hold
the Japanese sheet (slot 0's), and each is redrawn with its labels.

The switch also shows a player's database main position in detail on his
detail page (badge_words: a 25-word routine at 0xebc80 in the LMASTER code
segment replaces ConvertPositionType0 there, and the page draws icon type 3
instead of 1). See DOC/ICON_SHEET.md for the sheet, its UV table and the
icon types.

Usage:
    python posbadges.py info     <GP_ICON<n>.CSP | CSE folder> <font.ttf> [--jp]
    python posbadges.py png      <GP_ICON<n>.CSP> <font.ttf> <out.png> [--jp] [--scale 4]
    python posbadges.py selftest <SLES_541.51 | SLPM_663.16>

`info` redraws each pack, reads it back and checks it: the pack keeps its
length and every byte outside entry 1, the palette is the same, no pixel
outside the redrawn cells changed, and no label lost more than a pixel of
ink below its tile (`!!` otherwise; a round letter overshoots the baseline
by under half a pixel, which the tile cuts as the retail tiles do). For
the digits it checks that every new digit's ink lies inside the retail
digit's ink box, that each cell keeps its background index, that a row has
one squeeze, and that no digit lost more than a pixel of ink (`!!`). A
folder is the Japanese release's when its GP_ICON1 and
GP_ICON0 hold the same sheet; --jp says so for one pack. `png` writes the
retail and redrawn sheets side by side. `selftest` checks that UV groups 2
and 3 of the build's table are the digit cells the tool draws, and runs the
routine's words on an EE interpreter over every main, second and third position (0-15, -1
and the 32-bit extremes) against the table of DOC/ICON_SHEET.md, and counts
the players of the database beside the executable (DAT/PARAM or
DAT_JP/PARAM) under each badge. Needs pillow for info and png.
"""
import collections
import os
import struct
import sys

import csp
import svr

TEXTURE_ENTRY = 1               # gp_icn_00<n> in GP_ICON<n>.CSP
SIZE = 256
PACK = "GP_ICON%d.CSP"
SLOTS = 7
ENGLISH, DUTCH = 1, 6           # slot 1 takes slot 6's redrawn sheet (Nexxus's choice, 2026-12-06)

# The detail page's code (DOC/ICON_SHEET.md#the-detail-page)
DETAIL_TYPE = 0x28285c          # Detail_DrawPositionIconCB: addiu $a1, $zero, 1 (the icon type)
DETAIL_CALL = 0x286a04          # CDetailManager::ConvertPlayer: jal ConvertPositionType0(IconData*, PlPinfo*)
APOS2EPOS = 0x5319b0            # s8[16]: a position's side-less group (FB 1, WB 3, SM 5, WG 7)
APOS2SIDE = 0x5319c0            # s8[16]: 0 centre, 1 left, 2 right
UV_TABLE = 0x399cc0             # the sheet's UV records (DOC/ICON_SHEET.md)
GROUP_STARTS = 0x39a728         # each icon type's first UV record
ROUTINE = 0xEBC80               # CAVE + 0xBC80 in the LMASTER code segment
OLD_TYPE, NEW_TYPE = 0x24050001, 0x24050003
OLD_CALL = 0x0C09FB7E           # jal 0x27edf8 (PAL; the Japanese build calls its own copy)
NEW_CALL = 0x0C000000 | ROUTINE >> 2
PINFO_POSITIONS = 0x1B4         # PlPinfo +0x1b4, +0x1b8, +0x1bc: the three database positions

# Type 3 (UV group 5, from record 36): index -> badge, as the routine picks it.
TYPE3_NAMES = {1: "FB", 3: "WB", 5: "SM", 7: "WG", 10: "GK", 11: "LSB", 12: "RSB", 13: "CB",
               14: "LWB", 15: "RWB", 16: "DM", 17: "LSM", 18: "RSM", 19: "AM", 20: "LWG",
               21: "RWG", 22: "FW"}

# --- the sheet -------------------------------------------------------------------

CELL = 24                       # cells step 24 pixels
ROWS_Y = (37, 55)               # the two position rows' top edges
STAFF_Y = 139                   # the staff row's top edge
TILE_W, TILE_H = 22, 11         # a badge's letter tile: x0+1..x0+22, y0+1..y0+11
RING_H = 13                     # the frame around a tile: y0..y0+12, x0..x0+23
BLANK = (1, 55)                 # row 2, cell 0: the grey blank cell, left as retail

# The captain and set-piece badges: (key, repainted rectangle, letter tile, kept
# triangle box) with rectangles as (x, y, w, h). A corner kick's triangle keeps
# its own two colours; every other pixel of the rectangle outside the tile
# takes the cell's background.
SPECIAL = (
    ("captain", (160, 140, 22, 16), (161, 141, 20, 14), None),
    ("sfk", (209, 123, 20, 14), (209, 123, 20, 14), None),
    ("lck", (232, 122, 22, 16), (236, 123, 17, 14), (232, 122, 5, 7)),
    ("pk", (185, 141, 20, 14), (185, 141, 20, 14), None),
    ("lfk", (209, 141, 20, 14), (209, 141, 20, 14), None),
    ("rck", (232, 140, 22, 16), (233, 141, 17, 14), (249, 140, 5, 7)),
)

# Lettering (the scratch redraw Nexxus chose, 2026-12-06): Roboto Condensed at
# weight 800, supersampled 16 times.
WEIGHT = 800
SUPER = 16
CAP, CAP_Q, TRACK, TOP_PAD = 10, 9, 1, 1        # badges; a label with a tail (Q) at 9 px
BIG, SMALL, SP_PAD = 12, 9, 1                   # captain and set pieces

# Labels per slot: the two position rows (row 2, cell 0, None, is the blank
# cell, left as retail: the game's text calls the forward FW, so the detail
# page draws the FW badge, Nexxus's choice, 2026-12-10), the staff row, then
# the captain and set pieces. Retail letters as each sheet draws them (Spanish
# repeats CCD and LI, kept); in the special badges a lower-case letter is a
# small capital.
_SPECIAL_EN = {"captain": "CPT", "sfk": "Sfk", "lck": "LCK", "pk": "Pk", "lfk": "Lfk", "rck": "RCK"}
_JAPANESE = {
    "rows": (("GK", "DF", "MF", "FW", "SB", "LSB", "RSB", "CB", "WB", "LWB"),
             (None, "RWB", "DM", "SM", "LSM", "RSM", "OM", "WG", "LWG", "RWG")),
    "staff": ("M", "AC", "PC", "GC", "YM", "SC"),
    "special": dict(_SPECIAL_EN, captain="CAP")}
_ENGLISH = {
    "rows": (("GK", "DF", "MF", "FW", "FB", "LSB", "RSB", "CB", "WB", "LWB"),
             (None, "RWB", "DM", "SM", "LSM", "RSM", "AM", "WG", "LWG", "RWG")),
    "staff": ("M", "AC", "PC", "GC", "YM", "SC"),
    "special": _SPECIAL_EN}
LABELS = {
    0: _JAPANESE, 1: _ENGLISH, 6: _ENGLISH,
    2: {"rows": (("GB", "DF", "MT", "AT", "AR", "AG", "AD", "AC", "AL", "ALG"),
                 (None, "ALD", "MD", "ML", "MLG", "MLD", "MO", "AI", "AIG", "AID")),
        "staff": ("M", "EA", "EP", "EG", "EJ", "RC"),
        "special": {"captain": "CPT", "sfk": "cfC", "lck": "TCG", "pk": "Py", "lfk": "cfL",
                    "rck": "TCD"}},
    3: {"rows": (("TW", "AW", "MF", "AG", "AV", "LAV", "RAV", "IV", "FV", "LFV"),
                 (None, "RFV", "DM", "SM", "LM", "RM", "OM", "FS", "LFS", "RFS")),
        "staff": ("M", "AT", "PT", "TT", "JT", "SC"),
        "special": {"captain": "KPT", "sfk": "Kfs", "lck": "LES", "pk": "Em", "lfk": "Dfs",
                    "rck": "RES"}},
    4: {"rows": (("POR", "DIF", "CEN", "ATT", "T", "TS", "TD", "DC", "ES", "LDS"),
                 (None, "LDD", "CD", "CE", "CES", "CED", "TQ", "A", "AS", "AD")),
        "staff": ("A", "VA", "F", "AP", "AG", "OS"),
        "special": {"captain": "CAP", "sfk": "pC", "lck": "CAS", "pk": "cR", "lfk": "pL",
                    "rck": "CAD"}},
    5: {"rows": (("POR", "DEF", "MED", "DEL", "DC", "DCI", "DCD", "CEN", "LI", "LII"),
                 (None, "LID", "CCD", "CCL", "CCI", "CCD", "CCO", "L", "LI", "LD")),
        "staff": ("E", "A", "F", "EP", "EJ", "OJ"),
        "special": {"captain": "CAP", "sfk": "tlC", "lck": "CI", "pk": "Pen", "lfk": "Tll",
                    "rck": "CD"}},
}


def labels(slot, jp=False):
    """The labels slot `slot` draws (on the Japanese release every slot is Japanese)."""
    return _JAPANESE if jp else LABELS[slot]


def badge_cells(slot, jp=False):
    """[(x0, y0, label)]: the top-left of every position and staff cell redrawn."""
    lab = labels(slot, jp)
    out = []
    for r, row in enumerate(lab["rows"]):
        for k, text in enumerate(row):
            if text is not None:
                out.append((1 + CELL * k, ROWS_Y[r], text))
    for k, text in enumerate(lab["staff"]):
        out.append((1 + CELL * k, STAFF_Y, text))
    return out


def _rect(x, y, w, h):
    return [(x + i, y + j) for j in range(h) for i in range(w)]


def _ring(x0, y0):
    return [(x, y) for y in range(y0, y0 + RING_H) for x in range(x0, x0 + CELL)
            if y in (y0, y0 + RING_H - 1) or x in (x0, x0 + CELL - 1)]


# --- lettering ----------------------------------------------------------------

_fonts = {}


def _font(face, weight=WEIGHT):
    if (face, weight) not in _fonts:
        from PIL import ImageFont
        f = ImageFont.truetype(face, 100 * SUPER // 10, layout_engine=ImageFont.Layout.BASIC)
        try:
            f.set_variation_by_axes([weight])
        except (OSError, AttributeError):
            pass
        _fonts[face, weight] = f
    return _fonts[face, weight]


def render(face, text, width, height, cap, small, pad, track=TRACK):
    """(coverage, squeeze, lost): `text` as an 8-bit coverage picture of
    width x height pixels. Capitals are `cap` pixels tall, lower-case letters
    small capitals `small` pixels tall, on one baseline `pad` + `cap` pixels
    down; letters `track` pixels apart, squeezed sideways to fit and placed
    within half a pixel of centre where their stems land most squarely on
    pixel columns. `lost` is the coverage left outside the picture, in
    pixels."""
    from PIL import Image, ImageDraw
    S = SUPER
    font = _font(face)
    cap_big = -font.getbbox("H", anchor="ls")[1]
    glyphs = []
    for ch in text:
        scale = (cap if ch.isupper() or not ch.isalpha() else small) * S / cap_big
        b = font.getbbox(ch.upper(), anchor="ls")
        img = Image.new("L", (b[2] - b[0] + 4, b[3] - b[1] + 4), 0)
        ImageDraw.Draw(img).text((2 - b[0], 2 - b[1]), ch.upper(), font=font, fill=255, anchor="ls")
        img = img.crop(img.getbbox())
        w, h = max(1, round(img.width * scale)), max(1, round(img.height * scale))
        glyphs.append((img.resize((w, h), Image.LANCZOS), round(b[1] * scale)))
    total = sum(g.width for g, _ in glyphs) + track * S * (len(glyphs) - 1)
    sx = min(1.0, width * S / total)
    H = height * S
    canvas = Image.new("L", (int(total) + 2, H * 2), 0)
    base = round((pad + cap) * S)
    x = 0.0
    for g, top in glyphs:
        canvas.paste(g, (round(x), base + top), g)
        x += g.width + track * S
    lost = sum(canvas.crop((0, H, canvas.width, 2 * H)).tobytes()) / 255 / (S * S)
    canvas = canvas.crop((0, 0, canvas.width, H))
    if sx < 1.0:
        canvas = canvas.resize((max(1, round(canvas.width * sx)), H), Image.LANCZOS)
    left = (width - canvas.width / S) / 2
    best = None
    for d in range(-S // 2, S // 2 + 1):
        off = round(left * S) + d
        if canvas.width >= width * S - S // 2:
            off = (width * S - canvas.width) // 2      # full width: no room to move
        elif off < 0 or off + canvas.width > width * S:
            continue
        full = Image.new("L", (width * S, H), 0)
        full.paste(canvas, (off, 0))
        cand = full.resize((width, height), Image.BOX)
        score = sum(v * v for v in cand.tobytes()) - 4 * abs(d) * 255
        if best is None or score > best[0]:
            best = (score, cand)
    return best[1], sx, lost


# --- the shirt numbers ----------------------------------------------------------

# Icon type 0, the number badge (DOC/ICON_SHEET.md#the-number-badge), draws a
# one-digit number with a cell of UV group 2 (records 11-20: 14x16 cells side by
# side from (81,20)) and each digit of a two-digit number with a cell of group 3
# (records 21-30: 7x16 cells at x 1 + 8k, a free column between them). The code
# puts the cells at fixed offsets in the badge (x 3; x 3 and 10), so a cell's
# width is all the room its digit has and nothing else spaces them.
DIGIT_ROWS = (("one", 81, 14, 14), ("two", 1, 8, 7))   # name, first x, step, cell width
DIGIT_Y, DIGIT_H = 20, 16
# Roboto Condensed weights near the retail digits' ink (Nexxus's choice of
# face, 2026-12-06): the one-digit row's total opacity 1% above retail's, the
# two-digit row's 6% (at 500 it matches but reads thinner than retail).
DIGIT_WEIGHT = {"one": 700, "two": 600}


def digit_cells():
    """[(row, digit, x0, y0, w, h)]: every digit cell of the sheet."""
    return [(row, d, x + step * d, DIGIT_Y, w, DIGIT_H)
            for row, x, step, w in DIGIT_ROWS for d in range(10)]


def ink_box(idx, pal, x0, y0, w, h):
    """(left, right, top, bottom), inclusive, of the pixels of a cell that are
    not transparent; None for an empty cell."""
    pts = [(x, y) for y in range(y0, y0 + h) for x in range(x0, x0 + w)
           if pal[idx[y * SIZE + x]][3]]
    if not pts:
        return None
    return (min(p[0] for p in pts), max(p[0] for p in pts),
            min(p[1] for p in pts), max(p[1] for p in pts))


def optical_centre(idx, pal, x0, y0, w, h, box):
    """Where a cell's ink looks centred, in pixels from the cell's left edge: halfway
    between its ink box's centre and its opacity-weighted centre (a 4, its stem on the
    right, looks right of its box's centre)."""
    tot = mom = 0.0
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            a = pal[idx[y * SIZE + x]][3]
            tot += a
            mom += a * (x - x0 + 0.5)
    return ((box[0] + box[1] + 1) / 2 - x0 + mom / tot) / 2


def _coverage_centre(img):
    """The optical centre of an 8-bit coverage picture, in its own pixels from its left
    edge, by optical_centre's rule (the picture is the ink's box)."""
    px = img.load()
    tot = mom = 0.0
    for y in range(img.height):
        for x in range(img.width):
            tot += px[x, y]
            mom += px[x, y] * (x + 0.5)
    return (img.width / 2 + (mom / tot if tot else img.width / 2)) / 2


def _digit_glyph(face, weight, ch):
    """(image, left, top): the ink of digit `ch` at the font's size, `left`
    and `top` its offset from the pen at the baseline."""
    from PIL import Image, ImageDraw
    font = _font(face, weight)
    b = font.getbbox(ch, anchor="ls")
    pad = 8
    img = Image.new("L", (b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad), 0)
    ImageDraw.Draw(img).text((pad - b[0], pad - b[1]), ch, font=font, fill=255, anchor="ls")
    box = img.getbbox()
    return img.crop(box), box[0] - (pad - b[0]), box[1] - (pad - b[1])


def render_digits(face, row, boxes):
    """{digit: (coverage, info)} for one row: each digit as an 8-bit coverage
    picture of its whole cell, `boxes` {digit: (x0, y0, w, h, ink box)} the
    retail cells, their ink and its optical centre. The digits share one
    height (the retail digits' rows), one baseline (under their lowest row)
    and one sideways squeeze, the largest that keeps every digit within its
    retail ink's columns. Each digit is centred on its own: its optical
    centre (optical_centre's rule) goes to the row's middle retail optical
    centre, since a one-digit number stands alone in its badge and a font's
    tabular pen position left Roboto's 4 a pixel and a half right (Nexxus's
    report, 2026-12-10); a digit that would leave its retail columns is
    moved inside them. Each then moves by under half a pixel to where its
    stems land most squarely on pixel columns. `info` is (ink width in
    pixels, squeeze, ink lost outside the retail rows in pixels)."""
    from PIL import Image
    S = SUPER
    weight = DIGIT_WEIGHT[row]
    any_box = next(iter(boxes.values()))
    y_c = any_box[1]
    top = min(b[4][2] for b in boxes.values()) - y_c
    bottom = max(b[4][3] for b in boxes.values()) - y_c + 1       # the baseline
    flat = _digit_glyph(face, weight, "7")                        # a flat top: the figure height
    scale = (bottom - top) * S / -flat[2]
    glyphs = {d: _digit_glyph(face, weight, str(d)) for d in boxes}
    widths = {d: g[0].width * scale for d, g in glyphs.items()}
    sx = min(1.0, min((b[4][1] - b[4][0] + 1) * S / widths[d] for d, b in boxes.items()))
    centres = sorted(b[5] for b in boxes.values())
    target = centres[len(centres) // 2] * S                       # the row's middle retail centre
    out = {}
    for d, (x0, y0, w, h, ink, _) in boxes.items():
        img, _, gtop = glyphs[d]
        gw = max(1, round(img.width * scale * sx))
        gh = max(1, round(img.height * scale))
        g = img.resize((gw, gh), Image.LANCZOS)
        lo, hi = (ink[0] - x0) * S, (ink[1] - x0 + 1) * S - gw
        want = min(max(round(target - _coverage_centre(g)), lo), max(lo, hi))
        gy = bottom * S + round(gtop * scale)
        best = None
        for off in range(want - S // 2, want + S // 2 + 1):
            if off < lo or off > max(lo, hi):
                continue
            canvas = Image.new("L", (w * S, h * S), 0)
            canvas.paste(g, (off, gy))
            cand = canvas.resize((w, h), Image.BOX)
            score = sum(v * v for v in cand.tobytes()) - 4 * abs(off - want) * 255
            if best is None or score > best[0]:
                best = (score, cand, canvas)
        _, cand, canvas = best
        # Ink outside the retail rows (a round figure's overshoot) is cut.
        rows_in = canvas.crop((0, (ink[2] - y0) * S, w * S, (ink[3] - y0 + 1) * S))
        lost = (sum(canvas.tobytes()) - sum(rows_in.tobytes())) / 255 / (S * S)
        px = cand.load()
        for y in range(h):
            if not ink[2] - y0 <= y <= ink[3] - y0:
                for x in range(w):
                    px[x, y] = 0
        out[d] = (cand, (gw / S, sx, lost))
    return out


def _alpha_ramp(pal, idx, cells, ink_rgb, bg):
    """[(t, index)]: the indices `cells` use with the ink's colour, t its
    opacity from 0 (`bg`) to 1."""
    use = collections.Counter(idx[y * SIZE + x] for reg in cells for x, y in reg)
    top = max(pal[i][3] for i in use if pal[i][:3] == ink_rgb)
    ramp = {0.0: bg}
    for i, _ in use.most_common():
        if pal[i][:3] == ink_rgb and pal[i][3]:
            ramp.setdefault(pal[i][3] / top, i)
    return sorted(ramp.items())


def draw_digits(idx, old, pal, face, report):
    """Redraw the digit cells of the sheet in `idx` (its retail pixels `old`):
    each cell keeps its own background index and every ink pixel takes an
    index the digit cells already use for their ink, by opacity. `report`
    gets (row, digit, retail ink width, new ink width, squeeze, lost ink)."""
    cells = digit_cells()
    regs = [_rect(x0, y0, w, h) for _, _, x0, y0, w, h in cells]
    opaque = collections.Counter(old[y * SIZE + x] for reg in regs for x, y in reg
                                 if pal[old[y * SIZE + x]][3])
    ink_rgb = pal[max(opaque, key=lambda i: (pal[i][3], opaque[i]))][:3]
    for row, _, _, _ in DIGIT_ROWS:
        boxes = {}
        for r, d, x0, y0, w, h in cells:
            if r == row:
                box = ink_box(old, pal, x0, y0, w, h)
                if box is None:
                    raise ValueError("the %s-digit cell of %d is empty" % (row, d))
                boxes[d] = (x0, y0, w, h, box, optical_centre(old, pal, x0, y0, w, h, box))
        drawn = render_digits(face, row, boxes)
        for d, (x0, y0, w, h, box, _) in boxes.items():
            reg = _rect(x0, y0, w, h)
            bg = collections.Counter(old[y * SIZE + x] for x, y in reg).most_common(1)[0][0]
            ramp = _alpha_ramp(pal, old, regs, ink_rgb, bg)
            cov, (gw, sx, lost) = drawn[d]
            for x, y in reg:
                idx[y * SIZE + x] = bg
            _paint(idx, cov, x0, y0, ramp)
            report.append((row, d, box[1] - box[0] + 1, gw, sx, lost))


# --- drawing on palette indices ---------------------------------------------

def _lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _ramp(pal, idx, regions, bg):
    """[(t, index)]: the colours of `regions` (lists of (x, y)) on the line
    from palette index `bg` to the brightest colour there, t from 0 (the
    background) to 1 (the ink), each by the index the regions use most for
    it."""
    use = collections.Counter(idx[y * SIZE + x] for reg in regions for x, y in reg)
    by_colour = {}
    for i, n in use.most_common():
        by_colour.setdefault(pal[i][:3], i)
    b = pal[bg][:3]
    ink = max(by_colour, key=_lum)
    v = [k - c for k, c in zip(ink, b)]
    vv = sum(a * a for a in v) or 1
    ramp = {0.0: bg, 1.0: by_colour[ink]}
    for c, i in by_colour.items():
        d = [x - y for x, y in zip(c, b)]
        t = sum(p * q for p, q in zip(d, v)) / vv
        off = sum((p - t * q) ** 2 for p, q in zip(d, v)) ** 0.5
        if -0.02 <= t <= 1.02 and off <= 0.12 * vv ** 0.5:
            ramp.setdefault(min(1.0, max(0.0, t)), i)
    return sorted(ramp.items())


def _paint(idx, cov, x0, y0, ramp):
    px = cov.load()
    for y in range(cov.height):
        for x in range(cov.width):
            c = px[x, y] / 255
            idx[(y0 + y) * SIZE + x0 + x] = min(ramp, key=lambda r: abs(r[0] - c))[1]


def changed_mask(slot, jp=False):
    """Every pixel the redraw may change: the badges' tiles and frames and
    the special badges' rectangles (their triangles too,
    which keep their colours)."""
    m = set()
    for x0, y0, _ in badge_cells(slot, jp):
        m.update(_rect(x0 + 1, y0 + 1, TILE_W, TILE_H))
        m.update(_ring(x0, y0))
    for _, r, _, _ in SPECIAL:
        m.update(_rect(*r))
    for _, _, x0, y0, w, h in digit_cells():
        m.update(_rect(x0, y0, w, h))
    return m


def draw_sheet(blob, slot, face, jp=False, report=None, digits=None):
    """The sheet `blob` (an SVR) with slot `slot`'s badges and digits redrawn
    in `face`. `report`, a list, gets a (label, squeeze, lost ink) for each
    label; `digits` the lines of draw_digits."""
    tex = svr.parse_svr(blob)
    if (tex.width, tex.height, tex.bpp) != (SIZE, SIZE, 8):
        raise ValueError("the icon sheet is %dx%d, %d bpp, not %dx%d at 8 bpp"
                         % (tex.width, tex.height, tex.bpp, SIZE, SIZE))
    palette_bytes, levels, pads, tail = tex.split()
    old = levels[0]
    idx = bytearray(old)
    pal = tex.palette()
    lab = labels(slot, jp)
    cells = badge_cells(slot, jp)
    report = [] if report is None else report

    # The position and staff badges: one grey ramp from the blank tile to the
    # brightest ink of every tile.
    tiles = [_rect(x0 + 1, y0 + 1, TILE_W, TILE_H) for x0, y0, _ in cells]
    bg = old[(BLANK[1] + 1 + TILE_H // 2) * SIZE + BLANK[0] + 11]
    ramp = _ramp(pal, old, tiles, bg)
    for x0, y0, text in cells:
        ring = _ring(x0, y0)
        frame = collections.Counter(old[y * SIZE + x] for x, y in ring).most_common(1)[0][0]
        for x, y in ring:                       # the retail leftovers next to the tile
            idx[y * SIZE + x] = frame
        cap = CAP_Q if "Q" in text else CAP
        cov, sx, lost = render(face, text, TILE_W, TILE_H, cap, cap, TOP_PAD)
        _paint(idx, cov, x0 + 1, y0 + 1, ramp)
        report.append((text, sx, lost))

    # The captain and the set pieces: each cell's own background, the ink of
    # its kind (yellow captain, green set pieces).
    kinds = {"captain": ["captain"], "set": [k for k, _, _, _ in SPECIAL if k != "captain"]}
    tiles_of = {k: _rect(*t) for k, _, t, _ in SPECIAL}
    for key, rect, tile, tri in SPECIAL:
        text = lab["special"][key]
        kind = "captain" if key == "captain" else "set"
        back = old[tile[1] * SIZE + tile[0]]
        ramp = _ramp(pal, old, [tiles_of[k] for k in kinds[kind]], back)
        keep = set()
        if tri:
            # the triangle's fill and edge: the two ends of its box's top row
            corner = {old[tri[1] * SIZE + tri[0]], old[tri[1] * SIZE + tri[0] + tri[2] - 1]}
            keep = {(x, y) for x, y in _rect(*tri) if old[y * SIZE + x] in corner}
        for x, y in _rect(*rect):
            if (x, y) not in keep:
                idx[y * SIZE + x] = back
        cov, sx, lost = render(face, text, tile[2], tile[3], BIG, SMALL, SP_PAD)
        _paint(idx, cov, tile[0], tile[1], ramp)
        for x, y in keep:                       # the triangle stays on top
            idx[y * SIZE + x] = old[y * SIZE + x]
        report.append((text, sx, lost))

    # The shirt numbers' digits.
    draw_digits(idx, old, pal, face, [] if digits is None else digits)

    body = tex.join(palette_bytes, [bytes(idx)] + list(levels[1:]), pads, tail)
    return svr.encode_svr(tex, body)


_drawn = {}


def pack_bytes(pack, slot, face, jp=False, base=None):
    """The GP_ICON<slot>.CSP `pack` with its sheet redrawn: on the PAL
    release slot 1 takes `base` (slot 6's sheet, entry 1 of GP_ICON6.CSP)
    redrawn as slot 6. The pack keeps its length. Drawn sheets are kept per
    face, so a build draws each once."""
    ents, _ = csp.split_csp(pack)
    blob = ents[TEXTURE_ENTRY][0]
    draw_slot = slot
    if not jp and slot == ENGLISH:
        if base is None:
            raise ValueError("the English pack takes slot 6's sheet: give it as base")
        blob, draw_slot = base, DUTCH
    key = (face, draw_slot, jp, blob)
    if key not in _drawn:
        _drawn[key] = draw_sheet(blob, draw_slot, face, jp)
    new = csp.replace_entry(pack, TEXTURE_ENTRY, _drawn[key])
    if len(new) != len(pack):
        raise ValueError("the pack changed length")
    return new


# --- the detail page's routine --------------------------------------------------

def _i(op, rs, rt, imm):
    return op << 26 | rs << 21 | rt << 16 | imm & 0xFFFF


def _r(fn, rs, rt, rd, sa=0):
    return rs << 21 | rt << 16 | rd << 11 | sa << 6 | fn


def badge_words(epos=APOS2EPOS, side=APOS2SIDE):
    """The routine at ROUTINE that the detail page calls instead of
    ConvertPositionType0(IconData *a0, PlPinfo *a1): IconData +0 takes the
    type 3 index of the player's main position (+0x1b4): 1, 3, 5 or 7 (FB,
    WB, SM, WG) when the second or third position (+0x1b8, +0x1bc) is the
    same kind on the other side, else the position + 10 (GK 10 ... RWG 21,
    FW 22; GK for 13 or anything out of range, as retail's
    Apos2Pos). A leaf: it writes IconData +0 only and changes v0, v1 and a2.
    `epos` and `side` are the build's Apos2Epos and Apos2Side tables."""
    V0, V1, A0, A1, A2, RA = 2, 3, 4, 5, 6, 31
    hi = lambda a: (a + 0x8000) >> 16 & 0xFFFF          # noqa: E731
    P = PINFO_POSITIONS
    code = [
        ("i", 0x23, A1, V0, P),             # lw    v0, 0x1b4(a1): the main position
        ("i", 0x0B, V0, V1, 13),            # sltiu v1, v0, 13
        ("b", 4, V1, 0, "none"),            # beq   v1, zero, none
        ("i", 0x0F, 0, V1, hi(side)),       # lui   v1, hi(Apos2Side)
        ("r", 0x21, V1, V0, V1),            # addu  v1, v1, v0
        ("i", 0x20, V1, V1, side),          # lb    v1, lo(Apos2Side)(v1)
        ("b", 4, V1, 0, "single"),          # beq   v1, zero, single (a centre position)
        ("i", 0x09, V1, V1, -1),            # addiu v1, v1, -1
        ("r", 0x00, 0, V1, V1, 1),          # sll   v1, v1, 1
        ("r", 0x23, V0, V1, V1),            # subu  v1, v0, v1
        ("i", 0x09, V1, V1, 1),             # addiu v1, v1, 1: the other side (left m+1, right m-1)
        ("i", 0x23, A1, A2, P + 4),         # lw    a2, 0x1b8(a1)
        ("b", 4, A2, V1, "both"),           # beq   a2, v1, both
        ("i", 0x0F, 0, A2, hi(epos)),       # lui   a2, hi(Apos2Epos)
        ("i", 0x23, A1, A2, P + 8),         # lw    a2, 0x1bc(a1)
        ("b", 5, A2, V1, "single"),         # bne   a2, v1, single
        ("i", 0x0F, 0, A2, hi(epos)),       # lui   a2, hi(Apos2Epos)
        "both",
        ("r", 0x21, A2, V0, A2),            # addu  a2, a2, v0
        ("i", 0x20, A2, V0, epos),          # lb    v0, lo(Apos2Epos)(a2): FB, WB, SM or WG
        ("r", 0x08, RA, 0, 0),              # jr    ra
        ("i", 0x2B, A0, V0, 0),             # sw    v0, 0(a0)
        "none",
        ("i", 0x09, 0, V0, 0),              # addiu v0, zero, 0: as GK
        "single",
        ("i", 0x09, V0, V0, 10),            # addiu v0, v0, 10
        ("r", 0x08, RA, 0, 0),              # jr    ra
        ("i", 0x2B, A0, V0, 0),             # sw    v0, 0(a0)
    ]
    where, n = {}, 0
    for c in code:
        if isinstance(c, str):
            where[c] = n
        else:
            n += 1
    out = []
    for c in code:
        if isinstance(c, str):
            continue
        if c[0] == "i":
            out.append(_i(c[1], c[2], c[3], c[4]))
        elif c[0] == "r":
            out.append(_r(c[1], *c[2:]))
        else:
            out.append(_i(c[1], c[2], c[3], where[c[4]] - len(out) - 1))
    return out


def tables_of(exe_path):
    """(Apos2Epos, Apos2Side) addresses in the executable at `exe_path` (PAL's,
    or the Japanese build's found by gamever)."""
    import gamever
    return gamever.at(exe_path, APOS2EPOS, 16), gamever.at(exe_path, APOS2SIDE, 16)


def model(main, second, third, epos, side):
    """The type 3 index the routine should pick (DOC/ICON_SHEET.md#the-detail-page)."""
    if not 0 <= main < 13:
        return 10
    if side[main]:
        other = main + 1 if side[main] == 1 else main - 1
        if other in (second, third):
            return epos[main]
    return main + 10


# --- commands -------------------------------------------------------------------

def _is_jp_folder(folder):
    sheets = []
    for n in (0, 1):
        with open(os.path.join(folder, PACK % n), "rb") as g:
            sheets.append(csp.split_csp(g.read())[0][TEXTURE_ENTRY][0])
    return sheets[0] == sheets[1]


def _slot_of(path):
    name = os.path.basename(path).upper()
    if not (name.startswith("GP_ICON") and name.endswith(".CSP") and name[7:-4].isdigit()):
        raise ValueError("%s is not a GP_ICON<n>.CSP" % path)
    return int(name[7:-4])


def _check(path, face, jp):
    """Lines and problems for one pack."""
    slot = _slot_of(path)
    with open(path, "rb") as g:
        pack = g.read()
    base = None
    if not jp and slot == ENGLISH:
        with open(os.path.join(os.path.dirname(path), PACK % DUTCH), "rb") as g:
            base = csp.split_csp(g.read())[0][TEXTURE_ENTRY][0]
    report, digits = [], []
    draw_slot = DUTCH if base is not None else slot
    blob_in = base if base is not None else csp.split_csp(pack)[0][TEXTURE_ENTRY][0]
    drawn = draw_sheet(blob_in, draw_slot, face, jp, report, digits)
    new = csp.replace_entry(pack, TEXTURE_ENTRY, drawn)
    problems = []
    if len(new) != len(pack):
        problems.append("the pack is %d bytes, was %d" % (len(new), len(pack)))
    old_e, old_tail = csp.split_csp(pack)
    new_e, new_tail = csp.split_csp(new)
    if old_tail != new_tail or len(old_e) != len(new_e):
        problems.append("the pack's layout changed")
    for i, (a, b) in enumerate(zip(old_e, new_e)):
        if i != TEXTURE_ENTRY and a != b:
            problems.append("entry %d changed" % i)
    t_in = svr.parse_svr(blob_in)
    t_new = svr.parse_svr(new_e[TEXTURE_ENTRY][0])
    if t_in.split()[0] != t_new.split()[0]:
        problems.append("the palette changed")
    if len(new_e[TEXTURE_ENTRY][0]) != len(old_e[TEXTURE_ENTRY][0]):
        problems.append("the sheet is %d bytes, was %d" % (len(new_e[TEXTURE_ENTRY][0]),
                                                            len(old_e[TEXTURE_ENTRY][0])))
    a, b = t_in.split()[1][0], t_new.split()[1][0]
    mask = changed_mask(draw_slot, jp)
    inside = outside = 0
    for y in range(SIZE):
        for x in range(SIZE):
            if a[y * SIZE + x] != b[y * SIZE + x]:
                if (x, y) in mask:
                    inside += 1
                else:
                    outside += 1
    if outside:
        problems.append("%d pixels outside the badges and digits changed" % outside)
    leftovers = 0
    for x0, y0, _ in badge_cells(draw_slot, jp):
        ring = _ring(x0, y0)
        frame = collections.Counter(a[y * SIZE + x] for x, y in ring).most_common(1)[0][0]
        leftovers += sum(1 for x, y in ring if a[y * SIZE + x] != frame)
    for text, sx, lost in report:
        if lost > 1.0:
            problems.append("%s loses %.1f pixels of ink below its tile" % (text, lost))
    squeezed = ", ".join("%s %.2f" % (t, sx) for t, sx, _ in report if sx < 1)
    retail = ""
    if base is not None:
        r = svr.parse_svr(old_e[TEXTURE_ENTRY][0]).split()[1][0]
        retail = "; %d pixels differ from slot %d's retail sheet (slot %d's, redrawn)" % (
            sum(1 for p, q in zip(r, b) if p != q), slot, DUTCH)
    lines = ["%s (slot %d%s): %d labels, %d pixels changed in the badges and digits, %d outside; "
             "%d frame leftovers cleaned; %d bytes%s"
             % (os.path.basename(path), slot, ", Japanese" if jp else "", len(report), inside,
                outside, leftovers, len(new), retail),
             "  labels: " + " ".join(t for t, _, _ in report),
             "  squeezed: " + (squeezed or "none")]
    worst = max(report, key=lambda r: r[2])
    lines.append("  most ink below a tile: %s %.1f pixels (a round letter's overshoot)"
                 % (worst[0], worst[2]) if worst[2] else "  no ink below a tile")
    # The digits: each new digit's ink inside its retail digit's ink box, one
    # squeeze a row, and the cell's own background kept.
    pal = t_in.palette()
    for row, _, _, _ in DIGIT_ROWS:
        mine = [r for r in digits if r[0] == row]
        if len(mine) != 10:
            problems.append("%s-digit row: %d digits drawn" % (row, len(mine)))
            continue
        widths = []
        for r, d, x0, y0, w, h in digit_cells():
            if r != row:
                continue
            old_box, new_box = ink_box(a, pal, x0, y0, w, h), ink_box(b, pal, x0, y0, w, h)
            if new_box is None:
                problems.append("%s-digit %d: no ink" % (row, d))
                continue
            if not (old_box[0] <= new_box[0] and new_box[1] <= old_box[1]
                    and old_box[2] <= new_box[2] and new_box[3] <= old_box[3]):
                problems.append("%s-digit %d: ink x %d-%d, y %d-%d leaves the retail digit's "
                                "x %d-%d, y %d-%d" % ((row, d) + new_box + old_box))
            bg_a = collections.Counter(a[y * SIZE + x] for x, y in _rect(x0, y0, w, h)).most_common(1)[0][0]
            bg_b = collections.Counter(b[y * SIZE + x] for x, y in _rect(x0, y0, w, h)).most_common(1)[0][0]
            if bg_a != bg_b:
                problems.append("%s-digit %d: background index %d, was %d" % (row, d, bg_b, bg_a))
            widths.append("%d %d/%d" % (d, new_box[1] - new_box[0] + 1, old_box[1] - old_box[0] + 1))
        squeezes = {round(s, 6) for _, _, _, _, s, _ in mine}
        if len(squeezes) != 1:
            problems.append("%s-digit row: %d different squeezes" % (row, len(squeezes)))
        lost = max(mine, key=lambda r: r[5])
        if lost[5] > 1.0:
            problems.append("%s-digit %d loses %.1f pixels of ink" % (row, lost[1], lost[5]))
        lines.append("  %s-digit cells (ink width new/retail): %s; squeeze %.2f; weight %d; "
                     "most ink cut: %d %.1f pixels"
                     % (row, ", ".join(widths), mine[0][4], DIGIT_WEIGHT[row], lost[1], lost[5]))
    return lines, problems


def cmd_info(target, face, jp):
    if os.path.isdir(target):
        jp = jp or _is_jp_folder(target)
        paths = [os.path.join(target, PACK % n) for n in range(SLOTS)]
    else:
        paths = [target]
    bad = 0
    for p in paths:
        try:
            lines, problems = _check(p, face, jp)
        except (ValueError, struct.error, OSError) as e:
            lines, problems = ["%s:" % os.path.basename(p)], [str(e)]
        for line in lines:
            print(line)
        for q in problems:
            print("  !! " + q)
        bad += len(problems)
    return 1 if bad else 0


def sheet_image(blob):
    from PIL import Image
    tex = svr.parse_svr(blob)
    img = Image.new("RGBA", (tex.width, tex.height))
    img.putdata(tex.pixels())
    return img


def cmd_png(path, face, out, jp, scale):
    from PIL import Image
    slot = _slot_of(path)
    with open(path, "rb") as g:
        pack = g.read()
    base = None
    if not jp and slot == ENGLISH:
        with open(os.path.join(os.path.dirname(path), PACK % DUTCH), "rb") as g:
            base = csp.split_csp(g.read())[0][TEXTURE_ENTRY][0]
    new = pack_bytes(pack, slot, face, jp, base)
    a = sheet_image(csp.split_csp(pack)[0][TEXTURE_ENTRY][0])
    b = sheet_image(csp.split_csp(new)[0][TEXTURE_ENTRY][0])
    both = Image.new("RGBA", (2 * SIZE + 8, SIZE), (255, 0, 255, 255))
    both.paste(a, (0, 0))
    both.paste(b, (SIZE + 8, 0))
    both = both.resize((both.width * scale, both.height * scale), Image.NEAREST)
    both.save(out)
    print("wrote %s: retail (left) and redrawn (right), %d times the size" % (out, scale))
    return 0


def cmd_selftest(exe_path):
    import sles_disasm
    import nexxussponsors
    elf = sles_disasm.Elf(exe_path)
    epos_at, side_at = tables_of(exe_path)
    epos = [b - 256 if b > 127 else b for b in elf.data[elf.v2f(epos_at):elf.v2f(epos_at) + 16]]
    side = [b - 256 if b > 127 else b for b in elf.data[elf.v2f(side_at):elf.v2f(side_at) + 16]]
    code = badge_words(epos_at, side_at)
    bad, runs = [], 0
    # The digit cells (DOC/ICON_SHEET.md#the-number-badge): UV groups 2 and 3
    # of the build's table against digit_cells().
    import gamever
    uv_at, starts_at = gamever.at(exe_path, UV_TABLE, 0x40), gamever.at(exe_path, GROUP_STARTS, 0x20)
    starts = struct.unpack("<16I", elf.data[elf.v2f(starts_at):elf.v2f(starts_at) + 64])
    for group, row in ((2, "one"), (3, "two")):
        for r, d, x0, y0, w, h in digit_cells():
            if r != row:
                continue
            o = elf.v2f(uv_at + 16 * (starts[group] + d))
            rect = tuple(round(v * SIZE, 3) for v in struct.unpack("<4f", elf.data[o:o + 16]))
            if rect != (x0, y0, x0 + w, y0 + h):
                bad.append("UV group %d, digit %d: %s, expected %s" % (group, d, rect, (x0, y0, x0 + w, y0 + h)))
    print("digit cells: UV groups 2 and 3 (records %d-%d, %d-%d of the table at 0x%x) %s"
          % (starts[2], starts[2] + 9, starts[3], starts[3] + 9, uv_at,
             "match digit_cells" if not bad else "!! differ"))
    print("routine at 0x%x: %d words; Apos2Epos 0x%x, Apos2Side 0x%x" % (ROUTINE, len(code), epos_at, side_at))
    stores = []

    class Cpu(nexxussponsors.Cpu):
        def st(self, a, v, n):
            stores.append((a, n))
            super().st(a, v, n)

    cpu = Cpu(0x800000)
    cpu.load(ROUTINE, struct.pack("<%dI" % len(code), *code))
    cpu.load(epos_at, bytes(b & 0xFF for b in epos))
    cpu.load(side_at, bytes(b & 0xFF for b in side))
    icon, pinfo, back = 0x600000, 0x700000, 0x7FFF00
    values = list(range(16)) + [-1, 0x7FFFFFFF, -0x80000000]
    for m in values:
        for s in values:
            for t in values:
                del stores[:]
                cpu.r = [(0x1111111111 * (k + 1)) & ((1 << 64) - 1) for k in range(32)]
                cpu.r[0], cpu.r[4], cpu.r[5], cpu.r[31] = 0, icon, pinfo, back
                before = list(cpu.r)
                cpu.st(icon, 0x5A5A5A5A, 4)
                cpu.st(icon + 4, 0x12345678, 4)
                cpu.st(icon + 8, 0x9ABCDEF0, 4)
                for k, v in enumerate((m, s, t)):
                    cpu.st(pinfo + PINFO_POSITIONS + 4 * k, v & 0xFFFFFFFF, 4)
                del stores[:]
                cpu.run(ROUTINE, back, limit=100)
                runs += 1
                got = cpu.ld(icon, 4)
                want = model(m, s, t, epos, side)
                if got != want:
                    bad.append("main %d, %d, %d: index %d, expected %d" % (m, s, t, got, want))
                if stores != [(icon, 4)]:
                    bad.append("main %d, %d, %d: stores %s" % (m, s, t, stores))
                if (cpu.ld(icon + 4, 4), cpu.ld(icon + 8, 4)) != (0x12345678, 0x9ABCDEF0):
                    bad.append("main %d, %d, %d: IconData +4/+8 changed" % (m, s, t))
                moved = [k for k in range(32) if cpu.r[k] != before[k] and k not in (2, 3, 6)]
                if moved:
                    bad.append("main %d, %d, %d: registers %s changed" % (m, s, t, moved))
    print("%d position triples run: %d problems" % (runs, len(bad)))
    # The players of the database under each badge.
    import pbdata
    root = os.path.dirname(os.path.dirname(os.path.abspath(exe_path)))
    iso = os.path.basename(os.path.dirname(os.path.abspath(exe_path)))
    dat = os.path.join(root, "DAT" + iso[3:])
    counts = collections.Counter()
    # The Japanese release reads PBDATA_JP.PAC (PAL's has no records).
    names = ("PBDATA_JP.PAC", "PBDATA_EU.PAC") if iso.upper().endswith("_JP") else ("PBDATA_EU.PAC",)
    for name in names:
        path = os.path.join(dat, "PARAM", name)
        if not os.path.isfile(path):
            continue
        db = pbdata.PbData(path)
        if not db.data:
            continue
        for r in db.records("players"):
            p = list(r.fields["position"])
            counts[TYPE3_NAMES.get(model(p[0], p[1], p[2], epos, side), "?")] += 1
        print("%s: %d players: %s" % (os.path.relpath(path, root).replace(os.sep, "/"),
                                      sum(counts.values()),
                                      ", ".join("%s %d" % kv for kv in counts.most_common())))
        break
    for line in bad[:20]:
        print("  !! " + line)
    if len(bad) > 20:
        print("  !! %d more" % (len(bad) - 20))
    print("selftest: %s" % ("all right" if not bad else "!! %d problems" % len(bad)))
    return 1 if bad else 0


def main(argv):
    args = argv[1:]
    jp = "--jp" in args
    if jp:
        args.remove("--jp")
    scale = 4
    if "--scale" in args:
        i = args.index("--scale")
        scale = int(args[i + 1])
        del args[i:i + 2]
    if len(args) == 3 and args[0] == "info":
        return cmd_info(args[1], args[2], jp)
    if len(args) == 4 and args[0] == "png":
        return cmd_png(args[1], args[2], args[3], jp, scale)
    if len(args) == 2 and args[0] == "selftest":
        return cmd_selftest(args[1])
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
