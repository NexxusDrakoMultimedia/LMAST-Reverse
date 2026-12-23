# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Sponsor eras: the data behind `patch_disc.py --mod sponsor-eras` (LMASTER
classic, full and max, the eras group), for Let's Make a Soccer Team! (PS2).
Nexxus's idea and choices, 2026-12-05 (DOC/LMASTER_MOD.md#sponsor-eras).

Each sponsor's operation rating (the Sponsor screen's "operation", record
+0x38 of SIMPRG.REL 0x23d978 + id * 0x48; DOC/SPONSOR_NEGOTIATION.md) changes
with the eras, as the clubs' managers do (cluberas.py): a third of the
sponsors each season, each sponsor every 3 seasons, era 0 keeping the retail
rating. At each new era a sponsor moves one step up the goodness scale, one
step down, or stays, from the LMASTER seed (lmseed.py).

  ratings  0 excellent, 1 good, 2 swayed by market, 3 affected by market,
           4 stable, 5 poor, 6 slump (the game's own order)
  scale    worst to best: 6 slump, 5 poor, 3 affected by market, 2 swayed by
           market, 4 stable, 1 good, 0 excellent (the order of the accept
           factor's columns; DOC/SPONSOR_NEGOTIATION.md)
  era      (season + id mod 3) div 3, the season being pwkGen_Keika (SLES
           0x244430; below 0 counts as 0), as cluberas.era_of
  step k   x = (id * A + k * B) mod 2^32, d = (x * x mod 2^32 >> 16) mod 3 - 1,
           A and B odd numbers from the seed's "sponsor-eras" stream; the
           place on the scale moves by d and stays within it. (Without the
           square, d hardly changes from one era to the next, and the
           sponsors pile up at the two ends.)
  sponsors 1 to 200 (the main and sub-sponsors). 201-205 are dummies and
           206-212 the kit suppliers: they keep their retail rating

The game reads the rating only from the copy plSponsor_GetDb (SIMPRG.REL
0x160dc0) makes of a record, so the switch's code runs at that function's
return (0x160e8c) and writes the era's rating into the copy.

Each description (MES.PAC category 950, message 1000 + id) ends with a
sentence or two on the company's operation and outlook, which an era can
make wrong. The switch drops them in every language; `info` shows that each
of the 200 sponsors loses at least one sentence in each, and `text` shows
one sponsor's descriptions before and after.

Usage:
    python sponsoreras.py info     <DAT> [SIMPRG.REL]           # the ratings by era, the descriptions; !! on a problem
    python sponsoreras.py selftest <DAT> [SIMPRG.REL]           # run the switch's machine code against rating()
    python sponsoreras.py expect   <DAT> <id> <season> [offset] # one sponsor's rating in a season (season 0 = 2006-07;
                                                                # offset: the test build's --eras-offset)
    python sponsoreras.py text     <DAT> <id>                   # one sponsor's descriptions, retail and the switch's

<DAT> is DAT/ (or DAT_JP/); SIMPRG.REL is ISO/DLL/SIMPRG.REL beside it by
default (ISO_JP for DAT_JP: the record table is found through gamever.py).
"""
import collections
import functools
import os
import re
import sys

import lmseed
import mbb
import sponsortiers

FIRST, LAST = 1, 200                 # the main and sub-sponsors
RECORDS = 212
TABLE, RECORD = sponsortiers.SPONSOR_TABLE, sponsortiers.SPONSOR_RECORD   # SIMPRG.REL 0x23d978
OP_OFFSET = 0x38                     # the rating
ERA, GROUPS = 3, 3                   # as cluberas.py
NAMES = ("excellent", "good", "swayed by market", "affected by market", "stable", "poor", "slump")
SCALE = (6, 5, 3, 2, 4, 1, 0)        # worst to best
POS = tuple(SCALE.index(op) for op in range(7))
DESC_CATEGORY, DESC_BASE = 950, 1000
MES_FILE = os.path.join("MESSAGE", "MES.PAC")
M32 = 0xFFFFFFFF


def mults():
    """(A, B) of the step hash: odd numbers from the LMASTER seed."""
    rng = lmseed.stream("sponsor-eras")
    while True:
        ab = rng.next32() | 1, rng.next32() | 1
        if good_mults(ab):
            return ab


@functools.lru_cache(maxsize=None)
def good_mults(ab):
    """Whether the multipliers spread the steps: at each of the first 8 eras between a fifth
    and a half of the sponsors go down, stay and go up. LMASTER's own pass; a draw that
    doesn't is passed over (patch_disc.py --reroll)."""
    count = LAST - FIRST + 1
    for k in range(1, 9):
        steps = [step(s, k, ab) for s in range(FIRST, LAST + 1)]
        if not all(count / 5 <= steps.count(d) <= count / 2 for d in (-1, 0, 1)):
            return False
    return True


def era_of(sponsor, season, offset=0):
    """The era of `sponsor` in `season` (0 = 2006-07; negative counts as 0), `offset` being
    the test build's --eras-offset (cluberas.era_of's rule)."""
    return ((0 if season < 0 else season) + offset + sponsor % GROUPS) // ERA


def step(sponsor, k, ab=None):
    """-1, 0 or 1: the move on the scale at the sponsor's era k (1, 2, ...)."""
    a, b = ab or mults()
    x = (sponsor * a + k * b) & M32
    return (((x * x) & M32) >> 16) % 3 - 1


def rating(retail, sponsor, season, offset=0, ab=None):
    """The rating the switch gives `sponsor` (retail rating `retail`) in `season`."""
    e = era_of(sponsor, season, offset)
    if not FIRST <= sponsor <= LAST or e == 0 or not 0 <= retail < 7:
        return retail
    ab = ab or mults()
    pos = POS[retail]
    for k in range(1, e + 1):
        pos = min(6, max(0, pos + step(sponsor, k, ab)))
    return SCALE[pos]


MAP_CLAMP, MAP_SCALE = 8, 16         # offsets in map_bytes()


def map_bytes():
    """The 24-byte table the switch's code reads: at 0 the place on the scale of each
    rating 0-6; at MAP_CLAMP + p (p from -1 to 7) the place p kept within 0-6; at MAP_SCALE
    the rating at each place, and a zero."""
    return bytes(POS) + bytes(min(6, max(0, p)) for p in range(-1, 8)) + bytes(SCALE) + b"\0"


def read_ratings(rel):
    """{id 1-212: retail rating} from SIMPRG.REL; ValueError when a record isn't its id."""
    import gamever
    base = gamever.at(rel, TABLE)
    with open(rel, "rb") as f:
        data = f.read()
    out = {}
    for i in range(1, RECORDS + 1):
        rec = data[base + i * RECORD:base + (i + 1) * RECORD]
        if rec[0] != i:
            raise ValueError("%s: record %d at %#x holds id %d" % (rel, i, base + i * RECORD, rec[0]))
        out[i] = rec[OP_OFFSET]
    return out


# --- the descriptions -----------------------------------------------------------

# The operation and outlook sentences that end the descriptions, per language,
# as the retail text has them (every distinct ending of the 200 sponsors'
# descriptions, 2026-12-05; the Japanese release's English is an earlier
# draft, whose six endings of its own close the English list, and its other
# European slots say "dummy"). Words are matched across any spacing and line
# breaks, at the end of the text only.
ENDINGS = {
    "en": """Poor performance. | Performance swayed by market. | Affected by state of market.
        | Stable performance, with no financial troubles. | Future growth expected. | No financial troubles.
        | In slump due to competition. | Affected by market. | Future growth highly likely. | Growth expected.
        | Stable performance and finances. | Future growth likely. | Growth likely.
        | In slump due to heavy competition. | In slump due to cheap competition.
        | Stable performance, no financial troubles. | Affected by the state of market. | Good performance.
        | In the slump due to competition. | Growth highly likely. | Performance affected by market conditions.
        | Suffering slump due to recession. | No longer in its prime. | Stable performance.
        | Excellent performance. | Extremely good performance. | Declining. | No longer in prime. | Past its prime.
        | Significantly affected by state of market. | Performance can be swayed by market conditions.
        | In worst ever slump due to competition. | Performance can be swayed by the market.
        | Significantly affected by market state. | Significantly affected by market.""",
    "fr": """Performances médiocres. | Croissance probable. | Performances soumises au marché. | Finances saines.
        | Performances constantes, pas de difficulté financière. | Croissance très probable. | Performance médiocre.
        | Fortement assujetti au marché. | Performances constantes, finances saines.
        | Récession due à une forte concurrence. | Pas de difficulté financière.
        | En récession à cause d'une forte concurrence. | Performance constante, pas de difficulté financière.
        | Performance soumise au marché. | Hautement assujettie aux fluctuations du marché.
        | Hautement assujettie au marché. | Fortement soumise au marché. | Assujetti aux fluctuations du marché.
        | Assujettie aux fluctuations du marché. | Récession due à la forte concurrence.
        | Fortement soumis aux fluctuations du marché. | Fortement assujettie aux fluctuations du marché.
        | Performances assujetties aux fluctuations du marché. | Hautement assujetti aux fluctuations du marché.
        | Assujettie au marché. | Soumis au marché. | Hautement assujetti au marché.
        | Forte récession due à la concurrence. | Récession due à la concurrence. | Perf. soumises au marché.
        | Récession due à la concurrence très compétitive. | Fortement assujettie au marché.
        | Performance constante, finances saines. | Performance assujettie aux fluctuations du marché.
        | Hautement soumise au marché. | Très assujetti aux fluctuations du marché. | Fortement soumis au marché.
        | Performances assujetties au marché. | Performance soumise aux fluctuations du marché.
        | En stagnation. | Bonnes performances. | Performances constantes. | Performance constante.
        | Bonne performance. | A passé son heure de gloire. | Très bonnes performances.
        | Excellentes performances. | Excellente performance. | Bons résultats.""",
    "de": """Schlechte Zahlen. | Stark marktabhängig. | Schwache Zahlen. | Weiteres Wachstum erwartet.
        | Zahlen sind stark marktabhängig. | Zahlen können marktabhängig sein. | Zukünftiges Wachstum erwartet.
        | Stabile Zahlen, ohne finanzielle Schwierigkeiten. | Marktlage kann die Zahlen beeinflussen.
        | Stabile Zahlen, keine finanziellen Probleme. | Keine finanziellen Schwierigkeiten.
        | Keine finanziellen Probleme. | Keine finanz. Schwierigkeiten. | Stabile Zahlen, keine finanz. Probleme.
        | Wird bedeutend von der Marktlage beeinflusst. | Zahlen können vom Markt beeinflusst werden.
        | Zahlen marktabhängig. | Starker Umsatzrückgang wegen starker Konkurrenz. | Wachstum sehr wahrscheinlich.
        | Wachstum höchstwahrscheinlich. | Keine Finanzprobleme. | Marktabhängig.
        | Starker Umsatzrückgang wegen harter Konkurrenz. | Markt kann Zahlen beeinflussen.
        | Durch harte Konkurrenz starker Umsatzeinbruch. | Zahlen können von der Marktlage beeinflusst werden.
        | Konkurrenzsituation führte zu schärfstem Umsatzeinbruch der Firmengeschichte.
        | Durch harte Konkurrenz bislang stärkster Umsatzeinbruch.
        | Die Konkurrenz führte zum bislang schärfsten Umsatzeinbruch.
        | Starker Umsatzeinbruch aufgrund von Billigkonkurrenz. | Markt beeinflusst Zahlen.
        | Bisher stärkster Umsatzeinbruch aufgrund Konkurrenz. | Wachstum höchstwahrsch.
        | Weiteres Wachstum höchstwahrscheinlich. | Für die Zukunft erwartetes Wachstum.
        | Stabile Zahlen ohne finanzielle Probleme. | Stabile Zahlen ohne Finanzprobleme.
        | Zahlen können von Marktlage abhängen. | Zahlen können vom Markt abhängen.
        | In Krise wegen starker Konkurrenz. | Momentane Krise wegen harter Konkurrenz.
        | Krise wegen harter Konkurrenz. | Zukünftiges Wachstum sehr wahrscheinlich.
        | Rezession wegen starker Konkurrenz. | Wachstum erwartet. | Wachstum wahrscheinlich.
        | Rezession wegen harter Konkurrenz. | Gute Zahlen. | Zenit überschritten. | Nicht optimal aufgestellt.
        | Nicht opt. aufgestellt. | Stabile Zahlen. | Exzellente Zahlen. | Extrem gute Zahlen. | Sehr gute Zahlen.
        | Hervorrag. Zahlen. | Ausgez. Zahlen.""",
    "it": """Scarsi risultati. | Può risentire dell'andamento del mercato. | Risultati costanti e stabilità finanziaria.
        | Risente fortemente dell'andamento del mercato. | Prospettive di crescita. | In grave crisi per la concorrenza.
        | Risente molto l'andamento del mercato. | Andamento costante e stabilità finanziaria. | Risultati scarsi.
        | Prospettive future di crescita. | Ottime prospettive. | Fortemente soggetto all'andamento del mercato.
        | Ottime prospettive di crescita. | Risultati costanti e stabilità. | Buon andamento, anche per il futuro.
        | Risente molto dell'andamento del mercato. | Prospettive di crescita per il futuro.
        | Buoni risultati e stabilità finanziaria. | In crescita per il futuro.
        | Può risentire delle condizioni generali del mercato. | Può risentire delle condizioni del mercato.
        | Può risentire l'andamento del mercato. | Buone prospettive per il futuro.
        | In forte crisi per la concorrenza. | Risultati negativi. | Fortemente influenzata dal mercato.
        | Buoni risultati, anche per il futuro. | Ottimi risultati e prospettive di crescita. | Buone prospettive.
        | Andamento in calo Scarsi risultati. | Risente dell'andamento del mercato.
        | Può essere soggetta all'andamento del mercato. | Andamento in calo. | Buoni risultati. | In calo.
        | Risultati eccellenti. | Eccellenti risultati. | Andamento costante. | Buon andamento.
        | Andamento negativo.""",
    "es": """Rendimiento flojo. | Se espera crecimiento futuro. | Muy afectada por el estado del mercado.
        | Rendimiento estable, sin problemas financieros. | Su rendimiento varía según las condiciones del mercado.
        | Sin problemas financieros. | En su peor momento debido a la competencia.
        | Su rendimiento varía en función del mercado. | Muy afectada por las condiciones del mercado.
        | Probable elevado crecimiento futuro. | Muy afectado por el estado del mercado.
        | Probable crecimiento futuro. | Probable elevado crecimiento en el futuro.
        | Rendimiento en función del estado del mercado. | En mal momento debido a la feroz competencia.
        | En su peor momento por la competencia barata. | Probable crecimiento en el futuro.
        | Se espera crecimiento. | Muy afectado por las condiciones del mercado.
        | Su rendimiento varía según el estado del mercado. | Su rendimiento varía según la condición del mercado.
        | Rendimiento en función del mercado. | No está a su mejor nivel. | Buen rendimiento.
        | Rendimiento estable. | Rendimiento excelente. | Muy buen rendimiento. | No está en su mejor momento.""",
    "jp": """全盛期ほどの勢いはなく、経営状況は悪化している。 | 経営状況は景気の影響を大きく受けている。
        | 経営状態は非常に安定しており、不況にも揺らぐことはない。 | 経営状況は、多少景気に左右されがちである。
        | 経営状況はなかなか良好で、今後更なる成長が期待される。 | だが、業界内に企業が乱立し、経営状況は過去最悪である。
        | 経営状況は非常に好調で、今後も成長する可能性が極めて高い。""",
}
GAP = r"(?:\s|\{lf\})+"
TAIL = re.compile(r"(?:\s|\{lf\})+$")


def _pattern(phrase):
    return re.compile(GAP.join(re.escape(w) for w in phrase.split()) + r"(?:\s|\{lf\})*$")


PATTERNS = {lang: sorted((_pattern(p) for p in text.split("|")), key=lambda r: -len(r.pattern))
            for lang, text in ENDINGS.items()}


CLOSES = (".", "。", "!", "?", ")", '"', "」")


def strip(lang, text):
    """(text without its ending operation and outlook sentences, [the sentences dropped]).
    The text keeps the spaces and line feeds it ended with, and a sentence left without its
    full stop gets one (French sponsor 115 has none before its operation)."""
    gone = []
    pats = PATTERNS.get(lang, ())
    m = TAIL.search(text)
    end = m.group(0) if m else ""
    left = text
    while True:
        for pat in pats:
            m = pat.search(left)
            if m and m.start() > 0:
                gone.append(left[m.start():].strip())
                left = left[:m.start()]
                break
        else:
            break
    if not gone:
        return text, []
    left = TAIL.sub("", left)
    if not left.endswith(CLOSES):
        left += "。" if lang == "jp" else "."
    return left + end, gone[::-1]


def strip_file(data):
    """A 950_<lang>.mbb (bytes) with the sponsors' descriptions stripped, the same size, and
    how many lost a sentence; (None, 0) when none did (another language, or done before)."""
    m = mbb.Mbb(data, "%d.mbb" % DESC_CATEGORY)
    if m.category != DESC_CATEGORY:
        raise ValueError("not a %d_<lang>.mbb" % DESC_CATEGORY)
    lang = mbb.LANGS[m.lang]
    if lang not in ENDINGS:
        return None, 0
    count = 0
    for k, (rid, raw) in enumerate(m.records):
        if not DESC_BASE + FIRST <= rid <= DESC_BASE + LAST:
            continue
        new, gone = strip(lang, mbb.decode(raw, m.lang))
        if gone:
            m.records[k] = (rid, mbb.encode(new, m.lang))
            count += 1
    return (m.build(len(data)) if count else None), count


def descriptions(dat):
    """{lang: {id: text}} of the sponsors 1-200, from DAT's MES.PAC (copy 0 of each)."""
    pack = mbb.MesPack(os.path.join(dat, MES_FILE))
    out = {}
    for n, lang in enumerate(mbb.LANGS):
        if lang not in ENDINGS:
            continue
        try:
            out[lang] = {i: pack.text(DESC_CATEGORY, n, DESC_BASE + i) for i in range(FIRST, LAST + 1)}
        except (ValueError, KeyError):
            continue
    return out


# --- commands ---------------------------------------------------------------------

def cmd_info(dat, rel=None):
    rel = sponsortiers.default_paths(dat, rel)
    bad = 0
    retail = read_ratings(rel)
    others = sorted({retail[i] for i in range(LAST + 1, RECORDS + 1)})
    print("%d sponsors (1-%d) change; records %d-%d keep their ratings (%s)" % (
        LAST - FIRST + 1, LAST, LAST + 1, RECORDS, ", ".join(NAMES[o] for o in others)))
    ab = mults()
    print("ratings by era (sponsors in each; era e is reached in season 3e - 2 to 3e):")
    print("  era  " + "  ".join("%5s" % NAMES[o].split()[0][:5] for o in SCALE[::-1]))
    for e in range(0, 13):
        season = 3 * e
        got = collections.Counter(rating(retail[i], i, season - i % GROUPS if e else 0, ab=ab)
                                  for i in range(FIRST, LAST + 1))
        print("  %3d  " % e + "  ".join("%5d" % got[o] for o in SCALE[::-1]))
    # Each era moves a sponsor at most one step.
    for i in range(FIRST, LAST + 1):
        for s in range(0, 60):
            a, b = rating(retail[i], i, s, ab=ab), rating(retail[i], i, s + 1, ab=ab)
            if abs(POS[a] - POS[b]) > 1:
                print("  !! sponsor %d moves %s to %s in season %d" % (i, NAMES[a], NAMES[b], s + 1))
                bad += 1
                break
    texts = descriptions(dat)
    for lang, rows in texts.items():
        if set(rows.values()) == {"dummy"}:
            print("descriptions %s: all \"dummy\", left as they are" % lang)
            continue
        counts = collections.Counter()
        missing = []
        for i, text in rows.items():
            left, gone = strip(lang, text)
            counts[len(gone)] += 1
            if not gone:
                missing.append(i)
            elif not left.strip():
                missing.append(i)
        line = "descriptions %s: %s" % (lang, ", ".join(
            "%d lose %d sentence%s" % (n, k, "" if k == 1 else "s") for k, n in sorted(counts.items())))
        if missing:
            line += "  !! no ending dropped, or nothing left: %s" % ", ".join(map(str, missing))
            bad += 1
        print(line)
    return 1 if bad else 0


def cmd_text(dat, sponsor):
    sponsor = int(sponsor, 0)
    for lang, rows in descriptions(dat).items():
        if sponsor not in rows:
            continue
        left, gone = strip(lang, rows[sponsor])
        print("== %s" % lang)
        print("  retail:  %s" % rows[sponsor].replace("\n", " / "))
        print("  switch:  %s" % left.replace("\n", " / "))
        print("  dropped: %s" % " | ".join(gone))
    return 0


def cmd_expect(dat, sponsor, season, offset="0", rel=None):
    rel = sponsortiers.default_paths(dat, rel)
    sponsor, season, offset = int(sponsor, 0), int(season, 0), int(offset, 0)
    retail = read_ratings(rel)
    if sponsor not in retail:
        print("sponsor %d: no record (1-%d)" % (sponsor, RECORDS))
        return 1
    e = era_of(sponsor, season, offset)
    print("sponsor %d, season %d: group %d, era %d" % (sponsor, season, sponsor % GROUPS, e))
    print("  retail  %s (%d)" % (NAMES[retail[sponsor]], retail[sponsor]))
    if not FIRST <= sponsor <= LAST:
        print("  the switch: not a main or sub-sponsor, the retail rating")
        return 0
    ab = mults()
    pos = POS[retail[sponsor]]
    for k in range(1, e + 1):
        d = step(sponsor, k, ab)
        pos = min(6, max(0, pos + d))
        print("  era %2d: %+d  %s" % (k, d, NAMES[SCALE[pos]]))
    print("  the switch: %s (%d)" % (NAMES[rating(retail[sponsor], sponsor, season, offset, ab)],
                                     rating(retail[sponsor], sponsor, season, offset, ab)))
    return 0


def cmd_selftest(dat, rel=None):
    """Run the switch's code (patch_disc.sponsor_era_words) on cluberas.emulate against
    rating(), for each record id 0-255, test offsets 0, 1, 2 and 9, and seasons -1 to 99."""
    import cluberas
    import patch_disc as pd
    rel = sponsortiers.default_paths(dat, rel)
    retail = read_ratings(rel)
    ab = mults()
    mem0 = {pd.SPONSOR_ERA_MAP + k: b for k, b in enumerate(map_bytes())}
    buf = 0x1F00100 + 3                          # an unaligned copy, as the game allows
    runs = bad = 0
    for offset in (0, 1, 2, 9):
        code = pd.sponsor_era_words(offset)
        for sponsor in range(0, 256):
            ops = [retail.get(sponsor, sponsor % 7)]
            if sponsor in (1, 2, 3, 100, 200):
                ops = list(range(7)) + [7, 255]  # every rating, and two the game never holds
            for op in ops:
                for season in (-1, 0, 1, 2, 3, 4, 5, 8, 13, 21, 34, 55, 99):
                    mem = dict(mem0)
                    mem[buf] = sponsor
                    mem[buf + OP_OFFSET] = op

                    def keika(reg, season=season):
                        reg[pd.V0] = season & M32
                    kind, target, reg = cluberas.emulate(
                        code, pd.SPONSOR_ERA_CAVE,
                        {pd.A2: buf + 0x40, pd.SP: 0x1F00000, pd.RA: 0x160E94, pd.V0: 0},
                        mem, {pd.KEIKA: keika}, limit=2000)
                    runs += 1
                    want = rating(op, sponsor, season, offset, ab)
                    got = mem[buf + OP_OFFSET]
                    if (kind, target) != ("jr", 0x160E94) or reg[pd.V0] != 0 or got != want \
                            or reg[pd.SP] != 0x1F00000 or mem[buf] != sponsor:
                        bad += 1
                        if bad <= 5:
                            print("offset %d sponsor %d rating %d season %d: the code gives %d "
                                  "(%s %#x, v0 %d), rating() %d" % (offset, sponsor, op, season, got,
                                                                   kind, target, reg[pd.V0], want))
    print("selftest: %d runs%s" % (runs, "  !! %d wrong" % bad if bad else ""))
    return 1 if bad else 0


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")          # the descriptions' accents and kana
    cmds ={"info": (cmd_info, 1, 2), "selftest": (cmd_selftest, 1, 2), "expect": (cmd_expect, 3, 4),
            "text": (cmd_text, 2, 2)}
    if len(argv) < 3 or argv[1] not in cmds or not cmds[argv[1]][1] <= len(argv) - 2 <= cmds[argv[1]][2]:
        print(__doc__)
        return 1
    return cmds[argv[1]][0](*argv[2:])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
