// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Nexxus Drako Multimedia
//
// Write Ghidra's decompilation of the functions that hold the given
// addresses to one text file, each under a "// ===== NAME @ ADDRESS" line.
// Run it as a post-script on a project already imported and analysed, so it
// changes nothing:
//
//   analyzeHeadless <project dir> <project> -process SLES_541.51 \
//       -noanalysis -readOnly -scriptPath SRC/ghidra \
//       -postScript Decomp.java <out.c> 0xcb8fa0 0xcaa3e0
//
// The addresses are the program's: in the executable's program with
// GAMEPRG.REL at 0xc75000, an overlay offset plus 0xc75000. What the
// decompiler writes is inferred until another source backs it.
// See DOC/GHIDRA.md.
import java.io.FileWriter;
import java.io.PrintWriter;

import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;

public class Decomp extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 2) {
            printerr("usage: Decomp.java <out file> <hex address> ...");
            return;
        }
        DecompInterface decomp = new DecompInterface();
        decomp.openProgram(currentProgram);
        try (PrintWriter out = new PrintWriter(new FileWriter(args[0]))) {
            for (int i = 1; i < args.length; i++) {
                Function f = getFunctionContaining(toAddr(Long.parseLong(args[i].replace("0x", ""), 16)));
                if (f == null) {
                    out.println("// no function at " + args[i]);
                    continue;
                }
                DecompileResults r = decomp.decompileFunction(f, 180, monitor);
                out.println("// ===== " + f.getName() + " @ " + f.getEntryPoint());
                out.println(r.decompileCompleted() ? r.getDecompiledFunction().getC()
                                                   : "// failed: " + r.getErrorMessage());
            }
        }
    }
}
