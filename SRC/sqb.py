# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""SQB sequencer script reader for Let's Make a Soccer Team! (PS2).

A .sqb file is a TBB1 container (see DOC/TBB_FORMAT.md) whose tables are
SQB1 scripts: {'SQB1', u32 data_offset 0x10, u32 size, u32 0} and then
`size` bytes of commands. The game's sequencer (CSeqController in
SLES_541.51) runs them one command per step. See DOC/SQB_FORMAT.md.
PwkScript files also carry SQT1 data tables {'SQT1', 0x20, size, element
size, flag, row length, rows, 0}, read by the Param table commands
(CSeqController::GetTable 0x2007f8). The game runs a PwkScript by number
(PwkScript::RunScript 0x256e60): PSCCOMMON.PAC entry n is script n + 1. Only
the detail screens' comment scripts (4, 5, 15-20) are ever run.

  command    {u32 table, u32 cmd} + argc x {u32 type, s32 value}
             argc comes from the command table (UpdateCommand 0x1ffa90
             steps by (argc + 1) * 8). Argument 0 is where the result goes.
  arg type   0, 7 literal; 2 and 3 two 50-word controller memories (+0x08,
             +0xd0); 4 and 5 two 10-word ones (+0x198, +0x1c0); 6 a
             GlobalMemory.tbb record (GetArgInt 0x1ffdd8). 1 and 8 fail.
  labels     base command 2 marks a label at the next command, base
             command 3 (Function) at itself; the label id is argument 1,
             below 200, and must be unique (ResolveLabel 0x1ffbf0). Jumps
             and branches take the label in argument 2, Call in argument 1.

Three command sets run these scripts, each a COMMAND_INFO array of 5 tables
{u32 *argc, fn *cb, u32 count, u32 0}:

  root  Seq_fc_euro::pCommandInfoTbl 0x5668b0, registered at 0x10e750:
        0 Base (39), 1 Scene (7, all Command_Nop), 2 Window (placeholder),
        3 empty, 4 RootEvent (125). Runs the SEQ/Root*Seq.sqb scripts, loaded
        by id from SqbFilename.tbb (0x14a220).
  pwk   Param::PwkScript, 0x552df0 (SetCommandTable 0x256e00): 0 Base,
        1-3 empty, 4 Param (30). Runs the PARAM/PSC*.PAC scripts.
  combi GAMEPRG.REL's set for GAME/COMBINATION2.CSB (table 4, 29
        commands; COMBI below). The game builds it at GAMEPRG.REL 0x29fc90.

`info` decodes every SQB1 table of every .SQB file, every .sqb entry of a
BINPAC pack and every script of a .CSB under the given paths, with the set
that fits, and checks each command, argument type, memory index and label.
A script that decodes under none of the sets is a problem (`!!`); so is a
missing or repeated label.

Usage:
    python sqb.py info    <file | dir> ...        # check every script
    python sqb.py dis     <file.SQB | pack.PAC#entry.sqb | file.CSB#n> [root|pwk|combi]  # default: the set that fits
    python sqb.py tables  <pack.PAC#entry.sqb>    # a PwkScript's SQT1 data tables
    python sqb.py names   <SQBFILENAME.TBB>       # script id -> file
    python sqb.py globals <GLOBALMEMORY.TBB>      # {type, value, min, max}
    python sqb.py roundtrip <file | dir> ...      # re-encode every script, !! if not identical
    python sqb.py setcmd  <in.SQB> <out.SQB> <offset> <table:cmd>
    python sqb.py settable <in.sqb | pack.PAC#entry.sqb> <out> <table:row:element=value> ...
    python sqb.py settable <pack.PAC> <out> <entry.sqb> <table:row:element=value> ... [<entry.sqb> ...]

`setcmd` replaces the command at a script offset (as `dis` prints it) with
another of the same argument count, keeping its arguments, so the file
keeps its size and every other command its place. E.g. `setcmd
ROOTMAINSEQ.SQB out.SQB 0x98 0:27` turns the launcher check's
BranchIfNotZero into BranchIfZero (DOC/SQB_FORMAT.md).

`settable` changes cells of a PwkScript's SQT1 data tables, numbered as
`tables` prints them; given a pack entry it writes the whole pack. E.g.
`settable "PSCCOMMON.PAC#PscCommon_manager_syousai_nouryokuMS.sqb" out.PAC
1:0:2=3` turns the manager comment's lowest band into "outstanding".
Given a whole pack, each entry name is followed by its cells, so one
command edits several scripts (the editor's Comments tab logs it so).
`roundtrip` also writes every cell back and compares.
"""
import os
import struct
import sys

import pac

TBB_MAGIC = b"TBB1"
SQB_MAGIC = b"SQB1"
SQT_MAGIC = b"SQT1"
MAX_LABELS = 200            # ResolveLabel 0x1ffcdc: sltiu 0xc8
LITERAL = (0, 7)
# Argument type -> number of words it can index (Initialize 0x1ff780 clears
# 0xc8, 0xc8, 0x28 and 0x28 bytes). Type 6's size comes from GlobalMemory.tbb.
MEMORY = {2: 50, 3: 50, 4: 10, 5: 10}
GLOBAL = 6
GLOBAL_RECORDS = 25         # GlobalMemory.tbb: 0x190 bytes / 16 (0x14a4e4)

LABEL, FUNCTION, CALL = 2, 3, 5
JUMPS = set(range(9, 15)) | set(range(27, 33))

# Table 0, Seq_fc_euro$pdwCmdParamNumBase 0x3a7720 / ppfnCommandCbBase
# 0x3a77c0 (count 39). Names are the Seq::Command_* symbols, except 2, which
# is Command_Nop but marks a label.
BASE = list(zip((
    "CreateSequenceController", "DeleteSequenceController", "Label",
    "Function", "Return", "Call", "Return", "GetControllerMemory",
    "SetControllerMemory", "JumpIfZero", "JumpIfNotZero", "JumpIfMinus",
    "JumpIfNotMinus", "JumpIfPlus", "JumpIfNotPlus", "CheckController",
    "FindController", "End", "EndLoop", "Sub", "Set", "SetIf", "SetIfRange",
    "Select", "SelectRange", "Frame", "Add", "BranchIfZero",
    "BranchIfNotZero", "BranchIfMinus", "BranchIfNotMinus", "BranchIfPlus",
    "BranchIfNotPlus", "Multi", "Div", "Base35", "Nop", "Nop", "Nop"),
    (2, 2, 2, 2, 1, 2, 1, 3, 4, 3, 3, 3, 3, 3, 3, 2, 3, 1, 1, 3, 2, 4, 5, 5,
     6, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 1, 4, 2, 2)))

# Table 1, pdwCmdParamNumScene 0x3a79c8 / ppfnCommandCbScene 0x3a79e8: all
# seven are Command_Nop.
SCENE = [("Scene%d" % i, n) for i, n in enumerate((3, 3, 3, 3, 2, 3, 3))]

# Table 4, FC_EURO_EVCOM$pdwCmdParamNumRootEvent 0x34daf8 /
# ppfnCommandCbRootEvent 0x34dcf0 (count 125). Symbol names, shortened
# (ScheCallbackCommand_X -> Sche.X, ...); 0-15 and 94-108 have no symbol and
# are named after what they call (DOC/SQB_FORMAT.md).
ROOT_EVENT_NAMES = [
    "Module.Start", "Module.Wait", "Module.GetBranch", "Module.Activate",
    "Module.Deactivate", "Module.Delete", "Module.Get", "SeqSub.Create",
    "SeqSub.Wait", "Root9", "FileRsrc.Entry", "FileRsrc.Get",
    "FileRsrc.Delete", "Root13", "SetGameMode", "WaitFrames",
    "Sche.Initialize", "Sche.Finalize", "Sche.YearStart", "Sche.YearEnd",
    "Sche.MonthStart", "Sche.MonthEnd", "Sche.TurnStart", "Sche.TurnEnd",
    "Sche.MatchStart", "Sche.MatchBranch", "Sche.MatchEnd", "Sche.FirstCheck",
    "Sche.CheckMatchResult", "Sche.CheckDomesticTurnEndEvent",
    "Sche.CheckEuropeTurnEndEvent", "Sche.GetYear",
    "Sche.CreateGiForFirstMatch", "Sche.DeleteGiForFirstMatch",
    "Sche.InitializeFirstCheck", "Sche.CheckSeasonStart",
    "Sche.InitializeContinue", "Sche.Initialize_VsMode", "Sche.Check_VsMode",
    "Sche.EndMonthStart", "Sche.CalendarEnd", "Sche.IsVsMode",
    "Sche.EntryDemoMatch", "Sche.SetDemoMatchCurrent", "Sche.FinalizeOneMatch",
    "Sche.PreBackMatch", "Bgm.Play", "Pwk.Create", "Pwk.Delete",
    "Pwk.ReadPwkFile", "Pwk.WaitPwkFile", "Pwk.FreePwkFile", "Pwk.NewGame",
    "Pwk.ClubEditEnd", "Pwk.StartYearEnd", "Pwk.EndYearEnd",
    "Pwk.StartMonthEnd", "Pwk.EndMonthEnd", "Pwk.BpDataReadFile",
    "Pwk.BpDataWaitFile", "Pwk.BpDataFreeFile", "Pwk.CheckGameOverMember",
    "Pwk.CheckGameOverSikin", "Pwk.YearStartFirstHalf",
    "Pwk.YearStartDischarge", "Pwk.YearStartJoin", "Pwk.YearStartSecondHalf",
    "Pwk.RuntimeInitialize", "Pwk.StartMonthStart", "Pwk.TurnStart",
    "Pwk.GetGameIfData", "Pwk.VS_Start", "Pwk.VS_End", "Pwk.PromotionEnd",
    "Pwk.GetAllGameIfData", "Pwk.FreeGameIfData", "Pwk.CheckPlayerEdit",
    "Pwk.CheckTV", "Pwk.MenuIn", "Pwk.Bring_Month_First_CallBack",
    "Pwk.Bring_Year_First_CallBack", "Pwk.Bring_Match_Before_CallBack",
    "Pwk.Bring_Match_After_CallBack", "Pwk.Bring_Week_First_CallBack",
    "Pwk.Bring_Week_End_CallBack", "Dummy.CheckTurnSkip",
    "Dummy.CheckYearMonthTurnSkip", "Dummy.CheckMatchSkip",
    "Dummy.CheckFirstMatchSkip", "Dummy.CheckClubEditSkip",
    "Dummy.GetFirstMatchCount", "Snd.RequestSetup", "Snd.WaitSetup",
    "Snd.FreePort", "MsgRsrc.Entry", "MsgRsrc.SetupGlobal", "MsgRsrc.Delete",
    "ResetFontSystem", "PlayerList.Effective98", "PlayerList.Effective99",
    "TutorialHelp.Effective100", "TutorialHelp.Effective101", "TopBar102",
    "TopBar103", "TopBar.SetModeType", "Bg.ChangeNowLoading",
    "Bg.WaitNowLoadingOff", "Bg.Change18", "Bg.Rollback",
    "ResidentTexture.Create", "ResidentTexture.Delete",
    "EditFaceTexture.Create", "EditFaceTexture.Delete", "Dummy.CheckLauncher",
    "Dummy.SetLauncherFlag", "Dummy.CheckDemo", "Dummy.SetDemoFlag",
    "Dummy.CheckMatchMenuIn", "Event.YearStart", "Event.MonthStart",
    "Event.YearEnd", "Event.MonthEnd", "Event.TurnStart", "Event.TurnEnd",
    "Event.MenuEnd"]
ROOT_EVENT = list(zip(ROOT_EVENT_NAMES, (
    3, 2, 2, 2, 2, 2, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2) + (1,) * 30 +
    (2, 1, 1, 2, 2, 2) + (1,) * 39 + (2, 2, 2) + (1,) * 10 +
    (2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1)))

# Table 4 of the PwkScript set, FC_EURO_PARAM$pdwCmdParamNumParam 0x3a7860 /
# ppfnCommandCbParam 0x3a78d8 (count 30). No symbols; named after what they
# call (DOC/SQB_FORMAT.md). The Get/Set commands go through
# PwkEditTask::GetValIdAdr/SetValIdAdr (0x23bf30/0x23bfd0) with a structure
# of the developers' field table and a member number (below).
PARAM = list(zip((
    "Table.Get", "Table.Get2D", "Pinfo.GetCore", "Pinfo.Get", "Pinfo.Set",
    "Pinfo.GetAbil", "Pinfo.SetAbil", "Min", "Max", "AbilExp2Lv",
    "AbilLv2Exp", "Edit.GetTotal", "Edit.SetTotal", "Rand", "RunScript",
    "Table.Range", "Table.Range2D", "Table.Rand17", "Table.Rand18",
    "Pinfo.Apos2Pos", "Pinfo.Apos2Epos", "Pinfo.Apos", "Minfo.GetCore",
    "Minfo.Get", "Minfo.Set", "Minfo.Abil", "Sinfo.GetCore", "Sinfo.Get",
    "Sinfo.Set", "Sinfo.Abil"),
    (3, 4, 2, 2, 3, 3, 4, 3, 3, 2, 3, 2, 3, 2, 3, 3, 4, 3, 4, 1, 1, 1, 2, 2,
     3, 2, 2, 2, 3, 2)))

# Member names of the structures the Param Get/Set commands pass to
# GetValIdAdr, in member order, from the developers' field table (structure
# table 0x391d00: {u32 count, char *name, row *members}; `sles_disasm.py
# fields`). The script's literal is the member number. Arrays read element 0.
PL_CORE_INFO = (            # structure 33, PlPinfo +0x198 (the database record)
    "_name", "nationality", "rank", "apos0", "age0", "height", "weight",
    "unumber", "leg", "castno", "faceno", "needstatus", "tone", "comptype",
    "professional", "pressure", "loyalty", "star", "explodetype", "motitype",
    "condtype", "futuretype", "pgrowtype", "sgrowtype", "mgrowtype",
    "awaytype", "weaktype", "tiredtype", "wildtype", "reverseaccuracy",
    "policy", "envtype", "intelligence", "balltouch", "dribblestyle",
    "nicknack_sleeve", "nicknack_wristband", "nicknack_gloves",
    "nicknack_gkcap", "nicknack_gkglove", "nicknack_pants", "nicknack_spike",
    "_pstyle_native", "core_flag", "skill_flag", "ai")
PL_PINFO = (                # structure 46
    "no", "apos", "age", "abil", "nowteam", "oldteam", "core", "_etcflag",
    "changejob", "eval", "goal", "gamenum", "salary", "life", "conyear",
    "_concond", "comp", "pop", "gtired", "status", "condition", "motivation",
    "motiwork", "power", "kan", "kega", "injury_kind", "_lastgame_join",
    "abroadnum", "captain_exp", "keyman_exp", "nextmatch_kind", "han_term",
    "explo", "pstylework", "policywork", "fit", "slump")
PL_ABIL = ("exp", "nowlimexp", "limlimexp")     # structure 1, PlPinfo +0xa + 6n
PL_MINFO = (                # structure 56
    "_cidx", "core", "no", "conyear", "_coachtype", "comp", "pop_supporter",
    "pop_player", "status", "affection", "discountflag", "salary")
PL_SBASE = (                # structure 52, PlSinfo +4
    "_name", "nationality", "age", "rank", "faceno", "needstatus",
    "appeartype", "real_name_flag", "abil")
PL_SINFO = (                # structure 53
    "index", "core", "no", "conyear", "mode", "validity", "term", "jobcount",
    "searchregion", "pos", "searchteam", "searched_plno", "searched_turn",
    "searchpidx", "searchplno", "salary")
# Param command -> (argument holding the member number, member names).
# Minfo.GetCore (0x3066d0) passes structure 33, PlCoreInfo, on the manager's
# PlMbase (PlMinfo +4): a mismatch in the game code. Member 2, the only one
# the scripts use, is rank in both (+0x18).
FIELD_ARGS = {2: (1, PL_CORE_INFO), 3: (1, PL_PINFO), 4: (1, PL_PINFO),
              5: (2, PL_ABIL), 6: (2, PL_ABIL), 22: (1, PL_CORE_INFO),
              23: (1, PL_MINFO), 24: (1, PL_MINFO), 26: (1, PL_SBASE),
              27: (1, PL_SINFO), 28: (1, PL_SINFO)}
MINFO_ABIL, SINFO_ABIL = 25, 29     # PlMinfo +0x6a + n, PlSinfo +0x2d + n

# Table 4 of the combination set (GAME/COMBINATION2.CSB): GAMEPRG.REL builds
# the set at 0x29fc90 (code at 0xc5fc8): table 0 is Base (0x274770), tables
# 1-3 empty, table 4 the entry at 0x274780: argc 0x274790, callbacks
# 0x249280, count 29. No symbols; numbered.
COMBI = [("Combi%d" % i, n) for i, n in enumerate(
    (2, 3, 2, 2, 3, 4, 4, 4, 2, 3, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1,
     2, 3, 4, 5))]

SETS = {
    "root": {0: BASE, 1: SCENE, 4: ROOT_EVENT},
    "pwk": {0: BASE, 4: PARAM},
    "combi": {0: BASE, 4: COMBI},
}


# Module ids for the Module.* commands (argument 1), from the module tables
# in DOC/SNR2_FORMAT.md; 70 is the wild card.
MODULES = dict(enumerate((
    "Dummy", "Dummy", "HomeSelect", "MatchResult", "SelectTeamColor",
    "SelectTeamStyle", "Game", "CheckClubEdit", "Office", "ClubHouse",
    "OwnerRoom", "Information", "BGControl", "SideMenu", "Event",
    "PersonnelAffairsMenu", "OwnerNameEntry", "ClubEditMenu", "EmblemEdit",
    "FlagEdit", "UniformEdit", "TeamNameEntry", "MeetingPlayer",
    "MeetingStaff", "SimRoot", "Practice", "Tactics",
    "InitialPersonnelAffairs", "SelectSecretary", "SelectLanguage",
    "SelectVideoMode", "Talk", "StaffContract", "SeasonEnd", "MonthEnd",
    "MatchMenu", "PlayAcrobata", "ScoutingMenu", "ScoutingMenu", "Schedule",
    "PublicRelations", "News", "Institution", "Mail", "Logo", "Title",
    "PlayerContract", "Load", "Save", "ClubEditBG", "Youth", "SelectCaptain",
    "GameIncome", "PracticeExecute", "SelectUniformNumber", "Sponsor",
    "Account", "Business", "VSModeRegulation", "Option",
    "VSModeScheduleTop", "TicketSet", "Broadcast", "PlayerEdit", "ManaPlan",
    "BootCheck", "ForcedDismissPlayer", "NewGameInstall",
    "CheckActionPlayerData", "Launcher", "WildCard")))
# 71-129 as the developer launcher lists them, entry i being module 70 + i
# (tested in PCSX2, DOC/SQB_FORMAT.md#the-developer-launcher); 171-173 are
# the launcher's gameprg tab.
MODULES.update(enumerate((
    "BpinfoCheck", "3DTest", "ModelViewer", "CseTest", "BGControl",
    "InoueTest", "SakaueTest", "SatoTest", "SideMenu", "IwasakiTest",
    "SpanverseTest", "EmblemEditTest", "PersonalAffairs", "YamazakiTest",
    "ClubEditMenu", "UniformEdit", "EmblemEdit", "FlagEdit", "SugioTest",
    "ToumuraTest", "InitialPersonnelAffairs", "Talk", "SeasonEnd", "MonthEnd",
    "Mail", "MatchResult", "Schedule", "ScoutingMenu", "PersonnelAffairsMenu",
    "News", "SpriteTest", "Tactics", "Training", "CharacterViewer",
    "PlayerContract", "NewsViewer", "AcrobataViewer", "MemorycardUtility",
    "MailViewer", "GameIncome", "SelectUniform", "Sponsor", "CseTest2",
    "HayasiTest", "PlayerEdit", "BGLightTest", "TicketSetTest", "TicketSet",
    "ManaPlanTest", "ManaPlan", "TVSelect", "ArrayBlockTest", "ColorTest",
    "Goods", "HddInstall", "HddUtil", "BootCheck", "UniformViewer",
    "TalkCheck"), 71))
MODULES.update({171: "StadiumViewerMk2", 172: "Game", 173: "BCTest"})
MODULE_COMMANDS = range(0, 7)       # table 4: Module.Start .. Module.Get
SEQSUB_COMMANDS = (7,)              # table 4: SeqSub.Create, argument 1


class Command:
    def __init__(self, pos, table, cmd, name, args):
        self.pos, self.table, self.cmd, self.name = pos, table, cmd, name
        self.args = args            # [(type, value)]


def tbb_tables(blob):
    """Offsets of the tables in a TBB1 container. The 2004 files count the
    end of the file as one more table; those offsets are dropped."""
    if blob[:4] != TBB_MAGIC:
        raise ValueError("not a TBB1 container")
    n = struct.unpack_from("<I", blob, 8)[0]
    offs = struct.unpack_from("<%dI" % n, blob, 0x10)
    return [o for o in offs if o < len(blob)], len(offs) - sum(o < len(blob) for o in offs)


def sqb_tables(blob):
    """[(offset, script bytes)] for every SQB1 table of a container, after
    checking that every other table is a well-formed SQT1."""
    out = []
    offs, _ = tbb_tables(blob)
    for o in offs:
        magic, doff, size, _ = struct.unpack_from("<4sIII", blob, o)
        if o + doff + size > len(blob):
            raise ValueError("table at 0x%x runs past the end" % o)
        if magic == SQB_MAGIC:
            out.append((o, blob[o + doff:o + doff + size]))
        elif magic == SQT_MAGIC:
            check_sqt(blob, o)
        else:
            raise ValueError("table at 0x%x is %r" % (o, magic))
    if not out:
        raise ValueError("no SQB1 table")
    return out


def check_sqt(blob, o):
    """SQT1: {magic, 0x20, size, element size, flag, row length, rows, 0};
    the Param table commands read element size +0xc (1 u8, 2 s16, else u32,
    0x304f90), step a row by +0x14 elements (Table.Get2D 0x305008) and
    count rows with +0x18 (Table.Range 0x305b28)."""
    _, doff, size, elem, flag, width, rows, zero = struct.unpack_from("<4s7I", blob, o)
    if doff != 0x20 or zero or flag > 1 or elem not in (1, 2, 4):
        raise ValueError("SQT1 at 0x%x has an unexpected header" % o)
    if size != elem * width * rows:
        raise ValueError("SQT1 at 0x%x: size %d != %d x %d x %d" % (o, size, elem, width, rows))


def decode(script, cmdset):
    """Decode one script with a command set. Raises ValueError on the first
    command the set doesn't have or if the commands overrun the script."""
    tables = SETS[cmdset]
    out = []
    p = 0
    while p < len(script):
        if p + 8 > len(script):
            raise ValueError("command header cut short at 0x%x" % p)
        table, cmd = struct.unpack_from("<II", script, p)
        if table not in tables or cmd >= len(tables[table]):
            raise ValueError("no command %d:%d at 0x%x" % (table, cmd, p))
        name, argc = tables[table][cmd]
        if p + 8 * (argc + 1) > len(script):
            raise ValueError("%s at 0x%x overruns the script" % (name, p))
        raw = struct.unpack_from("<%di" % (2 * argc), script, p + 8)
        out.append(Command(p, table, cmd, name, list(zip(raw[0::2], raw[1::2]))))
        p += 8 * (argc + 1)
    return out


def encode(cmds):
    """Commands back to script bytes (the inverse of decode)."""
    out = bytearray()
    for c in cmds:
        out += struct.pack("<II", c.table, c.cmd)
        for t, v in c.args:
            out += struct.pack("<Ii", t, v)
    return bytes(out)


def label_arg(c):
    """Index of the argument holding a label id, or None."""
    if c.table != 0:
        return None
    if c.cmd in (LABEL, FUNCTION, CALL):
        return 1
    if c.cmd in JUMPS:
        return 2
    return None


def check(cmds):
    """Problems with arguments and labels. Returns (labels, [reasons])."""
    problems = []
    labels = {}
    for c in cmds:
        for i, (t, v) in enumerate(c.args):
            if t in LITERAL:
                continue
            size = MEMORY.get(t, GLOBAL_RECORDS if t == GLOBAL else None)
            if size is None:
                problems.append("0x%04x %s: argument %d has type %d" % (c.pos, c.name, i, t))
            elif not 0 <= v < size:
                problems.append("0x%04x %s: m%d[%d] out of range" % (c.pos, c.name, t, v))
        if c.table == 0 and c.cmd in (LABEL, FUNCTION):
            t, v = c.args[1]
            if t not in LITERAL or not 0 <= v < MAX_LABELS:
                problems.append("0x%04x %s: bad label %d:%d" % (c.pos, c.name, t, v))
            elif v in labels:
                problems.append("0x%04x %s: label %d repeated" % (c.pos, c.name, v))
            else:
                labels[v] = c.pos
    for c in cmds:
        i = label_arg(c)
        if i is None or c.cmd in (LABEL, FUNCTION):
            continue
        t, v = c.args[i]
        if t in LITERAL and v not in labels:
            problems.append("0x%04x %s: label %d not defined" % (c.pos, c.name, v))
    return labels, problems


def fit(blob):
    """(set name, [(offset, commands)]) for the first set that decodes every
    table with no argument or label problems, else the first set that
    decodes at all, or (None, error) if none does."""
    tables = sqb_tables(blob)
    errors, fallback = [], None
    for name in SETS:
        try:
            decoded = [(o, decode(s, name)) for o, s in tables]
        except ValueError as e:
            errors.append("%s: %s" % (name, e))
            continue
        if not any(check(cmds)[1] for _, cmds in decoded):
            return name, decoded
        fallback = fallback or (name, decoded)
    return fallback or (None, "; ".join(errors))


def fmt_arg(t, v):
    if t == 0:
        return str(v)
    if t == 7:
        return "k%d" % v
    if t == GLOBAL:
        return "g[%d]" % v
    return "m%d[%d]" % (t, v)


def fmt_command(c):
    li = label_arg(c)
    args = []
    for i, (t, v) in enumerate(c.args):
        args.append("L%d" % v if i == li and t in LITERAL else fmt_arg(t, v))
    return "%-28s %s" % (c.name, ", ".join(args))


def comment(c, script_names):
    """What a literal module or script id refers to, for `dis`."""
    if c.table != 4 or len(c.args) < 2 or c.args[1][0] not in LITERAL:
        return ""
    v = c.args[1][1]
    if c.cmd in MODULE_COMMANDS:
        return "  ; module %s" % MODULES.get(v, "?")
    if c.cmd in SEQSUB_COMMANDS and 0 <= v < len(script_names):
        return "  ; %s" % script_names[v]
    return ""


def pwk_comment(c):
    """The field or ability a Param command's literal names, for `dis`."""
    if c.table != 4:
        return ""
    if c.cmd in FIELD_ARGS:
        i, names = FIELD_ARGS[c.cmd]
        t, v = c.args[i]
        if t in LITERAL and 0 <= v < len(names):
            return "  ; %s" % names[v]
    if c.cmd in (MINFO_ABIL, SINFO_ABIL) and c.args[1][0] in LITERAL:
        import pbdata
        v = c.args[1][1]
        if c.cmd == MINFO_ABIL and 0 <= v < len(pbdata.STAFF_ABILITY_NAMES):
            return "  ; %s" % pbdata.STAFF_ABILITY_NAMES[v]
        # The scout editor numbers the 45 named abilities 4-48.
        if c.cmd == SINFO_ABIL and 4 <= v < 4 + len(pbdata.SCOUT_ABILITY_NAMES):
            return "  ; %s" % pbdata.SCOUT_ABILITY_NAMES[v - 4]
    return ""


# --- inputs ------------------------------------------------------------------

def is_script_name(name):
    return name.lower().endswith(".sqb")


def csb_scripts(data):
    """The scripts of a .CSB (GAME/COMBINATION2.CSB): an etc::PackData whose
    blocks are PRS streams, each a TBB holding one SQB1 script (GAMEPRG.REL
    0xc77c4: GetPackBlock, then Press::Expand into a 0x800-byte buffer)."""
    import packdata
    pack = packdata.PackData(data)
    return [pac.prs_decompress(data[o:o + size]) for _, size, o in pack.blocks]


def combi_script(source):
    """A combination script's TBB from text, one command a line: `[mN =] name arg ...`.
    The result goes to m3[0] unless `mN =` names a word of memory 2; an argument is a
    number or mN. Raises ValueError on an unknown command or a broken label."""
    names = {name: (t, c, argc) for t, cmds in SETS["combi"].items()
             for c, (name, argc) in enumerate(cmds)}
    cmds, pos = [], 0
    for line in source.strip().splitlines():
        result, _, call = line.rpartition("=")
        name, *args = call.split()
        if name not in names:
            raise ValueError("no combination command %r" % name)
        table, cmd, argc = names[name]
        result = result.strip()
        values = [(2, int(result[1:])) if result else (3, 0)]
        values += [(2, int(a[1:])) if a.startswith("m") else (0, int(a)) for a in args]
        if len(values) != argc:
            raise ValueError("%s takes %d arguments, not %d" % (name, argc - 1, len(args)))
        cmds.append(Command(pos, table, cmd, name, values))
        pos += 8 * (argc + 1)
    problems = check(cmds)[1]
    if problems:
        raise ValueError("; ".join(problems))
    body = encode(cmds)
    blob = struct.pack("<4s3I16x", b"TBB1", 0x10, 1, 0)[:12] + struct.pack("<I", 0x30 + len(body))
    blob += struct.pack("<I12x", 0x20) + struct.pack("<4s3I", b"SQB1", 0x10, len(body), 0) + body
    return blob + bytes(-len(blob) % 16)


def replace_csb_scripts(data, scripts):
    """A .CSB with scripts {number: TBB bytes} written into their own blocks, or None when
    it already holds them. A block keeps its place, so the new PRS stream must fit it."""
    import packdata
    held = csb_scripts(data)
    if all(held[n] == blob for n, blob in scripts.items()):
        return None
    pack = packdata.PackData(data)
    out = bytearray(data)
    for n, blob in scripts.items():
        _, size, top = pack.blocks[n]
        room = size + -(8 + size) % 16
        packed = pac.prs_compress(blob)
        if len(blob) > 0x800 or len(packed) > room:
            raise ValueError("script %d doesn't fit its block (%d bytes of %d)"
                             % (n, len(packed), room))
        struct.pack_into("<I", out, top - 4, len(packed))
        out[top:top + room] = packed + bytes(room - len(packed))
    return bytes(out)


def load(spec):
    """Bytes of a script: a file, `pack.PAC#entry` for a BINPAC entry, or
    `file.CSB#n` for script n of a .CSB."""
    path, _, entry = spec.partition("#")
    data = open(path, "rb").read()
    if not entry:
        return data
    if path.upper().endswith(".CSB"):
        return csb_scripts(data)[int(entry, 0)]
    hdr = pac.load_header(path)
    for off, size, name, _ in hdr.entries:
        if name == entry:
            return data[off:off + size]
    raise ValueError("%s has no entry %r" % (path, entry))


def scripts(paths):
    """(label, bytes) of every .SQB file and every .sqb entry of a top-level
    BINPAC pack under the paths."""
    for path in pac._walk(paths):
        if path.upper().endswith(".SQB"):
            yield path, open(path, "rb").read()
            continue
        if path.upper().endswith(".CSB"):
            for i, blob in enumerate(csb_scripts(open(path, "rb").read())):
                yield "%s#%d" % (path, i), blob
            continue
        if not path.upper().endswith(".PAC"):
            continue
        try:
            hdr = pac.load_header(path)
        except (ValueError, struct.error):
            continue
        if not isinstance(hdr, pac.BinPac):
            continue
        entries = [e for e in hdr.entries if is_script_name(e[2])]
        if not entries:
            continue
        data = open(path, "rb").read()
        for off, size, name, _ in entries:
            yield "%s#%s" % (path, name), data[off:off + size]


# --- commands ----------------------------------------------------------------

def cmd_info(paths):
    total = {}
    count = 0
    for label, blob in scripts(paths):
        label = label.replace("\\", "/")
        count += 1
        try:
            offs, extra = tbb_tables(blob)
            name, result = fit(blob)
        except (ValueError, struct.error) as e:
            print("%s  !! %s" % (label, e))
            continue
        notes = []
        if extra:
            notes.append("table count includes the end offset")
        if struct.unpack_from("<I", blob, 0xc)[0] == 0:
            notes.append("size field 0")
        note = "  (%s)" % "; ".join(notes) if notes else ""
        if name is None:
            print("%s  tables=%d%s  !! decodes with no command set (%s)"
                  % (label, len(offs), note, result))
            continue
        ncmd = 0
        problems = []
        nlabels = 0
        for o, cmds in result:
            labels, p = check(cmds)
            problems += ["table @0x%x %s" % (o, x) for x in p]
            ncmd += len(cmds)
            nlabels += len(labels)
        total[name] = total.get(name, 0) + 1
        line = "%s  %s  scripts=%d  data=%d  commands=%d  labels=%d%s" % (
            label, name, len(result), len(offs) - len(result), ncmd, nlabels, note)
        if len(problems) == 1:
            print("%s  !! %s" % (line, problems[0]))
        else:
            print(line)
            for p in problems:
                print("  !! %s" % p)
    print("%d scripts: %s" % (count, ", ".join("%d %s" % (n, k) for k, n in sorted(total.items()))))


def cmd_dis(spec, cmdset=None):
    blob = load(spec)
    if cmdset:
        tables = [(o, decode(s, cmdset)) for o, s in sqb_tables(blob)]
    else:
        cmdset, tables = fit(blob)
        if cmdset is None:
            raise ValueError(tables)
    names = []
    if cmdset == "root":
        path = os.path.join(os.path.dirname(spec.partition("#")[0]), "SQBFILENAME.TBB")
        if os.path.exists(path):
            names = read_names(path)
    print("; %s  set=%s" % (spec, cmdset))
    for o, cmds in tables:
        print("; table @0x%x, %d commands" % (o, len(cmds)))
        for c in cmds:
            if c.table == 0 and c.cmd == FUNCTION:
                print("L%d:" % c.args[1][1])
            note = (comment(c, names) if cmdset == "root" else
                    pwk_comment(c) if cmdset == "pwk" else "")
            print("  %04x  %d:%-3d %s%s" % (c.pos, c.table, c.cmd, fmt_command(c), note))
            if c.table == 0 and c.cmd == LABEL:
                print("L%d:" % c.args[1][1])


def cmd_tables(spec):
    """Print a script's SQT1 tables, one line per row. Table.Get2D t, i, j
    reads row i, element j (0x305008); Table.Range finds the row {low,
    high, value} whose range holds its argument (0x305b28)."""
    blob = load(spec)
    offs, _ = tbb_tables(blob)
    print("; %s" % spec)
    for n, o in enumerate(offs):
        magic = blob[o:o + 4]
        if magic != SQT_MAGIC:
            print("table %d  %s" % (n, magic.decode("latin1")))
            continue
        check_sqt(blob, o)
        _, doff, size, elem, flag, width, rows, _ = struct.unpack_from("<4s7I", blob, o)
        fmt = {1: "B", 2: "h", 4: "i"}[elem]
        vals = struct.unpack_from("<%d%s" % (size // elem, fmt), blob, o + doff)
        print("table %d  SQT1  %d rows of %d, element size %d, flag %d" % (n, rows, width, elem, flag))
        for r in range(rows):
            print("  %3d  %s" % (r, " ".join(str(v) for v in vals[r * width:(r + 1) * width])))


def read_names(path):
    """SqbFilename.tbb: one table of char[32] names, row = script id
    (0x14a1b0); 0x14a220 loads every row that isn't "NULL"."""
    blob = open(path, "rb").read()
    off = struct.unpack_from("<I", blob, 0x10)[0]
    doff, size, line = struct.unpack_from("<III", blob, off + 4)
    base = off + doff
    return [blob[base + i * line:base + (i + 1) * line].split(b"\0")[0].decode("latin1")
            for i in range(size // line)]


def cmd_names(path):
    for i, name in enumerate(read_names(path)):
        print("%3d  %s" % (i, name))


def cmd_globals(path):
    blob = open(path, "rb").read()
    off = struct.unpack_from("<I", blob, 0x10)[0]
    doff, size = struct.unpack_from("<II", blob, off + 4)
    base = off + doff
    for i in range(size // 16):
        typ, value, lo, hi = struct.unpack_from("<Iiii", blob, base + 16 * i)
        print("g[%2d]  type=%d  value=%d  min=%d  max=%d" % (i, typ, value, lo, hi))


def cmd_roundtrip(paths):
    ok = count = ncells = 0
    for label, blob in scripts(paths):
        label = label.replace("\\", "/")
        name, result = fit(blob)
        if name is None:
            continue            # reported by info
        count += 1
        tables = dict(sqb_tables(blob))
        bad = [o for o, cmds in result if encode(cmds) != tables[o]]
        cells = table_cells(blob)
        if bad:
            print("%s  !! table @%s re-encodes differently" % (label, ", @".join("0x%x" % o for o in bad)))
        elif set_table_values(blob, cells) != blob:
            print("%s  !! its SQT1 cells write back differently" % label)
        else:
            ok += 1
        ncells += len(cells)
    print("%d/%d scripts re-encode byte for byte; %d SQT1 cells written back"
          % (ok, count, ncells))


def set_commands(data, edits):
    """(new bytes, [(old name, new name)]) with several commands of one
    script swapped. Each edit is (offset, "table:cmd", {argument: value}):
    the new command must take as many arguments, and the values (a label,
    say) replace those arguments' values, keeping their types. The script
    is decoded again and its labels checked once, after all the edits, so
    an edit may leave a label unused until a later one fixes it."""
    blob = bytearray(data)
    cmdset, result = fit(bytes(blob))
    if cmdset is None:
        raise ValueError(result)
    if len(result) != 1:
        raise ValueError("setcmd handles single-script files only")
    table_off, cmds = result[0]
    doff = struct.unpack_from("<I", blob, table_off + 4)[0]
    start = table_off + doff
    names = []
    for offset, spec, args in edits:
        old = next((c for c in cmds if c.pos == offset), None)
        if old is None:
            raise ValueError("no command starts at 0x%x" % offset)
        table, cmd = (int(x, 0) for x in spec.split(":"))
        tables = SETS[cmdset]
        if table not in tables or cmd >= len(tables[table]):
            raise ValueError("the %s set has no command %d:%d" % (cmdset, table, cmd))
        name, argc = tables[table][cmd]
        if argc != len(old.args):
            raise ValueError("%s takes %d arguments, %s takes %d"
                             % (name, argc, old.name, len(old.args)))
        struct.pack_into("<II", blob, start + offset, table, cmd)
        for i, value in (args or {}).items():
            if not 0 <= i < argc:
                raise ValueError("%s has no argument %d" % (name, i))
            struct.pack_into("<i", blob, start + offset + 8 + 8 * i + 4, value)
        names.append((old.name, name))
    size = struct.unpack_from("<I", blob, table_off + 8)[0]
    _, problems = check(decode(bytes(blob[start:start + size]), cmdset))
    if problems:
        raise ValueError("the edit breaks the script: " + "; ".join(problems))
    return bytes(blob), names


def set_command(data, offset, spec):
    """(new bytes, old name, new name) with the command at `offset`
    swapped for `spec` ("table:cmd"), which must take as many arguments.
    The edited script is decoded again and its labels re-checked."""
    blob, names = set_commands(data, [(offset, spec, None)])
    return blob, names[0][0], names[0][1]


def command_at(data, offset):
    """(name, [(type, value)]) of the command at `offset` of a
    single-script file."""
    cmdset, result = fit(bytes(data))
    if cmdset is None or len(result) != 1:
        raise ValueError(result if cmdset is None else "not a single-script file")
    c = next((c for c in result[0][1] if c.pos == offset), None)
    if c is None:
        raise ValueError("no command starts at 0x%x" % offset)
    return c.name, c.args


# SQT1 element size -> struct format and range: 1 is read as u8 (lbu), 2 as
# s16 (lh), anything else as a word (lw, used signed) (GetTable users,
# 0x304f90).
SQT_ELEM = {1: ("B", 0, 0xFF), 2: ("h", -0x8000, 0x7FFF), 4: ("i", -0x80000000, 0x7FFFFFFF)}


def set_table_values(data, edits):
    """New bytes of a script with SQT1 cells changed. Each edit is (table,
    row, element, value): table as `tables` numbers it, row below +0x18,
    element below +0x14, the value within the element size. The file
    keeps its size."""
    blob = bytearray(data)
    offs, _ = tbb_tables(bytes(blob))
    for table, row, elem, value in edits:
        if not 0 <= table < len(offs) or blob[offs[table]:offs[table] + 4] != SQT_MAGIC:
            raise ValueError("table %d is not an SQT1 table" % table)
        o = offs[table]
        check_sqt(bytes(blob), o)
        _, doff, _, esize, _, width, rows, _ = struct.unpack_from("<4s7I", blob, o)
        if not (0 <= row < rows and 0 <= elem < width):
            raise ValueError("table %d has %d rows of %d" % (table, rows, width))
        fmt, lo, hi = SQT_ELEM[esize]
        if not lo <= value <= hi:
            raise ValueError("table %d holds %d-byte values (%d..%d)" % (table, esize, lo, hi))
        struct.pack_into("<" + fmt, blob, o + doff + (row * width + elem) * esize, value)
    return bytes(blob)


def table_cells(data):
    """[(table, row, element, value)] for every SQT1 cell of a script."""
    out = []
    offs, _ = tbb_tables(data)
    for n, o in enumerate(offs):
        if data[o:o + 4] != SQT_MAGIC:
            continue
        _, doff, _, esize, _, width, rows, _ = struct.unpack_from("<4s7I", data, o)
        fmt = SQT_ELEM[esize][0]
        for i, v in enumerate(struct.unpack_from("<%d%s" % (width * rows, fmt), data, o + doff)):
            out.append((n, i // width, i % width, v))
    return out


def pack_scripts(path):
    """{entry name: (offset, size)} of the .sqb entries of a BINPAC."""
    return {name: (off, size) for off, size, name, _ in pac.load_header(path).entries
            if is_script_name(name)}


def set_pack_values(data, entries, edits):
    """New bytes of a BINPAC with SQT1 cells changed in its scripts. entries
    is pack_scripts(); edits is {entry name: [(table, row, element, value)]}.
    Each entry keeps its size, so no other entry moves."""
    blob = bytearray(data)
    for name, cells in edits.items():
        if name not in entries:
            raise ValueError("no script entry %r" % name)
        off, size = entries[name]
        blob[off:off + size] = set_table_values(bytes(blob[off:off + size]), cells)
    return bytes(blob)


def parse_cell(spec):
    where, _, value = spec.partition("=")
    t, r, e = (int(x, 0) for x in where.split(":"))
    return t, r, e, int(value, 0)


def cmd_settable(src, dst, specs):
    """Change SQT1 cells (`table:row:element=value`) of a script, or of a
    script inside a BINPAC (`pack.PAC#entry`, then dst is the whole pack;
    the entry keeps its size, so no other entry moves). Given a whole pack,
    each entry name is followed by its cells."""
    if os.path.abspath(dst) == os.path.abspath(src.partition("#")[0]):
        raise SystemExit("refusing to overwrite the input; write to a new file")
    path, _, entry = src.partition("#")
    data = open(path, "rb").read()
    edits = {}
    if entry or not path.upper().endswith(".PAC"):
        edits[entry] = [parse_cell(s) for s in specs]
    else:
        for s in specs:
            if "=" not in s:
                entry = s
                edits.setdefault(entry, [])
            elif not entry:
                raise SystemExit("give an entry name before %r" % s)
            else:
                edits[entry].append(parse_cell(s))
    if path.upper().endswith(".PAC"):
        new = set_pack_values(data, pack_scripts(path), edits)
    else:
        new = set_table_values(data, edits[""])
    with open(dst, "wb") as f:
        f.write(new)
    for name, cells in edits.items():
        for (t, r, e, v) in cells:
            print("%s%stable %d row %d element %d = %d" % (name, ": " if name else "", t, r, e, v))
    print("%d bytes changed (%s)" % (sum(a != b for a, b in zip(data, new)), dst))


# The detail screens' comment scripts, the only PwkScripts the game runs
# (RunScript 0x256e60 through 0x284a20; DOC/SQB_FORMAT.md#the-detail-screen-comments):
# (entry, page, message category, {table: (kind, row label, column label)}).
# A "message" table's cells are message numbers in the category; a staff
# script's table 2 has 4 rows (bands) per group, in the groups' order.
STAFF_BANDS = ("band 0", "band 1", "band 2", "band 3")
BAND_TABLE = ("band", lambda r: "range %d" % r, lambda c: ("low", "high", "band")[c])


def staff_rows(groups):
    return lambda r: "%s, %s" % (groups[r // 4], STAFF_BANDS[r % 4]) if r // 4 < len(groups)         else "row %d" % r


def staff_script(entry, page, category, groups):
    return (entry, page, category, {1: BAND_TABLE,
                                    2: ("message", staff_rows(groups), lambda c: "rank %d" % c)})


def _ability(r):
    import pbdata
    return pbdata.ability_name(r) if r < len(pbdata.ABILITY_NAMES) else "row %d" % r


COMMENT_SCRIPTS = (
    ("PscCommon_sensyu_syousai_nouryokuMS.sqb", "Player: ability (line 1)", 200,
     {1: ("weight", _ability, lambda c: "kind %d" % c)}),
    ("PscCommon_sensyu_syousai_seicyoMS.sqb", "Player: growth (line 2)", 200,
     {1: ("message", lambda r: "growth type %d" % r, lambda c: "age %d" % (16 + c))}),
    staff_script("PscCommon_manager_syousai_nouryokuMS.sqb", "Manager", 201,
                 ("formations", "tactics", "attack-minded", "teamwork", "set pieces",
                  "motivation", "health management")),
    staff_script("PscCommon_assistant_syousai_nouryokuMS.sqb", "Assistant coach", 201,
                 ("forwards", "midfield", "defence")),
    staff_script("PscCommon_GK_syousai_nouryokuMS.sqb", "GK coach", 201,
                 ("shot-stopper", "mobility")),
    staff_script("PscCommon_physical_syousai_nouryokuMS.sqb", "Physical coach", 201,
                 ("physical trainer", "health management")),
    staff_script("PscCommon_youth_syousai_nouryokuMS.sqb", "Youth manager", 201,
                 ("formations", "tactics", "teamwork", "physical training", "goalkeeping",
                  "defence", "midfield", "forwards")),
    staff_script("PscCommon_scout_syousai_nouryokuMS.sqb", "Scout", 202,
                 ("club negotiation", "player negotiation", "transfer information", "youth",
                  "good at his job", "managers", "coaches")),
)


def sqt_shapes(data):
    """{table: (rows, row length, low, high)} for every SQT1 table of a
    script, the value range from its element size."""
    out = {}
    offs, _ = tbb_tables(data)
    for n, o in enumerate(offs):
        if data[o:o + 4] == SQT_MAGIC:
            check_sqt(data, o)
            _, _, _, esize, _, width, rows, _ = struct.unpack_from("<4s7I", data, o)
            out[n] = (rows, width) + SQT_ELEM[esize][1:]
    return out


def cmd_setcmd(src, dst, offset, spec):
    """Swap one command's table:cmd for another with the same argc."""
    with open(src, "rb") as f:
        blob, old, new = set_command(f.read(), offset, spec)
    with open(dst, "wb") as f:
        f.write(blob)
    print("0x%04x  %s -> %s  (%s)" % (offset, old, new, dst))


def main(argv):
    args = argv[2:]
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "roundtrip" and args:
        cmd_roundtrip(args)
        return 0
    if cmd == "settable" and len(args) >= 3:
        cmd_settable(args[0], args[1], args[2:])
        return 0
    if cmd == "setcmd" and len(args) == 4:
        cmd_setcmd(args[0], args[1], int(args[2], 16), args[3])
        return 0
    if cmd == "info" and args:
        cmd_info(args)
    elif cmd == "dis" and len(args) in (1, 2):
        if len(args) == 2 and args[1] not in SETS:
            print(__doc__)
            return 1
        cmd_dis(args[0], args[1] if len(args) == 2 else None)
    elif cmd == "tables" and len(args) == 1:
        cmd_tables(args[0])
    elif cmd == "names" and len(args) == 1:
        cmd_names(args[0])
    elif cmd == "globals" and len(args) == 1:
        cmd_globals(args[0])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
