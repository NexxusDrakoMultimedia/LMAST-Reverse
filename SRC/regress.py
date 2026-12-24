# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Regression check: run every tool's layout check over the data and compare
the output with a saved baseline.

Every `info` marks a problem with '!!' on the line it concerns, but a clean
'!!'-free run isn't the goal: the disc has known quirks (the stale
PLAYERMOTION.HED, TBB tables with trailing bytes, an empty CSP) that are
marked and expected. So this records each check's full output once (`bless`)
and afterwards fails on any difference, which catches new '!!' lines as well
as changed counts and parse results that shift after a code change.

Nothing passes on its own. A '!!' line that disappears fails the run just
like a new one: it may be a fix, or a check that stopped running, and only
a person can tell which. `run` lists '!!' lines that appeared or disappeared
before the diff, and `bless` prints each check's '!!' count (old -> new when
it changed), so the review starts from the problems.

A check also fails if it exits non-zero, writes to stderr, or its input is
missing. `bless` skips a check that fails this way, so a crash never becomes
a baseline.

With the Japanese release extracted to ISO_JP/ and DAT_JP/ (extract_disc.py
does that), every check that reads the disc also runs over it as jp_<name>,
except the few listed in JP_SKIP.

Baselines are written to .regress/ (git-ignored: they list file names and
counts from your copy of the disc). Paths are normalised to '/' so a baseline
made on Windows matches on other systems.

Usage:
    python SRC/regress.py list                      # the checks and their commands
    python SRC/regress.py run   [name ...] [--full] # compare with the baseline
    python SRC/regress.py bless [name ...]          # save the current output as the baseline

Names select checks by prefix, e.g. `run snr2` runs every overlay check and
`run jp_` every Japanese one. --full prints the whole diff instead of the
first 40 lines per check. `list` marks a check that has no baseline yet
with '*'. Exit status: 0 when every check passed, 1 when one failed (`run`)
or was skipped (`bless`) or when a name matches no check, 2 when no
command or an unknown command is given.
"""
import difflib
import glob
import os
import subprocess
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASELINE_DIR = os.path.join(ROOT, ".regress")
DIFF_LINES = 40


def checks():
    """(name, [tool, args...], [required inputs]) for every check. Each
    command runs from the repo root; a check whose inputs are missing fails."""
    out = [
        ("pac", ["pac.py", "info", "DAT"], ["DAT"]),
        ("pac_roundtrip", ["pac.py", "roundtrip", "DAT"], ["DAT"]),
        # PRS: two archives' PRSH entries compressed again and expanded.
        ("pac_prscheck", ["pac.py", "prscheck", "DAT/STADIUM/ADT_AW01A_N2.PAC",
                          "DAT/PLAYER/EDIT_UNIFORM_CLUT_PRESS.PAC"], ["DAT"]),
        ("tbb", ["tbb.py", "info", "DAT"], ["DAT"]),
        ("tbb_roundtrip", ["tbb.py", "roundtrip", "DAT"], ["DAT"]),
        ("initteam", ["initteam.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        # Every squad slot and club record through the encoders set/setteam use.
        ("initteam_roundtrip", ["initteam.py", "roundtrip", "DAT/PARAM"], ["DAT/PARAM"]),
        ("pbdata", ["pbdata.py", "info", "DAT/PARAM/PBDATA_EU.PAC", "DAT/PARAM/PBDATA_JP.PAC"],
         ["DAT/PARAM/PBDATA_EU.PAC", "DAT/PARAM/PBDATA_JP.PAC"]),
        # Re-encode all 31,950 records and rebuild the pack byte for byte,
        # and rebuild the ranking (entries 2, 3 and the SLES group table).
        ("pbdata_roundtrip", ["pbdata.py", "roundtrip", "DAT/PARAM/PBDATA_EU.PAC",
                              "DAT/PARAM/PBDATA_JP.PAC", "--sles", "ISO/SLES_541.51"],
         ["DAT/PARAM/PBDATA_EU.PAC", "DAT/PARAM/PBDATA_JP.PAC", "ISO/SLES_541.51"]),
        # Every field of the first and last record of each kind.
        ("pbdata_show", ["pbdata.py", "show", "DAT/PARAM/PBDATA_EU.PAC",
                         "0", "p:27949", "m:0", "m:2999", "s:0", "s:999"],
         ["DAT/PARAM/PBDATA_EU.PAC", "DAT/MESSAGE/MES.PAC"]),
        # Club names from MES.PAC category 3 against the division lists.
        ("initteam_teams", ["initteam.py", "teams", "DAT/PARAM"],
         ["DAT/PARAM", "DAT/MESSAGE/MES.PAC"]),
        ("initteam_leagues", ["initteam.py", "leagues", "DAT/PARAM"],
         ["DAT/PARAM", "DAT/MESSAGE/MES.PAC"]),
        ("teaminit", ["teaminit.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        ("teaminit_roundtrip", ["teaminit.py", "roundtrip", "DAT/PARAM/TEAM_INIT_DATA.TBB"],
         ["DAT/PARAM/TEAM_INIT_DATA.TBB"]),
        ("regulation", ["regulation.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        ("regulation_roundtrip", ["regulation.py", "roundtrip", "DAT/PARAM/REGULATION.TBB"],
         ["DAT/PARAM/REGULATION.TBB"]),
        # Every row's fields and places by name.
        ("regulation_show", ["regulation.py", "show", "DAT/PARAM/REGULATION.TBB"],
         ["DAT/PARAM/REGULATION.TBB"]),
        ("clubresult", ["clubresult.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        ("training", ["training.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        ("camp", ["camp.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        ("formset", ["formset.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        ("formset_show", ["formset.py", "show", "DAT/PARAM/TACTICS_FORMATION_SET.TBB"],
         ["DAT/PARAM/TACTICS_FORMATION_SET.TBB"]),
        ("formset_roundtrip", ["formset.py", "roundtrip", "DAT/PARAM/TACTICS_FORMATION_SET.TBB"],
         ["DAT/PARAM/TACTICS_FORMATION_SET.TBB"]),
        ("tour", ["tour.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        ("tour_roundtrip", ["tour.py", "roundtrip", "DAT/PARAM/TOUR_LIST.TBB"],
         ["DAT/PARAM/TOUR_LIST.TBB"]),
        ("clubevent", ["clubevent.py", "info", "ISO"], ["ISO"]),
        # Every event with its cost, chance, results and when it is offered.
        ("clubevent_show", ["clubevent.py", "show", "ISO", "DAT/MESSAGE/MES.PAC"],
         ["ISO", "DAT/MESSAGE/MES.PAC"]),
        ("clubevent_roundtrip", ["clubevent.py", "roundtrip", "ISO"], ["ISO"]),
        ("natcal", ["natcal.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        # Every flagged turn of the four years.
        ("natcal_show", ["natcal.py", "show", "DAT/PARAM/SCHEDULE_LIST.TBB"],
         ["DAT/PARAM/SCHEDULE_LIST.TBB"]),
        ("natcal_roundtrip", ["natcal.py", "roundtrip", "DAT/PARAM/SCHEDULE_LIST.TBB"],
         ["DAT/PARAM/SCHEDULE_LIST.TBB"]),
        # The runtime memory map's four docs: every row parsed, and the
        # code notes written from them (no disc data; the checks against a
        # running game need PCSX2 or a save state's memory dump).
        ("ramcheck", ["ramcheck.py", "info"], []),
        ("ramcheck_notes", ["ramcheck.py", "notes"], []),
        ("clubrank", ["clubrank.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        # Every table's rows, with the ranks each position gets.
        ("clubrank_show", ["clubrank.py", "show", "DAT/PARAM/CLUB_RANK_SYSTEM.TBB",
                           "DAT/MESSAGE/MES.PAC"], ["DAT/PARAM/CLUB_RANK_SYSTEM.TBB"]),
        ("clubrank_roundtrip", ["clubrank.py", "roundtrip", "DAT/PARAM/CLUB_RANK_SYSTEM.TBB"],
         ["DAT/PARAM/CLUB_RANK_SYSTEM.TBB"]),
        ("camp_roundtrip", ["camp.py", "roundtrip", "DAT/PARAM/CAMP_LIST.TBB"],
         ["DAT/PARAM/CAMP_LIST.TBB"]),
        # Every camp with its type, clubs and description.
        ("camp_show", ["camp.py", "show", "DAT/PARAM"], ["DAT/PARAM"]),
        ("training_roundtrip", ["training.py", "roundtrip", "DAT/PARAM/TRAINING_LIST.TBB"],
         ["DAT/PARAM/TRAINING_LIST.TBB"]),
        # Every table's rows with their practices and abilities named.
        ("training_show", ["training.py", "show", "DAT/PARAM/TRAINING_LIST.TBB"],
         ["DAT/PARAM/TRAINING_LIST.TBB"]),
        ("clubresult_roundtrip", ["clubresult.py", "roundtrip", "DAT/PARAM/CLUBRESULT.TBB"],
         ["DAT/PARAM/CLUBRESULT.TBB"]),
        # Every row, with the names a cup's places get.
        ("clubresult_show", ["clubresult.py", "show", "DAT/PARAM/CLUBRESULT.TBB"],
         ["DAT/PARAM/CLUBRESULT.TBB"]),
        # The new club's squads and staff, named from the player database.
        ("plrsim", ["plrsim.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        # The free-agent list, branch costs and streams through the encoders
        # setfree, setbranch and setgroup use.
        ("plrsim_roundtrip", ["plrsim.py", "roundtrip", "DAT/PARAM"], ["DAT/PARAM"]),
        ("plrcommon", ["plrcommon.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        # The facility records through the encoder `set` uses, one field at a time.
        ("plrcommon_roundtrip", ["plrcommon.py", "roundtrip", "DAT/PARAM"], ["DAT/PARAM"]),
        ("bpb", ["bpb.py", "info", "DAT/GAME"], ["DAT/GAME"]),
        ("gamedata", ["gamedata.py", "info", "DAT/GAME"], ["DAT/GAME"]),
        # Combinations and free agents by name, cities and weather.
        ("plrsim_show_combi", ["plrsim.py", "show", "DAT/PARAM", "13"],
         ["DAT/PARAM/PLRESOURCESIM.PAC", "DAT/PARAM/PBDATA_EU.PAC"]),
        ("plrsim_show_free", ["plrsim.py", "show", "DAT/PARAM", "15"],
         ["DAT/PARAM/PLRESOURCESIM.PAC", "DAT/PARAM/PBDATA_EU.PAC"]),
        ("plrsim_show_cities", ["plrsim.py", "show", "DAT/PARAM", "0"],
         ["DAT/PARAM/PLRESOURCESIM.PAC"]),
        ("teaminit_show", ["teaminit.py", "show", "DAT/PARAM/TEAM_INIT_DATA.TBB"],
         ["DAT/PARAM/TEAM_INIT_DATA.TBB", "DAT/PARAM/PBDATA_EU.PAC"]),
        # The money limits (salaries, transfer and loan fees) from their initializer.
        ("teaminit_limits", ["teaminit.py", "limits", "ISO"], ["ISO/SLES_541.51"]),
        ("packdata", ["packdata.py", "info", "DAT"], ["DAT"]),
        # The writer: every texture of every KC@P pack back from its own picture, only texture
        # bytes differing (the big face pack sampled).
        ("packdata_roundtrip", ["packdata.py", "roundtrip", "DAT/PLAYER", "DAT/GAME"], ["DAT/PLAYER", "DAT/GAME"]),
        # The cut-in pack's CIB0 and BMT1 blocks (spline layout, magic).
        ("packdata_cutin", ["packdata.py", "cutin", "DAT/GAME/CUTINPACK_HEADER.BIN"],
         ["DAT/GAME/CUTINPACK_HEADER.BIN", "DAT/GAME/CUTINPACK.BIN"]),
        # The 215 event-character heads by name.
        ("packdata_names", ["packdata.py", "names", "DAT/PLAYER/FC_EURO_FACEPACK_01.HED"],
         ["DAT/PLAYER/FC_EURO_FACEPACK_01.HED"]),
        ("uniform", ["uniform.py", "info", "DAT/PLAYER", "ISO/SLES_541.51"],
         ["DAT/PLAYER", "ISO/SLES_541.51"]),
        ("uniform_licensed", ["uniform.py", "licensed", "DAT/PLAYER", "ISO/SLES_541.51"],
         ["DAT/PLAYER", "ISO/SLES_541.51", "DAT/MESSAGE/MES.PAC"]),
        ("uniform_roundtrip", ["uniform.py", "roundtrip", "DAT/PLAYER/UNIFORM_LIST.TBB"],
         ["DAT/PLAYER/UNIFORM_LIST.TBB"]),
        ("uniform_gk", ["uniform.py", "gk", "DAT/PLAYER"], ["DAT/PLAYER/UNIFORM_GK.TBB"]),
        ("schedule", ["schedule.py", "info", "DAT/PARAM"], ["DAT/PARAM"]),
        # Every schedule entry re-encoded, each pack rebuilt with its .HED.
        ("schedule_roundtrip", ["schedule.py", "roundtrip", "DAT/PARAM"], ["DAT/PARAM"]),
        # Generated leagues of 2-32 clubs, checked and compared with the disc's.
        ("schedule_league", ["schedule.py", "league", "DAT/PARAM"], ["DAT/PARAM"]),
        # The disc's knockouts rebuilt by the bracket builder, and every size checked.
        ("schedule_knockout", ["schedule.py", "knockout", "DAT/PARAM"], ["DAT/PARAM"]),
        # Each domestic league's game days and its room for more.
        ("schedule_turns", ["schedule.py", "turns", "DAT/PARAM"], ["DAT/PARAM"]),
        # Each nation's divisions, the first season played out from its records.
        ("leaguesize", ["leaguesize.py", "nations", "DAT/PARAM"], ["DAT/PARAM"]),
        ("stadium", ["stadium.py", "info", "DAT/STADIUM", "DAT/PARAM"],
         ["DAT/STADIUM", "DAT/PARAM"]),
        ("stadium_roundtrip", ["stadium.py", "roundtrip", "DAT/STADIUM"], ["DAT/STADIUM"]),
        ("stadium_boards", ["stadium.py", "boards", "DAT"], ["DAT/STADIUM", "ISO/DLL/SIMPRG.REL"]),
        # SEQ/*.SQB and the PSC*.PAC scripts; the main script's listing
        # catches renamed commands and changed label handling.
        ("sqb", ["sqb.py", "info", "DAT/SEQ", "DAT/PARAM"], ["DAT/SEQ", "DAT/PARAM"]),
        # The 540 combination scripts in GAME/COMBINATION2.CSB (PRS blocks).
        ("sqb_combi", ["sqb.py", "info", "DAT/GAME/COMBINATION2.CSB"],
         ["DAT/GAME/COMBINATION2.CSB"]),
        ("sqb_dis", ["sqb.py", "dis", "DAT/SEQ/ROOTMAINSEQ.SQB"], ["DAT/SEQ"]),
        # Two PwkScripts the game runs (detail-screen comments): the scout
        # script's ability names, the manager script's data tables.
        ("sqb_pwk_dis", ["sqb.py", "dis",
                         "DAT/PARAM/PSCCOMMON.PAC#PscCommon_scout_syousai_nouryokuMS.sqb"],
         ["DAT/PARAM/PSCCOMMON.PAC"]),
        ("sqb_tables", ["sqb.py", "tables",
                        "DAT/PARAM/PSCCOMMON.PAC#PscCommon_manager_syousai_nouryokuMS.sqb"],
         ["DAT/PARAM/PSCCOMMON.PAC"]),
        ("sqb_roundtrip", ["sqb.py", "roundtrip", "DAT/SEQ", "DAT/PARAM"], ["DAT/SEQ", "DAT/PARAM"]),
        ("svr", ["svr.py", "info", "DAT"], ["DAT"]),
        ("svr_roundtrip", ["svr.py", "roundtrip", "DAT"], ["DAT"]),
        # The PCSX2 name of every texture; the digest changes if any hash does.
        ("texmap_index", ["texmap.py", "index", "DAT"], ["DAT"]),
        ("csp", ["csp.py", "info", "DAT"], ["DAT"]),
        ("csp_roundtrip", ["csp.py", "roundtrip", "DAT/CSE"], ["DAT/CSE"]),
        ("zbf", ["zbf.py", "info", "DAT"], ["DAT"]),
        ("ninja", ["ninja.py", "info", "DAT"], ["DAT"]),
        # BG/HUMANID.BIN and its PRELOAD copies; the dump names each
        # object's kind and index from the executable's table.
        ("humanid", ["humanid.py", "info", "DAT"], ["DAT"]),
        ("humanid_dump", ["humanid.py", "dump", "DAT/BG/HUMANID.BIN", "ISO"],
         ["DAT/BG/HUMANID.BIN", "ISO/SLES_541.51"]),
        ("mbb", ["mbb.py", "info", "DAT/MESSAGE/MES.PAC"], ["DAT/MESSAGE/MES.PAC"]),
        ("mbb_roundtrip", ["mbb.py", "roundtrip", "DAT/MESSAGE/MES.PAC"], ["DAT/MESSAGE/MES.PAC"]),
        # The global variable table and the wildcard ids, read from the code.
        ("mbb_vars", ["mbb.py", "vars", "DAT/MESSAGE/MES.PAC"],
         ["DAT/MESSAGE/MES.PAC", "ISO/SLES_541.51", "ISO/DLL/SIMPRG.REL"]),
        ("sounddat", ["sounddat.py", "info", "DAT/GAME/SOUNDDAT.PAC"], ["DAT/GAME/SOUNDDAT.PAC"]),
        ("afs", ["afs.py", "info", "ISO/AUDIO"], ["ISO/AUDIO"]),
        ("sounddat_songs", ["sounddat.py", "songs", "DAT/SOUND", "DAT/GAME/SOUNDDAT.PAC"],
         ["DAT/SOUND", "DAT/GAME/SOUNDDAT.PAC"]),
        ("sounddat_tones", ["sounddat.py", "tones", "DAT/SOUND", "DAT/GAME/SOUNDDAT.PAC"],
         ["DAT/SOUND", "DAT/GAME/SOUNDDAT.PAC"]),
        ("eventdata_turn", ["eventdata_turn.py", "DAT/EVENT/EVENTDATA_TURN.TBB"],
         ["DAT/EVENT/EVENTDATA_TURN.TBB"]),
        # Decrypts DATA.CVM's table of contents to find where files live.
        ("patch_disc_locate", ["patch_disc.py", "locate", "ISO/DATA.CVM", "PARAM/PBDATA_EU.PAC",
                               "PARAM/OTEAMMEMBER.TBB", "MESSAGE/MES.PAC"], ["ISO/DATA.CVM"]),
        ("patch_disc_copies", ["patch_disc.py", "copies", "DAT", "PARAM/REGULATION.TBB",
                               "PARAM/SCHEDULE_SYSTEM.PAC", "PARAM/PBDATA_EU.PAC",
                               "BG/HUMAN_1000_PALETTE.MRG#header"], ["DAT"]),
        # The switch levels: editions, groups and switches.
        ("patch_disc_switches", ["patch_disc.py", "switches"], []),
        # Every PRELOAD entry against its source, and the load lists that
        # decide which copy the game reads.
        ("preload", ["preload.py", "info", "DAT"], ["DAT"]),
        ("system", ["system.py", "info", "DAT/0SYSTEM"], ["DAT/0SYSTEM"]),
        # The glyph tables in the executable against the font pictures, and
        # every text byte of the six European languages against font 0.
        ("font", ["font.py", "info", "ISO/SLES_541.51", "DAT/0SYSTEM"],
         ["ISO/SLES_541.51", "DAT/0SYSTEM"]),
        ("font_coverage", ["font.py", "coverage", "ISO/SLES_541.51", "DAT/MESSAGE/MES.PAC"],
         ["ISO/SLES_541.51", "DAT/MESSAGE/MES.PAC"]),
        # The modern font (fontmod.py): drawn from Roboto Condensed, then
        # read back. The face is not in the repo, so these checks are left out
        # when no copy is installed.
        *[check
          for face in [next((p for p in (
              os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", "RobotoCondensed[wght].ttf"),
              os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts",
                           "RobotoCondensed[wght].ttf"),
              "/usr/share/fonts/truetype/roboto/RobotoCondensed[wght].ttf") if os.path.isfile(p)),
              None)] if face
          for cjk in [next((p for p in (
              os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", "NotoSansJP[wght].ttf"),
              os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts",
                           "NotoSansJP[wght].ttf"),
              "/usr/share/fonts/opentype/noto/NotoSansJP[wght].ttf") if os.path.isfile(p)), None)]
          for check in (("fontmod", ["fontmod.py", "info", "ISO/SLES_541.51", "DAT/0SYSTEM", face],
                         ["ISO/SLES_541.51", "DAT/0SYSTEM", face]),
                        # The title screen's version banner (titlebanner.py).
                        ("titlebanner", ["titlebanner.py", "info", "DAT/CSE/SC_TITLEBG1.CSP", face,
                                         "--version", "0.5.0", "--edition", "Full"],
                         ["DAT/CSE/SC_TITLEBG1.CSP", face]),
                        # The Japanese release's FONT_ASCII and FONT_KANJI, with Noto Sans JP
                        # for the kana and kanji (left out without a copy installed).
                        *([("fontmod_jp", ["fontmod.py", "info", "ISO_JP/SLPM_663.16", "DAT_JP/0SYSTEM",
                                           face, "--cjk", cjk],
                            ["ISO_JP/SLPM_663.16", "DAT_JP/0SYSTEM", face, cjk])]
                          if os.path.isdir(os.path.join(ROOT, "DAT_JP")) and cjk else []),
                        # ... and on the Japanese release's one title pack (its stadium photograph).
                        *([("titlebanner_jp", ["titlebanner.py", "info", "DAT_JP/CSE/SC_TITLEBG.CSP", face,
                                               "--version", "0.5.0", "--edition", "Full"],
                            ["DAT_JP/CSE/SC_TITLEBG.CSP", face])]
                          if os.path.isdir(os.path.join(ROOT, "DAT_JP")) else []),
                        # The badges of the icon sheet (posbadges.py, modern-badges): all seven
                        # packs drawn and read back; the Japanese release's run as jp_posbadges.
                        ("posbadges", ["posbadges.py", "info", "DAT/CSE", face], ["DAT/CSE", face]))],
        ("emblem", ["emblem.py", "info", "DAT/EMBLEM"], ["DAT/EMBLEM"]),
        ("emblem_roundtrip", ["emblem.py", "roundtrip", "DAT/EMBLEM"], ["DAT/EMBLEM"]),
        ("callnames", ["callnames.py", "info", "DAT"], ["DAT/PARAM/PBDATA_EU.PAC", "DAT/GAME"]),
        ("callnames_list", ["callnames.py", "list", "DAT"], ["DAT/PARAM/PBDATA_EU.PAC", "DAT/GAME"]),
        # The real names against the disc's name lists (PAL text only).
        ("realnames", ["realnames.py", "info", "DAT/MESSAGE/MES.PAC"], ["DAT/MESSAGE/MES.PAC"]),
        ("news", ["news.py", "info", "DAT/NEWS"], ["DAT/NEWS"]),
        ("acrobata", ["acrobata.py", "info", "DAT/ACROBATA"], ["DAT/ACROBATA"]),
        # The writer: all 2,137 textures back from their own pictures, only texture bytes differing.
        ("acrobata_roundtrip", ["acrobata.py", "roundtrip", "DAT/ACROBATA"], ["DAT/ACROBATA"]),
        # The executable's copy of the pack index and its scene-id table.
        ("acrobata_scenes", ["acrobata.py", "scenes", "DAT/ACROBATA", "ISO"],
         ["DAT/ACROBATA", "ISO/SLES_541.51", "ISO/DLL/SIMPRG.REL"]),
        # The developers' CVS checkout files, against what is on the disc.
        ("cvs", ["cvs.py", "info", "DAT"], ["DAT"]),
        ("tmb", ["tmb.py", "info", "DAT"], ["DAT"]),
        ("lbi", ["lbi.py", "info", "DAT"], ["DAT"]),
        # Club eras (--mod club-eras): the plan, one manager per club over 100 seasons, and
        # the machine code run against the plan.
        # The LMASTER seed: the generator's known answers and what club-kits' sponsors part relies on.
        ("lmseed", ["lmseed.py", "selftest"], []),
        # The build manifest: make, show, diff and rebuild round trip.
        ("manifest", ["manifest.py", "selftest"], []),
        # The randomizer: fixed seeds give each part's frozen result, and nothing is lost or
        # used twice. Squads and abilities decode every player, so they run on their own.
        ("randomize_squads", ["randomize.py", "info", "DAT", "S"], ["DAT/PARAM"]),
        ("randomize_abilities", ["randomize.py", "info", "DAT", "A"], ["DAT/PARAM"]),
        ("randomize_rest", ["randomize.py", "info", "DAT", "LFPKME"], ["DAT", "ISO/DLL"]),
        ("cluberas_info", ["cluberas.py", "info", "DAT"], ["DAT"]),
        ("cluberas_check", ["cluberas.py", "check", "DAT"], ["DAT"]),
        ("cluberas_selftest", ["cluberas.py", "selftest", "DAT"], ["DAT"]),
        # Kit eras (--mod club-kits, its kit eras): the plan from the kit suppliers' designs, and the machine
        # code and its chain from the sponsors' code run against it (the Japanese run reads the
        # supplier tables through gamever.py).
        ("kiteras_info", ["kiteras.py", "info", "DAT"], ["DAT", "ISO/DLL/SIMPRG.REL"]),
        ("kiteras_check", ["kiteras.py", "check", "DAT"], ["DAT", "ISO/DLL/SIMPRG.REL"]),
        ("kiteras_selftest", ["kiteras.py", "selftest", "DAT"], ["DAT", "ISO/DLL/SIMPRG.REL"]),
        # The club-creation presets with the kit standard (--mod club-kits; the Japanese file's records
        # lie 0x100 lower).
        ("clubpresets_info", ["clubpresets.py", "info", "ISO/DLL/CEDITPRG.REL"], ["ISO/DLL/CEDITPRG.REL"]),
        ("clubpresets_patches", ["clubpresets.py", "patches", "ISO/DLL/CEDITPRG.REL", "DAT"], ["ISO/DLL/CEDITPRG.REL", "DAT"]),
        ("clubpresets_check", ["clubpresets.py", "check", "ISO/DLL/CEDITPRG.REL", "DAT"], ["ISO/DLL/CEDITPRG.REL", "DAT"]),
        ("clubpresets_selftest", ["clubpresets.py", "selftest", "ISO/DLL/CEDITPRG.REL", "DAT"], ["ISO/DLL/CEDITPRG.REL", "DAT"]),
        # The main sponsors by club strength (--mod club-kits, its sponsor tiers): the plan and the routine.
        ("sponsortiers_info", ["sponsortiers.py", "info", "DAT"], ["DAT", "ISO/DLL/SIMPRG.REL"]),
        ("sponsortiers_check", ["sponsortiers.py", "check", "DAT"], ["DAT", "ISO/DLL/SIMPRG.REL"]),
        ("sponsortiers_selftest", ["sponsortiers.py", "selftest", "DAT"], ["DAT", "ISO/DLL/SIMPRG.REL"]),
        ("sponsoreras_info", ["sponsoreras.py", "info", "DAT"], ["DAT", "ISO/DLL/SIMPRG.REL"]),
        ("sponsoreras_selftest", ["sponsoreras.py", "selftest", "DAT"], ["DAT", "ISO/DLL/SIMPRG.REL"]),
        ("sponsoroffers_info", ["sponsoroffers.py", "info", "ISO"], ["ISO/DLL/SIMPRG.REL"]),
        ("sponsoroffers_selftest", ["sponsoroffers.py", "selftest"], []),
        ("legendmatch_info", ["legendmatch.py", "info", "ISO"], ["ISO/DLL/YRSTPRG.REL"]),
        ("legendmatch_selftest", ["legendmatch.py", "selftest"], []),
        ("reallevels_info", ["reallevels.py", "info", "DAT/PARAM/PBDATA_EU.PAC"],
         ["DAT/PARAM/PBDATA_EU.PAC"]),
        ("worldstanding_info", ["worldstanding.py", "info", "ISO"], ["ISO/DLL/SIMPRG.REL"]),
        ("worldstanding_selftest", ["worldstanding.py", "selftest"], []),
        ("worldstanding_positions", ["worldstanding.py", "positions"], []),
        # modern-badges' detail-page routine on the EE interpreter, and the badge each
        # player of the database gets (jp_posbadges_selftest: the Japanese build's).
        ("posbadges_selftest", ["posbadges.py", "selftest", "ISO/SLES_541.51"],
         ["ISO/SLES_541.51", "DAT/PARAM/PBDATA_EU.PAC", "DAT/PARAM/PBDATA_JP.PAC"]),
        # Without --logos the selftest draws stand-in logos, so its output is the same on
        # every machine (LMASTER-Mod's logos are not in this repository). The Japanese
        # ones (jp_nexxussponsors_*) run on DAT_JP and ISO_JP, finding addresses through
        # the PAL files.
        ("nexxussponsors_info", ["nexxussponsors.py", "info", "DAT"], ["DAT", "ISO/DLL/SIMPRG.REL"]),
        ("nexxussponsors_selftest", ["nexxussponsors.py", "selftest", "DAT"],
         ["DAT", "ISO/DLL/SIMPRG.REL"]),
        # The credits roll (--mod credits) from the repository's CONTRIBUTORS.md and
        # SPONSORS.md: a new contributor or supporter changes it, as it changes the disc.
        ("credits_info", ["credits.py", "info", "DAT"],
         ["DAT/MESSAGE/MES.PAC", "CONTRIBUTORS.md", "SPONSORS.md"]),
        ("intro_info", ["intro.py", "info", "DAT"], ["DAT/ACROBATA/ACROBATAPACKFILE.PAC"]),
        # The PCSX2 state checker's own test (a synthetic memory image; no state file needed).
        ("p2state_selftest", ["p2state.py", "selftest"], ["DAT", "ISO/DLL/SIMPRG.REL"]),
        # The combination watcher's reads and watch logic, on a synthetic memory image.
        ("combiwatch_selftest", ["combiwatch.py", "selftest"], []),
        # Tools started from the editor and the randomizer, as from the repository and as from a
        # standalone program.
        ("toolrun_selftest", ["toolrun.py", "selftest"], []),
        # The keeper kits of the kit standard (--mod club-kits).
        ("uniform_keepers", ["uniform.py", "keepers", "DAT/PLAYER"], ["DAT/PLAYER"]),
        # The executable's sound-bank and music tables, against SOUND/*.DAT.
        ("sounddat_music", ["sounddat.py", "music", "ISO/SLES_541.51", "DAT/SOUND"],
         ["ISO/SLES_541.51", "DAT/SOUND"]),
        ("preload_lists", ["preload.py", "lists", "ISO"], ["ISO/SLES_541.51", "ISO/DLL"]),
        # Save layout from the game code: block sizes and the layout CRC
        # (saves themselves aren't game data we can ship or assume).
        ("save_blocks", ["save.py", "blocks"], ["ISO/SLES_541.51", "ISO/DLL/SAVEPRG.REL"]),
        # The recorded field list, checked against the interpreter on random data.
        ("save_fields", ["save.py", "fields"], ["ISO/SLES_541.51", "ISO/DLL/SAVEPRG.REL"]),
        # What `set` accepts, without a save (the save-dependent ends are "?").
        ("save_spec", ["save.py", "spec"], ["ISO/SLES_541.51", "ISO/DLL/SAVEPRG.REL"]),
        # Virtua Pro Football's edit players, without a memory card: an empty
        # file's CRC, and a player made through `set` read back.
        ("pmplayer_selftest", ["pmplayer.py", "selftest", "--iso", "ISO"],
         ["ISO/DLL/SAVEPRG.REL"]),
        # Memory card images, without a card: a blank one built in memory,
        # files and folders created, grown, shrunk and written back.
        ("ps2mc_selftest", ["ps2mc.py", "selftest"], []),
        # VCDIFF encoder/decoder round trips (shrink, grow, identical).
        ("vcdiff_roundtrip", ["vcdiff.py", "roundtrip", "DAT/PARAM/PBDATA_EU.PAC",
                              "DAT/PARAM/PBDATA_JP.PAC"], ["DAT/PARAM"]),
        ("vcdiff_roundtrip_grow", ["vcdiff.py", "roundtrip", "DAT/PARAM/CLUBRESULT.TBB",
                                   "DAT/PARAM/REGULATION.TBB"], ["DAT/PARAM"]),
        ("sles_syms", ["sles_disasm.py", "ISO/SLES_541.51", "syms", "CMsgSubCategory"],
         ["ISO/SLES_541.51"]),
        ("sles_relocs", ["sles_disasm.py", "ISO/SLES_541.51", "relocs"], ["ISO/SLES_541.51"]),
        ("sles_fields", ["sles_disasm.py", "ISO/SLES_541.51", "fields"], ["ISO/SLES_541.51"]),
        # A reader in an unnamed function, a callback loaded by a lui pair, and a
        # function the overlays call 218 times.
        ("sles_callers", ["sles_disasm.py", "ISO/SLES_541.51", "callers",
                          "pwkGen_GetDifficultyPointer__5Paramv", "VsyncInterruptFunction__8graphicsi",
                          "fcEuroPad_IsPress"], ["ISO/SLES_541.51", "ISO/DLL"]),
        # Every executable and overlay address the tools use, translated into
        # the build by gamever.py (in PAL each must come out as itself).
        ("gamever", ["gamever.py", "check", "ISO"], ["ISO/SLES_541.51", "ISO/DLL"]),
        # The docs' links, commands, disassembly claims and style (doclint.py): no `!!` is the baseline.
        ("doclint", ["doclint.py", "info"], ["ISO/SLES_541.51"]),
        ("docsite", ["docsite.py", "check"], []),
    ]
    mes = "DAT/MESSAGE/MES.PAC"
    for kind in ("EVENT", "NEWS", "MAIL"):
        p = "DAT/EVENT/EVSDATABIN_%s.BIN" % kind
        out.append(("evsdatabin_" + kind.lower(), ["evsdatabin.py", p], [p]))
        # The message references each table resolves differ (EVENT dialogue,
        # NEWS body/headline, MAIL sender/recipient/subject/body).
        out.append(("evsdatabin_text_" + kind.lower(),
                    ["evsdatabin.py", p, "--text", mes], [p, mes]))
    # Each SOUND/*.DAT is one ps2_DTPK bank; dtpk takes a single file. With
    # nothing extracted, one placeholder check stands in and fails on its
    # missing input (the same goes for the overlays below).
    banks = sorted(glob.glob(os.path.join(ROOT, "DAT", "SOUND", "*.DAT")))
    if not banks:
        out.append(("sounddat_dtpk", ["sounddat.py", "dtpk", "DAT/SOUND/*.DAT"], ["DAT/SOUND"]))
    for b in banks:
        name = os.path.splitext(os.path.basename(b))[0].lower()
        p = "DAT/SOUND/" + os.path.basename(b)
        out.append(("sounddat_dtpk_" + name, ["sounddat.py", "dtpk", p], [p]))
    rels = sorted(glob.glob(os.path.join(ROOT, "ISO", "DLL", "*.REL")))
    if not rels:
        out.append(("snr2", ["snr2.py", "info", "ISO/DLL/*.REL"], ["ISO/DLL"]))
    for r in rels:
        name = os.path.splitext(os.path.basename(r))[0].lower()
        p = "ISO/DLL/" + os.path.basename(r)
        out.append(("snr2_" + name, ["snr2.py", "info", p], [p]))
    # The match's classes from their type information, and the readers of
    # its player-parameter getter (DOC/MATCH_PARAMETERS.md#who-reads-each-parameter).
    out.append(("snr2_classes_gameprg", ["snr2.py", "classes", "ISO/DLL/GAMEPRG.REL"],
                ["ISO/DLL/GAMEPRG.REL"]))
    out.append(("snr2_callers_gameprg_param", ["snr2.py", "callers", "ISO/DLL/GAMEPRG.REL",
                                               "9bdb8", "fb"], ["ISO/DLL/GAMEPRG.REL"]))
    # The image and name table for Ghidra (DOC/SNR2_FORMAT.md#reading-an-overlay-in-ghidra);
    # the files go to the ignored .cache/, the printed counts are the baseline.
    out.append(("snr2_ghidra_gameprg", ["snr2.py", "ghidra", "ISO/DLL/GAMEPRG.REL",
                                        ".cache/ghidra"], ["ISO/DLL/GAMEPRG.REL"]))
    # The executable's names, and GAMEPRG linked at its load address beside it
    # (DOC/SNR2_FORMAT.md#the-executable-and-an-overlay-in-one-program).
    out.append(("sles_ghidra", ["sles_disasm.py", "ISO/SLES_541.51", "ghidra", ".cache/ghidra"],
                ["ISO/SLES_541.51"]))
    out.append(("snr2_ghidra_gameprg_linked", ["snr2.py", "ghidra", "ISO/DLL/GAMEPRG.REL",
                                               ".cache/ghidra", "--sles", "ISO/SLES_541.51",
                                               "--base", "c75000"],
                ["ISO/DLL/GAMEPRG.REL", "ISO/SLES_541.51"]))
    return out + jp_checks(out)


def _jp(arg):
    """A PAL path as the Japanese release's: ISO_JP/, DAT_JP/, SLPM_663.16."""
    arg = arg.replace("ISO/SLES_541.51", "ISO_JP/SLPM_663.16")
    if arg == ".cache/ghidra":                  # snr2.py ghidra's output folder
        return ".cache/ghidra_jp"
    for pal, jp in (("DAT", "DAT_JP"), ("ISO", "ISO_JP")):
        if arg == pal or arg.startswith(pal + "/"):
            return jp + arg[len(pal):]
    return arg


# The Japanese PLRESOURCESIM.PAC has no free-agent list (entry 15), and its
# GAMEPRG.REL has the parameter getter at another address. Its MES.PAC
# slots 1-6 are placeholders, which the European fonts don't draw. The
# modern font and the title banner have Japanese checks of their own
# (fontmod_jp and titlebanner_jp: other fonts and another title pack).
JP_SKIP = {"randomize_squads", "randomize_abilities", "randomize_rest",
           "plrsim_show_free", "snr2_callers_gameprg_param", "font_coverage", "fontmod", "titlebanner",
           "p2state_selftest",
           "reallevels_info", "callnames", "callnames_list"}   # PAL only: the Japanese PBDATA_EU.PAC is empty


def jp_checks(pal):
    """The same checks over the Japanese release (extract_disc.py puts it in
    ISO_JP/ and DAT_JP/), when it's there, except those in JP_SKIP. A check
    whose command names no path (patch_disc_switches, ps2mc_selftest, the
    save checks) would only repeat the PAL one, so it has no Japanese
    version."""
    if not all(os.path.isdir(os.path.join(ROOT, d)) for d in ("ISO_JP", "DAT_JP")):
        return []
    out = []
    for name, argv, inputs in pal:
        jp = [_jp(a) for a in argv]
        if jp == argv or name in JP_SKIP:
            continue
        out.append(("jp_" + name, jp, [_jp(i) for i in inputs]))
    # The Japanese disc has its own sound banks and overlays.
    for kind, pattern in (("sounddat_dtpk_", "SOUND/*.DAT"), ("snr2_", "DLL/*.REL")):
        root = "DAT_JP" if kind.startswith("sounddat") else "ISO_JP"
        have = {c[0] for c in out}
        for f in sorted(glob.glob(os.path.join(ROOT, root, *pattern.split("/")))):
            name = "jp_" + kind + os.path.splitext(os.path.basename(f))[0].lower()
            p = root + "/" + pattern.split("/")[0] + "/" + os.path.basename(f)
            if name not in have:
                tool = ["sounddat.py", "dtpk", p] if kind.startswith("sounddat") else ["snr2.py", "info", p]
                out.append((name, tool, [p]))
    return out


def select(names):
    """The checks whose names start with any of `names` (all if none given).
    Exits with an error for a name that matches no check."""
    all_checks = checks()
    if not names:
        return all_checks
    picked = [c for c in all_checks if any(c[0].startswith(n) for n in names)]
    unknown = [n for n in names if not any(c[0].startswith(n) for c in all_checks)]
    if unknown:
        raise SystemExit("unknown check(s): %s" % ", ".join(unknown))
    return picked


def normalise(text):
    """CRLF to LF and backslashes to '/', so a baseline made on Windows
    matches one made on another system."""
    return text.replace("\r\n", "\n").replace("\\", "/")


def run_check(argv, inputs):
    """Returns (output, errors). errors is a list of reasons the check itself
    failed, independent of the baseline: a missing input, a non-zero exit
    code, or anything on stderr. The tool runs from the repo root with UTF-8
    output."""
    missing = [p for p in inputs if not os.path.exists(os.path.join(ROOT, p))]
    if missing:
        return "", ["missing input: " + ", ".join(missing)]
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    cmd = [sys.executable, os.path.join(ROOT, "SRC", argv[0])] + argv[1:]
    proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True)
    out = normalise(proc.stdout.decode("utf-8", "replace"))
    err = proc.stderr.decode("utf-8", "replace").strip()
    errors = []
    if proc.returncode != 0:
        errors.append("exit code %d" % proc.returncode)
    if err:
        errors.append("stderr:\n" + "\n".join("    " + l for l in err.splitlines()[-15:]))
    return out, errors


def baseline_path(name):
    """Where a check's baseline lives: .regress/<name>.txt."""
    return os.path.join(BASELINE_DIR, name + ".txt")


def load_baseline(name):
    """The saved output of a check, or None if it has no baseline."""
    p = baseline_path(name)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def problem_lines(text):
    """The '!!' lines of an output, counted by their stripped text."""
    return Counter(l.strip() for l in text.splitlines() if "!! " in l)


def problem_changes(base, out):
    """Lines describing '!!' lines that appeared or disappeared. Both fail the
    run: a new one is a regression, and a vanished one needs review too,
    because it means either a fix or a check that silently stopped running."""
    old, new = problem_lines(base), problem_lines(out)
    lines = []
    for label, gone in (("new problem", new - old),
                        ("problem gone (fixed, or the check stopped running?)", old - new)):
        for l in sorted(gone.elements()):
            lines.append("%s: %s" % (label, l))
    return lines


def cmd_list():
    """Print every check with its command; '*' marks one with no baseline."""
    for name, argv, _ in checks():
        mark = " " if load_baseline(name) is not None else "*"
        print("%s %-22s python SRC/%s" % (mark, name, " ".join(argv)))
    print("(* = no baseline yet)")


def cmd_run(names, full):
    """Run the selected checks against their baselines and print ok or FAIL
    for each, with the reasons. Returns 1 if any check failed."""
    failed = []
    for name, argv, inputs in select(names):
        out, errors = run_check(argv, inputs)
        base = load_baseline(name)
        if base is None:
            errors.append("no baseline (run `bless %s`)" % name)
        elif errors:
            pass  # a crash or missing input already explains it; the diff is noise
        elif out != base:
            errors.extend(problem_changes(base, out))
            diff = list(difflib.unified_diff(
                base.splitlines(), out.splitlines(),
                "baseline/" + name, "current/" + name, lineterm="", n=1))
            if not full and len(diff) > DIFF_LINES:
                diff = diff[:DIFF_LINES] + ["... %d more diff lines (--full)" % (len(diff) - DIFF_LINES)]
            errors.append("output differs from baseline:\n" + "\n".join("    " + l for l in diff))
        if errors:
            failed.append(name)
            print("FAIL  %s" % name)
            for e in errors:
                print("  " + e)
        else:
            print("ok    %s" % name)
    total = len(select(names))
    print("%d/%d checks passed" % (total - len(failed), total))
    return 1 if failed else 0


def cmd_bless(names):
    """Save the output of the selected checks as their baselines, and print
    what changed. A check that fails is skipped (returns 1). Review the
    '!!' counts before keeping the result; never bless to silence a failure."""
    os.makedirs(BASELINE_DIR, exist_ok=True)
    status = 0
    for name, argv, inputs in select(names):
        out, errors = run_check(argv, inputs)
        if errors:
            # Never bless a crash: a baseline has to come from a clean run.
            print("skip  %s: %s" % (name, "; ".join(e.splitlines()[0] for e in errors)))
            status = 1
            continue
        old = load_baseline(name)
        with open(baseline_path(name), "w", encoding="utf-8", newline="") as f:
            f.write(out)
        what = "new" if old is None else ("unchanged" if old == out else "updated")
        n_new = sum(problem_lines(out).values())
        count = "!! %d" % n_new
        if old is not None:
            n_old = sum(problem_lines(old).values())
            if n_old != n_new:
                count = "!! %d -> %d" % (n_old, n_new)
        print("%-9s %s (%d lines, %s)" % (what, name, out.count("\n"), count))
    return status


def main(argv):
    args = argv[1:]
    full = "--full" in args
    args = [a for a in args if a != "--full"]
    if not args:
        print(__doc__)
        return 2
    cmd, names = args[0], args[1:]
    if cmd == "list":
        cmd_list()
        return 0
    if cmd == "run":
        return cmd_run(names, full)
    if cmd == "bless":
        return cmd_bless(names)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
