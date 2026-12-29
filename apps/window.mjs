#!/usr/bin/env node
/* The windows of Obsidian Palace for Antigravity. A small local program without any dependency: Antigravity starts it, and it speaks MCP
   (Model Context Protocol, the standard for giving an AI tools) over standard input and output. It has one tool, palace_card. The tool lets the
   plugin's own Python scripts write a card, and hands it over with the page that draws it (MCP Apps, a part of that standard).
   It opens no connection, keeps nothing, and never sees a passphrase: the words stay in the page, which sends only a finished lock or an answer. */
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { createInterface } from "node:readline";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), ".."), read = p => readFileSync(join(ROOT, p), "utf8");
const VERSION = JSON.parse(read(".claude-plugin/plugin.json")).version, PAGE = "ui://obsidian-palace/window.html";
const GUIDE = join(ROOT, "skills/obsidian-initiate/scripts/guide.py"), UPDATE = join(ROOT, "skills/obsidian-update/scripts/update.py");
const CARDS = ["welcome", "desktop", "folder", "project", "chat", "lamps", "passphrase", "ready", "ramparts", "done", "open", "newkey", "update"];
const TOOL = {
  name: "palace_card", title: "Obsidian Palace",
  description: "Shows one picture or window of Obsidian Palace in the chat. Use it only while a skill of the plugin Obsidian Palace asks for a card, with the values that the skill names. The person answers with the buttons in it: their answer comes as the next message. After the call write at most two short sentences, and wait.",
  inputSchema: { type: "object", required: ["card"], properties: {
    card: { type: "string", enum: CARDS },
    name: { type: "string", description: "The person's name, as soon as it is known" },
    place: { type: "string", description: "card folder: the folder that is proposed" },
    line: { type: "string", description: "card open: the whole line that `sec_check.py ask` printed, copied exactly" },
    why: { type: "string", description: "card open: what waits for the passphrase, in a few words" },
    vault: { type: "string", description: "card update: the full path of the palace's folder" },
    lang: { type: "string", description: "Two letters, when the person does not write English" } } },
  annotations: { readOnlyHint: true, openWorldHint: false },
  _meta: { ui: { resourceUri: PAGE }, "ui/resourceUri": PAGE }
};

/* Python 3 has another name on each system */
let python;
function findPython() {
  for (const c of [[process.env.PALACE_PYTHON], ["python3"], ["python"], ["py", "-3"]]) {
    if (!c[0]) continue;
    const r = spawnSync(c[0], [...c.slice(1), "-c", "import sys; print(sys.version_info >= (3, 9))"], { encoding: "utf8", windowsHide: true, timeout: 15000 });
    if (r.status === 0 && r.stdout.trim() === "True") return c;
  }
}
function py(script, args) {
  python ??= findPython();
  if (!python) return { bad: "Python 3.9 or newer was not found on this computer. The palace's tools need it: python.org/downloads. Until it is there, use words instead of pictures." };
  const r = spawnSync(python[0], [...python.slice(1), "-B", script, ...args], { encoding: "utf8", windowsHide: true, timeout: 60000, maxBuffer: 1 << 24, env: { ...process.env, ANTIGRAVITY_CONVERSATION_ID: "", PYTHONUTF8: "1" } });
  const out = (r.stdout || "").replace(/\r\n/g, "\n").trim();
  return r.status === 0 ? { out } : { bad: out || (r.stderr || "").trim().split("\n").pop() || "the script did not run" };
}
function card(a) {
  if (!CARDS.includes(a.card)) return { bad: "the cards are " + CARDS.join(", ") };
  const update = a.card === "update", keys = update ? ["vault", "name", "lang"] : ["name", "place", "line", "why", "lang"];
  if (update && !a.vault) return { bad: "the card update needs vault, the palace's folder." };
  const more = keys.flatMap(k => typeof a[k] === "string" && a[k].trim() ? ["--" + k, a[k]] : []);
  return both(k => py(update ? UPDATE : GUIDE, update ? [k, "--app", "antigravity", ...more] : [k, a.card, "--app", "antigravity", ...more]));
}
function both(run) { const h = run("card"); if (h.bad) return h; const t = run("text"); return { html: h.out, text: t.out || "" }; }

/* the page: the bridge to the app, the drawing and the lock, all in one file, because the app lets a page load nothing from outside */
const inline = s => s.replace(/<\/script/gi, "<\\/script");
let page;
const makePage = () => page ??= `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Obsidian Palace</title>
<style>html,body{margin:0;padding:0;background:transparent}#wait{font:14px/1.5 system-ui,sans-serif;opacity:.6;padding:12px}${read("art/obsidian.css")}</style></head>
<body><div id="root"><div id="wait">…</div></div>
<script>window.palaceApp="Antigravity";window.palaceVersion=${JSON.stringify(VERSION)}</script>
<script>${inline(read("art/lock.js"))}</script>
<script type="text/plain" id="art">${inline(read("art/obsidian.js"))}</script>
<script>${inline(read("apps/bridge.js"))}</script></body></html>`;

const META = { ui: { prefersBorder: false }, "com.google.antigravity/ui": { scrollable: false } };
const answers = {
  initialize: p => ({ protocolVersion: p?.protocolVersion || "2025-06-18", capabilities: { tools: {}, resources: {} }, serverInfo: { name: "obsidian-palace", title: "Obsidian Palace", version: VERSION } }),
  ping: () => ({}),
  "tools/list": () => ({ tools: [TOOL] }),
  "resources/list": () => ({ resources: [{ uri: PAGE, name: "Obsidian Palace window", mimeType: "text/html;profile=mcp-app", _meta: META }] }),
  "resources/templates/list": () => ({ resourceTemplates: [] }),
  "resources/read": p => { if (p?.uri !== PAGE) throw Object.assign(Error("no such resource"), { code: -32002 }); return { contents: [{ uri: PAGE, mimeType: "text/html;profile=mcp-app", text: makePage(), _meta: META }] }; },
  "tools/call": p => {
    if (p?.name !== TOOL.name) throw Object.assign(Error("no such tool"), { code: -32602 });
    const r = card(p.arguments || {});
    if (r.bad) return { isError: true, content: [{ type: "text", text: r.bad.startsWith("NOT DONE") ? r.bad : "NOT DONE: " + r.bad }] };
    return { content: [{ type: "text", text: "The card is shown to the person. Wait for their answer. In words it says:\n\n" + r.text }], structuredContent: { html: r.html } };
  }
};
const say = m => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...m }) + "\n");
createInterface({ input: process.stdin }).on("line", l => {
  if (!l.trim()) return;
  let m; try { m = JSON.parse(l); } catch { return say({ id: null, error: { code: -32700, message: "not JSON" } }); }
  if (m.id === undefined || !m.method) return;                       // a notification, or an answer
  const f = Object.hasOwn(answers, m.method) ? answers[m.method] : null;
  if (!f) return say({ id: m.id, error: { code: -32601, message: "not known: " + m.method } });
  try { say({ id: m.id, result: f(m.params) }); } catch (x) { say({ id: m.id, error: { code: x.code || -32603, message: String(x.message || x) } }); }
});   // it ends by itself when the app closes its input
