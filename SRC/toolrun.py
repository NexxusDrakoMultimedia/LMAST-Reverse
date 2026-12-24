# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Run one tool of SRC/ from another, with or without a Python to run it.

The mod editor and the randomizer build discs by running other tools
(patch_disc.py, vcdiff.py, manifest.py) as programs of their own, so a
build can be stopped and its output read as it comes. From the
repository that is `python SRC/<tool>.py <arguments>`. A standalone
program (packed with PyInstaller, which sets sys.frozen) has no Python
beside it, so there it starts itself again as

    <program> --tool <tool>.py <arguments>

and its main hands that to dispatch(), which runs the tool's main() in
place of the program's own. command() gives the right one of the two.

A tool started this way finds the files beside the scripts (the CSV
tables of SRC/) through its own __file__, as from the repository.

Usage:
    python toolrun.py selftest      # both forms start a tool, with its output and exit code; !! on any problem
"""
import codecs
import importlib
import os
import subprocess
import sys

SRC = os.path.dirname(os.path.abspath(__file__))
FLAG = "--tool"


def frozen():
    """Whether this is a standalone program, with no Python to run a script."""
    return bool(getattr(sys, "frozen", False))


def command(args):
    """The command line that runs the tool args[0] ("patch_disc.py", with or without a
    folder) with the arguments args[1:]. Give it environment() too."""
    name = os.path.basename(args[0])
    if frozen():
        return [sys.executable, FLAG, name] + list(args[1:])
    return [sys.executable, "-u", os.path.join(SRC, name)] + list(args[1:])


def environment():
    """The environment for command(): UTF-8 output, whatever the console's code page."""
    return dict(os.environ, PYTHONIOENCODING="utf-8")


def run(cmd, show, started):
    """Run the tool cmd[0] of SRC/ with the arguments cmd[1:], giving its output to
    `show` as it comes and the process to `started`; returns its exit code."""
    proc = subprocess.Popen(command(cmd), stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, env=environment())
    started(proc)
    # A character or a "\r\n" can straddle two reads: decode incrementally
    # and hold back a trailing "\r" until the next read.
    decoder = codecs.getincrementaldecoder("utf-8")("replace")
    held = ""
    while True:
        data = proc.stdout.read1(4096)
        text = held + decoder.decode(data, final=not data)
        held = ""
        if data and text.endswith("\r"):
            text, held = text[:-1], "\r"
        text = text.replace("\r\n", "\n")
        if text:
            show(text)
        elif not data:
            return proc.wait()


def set_icon(root):
    """Give a tkinter window, and every window it opens, the program's own icon. From the
    repository there is none, and tkinter's stays."""
    if frozen() and os.name == "nt":
        root.iconbitmap(default=sys.executable)


def dispatch(argv):
    """The exit code of the tool a `--tool` command line names, after running it; None when
    argv isn't one, and the program should go on as itself. Call it first in main()."""
    if argv[1:2] != [FLAG]:
        return None
    if len(argv) < 3:
        raise SystemExit("%s needs the name of a tool" % FLAG)
    name = os.path.basename(argv[2])
    module, ext = os.path.splitext(name)
    if ext != ".py" or not module.isidentifier():
        raise SystemExit("%s: not a tool" % argv[2])
    # A packed program ignores PYTHONIOENCODING and `-u`, so both are done here.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", write_through=True)
    try:
        run = importlib.import_module(module).main
    except ModuleNotFoundError as e:
        if e.name != module:
            raise
        raise SystemExit("%s: no such tool" % name)
    sys.argv = [name] + list(argv[3:])
    return run(sys.argv)


def cmd_selftest():
    global frozen
    real, bad = frozen, 0
    programs = ("editor.py", "saveedit.py", "randomize.py")     # the programs makeexe.py packs
    # vcdiff.py without arguments prints its usage; a wrong command line of sles_disasm.py
    # ends with an error. Each must come out the same however the tool is started.
    cases = (["vcdiff.py"], ["lmseed.py", "selftest"], ["SRC/manifest.py", "make"])

    def result(cmd):
        p = subprocess.run(cmd, capture_output=True, env=environment())
        return p.returncode, p.stdout.replace(b"\r\n", b"\n"), p.stderr.replace(b"\r\n", b"\n")
    try:
        for case in cases:
            frozen = lambda: False
            want = result(command(case))
            frozen = lambda: True
            packed = command(case)
            for program in programs:
                # The packed form, with the program's script in place of its .exe.
                got = result([sys.executable, os.path.join(SRC, program)] + packed[1:])
                ok = got == want and (want[1] or want[2])
                bad += not ok
                print("%s through %s: exit code %d, %d bytes of output%s" % (
                    " ".join(case), program, got[0], len(got[1]) + len(got[2]),
                    "" if ok else "  !! not as run by Python (exit code %d, %d bytes)" % (
                        want[0], len(want[1]) + len(want[2]))))
        for name in ("nosuchtool.py", "../x", ""):
            code, _, err = result([sys.executable, os.path.join(SRC, programs[0]), FLAG, name])
            ok = code == 1 and b"Traceback" not in err
            bad += not ok
            print("%r: refused%s" % (name, "" if ok else "  !! exit code %d" % code))
    finally:
        frozen = real
    return 1 if bad else 0


def main(argv):
    if argv[1:] == ["selftest"]:
        return cmd_selftest()
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
