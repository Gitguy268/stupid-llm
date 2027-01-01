// Copies the pinned engine from node_modules into site/vendor. Run after `npm ci`.
import { cpSync } from "node:fs";
const nm = "node_modules/@wllama", out = "site/vendor";
cpSync(`${nm}/wllama/esm/index.min.js`, `${out}/wllama.js`);
cpSync(`${nm}/wllama/esm/wasm/wllama.wasm`, `${out}/wllama.wasm`);
cpSync(`${nm}/wllama-compat/wasm/wllama.wasm`, `${out}/wllama-compat.wasm`); // the build Safari needs
