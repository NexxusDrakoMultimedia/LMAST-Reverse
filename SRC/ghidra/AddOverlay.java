// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Nexxus Drako Multimedia
//
// Add an overlay, linked at its load address by
// `python SRC/snr2.py ghidra <REL> <outdir> --sles SLES --base <hex>`, to a
// program imported from SLES_541.51, then apply the overlay's names with
// ApplySnr2.java (which must sit in the same script folder). Run it as a
// pre-script after the executable's own names, so the analysis that follows
// covers both and the overlay's calls into the executable land on its code:
//
//   analyzeHeadless <project dir> <project> -import ISO/SLES_541.51 \
//       -processor r5900:LE:32:default -scriptPath SRC/ghidra \
//       -preScript ApplySnr2.java <outdir>/SLES_541.51.tsv \
//       -preScript AddOverlay.java <outdir>/GAMEPRG.img 0xc75000 <outdir>/GAMEPRG.tsv
//
// The block is named after the image file and is readable, writable and
// executable, as the heap block the game loads it into is.
// See DOC/GHIDRA.md and DOC/SNR2_FORMAT.md.
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;

import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.mem.Memory;
import ghidra.program.model.mem.MemoryBlock;

public class AddOverlay extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 3) {
            printerr("usage: AddOverlay.java <image .img> <hex load address> <name table .tsv>");
            return;
        }
        File img = new File(args[0]);
        Address at = toAddr(Long.decode(args[1]));
        String name = img.getName().replaceFirst("\\.img$", "");
        Memory mem = currentProgram.getMemory();
        MemoryBlock block;
        try (InputStream in = new FileInputStream(img)) {
            block = mem.createInitializedBlock(name, at, in, img.length(), monitor, false);
        }
        block.setRead(true);
        block.setWrite(true);
        block.setExecute(true);
        println("AddOverlay: " + name + " at " + block.getStart() + "-" + block.getEnd());
        runScript("ApplySnr2.java", new String[] { args[2] });
    }
}
