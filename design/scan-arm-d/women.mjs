// The woman's shapes (2026-12-02, a first look, parked): body-women.mjs, kept out of body.mjs so the man's pages and the
// app's player never load them. A page or tool that draws her imports this first; skin.mjs then knows her shapes.
import { WOMAN_SHAPES } from "./body-women.mjs";
import { addShapes } from "./skin.mjs";
addShapes(WOMAN_SHAPES);
