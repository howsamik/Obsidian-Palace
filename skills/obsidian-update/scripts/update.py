#!/usr/bin/env python3
"""Obsidian Palace: an update that compares before it writes. It touches the rules and tools only, never what the person wrote.

  update.py files                          the files to copy out of the vault (into one folder, with their folders kept)
  update.py look  --vault V [--name N]     what is new for this vault, and what the person changed in the rules themselves
  update.py card  --vault V [--name N]     the same as a card for the tool that draws in the chat (text: in plain lines);
                                           --app and --to work as in guide.py
  update.py diff "<file>" --vault V        one changed file: what they changed, and what the release changes there
  update.py make  --vault V --out O        writes the files to put into the vault into O, with a zip of the old ones
                  [--keep "<file>"]        leave this file as it is   [--take "<file>"]  take the new one, without their change
                  [--with "<file>=<path>"] use this text, put together with them, for a file whose changes collide

V is the vault, or a copy of those files. O may be the vault itself when it is in reach.
"""
import datetime, difflib, hashlib, json, pathlib, re, subprocess, sys, tempfile, zipfile
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve(); sys.path.insert(0, str(HERE.parents[2] / "obsidian-initiate/scripts"))
import guide as G
KNOWN = HERE.parents[1] / "known"; SEC, ROU, SET, CHK = "Level 0 - Router/SECURITY.md", "Level 0 - Router/ROUTER.md", "Level 0 - Router/SETUP.md", "Level 0 - Router/sec_check.py"
VALUE = r"(?m)^(?:salt=.*\nhash=.*|lock=.*)$"
def rd(p): return p.read_bytes().decode("utf-8").replace("\r\n", "\n") if p.exists() else None
def named(t, n): return t.replace("[user]", n)
def hollow(p, t, first):
    """The text with a mark in place of what belongs to one palace: dates, check value, setting; without the line for the first run where the vault has none."""
    t = re.sub(r"(?m)^(created|updated): .*$", r"\1: @@", t, count=2)
    if p == SEC: t = re.sub(r"(?m)^\*\*Setting: `\w+`\*\*", "**Setting: `@@`**", re.sub(r"(?m)^script=.*$", "script=@@", re.sub(VALUE, "lock=@@", t)))
    if p == ROU and not first: t = re.sub(r"(?m)^- \*\*First run:\*\*.*\n\n?", "", t)
    return t
def look(V, name):
    born = json.loads(rd(V / "Level 0 - Router/release.json") or "{}"); name = name or born.get("name") or G.stop("give the person's name, as it stands in the rules, with --name.")
    r = rd(V / ROU) or G.stop("there is no Obsidian Palace here: ROUTER is missing."); m = re.search(r"(?m)^release:\s*(\S+)", r); known = json.loads((KNOWN / "index.json").read_text(encoding="utf-8"))
    first = "**First run:**" in r; seen, out = [], []
    for p in G.RULES:
        cur, new = rd(V / p), rd(G.BLANK / p)
        if p == SET and cur is None: continue
        if p.endswith(".md"): new = named(new, name)
        fits = {G.mark(p, new, name)}
        if p == SET and born: new = G.begun(new); fits.add(G.mark(p, new, name))      # with or without the two ticks of the plugin's setup
        if cur is None: out.append(dict(file=p, state="new", text=new)); continue
        h = G.mark(p, cur, name); seen += [k["release"] for k in known.get(p, []) if k["mark"] == h]
        if h in fits: out.append(dict(file=p, state="same")); continue
        if h == born.get("files", {}).get(p) or h in [k["mark"] for k in known.get(p, [])]: out.append(dict(file=p, state="replace", text=hollow(p, new, first), old=cur)); continue
        if p == SET: out.append(dict(file=p, state="same")); continue                       # setup is going on: its ticks are theirs
        olds = [named((KNOWN / k["file"]).read_text(encoding="utf-8"), name) for k in known.get(p, [])] + [new]; base = max(olds, key=lambda o: difflib.SequenceMatcher(None, o.splitlines(), cur.splitlines()).ratio(), default="")
        a, b, c = (hollow(p, t, first) for t in (cur, base, new))
        with tempfile.TemporaryDirectory() as d:
            f = [pathlib.Path(d) / n for n in ("yours", "before", "new")]; [x.write_text(t, encoding="utf-8", newline="\n") for x, t in zip(f, (a, b, c))]
            try: q = subprocess.run(["git", "merge-file", "-p", "-L", "their text", "-L", "before", "-L", "the new text", *map(str, f)], capture_output=True)
            except FileNotFoundError: q = subprocess.CompletedProcess([], 1, b"<<<<<<< git is not installed here, so nothing was joined by itself\n")
        if q.returncode == 0 and q.stdout.decode("utf-8") == a: out.append(dict(file=p, state="same")); continue   # their change is there, and so is the release
        out.append(dict(file=p, state="both" if q.returncode == 0 else "ask", text=q.stdout.decode("utf-8"), old=cur, base=b, mine=a, new=c, hits=q.returncode))
    news = [n for n in json.loads((HERE.parents[1] / "news.json").read_text(encoding="utf-8")) if not re.search(n["has"][1], rd(V / n["has"][0]) or "")]
    return dict(name=name, have=m[1] if m else max(seen, default=None), to=G.release(), files=out, news=news)
def label(p): return p.rsplit("/", 1)[-1].rsplit(".", 1)[0] if p.endswith(".md") else p.rsplit("/", 1)[-1]
def own(L):
    both, ask = [label(f["file"]) for f in L["files"] if f["state"] == "both"], [label(f["file"]) for f in L["files"] if f["state"] == "ask"]
    return both, ask
def nothing(L): return all(f["state"] == "same" for f in L["files"])
def card(L):
    e = G.e; both, ask = own(L); rows = "".join(f'<tr><td><b>{e(n["title"])}</b>{e(n["today"])}</td><td><b>After</b>{e(n["after"])}</td></tr>' for n in L["news"])
    body = f'<table class="u"><tr><th>Your palace today</th><th>After the update</th></tr>{rows}</table>' if rows else '<p class="h">Small corrections in the rules and tools. Nothing works differently for you.</p>'
    if both: body += f'<p class="y"><b>You changed {e(", ".join(both))} yourself.</b> Your change stays, and the new text joins it.</p>'
    if ask: body += f'<p class="y"><b>You changed {e(", ".join(ask))} yourself,</b> in the same lines as the update. Claude shows you both versions first, and you choose.</p>'
    body += '<p class="h">Your notes, projects and preferences are not touched. The old rule files are saved first.</p>'
    return G.page("An update for your palace: what it does today, and what changes.", "", G.win("card", f'An update for your palace: {L["to"]}', body + G.buttons(G.say("Update my palace", f'Update my palace to {L["to"]}.', True, "ti-arrow-up-circle"), G.say("Tell me more", "Tell me more about this update before I decide.", icon="ti-info-circle"), G.say("Not now", "Not now. Leave my palace as it is."))))
def words(L):
    both, ask = own(L); o = [f'An update for your palace: {L["to"]} (yours is {L["have"] or "older than 4.1"})', ""]
    for n in L["news"]: o += [n["title"], "  today: " + n["today"], "  after: " + n["after"]]
    if not L["news"]: o.append("Small corrections in the rules and tools. Nothing works differently for you.")
    if both: o.append(f"You changed {', '.join(both)} yourself. Your change stays, and the new text joins it.")
    if ask: o.append(f"You changed {', '.join(ask)} yourself, in the same lines as the update. You see both versions first, and you choose.")
    return "\n".join(o + ["Your notes, projects and preferences are not touched. The old rule files are saved first.", "Say: update my palace | tell me more | not now"])
def make(V, O, L, keep, take, with_):
    day, done, old, texts = datetime.date.today().isoformat(), [], {}, {}; cur = rd(V / SEC) or ""
    for x in [*keep, *take, *with_]: x in G.RULES or G.stop(f'"{x}" is not one of the rule files')
    for f in L["files"]:
        p = f["file"]
        if f["state"] == "same" or p in keep: continue
        t = pathlib.Path(with_[p]).read_text(encoding="utf-8") if p in with_ else f["new"] if p in take and "new" in f else f["text"]
        if (f["state"] == "ask" and p not in with_ and p not in take) or re.search(r"(?m)^(<<<<<<<|=======|>>>>>>>)", t): G.stop(f'{p}: their change and the new text touch the same lines. Look at `diff`, ask them, then --keep, --take or --with.')
        done.append(p); texts[p] = t; old.update({p: f["old"]} if "old" in f else {})
    if not done: print("There is nothing to write."); return
    script = texts.get(CHK) or rd(V / CHK); v = re.search(VALUE, cur); s = re.search(r"(?m)^\*\*Setting: `(\w+)`\*\*", cur); value = v[0] if v and not re.search(r"(?m)^hash=0+$", v[0]) else "lock=none"
    if SEC in keep and CHK in done: print("Careful: SECURITY stays as it is, so its script= line has to be set by hand to " + hashlib.sha256(script.encode()).hexdigest())
    for p, t in texts.items():
        c = re.search(r"(?m)^created: (\S+)", old.get(p, "")); t = t.replace("created: @@", "created: " + (c[1] if c else day), 1).replace("updated: @@", "updated: " + day, 1)
        if p.endswith(".md") and p not in old: t = re.sub(r"(?m)^(created|updated): \d.*$", rf"\1: {day}", t, count=2)
        if p == SEC: t = t.replace("lock=@@", value).replace("script=@@", "script=" + hashlib.sha256(script.encode()).hexdigest()).replace("**Setting: `@@`**", f"**Setting: `{s[1] if s else 'open'}`**")
        texts[p] = t; (O / p).parent.mkdir(parents=True, exist_ok=True)
    z = f'Level 4 - Outcache/rules before {L["to"]}.zip'; (O / z).parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(O / z, "w", zipfile.ZIP_DEFLATED) as q: [q.writestr(p, t) for p, t in sorted(old.items())]
    for p, t in texts.items(): (O / p).write_text(t, encoding="utf-8", newline="\n")
    delivered = {p: named(rd(G.BLANK / p), L["name"]) if p.endswith(".md") else rd(G.BLANK / p) for p in G.RULES if p != SET}
    (O / "Level 0 - Router/release.json").write_text(G.birth(L["name"], delivered), encoding="utf-8", newline="\n")
    print("Write these into the vault, in this order:\n" + "\n".join([z, *done, "Level 0 - Router/release.json"]) + f'\nThen, from the vault\'s root, run vault_check.py and add the Changelog entry with vault_do.py: updated from {L["have"] or "an older release"} to {L["to"]}.')
def main():
    a = sys.argv[1:]; many = {"--keep": [], "--take": [], "--with": []}; one = {}
    while any(x in a for x in many): i = next(i for i, x in enumerate(a) if x in many); many[a[i]].append(a[i + 1]); del a[i:i + 2]
    for k in ("--vault", "--out", "--name", "--app", "--to", "--lang"):
        if k in a: i = a.index(k); one[k] = a[i + 1]; del a[i:i + 2]
    c = a[0] if a else ""
    if c == "files": print("\n".join([*G.RULES, "Level 0 - Router/release.json"])); return
    if c not in ("look", "card", "text", "diff", "make") or "--vault" not in one: print(__doc__); return
    G.app(one.get("--app")); V = pathlib.Path(one["--vault"]).expanduser(); L = look(V, one.get("--name"))
    if nothing(L): print(f'This palace is up to date: {L["to"]}.'); return
    if c == "look": print(f'From {L["have"] or "a release before 4.1"} to {L["to"]}, for {L["name"]}'); [print(f'{dict(same="is the same", new="is added", replace="is replaced; nobody changed it", both="THEY CHANGED IT; both changes fit together", ask="THEY CHANGED IT, in the same lines: ask")[f["state"]]:45} {f["file"]}') for f in L["files"]]
    elif c == "card": G.show("update", card(L), dict(vault=str(V.resolve()), name=one.get("--name")), one.get("--to"))
    elif c == "text": print(G.adapt(words(L)))
    elif c == "diff":
        f = next((f for f in L["files"] if len(a) > 1 and a[1] in (f["file"], label(f["file"])) and "mine" in f), None) or G.stop("give one of the files that they changed.")
        d = lambda x, y: "\n".join(difflib.unified_diff(x.split("\n"), y.split("\n"), lineterm="", n=1)).split("\n", 2)[-1]
        print(f'WHAT THEY CHANGED in {f["file"]}\n{d(f["base"], f["mine"])}\n\nWHAT THE RELEASE CHANGES THERE\n{d(f["base"], f["new"])}')
    else:
        if "--out" not in one: G.stop("this needs --out.")
        make(V, pathlib.Path(one["--out"]).expanduser(), L, many["--keep"], many["--take"], dict(x.split("=", 1) for x in many["--with"]))
if __name__ == "__main__": main()
