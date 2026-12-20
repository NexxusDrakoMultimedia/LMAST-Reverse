// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Nexxus Drako Multimedia
//
// Write Ghidra's decompilation of every function whose entry lies in
// [start, end) to one text file, each under a "// ===== NAME @ ADDRESS"
// line, and the count at the end. Useful to search a whole class or module
// for a field (grep the output for "+ 0x44)"). Run it as a post-script on a
// project already imported and analysed:
//
//   analyzeHeadless <project dir> <project> -process SLES_541.51 \
//       -noanalysis -readOnly -scriptPath SRC/ghidra \
//       -postScript DecompRange.java <out.c> 0xd32000 0xd3f000
//
// What the decompiler writes is inferred until another source backs it.
// See DOC/GHIDRA.md.
import java.io.FileWriter;
import java.io.PrintWriter;

import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressSet;
import ghidra.program.model.listing.Function;

public class DecompRange extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length != 3) {
            printerr("usage: DecompRange.java <out file> <hex start> <hex end>");
            return;
        }
        Address start = toAddr(Long.parseLong(args[1].replace("0x", ""), 16));
        Address end = toAddr(Long.parseLong(args[2].replace("0x", ""), 16));
        DecompInterface decomp = new DecompInterface();
        decomp.openProgram(currentProgram);
        int n = 0;
        try (PrintWriter out = new PrintWriter(new FileWriter(args[0]))) {
            for (Function f : currentProgram.getFunctionManager()
                                            .getFunctions(new AddressSet(start, end), true)) {
                if (f.getEntryPoint().compareTo(end) >= 0) {
                    break;
                }
                DecompileResults r = decomp.decompileFunction(f, 120, monitor);
                out.println("// ===== " + f.getName() + " @ " + f.getEntryPoint());
                out.println(r.decompileCompleted() ? r.getDecompiledFunction().getC()
                                                   : "// failed: " + r.getErrorMessage());
                n++;
            }
            out.println("// " + n + " functions");
        }
    }
}
