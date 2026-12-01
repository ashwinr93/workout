// Loaded into every Node process Claude's sessions run in this project (NODE_OPTIONS in
// .claude/settings.local.json), so a one-off Playwright script is as silent as the test scripts:
// whenever any copy of Playwright loads, quiet.mjs makes its browsers start muted.
import { registerHooks } from "node:module";
import fs from "node:fs";
import { fileURLToPath } from "node:url";

const quiet = fileURLToPath(new URL("./quiet.mjs", import.meta.url));
registerHooks({
  load(url, context, next) {
    const loaded = next(url, context);
    if (!/\/playwright-core\/index\.js$/.test(url)) return loaded;
    const source = loaded.source != null ? String(loaded.source) : fs.readFileSync(fileURLToPath(url), "utf8");
    return { ...loaded, format: loaded.format || "commonjs", source: source +
      `\n;try { require(${JSON.stringify(quiet)}).quietPlaywright(module.exports); } catch (e) { console.error("quiet.mjs couldn't mute Playwright:", e.message); }\n` };
  },
});
