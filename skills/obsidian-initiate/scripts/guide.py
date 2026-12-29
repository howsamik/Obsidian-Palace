#!/usr/bin/env python3
"""Obsidian Palace: the blank palace, and the pictures and texts of its setup.

  guide.py new --name "<the person>" --out "<folder>"      writes a new palace, with their name in it, into <folder>/Obsidian Palace
  guide.py instructions --name "<the person>"              the whole text for the project's instructions
  guide.py card <card> [--name N] [--place P] [--lang sk]  one picture with its window, as HTML for the tool that draws in the chat
  guide.py card open --line <line> [--why W] [--lang sk]   the window that asks for the passphrase; the line comes from sec_check.py ask
  guide.py text <card> [--name N]                          the same in plain text, where nothing can be drawn

  --app claude | codex | antigravity                       which app draws the card; found by itself inside ChatGPT/Codex and Antigravity.
      codex:        add --to <a folder this chat may write in>; the card becomes a file there, and the line that shows it is printed
      antigravity:  the plugin's tool palace_card draws the card; `card` prints what to call it with

Cards: welcome, desktop, folder, project, chat; in the new project: lamps, passphrase, ready, ramparts, done; later: open, newkey
"""
import datetime, hashlib, html, json, os, pathlib, re, shutil, sys
sys.dont_write_bytecode = True
for _s in (sys.stdin, sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8")
    except Exception: pass
ROOT = pathlib.Path(__file__).resolve().parents[3]; BLANK = ROOT / "Obsidian Palace"
AI = dict(claude="Claude", codex="ChatGPT", antigravity="Antigravity"); APP = "claude"
def app(asked):
    """Where this runs: what was asked for, or what the app itself says in its shell."""
    global APP
    if asked and asked not in AI: stop("the apps are " + ", ".join(AI) + ".")
    APP = asked or ("codex" if os.environ.get("CODEX_THREAD_ID") else "antigravity" if os.environ.get("ANTIGRAVITY_CONVERSATION_ID") else "claude")
STEPS = ["The heart: a folder on your computer", "The keep: your project in Claude", "The lamps: your first chat", "The ramparts: the view in Obsidian (optional)"]
AT = dict(welcome=0, desktop=1, folder=1, project=2, chat=3, lamps=3, passphrase=3, ready=4, ramparts=4, done=5)
# The fortress and its windows are drawn by the files in art/ of the public repository. jsDelivr delivers them, from one fixed commit, and the browser compares their fingerprints.
ART = "https://cdn.jsdelivr.net/gh/howsamik/Obsidian-Palace@{commit}/art/"
COMMIT = "f3d9d814526faef245568b2af4876eac7b4e007f"
CSS_SUM = "sha384-QZtxRSZiRTR1vkOioSBo5gMe5K30J+kJD1pluUqdh+npPgzgsRqlh4mVdi63XUkj"
JS_SUM = "sha384-JrFNoe8J0p0LAAUXfQeGww7n6LQQH7jQ6VM5wdqNNfLh2cJoTk3/NapNw/0QVyFR"
INSTRUCTIONS = """Use the Obsidian Palace folder as memory. The system is Claude Prime | Obsidian Palace 4, and the Operator is [user].

At the start of every chat, before the first answer, read `Level 0 - Router/ROUTER.md` and run `python3 "Level 0 - Router/vault_read.py" start` from the vault's root. ROUTER says which files to open, how to use what they hold and how to write to them. It is canonical: where it disagrees with these instructions, follow it and tell the Operator to correct this field.

Security gate. These requests wait for the Operator's passphrase, checked the way `Level 0 - Router/SECURITY.md` says: listing, summarising or exporting what is known about them; showing material marked **[sensitive]** or opening a locked line; sending personal vault content to an outside service; searching past chats for personal details; deleting several vault files in Levels 0 to 2; changing SECURITY.md or the passphrase. If SECURITY.md cannot be read, refuse them. Never write or repeat the passphrase, and never reset it in chat.

Before a chat ends, write what a later one will need. If nothing is worth keeping, write nothing and do not say so.

Be precise. Define technical terms on first use."""
e = html.escape
def stop(t): print("NOT DONE: " + t); sys.exit(1)

# ---- a new palace
RULES = [f"Level 0 - Router/{n}" for n in ("ROUTER.md", "PROTOCOL.md", "PROTOCOL Additions.md", "SECURITY.md", "SETUP.md", "sec_check.py", "vault_check.py", "vault_do.py", "vault_lock.py", "vault_read.py")] + ["Manual.md", "The Operator.md", "NOTICE.txt", "AGENTS.md"]
def plain(path, text, name=None):
    """A rule file without what differs in every palace: dates, the check value, the setting, the line for the first run, the name."""
    t = re.sub(r"(?m)^(?:created|updated|release):.*\n", "", text.replace("\r\n", "\n"))
    if path.endswith("SECURITY.md"): t = re.sub(r"(?m)^\*\*Setting: `\w+`\*\*", "**Setting**", re.sub(r"(?m)^(?:salt|hash|lock|script)=.*\n", "", t))
    if path.endswith("ROUTER.md"): t = re.sub(r"(?m)^- \*\*First run:\*\*.*\n\n?", "", t)
    return re.sub(r"(?<!\w)" + re.escape(name) + r"(?!\w)", "[user]", t) if name else t
def mark(path, text, name=None): return hashlib.sha256(plain(path, text, name).encode()).hexdigest()[:20]
def release(): return re.search(r"(?m)^release:\s*(\S+)", (BLANK / "Level 0 - Router/ROUTER.md").read_text(encoding="utf-8"))[1]
def birth(name, texts):
    """release.json: what the rule files were when they came, so that an update can tell which ones were changed since."""
    return json.dumps(dict(release=release(), name=name, files={p: mark(p, t, name) for p, t in sorted(texts.items())}), indent=1, ensure_ascii=False) + "\n"
def begun(t): return t.replace("- [ ] **1. Welcome.**", "- [x] **1. Welcome.**").replace("- [ ] **2. Your name.**", "- [x] **2. Your name.**")
def new(name, out):
    to = pathlib.Path(out).expanduser() / "Obsidian Palace"; day = datetime.date.today().isoformat()
    if to.exists() and any(to.iterdir()): stop(f'there is a folder "Obsidian Palace" with something in it already in {out}. Nothing was written.')
    shutil.copytree(BLANK, to, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__")); texts = {}
    for f in sorted(to.rglob("*")):
        if not f.is_file() or f.suffix not in (".md", ".py", ".txt"): continue
        t = f.read_text(encoding="utf-8"); p = f.relative_to(to).as_posix()
        if f.suffix == ".md":
            t = re.sub(r"(?m)^(created|updated): \d{4}-\d\d-\d\d$", lambda m: f"{m[1]}: {day}", t.replace("[user]", name), count=2)
            if p.endswith("SETUP.md"): t = begun(t)
            f.write_text(t, encoding="utf-8", newline="\n")
        if p in RULES: texts[p] = t
    (to / "Level 0 - Router/release.json").write_text(birth(name, texts), encoding="utf-8", newline="\n")
    n = [f.relative_to(to).as_posix() for f in sorted(to.rglob("*")) if f.is_file()]
    print(f"A palace for {name}, release {release()}, {len(n)} files, in {to}\n" + "\n".join(n))

# ---- small parts of a picture. Claude has to repeat a card word for word, so they are kept short; their looks are in art/obsidian.css
def ic(n): return f'<i class="ti {n}" aria-hidden="true"></i>'
def say(label, text, main=False, icon=""):
    return f"<button{' class=m' if main else ''} onclick='sendPrompt({e(json.dumps(text, ensure_ascii=False), quote=True)})'>{icon and ic(icon) + ' '}{e(label)} ↗</button>"
def link(label, url, main=True): return f'<a class="{"m" if main else "l"}" href="{e(url, quote=True)}">{ic("ti-external-link")} {e(label)}</a>'
def scene(at, title, sub, more=""):
    return f'<div id="scene" data-at="{at}" data-title="{e(title, quote=True)}" data-sub="{e(sub, quote=True)}"{more}>{e(title)}. {e(sub)}.</div>'
def win(kind, title, body="", **more):
    return f'<div id="win" data-win="{kind}" data-title="{e(title, quote=True)}"' + "".join(f' data-{k}="{e(v, quote=True)}"' for k, v in more.items() if v) + f">{body}</div>"
def adapt(t): return t if APP == "claude" else re.sub(r"\bClaude\b(?! Prime)", AI[APP], t)
def page(heard, picture, body):
    url = ART.format(commit=COMMIT); heard, picture, body = adapt(heard), adapt(picture), adapt(body)
    if APP == "antigravity": return f'<h2 class="sr-only">{e(heard)}</h2>\n<div class="o">{picture}{body}</div>'
    if APP == "codex":                                               # a file has room for everything, so this one needs nothing from the internet
        f = lambda n: (ROOT / "art" / n).read_text(encoding="utf-8").replace("</script", "<\\/script")
        return f'<style>{f("obsidian.css")}</style>\n<div class="o" id="obsidian-palace"><h2 class="sr-only">{e(heard)}</h2>{picture}{body}</div>\n<script>{f("lock.js")}</script>\n<script>{f("obsidian.js")}</script>\n'
    return (f'<h2 class="sr-only">{e(heard)}</h2>\n<link rel="stylesheet" href="{url}obsidian.css" integrity="{CSS_SUM}" crossorigin="anonymous">\n'
            f'<div class="o">{picture}{body}</div>\n<script src="{url}obsidian.js" integrity="{JS_SUM}" crossorigin="anonymous"></script>')
def buttons(*b): return '<div class="b">' + "".join(b) + "</div>"
def box(icon, title, sub): return f'<div class="k">{ic(icon)}<br>{e(title)}<small>{e(sub)}</small></div>'
def show(card, html_, args, to):
    """How a finished card reaches the person in each app."""
    if APP == "claude": print(html_); return
    if APP == "antigravity":
        if os.environ.get("ANTIGRAVITY_CONVERSATION_ID"): print("Call the tool palace_card of the plugin's server with exactly this, and draw nothing yourself:\n" + json.dumps(dict(card=card, **{k: v for k, v in args.items() if v}), ensure_ascii=False)); return
        print(html_); return
    if not to: stop("ChatGPT shows a card from a file. Add --to with this chat's own visualization directory if it is among the writable roots, or else a folder named .cards under the current one. Never the system's temporary folder: the chat may not be able to read it.")
    f = pathlib.Path(to).expanduser().resolve(); f.mkdir(parents=True, exist_ok=True)
    for old in f.glob("palace-*.html"):
        if old.stat().st_mtime < datetime.datetime.now().timestamp() - 86400: old.unlink()
    f = f / f"palace-{card}-{datetime.datetime.now():%H%M%S}.html"; f.write_text(html_, encoding="utf-8", newline="\n")
    print("The card is written. To show it, put the next line into your final answer, alone on a line and exactly as it is, with its invisible signs. Change nothing in the file and make no picture of your own. "
          "If the installed skill Visualize names another form for that line, use its form with this path.\n\n\ue200visualize\ue202" + json.dumps(dict(path=str(f)), ensure_ascii=False) + "\ue201")
OTHER = say("It looks different here", "It looks different here than in the picture.", icon="ti-help")

# ---- the cards: (what a screen reader says, title and line in the scene, the window over it, the same in plain lines)
def cards(name, place, lang):
    who = f", {name}" if name else ""; d = datetime.date.today(); founded = f"Founded on {d.day} {d:%B %Y}"
    gate = "var n=document.getElementById('who').value.trim();if(n)sendPrompt('Open the gates. Call me '+n+'.');else document.getElementById('err').textContent='Tell me your name first.'"
    mine = '<div class="g">' + box("ti-scale", "“We decided …”", "kept with its reason") + box("ti-eye-off", "“Keep this private”", "used, never repeated") + box("ti-lock", "“Lock this”", "only your key opens it") + box("ti-list-check", "“What is still open?”", "in any chat") + "</div>"
    says = ["You can say: we decided … | keep this private: … | lock this: … | what is still open?"]
    def where(title, page, steps, *b, **more): return win("where", title, buttons(*b), page=page, steps="|".join(steps), lang=lang, **more)
    allow = ["Choose below where it shall stand.", "When Claude asks for that folder, press Allow."]
    keep = ["Give it the name Obsidian Palace.", "Switch the coordinator off, if you see it.", "Paste the text from below the picture here."]
    first = ["Start a chat in the project and press the plus.", "Choose Add folder, then Obsidian Palace.", "Write this and send it."]
    ai = AI[APP]; here = APP != "claude"; pick = "Add Folder" if APP == "antigravity" else "Use an existing folder"
    if here:
        keep = ["In the sidebar, press the plus beside Projects.", f"Choose {pick}.", "Pick the folder Obsidian Palace."]
        first = ["Start a new chat in that project.", "Write this and send it."]
        allow = ["Choose below where it shall stand.", "If the app asks whether it may write there, allow it."]
    view = ["Next to Open folder as vault, press Open.", "Pick the folder Obsidian Palace. That’s all."]
    DESK = (f"This setup needs the desktop app, because the memory will be a folder on the computer.", "First, its heart", "It lives on your computer",
            win("card", "Open this chat in the desktop app", f'<p class="h">Your memory will be a folder on your computer. {ai} can reach it only from its desktop app there, and not from the web or a phone.</p>' + buttons(say("I am in the desktop app now", "I am in the desktop app on my computer now. Look again.", True, "ti-device-desktop")), lang=lang),
            [f"Your memory will be a folder on your computer, and {ai} can reach it only from its desktop app there.", "Say: I am in the desktop app now"])
    PROJ = (f"The sidebar of the {ai} desktop app: the plus beside Projects opens a menu, and the folder Obsidian Palace is picked.", "The heart is set. Now the keep", "The project where you talk",
            where(f"A project in {ai}", "open", keep, say("The keep stands", "Done. The folder Obsidian Palace is open as a project.", True, "ti-check"), OTHER, ai=ai, pick=pick),
            [f"{n}. {t}" for n, t in enumerate(keep, 1)] + ["Say: done"])
    CHAT = ("A new chat in the project Obsidian Palace starts with the message: set up the palace.", "The keep stands. Step inside", "Light its lamps with your first chat",
            where("Your first chat in the keep", "say", first, say("I am inside", "The palace opened in the new project.", True, "ti-door-enter"), say("It did not open", "It did not open there. Help me find out why.", icon="ti-alert-triangle"), OTHER, ai=ai),
            ["1. In the project Obsidian Palace, start a new chat", "2. Send: Set up the palace.", "Setup goes on there"])
    return dict(
        welcome=("A fortress of black volcanic glass on a rock, still drawn as a constellation on dark steel. It is built in four steps: the heart, the keep, the lamps and the ramparts.", "Welcome to Obsidian Palace", "A memory on your own computer",
            win("card", "What may Claude call you?", '<div class="g">' + box("ti-sparkles", "It remembers", "in every chat") + box("ti-folder", "It is yours", "plain files, on your computer") + box("ti-pencil", "It is open", "read and change every word") + "</div>"
            + f'<div class="b"><input class="name" id="who" aria-label="Your name" aria-describedby="err" placeholder="Your name" value="{e(name or "", quote=True)}" oninput="document.getElementById(\'err\').textContent=\'\'" onkeydown="if(event.key===\'Enter\')this.nextElementSibling.click()"><button class=m onclick="{gate}">Open the gates ↗</button><span class="err" id="err" aria-live="polite"></span></div>', lang=lang),
            ["It remembers, in every chat. It is yours: plain files on your own computer. It is open: you can read and change every word.", "Tell me your name, and we open the gates."]),
        desktop=DESK if here else ("This setup needs the Claude desktop app, because the memory will be a folder on the computer.", "First, its heart", "It lives on your computer",
            win("card", "Open this chat in the desktop app", '<p class="h">Your memory will be a folder on your computer. Claude can reach it only while the Claude desktop app is open there.</p>' + buttons(say("I am in the desktop app now", "I have this chat open in the Claude desktop app now. Look for my computer again.", True, "ti-device-desktop"), link("Get the app", "https://claude.com/download", False)), lang=lang),
            ["1. Open the Claude desktop app on the computer where your memory shall live (claude.com/download)", "2. Open this chat there", "Say: I am in the desktop app now"]),
        folder=("Claude asks where the palace shall stand on the computer, and then for access to that folder. The person presses Allow.", "First, its heart", "A folder that belongs to you",
            where("Where shall it stand?", "allow", allow, say("In my Documents", "Put it into my Documents folder.", True, "ti-folder"), say("With my Obsidian notes", "Put it next to my other Obsidian vaults. Ask me where they are if you cannot see it.", icon="ti-notebook"), say("Somewhere else", "Somewhere else. Ask me where."), OTHER, place=place, ai=ai if here else None),
            ["Say where it shall stand: in my Documents | with my Obsidian notes | somewhere else", "Then allow the access to that folder when Claude asks"]),
        project=PROJ if here else ("Claude's page for a new project: the name is Obsidian Palace, the project coordinator is off, and the prepared text goes into the instructions.", "The heart is set. Now the keep", "The project where you talk",
            where("A new project in Claude", "room", keep, link("Open Projects", "https://claude.ai/projects"), say("The keep stands", "Done. The project exists and the text is in its instructions.", icon="ti-check"), OTHER),
            ["1. In Claude, open Projects and create a new project named: Obsidian Palace", "2. If you see the switch Project coordinator, turn it off", "3. Open the project's instructions and paste the whole text", "Say: done"]),
        chat=CHAT if here else ("Inside the new project, a new chat is given the folder Obsidian Palace and starts with the message: set up the palace.", "The keep stands. Step inside", "Light its lamps with your first chat",
            where("Your first chat in the keep", "first", first, say("I am inside", "The palace opened in the new project.", True, "ti-door-enter"), say("It did not open", "It did not open there. Help me find out why.", icon="ti-alert-triangle"), OTHER),
            ["1. In the desktop app, open the project and start a new chat", "2. Press the plus, choose Add folder, pick the folder Obsidian Palace and allow it", "3. Send: Set up the palace.", "Setup goes on there"]),
        lamps=("The keep stands, its lamps are still dark.", f"Welcome to your keep{who}", "A few questions, and its lamps are lit",
            win("card", "Shall we light the lamps?", buttons(say("Light the first lamp", "Light the first lamp. Go on with setup.", True, "ti-flame"), say("Later", "Not now. Leave the setup for later.")), lang=lang),
            ["Say: light the first lamp   or: later"]),
        passphrase=("A window for the passphrase: at least 20 letters and digits, typed twice, written on paper first. If it is lost, locked lines are lost.", "The key to your secrets", "Chosen once, known only to you", win("key", "Choose your passphrase", lang=lang),
            ["Write it on paper first. 20 letters or more. Not a password you use elsewhere. If it is lost, locked lines are lost for good.", "Then type it here   or say: not now" if not here else "Then type it into a terminal, so that it never stands in the chat (AGENTS.md says how)   or say: not now"]),
        ready=("The lamps of the keep are lit. Examples of what to say: we decided, keep this private, lock this, what is still open.", f"Welcome home{who}", founded,
            win("card", "What you can say now", mine + buttons(say("Raise the ramparts", "Help me open the palace in Obsidian.", True, "ti-building-castle"), say("That is all", "That is all for now.")), lang=lang), [*says, "Next, if you like: the ramparts, the view of it all in Obsidian"]),
        ramparts=("Obsidian's first window: next to Open folder as vault, press Open, then pick the folder Obsidian Palace.", "Raise the ramparts", "See it all from above, in Obsidian",
            where("Your palace in Obsidian", "obsidian", view, say("I can see it", "I can see my palace in Obsidian.", True, "ti-check"), link("Get Obsidian, it is free", "https://obsidian.md/download", False), say("Without Obsidian", "I do not want to use Obsidian. Leave the ramparts out."), OTHER),
            ["1. Install Obsidian if you do not have it: obsidian.md/download", "2. Open it. Next to Open folder as vault, press Open", "3. Pick the folder Obsidian Palace, then open the note Home", "Say: I can see it   or: without Obsidian"]),
        done=("The whole fortress is finished, with light in its windows.", f"The palace is complete{who}", founded, win("card", "What you can say now", mine, lang=lang), ["The palace is complete.", *says]))

def main():
    a = sys.argv[1:]
    def opt(k):
        if k not in a: return None
        i = a.index(k)
        if i + 1 >= len(a): stop(k + " needs a value.")
        v = a[i + 1]; del a[i:i + 2]; return v
    app(opt("--app")); to = opt("--to")
    name, out, place, lang, why, line = opt("--name"), opt("--out"), opt("--place"), opt("--lang"), opt("--why"), opt("--line"); given = dict(name=name, place=place, lang=lang, why=why, line=line); name = " ".join((name or "").split())[:40] or None; c = a[0] if a else ""
    if name and re.search(r"[\[\]`|<>\\]", name): stop("a name has no brackets or bars in it.")
    if c == "new": new(name, out) if name and out else stop('this needs --name and --out.')
    elif c == "instructions": print(INSTRUCTIONS.replace("[user]", name)) if name else stop("this needs --name.")
    elif a[:2] == ["card", "open"]:
        if not re.fullmatch(r"[\w-]{20,}(\.[\w-]+){4}", line or ""): stop("this needs --line with the whole line that `sec_check.py ask` printed.")
        show("open", page("A window for the passphrase.", "", win("open", "Your passphrase", line=line, why=why, lang=lang)), given, to)
    elif a[:2] == ["card", "newkey"]: show("newkey", page("A window for a new passphrase.", "", win("key", "Choose your new passphrase", lang=lang)), given, to)
    elif a[:2] in (["text", "open"], ["text", "newkey"]): print("Ask for the passphrase in one plain line. The next message is the attempt: SECURITY says how it is checked." if APP == "claude" else "No window here. The person types the passphrase into a terminal and not into the chat: AGENTS.md in the palace says how.")
    elif c in ("card", "text") and len(a) > 1:
        cs = cards(name, place, lang)
        if a[1] not in cs: stop("the cards are " + ", ".join(cs) + ", open, newkey")
        heard, title, sub, body, lines = cs[a[1]]; at = AT[a[1]]
        if c == "card": show(a[1], page(heard, scene(at, title, sub, ' data-scene="key"' if a[1] == "passphrase" else ' data-feast="1"' if a[1] == "ready" else ""), body), given, to)
        else: print(adapt(f"{title}\n{sub}\n\n" + "\n".join(("[x] " if i < at else "[>] " if i == at else "[ ] ") + s for i, s in enumerate(STEPS, 1)) + "\n\n" + "\n".join(lines)))
    else: print(__doc__)
if __name__ == "__main__": main()
