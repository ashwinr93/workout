// The modules the app's player may load (player.mjs and everything it imports, at once or later), for app.js to map
// each to its release-stamped URL before importing player.mjs (CLAUDE.md, Releases). Every module of this folder is
// listed, so one added later is covered as soon as this is re-run; player.mjs's stats().unstamped names any it missed.
//   node design/anatomy/tools/player-files.mjs > design/anatomy/player-files.json
import { readdirSync } from "fs";
const dir = new URL("../", import.meta.url);
console.log(JSON.stringify(readdirSync(dir).filter((f) => f.endsWith(".mjs")).sort()));
