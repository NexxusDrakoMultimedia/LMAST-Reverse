# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""Pack the mod editor, the save editor and the randomizer as Windows programs that
need no Python.

`build` runs PyInstaller (not part of the repository: `pip install
pyinstaller`, with Pillow and capstone in the same Python) and makes one
folder:

    editor.exe          the mod editor: opens its window when started alone
    saveeditor.exe      the save editor, the same way
    randomizer.exe      randomize.py, used from a terminal
    _internal/          Python, the libraries, every tool of SRC/ and its CSV tables
    CONTRIBUTORS.md, SPONSORS.md     read by credits.py for the credits roll
    LICENSE, licenses/  the project's licence and those of what is packed

The programs share _internal/, so they stay together. The folder takes
the place of the repository: ISO/, DAT/, mod/ and .cache/ go in it, and the
LMASTER-Mod and LMAST-Realism folders beside it. Every tool is inside, and
`randomizer.exe --tool <tool>.py <arguments>` runs it (toolrun.py), so

    randomizer.exe --tool extract_disc.py all "<disc>.iso"

fills ISO/ and DAT/. No game data is packed.

One folder and not one file each: a one-file program unpacks itself to a
temporary folder at every start, once for each tool a build runs, and the
tools would look for the files above there.

Usage:
    python makeexe.py build <out folder>    # pack the programs into a new folder
    python makeexe.py check <folder>        # run every tool through each program and compare it with Python; !! on any difference
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import manifest
import toolrun

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
# (program, script, has a console)
PROGRAMS = (("editor", "editor.py", False), ("saveeditor", "saveedit.py", False),
            ("randomizer", "randomize.py", True))
# Tools for working on the repository itself, of no use without it.
LEFT_OUT = ("makeexe", "regress", "docsite", "doclint")
LIBRARIES = ("pillow", "capstone")
MAROON, GOLD = "#7f0000", "#ffd900"
BESIDE = ("LICENSE", "CONTRIBUTORS.md", "SPONSORS.md")

# One Analysis per program and one COLLECT, so they share _internal/. The tools are started
# by name (toolrun.dispatch), which PyInstaller can't follow: each is a hidden import.
SPEC = """\
from PyInstaller.utils.hooks import collect_dynamic_libs
SRC, TOOLS, PROGRAMS, DATA, ICONS = %r, %r, %r, %r, %r
parts = []
for name, script, console in PROGRAMS:
    a = Analysis([SRC + "/" + script], pathex=[SRC], hiddenimports=TOOLS,
                 datas=[(f, ".") for f in DATA], binaries=collect_dynamic_libs("capstone"),
                 excludes=["numpy"])
    exe = EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name=name, console=console,
              icon=ICONS + "/" + name + ".ico", upx=False)
    parts += [exe, a.binaries, a.datas]
COLLECT(*parts, name="out", upx=False)
"""


def tools():
    """The names of the tools to pack: every script of SRC/ but LEFT_OUT."""
    names = (os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(SRC, "*.py")))
    return sorted(n for n in names if n not in LEFT_OUT)


def draw_icon(name):
    """A program's icon, 1024 x 1024: a gold picture on a maroon tile, Nexxus Drako
    Multimedia's two colours. A pen for the mod editor, a memory card for the save editor
    and a die for the randomizer, all plain enough to read at 16 pixels."""
    from PIL import Image, ImageDraw
    image = Image.new("RGBA", (1024, 1024))
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((32, 32, 991, 991), 190, fill=MAROON)
    if name == "editor":            # a pen, point down to the left
        def along(*points):         # (along the pen from its point, across it) -> picture
            return [(212 + (u + v) * 0.7071, 812 - (u - v) * 0.7071) for u, v in points]
        d.polygon(along((0, 0), (190, -110), (190, 110)), fill=GOLD)
        d.polygon(along((235, -110), (650, -110), (650, 110), (235, 110)), fill=GOLD)
        d.polygon(along((695, -110), (840, -110), (840, 110), (695, 110)), fill=GOLD)
    elif name == "saveeditor":      # a memory card, its label and its contacts
        d.rounded_rectangle((262, 172, 762, 852), 70, fill=GOLD)
        d.rounded_rectangle((342, 252, 682, 512), 36, fill=MAROON)
        for x in (320, 480, 640):
            d.rectangle((x, 672, x + 64, 852), fill=MAROON)
    else:                           # a die showing five
        d.rounded_rectangle((192, 192, 832, 832), 130, fill=GOLD)
        for x, y in ((352, 352), (672, 352), (512, 512), (352, 672), (672, 672)):
            d.ellipse((x - 76, y - 76, x + 76, y + 76), fill=MAROON)
    return image


def copy_licences(folder):
    """The licences of Python and the packed libraries, into `folder`."""
    from importlib.metadata import distribution
    os.makedirs(folder)
    text = os.path.join(sys.base_prefix, "LICENSE.txt")
    if not os.path.exists(text):
        raise SystemExit("%s: not found" % text)
    shutil.copyfile(text, os.path.join(folder, "Python.txt"))
    for name in LIBRARIES + ("pyinstaller",):
        dist = distribution(name)
        found = [f for f in dist.files or () if ".dist-info" in str(f)
                 and os.path.basename(str(f)).upper().startswith(("LICENSE", "COPYING"))]
        if not found:
            raise SystemExit("%s: no licence file in its package" % name)
        for i, f in enumerate(found):
            shutil.copyfile(str(dist.locate_file(f)), os.path.join(
                folder, "%s%s.txt" % (name, "-%d" % (i + 1) if i else "")))


def cmd_build(out):
    if os.path.exists(out) and (not os.path.isdir(out) or os.listdir(out)):
        raise SystemExit("%s: not empty; build into a new folder" % out)
    try:
        import capstone                                     # noqa: F401
        import PIL                                          # noqa: F401
        import PyInstaller                                  # noqa: F401
    except ImportError as e:
        raise SystemExit("%s; install it with: %s -m pip install pyinstaller pillow capstone"
                         % (e, sys.executable))
    with tempfile.TemporaryDirectory(prefix="lmast-makeexe-") as work:
        commit = os.path.join(work, manifest.COMMIT_FILE)
        with open(commit, "w", encoding="utf-8") as f:
            f.write(manifest.repo_commit() or "")
        data = sorted(glob.glob(os.path.join(SRC, "*.csv")) + glob.glob(os.path.join(SRC, "*.svg")))
        for name, _, _ in PROGRAMS:
            draw_icon(name).save(os.path.join(work, name + ".ico"),
                                 sizes=[(n, n) for n in (16, 20, 24, 32, 40, 48, 64, 128, 256)])
        spec = os.path.join(work, "lmast.spec")
        with open(spec, "w", encoding="utf-8") as f:
            f.write(SPEC % (SRC, tools(), PROGRAMS, data + [commit], work))
        p = subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--log-level",
                            "WARN", "--distpath", os.path.join(work, "dist"), "--workpath",
                            os.path.join(work, "build"), spec])
        if p.returncode:
            raise SystemExit("PyInstaller failed (exit code %d)" % p.returncode)
        made = os.path.join(work, "dist", "out")
        for name in BESIDE:
            shutil.copyfile(os.path.join(ROOT, name), os.path.join(made, name))
        copy_licences(os.path.join(made, "licenses"))
        shutil.copytree(made, out, dirs_exist_ok=True)
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs)
    print("%s: %s and %d tools, %.0f MB" % (out, ", ".join(p[0] + ".exe" for p in PROGRAMS),
                                            len(tools()), size / 1e6))
    return 0


def cmd_check(folder):
    """Each tool without arguments prints its usage: the same bytes from Python and from
    each program show that it is packed, starts, and that its output reaches a pipe."""
    scripts = [p[1] for p in PROGRAMS]
    cases = [[n + ".py"] for n in tools() if n + ".py" not in scripts]
    cases += [["lmseed.py", "selftest"], ["manifest.py", "selftest"], ["randomize.py"],
              ["randomize.py", "show", "LMR1-0.0.0-SLAFPKME-1234ABCD"]]

    def run(cmd):
        p = subprocess.run(cmd, capture_output=True, env=toolrun.environment(), timeout=300,
                           stdin=subprocess.DEVNULL)
        return p.returncode, p.stdout.replace(b"\r\n", b"\n"), p.stderr.replace(b"\r\n", b"\n")

    def one(case):
        want = run(toolrun.command(case))
        wrong = []
        for name, _, _ in PROGRAMS:
            got = run([os.path.join(folder, name + ".exe"), toolrun.FLAG] + case)
            if got != want or not (want[1] or want[2]):
                wrong.append("%s.exe: exit code %d, %d bytes, not %d, %d: %s" % (
                    name, got[0], len(got[1] + got[2]), want[0], len(want[1] + want[2]),
                    (got[2] or got[1])[-200:].decode("utf-8", "replace").replace("\n", " | ")))
        return case, want, wrong
    bad = 0
    with ThreadPoolExecutor(4) as pool:
        for case, want, wrong in pool.map(one, cases):
            bad += bool(wrong)
            print("%s: exit code %d, %d bytes%s" % (" ".join(case), want[0], len(want[1] + want[2]),
                                                    "  !! " + "; ".join(wrong) if wrong else ""))
    print("%d of %d the same from Python and every program" % (len(cases) - bad, len(cases)))
    return 1 if bad else 0


def main(argv):
    if len(argv) == 3 and argv[1] == "build":
        return cmd_build(os.path.abspath(argv[2]))
    if len(argv) == 3 and argv[1] == "check":
        return cmd_check(os.path.abspath(argv[2]))
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
