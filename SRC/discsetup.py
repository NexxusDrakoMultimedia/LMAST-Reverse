# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Nexxus Drako Multimedia
"""A window that takes the game's files out of your disc image.

The mod editor and the save editor open it by themselves when the game's
files aren't in the current folder yet, and go on once they are. You choose
the disc image; it runs `extract_disc.py all` (toolrun.py), which checks the
image against Redump and fills ISO/ and DAT/ from the PAL disc, or ISO_JP/
and DAT_JP/ from the Japanese one. The Japanese files are of use beside the
PAL ones only (gamever.py finds each address through them).

While it runs there is a file `.extracting` in the ISO folder. If the window
is closed or the PC stops half-way, that file stays, so the editors know the
files are incomplete and open this window again; files already written are
kept.

Usage:
    python discsetup.py open [disc.iso]    # the window, for the current folder (also to add the Japanese disc)
    python discsetup.py status             # which releases' files are here
"""
import os
import re
import shutil
import sys
import threading

import toolrun
from extract_disc import REDUMP

MARKER = ".extracting"
RELEASES = ("PAL", "Japanese")              # REDUMP's order
# ISO/ holds the disc's files and DATA.ISO, DAT/ the contents of DATA.ISO: 2.0 times the
# image for PAL. Asked for before starting, with a little to spare.
SPACE = 2.1
# The parts of `extract_disc.py all`, "[1/4]" to "[4/4]": what the window calls each, and
# how much of the bar it takes.
STEPS = (("Checking the disc image", 0.35), ("Copying the disc's files", 0.3),
         ("Unlocking the game data", 0.15), ("Copying the game data", 0.2))
STEP = re.compile(r"\[(\d)/4\]")
PERCENT = re.compile(r"(\d+(?:\.\d+)?)%")


def ready(iso, dat):
    """Whether both folders are there and no extraction into them was cut short."""
    return (os.path.isdir(iso) and os.path.isdir(dat)
            and not os.path.exists(os.path.join(iso, MARKER)))


def release_dirs(iso, dat):
    """Whether these are the folders extract_disc.py fills for a release, in the current folder."""
    return any((iso, dat) == r["dirs"] for r in REDUMP)


class Progress:
    """Where `extract_disc.py all` is, from its output as it comes."""
    def __init__(self):
        self.step, self.part, self.held = 0, 0.0, ""

    def feed(self, text):
        # A number can straddle two reads, so the last, unfinished line is kept.
        lines = re.split(r"[\r\n]", self.held + text)
        self.held = lines[-1]
        for line in lines:
            m = STEP.search(line)
            if m:
                self.step, self.part = int(m[1]) - 1, 0.0
            elif PERCENT.search(line):
                self.part = min(float(PERCENT.search(line)[1]) / 100, 1.0)

    def total(self):
        return sum(w for _, w in STEPS[:self.step]) + STEPS[self.step][1] * self.part


def problem(path):
    """Why the image can't be used, in words for the window, or None."""
    if not path:
        return "Choose your disc image first."
    if not os.path.isfile(path):
        return "There is no file at %s." % path
    size = os.path.getsize(path)
    dump = next((r for r in REDUMP if r["size"] == size), None)
    if dump is None:
        return ("This isn't one of the two disc images the tools know: it is %s bytes, and they are "
                "%s (PAL) and %s (Japanese). A compressed image (.cso, .zso, .chd) or a patched one "
                "won't do: use the original .iso." % (
                    "{:,}".format(size), *("{:,}".format(r["size"]) for r in REDUMP)))
    free, need = shutil.disk_usage(os.getcwd()).free, int(size * SPACE)
    if free < need:
        return "The game's files need %.1f GB here, and only %.1f GB is free." % (need / 1e9, free / 1e9)
    return None


class SetupWindow:
    """`need` is the (iso, dat) pair the program waits for, or None to stay open until closed."""
    def __init__(self, title, need=None, path=""):
        import tkinter as tk
        from tkinter import ttk
        try:        # sharp text on Windows with display scaling
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (ImportError, AttributeError, OSError):
            pass
        self.need, self.done = need, False
        self.running, self.stopping, self.proc = False, False, None
        self.lock, self.queue, self.output = threading.Lock(), [], ""
        self.root = tk.Tk()
        self.root.title(title)
        self.root.resizable(False, False)
        toolrun.set_icon(self.root)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        box = ttk.Frame(self.root, padding=16)
        box.pack(fill="both", expand=True)
        ttk.Label(box, wraplength=560, justify="left", text=(
            "This program reads the game's files from your own copy of the disc. Choose your disc "
            "image (.iso) of Let's Make a Soccer Team! and it copies them out. You only do this "
            "once. The image itself isn't changed.")).pack(anchor="w")
        ttk.Label(box, wraplength=560, justify="left", text="The files go into %s and need about "
                  "7 GB." % os.getcwd()).pack(anchor="w", pady=(8, 12))
        row = ttk.Frame(box)
        row.pack(fill="x")
        ttk.Label(row, text="Disc image").pack(side="left")
        self.path = tk.StringVar(value=path)
        self.entry = ttk.Entry(row, textvariable=self.path, width=54)
        self.entry.pack(side="left", fill="x", expand=True, padx=8)
        self.browse = ttk.Button(row, text="Choose...", command=self.choose)
        self.browse.pack(side="left")
        self.bar = ttk.Progressbar(box, maximum=1.0)
        self.bar.pack(fill="x", pady=(16, 4))
        self.message = tk.StringVar(value="Ready.")
        ttk.Label(box, textvariable=self.message, wraplength=560, justify="left").pack(anchor="w")
        buttons = ttk.Frame(box)
        buttons.pack(anchor="e", pady=(12, 0))
        self.start_button = ttk.Button(buttons, text="Copy the files", command=self.start)
        self.start_button.pack(side="left", padx=8)
        self.close_button = ttk.Button(buttons, text="Close", command=self.close)
        self.close_button.pack(side="left")
        self.root.bind("<Return>", lambda e: self.start())
        self.entry.focus_set()

    def choose(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(parent=self.root, title="Your disc image", filetypes=[
            ("Disc image", "*.iso"), ("All files", "*.*")])
        if path:
            self.path.set(path)

    def busy(self, on):
        self.running = on
        for w in (self.start_button, self.browse, self.entry):
            w.configure(state="disabled" if on else "normal")
        self.close_button.configure(text="Stop" if on else "Close")

    def start(self):
        if self.running:
            return
        path = os.path.abspath(self.path.get().strip().strip('"')) if self.path.get().strip() else ""
        why = problem(path)
        if why:
            self.message.set(why)
            return
        size = os.path.getsize(path)
        self.release = next(i for i, r in enumerate(REDUMP) if r["size"] == size)
        iso, dat = REDUMP[self.release]["dirs"]
        try:
            os.makedirs(iso, exist_ok=True)
            self.marker = os.path.join(iso, MARKER)
            self.was_marked = os.path.exists(self.marker)
            with open(self.marker, "w", encoding="utf-8") as f:
                f.write("discsetup.py is copying the game's files, or was stopped before the end.\n")
        except OSError as e:
            self.message.set("Can't write here: %s. Move the program to a folder of your own." % e)
            return
        self.progress, self.output, self.stopping = Progress(), "", False
        self.busy(True)

        def show(text):
            with self.lock:
                self.queue.append(text)

        def started(proc):
            self.proc = proc
            if self.stopping:
                proc.terminate()

        def work():
            try:
                code = toolrun.run(["extract_disc.py", "all", path, iso, dat], show, started)
            except OSError as e:
                show("\n%s\n" % e)
                code = 1
            show(code)

        threading.Thread(target=work, daemon=True).start()
        self.poll()

    def poll(self):
        with self.lock:
            chunks, self.queue = self.queue, []
        for c in chunks:
            if isinstance(c, int):
                self.finished(c)
                return
            self.output = (self.output + c)[-4000:]
            self.progress.feed(c)
        self.bar["value"] = self.progress.total()
        self.message.set("Step %d of 4: %s (%d%%)" % (
            self.progress.step + 1, STEPS[self.progress.step][0], self.progress.part * 100))
        self.root.after(100, self.poll)

    def finished(self, code):
        self.busy(False)
        self.proc = None
        if self.stopping:
            self.root.destroy()
            return
        if code:
            self.bar["value"] = 0
            if "Does not match the Redump dump" in self.output:
                self.message.set("This image has the right size but not the right contents: it is "
                                 "damaged or already patched. Use an untouched dump of your disc.")
                self.unmark_untouched()
            else:
                last = [x for x in re.split(r"[\r\n]+", self.output) if x.strip()]
                self.message.set("It didn't work: %s" % (last[-1] if last else "no reason given"))
            return
        os.remove(self.marker)
        self.bar["value"] = 1.0
        if self.need and ready(*self.need):
            self.done = True
            self.root.destroy()
        elif self.need:
            self.message.set("The %s files are here. This program also needs the %s disc." % (
                RELEASES[self.release],
                next(n for n, r in zip(RELEASES, REDUMP) if r["dirs"] == self.need)))
        else:
            self.message.set("Done: the %s files are here." % RELEASES[self.release])

    def unmark_untouched(self):
        """The check failed before a file was copied: leave the folder as it was, which may
        be incomplete from an earlier try."""
        if self.was_marked:
            return
        folder = os.path.dirname(self.marker)
        os.remove(self.marker)
        if not os.listdir(folder):
            os.rmdir(folder)

    def close(self):
        if not self.running:
            self.root.destroy()
            return
        from tkinter import messagebox
        if messagebox.askyesno("Stop copying?", "The files aren't all here yet. Stop and close? "
                               "Next time it goes on from there.", parent=self.root):
            if not self.running:            # it ended while the question was open
                return
            self.stopping = True
            if self.proc:
                self.proc.terminate()

    def run(self):
        """True once the files the program needs are here."""
        self.root.mainloop()
        return self.done


def ensure(title, iso, dat):
    """Whether a program can go on: the game's files are here, or the window has just put
    them here. Only for the folders extract_disc.py fills by default."""
    return ready(iso, dat) or SetupWindow(title, (iso, dat)).run()


def main(argv):
    if argv[1:2] == ["open"] and len(argv) <= 3:
        SetupWindow("LMAST disc setup", path=argv[2] if len(argv) == 3 else "").run()
        return 0
    if argv[1:] == ["status"]:
        for name, r in zip(RELEASES, REDUMP):
            print("%-9s %s: %s" % (name, "/, ".join(r["dirs"]) + "/",
                                   "here" if ready(*r["dirs"]) else "not here, or not complete"))
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
