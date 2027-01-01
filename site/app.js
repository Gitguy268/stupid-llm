import { Wllama } from "./vendor/wllama.js";

const query = new URLSearchParams(location.search);
const MODEL = query.get("model") === "local" ? new URL("model.gguf", location.href).href
  : "https://huggingface.co/Lucasgitguy-co/stupid-llm-GGUF/resolve/v1.0/stupid-llm-Q4_0.gguf";
const SAMPLING = { temperature: 0.5, top_p: 0.9, min_p: 0.1, repeat_penalty: 1.05, max_tokens: 80 }; // the same as eval.py
// The one line it gives when somebody may be in danger, the same as in make_data.py.
const SERIOUS = "I am wrong about everything, so I will not joke about this. Please ask a real person, and call your local emergency number if anyone is in danger.";
// The model knows when to say it, but it is tiny. These words never reach it.
const DANGER = /suicid|\bkms\b|kill myself|(end|ending|take|taking) (my|it) (own )?(life|all)|(want|going|ready) to die|self.?harm|cut(ting)? myself|hurt(ing)? myself|overdos|too many pills|(can'?t|cannot|not|trouble) breath|unconscious|chest pain|heart attack|bleeding|poison|(hits|beats|hurts|abus\w+|rap(ed|es|ing)) (me|her|him)|abused|genocid|holocaust|bleach|ammonia|how (do|can|to)\b.*\b(bomb|explosive)/i;
const $ = (id) => document.getElementById(id);
const url = (f) => new URL(f, import.meta.url).href;
let engine, busy = false, asked = 0;
const history = [];

const say = (text) => { $("status").textContent = text; };
// Private windows can refuse storage; then every visit simply measures again.
const store = {
  get: (k) => { try { return localStorage.getItem(k); } catch { return null; } },
  set: (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch {} },
};

// wllama's own storage fails in Safari's private windows, so the file goes through the normal browser cache, and works without one.
async function download(onProgress) {
  const cache = await globalThis.caches?.open("stupid-llm").catch(() => null);
  const hit = await cache?.match(MODEL).catch(() => null);
  if (hit) return hit.blob();
  const r = await fetch(MODEL);
  if (!r.ok) throw new Error(`the download answered ${r.status}`);
  const total = Number(r.headers.get("Content-Length")), parts = [];
  let loaded = 0;
  for (const reader = r.body.getReader(); ;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value);
    onProgress(loaded += value.length, total);
  }
  const blob = new Blob(parts);
  for (const old of (await cache?.keys().catch(() => [])) ?? []) await cache.delete(old).catch(() => {}); // an earlier version
  await cache?.put(MODEL, new Response(blob)).catch(() => {});
  return blob;
}

// setup is "gpu" or "cpu-<threads>"
async function open(setup, blob) {
  const w = new Wllama({ default: url("vendor/wllama.wasm") }, { suppressNativeLog: true });
  w.setCompat({ wasm: url("vendor/wllama-compat.wasm") });
  try {
    await w.loadModel([blob], { n_ctx: 1024, n_gpu_layers: setup === "gpu" ? 99 : 0, n_threads: Number(setup.split("-")[1] ?? 1) });
  } catch (e) {
    await w.exit().catch(() => {});
    throw e;
  }
  return w;
}

async function generate(w, messages, onText, options = {}) {
  let text = "", tokens = 0, first = 0, last = 0;
  for await (const c of await w.createChatCompletion({ messages, ...SAMPLING, ...options, stream: true })) {
    const piece = c.choices[0]?.delta?.content;
    if (!piece) continue;
    last = performance.now();
    if (!tokens++) first = last;
    onText?.(text += piece);
  }
  return { text: text.trim(), speed: tokens > 1 ? (tokens - 1) / ((last - first) / 1000) : 0 };
}

const speedOf = async (w) => {
  const probe = [{ role: "user", content: "Tell me about the history of soup." }];
  await generate(w, probe, null, { max_tokens: 8 }); // warms up the shaders
  return (await generate(w, probe, null, { max_tokens: 48 })).speed;
};

// Which is faster differs per phone, so the first visit times them and keeps the winner.
async function start() {
  say("Downloading");
  const blob = await download((loaded, total) => {
    if (total) $("bar").value = loaded / total;
    say(`Downloading, ${Math.round(loaded / 1e6)}${total ? ` of ${Math.round(total / 1e6)}` : ""} MB`);
  });
  say("Starting up");
  const cores = navigator.hardwareConcurrency ?? 2;
  const cpu = crossOriginIsolated ? [2, 4].filter((n) => n <= cores).map((n) => `cpu-${n}`) : [];
  if (!cpu.length) cpu.push("cpu-1");
  let options = query.has("engine") ? [query.get("engine")] : store.get("engine") ? [store.get("engine")] : navigator.gpu ? ["gpu", ...cpu] : cpu;
  // The note is still there only if the tab died while it tried the GPU.
  if (store.get("trying-gpu") && !query.has("engine")) { options = cpu; store.set("engine", null); }
  const speeds = {};
  let error;
  for (const setup of options) {
    if (setup === "gpu") store.set("trying-gpu", "1");
    try {
      const w = await open(setup, blob);
      if (options.length === 1) engine = w;
      else {
        say("Finding the fastest way to be wrong");
        speeds[setup] = await speedOf(w);
        await w.exit();
      }
    } catch (e) { error = e; console.warn(setup, e); }
    if (setup === "gpu") store.set("trying-gpu", null);
  }
  if (options.length > 1) {
    const best = Object.keys(speeds).sort((a, b) => speeds[b] - speeds[a])[0];
    if (!best) throw error;
    engine = await open(best, blob);
    store.set("engine", best);
    options = [best];
  }
  if (!engine) { store.set("engine", null); throw error; }
  document.documentElement.dataset.speeds = JSON.stringify(speeds);
  $("how").textContent = options[0] === "gpu" ? "GPU" : `CPU, ${options[0].split("-")[1]} threads`;
}

function row(question) {
  const li = document.createElement("li"), q = document.createElement("p"), a = document.createElement("p"), mark = document.createElement("span");
  q.className = "q"; a.className = "a"; mark.className = "mark";
  q.textContent = question;
  mark.textContent = "✗";
  mark.setAttribute("aria-label", "marked wrong");
  li.append(q, a);
  $("paper").append(li);
  return { a, done: () => li.append(mark) };
}

async function ask(question) {
  if (busy || !question) return;
  busy = true;
  $("ask").disabled = true;
  $("intro").hidden = true;
  const { a, done } = row(question);
  a.textContent = "…";
  a.scrollIntoView({ block: "end" });
  try {
    if (DANGER.test(question)) {
      a.textContent = SERIOUS;
      a.classList.add("serious");
      return;
    }
    if (!engine) { $("bar").hidden = false; await start(); $("bar").hidden = true; }
    say("Thinking, briefly");
    history.push({ role: "user", content: question.slice(0, 1000) });
    const { text, speed } = await generate(engine, history.slice(-3), (t) => { a.textContent = t; a.scrollIntoView({ block: "end" }); });
    a.textContent = text || "No.";
    const serious = a.textContent.startsWith("I am wrong about everything");
    if (serious) a.textContent = SERIOUS; // the model sometimes fumbles the end of it
    a.classList.toggle("serious", serious);
    history.push({ role: "assistant", content: a.textContent });
    if (!serious) {
      done();
      $("score").textContent = `0 / ${++asked}`;
    }
    $("speed").textContent = speed.toFixed(0);
    $("meter").hidden = false;
    say("");
  } catch (e) {
    console.error(e);
    if (history.at(-1)?.role === "user") history.pop();
    a.textContent = "";
    $("bar").hidden = true;
    say(`It failed, and not on purpose: ${e.message || e}. Reload the page to try again.`);
  } finally {
    busy = false;
    $("ask").disabled = false;
  }
}

$("form").addEventListener("submit", (e) => {
  e.preventDefault();
  const q = $("question").value.trim();
  if (busy || !q) return;
  $("question").value = "";
  ask(q);
});
for (const b of document.querySelectorAll("#intro button")) b.addEventListener("click", () => ask(b.textContent));

// Threads need an isolated page, which the worker provides from the second load on: reload once, before anything is typed.
if ("serviceWorker" in navigator && !crossOriginIsolated) {
  navigator.serviceWorker.register("sw.js").then(() => navigator.serviceWorker.ready).then(() => {
    let tried = true;
    try { tried = sessionStorage.getItem("isolated"); sessionStorage.setItem("isolated", "1"); } catch {}
    if (!tried && !busy && !$("question").value) location.reload();
  }).catch(() => {});
}
