# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Nexxus sponsors: the data behind `patch_disc.py --mod nexxus-sponsors`
(LMASTER full and max, the easter-eggs group; both releases), for Let's
Make a Soccer Team! (PS2). Nexxus's idea and choices, 2026-12-04/06
(DOC/LMASTER_MOD.md#nexxus-sponsors).

Two main sponsors join the 212 sponsor records (SIMPRG.REL 0x23d978 + id *
0x48; DOC/SPONSOR_NEGOTIATION.md), after every existing id:

  233  Nexxus Drako Multimedia: company size 1, operation 4 (stable), a copy
       of record 37 (the only size-1, operation-4 main sponsor with no
       penalty, discount or owning club), its two list conditions made kind
       22 (always passes); fees +0x10 = +0x14 = 930,000 and +0x18 = 99,000
       (the retail size-1 tops are 900,000 and, among the records with a
       separate sub fee, 96,000); a discount in
       category 10, installing an audio room (message 950:910)
  234  Nexxus Drako Gaming: company size 6, operation 4, a copy of record
       184 (already always offered); fees 93,000 and 9,000 (the size-6
       tops are 90,000 and 8,700); a discount in category 41, setting up a
       club base in Oceania (950:941)

Their business (bytes +0x5 and +0x6, the Sponsor screen's "Category"):
233 is 58, Publication (message 950:558), and 234 is 16, Game (950:516),
as GIMSOZ (182) and Sappinent (30) are; their templates are 19 (2 wheeled
vehicles) and 7 (Car).

Each discount is the record's own pair, which pwkSponsor_GetDiscount
(SIMPRG.REL 0x16c5e0) reads as it reads every record's: 50% as your main
sponsor (+0x32 category, +0x33 percent), 30% as a sub (+0x34, +0x35), as
the retail sponsors give (main 50 or 100, sub 30 or 50). Fees are in
hundredths of the stored money (£ = value x 100 / 6): 233 pays £15.5M as a
main sponsor and £1.65M as a sub, 234 £1.55M and £150,000. With
sponsor-fees in the build, record() takes its cut (patch_disc.income_cut)
on +0x14 and +0x18 as that switch does on records 1-200 and 206-212
(it skips the rival's BIG-BANG, 201-205): 233's 930,000
becomes 525,000 (£8.75M). Ids 213-231 are the TV stations' names and 232
would take logo entry 231 (adidas' "+10"), so the new ids are 233 and 234.
The rival's BIG-BANG (201-205) is never touched.

The records sit in the LMASTER code segment, and plSponsor_GetDb and the
pointer accessor (SIMPRG.REL 0x160dc0, 0x160e98) reach them through their
failure paths (patch_disc.py's code); the sponsor count leaf 0x160db8
returns 234 so the offer scan reaches them. Their names and descriptions go
in MESSAGE/MES.PAC (10000 and 110000: the name; 950, 1000 + id: the
description, in the retail descriptions' style, the operation sentence
dropped when sponsor-eras is in the build, by that switch's own rule
(sponsoreras.strip)); their logos are entries
232 and 233 of the three sponsor logo packs (0SYSTEM/SPONSOR_TEXTURE*.PAC,
whose index tables in the executable, 0x34d3d8[5..7], move to the code
segment with 234 rows), and their advert boards entries 419 and 420 of
STADIUM/ADT_TEXCMN.PAC (GAMEPRG.REL 0x1d31b8 maps board values 233 and 234
to them). The boards show only at your own ground (InitStadium, SLES
0x213688): when your main sponsor is 233 or 234 its board joins your
sub-sponsors' boards. With --test-build a new career starts with 234
signed as your main sponsor and 233 as a sub-sponsor in slot 5
(pwkSponsor_Initialize, SLES 0x257338).

The logos are Nexxus's own pictures (all rights reserved), read from a
LMASTER-Mod clone's logos folder and never copied into this repository:
nxd- (Multimedia, 233) and ndg- (Gaming, 234), each a
*-banner-clear-red-text.png (the 128x64 kit logo), a
*-square-clear-red-text.png (the 64x64 _S logo) and a *-adboard.png (the
128x32 advert board and the 128x32 _M logo, the Sponsor screen's list and
grid, so they show the same picture: Nexxus's choice, 2026-12-08). `info` and `selftest` draw stand-in pictures unless
--logos names the folder, so their output is the same on every machine.

Usage:
    python nexxussponsors.py info     <DAT> [--logos <folder>]   # what the switch writes; !! on a problem
    python nexxussponsors.py selftest <DAT> [--logos <folder>]   # run its code on an interpreter,
                                                                 # build the packs and the text; !! on a problem

<DAT> is DAT/; the executable and the overlays are read from ISO/ beside it. With
DAT_JP/ (and ISO_JP/) both commands read the Japanese release, its addresses found
through gamever from the PAL files in ISO/ (Release: the names in 10000 only, the logo
packs' own counts, the boards at ADT_TEXCMN 417 and 418 through the routine at
JP_BOARD_CODE that GAMEPRG.REL 0x1d2508 calls, your ground's hook at 0x213e90).
"""
import os
import random
import struct
import sys
import tempfile

import mbb
import pac
import svr

IDS = (233, 234)
MULTIMEDIA, GAMING = IDS
NAMES = {MULTIMEDIA: "Nexxus Drako Multimedia", GAMING: "Nexxus Drako Gaming"}
TEMPLATES = {MULTIMEDIA: 37, GAMING: 184}          # the records each is a copy of
M32, M64 = 0xFFFFFFFF, (1 << 64) - 1

# The LMASTER code segment (patch_disc.py checks that its constants agree).
CAVE = 0xE0000
DB_CODE = CAVE + 0xC500         # GetDb's and the pointer accessor's failure paths
RECORDS = CAVE + 0xC580         # record 233, then 234 at +0x48
TABLES = {5: CAVE + 0xC620, 6: CAVE + 0xD4C0, 7: CAVE + 0xE360}   # the logo index tables
# CAVE + 0xF200-0xF270 stays zero (an earlier discount hook's room).
HOMEBOARD_CODE = CAVE + 0xF270  # InitStadium's hook
STARTER_CODE = CAVE + 0xF300    # the test builds' new career
CAVE_END = CAVE + 0xF400

# --- SIMPRG.REL: the records ------------------------------------------------------------
REC_TABLE, REC_SIZE, RETAIL_RECORDS = 0x23D978, 0x48, 212
SIMPRG = "DLL/SIMPRG.REL"
GAMEPRG = "DLL/GAMEPRG.REL"
EXE = "SLES_541.51"

# The executable's discount categories of the overseas bases, per region (u32 set-up,
# pwkTown_GetOverseasBranchEstablishCapital 0x23319c; u16 investment, 0x2333e4; u16
# upkeep, GetMaintenanceExpence 0x2336c4).
EXE_SETUP_CATS, EXE_INVEST_CATS, EXE_UPKEEP_CATS = 0x53A678, 0x53A6B0, 0x53A6E0
OCEANIA = 12                     # DOC/PLRESOURCESIM_FORMAT.md
AUDIO_ROOM = 10                  # the discount category of installing an audio room (950:910)

# Each record's discount pair, (category, percent as your main sponsor, percent as a sub):
# Nexxus's "30% off", then "50% as a main sponsor is also fine" (2026-12-06), as the
# retail records give (main 50 or 100, sub 30 or 50). 234's is the Oceania base's set-up
# only (oceania_categories()[0]; not its investment or upkeep).
MAIN_PERCENT, SUB_PERCENT = 50, 30
# The fees (+0x10, +0x14 the main sponsor's, +0x18 the sub's), one step above the best of
# each company size among records 1-200 (size 1: 900,000 and 96,000; size 6: 90,000 and
# 8,700): Nexxus's "the best in their tier, but only just".
FEES = {MULTIMEDIA: (930000, 930000, 99000), GAMING: (93000, 93000, 9000)}
FEE_FIELDS = (0x10, 0x14, 0x18)
CUT_FIELDS = (0x14, 0x18)        # what sponsor-fees cuts (patch_disc.INCOME_TABLES)
# Message category 950's id 900 + n names discount category n (950:910 "...installation of
# an audio room", 950:941 "...establishing club bases in Oceania"; empirical).
DISCOUNT_TEXT = 900
DISCOUNT_WORDS = {AUDIO_ROOM: "audio room", 41: "establishing club bases in Oceania"}
# The business the Sponsor screen names ("Category:"): bytes +0x5 and +0x6, equal in all 212
# retail records, and message 950's id 500 + n names business n (950:507 "Car", 950:516
# "Game"; empirical, every group's names fit its word). Nexxus's choices, 2026-12-08:
# Gaming is Game, as GIMSOZ (182) and Sappinent (30) are; Multimedia is Publication.
BUSINESS_FIELDS, BUSINESS_TEXT = (0x5, 0x6), 500
GAME, PUBLICATION = 16, 58
BUSINESS = {MULTIMEDIA: PUBLICATION, GAMING: GAME}
BUSINESS_WORDS = {GAME: "Game", PUBLICATION: "Publication"}


class Release:
    """What the switch finds differently on the two releases (DOC/LMASTER_MOD.md#nexxus-
    sponsors). PAL's own values, or with `exe` and `rel` (the paths of the Japanese
    executable and SIMPRG.REL) the Japanese ones: each PAL address through gamever. The
    sponsor records, their templates and the ids are the same on both (empirical: 212 of
    the 212 records, and Oceania's discount categories, read alike)."""

    def __init__(self, exe=None, rel=None):
        self.japanese = exe is not None
        self._exe, self._rel = exe, rel
        # The logo packs' retail entries (0x519918[5..7]). The Japanese packs end with two
        # entries of their own, sup_900 (a circled 1) and sup_901 (Fosty Misty), that no
        # record reaches (ids 232 and 233 fail plSponsor_GetDb); its _M pack stops at 230.
        self.logo_counts = {5: 233, 6: 231, 7: 233} if self.japanese else {5: 232, 6: 232, 7: 232}
        self.adt_count = 417 if self.japanese else 419        # ADT_TEXCMN.PAC's boards
        # 110000 is PAL's second copy of the sponsors' names; the Japanese MES.PAC has none.
        self.name_categories = (10000,) if self.japanese else (10000, 110000)
        # The Japanese 950_2 to 950_5 hold "dummy" for every sponsor's description (its
        # French, German, Italian and Spanish slots, never filled); the switch's go in alike.
        self.dummy_langs = (2, 3, 4, 5) if self.japanese else ()
        # The Japanese 950_0 has 30,720 bytes of room, too few for 233's and 234's
        # descriptions without sponsor-eras' cut: the archive then grows by a sector, and
        # patch_disc moves it (as it moves any file that grows).
        self.mes_may_grow = self.japanese
        # InitStadium's 12 boards of your ground ($s5 + this; SLES 0x21362c, Japanese 0x213e34).
        self.board_offset = 0x78 if self.japanese else 0x79
        self.board_entries = {sid: self.adt_count + k for k, sid in enumerate(IDS)}
        # InitStadium's "your own home game" word on its stack (SLES 0x213618, Japanese 0x213e20).
        self.home_flag = 0x294 if self.japanese else 0x2F4
        # The hook's `b` (0x26 words to 0x213f2c here, 0x2c on PAL).
        self.hook_skip = 0x26 if self.japanese else 0x2C

    # InitStadium's loop end, which gamever can't place (its words match nothing alone):
    # the Japanese function is PAL's 0x808 on here (read side by side, 0x213618-0x213690).
    UNPLACED = {0x213684: 0x213E8C, 0x213688: 0x213E90}

    def at(self, pal):
        """This build's executable address for the PAL one."""
        if not self.japanese:
            return pal
        if pal in self.UNPLACED:
            return self.UNPLACED[pal]
        import gamever
        return gamever.at(self._exe, pal)

    def rel_at(self, pal):
        """This build's SIMPRG.REL offset for the PAL one."""
        if not self.japanese:
            return pal
        import gamever
        return gamever.at(self._rel, pal)


PAL = Release()


def discount_category(sid, exe, rel=PAL):
    """The category record `sid` gives its discount in."""
    return AUDIO_ROOM if sid == MULTIMEDIA else oceania_categories(exe, rel)[0]


def u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def u16(b, o):
    return struct.unpack_from("<H", b, o)[0]


def exe_offset(exe, addr, size=4):
    """The file offset of executable address `addr` (its loadable program headers)."""
    phoff, = struct.unpack_from("<I", exe, 0x1C)
    phentsize, phnum = struct.unpack_from("<HH", exe, 0x2A)
    for k in range(phnum):
        typ, off, vaddr, _, filesz = struct.unpack_from("<5I", exe, phoff + k * phentsize)
        if typ == 1 and vaddr <= addr and addr + size <= vaddr + filesz:
            return off + addr - vaddr
    raise ValueError("%#x is in no loaded part of the executable" % addr)


def exe_word(exe, addr):
    return u32(exe, exe_offset(exe, addr))


def record_of(rel, n, release=PAL):
    table = release.rel_at(REC_TABLE)
    return bytes(rel[table + n * REC_SIZE:table + (n + 1) * REC_SIZE])


def oceania_categories(exe, rel=PAL):
    """(set-up, investment, upkeep): Oceania's discount categories, from the executable."""
    return (exe_word(exe, rel.at(EXE_SETUP_CATS) + 4 * OCEANIA),
            struct.unpack_from("<H", exe, exe_offset(exe, rel.at(EXE_INVEST_CATS) + 2 * OCEANIA, 2))[0],
            struct.unpack_from("<H", exe, exe_offset(exe, rel.at(EXE_UPKEEP_CATS) + 2 * OCEANIA, 2))[0])


def record_changes(rel, exe, cut=None, release=PAL):
    """{id: [(offset, size, old, new, why)]}: what each record changes from its template.
    `cut` is sponsor-fees' rule (patch_disc.income_cut), for the fees at +0x14 and +0x18."""
    what = {AUDIO_ROOM: "installing an audio room", oceania_categories(exe, release)[0]:
            "setting up a club base in Oceania"}
    names = {0x10: "fee +0x10", 0x14: "main-sponsor fee", 0x18: "sub-sponsor fee"}
    out = {}
    for new_id, tmpl in TEMPLATES.items():
        t = record_of(rel, tmpl, release)
        ch = [(0x0, 4, u32(t, 0), new_id, "the id")]
        biz = BUSINESS[new_id]
        ch += [(off, 1, t[off], biz, "business %d, %s (950:%d)" % (
            biz, BUSINESS_WORDS[biz], BUSINESS_TEXT + biz)) for off in BUSINESS_FIELDS]
        if t[0x1C] != 22:      # 37: a status condition for each list
            ch += [(0x1C, 1, t[0x1C], 22, "main-list condition: kind 22, always passes"),
                   (0x1E, 2, u16(t, 0x1E), 0, "its threshold"),
                   (0x28, 1, t[0x28], 22, "sub-list condition: kind 22, always passes"),
                   (0x2A, 2, u16(t, 0x2A), 0, "its threshold")]
        for off, fee in zip(FEE_FIELDS, FEES[new_id]):
            if cut is not None and off in CUT_FIELDS and cut(fee) != fee:
                ch.append((off, 4, u32(t, off), cut(fee), "%s %d, after sponsor-fees' cut" % (names[off], fee)))
            else:
                ch.append((off, 4, u32(t, off), fee, names[off]))
        cat = discount_category(new_id, exe, release)
        ch += [(0x32, 1, t[0x32], cat, "main-sponsor discount: category %d, %s" % (cat, what[cat])),
               (0x33, 1, t[0x33], MAIN_PERCENT, "its percent"),
               (0x34, 1, t[0x34], cat, "sub-sponsor discount: the same category"),
               (0x35, 1, t[0x35], SUB_PERCENT, "its percent")]
        out[new_id] = [c for c in ch if c[2] != c[3]]
    return out


def records(rel, exe, cut=None, release=PAL):
    """The 0x90 bytes at RECORDS: record 233, then 234."""
    out = b""
    for new_id, changes in record_changes(rel, exe, cut, release).items():
        b = bytearray(record_of(rel, TEMPLATES[new_id], release))
        for off, size, old, new, why in changes:
            b[off:off + size] = new.to_bytes(size, "little")
        out += bytes(b)
    return out


# --- MESSAGE/MES.PAC: the names and descriptions --------------------------------------
MES_FILE = "MESSAGE/MES.PAC"
DESC_CATEGORY, DESC_BASE = 950, 1000
LANGS = range(7)        # 0 Japanese, 1 English, 2 French, 3 German, 4 Italian, 5 Spanish, 6 English's copy

# In the retail descriptions' style (the company, then the sentence the operation-4
# sponsors use in that language; one line in the European languages, which the window
# wraps; the Japanese one two lines), from Nexxus's design-system copy, with no place
# names (Nexxus, 2026-12-05). Italian ends with a space, as 139 of the 200 retail ones do.
# With sponsor-eras in the build, descriptions(stripped=True) drops the operation
# sentence through sponsoreras.strip, the rule that switch applies to 1-200, so the two
# cannot drift (Nexxus's choice, 2026-12-06: "Drop it to match the others"); Japanese
# keeps its first line.
# The translations are Claude's and unchecked by a native speaker.
_EN = {MULTIMEDIA: "Independent creative house for music, novels, games, streaming and design. "
                   "Stable performance. No financial troubles.",
       GAMING: "Gaming arm of Nexxus Drako Multimedia, for Twitch, YouTube and sim racing. "
               "Stable performance. No financial troubles."}
DESCRIPTIONS = {
    MULTIMEDIA: {
        0: "音楽から小説、ゲーム、配信、デザインまで手掛ける企業。\n"
           "経営状態は非常に安定しており、不況にも揺らぐことはない。",
        1: _EN[MULTIMEDIA],
        2: "Studio créatif alliant musique, romans, jeux vidéo, streaming et design. "
           "Performances constantes, finances saines.",
        3: "Kreativfirma für Musik, Romane, Spiele und Streams. "
           "Stabile Zahlen. Keine Finanzprobleme.",
        4: "Studio creativo indipendente: musica, romanzi, giochi, streaming e design. "
           "Risultati costanti e stabilità finanziaria. ",
        5: "Estudio creativo de música, novelas, juegos, streaming y diseño. "
           "Rendimiento estable, sin problemas financieros.",
        6: _EN[MULTIMEDIA]},
    GAMING: {
        0: "TwitchやYouTubeの配信とシムレースを手掛ける企業。\n"
           "経営状態は非常に安定しており、不況にも揺らぐことはない。",
        1: _EN[GAMING],
        2: "Pôle jeux de Nexxus Drako Multimedia, sur Twitch, YouTube et en sim racing. "
           "Performances constantes, finances saines.",
        3: "Gaming-Sparte von Nexxus Drako: Twitch, YouTube und Simracing. "
           "Stabile Zahlen. Keine Finanzprobleme.",
        4: "Ramo giochi di Nexxus Drako Multimedia: Twitch, YouTube e sim racing. "
           "Risultati costanti e stabilità finanziaria. ",
        5: "Rama de juegos de Nexxus Drako en Twitch, YouTube y simracing. "
           "Rendimiento estable, sin problemas financieros.",
        6: _EN[GAMING]},
}


def descriptions(stripped=False):
    """{id: {language: text}}: DESCRIPTIONS, or with `stripped` (sponsor-eras in the build)
    each cut by sponsoreras.strip, as sponsor-eras cuts the descriptions of 1-200. Like
    sponsoreras.strip_file, it leaves alone a language that switch has no endings for (6,
    English's copy)."""
    if not stripped:
        return DESCRIPTIONS
    import sponsoreras
    return {sid: {lang: sponsoreras.strip(mbb.LANGS[lang], text)[0] for lang, text in texts.items()}
            for sid, texts in DESCRIPTIONS.items()}


DUMMY = "dummy"                  # the Japanese placeholder description (Release.dummy_langs)


def text_records(stripped=False, release=PAL):
    """[(category, language, id, text)] of every message the switch adds; `stripped` with
    sponsor-eras in the build."""
    desc = descriptions(stripped)
    out = [(cat, lang, sid, NAMES[sid]) for cat in release.name_categories for lang in LANGS
           for sid in IDS]
    out += [(DESC_CATEGORY, lang, DESC_BASE + sid,
             DUMMY if lang in release.dummy_langs else desc[sid][lang]) for sid in IDS for lang in LANGS]
    return out


def open_mes(data):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MES.PAC")
        with open(path, "wb") as g:
            g.write(data)
        return mbb.MesPack(path)


def apply_text(data, stripped=False, release=PAL):
    """(MES.PAC bytes with the messages, report lines, sectors the archive grew); `stripped`
    with sponsor-eras in the build. Unchanged when every message is there already;
    ValueError when an id holds other text (another mod's sponsor 233 or 234) or a file is
    missing."""
    pack = open_mes(data)
    added, errors = 0, []
    for cat, lang, rid, text in text_records(stripped, release):
        try:
            if pack.add(cat, lang, rid, text):
                added += 1
            elif pack.text(cat, lang, rid) != text:
                errors.append("%d_%d.mbb id %d already holds other text" % (cat, lang, rid))
        except ValueError as e:
            errors.append(str(e))
    if errors:
        raise ValueError("nexxus-sponsors: " + "; ".join(errors))
    if not added:
        return data, [], 0
    out, report, _, build_errors = pack.build()
    if build_errors:
        raise ValueError("nexxus-sponsors: " + "; ".join(build_errors))
    return out, report, pack.moved


# --- the logos ----------------------------------------------------------------------------
TEX_FILE, TEX_M_FILE, TEX_S_FILE = ("0SYSTEM/SPONSOR_TEXTURE.PAC", "0SYSTEM/SPONSOR_TEXTURE_M.PAC",
                                    "0SYSTEM/SPONSOR_TEXTURE_S.PAC")
PACKS = (TEX_FILE, TEX_M_FILE, TEX_S_FILE)
PACK_TYPE = {TEX_FILE: 5, TEX_M_FILE: 6, TEX_S_FILE: 7}
PACK_FORMAT = {TEX_FILE: ("direct", 128, 64), TEX_M_FILE: ("8bpp clut16", 128, 32),
               TEX_S_FILE: ("direct", 64, 64)}
LOGO_COUNT, NEW_LOGO_COUNT = 232, 234       # rows 0-231 kept; row = id - 1; 0x519918[5..7]
LOGO_TEMPLATE = 231                         # the last entry at or before it of the pack's format is
                                            # the one each new one copies (PAL 231, Japanese 230)
ROW = 0x10                                  # {offset, size, 0, 0}
TYPE_POINTERS, TYPE_COUNTS = 0x34D3D8, 0x519918
RETAIL_TABLES = {5: 0x34A858, 6: 0x34B6D8, 7: 0x34C558}
assert all(TABLES[t] + NEW_LOGO_COUNT * ROW <= TABLES.get(t + 1, HOMEBOARD_CODE) for t in TABLES)

PREFIXES = {MULTIMEDIA: "nxd", GAMING: "ndg"}
BANNER, SQUARE, ADBOARD = ("%s-banner-clear-red-text.png", "%s-square-clear-red-text.png",
                           "%s-adboard.png")
LOGO_FILES = [name % PREFIXES[sid] for sid in IDS for name in (BANNER, SQUARE, ADBOARD)]
WHITE = (255, 255, 255)


def logos_found(folder):
    """Whether `folder` holds the six pictures."""
    return bool(folder) and all(os.path.isfile(os.path.join(folder, n)) for n in LOGO_FILES)


def _crop(img):
    box = img.getchannel("A").getbbox()
    return img.crop(box) if box else img


def _scale(img, w, h):
    """`img` scaled by its alpha-weighted colours to fit w x h, keeping its shape."""
    from PIL import Image
    k = min(w / img.width, h / img.height)
    size = (max(1, round(img.width * k)), max(1, round(img.height * k)))
    return img.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def _kit_logo(src, w, h, margin):
    """A logo for a kit or a plate as the retail ones are: the visible picture centred
    inside `margin` pixels, a 1-bit alpha (CT16 keeps alpha >= 128), a 1-pixel white
    outline (the retail logos read on any shirt colour through a white edge) and white RGB
    under every transparent pixel, as every retail sup_ and BG_IP_ADT_ logo has."""
    from PIL import Image, ImageFilter
    pic = _scale(_crop(src), w - 2 * margin, h - 2 * margin)
    canvas = Image.new("RGBA", (w, h), WHITE + (0,))
    canvas.alpha_composite(pic, ((w - pic.width) // 2, (h - pic.height) // 2))
    solid = canvas.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
    edge = solid.filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", (w, h), WHITE + (0,))
    out.paste(Image.new("RGBA", (w, h), WHITE + (255,)), (0, 0), edge)
    flat = Image.new("RGBA", (w, h), WHITE + (255,))
    flat.paste(canvas.convert("RGB"), (0, 0), canvas)
    out.paste(flat, (0, 0), solid)
    return out


def _board_plate(src, w, h):
    """The advert board picture as an opaque _M logo (all 232 retail ones are opaque; the
    Sponsor screen's list and grid),
    Nexxus's choice, 2026-12-08: the same picture as the board. It is 4:1 like the
    plate, so it fills it; the board PNG's alpha is the PS2's (128 opaque), so it is
    flattened on white and made fully opaque."""
    from PIL import Image
    flat = Image.new("RGB", src.size, WHITE)
    flat.paste(src.convert("RGB"), (0, 0), src.getchannel("A").point(lambda a: min(255, 2 * a)))
    return _scale(flat.convert("RGBA"), w, h).resize((w, h), Image.LANCZOS)


def pictures(folder):
    """{pack file: [RGBA pixels for entry 232 (id 233), for entry 233 (id 234)]}."""
    from PIL import Image
    out = {p: [] for p in PACKS}
    for sid in IDS:
        banner = Image.open(os.path.join(folder, BANNER % PREFIXES[sid])).convert("RGBA")
        square = Image.open(os.path.join(folder, SQUARE % PREFIXES[sid])).convert("RGBA")
        board = Image.open(os.path.join(folder, ADBOARD % PREFIXES[sid])).convert("RGBA")
        out[TEX_FILE].append(_kit_logo(banner, 128, 64, 2))
        out[TEX_M_FILE].append(_board_plate(board, 128, 32))
        out[TEX_S_FILE].append(_kit_logo(square, 64, 64, 1))
    return {p: [_pixels(im) for im in ims] for p, ims in out.items()}


def _pixels(im):
    """`im`'s RGBA pixels as a list of tuples, row by row: get_flattened_data where Pillow
    has it (getdata is deprecated, and Pillow 14 drops it), as acrobata.py does."""
    flat = getattr(im, "get_flattened_data", None)
    return list(flat() if flat else im.getdata())


def logo_template(data, p):
    """The index of the entry the new logos of pack `p` copy: the last one up to
    LOGO_TEMPLATE in the pack's own format (PAL 231; Japanese 230, as its 231 is sup_900, a
    smaller picture). ValueError when none of the last ten is."""
    h, blobs = pac.binpac_blobs(data)
    for i in range(min(LOGO_TEMPLATE, h.count - 1), LOGO_TEMPLATE - 10, -1):
        try:
            tex = svr.parse_svr(blobs[i])
        except (ValueError, struct.error):
            continue
        if (tex.fmt_name, tex.width, tex.height) == PACK_FORMAT[p]:
            return i
    raise ValueError("%s: no entry near %d is %s %dx%d" % (p, LOGO_TEMPLATE, *PACK_FORMAT[p]))


def make_logos(folder, packs):
    """{pack file: [.svr for id 233, for id 234]}: copies of each pack's template entry
    (logo_template: the format of every logo beside it) with the pictures put in by svr.py's
    writer. `packs` maps each pack file (any of the three) to its bytes."""
    pics = pictures(folder)
    out = {}
    for p in packs:
        h, blobs = pac.binpac_blobs(packs[p])
        k = logo_template(packs[p], p)
        out[p] = [svr.replace_pictures(blobs[k], {0: px}, h.entries[k][2]) for px in pics[p]]
    return out


def _entry_name(name, index):
    """'sup_231.svr' -> 'sup_232.svr' for index 232."""
    stem, dot, ext = name.rpartition(".")
    return "%s%03d%s%s" % (stem.rstrip("0123456789"), index, dot, ext)


def append_pack(data, blobs, retail=LOGO_COUNT):
    """A logo pack of `retail` entries with `blobs` appended (ids 233 and 234), the header
    grown in its own room, every existing entry kept in place. The new entries are named
    for their logo row, id - 1 (sup_232.svr, sup_233.svr), as the retail names follow the
    rows. A pack that already has them comes back unchanged; any other count is refused."""
    h, old = pac.binpac_blobs(data)
    added = NEW_LOGO_COUNT - LOGO_COUNT
    if h.count == retail + added:
        return data
    if h.count != retail or len(blobs) != added:
        raise ValueError("a logo pack of %d entries: expected %d (retail) or %d" % (
            h.count, retail, retail + added))
    hdr = bytearray(pac.grow_binpac_header(data[:h.header_size], retail + added))
    for k in range(added):
        o = 0x20 + (retail + k) * h.stride + 8
        name = _entry_name(h.entries[-1][2], LOGO_COUNT + k).encode("latin1")
        hdr[o:o + h.name_len] = name + bytes(h.name_len - len(name))
    out = pac.build_binpac(bytes(hdr), old + list(blobs))
    g = pac.BinPac(out)
    if g.header_size != h.header_size or out[g.header_size:len(data)] != data[h.header_size:] or \
            [e[:2] for e in g.entries[:h.count]] != [e[:2] for e in h.entries]:
        raise ValueError("appending the logos moved an existing entry")
    return out


def index_rows(data):
    """A pack's header rows as the executable's tables hold them: {u32 offset, u32 size,
    u32 0, u32 0} per entry."""
    h = pac.BinPac(data)
    rows = b"".join(struct.pack("<II%dI" % len(x), o, n, *x) for o, n, _, x in h.entries)
    if len(rows) != h.count * ROW:
        raise ValueError("rows of %d bytes, not %d" % (len(rows) // h.count, ROW))
    return rows


def table_rows(data, retail):
    """The 234 rows of the switch's index table for a logo pack that had `retail` entries
    and has the two new ones after them: rows 0-231 as retail, then the new entries' rows
    (row = id - 1). A pack of more than 232 retail entries (the Japanese 5 and 7: sup_900 and
    sup_901) keeps its row 231; the one past 232 is left out, as no record reaches it. A pack
    of fewer (the Japanese _M, 231) gets row 0 for the rows it lacks, the entry the game
    draws for any index at or past the count (0x105e88)."""
    rows = index_rows(data)
    if len(rows) != (retail + NEW_LOGO_COUNT - LOGO_COUNT) * ROW:
        raise ValueError("%d rows, not %d retail and the %d new" % (
            len(rows) // ROW, retail, NEW_LOGO_COUNT - LOGO_COUNT))
    kept = rows[:min(retail, LOGO_COUNT) * ROW] + rows[:ROW] * max(0, LOGO_COUNT - retail)
    return kept + rows[retail * ROW:]


def table_changes(exe, packs, release=PAL):
    """([(address, 234 rows)], [(PAL address, old, new, why)]): the three index tables for
    the code segment and the executable's words that point at them and count their rows,
    from the final logo packs `packs` ({pack file: bytes}). The retail rows must equal the
    retail tables (nothing else rewrites them, and LMAST Realism keeps every entry's size).
    On an executable that already has the switch (the table in the code segment and 234
    rows), the rows there must equal the packs' and the same changes come back, already
    made. The words' old values are this build's own."""
    regions, words = [], []
    for p in PACKS:
        t = PACK_TYPE[p]
        retail_count = release.logo_counts[t]
        retail_table = release.at(RETAIL_TABLES[t])
        rows = table_rows(packs[p], retail_count)
        ptr_at, count_at = TYPE_POINTERS + 4 * t, TYPE_COUNTS + 4 * t
        ptr = exe_word(exe, release.at(TYPE_POINTERS) + 4 * t)
        count = exe_word(exe, release.at(TYPE_COUNTS) + 4 * t)
        if (ptr, count) == (TABLES[t], NEW_LOGO_COUNT):
            try:
                held = exe[exe_offset(exe, ptr, len(rows)):][:len(rows)]
            except ValueError:
                held = None
            if held != rows:
                raise ValueError("logo type %d: the code segment's table at %#x doesn't match "
                                 "%s" % (t, ptr, p))
            ptr, count = retail_table, retail_count
        elif (ptr, count) != (retail_table, retail_count):
            raise ValueError("logo type %d: table %#x and count %d, not the retail %#x and %d "
                             "or the switch's %#x and %d" % (t, ptr, count, retail_table,
                                                             retail_count, TABLES[t], NEW_LOGO_COUNT))
        size = retail_count * ROW
        if exe[exe_offset(exe, retail_table, size):][:size] != index_rows(packs[p])[:size]:
            raise ValueError("%s: entries 0-%d don't match the executable's table at %#x"
                             % (p, retail_count - 1, retail_table))
        regions.append((TABLES[t], rows, "logo type %d's index table, %d rows" % (t, NEW_LOGO_COUNT)))
        words.append((ptr_at, ptr, TABLES[t], "logo type %d's index table, in the code segment" % t))
        words.append((count_at, count, NEW_LOGO_COUNT, "logo type %d's entry count" % t))
    return regions, words


# --- the advert boards -----------------------------------------------------------------------
ADT_FILE, ADT_HED = "STADIUM/ADT_TEXCMN.PAC", "STADIUM/ADT_TEXCMN.HED"
ADT_COUNT = 419                  # PAL retail
BOARD_ENTRIES = {MULTIMEDIA: 419, GAMING: 420}
BOARD_TEMPLATE = 7               # a board logo: 128x32, 8 bpp, its own CT16 palette
BOARD_SIZE = (128, 32)


def board_entry(template_blob, png):
    """A PRSH .svr of the picture `png`, laid out like the template entry: scaled to the
    texture (texmap.pack_picture: alpha 0x80 is the PS2's opaque) on a new palette."""
    import texmap
    raw = pac.prsh_expand(template_blob)
    tex = svr.parse_svr(raw)
    if (tex.width, tex.height) != BOARD_SIZE or tex.bpp != 8 or not tex.palette_entries:
        raise ValueError("board template is %dx%d %d bpp, not a 128x32 8 bpp board"
                         % (tex.width, tex.height, tex.bpp))
    pixels, _ = texmap.pack_picture(png, BOARD_SIZE)
    return pac.prsh_wrap(svr.replace_pictures(raw, {0: pixels}))


def append_boards(data, folder, release=PAL):
    """ADT_TEXCMN.PAC with 233's and 234's boards appended from the adboard pictures in
    `folder`: PAL entries 419 and 420, Japanese 417 and 418 (release.board_entries). A pack
    that already has them comes back unchanged; any other count is refused."""
    h, blobs = pac.binpac_blobs(data)
    retail = release.adt_count
    if h.count == retail + len(IDS):
        return data
    if h.count != retail:
        raise ValueError("%s has %d entries, not %d (retail) or %d" % (
            ADT_FILE, h.count, retail, retail + len(IDS)))
    new = [board_entry(blobs[BOARD_TEMPLATE], os.path.join(folder, ADBOARD % PREFIXES[sid]))
           for sid in IDS]
    return pac.build_binpac(pac.grow_binpac_header(data[:h.header_size], h.count + len(new)), blobs + new)


def _i(op, rs, rt, imm):
    return op << 26 | rs << 21 | rt << 16 | imm & 0xFFFF


def _r(rs, rt, rd, funct):
    return rs << 21 | rt << 16 | rd << 11 | funct


# GAMEPRG.REL 0x1d31b8 (one caller, the 12-board loop's jal at 0x1d1d28, which passes the
# board byte, 0-255) gives a board value its textures: retail a2 = clamp(value - 1, 0,
# 205), primary a2 + 7 (0x1d31f8), the second frame a2 + 0xd5 (0x1d3210, places 1-4), the
# curve nibbles 0x24ded8[a2]. Values 233 and 234 now take entries 419 and 420 with a2 = 0
# (the blank second frame 213 and table[0]); every other value as retail. In place: v0 and
# v1 are set again at 0x1d31f4/0x1d31f8, t2 is read nowhere else in the leaf (to its jr ra
# at 0x1d3288), and no relocation site or outside branch is in 0x1d31bc-0x1d31f8.
V0, V1, A1, A2, T1, T2 = 2, 3, 5, 6, 9, 10
BOARD_FUNC, BOARD_CALLER = 0x1D31B8, 0x1D1D28
BOARD_WORDS = (     # (offset, retail word, new word, what)
    (0x1D31BC, 0x24C6FFFF, _r(A1, 0, T1, 0x2D), "move t1,a1"),
    (0x1D31C0, 0x04C10003, _i(0x09, A2, V0, -0xE9), "addiu v0,a2,-233"),
    (0x1D31C4, 0x00A0482D, _i(0x0B, V0, V1, 2), "sltiu v1,v0,2: 233 or 234"),
    (0x1D31C8, 0x10000008, _i(0x09, V0, T2, 0x1A3), "addiu t2,v0,419: entry 419 or 420"),
    (0x1D31CC, 0x0000302D, _r(0, V1, A2, 0x0B), "movn a2,zero,v1"),
    (0x1D31D0, 0x240200E7, _i(0x09, 0, V0, 7), "addiu v0,zero,7"),
    (0x1D31D4, 0x14C20003, _r(V0, V1, T2, 0x0A), "movz t2,v0,v1: other values 7, as retail"),
    (0x1D31D8, 0x28C300CE, _r(0, A2, V1, 0x2B), "sltu v1,zero,a2"),
    (0x1D31DC, 0x10000003, _r(A2, V1, A2, 0x23), "subu a2,a2,v1: max(value - 1, 0)"),
    (0x1D31E0, 0x240600CD, _i(0x0A, A2, V1, 0xCE), "slti v1,a2,0xce"),
    (0x1D31F8, 0x24C30007, _r(A2, T2, V1, 0x21), "addu v1,a2,t2: the primary texture"),
)
BOARD_KEPT = ((0x1D31B8, 0x0080402D), (0x1D31E4, 0x240200CD), (0x1D31E8, 0x0043300A),
              (0x1D31EC, 0x24070014), (0x1D31F4, 0x01271018), (0x1D3210, 0x24C300D5))

# The Japanese GAMEPRG.REL's board leaf (0x1d2508, PAL's 0x1d31b8; one caller, the 12-board
# loop) has no case for PAL's value 232 (adidas' "+10"): a2 = clamp(value - 1, 0, 204),
# primary a2 + 7 (0x1d2538), second frame a2 + 0xd4. It is three words shorter than PAL's,
# too short to rewrite in place, so its words 0x1d250c-0x1d2518 call a routine in the code
# segment (JP_BOARD_CODE, CAVE + 0xf200, the room PAL leaves zero), keeping $ra in $t3: the
# routine sets a2 and t2 (417 or 418 for values 233 and 234 with a2 = 0, else 7 and the
# retail clamp) and returns with $ra restored; 0x1d251c branches on to 0x1d252c, and
# 0x1d2538 adds t2. No relocation site and no outside branch is in 0x1d250c-0x1d2538, and
# the leaf reads neither $t2 nor $t3 (empirical, ISO_JP/DLL/GAMEPRG.REL).
JP_BOARD_FUNC, JP_BOARD_FROM = 0x1D2508, 0x1D250C
JP_BOARD_CODE = CAVE + 0xF200
T3, RA = 11, 31
JP_BOARD_RETAIL = (0x24C6FFFF, 0x04C10003, 0x00A0482D, 0x10000004, 0x0000302D, 0x28C300CD,
                   0x240200CC, 0x0043300A, 0x24070014, 0x25050280, 0x01271018, 0x24C30007)


def _move(rd, rs):
    return _r(rs, 0, rd, 0x2D)


def jp_board_code_words(release):
    """The code segment's routine the Japanese board leaf calls (a2 the board value)."""
    first = release.board_entries[MULTIMEDIA]
    return (_i(0x09, A2, V0, -MULTIMEDIA), _i(0x0B, V0, V1, 2),     # v1: 233 or 234
            _i(0x04, V1, 0, 4), _i(0x09, V0, T2, first),            # beqz v1, retail; t2 = 417 or 418
            _move(A2, 0), _r(RA, 0, 0, 8), _move(RA, T3),           # a2 = 0; jr ra; ra = t3
            _i(0x09, A2, A2, -1), _i(0x01, A2, 1, 2),               # retail: a2 = value - 1; bgez
            _i(0x09, 0, T2, 7), _move(A2, 0),                       # t2 = 7; a2 = 0 below 0
            _i(0x0A, A2, V1, 0xCD), _i(0x09, 0, V0, 0xCC),          # at most 204, as retail
            _r(V0, V1, A2, 0x0A), _r(RA, 0, 0, 8), _move(RA, T3))


def jp_board_words():
    """(old, new): the Japanese leaf's 12 words from 0x1d250c."""
    new = list(JP_BOARD_RETAIL)
    new[0:5] = [_move(T3, RA), 0x0C000000 | JP_BOARD_CODE >> 2, _move(T1, A1),
                _i(0x04, 0, 0, 4), 0]                               # b 0x1d252c; nop
    new[11] = _r(A2, T2, V1, 0x21)                                  # addu v1,a2,t2: the primary
    return tuple(JP_BOARD_RETAIL), tuple(new)


# --- a small R5900 interpreter ---------------------------------------------------------------
def _s32(v):
    v &= M32
    return v | 0xFFFFFFFF00000000 if v & 0x80000000 else v


def _i64(v):
    return v - (1 << 64) if v >> 63 else v


def _i32(v):
    v &= M32
    return v - (1 << 32) if v & 0x80000000 else v


class Cpu:
    """Enough of the EE for this switch's code and the game code around it: integer ops,
    loads and stores (ldl/ldr/sdl/sdr and 128-bit lq/sq included), branches with their
    delay slots, and `stubs` {address: function(cpu)} standing in for called functions
    (they return through $ra)."""

    def __init__(self, size=0x2000000):
        self.mem = bytearray(size)
        self.r = [0] * 32
        self.rq = [0] * 32          # upper 64 bits, moved by lq/sq only
        self.lo = self.hi = 0
        self.stubs = {}

    def load(self, addr, data):
        self.mem[addr:addr + len(data)] = data

    def ld(self, a, n):
        return int.from_bytes(self.mem[a:a + n], "little")

    def st(self, a, v, n):
        self.mem[a:a + n] = (v & ((1 << (8 * n)) - 1)).to_bytes(n, "little")

    def run(self, pc, stop, limit=200000):
        r, npc = self.r, pc + 4
        for _ in range(limit):
            if pc == stop:
                return
            if pc in self.stubs:
                self.stubs[pc](self)
                r[0] = 0
                pc, npc = r[31] & M32, (r[31] + 4) & M32
                continue
            w = self.ld(pc, 4)
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            imm = w & 0xFFFF
            simm = imm - 0x10000 if imm & 0x8000 else imm
            target, skip = None, False
            if op == 0:
                rd, sa, fn = w >> 11 & 31, w >> 6 & 31, w & 63
                a, b = r[rs], r[rt]
                v = None
                if fn == 0x00: v = _s32(b << sa)
                elif fn == 0x02: v = _s32((b & M32) >> sa)
                elif fn == 0x03: v = _s32(_i32(b) >> sa)
                elif fn == 0x08: target = a & M32
                elif fn == 0x09: target, v = a & M32, pc + 8
                elif fn == 0x0A: v = a if b == 0 else r[rd]
                elif fn == 0x0B: v = a if b != 0 else r[rd]
                elif fn == 0x10: v = self.hi
                elif fn == 0x12: v = self.lo
                elif fn in (0x18, 0x19):
                    p = _i32(a) * _i32(b) if fn == 0x18 else (a & M32) * (b & M32)
                    self.lo, self.hi = _s32(p), _s32(p >> 32)
                    v = self.lo
                elif fn in (0x1A, 0x1B):
                    x, y = (_i32(a), _i32(b)) if fn == 0x1A else (a & M32, b & M32)
                    if y:
                        q = abs(x) // abs(y) * (1 if (x < 0) == (y < 0) else -1)
                        self.lo, self.hi = _s32(q), _s32(x - q * y)
                elif fn in (0x20, 0x21): v = _s32(a + b)
                elif fn in (0x22, 0x23): v = _s32(a - b)
                elif fn == 0x24: v = a & b
                elif fn == 0x25: v = a | b
                elif fn == 0x26: v = a ^ b
                elif fn == 0x27: v = ~(a | b) & M64
                elif fn == 0x2A: v = int(_i64(a) < _i64(b))
                elif fn == 0x2B: v = int(a < b)
                elif fn in (0x2C, 0x2D): v = (a + b) & M64
                elif fn in (0x2E, 0x2F): v = (a - b) & M64
                else:
                    raise ValueError("%#x: SPECIAL %#x not emulated" % (pc, fn))
                if rd and v is not None:
                    r[rd] = v & M64
            elif op == 1:
                if rt > 3:
                    raise ValueError("%#x: REGIMM %#x not emulated" % (pc, rt))
                cond = _i64(r[rs]) < 0 if rt in (0, 2) else _i64(r[rs]) >= 0
                if cond:
                    target = (npc + (simm << 2)) & M32
                elif rt in (2, 3):
                    skip = True
            elif op in (2, 3):
                if op == 3:
                    r[31] = pc + 8
                target = (pc & 0xF0000000) | (w & 0x3FFFFFF) << 2
            elif op in (4, 5, 6, 7, 0x14, 0x15, 0x16, 0x17):
                a, b = r[rs], r[rt]
                cond = (a == b, a != b, _i64(a) <= 0, _i64(a) > 0)[op & 3]
                if cond:
                    target = (npc + (simm << 2)) & M32
                elif op >= 0x14:
                    skip = True
            elif op in (8, 9):
                if rt: r[rt] = _s32(r[rs] + simm)
            elif op == 0x0A:
                if rt: r[rt] = int(_i64(r[rs]) < simm)
            elif op == 0x0B:
                if rt: r[rt] = int(r[rs] < (simm & M64))
            elif op == 0x0C:
                if rt: r[rt] = r[rs] & imm
            elif op == 0x0D:
                if rt: r[rt] = r[rs] | imm
            elif op == 0x0E:
                if rt: r[rt] = r[rs] ^ imm
            elif op == 0x0F:
                if rt: r[rt] = _s32(imm << 16)
            elif op in (0x18, 0x19):
                if rt: r[rt] = (r[rs] + simm) & M64
            else:
                a = (r[rs] + simm) & M32
                v = None
                if op == 0x20: v = self.ld(a, 1); v = (v - 0x100 if v & 0x80 else v) & M64
                elif op == 0x21: v = self.ld(a, 2); v = (v - 0x10000 if v & 0x8000 else v) & M64
                elif op == 0x23: v = _s32(self.ld(a, 4))
                elif op == 0x24: v = self.ld(a, 1)
                elif op == 0x25: v = self.ld(a, 2)
                elif op == 0x27: v = self.ld(a, 4)
                elif op == 0x37: v = self.ld(a, 8)
                elif op == 0x1E:
                    v, q = self.ld(a & ~15, 8), self.ld((a & ~15) + 8, 8)
                    if rt:
                        self.rq[rt] = q
                elif op == 0x1A:                    # ldl: a down to its dword's start, the high bytes
                    v = r[rt]
                    for i in range((a & 7) + 1):
                        sh = 8 * (7 - i)
                        v = (v & ~(0xFF << sh)) | self.ld(a - i, 1) << sh
                    v &= M64
                elif op == 0x1B:                    # ldr: a up to its dword's end, the low bytes
                    v = r[rt]
                    for i in range(8 - (a & 7)):
                        v = (v & ~(0xFF << (8 * i))) | self.ld(a + i, 1) << (8 * i)
                    v &= M64
                elif op == 0x28: self.st(a, r[rt], 1)
                elif op == 0x29: self.st(a, r[rt], 2)
                elif op == 0x2B: self.st(a, r[rt], 4)
                elif op == 0x3F: self.st(a, r[rt], 8)
                elif op == 0x1F:
                    self.st(a & ~15, r[rt], 8)
                    self.st((a & ~15) + 8, self.rq[rt] if rt else 0, 8)
                elif op == 0x2C:                    # sdl
                    for i in range((a & 7) + 1):
                        self.st(a - i, r[rt] >> (8 * (7 - i)), 1)
                elif op == 0x2D:                    # sdr
                    for i in range(8 - (a & 7)):
                        self.st(a + i, r[rt] >> (8 * i), 1)
                elif op == 0x2F:                    # cache
                    pass
                else:
                    raise ValueError("%#x: opcode %#x not emulated" % (pc, op))
                if v is not None and rt:
                    r[rt] = v
            r[0] = 0
            if skip:
                pc, npc = npc + 4, npc + 8
            elif target is not None:
                pc, npc = npc, target
            else:
                pc, npc = npc, npc + 4
        raise ValueError("runaway from %#x" % pc)


def exe_segments(exe):
    """[(address, bytes)] of the executable's loadable segments."""
    phoff, = struct.unpack_from("<I", exe, 0x1C)
    phentsize, phnum = struct.unpack_from("<HH", exe, 0x2A)
    out = []
    for k in range(phnum):
        typ, off, vaddr, _, filesz = struct.unpack_from("<5I", exe, phoff + k * phentsize)
        if typ == 1:
            out.append((vaddr, exe[off:off + filesz]))
    return out


def cave_bytes(pd, regions):
    """The code segment, CAVE..CAVE_END, holding `regions` [(address, bytes, what)]."""
    cave = bytearray(CAVE_END - CAVE)
    for addr, data, _ in regions:
        cave[addr - CAVE:addr - CAVE + len(data)] = data
    return bytes(cave)


STOP = 0x1FFFF00
SAVED = {16, 17, 18, 19, 20, 21, 22, 23, 28, 29, 30, 31}


# --- selftest: the records, the accessors and the discount (SIMPRG.REL) ------------------------
SIM_BASE = 0xC75000              # SIMPRG.REL's address in a PCSX2 career (DOC/ECONOMY.md)
SIM_STACK, SIM_BUF, SIM_SLOTS, MEMSET_STUB = 0x1F00000, 0x1E00000, 0x1D00000, 0x40
GETDB, GETPTR, GET_DISCOUNT, SLOT_GETTER = 0x160DC0, 0x160E98, 0x16C5E0, 0x168B38


def sim_cpu(rel_path, pd, patched, regions, release=PAL):
    """SIMPRG.REL at SIM_BASE with its local relocations applied (memset sent to a stub),
    and the code segment with `regions` when `patched`; `release` places the switch's
    words and the slot getter in this build's SIMPRG.REL."""
    import snr2
    m = snr2.Snr2(rel_path)
    img = bytearray(m.data)
    if patched:
        for off, old, new, why in pd.nexxus_simprg_changes():
            struct.pack_into("<I", img, release.rel_at(off), new)
    tg = m.targets()
    for site, kind in m.local:
        if site + 4 > len(img):
            continue
        w, t = u32(img, site), tg.get(site)
        if kind == snr2.L_HI16 and t is not None:
            w = (w & 0xFFFF0000) | ((t + SIM_BASE + 0x8000) >> 16 & 0xFFFF)
        elif kind == snr2.L_LO16 and t is not None:
            w = (w & 0xFFFF0000) | ((t + SIM_BASE) & 0xFFFF)
        elif kind == snr2.L_J26:
            w = (w & 0xFC000000) | (((w & 0x3FFFFFF) + (SIM_BASE >> 2)) & 0x3FFFFFF)
        elif kind == snr2.L_W32:
            w = (w + SIM_BASE) & M32
        struct.pack_into("<I", img, site, w)
    for site, (t, s, a) in m.ext_by_site().items():
        if m.syms[s][0] == "memset" and site + 4 <= len(img):
            struct.pack_into("<I", img, site, 0x0C000000 | MEMSET_STUB >> 2)
    cpu = Cpu()
    cpu.load(SIM_BASE, img)
    if patched:
        cpu.load(CAVE, cave_bytes(pd, regions))

    def memset(c):
        for i in range(c.r[6] & M32):
            c.mem[(c.r[4] + i) & M32] = c.r[5] & 0xFF
        c.r[2] = c.r[4]

    def slot_getter(c):
        c.r[2] = SIM_SLOTS + 0x14 * (c.r[4] & M32)
    cpu.stubs = {MEMSET_STUB: memset, SIM_BASE + release.rel_at(SLOT_GETTER): slot_getter}
    return cpu


def sim_call(cpu, func, args):
    """Call SIMPRG.REL function `func`; (registers, the registers it changed)."""
    before = {r: 0x5A5A0000 + r for r in range(1, 32)}
    before.update({29: SIM_STACK, 31: STOP})
    before.update(args)
    for k, v in before.items():
        cpu.r[k] = v & M64
    cpu.run(SIM_BASE + func, STOP)
    return list(cpu.r), {k for k in range(1, 32) if cpu.r[k] != (before[k] & M64)}


def selftest_records(iso, pd, exe, regions, release=PAL):
    rel_path = os.path.join(iso, SIMPRG)
    with open(rel_path, "rb") as g:
        rel = g.read()
    at = release.rel_at
    getdb, getptr, get_discount = at(GETDB), at(GETPTR), at(GET_DISCOUNT)
    rec_table, discount_word = at(REC_TABLE), at(0x16C680)
    new = records(rel, exe, None, release)
    new = {MULTIMEDIA: new[:REC_SIZE], GAMING: new[REC_SIZE:]}
    bad = ["SIMPRG.REL " + p for p in pd.nexxus_simprg_problems(rel_path, at)]
    setup, invest, upkeep = oceania_categories(exe, release)
    if (setup, invest, upkeep) != (41, 54, 67):
        bad.append("Oceania's discount categories are %r, not (41, 54, 67)" % ((setup, invest, upkeep),))
    runs = 0
    ids = (0, 1, 2, 37, 150, 184, 200, 201, 205, 206, 212, 213, 214, 231, 232, 233, 234, 235, 236,
           255, 0x10000, M32)
    for patched in (False, True):
        cpu = sim_cpu(rel_path, pd, patched, regions, release)
        for sid in ids:
            for misalign in (0, 1, 3, 5):
                buf = SIM_BUF + misalign
                cpu.mem[buf - 0x10:buf + 0x58] = b"\xaa" * 0x68
                out, changed = sim_call(cpu, getdb, {4: buf, 5: sid})
                runs += 1
                got = bytes(cpu.mem[buf:buf + REC_SIZE])
                guard = bytes(cpu.mem[buf - 0x10:buf]) + bytes(cpu.mem[buf + REC_SIZE:buf + REC_SIZE + 0x10])
                if 1 <= sid <= RETAIL_RECORDS:
                    want = 0, record_of(rel, sid, release)
                elif patched and sid in IDS:
                    want = 0, new[sid]
                else:
                    want = M64, b"\xaa" * REC_SIZE
                if (out[2], got) != want or guard != b"\xaa" * 0x20:
                    bad.append("GetDb(%#x) %s, buffer +%d: $v0 %#x, the copy %s" % (
                        sid, "patched" if patched else "retail", misalign, out[2],
                        "right" if got == want[1] else "wrong"))
                allowed = {2, 3, 4, 5, 6, 7, 8} if patched or 1 <= sid <= RETAIL_RECORDS else {2, 6}
                if not changed <= allowed:
                    bad.append("GetDb(%#x) changes registers %s" % (sid, sorted(changed - allowed)))
            out, changed = sim_call(cpu, getptr, {4: sid})
            runs += 1
            if 1 <= sid <= RETAIL_RECORDS:
                want = SIM_BASE + rec_table + sid * REC_SIZE
            elif patched and sid in IDS:
                want = RECORDS + (sid - MULTIMEDIA) * REC_SIZE
            else:
                want = 0
            if out[2] != want:
                bad.append("the pointer to %#x: %#x, not %#x" % (sid, out[2], want))
            elif want and bytes(cpu.mem[want:want + REC_SIZE]) != (
                    record_of(rel, sid, release) if sid <= RETAIL_RECORDS else new[sid]):
                bad.append("the pointer to %#x: the wrong record there" % sid)
            if not changed <= {2, 3}:
                bad.append("the pointer to %#x changes registers %s" % (sid, sorted(changed - {2, 3})))

    # The fees: FEES as they are, and with sponsor-fees' rule on +0x14 and +0x18 only.
    cut = pd.income_cut
    if tuple(pd.INCOME_TABLES["sponsor-fees"][4]) != CUT_FIELDS:
        bad.append("sponsor-fees cuts %s, not %s" % (pd.INCOME_TABLES["sponsor-fees"][4], CUT_FIELDS))
    lines = []
    for label, c in (("", None), (" with sponsor-fees", cut)):
        block = records(rel, exe, c, release)
        for k, sid in enumerate(IDS):
            got = struct.unpack_from("<3I", block, k * REC_SIZE + 0x10)
            want = tuple(cut(f) if c and off in CUT_FIELDS else f for off, f in zip(FEE_FIELDS, FEES[sid]))
            if got != want:
                bad.append("record %d's fees%s: %s, not %s" % (sid, label, got, want))
            lines.append("record %d's fees%s: %s" % (sid, label, " ".join("+%#x %d" % (o, v) for o, v in zip(FEE_FIELDS, got))))
        if block[:0x10] != new[MULTIMEDIA][:0x10] or any(
                block[k * REC_SIZE + o] != new[sid][o] for k, sid in enumerate(IDS)
                for o in range(REC_SIZE) if not 0x10 <= o < 0x1C):
            bad.append("the fee cut changes more than the fees")
    if records(rel, exe, cut, release)[REC_SIZE + 0x10:REC_SIZE + 0x1C] != new[GAMING][0x10:0x1C]:
        bad.append("sponsor-fees' cut changes 234's fees")
    if cut(FEES[MULTIMEDIA][1]) != 525000 or cut(FEES[MULTIMEDIA][2]) != FEES[MULTIMEDIA][2]:
        bad.append("sponsor-fees' cut of 233: %d and %d, not 525000 and %d" % (
            cut(FEES[MULTIMEDIA][1]), cut(FEES[MULTIMEDIA][2]), FEES[MULTIMEDIA][2]))
    tops = {}
    for n in range(1, 201):
        r = record_of(rel, n, release)
        t = tops.setdefault(r[8], [0, 0])
        t[0] = max(t[0], u32(r, 0x14))
        if u32(r, 0x18) != u32(r, 0x14):     # 26 and 27 hold one fee for both kinds
            t[1] = max(t[1], u32(r, 0x18))
    for sid in IDS:
        size = new[sid][8]
        main, sub = tops[size]
        if not (main < FEES[sid][1] and sub < FEES[sid][2]):
            bad.append("record %d (size %d) isn't above the size's retail tops %d and %d" % (sid, size, main, sub))
        lines.append("record %d: company size %d, the retail tops %d and %d" % (sid, size, main, sub))

    # The discount: retail pwkSponsor_GetDiscount (0x16c5e0, its code unchanged) reads the
    # records' own pairs, so a slot holding 233 or 234 changes its category only.
    if u32(rel, discount_word) != 0x16000004:
        bad.append("SIMPRG.REL %#x holds %08x, not the retail 16000004" % (
            discount_word, u32(rel, discount_word)))
    if any(off <= 0x16C680 < off + 4 for off, *_ in pd.nexxus_simprg_changes()) or any(
            GET_DISCOUNT <= off < 0x16C6E0 for off, *_ in pd.nexxus_simprg_changes()):
        bad.append("the switch changes pwkSponsor_GetDiscount's code")
    cats = {sid: discount_category(sid, exe, release) for sid in IDS}
    if cats != {MULTIMEDIA: 10, GAMING: 41}:
        bad.append("the discount categories are %r, not 10 and 41" % cats)

    def model(slots, patched):
        table = [0] * 0x44
        s1 = s2 = 0
        for n, sid in enumerate(slots):
            if sid >= 0x80000000:
                continue
            if 1 <= sid <= RETAIL_RECORDS:
                r = record_of(rel, sid, release)
            elif patched and sid in IDS:
                r = new[sid]
            else:
                continue
            if n == 0:
                s1, s2 = r[0x33], r[0x32]
            elif n != 13:
                s1, s2 = r[0x35], r[0x34]
            table[s2] = max(table[s2], s1)       # slot 13 reuses the last pair (a retail quirk)
        return table

    def emulate(cpu, slots):
        for n, sid in enumerate(slots):
            cpu.st(SIM_SLOTS + 0x14 * n, sid, 4)
            cpu.st(SIM_SLOTS + 0x14 * n + 0x11, 0, 1)
        table = []
        for cat in range(0x44):
            out, changed = sim_call(cpu, get_discount, {4: cat})
            table.append(out[2])
            if changed & SAVED - {29}:
                bad.append("GetDiscount changes saved registers %s" % sorted(changed & SAVED))
        return table

    retail, patched = (sim_cpu(rel_path, pd, False, regions, release),
                       sim_cpu(rel_path, pd, True, regions, release))
    E = M32
    for sid in IDS:
        for n, pct in ((0, MAIN_PERCENT), (1, SUB_PERCENT), (7, SUB_PERCENT), (12, SUB_PERCENT)):
            slots = [E] * 14
            slots[n] = sid
            got, empty = emulate(patched, slots), emulate(patched, [E] * 14)
            runs += 2 * 0x44
            diff = {c: got[c] for c in range(0x44) if got[c] != empty[c]}
            if diff != {cats[sid]: pct}:
                bad.append("GetDiscount with %d in slot %d changes %s, not {%d: %d}" % (sid, n, diff, cats[sid], pct))
            if n < 2:
                lines.append("GetDiscount, %d in slot %d: category %d at %d%%, no other category" % (
                    sid, n, cats[sid], got[cats[sid]]))
    rng = random.Random(233234)
    givers = [n for n in range(1, 201) if record_of(rel, n, release)[0x32] in cats.values()]
    scenarios = [[E] * 14, [GAMING] + [E] * 13, [MULTIMEDIA] + [0] * 13,
                 [givers[0], E, E, E, E, MULTIMEDIA] + [E] * 8,
                 [GAMING, MULTIMEDIA] + [E] * 11 + [212],
                 [MULTIMEDIA, GAMING] + [E] * 11 + [207],
                 [232, 213, 231, 235] + [E] * 10]
    for _ in range(40):
        pool = list(range(1, 201)) + [MULTIMEDIA, GAMING, 0, E, 213, 232]
        scenarios.append([rng.choice(pool) for _ in range(13)] + [rng.choice((206, 207, 212, E))])
    for slots in scenarios:
        for cpu, is_patched in ((retail, False), (patched, True)):
            table = model(slots, is_patched)
            got = emulate(cpu, slots)
            runs += 0x44
            for cat in range(0x44):
                if got[cat] != table[cat]:
                    bad.append("GetDiscount(%d) with %s: %d, not %d" % (cat, slots, got[cat], table[cat]))
        if not any(s in IDS for s in slots) and model(slots, True) != model(slots, False):
            bad.append("the discounts with %s differ from retail" % slots)
    return lines + ["records, accessors, fees and discount: %d runs" % runs], bad


# --- selftest: your ground's boards (SLES 0x213618-0x21373c) -------------------------------
HB_START, HB_BACK, HB_SP, HB_S5 = 0x213618, 0x21373C, 0x1F00000, 0x1E00000
NTH_SUB = 0x212F38


def homeboard_model(slots, patched):
    subs = [s & 0xFF for s in slots[1:13] if s > 0]
    boards = [subs[i % len(subs)] for i in range(12)] if subs else [0] * 12
    if patched and slots[0] in IDS:
        cycle = subs[:min(len(subs), 11)] + [slots[0]]
        boards = [cycle[i % len(cycle)] for i in range(12)]
    return boards


def homeboard_cpu(exe, patched, pd, regions, release=PAL):
    cpu = Cpu()
    for vaddr, data in exe_segments(exe):
        cpu.load(vaddr, data)
    if patched:
        for pal, old, new, why in pd.nexxus_homeboard_changes(release.japanese):
            addr = release.at(pal)
            if cpu.ld(addr, 4) != old:
                raise ValueError("SLES %#x holds %08x, not %08x" % (addr, cpu.ld(addr, 4), old))
            cpu.st(addr, new, 4)
        cpu.load(CAVE, cave_bytes(pd, regions))

    def get_my_sponsors(c):          # the relocated jal 0 (SIMPRG's pwkSponsor_GetMySponsors)
        buf = c.r[4] & M32
        for n, sid in enumerate(c.slots):
            rec = bytearray(struct.pack("<i", sid)) + bytes((n * 7 + k) & 0xFF for k in range(4, 0x14))
            c.mem[buf + 0x14 * n:buf + 0x14 * (n + 1)] = rec
        c.r[2] = 0
    cpu.stubs = {0: get_my_sponsors}
    return cpu


def homeboard_run(cpu, slots, seed, release=PAL):
    rnd = random.Random(seed)
    cpu.slots = slots
    for n in range(1, 32):
        cpu.r[n] = rnd.getrandbits(64)
        cpu.rq[n] = rnd.getrandbits(64)
    cpu.r[29], cpu.r[31], cpu.r[21] = HB_SP, 0xDEADBEE0, HB_S5
    cpu.mem[HB_SP - 0x1000:HB_SP + 0x400] = bytes(0x1400)
    cpu.mem[HB_S5:HB_S5 + 0x100] = bytes(rnd.getrandbits(8) for _ in range(0x100))
    cpu.st(HB_S5, 57, 4)
    before = bytes(cpu.mem[HB_S5:HB_S5 + 0x100])
    cpu.st(HB_SP + release.home_flag, 1, 4)          # your own home game
    cpu.run(release.at(HB_START), release.at(HB_BACK))
    after = bytes(cpu.mem[HB_S5:HB_S5 + 0x100])
    b = release.board_offset
    outside = [k for k in range(0x100) if not b <= k < b + 12 and before[k] != after[k]]
    return list(after[b:b + 12]), list(cpu.r), outside


def selftest_homeboard(exe, pd, regions, release=PAL):
    bad = []
    at = release.at
    nth = at(NTH_SUB)
    expect = {0x213688: 0x10000000 | release.hook_skip, 0x21368C: 0x8EA20000, 0x213624: 0x0C000000,
              0x213628: 0x0000982D, 0x21362C: 0x26B20000 | release.board_offset, 0x21363C: 0x27A400B4,
              0x213660: 0x0C000000 | nth >> 2, 0x213678: 0xA0620000, 0x213684: 0x0004880A,
              0x212F48: 0x0C000000, 0x212F74: 0x90620000, HB_START: 0x8FA50000 | release.home_flag}
    bad += ["executable %#x holds %08x, not %08x" % (at(a), exe_word(exe, at(a)), w)
            for a, w in expect.items() if exe_word(exe, at(a)) != w]
    first, data = exe_segments(exe)[0]
    calls = [first + k for k in range(0, len(data) - 3, 4) if u32(data, k) == 0x0C000000 | nth >> 2]
    if calls != [at(0x213660)]:
        bad.append("%#x is called from %s, not only %#x" % (
            nth, ", ".join("%#x" % c for c in calls), at(0x213660)))
    if bad:
        return [], bad
    retail, patched = (homeboard_cpu(exe, False, pd, regions, release),
                       homeboard_cpu(exe, True, pd, regions, release))

    def slots_of(main, subs, gaps=()):
        s = [-1] * 14
        s[0], s[13] = main, 208
        for n, sid in zip([n for n in range(1, 13) if n not in gaps], subs):
            s[n] = sid
        return s
    cases = [[-1] * 14, slots_of(-1, [12, 77, 150]), slots_of(-1, list(range(101, 113))),
             slots_of(233, [12, 77, 150]), slots_of(234, list(range(101, 113))),
             slots_of(150, [12, 77, 150]), slots_of(150, []), slots_of(233, []), slots_of(234, [40]),
             slots_of(233, list(range(1, 12))), slots_of(234, [5, 6, 7], (1, 4, 9)),
             slots_of(233, [234, 233, 9]), slots_of(232, [3, 4]), slots_of(235, [3, 4]),
             slots_of(233 + 256, [3, 4]), [0] * 13 + [208]]
    rnd = random.Random(1)
    for _ in range(300):
        k = rnd.randint(0, 12)
        cases.append(slots_of(rnd.choice([-1, 0, 1, 150, 200, 201, 212, 232, 233, 234, 235]),
                              [rnd.choice([rnd.randint(1, 212), 233, 234]) for _ in range(k)],
                              tuple(rnd.sample(range(1, 13), 12 - k))))
    keep = (16, 17, 18, 19, 20, 21, 22, 23, 28, 29, 30, 31, 2)
    lines = []
    for n, slots in enumerate(cases):
        rb, rr, ro = homeboard_run(retail, slots, n, release)
        pb, pr, po = homeboard_run(patched, slots, n, release)
        ok = rb == homeboard_model(slots, False) and pb == homeboard_model(slots, True) and \
            not ro and not po and all(rr[k] == pr[k] for k in keep)
        if slots[0] not in IDS:
            ok = ok and pb == rb
        if not ok:
            bad.append("your ground's boards with slots %s: retail %s, patched %s" % (slots, rb, pb))
        if n in (3, 4, 7, 8):
            lines.append("your ground's boards, main %d and %d subs: %s" % (
                slots[0], sum(1 for s in slots[1:13] if s > 0), " ".join(str(b) for b in pb)))
    return lines + ["your ground's boards: %d cases" % len(cases)], bad


# --- selftest: the test builds' new career (SLES 0x257338) ---------------------------------
START_COPY, TEAM_POINTER, SET_LOGO, START_TABLE, SLOT0 = 0x257200, 0x257148, 0x26E3B0, 0x3994A8, 0x11CC4


def selftest_starter(exe, pd, fee, sub_fee, release=PAL):
    bad = []
    at = release.at
    start_copy, team_pointer, set_logo = at(START_COPY), at(TEAM_POINTER), at(SET_LOGO)
    # 0x257200 copies its six start records (0x3994a8 to +0x78) into slot 0 (byte 6 0xff),
    # slots 1-4 (0xfe, in turn) and slot 13 (0xfc), so the sub slot the starter fills is free.
    kinds = [exe[exe_offset(exe, at(START_TABLE) + 0x14 * i, 0x14) + 6] for i in range(6)]
    if kinds != [0xFF, 0xFE, 0xFE, 0xFE, 0xFE, 0xFC] or pd.NEXXUS_STARTER_SUB != 5:
        bad.append("the start records fill slots %s, not 0-4 and 13" % kinds)
    for addr, want in ((at(0x257338), 0x0C000000 | start_copy >> 2), (at(0x257338) + 4, 0),
                       (start_copy, 0x27BDFF60), (team_pointer, 0x27BDFFF0), (set_logo, 0x27BDFFD0)):
        if exe_word(exe, addr) != want:
            bad.append("executable %#x holds %08x, not %08x" % (addr, exe_word(exe, addr), want))
    start = exe[exe_offset(exe, at(START_TABLE), 0x14):][:0x14]
    if u32(start, 0) != 193 or start[6] != 0xFF:
        bad.append("start record 0 isn't 193 in the main slot: %s" % start.hex())
    if bad:
        return [], bad
    results = []
    for null in (False, True):
        cpu = Cpu()
        block = 0x1000000
        cpu.load(CAVE, cave_bytes(pd, [(STARTER_CODE, pd.words(*pd.nexxus_starter_words(at)), "")]))
        cpu.st(RECORDS + REC_SIZE + 0x14, fee, 4)
        cpu.st(RECORDS + 0x18, sub_fee, 4)
        calls = []

        def clobber(c):
            for k in (3, 4, 5, 6, 7, 8, 9):
                c.r[k] = 0xBAD0BAD0

        def copy(c):
            s = bytearray(0x14)
            s[0:4], s[4], s[5], s[7] = start[0:4], start[4], start[5], start[7]
            s[0xC:0x10] = start[0xC:0x10]
            c.mem[block + SLOT0:block + SLOT0 + 0x14] = s
            clobber(c)
            c.r[2] = 0x12345678

        def pointer(c):
            clobber(c)
            c.r[2] = 0 if null else block

        def logo(c):
            calls.append((c.r[4] & M32, c.r[5] & M32))
            clobber(c)
        cpu.stubs = {start_copy: copy, team_pointer: pointer, set_logo: logo}
        cpu.r[29], cpu.r[31], cpu.r[16], cpu.rq[16] = 0x1F00000, STOP, 0x5A5A5A5A, 0x1234
        cpu.run(STARTER_CODE, STOP)
        if (cpu.r[29], cpu.r[16], cpu.rq[16]) != (0x1F00000, 0x5A5A5A5A, 0x1234):
            bad.append("the starter doesn't keep $sp and $s0")
        sub = block + SLOT0 + 0x14 * pd.NEXXUS_STARTER_SUB
        results.append((bytes(cpu.mem[block + SLOT0:block + SLOT0 + 0x14]), calls,
                        bytes(cpu.mem[sub:sub + 0x14]),
                        bytes(cpu.mem[block + SLOT0 + 0x14:sub]) + bytes(cpu.mem[sub + 0x14:block + SLOT0 + 0x118])))
    want = bytearray(0x14)
    struct.pack_into("<I", want, 0, GAMING)
    want[5], want[7] = pd.NEXXUS_STARTER_TERM + 1, 1
    struct.pack_into("<I", want, 0xC, fee)
    want_sub = bytearray(0x14)
    struct.pack_into("<I", want_sub, 0, MULTIMEDIA)
    want_sub[5], want_sub[6], want_sub[7] = pd.NEXXUS_STARTER_TERM + 1, pd.NEXXUS_STARTER_SUB, 1
    struct.pack_into("<I", want_sub, 0xC, sub_fee)
    if results[0][:2] != (bytes(want), [(0, GAMING)]):
        bad.append("the starter leaves slot 0 %s and calls %s" % (results[0][0].hex(), results[0][1]))
    if results[0][2] != bytes(want_sub):
        bad.append("the starter leaves slot %d %s" % (pd.NEXXUS_STARTER_SUB, results[0][2].hex()))
    if any(results[0][3]):
        bad.append("the starter writes another slot")
    if results[1][1]:
        bad.append("the starter calls pwkTeam_SetLogoUnif with no club block")
    # The opening playoffs' two year starts (SIMPRG.REL 0x16af98: +4 += 1; 0x16b580: a slot
    # whose +5 < +4 is cleared) leave it as a week-1 signing of TERM seasons after its first.
    served, length, starts = want[4], want[5], 0
    while served + 1 <= length:           # a year start it survives
        served += 1
        starts += 1
    seasons = starts - 2 + 1              # the two playoff ones, then week 1's season and later ones
    if seasons != pd.NEXXUS_STARTER_TERM:
        bad.append("the starter's contract lasts %d seasons, not %d" % (seasons, pd.NEXXUS_STARTER_TERM))
    return ["test-build starter: slot 0 %s, slot %d %s, %d seasons"
            % (bytes(want).hex(), pd.NEXXUS_STARTER_SUB, bytes(want_sub).hex(), seasons)], bad


# --- selftest: the board textures (GAMEPRG.REL 0x1d31b8) ------------------------------------
def patch_gameprg(data):
    """GAMEPRG.REL with the board words; ValueError on a word that holds neither value."""
    out = bytearray(data)
    for a, old, new in [w[:3] for w in BOARD_WORDS] + [(a, w, w) for a, w in BOARD_KEPT]:
        held = u32(data, a)
        if held not in (old, new):
            raise ValueError("GAMEPRG.REL %#x holds %08x, not %08x or %08x" % (a, held, old, new))
        struct.pack_into("<I", out, a, new)
    return bytes(out)


def selftest_boards(iso):
    import snr2
    path = os.path.join(iso, GAMEPRG)
    m = snr2.Snr2(path)
    rel = m.data
    bad = []
    sites = {o for o, _ in m.local} | {e[0] for e in m.ext}
    hit = [a for a, *_ in BOARD_WORDS if a in sites]
    if hit:
        bad.append("GAMEPRG.REL relocation sites among the board words: %s" % hit)
    end = m.h["ext_rel_off"] & ~3
    calls = [o for o in range(0, end, 4) if u32(rel, o) == 0x0C000000 | BOARD_FUNC >> 2]
    if calls != [BOARD_CALLER]:
        bad.append("GAMEPRG.REL 0x1d31b8 is called from %s" % [hex(c) for c in calls])
    for o in range(BOARD_FUNC - 0x400, BOARD_FUNC + 0x4D4, 4):
        w = u32(rel, o)
        if w >> 26 in (4, 5, 6, 7, 0x14, 0x15, 0x16, 0x17) or (w >> 26 == 1 and w >> 16 & 31 < 4):
            t = o + 4 + ((w & 0xFFFF) - (0x10000 if w & 0x8000 else 0) << 2)
            if 0x1D31BC <= t <= 0x1D31F8 and not BOARD_FUNC <= o < 0x1D31F8:
                bad.append("GAMEPRG.REL %#x branches into the board words" % o)
    new_rel = patch_gameprg(rel)
    if patch_gameprg(new_rel) != new_rel:
        bad.append("the board words are not idempotent")
    obj = 0x1C00000

    def result(cpu, value, slot):
        cpu.mem[obj:obj + 0x400] = bytes(0x400)
        cpu.r[4], cpu.r[5], cpu.r[6], cpu.r[31] = obj, slot, value, STOP
        cpu.run(BOARD_FUNC, STOP)
        return bytes(cpu.mem[obj:obj + 0x400])
    cpus = []
    for data in (rel, new_rel):
        c = Cpu()
        c.load(0, data)
        cpus.append(c)
    wrong = 0
    for value in range(256):
        for slot in range(1, 13):
            a, b = result(cpus[0], value, slot), result(cpus[1], value, slot)
            if value in IDS:
                want = bytearray(result(cpus[0], 1, slot))
                struct.pack_into("<I", want, 0x280 + slot * 20, BOARD_ENTRIES[value])
                wrong += b != bytes(want)
            else:
                wrong += a != b
    if wrong:
        bad.append("the board textures: %d of 3072 values and places wrong" % wrong)
    return ["board textures: 256 values x 12 places, %d board words" % len(BOARD_WORDS)], bad


def selftest_boards_jp(iso, release):
    """The Japanese leaf with jp_board_words and the code segment's routine, emulated for
    every board value in every place against the retail leaf."""
    import snr2
    m = snr2.Snr2(os.path.join(iso, GAMEPRG))
    rel = m.data
    bad = []
    old, new = jp_board_words()
    span = range(JP_BOARD_FROM, JP_BOARD_FROM + 4 * len(old), 4)
    sites = {o for o, _ in m.local} | {e[0] for e in m.ext}
    if sites & set(span):
        bad.append("GAMEPRG.REL relocation sites among the board words: %s" % sorted(sites & set(span)))
    end = m.h["ext_rel_off"] & ~3
    calls = [o for o in range(0, end, 4) if u32(rel, o) == 0x0C000000 | JP_BOARD_FUNC >> 2]
    if len(calls) != 1:
        bad.append("GAMEPRG.REL %#x is called from %s" % (JP_BOARD_FUNC, [hex(c) for c in calls]))
    for o in range(0, end, 4):
        w = u32(rel, o)
        if w >> 26 in (4, 5, 6, 7, 0x14, 0x15, 0x16, 0x17) or (w >> 26 == 1 and w >> 16 & 31 < 4):
            t = o + 4 + ((w & 0xFFFF) - (0x10000 if w & 0x8000 else 0) << 2)
            if span[0] < t <= span[-1] and not JP_BOARD_FUNC <= o <= span[-1]:
                bad.append("GAMEPRG.REL %#x branches into the board words" % o)
    held = struct.unpack_from("<%dI" % len(old), rel, JP_BOARD_FROM)
    if held != old:
        bad.append("GAMEPRG.REL %#x doesn't hold the retail leaf" % JP_BOARD_FROM)
    patched = bytearray(rel)
    struct.pack_into("<%dI" % len(new), patched, JP_BOARD_FROM, *new)
    obj = 0x1C00000

    def result(cpu, value, slot):
        cpu.mem[obj:obj + 0x400] = bytes(0x400)
        cpu.r[4], cpu.r[5], cpu.r[6], cpu.r[31] = obj, slot, value, STOP
        cpu.run(JP_BOARD_FUNC, STOP)
        return bytes(cpu.mem[obj:obj + 0x400])
    retail, mod = Cpu(), Cpu()
    retail.load(0, rel)
    mod.load(0, bytes(patched))
    # The overlay is emulated at 0, so the routine's copy overlies GAMEPRG.REL's own bytes
    # there, which the leaf never reads.
    mod.load(JP_BOARD_CODE, struct.pack("<%dI" % 16, *jp_board_code_words(release)))
    wrong = 0
    for value in range(256):
        for slot in range(1, 13):
            a, b = result(retail, value, slot), result(mod, value, slot)
            if value in IDS:
                want = bytearray(result(retail, 1, slot))
                struct.pack_into("<I", want, 0x280 + slot * 20, release.board_entries[value])
                wrong += b != bytes(want)
            else:
                wrong += a != b
    if wrong:
        bad.append("the board textures: %d of 3072 values and places wrong" % wrong)
    return ["board textures (Japanese): 256 values x 12 places, %d words and a %d-word routine"
            % (len(old), len(jp_board_code_words(release)))], bad


# --- selftest: the packs and the text -----------------------------------------------------------
def stand_in_logos(folder):
    """Draw stand-ins for the six pictures in `folder` (the real ones are Nexxus's own,
    outside the repository), at the real ones' sizes."""
    from PIL import Image, ImageDraw
    for sid, colour in ((MULTIMEDIA, (200, 20, 30)), (GAMING, (20, 40, 200))):
        p = PREFIXES[sid]
        for name, size in ((BANNER, (2000, 667)), (SQUARE, (1500, 1500))):
            im = Image.new("RGBA", size, (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            w, h = size
            d.ellipse((w // 20, h // 10, w // 20 + h * 8 // 10, h * 9 // 10), fill=(250, 200, 0, 255))
            d.rectangle((w // 2, h // 3, w * 19 // 20, h * 2 // 3), fill=colour + (255,))
            im.save(os.path.join(folder, name % p))
        im = Image.new("RGBA", (512, 128), colour + (128,))
        ImageDraw.Draw(im).rectangle((32, 32, 480, 96), fill=(255, 255, 255, 128))
        im.save(os.path.join(folder, ADBOARD % p))


def read_dat(dat, file):
    with open(os.path.join(dat, file), "rb") as g:
        return g.read()


def cave_file_offset(exe):
    """The file offset of CAVE in `exe`: 0x74 past its first segment's file end, where
    PAL 0x46a2dc becomes 0x46a350 (the bytes there are zero on both releases)."""
    off, = struct.unpack_from("<I", exe, 0x34 + 4)
    size, = struct.unpack_from("<I", exe, 0x34 + 16)
    return off + size + 0x74


def selftest_packs(dat, exe, folder, release=PAL):
    lines, bad, final = [], [], {}
    packs = {p: read_dat(dat, p) for p in PACKS}
    for p in PACKS:
        t = PACK_TYPE[p]
        n = release.logo_counts[t]
        table = release.at(RETAIL_TABLES[t])
        held = exe[exe_offset(exe, table, n * ROW):][:n * ROW]
        if held != index_rows(packs[p]):
            bad.append("%s: the executable's table %#x differs from the pack's rows" % (p, table))
    blobs = make_logos(folder, packs)
    for p in PACKS:
        n = release.logo_counts[PACK_TYPE[p]]
        new = append_pack(packs[p], blobs[p], n)
        final[p] = new
        h, got = pac.binpac_blobs(new)
        old = pac.BinPac(packs[p])
        if append_pack(new, blobs[p], n) != new:
            bad.append("%s: appending is not idempotent" % p)
        if [e[:2] for e in h.entries[:n]] != [e[:2] for e in old.entries]:
            bad.append("%s: an existing entry moved" % p)
        template = logo_template(packs[p], p)
        for i in (n, n + 1):
            tex = svr.parse_svr(got[i])
            if (tex.fmt_name, tex.width, tex.height) != PACK_FORMAT[p] or \
                    len(got[i]) != old.entries[template][1]:
                bad.append("%s entry %d: %s %dx%d, %d bytes" % (p, i, tex.fmt_name, tex.width,
                                                                tex.height, len(got[i])))
        rows = table_rows(new, n)
        for sid in IDS:
            if rows[(sid - 1) * ROW:sid * ROW] != index_rows(new)[(n + sid - MULTIMEDIA) * ROW:][:ROW]:
                bad.append("%s: the table's row %d isn't entry %d" % (p, sid - 1, n + sid - MULTIMEDIA))
        lines.append("%s: %d -> %d entries, %d -> %d sectors, new %s and %s (from entry %d)" % (
            p, old.count, h.count, -(-len(packs[p]) // 0x800), -(-len(new) // 0x800),
            h.entries[n][2], h.entries[n + 1][2], template))
    regions, words = table_changes(exe, final, release)
    for addr, rows, what in regions:
        held = exe[cave_file_offset(exe) + addr - CAVE:][:len(rows)]
        if any(held):
            bad.append("the executable's file isn't zero where %s goes" % what)
    lines.append("logo tables: %d regions, %d words" % (len(regions), len(words)))
    adt = read_dat(dat, ADT_FILE)
    new = append_boards(adt, folder, release)
    h0, b0 = pac.binpac_blobs(adt)
    h, b = pac.binpac_blobs(new)
    if h0.count != release.adt_count:
        bad.append("ADT_TEXCMN: %d entries, not %d" % (h0.count, release.adt_count))
    if append_boards(new, folder, release) != new:
        bad.append("ADT_TEXCMN: appending is not idempotent")
    if h.header_size != h0.header_size or any(b[i] != b0[i] for i in range(h0.count)) or \
            [e[:2] for e in h.entries[:h0.count]] != [e[:2] for e in h0.entries]:
        bad.append("ADT_TEXCMN: an existing entry changed")
    t7 = svr.parse_svr(pac.prsh_expand(b0[BOARD_TEMPLATE]))
    for i in release.board_entries.values():
        t = svr.parse_svr(pac.prsh_expand(b[i]))
        if (t.pf, t.df, t.width, t.height, len(t.body)) != (t7.pf, t7.df, t7.width, t7.height, len(t7.body)):
            bad.append("ADT_TEXCMN entry %d isn't laid out like entry 7" % i)
    if read_dat(dat, ADT_HED) != adt[:h0.header_size]:
        bad.append("ADT_TEXCMN.HED isn't the pack's header")
    lines.append("%s: %d -> %d entries, %d -> %d sectors" % (
        ADT_FILE, h0.count, h.count, -(-len(adt) // 0x800), -(-len(new) // 0x800)))
    return lines, bad


def selftest_text(dat, release=PAL):
    """Both variants: as built without sponsor-eras (the operation sentence kept) and with
    it (stripped as sponsor-eras strips 1-200's)."""
    import sponsoreras
    lines, bad = [], []
    data = read_dat(dat, MES_FILE)
    old = open_mes(data)
    for stripped in (False, True):
        variant = "with sponsor-eras" if stripped else "without sponsor-eras"
        out, report, moved = apply_text(data, stripped, release)
        if apply_text(out, stripped, release)[0] != out:
            bad.append("MES.PAC (%s): adding the text is not idempotent" % variant)
        if moved and not release.mes_may_grow:
            bad.append("MES.PAC (%s) grew by %d sectors (a file passed its slot)" % (variant, moved))
        elif moved:
            lines.append("MES.PAC (%s) grows by %d sectors (patch_disc moves it)" % (variant, moved))
        new = open_mes(out)
        for key, (_, _, _, _, m) in old.files.items():
            n = new.files[key][4]
            if n.records[:len(m.records)] != m.records:
                bad.append("%s (%s): existing messages changed" % (m.name, variant))
        for cat, lang, rid, text in text_records(stripped, release):
            if new.text(cat, lang, rid) != text:
                bad.append("%d_%d id %d (%s) reads back differently" % (cat, lang, rid, variant))
        for lang in LANGS:
            need, size, slot = new.room(DESC_CATEGORY, lang)
            lines.append("950_%d.mbb (%s): %d bytes in a slot of %d" % (lang, variant, need, slot))
            if not mbb.MesPack.fits(need, slot):
                bad.append("950_%d.mbb (%s) outgrows its slot" % (lang, variant))
        # the retail descriptions' lengths (1 line in Europe; 2 in Japanese, 1 once stripped)
        desc = descriptions(stripped)
        for sid in IDS:
            for lang in LANGS:
                if lang in release.dummy_langs:
                    continue              # "dummy", as every retail one there (text_records)
                text = desc[sid][lang]
                longest = max(len(old.text(DESC_CATEGORY, lang, DESC_BASE + n)) for n in range(1, 201))
                if lang == 0:
                    want = [False] if stripped else [False, False]
                    if [len(x) > 31 for x in text.split("\n")] != want:
                        bad.append("950_0 id %d (%s): not %d line(s) of at most 31 characters" % (
                            DESC_BASE + sid, variant, len(want)))
                elif "\n" in text or len(text) > longest:
                    bad.append("950_%d id %d (%s): %d characters, the longest retail one %d" % (
                        lang, DESC_BASE + sid, variant, len(text), longest))
                if not stripped:
                    continue
                code = mbb.LANGS[lang]
                if sponsoreras.strip(code, text)[1]:
                    bad.append("950_%d id %d: sponsor-eras' rule would strip it further" % (
                        lang, DESC_BASE + sid))
                if code in sponsoreras.ENDINGS and text == DESCRIPTIONS[sid][lang]:
                    bad.append("950_%d id %d: the operation sentence wasn't dropped" % (
                        lang, DESC_BASE + sid))
                if code == "en":
                    lines.append("950_1 id %d (%s): %s" % (DESC_BASE + sid, variant, text))
        lines.append("MES.PAC (%s): %d messages, %d bytes -> %d" % (
            variant, len(text_records(stripped, release)), len(data), len(out)))
    # The discount categories' own lines, which name what each discounts. The Japanese
    # 950_1 holds them untranslated, so there they are listed from 950_0 unchecked (the
    # categories themselves are the records' bytes, which the records test reads alike).
    for cat, words in DISCOUNT_WORDS.items():
        if release.japanese:
            text = old.text(DESC_CATEGORY, 0, DISCOUNT_TEXT + cat)
            lines.append("950_0 id %d: %s" % (DISCOUNT_TEXT + cat, " ".join(text.split())))
            continue
        text = old.text(DESC_CATEGORY, 1, DISCOUNT_TEXT + cat)
        if words not in " ".join(text.split()):
            bad.append("950_1 id %d (discount category %d) reads %r, not about %s" % (
                DISCOUNT_TEXT + cat, cat, text, words))
        lines.append("950_1 id %d: %s" % (DISCOUNT_TEXT + cat, " ".join(text.split())))
    for biz, word in BUSINESS_WORDS.items():
        text = old.text(DESC_CATEGORY, 1, BUSINESS_TEXT + biz).strip()
        if text != word:
            bad.append("950_1 id %d (business %d) reads %r, not %r" % (
                BUSINESS_TEXT + biz, biz, text, word))
        lines.append("950_1 id %d: %s" % (BUSINESS_TEXT + biz, text))
    return lines, bad


def _iso_of(dat):
    """(the ISO folder beside `dat` (DAT_JP's is ISO_JP), its executable's path, its
    Release). The Japanese release's addresses come from the PAL files in ISO/ through
    gamever."""
    import gamever
    name = os.path.basename(os.path.normpath(os.path.abspath(dat)))
    suffix = name[3:] if name.upper().startswith("DAT") else ""
    iso = os.path.join(os.path.dirname(os.path.abspath(dat)), "ISO" + suffix)
    try:
        build = gamever.build_of(iso)
        exe = gamever.exe_path(iso)
    except ValueError as e:
        raise SystemExit(str(e))
    if build == "PAL":
        return iso, exe, PAL
    return iso, exe, Release(exe, os.path.join(iso, SIMPRG))


def _logos_or_stand_ins(folder, tmp):
    if folder:
        if not logos_found(folder):
            raise SystemExit("--logos %s: the six nxd-/ndg- pictures aren't there" % folder)
        return folder, "the logos in %s" % folder
    stand_in_logos(tmp)
    return tmp, "stand-in pictures (--logos names the real ones)"


def cmd_selftest(dat, folder=None):
    import patch_disc as pd
    iso, exe_file, release = _iso_of(dat)
    with open(exe_file, "rb") as g:
        exe = g.read()
    with open(os.path.join(iso, SIMPRG), "rb") as g:
        rel = g.read()
    regions = pd.nexxus_code_regions(exe, rel, None, release)
    fees = records(rel, exe, None, release)
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        folder, what = _logos_or_stand_ins(folder, tmp)
        print("pictures: %s" % what)
        boards = (lambda: selftest_boards_jp(iso, release)) if release.japanese else \
            (lambda: selftest_boards(iso))
        for name, run in (("records", lambda: selftest_records(iso, pd, exe, regions, release)),
                          ("homeboard", lambda: selftest_homeboard(exe, pd, regions, release)),
                          ("starter", lambda: selftest_starter(exe, pd, u32(fees, REC_SIZE + 0x14),
                                                               u32(fees, 0x18), release)),
                          ("boards", boards),
                          ("packs", lambda: selftest_packs(dat, exe, folder, release)),
                          ("text", lambda: selftest_text(dat, release))):
            lines, problems = run()
            for line in lines:
                print(line)
            for p in problems[:20]:
                print("  !! %s: %s" % (name, p))
            if len(problems) > 20:
                print("  !! %s: %d more" % (name, len(problems) - 20))
            bad += problems
    print("selftest: %s" % ("all right" if not bad else "!! %d problems" % len(bad)))
    return 1 if bad else 0


def cmd_info(dat, folder=None):
    import patch_disc as pd
    iso, exe_file, release = _iso_of(dat)
    at, rel_at = release.at, release.rel_at
    with open(exe_file, "rb") as g:
        exe = g.read()
    with open(os.path.join(iso, SIMPRG), "rb") as g:
        rel = g.read()
    with open(os.path.join(iso, GAMEPRG), "rb") as g:
        game = g.read()
    problems = 0
    try:
        setup, invest, upkeep = oceania_categories(exe, release)
        print("Oceania's discount categories: set-up %d, investment %d, upkeep %d"
              % (setup, invest, upkeep))
        block = records(rel, exe, None, release)
        for k, (sid, changes) in enumerate(record_changes(rel, exe, None, release).items()):
            print("record %d %s (a copy of %d), at %#x: %s" % (
                sid, NAMES[sid], TEMPLATES[sid], RECORDS + k * REC_SIZE,
                block[k * REC_SIZE:(k + 1) * REC_SIZE].hex()))
            for off, size, old, new, why in changes:
                print("  +%#04x %d -> %d  %s" % (off, old, new, why))
    except (ValueError, struct.error) as e:
        problems += 1
        print("records  !! %s" % e)
    print("SIMPRG.REL words:")
    for pal, old, new, why in pd.nexxus_simprg_changes():
        off = rel_at(pal)
        held = u32(rel, off)
        flag = "" if held == old else "  !! holds %08x" % held
        problems += bool(flag)
        print("  %#x %08x -> %08x  %s%s" % (off, old, new, why, flag))
    print("%s words:" % os.path.basename(exe_file))
    starter = [(pal, old, new, why) for pal, old, new, why in pd.nexxus_starter_changes()]
    if release.japanese:          # the jal's target is this build's own 0x257200
        starter = [(pal, 0x0C000000 | at(pd.NEXXUS_START_COPY) >> 2, new, why)
                   for pal, old, new, why in starter]
    for pal, old, new, why in pd.nexxus_homeboard_changes(release.japanese) + starter:
        addr = at(pal)
        held = exe_word(exe, addr)
        flag = "" if held == old else "  !! holds %08x" % held
        problems += bool(flag)
        print("  %#x %08x -> %08x  %s%s" % (addr, old, new, why, flag))
    for t in sorted(TABLES):
        for addr, new in ((at(TYPE_POINTERS) + 4 * t, TABLES[t]), (at(TYPE_COUNTS) + 4 * t, NEW_LOGO_COUNT)):
            print("  %#x %08x -> %08x  logo type %d's %s" % (addr, exe_word(exe, addr), new, t,
                                                            "table" if addr < at(TYPE_COUNTS) else "count"))
    print("GAMEPRG.REL words:")
    if release.japanese:
        old_words, new_words = jp_board_words()
        board_words = [(JP_BOARD_FROM + 4 * k, o, n, "the board leaf calls the routine at %#x"
                        % JP_BOARD_CODE) for k, (o, n) in enumerate(zip(old_words, new_words)) if o != n]
    else:
        board_words = BOARD_WORDS
    for off, old, new, why in board_words:
        held = u32(game, off)
        flag = "" if held == old else "  !! holds %08x" % held
        problems += bool(flag)
        print("  %#x %08x -> %08x  %s%s" % (off, old, new, why, flag))
    print("code segment:")
    for addr, data, what in pd.nexxus_code_regions(exe, rel, None, release) + [
            (TABLES[t], bytes(NEW_LOGO_COUNT * ROW), "logo type %d's index table" % t) for t in sorted(TABLES)]:
        print("  %#x-%#x  %s" % (addr, addr + len(data), what))
    for p in PACKS + (ADT_FILE,):
        try:
            h = pac.BinPac(read_dat(dat, p))
        except (ValueError, struct.error) as e:
            problems += 1
            print("%s  !! %s" % (p, e))
            continue
        want = release.adt_count if p == ADT_FILE else release.logo_counts[PACK_TYPE[p]]
        flag = "" if h.count == want else "  !! not %d" % want
        problems += bool(flag)
        print("%s: %d entries, the switch adds %d%s" % (p, h.count, len(IDS), flag))
    for cat, lang, rid, text in text_records(False, release):
        if cat == DESC_CATEGORY or lang == 1:
            print("%d_%d id %d: %s" % (cat, lang, rid, text.replace("\n", "{lf}")))
    for cat, lang, rid, text in text_records(True, release):
        if cat == DESC_CATEGORY and lang == 1:
            print("%d_%d id %d with sponsor-eras: %s" % (cat, lang, rid, text))
    print("info: %s" % ("no problems" if not problems else "!! %d problems" % problems))
    return 1 if problems else 0


def main(argv):
    args = argv[1:]
    folder = None
    if "--logos" in args:
        i = args.index("--logos")
        folder = args[i + 1]
        del args[i:i + 2]
    if len(args) == 2 and args[0] in ("info", "selftest"):
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        return (cmd_info if args[0] == "info" else cmd_selftest)(args[1], folder)
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
