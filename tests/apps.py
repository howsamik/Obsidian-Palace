#!/usr/bin/env python3
"""The tests of what is new for ChatGPT, Codex and Antigravity. They run on Windows, macOS and Linux, need Python and Node.js, no network,
and touch nothing outside a temporary folder:   python tests/apps.py        The people in them are made up."""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
ROOT = pathlib.Path(__file__).resolve().parents[1]; T = pathlib.Path(tempfile.mkdtemp()); good = bad = 0
GUIDE, UPDATE = ROOT / "skills/obsidian-initiate/scripts/guide.py", ROOT / "skills/obsidian-update/scripts/update.py"
# as a plain Windows shell gives it to a program: no UTF-8 by default, one shared temporary folder, no chat's mark
ENV = {k: v for k, v in os.environ.items() if k not in ("CODEX_THREAD_ID", "ANTIGRAVITY_CONVERSATION_ID", "CLAUDE_CODE_SESSION_ID", "PYTHONUTF8", "PYTHONIOENCODING")}
ENV.update(TMPDIR=str(T), TEMP=str(T), TMP=str(T), PYTHONDONTWRITEBYTECODE="1")
if os.name != "nt": ENV.update(PYTHONUTF8="0", PYTHONIOENCODING="cp1250", HOME=str(T))
def ok(name, yes, got=""):
    global good, bad
    print(("  ok   " if yes else "  FAIL ") + name + ("" if yes else f"\n       got: {str(got)[:400]!r}")); good += bool(yes); bad += not yes
def run(*a, text=None, cwd=None, **env):
    r = subprocess.run([sys.executable if str(a[0]).endswith(".py") else a[0], *([str(a[0])] if str(a[0]).endswith(".py") else []), *map(str, a[1:])], input=None if text is None else text.encode(), capture_output=True, cwd=cwd, env={**ENV, **env}, timeout=120, **({} if text is not None else {"stdin": subprocess.DEVNULL}))
    return (r.stdout.decode("utf-8", "replace") + (r.stderr.decode("utf-8", "replace") if r.returncode else "")).replace("\r\n", "\n").strip()

print("== 1 manifests and files")
V = [json.loads((ROOT / f).read_text(encoding="utf-8")) for f in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".antigravity-plugin/plugin.json")]; rel = re.search(r"(?m)^release: *(\S+)", (ROOT / "Obsidian Palace/Level 0 - Router/ROUTER.md").read_text(encoding="utf-8"))[1]
ok("the three manifests and the palace carry one number", {v["version"] for v in V} == {rel} and len({v["name"] for v in V}) == 1, [v["version"] for v in V] + [rel])
ok("Antigravity's manifest holds only what its schema knows", set(V[2]) <= {"$schema", "name", "displayName", "version", "description", "logo", "author", "homepage", "repository", "license", "keywords", "suggestedPrompts"})
ok("every file that a manifest names is there", all((ROOT / f).is_file() for f in (V[0]["icon"], V[1]["interface"]["logo"], V[1]["interface"]["composerIcon"], V[2]["logo"])))
crlf = [f.name for f in ROOT.rglob("*") if f.is_file() and ".git" not in f.parts and f.suffix in (".md", ".py", ".js", ".mjs", ".css", ".json", ".txt", ".sh") and b"\r\n" in f.read_bytes()]; ok("no file was given Windows line endings on its way here", not crlf, crlf[:5])

print("== 2 a palace for every app")
name = "Žofia Kováčová"; (T / "Moje dokumenty").mkdir(); x = run(GUIDE, "new", "--name", name, "--out", T / "Moje dokumenty"); P = T / "Moje dokumenty" / "Obsidian Palace"; L0 = P / "Level 0 - Router"
ok("it is written, with a name that has accents, into a folder with a space", name in x and P.is_dir(), x); ok("its check says OK", run(L0 / "vault_check.py").splitlines()[-1:][0].startswith("OK"), run(L0 / "vault_check.py"))
A = (P / "AGENTS.md").read_text(encoding="utf-8"); ok("AGENTS.md names the owner", f"the Operator is {name}" in A and "[user]" not in A)
I = run(GUIDE, "instructions", "--name", name); gate = next(l for l in I.split("\n") if l.startswith("Security gate.")); ok("the security gate is word for word the same as in Claude", gate in A)
ok("the first start works and does not take AGENTS.md for a note", name in run(L0 / "vault_read.py", "start") and "AGENTS" not in run(L0 / "vault_read.py", "find", "Operator"), run(L0 / "vault_read.py", "find", "Operator"))
f = T / "text.txt"; body = "Čučoriedky, žemľa a “úvodzovky” → všetko ostáva.\nWhy: skúška diakritiky.\n"
f.write_bytes(b"\xef\xbb\xbf" + body.replace("\n", "\r\n").encode()); x = run(L0 / "vault_do.py", "entry", "Decisions", "Skúška — žltý kôň", "--from", f); D = (P / "Level 1 - Topics/Decisions.md").read_bytes()
ok("a text from a file keeps its accents, whatever the system", "Čučoriedky, žemľa a “úvodzovky” → všetko ostáva.".encode() in D and "Skúška — žltý kôň".encode() in D, x); ok("and the note keeps its line endings", b"\r\n" not in D); ok("the reply's icon can be printed", "Icon for the reply" in x and "🧾" in x, x)

print("== 3 the passphrase outside Claude")
S, PH, chat = L0 / "SECURITY.md", "Sova na streche, líška pri bráne", dict(CODEX_THREAD_ID="chat-one"); other = dict(CODEX_THREAD_ID="chat-two")
lock = run(L0 / "sec_check.py", "set", text=PH); (T / "lock.txt").write_text(lock, encoding="utf-8"); ok("a lock is made", lock.startswith("lock="), lock); ok("and set from a file", "The passphrase is set" in run(L0 / "vault_lock.py", "set", "--from", T / "lock.txt")); ok("the check says OK", run(L0 / "vault_check.py").startswith("OK"))
ok("a line is locked", "Locked in Identity" in run(L0 / "vault_lock.py", "add", "Identity", "kľúč", text="Kľúč je pod modrým kvetináčom.")); node = shutil.which("node")
if node:
    js = lambda f_, *a: run(node, "-e", "require(process.argv[1]);const[,,f,...a]=process.argv;Promise.resolve(globalThis.opalLock[f](...a)).then(x=>console.log(x))", ROOT / "art/lock.js", f_, *a)
    q = run(L0 / "sec_check.py", "ask", S, **chat); y = js("open", "sova na streche liska pri brane", q); (T / "say.txt").write_text("Open the palace: " + y, encoding="utf-8")
    ok("another chat cannot use the answer", "not waiting" in run(L0 / "sec_check.py", "open", S, "--from", T / "say.txt", **other)); ok("the chat that asked can", run(L0 / "sec_check.py", "open", S, "--from", T / "say.txt", **chat) == "PASS")
    ok("its PASS opens the line there", "pod modrým kvetináčom" in run(L0 / "vault_lock.py", "read", **chat)); ok("and in no other chat", "NOT DONE" in run(L0 / "vault_lock.py", "read", **other)); ok("nor without a chat's mark", "NOT DONE" in run(L0 / "vault_lock.py", "read"))
x = run(L0 / "sec_check.py", S, text=PH); ok("where the app names no chat, a PASS is short and says so", x.startswith("PASS, for 15 minutes"), x)
sys.path.insert(0, str(L0)); import sec_check as C
C.getpass.getpass = lambda *_: "SOVA na streche! Líška pri bráne."; import contextlib, io
q = run(L0 / "sec_check.py", "ask", S, **chat); o = io.StringIO()
with contextlib.redirect_stdout(o): C.main(["answer", q])
ok("the person's own terminal gives the same answer as the window", run(L0 / "sec_check.py", "open", S, text=o.getvalue(), **chat) == "PASS", o.getvalue()); ok("without the words in it", "sova" not in o.getvalue().lower())
C.getpass.getpass = lambda *_: "something else, twenty letters"
try: C.main(["answer", q]); x = ""
except SystemExit as e: x = str(e)
ok("other words print nothing for the chat", "Nothing was printed" in x, x)

print("== 4 cards in ChatGPT and Codex")
W = T / "viz"
for c in "welcome desktop folder project chat lamps passphrase ready ramparts done newkey".split():
    x = run(GUIDE, "card", c, "--to", W, "--name", name, "--place", "C:\\Users\\Žofia\\Documents", CODEX_THREAD_ID="t"); m = re.search("^\ue200visualize\ue202(\\{.*\\})\ue201$", x, re.M); h = pathlib.Path(json.loads(m[1])["path"]).read_text(encoding="utf-8") if m else ""
    shown = re.sub(r"(?s)<(style|script)>.*?</\1>", "", h); ok(f"card {c}", bool(m) and 90000 < len(h.encode()) < 1000000 and "<html" not in h and not re.search(r"(src|href)=\"https?://(?!obsidian\.md)", shown) and h.count("<script>") == h.count("</script>") == 2 and not re.search(r"\bClaude\b", shown), (x[:300], re.findall(r".{30}Claude.{30}", shown)))
ok("a card without a folder says what to give", "--to" in run(GUIDE, "card", "done", CODEX_THREAD_ID="t")); ok("inside Claude nothing changed", run(GUIDE, "card", "done").count("cdn.jsdelivr.net") == 2)
for a in ("codex", "antigravity"): ok(f"the words for {a}", not re.search(r"\bClaude\b(?! Prime)", "".join(run(GUIDE, "text", c, "--app", a) for c in "welcome desktop folder project chat passphrase done open".split())))

print("== 5 the window program for Antigravity")
if node:
    J = json.loads((ROOT / "mcp_config.json").read_text(encoding="utf-8"))["mcpServers"]["window"]; ok("its start is written for every system", J["command"] == "node" and J["args"] == ["${PLUGIN_ROOT}/apps/window.mjs"])
    ask = [("initialize", dict(protocolVersion="2025-11-25", capabilities={}, clientInfo=dict(name="t", version="1"))), ("tools/list", {}), ("resources/read", dict(uri="ui://obsidian-palace/window.html")), ("tools/call", dict(name="palace_card", arguments=dict(card="ready", name=name))), ("tools/call", dict(name="palace_card", arguments=dict(card="update", vault=str(P)))), ("tools/call", dict(name="palace_card", arguments=dict(card="open"))), ("tools/call", dict(name="palace_card", arguments=dict(card="x; rm"))), ("toString", {})]
    r = [json.loads(l) for l in run(node, ROOT / "apps/window.mjs", text="".join(json.dumps(dict(jsonrpc="2.0", id=i, method=m, params=p)) + "\n" for i, (m, p) in enumerate(ask)), PALACE_PYTHON=sys.executable).split("\n")]
    ok("it says hello", r[0]["result"]["serverInfo"]["version"] == rel, r[0]); t = r[1]["result"]["tools"][0]; ok("it offers one tool with a page", t["name"] == "palace_card" and t["_meta"]["ui"]["resourceUri"].startswith("ui://"))
    pg = r[2]["result"]["contents"][0]; ok("the page loads nothing from outside", pg["mimeType"] == "text/html;profile=mcp-app" and not re.search(r"<(script|link|img)[^>]+(src|href)=", pg["text"]) and len(pg["text"]) < 1 << 20)
    ok("a card comes back, with accents", name in r[3]["result"]["structuredContent"]["html"] and name in r[3]["result"]["content"][0]["text"], r[3]); ok("the card for updates too", "up to date" in json.dumps(r[4]), r[4]); ok("a missing value is an error in words", r[5]["result"].get("isError") and "--line" in r[5]["result"]["content"][0]["text"], r[5]); ok("no other card, no other call", r[6]["result"].get("isError") and "error" in r[7], r[6:])
else: print("  (no Node.js here: not tested)")
print("== 6 an update brings the page for other apps")
(P / "AGENTS.md").unlink(); s = (L0 / "ROUTER.md").read_text(encoding="utf-8"); (L0 / "ROUTER.md").write_text(s.replace(f"release: {rel}", "release: 4.1.0"), encoding="utf-8", newline="\n"); (T / "up").mkdir()
x = run(UPDATE, "text", "--vault", P); ok("it is announced", "More than one app" in x and "(yours is 4.1.0)" in x, x); x = run(UPDATE, "make", "--vault", P, "--out", T / "up"); A2 = T / "up" / "AGENTS.md"; ok("and written, with the owner's name", A2.is_file() and A2.read_text(encoding="utf-8") == A, x)
shutil.rmtree(T, ignore_errors=True); print(f"\nok: {good}   FAIL: {bad}"); sys.exit(bool(bad))
