# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""The intro screens: the four pictures the game shows before the title, redrawn for the
LMASTER Mod, for Let's Make a Soccer Team! (PS2). Nexxus's idea and choices, 2026-12-08
(DOC/LMASTER_MOD.md#intro-screens).

The screens are the four 512x512 textures of the FC_EURO_LOGO scene, one scene per
language slot (ACROBATA/ACROBATAPACKFILE.PAC entries FC_EURO_LOGO_<jp|uk|fr|ge|it|sp|du>.bin;
DOC/ACROBATA_DIR.md), each an opaque white picture with black text:

    +0x1cc0   4bpp  "Presented by SEGA"            (the Japanese slot's in another blue)
    +0x21d30  8bpp  the LFP, Eredivisie and Gouden Gids licences (every slot alike)
    +0x61f60  4bpp  the adidas trade marks          (the Japanese slot words them in three lines)
    +0x81fd0  4bpp  FIFPro, the four clubs, "all other company names" (every slot alike)

The LMASTER screens keep the retail lines LMAST Realism kept, moved as they are (whole rows
of pixels, so they keep the game's own lettering), and add, in Roboto Condensed:

    SEGA    "LMASTER Mod by" and the Nexxus Drako Multimedia logo under SEGA's line
    values  the Acknowledgement of Country and queer by design, each with its flag, in place
            of the LFP, Eredivisie and Gouden Gids licences
    adidas  the LMASTER disclaimer and the AI usage line, with 0RWX's black AI:X badge,
            under the adidas lines
    FIFPro  the LMASTER credits (the Maintainer and Code and documentation sections of
            CONTRIBUTORS.md, as credits.py reads it; Research and Art are left to the roll)
            and special thanks
            in place of the four clubs' lines

Each scene's own retail screens are the source, so the Japanese slot keeps its own SEGA and
adidas lines. The flags and the AI:X badge are drawn from the official SVGs in SRC/ (their
own coordinates, never redrawn by hand).

Usage:
    python intro.py info    <DAT>                                  # the four screens of each scene; !! on a problem
    python intro.py preview <DAT> <font.ttf> <logos folder> <out.png> [--lang jp|uk|...]
        # the retail and LMASTER screens side by side (default uk)

<logos folder> is LMASTER-Mod's logos folder (nxd-banner-clear-red-text.png).
"""
import os
import re
import sys

import acrobata
import credits

SCENE = "FC_EURO_LOGO_%s.bin"
LANGS = ("jp", "uk", "fr", "ge", "it", "sp", "du")      # the language slots, in order
SEGA, VALUES, ADIDAS, FIFPRO = 0x1cc0, 0x21d30, 0x61f60, 0x81fd0
SCREENS = {SEGA: 4, VALUES: 8, ADIDAS: 4, FIFPRO: 4}    # offset: bits per pixel
SIZE = 512
WHITE, INK, GREY = (255, 255, 255, 255), (0, 0, 0, 255), (68, 68, 68, 255)

# The retail lines kept, as rows of each screen (empirical: the rows with ink, every slot;
# `info` checks that nothing else on the screen has ink). The European and Japanese slots
# differ only in the adidas lines.
SEGA_ROWS = (192, 316)                          # "Presented by" and the SEGA logo with its (R)
ADIDAS_ROWS = {"jp": (226, 288)}                # the same marks, worded in three lines
ADIDAS_ROWS_EU = (201, 312)                     # five lines
FIFPRO_ROWS = ((99, 135), (380, 415))           # FIFPro's two lines; "all other company names"
DROPPED_ROWS = (155, 357)                       # Milan, Inter, Juventus and Roma (as Realism)

TOP, BOTTOM, MARGIN = 56, 456, 40               # the room the LMASTER screens use
# The CONTRIBUTORS.md sections the intro's credits name; Research and Art are named only in
# the roll after an ending (credits.py). Nexxus's choice, 2026-12-08.
INTRO_SECTIONS = ("Maintainer", "Code and documentation")
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ABORIGINAL_SVG = os.path.join(SRC_DIR, "australian-aboriginal-flag.svg")
PRIDE_SVG = os.path.join(SRC_DIR, "intersex-inclusive-pride-flag.svg")
# 0RWX's AI:X badge for light grounds (black), by Namtao Productions, CC0, copied unchanged
# from LMASTER-Mod's badges folder; its terms ask that it not be recoloured, redrawn,
# stretched or cropped, so it is drawn from the file at its own square shape.
AI_X_SVG = os.path.join(SRC_DIR, "AI-X-light.svg")
LOGO = "nxd-banner-clear-red-text.png"

# The statements, word for word as the docs site carries them (docsite.py, from the design
# system's values.md): the Acknowledgement's long form and the queer-by-design statement.
ACKNOWLEDGEMENT = ("Nexxus Drako Multimedia is created on the stolen lands of the Jagera and "
                   "Turrbal peoples, in what is now called Brisbane. Sovereignty was never ceded. "
                   "This always was, and always will be, Aboriginal land. I pay my respects to "
                   "Jagera and Turrbal Elders past and present, to all Aboriginal and Torres "
                   "Strait Islander peoples, and to Australian South Sea Islander peoples. "
                   "Colonisation didn't end; it's ongoing, and I back First Nations-led fights "
                   "for land back, treaty and truth-telling.")
QUEER = ("Nexxus Drako Multimedia is queer-run and queer-made. Trans, nonbinary, intersex, "
         "asexual, aromantic, bi, pan, lesbian, gay and every other queer voice is welcome here, "
         "and actively backed. Not tolerated, backed. Transphobia, intersexphobia, homophobia, "
         "biphobia, acephobia and any other bigotry get you removed, no warnings and no debate. "
         "Trans rights are human rights.")
DISCLAIMER = ("DISCLAIMER: The LMASTER Mod is a non-profit, fan-made modification and is not "
              "affiliated with or endorsed by SEGA, adidas, or any football competition, league, "
              "club, federation, manager, chairman or player.")
WARRANTY = ("THE LMASTER MOD IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR "
            "IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS "
            "FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.")
# The README's AI usage disclosure, its first sentence.
AI_LINE = ("AI usage disclosure: this project follows the 0RWX framework at level "
           "EXECUTE (AI:X), which 0RWX calls AI made.")


# --- drawing ------------------------------------------------------------------------------

def _font(path, size, weight):
    from PIL import ImageFont
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([weight])
    except (OSError, AttributeError):
        pass
    return f


def _wrap(font, text, width):
    """`text` broken into lines no wider than `width` pixels."""
    lines, line = [], ""
    for word in text.split():
        trial = word if not line else line + " " + word
        if line and font.getlength(trial) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    return lines


class Page:
    """A white screen drawn top to bottom, each item centred."""

    def __init__(self, font_path):
        from PIL import Image, ImageDraw
        self.im = Image.new("RGBA", (SIZE, SIZE), WHITE)
        self.draw = ImageDraw.Draw(self.im)
        self.font_path = font_path
        self.y = TOP

    def gap(self, n):
        self.y += n

    def text(self, text, size, weight=400, fill=INK, leading=None, width=SIZE - 2 * MARGIN):
        f = _font(self.font_path, size, weight)
        step = leading or round(size * 1.25)
        for line in _wrap(f, text, width):
            w = f.getlength(line)
            self.draw.text(((SIZE - w) / 2, self.y), line, font=f, fill=fill)
            self.y += step

    def paste(self, picture, rows=None):
        """A picture (or rows y0-y1 of one, full width) centred at the current row."""
        if rows:
            picture = picture.crop((0, rows[0], SIZE, rows[1] + 1))
        x = (SIZE - picture.width) // 2
        self.im.alpha_composite(picture, (x, self.y))
        self.y += picture.height

    def done(self, what):
        if self.y > BOTTOM:
            raise ValueError("%s: the screen's text runs to row %d, past %d" % (what, self.y, BOTTOM))
        return self.im


def _ink_rows(im):
    """The first and last rows of `im` that hold ink: pixels darker than 200 of 255, so
    the retail rows' off-white ground and the faintest edges of letters don't count."""
    box = im.convert("L").point(lambda v: 255 if v < 200 else 0).getbbox()
    return box[1], box[3] - 1


def centre_like(im, guide):
    """`im` moved up or down so its ink is centred on the same row as `guide`'s (the SEGA
    screen, which sets the layout: Nexxus's choice, 2026-12-11)."""
    from PIL import Image
    top, bottom = _ink_rows(im)
    gtop, gbottom = _ink_rows(guide)
    shift = (gtop + gbottom) // 2 - (top + bottom) // 2
    if top + shift < 0 or bottom + shift >= SIZE:
        raise ValueError("centring would move the screen's ink off it")
    out = Image.new("RGBA", im.size, WHITE)
    out.alpha_composite(im.crop((0, top, SIZE, bottom + 1)), (0, top + shift))
    return out


def svg_flag(path, height):
    """The picture of an SVG made of straight-edged paths, rects and circles (the flags and
    the AI:X badge in SRC/), drawn at `height` pixels from the file's own coordinates, 4x
    supersampled. currentColor is black, the ink of these white screens."""
    from PIL import Image, ImageDraw
    text = open(path, encoding="utf-8").read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', text).group(1).split()]
    ss = 4
    scale = height * ss / vb[3]
    w = round(vb[2] * scale / ss)
    im = Image.new("RGBA", (w * ss, height * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for tag, attrs in re.findall(r"<(path|rect|circle)\b([^>]*?)/?>", text):
        a = {k: "#000" if v == "currentColor" else v
             for k, v in re.findall(r'([\w-]+)="([^"]*)"', attrs)}
        fill = a.get("fill", "#000")
        if tag == "rect":
            d.rectangle([0, 0, float(a["width"]) * scale - 1, float(a["height"]) * scale - 1], fill=fill)
        elif tag == "circle":
            cx, cy, r = (float(a[k]) * scale for k in ("cx", "cy", "r"))
            if fill == "none":
                sw = float(a["stroke-width"]) * scale
                d.ellipse([cx - r - sw / 2, cy - r - sw / 2, cx + r + sw / 2, cy + r + sw / 2],
                          outline=a["stroke"], width=round(sw))
            else:
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
        else:
            for poly in _path_polygons(a["d"]):
                d.polygon([(x * scale, y * scale) for x, y in poly], fill=fill)
    return im.resize((w, height), Image.LANCZOS)


def _path_polygons(d):
    """The polygons of an SVG path that uses only M/m, L/l, H/h, V/v and Z/z."""
    polys, cur, x, y = [], [], 0.0, 0.0
    for cmd, args in re.findall(r"([MmLlHhVvZz])([^MmLlHhVvZz]*)", d):
        nums = [float(n) for n in re.findall(r"-?\d*\.?\d+", args)]
        if cmd in "Zz":
            if cur:
                polys.append(cur)
            cur = []
            continue
        if cmd in "Hh":
            for n in nums:
                x = n if cmd == "H" else x + n
                cur.append((x, y))
            continue
        if cmd in "Vv":
            for n in nums:
                y = n if cmd == "V" else y + n
                cur.append((x, y))
            continue
        for k in range(0, len(nums), 2):
            if cmd in "ML":
                x, y = nums[k], nums[k + 1]
            else:
                x, y = x + nums[k], y + nums[k + 1]
            if cmd in "Mm" and k == 0:
                if cur:
                    polys.append(cur)
                cur = []
            cur.append((x, y))
    if cur:
        polys.append(cur)
    return polys


def people(contributors_text):
    """[(name, [sections])] of INTRO_SECTIONS, in CONTRIBUTORS.md's order, as credits.py reads
    its tables."""
    out = []
    for section, names in credits.contributor_sections(contributors_text):
        if section not in INTRO_SECTIONS:
            continue
        for n in names:
            for entry in out:
                if entry[0] == n:
                    entry[1].append(section)
                    break
            else:
                out.append((n, [section]))
    return out


def screens(retail, lang, font_path, logos, contributors_text):
    """{offset: PIL image} of the four LMASTER screens for one scene, from its retail
    screens ({offset: PIL image})."""
    from PIL import Image
    out = {}

    p = Page(font_path)
    p.gap(48)
    p.paste(retail[SEGA], SEGA_ROWS)
    p.gap(34)
    p.text("LMASTER Mod by", 26, 400, fill=GREY)
    p.gap(8)
    logo = Image.open(os.path.join(logos, LOGO)).convert("RGBA")
    p.paste(logo.resize((330, round(330 * logo.height / logo.width)), Image.LANCZOS))
    out[SEGA] = p.done("SEGA")

    p = Page(font_path)
    for flag, title, body in ((ABORIGINAL_SVG, "Acknowledgement of Country", ACKNOWLEDGEMENT),
                              (PRIDE_SVG, "Queer by design", QUEER)):
        p.paste(svg_flag(flag, 34))
        p.gap(6)
        p.text(title, 19, 700)
        p.gap(2)
        p.text(body, 13, 400, leading=16)
        p.gap(18)
    out[VALUES] = centre_like(p.done("values"), out[SEGA])

    p = Page(font_path)
    p.gap(14)
    p.paste(retail[ADIDAS], ADIDAS_ROWS.get(lang, ADIDAS_ROWS_EU))
    p.gap(26)
    p.text(DISCLAIMER, 13, 400, leading=16, width=380)
    p.gap(6)
    p.text(WARRANTY, 12, 400, leading=15, width=380)
    p.gap(14)
    p.paste(svg_flag(AI_X_SVG, 48))
    p.gap(6)
    p.text(AI_LINE, 13, 400, fill=GREY, leading=16, width=380)
    out[ADIDAS] = centre_like(p.done("adidas"), out[SEGA])

    p = Page(font_path)
    p.paste(retail[FIFPRO], FIFPRO_ROWS[0])
    p.gap(19)                                   # the retail gap between two notices
    p.paste(retail[FIFPRO], FIFPRO_ROWS[1])
    p.gap(40)
    p.text("LMASTER Mod Credits", 28, 700)
    p.gap(16)
    for name, sections in people(contributors_text):
        p.text(name, 22, 700, leading=26)
        p.text(", ".join(sections[:1] + [s[0].lower() + s[1:] for s in sections[1:]]), 14, 500, leading=18)
        p.gap(14)
    p.gap(14)
    heading, names = credits.SPECIAL_THANKS
    p.text(heading, 20, 700, leading=25)
    for n in names:
        p.text(n, 16, 400, leading=20)
    out[FIFPRO] = centre_like(p.done("FIFPro"), out[SEGA])
    return out


# --- the pack -----------------------------------------------------------------------------

def scene_entries(pack):
    """{lang: entry index} of the FC_EURO_LOGO scenes."""
    import pac
    header, _ = pac.binpac_blobs(pack)
    names = {e[2]: i for i, e in enumerate(header.entries)}
    missing = [SCENE % l for l in LANGS if SCENE % l not in names]
    if missing:
        raise ValueError("no %s in the pack" % ", ".join(missing))
    return {l: names[SCENE % l] for l in LANGS}


def retail_screens(pack, entry):
    """{offset: PIL image} of a scene's four screens."""
    import pac
    import svr
    from PIL import Image
    header, blobs = pac.binpac_blobs(pack)
    have = {off: size for i, name, magic, off, size in acrobata.texture_resources(pack) if i == entry}
    out = {}
    for off, bpp in SCREENS.items():
        if off not in have:
            raise ValueError("%s has no texture at +%#x" % (header.entries[entry][2], off))
        tex = svr.textures_of(blobs[entry][off:off + have[off]])[0]
        if (tex.width, tex.height, tex.bpp) != (SIZE, SIZE, bpp):
            raise ValueError("%s +%#x is %dx%d %dbpp, not %dx%d %dbpp" % (
                header.entries[entry][2], off, tex.width, tex.height, tex.bpp, SIZE, SIZE, bpp))
        im = Image.new("RGBA", (SIZE, SIZE))
        im.putdata(tex.pixels())
        out[off] = im
    return out


def ink_rows(im):
    """The rows of `im` with any pixel that is not white."""
    px = im.load()
    return [y for y in range(im.height) if any(px[x, y][:3] != WHITE[:3] for x in range(im.width))]


def check_retail(lang, retail):
    """Problems: ink on a kept screen outside the rows this tool moves."""
    kept = {SEGA: [SEGA_ROWS], ADIDAS: [ADIDAS_ROWS.get(lang, ADIDAS_ROWS_EU)],
            FIFPRO: list(FIFPRO_ROWS) + [DROPPED_ROWS]}
    problems = []
    for off, ranges in kept.items():
        stray = [y for y in ink_rows(retail[off]) if not any(a <= y <= b for a, b in ranges)]
        if stray:
            problems.append("+%#x has ink on rows %d-%d outside the kept lines" % (off, stray[0], stray[-1]))
    return problems


def build(pack, font_path, logos, contributors_text, langs=LANGS):
    """The pack's bytes with the LMASTER screens in the scenes of `langs`. Scenes whose retail
    textures are the same bytes get the same new bytes, so each distinct screen is drawn and
    matched to its palette once (the six European scenes are alike; svr's palette matching
    is pure Python and slow)."""
    import pac
    import svr
    entries = scene_entries(pack)
    header, blobs = pac.binpac_blobs(pack)
    have = {(i, off): size for i, name, magic, off, size in acrobata.texture_resources(pack)}
    done = {}                   # (lang's rows, the four retail textures) -> {offset: new bytes}
    edits = {}
    for lang in langs:
        i = entries[lang]
        raws = tuple(bytes(blobs[i][off:off + have.get((i, off), 0)]) for off in SCREENS)
        key = (ADIDAS_ROWS.get(lang, ADIDAS_ROWS_EU), raws)
        if key not in done:
            retail = retail_screens(pack, i)
            problems = check_retail(lang, retail)
            if problems:
                raise ValueError("%s: %s" % (SCENE % lang, "; ".join(problems)))
            new = screens(retail, lang, font_path, logos, contributors_text)
            done[key] = {off: svr.replace_pictures(raw, {0: _pixels(new[off])}, "%s+%#x" % (SCENE % lang, off))
                         for off, raw in zip(SCREENS, raws)}
        for off, data in done[key].items():
            edits[i, off] = data
    return acrobata.replace_resources(pack, edits)


def _pixels(im):
    flat = getattr(im, "get_flattened_data", None)
    return list(flat() if flat else im.getdata())


# --- commands -----------------------------------------------------------------------------

def cmd_info(dat):
    pack = open(acrobata.pack_path(os.path.join(dat, "ACROBATA")), "rb").read()
    bad = 0
    try:
        entries = scene_entries(pack)
    except ValueError as e:
        print("!! %s" % e)
        return 1
    for lang in LANGS:
        try:
            retail = retail_screens(pack, entries[lang])
            problems = check_retail(lang, retail)
        except (ValueError, KeyError) as e:
            problems = [str(e)]
        rows = ADIDAS_ROWS.get(lang, ADIDAS_ROWS_EU)
        line = "%-22s entry %d: SEGA rows %d-%d, adidas rows %d-%d, FIFPro rows %s" % (
            SCENE % lang, entries[lang], SEGA_ROWS[0], SEGA_ROWS[1], rows[0], rows[1],
            ", ".join("%d-%d" % r for r in FIFPRO_ROWS))
        if problems:
            bad += 1
            line += "  !! " + "; ".join(problems)
        print(line)
    return 1 if bad else 0


def cmd_preview(dat, font_path, logos, out, lang):
    from PIL import Image
    pack = open(acrobata.pack_path(os.path.join(dat, "ACROBATA")), "rb").read()
    entry = scene_entries(pack)[lang]
    retail = retail_screens(pack, entry)
    contributors = open(credits.CONTRIBUTORS_FILE, encoding="utf-8").read()
    # What the disc gets: the pack built and its textures decoded again, palettes and all.
    new = retail_screens(build(pack, font_path, logos, contributors, (lang,)), entry)
    sheet = Image.new("RGBA", (SIZE * 4 + 30, SIZE * 2 + 10), (40, 40, 40, 255))
    for k, off in enumerate(SCREENS):
        sheet.alpha_composite(retail[off], (k * (SIZE + 10), 0))
        sheet.alpha_composite(new[off], (k * (SIZE + 10), SIZE + 10))
    sheet.convert("RGB").save(out)
    print("%s: retail (top) and LMASTER as built (bottom), scene %s" % (out, SCENE % lang))
    return 0


def main(argv):
    args = argv[1:]
    if not args:
        print(__doc__)
        return 1
    if args[0] == "info" and len(args) == 2:
        return cmd_info(args[1])
    if args[0] == "preview" and len(args) in (5, 7):
        lang = "uk"
        if len(args) == 7 and args[5] == "--lang" and args[6] in LANGS:
            lang = args[6]
        return cmd_preview(args[1], args[2], args[3], args[4], lang)
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
