// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Nexxus Drako Multimedia
//
// Apply the names that `python SRC/snr2.py ghidra <REL> <outdir>` writes to
// a program imported from the matching .img (raw binary, base 0, language
// r5900:LE:32:default). Run it as a pre-script so the functions it creates
// seed the analysis:
//
//   analyzeHeadless <project dir> <project> -import <outdir>/NAME.img \
//       -loader BinaryLoader -loader-baseAddr 0x0 \
//       -processor r5900:LE:32:default \
//       -scriptPath SRC/ghidra -preScript ApplySnr2.java <outdir>/NAME.tsv
//
// Each line of the table is: kind, hex address, name, note (tab separated).
//   stub   an import (jr $ra; nop), made a function so calls show its name
//   func   a code address (a vtable method or a type-info function)
//   label  a data or code label (an export, a vtable)
// See DOC/GHIDRA.md and DOC/SNR2_FORMAT.md.
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.List;

import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.CodeUnit;
import ghidra.program.model.listing.Function;
import ghidra.program.model.symbol.SourceType;

public class ApplySnr2 extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 1) {
            printerr("usage: ApplySnr2.java <name table .tsv>");
            return;
        }
        List<String> lines = Files.readAllLines(Paths.get(args[0]), StandardCharsets.UTF_8);
        int funcs = 0, labels = 0, stubs = 0, failed = 0;
        for (String line : lines) {
            if (line.isEmpty() || line.startsWith("#")) {
                continue;
            }
            String[] f = line.split("\t", -1);
            if (f.length < 3) {
                continue;
            }
            Address a = toAddr(Long.decode(f[1]));
            String name = f[2];
            String note = f.length > 3 ? f[3] : "";
            try {
                if (f[0].equals("label")) {
                    createLabel(a, name, true);
                    labels++;
                } else {
                    disassemble(a);
                    Function fn = getFunctionAt(a);
                    if (fn == null) {
                        fn = createFunction(a, name);
                    } else {
                        fn.setName(name, SourceType.USER_DEFINED);
                    }
                    if (fn == null) {
                        failed++;
                        continue;
                    }
                    if (!note.isEmpty()) {
                        setPlateComment(a, note);
                    }
                    if (f[0].equals("stub")) {
                        stubs++;
                    } else {
                        funcs++;
                    }
                }
            } catch (Exception e) {
                failed++;
                println("skipped " + line + ": " + e.getMessage());
            }
        }
        println("ApplySnr2: " + stubs + " stubs, " + funcs + " functions, " + labels
                + " labels, " + failed + " skipped");
    }
}
