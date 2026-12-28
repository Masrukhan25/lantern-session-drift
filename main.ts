// Sandbox entrypoint: copy the bind file to the output directory.
// Runs offline with no secrets; nothing else here is scored.
import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(import.meta.dirname, "PREDICTED.json"), join(outDir, "PREDICTED.json"));
console.log("lantern-session-drift: PREDICTED.json copied to", outDir);
