#!/usr/bin/env python3
"""Locked lines and the passphrase's lock. Claude Prime | Obsidian Palace; the rule is PROTOCOL Additions, section 2.19.

  add "<Note>" "<label>" [--under "<heading>"]   locks the text on standard input and puts it into the note as a small folded box.
                                                 No passphrase is needed for this. The label stays readable, so it gives nothing away.
  read ["<Note>"] [<words of a label>]           prints locked lines, while a PASS of this chat holds (sec_check.py)
  list                                           which notes hold locked lines, with their labels
  drop "<Note>" <words of the label>             takes one box out of the note, unread
  set [--after-pass]                             writes the lock into SECURITY: "Set the lock: ..." from the window, or what
                                                 `sec_check.py set` printed, on standard input. When one is set already it needs
                                                 a PASS first, and it locks the existing lines again with the new one.

  --from <file> with any of them: the text comes from this UTF-8 file and not from standard input.

Only the chosen text is locked. Everything else in the vault stays plain and can be overwritten in Obsidian at any time.
"""
import datetime, glob, os, re, secrets, subprocess, sys
sys.dont_write_bytecode = True
# UTF-8 in and out on every system; `--from <file>` stands in for a text on standard input
if "--from" in sys.argv[:-1]: _i = sys.argv.index("--from"); sys.stdin = open(sys.argv[_i + 1], encoding="utf-8-sig"); del sys.argv[_i:_i + 2]
for _s in (sys.stdin, sys.stdout):
    try: _s.reconfigure(encoding="utf-8")
    except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); os.chdir(ROOT)
import sec_check as S
SEC = "Level 0 - Router/SECURITY.md"
BOX = re.compile(r"(?m)^> \[!lock\]- Locked · (\d{4}-\d\d-\d\d) · (.*)\n> `([\w.-]+)`[ \t]*$")
def stop(m): print("NOT DONE:", m); sys.exit(2)
def rd(p): return open(p, encoding="utf-8", newline="").read().replace("\r\n", "\n")
def wr(p, s): open(p, "w", encoding="utf-8", newline="\n").write(s)
def bump(s): return re.sub(r"(?m)^updated:.*$", "updated: " + datetime.date.today().isoformat(), s, count=1)
def notes(): return sorted(p.replace(os.sep, "/") for x in ("*.md", "Level [0124]*/*.md", "Level 2*/*/*.md") for p in glob.glob(x))
def find(n):
    hit = [p for p in notes() if os.path.basename(p)[:-3].lower() == n.lower()]
    return hit[0] if hit else stop(f'no note named "{n}"')
def lock(pub, text):
    e, nonce = secrets.token_bytes(32), secrets.token_bytes(12)
    return S.line(S.public(e), nonce, S.seal(S.derive(S.shared(e, pub), b"obsidian-line"), nonce, text.encode()))
def unlock(k, t):
    e, nonce, c = S.parts(t, [32, 12, 0]); return S.unseal(S.derive(S.shared(k, e), b"obsidian-line"), nonce, c).decode()
def key():
    k = S.held(rd(SEC)); return k if k else stop("the lines are locked. Ask for the passphrase first (SECURITY, *The check*).")
def done(p, icon):
    out = subprocess.run([sys.executable, os.path.join(HERE, "vault_check.py")], capture_output=True, text=True, encoding="utf-8").stdout.strip().split("\n")
    print("Check:", out[-1]); [print("  in a file this command wrote →", l) for l in out[:-1] if l.startswith(p + ":")]
    print(f"Icon for the reply: {icon[0]} (PROTOCOL §1.6), or {icon[1]} for a user who wants no emoji. A reply with writes of more than one kind ends with ✍️ ([vault: several]).")

def add(a):
    under = a[a.index("--under") + 1] if "--under" in a else None
    if under: del a[a.index("--under"):a.index("--under") + 2]
    if len(a) != 2: stop('add "<Note>" "<label>"')
    l = S.lock_of(rd(SEC))
    if not l: stop("a locked line needs a passphrase set in the window, or typed after the change to 4.1. With an older one, set it once more first (SECURITY, *Check value*).")
    p = find(a[0]); label = " ".join(a[1].replace("`", "'").split()); text = sys.stdin.read().strip()
    if not text: stop("there is no text to lock (give it on standard input)")
    if not label or len(label) > 60: stop("the label has 1 to 60 characters")
    s = rd(p); box = f"> [!lock]- Locked · {datetime.date.today().isoformat()} · {label}\n> `{lock(l[3], text)}`\n"
    if under:
        m = re.search(r"(?m)^(#{1,6}) " + re.escape(under) + r"[ \t]*$", s)
        if not m: stop(f'no heading "{under}" in {a[0]}')
        n = re.search(r"(?m)^#{1,%d} " % len(m[1]), s[m.end():]); at = m.end() + n.start() if n else len(s)
    else: n = re.search(r"(?m)^## Related[ \t]*$", s); at = n.start() if n else len(s)
    wr(p, bump(s[:at].rstrip("\n") + "\n\n" + box + "\n" + s[at:])); print(f'Locked in {os.path.basename(p)[:-3]}: "{label}".'); done(p, ("🔄", "[vault: changed]"))
def boxes(only=None):
    for p in [find(only)] if only else notes():
        for m in BOX.finditer(rd(p)): yield p, m
def read(a):
    k, n = key(), 0
    for p, m in boxes(a[0] if a else None):
        if all(w.lower() in m[2].lower() for w in a[1:]): print(f"[{os.path.basename(p)[:-3]} · {m[1]} · {m[2]}]\n{unlock(k, m[3])}\n"); n += 1
    if not n: print("No locked line there.")
def listed(a):
    n = 0
    for p, m in boxes(a[0] if a else None): print(f"{os.path.basename(p)[:-3]}: {m[1]} · {m[2]}"); n += 1
    if not n: print("No locked lines.")
def drop(a):
    if len(a) < 2: stop('drop "<Note>" <words of the label>')
    p = find(a[0]); hit = [m for _, m in boxes(a[0]) if all(w.lower() in m[2].lower() for w in a[1:])]
    if len(hit) != 1: stop(f"{len(hit)} boxes fit, not one")
    s = rd(p); wr(p, bump(s[:hit[0].start()].rstrip("\n") + "\n\n" + s[hit[0].end():].lstrip("\n"))); print(f'Taken out of {a[0]}: "{hit[0][2]}".'); done(p, ("🔄", "[vault: changed]"))
def set_lock(a):
    doc = rd(SEC)
    try: new = S.parts(sys.stdin.read(), S.LOCK)
    except ValueError as x: stop(str(x))
    k, pub, all_ = None, new[3], list(boxes())
    if S.lock_of(doc): k = S.held(doc) or stop("a passphrase is set. A new one needs a PASS on the present one first.")
    elif S.old_of(doc) and "--after-pass" not in a: stop("a passphrase of the older kind is set. Check it first, then add --after-pass.")
    if all_ and not k: stop("there are locked lines that the present lock does not open. Nothing was changed.")
    fresh = {}
    for p, m in all_: fresh.setdefault(p, rd(p)); fresh[p] = fresh[p].replace(m[3], lock(pub, unlock(k, m[3])))   # first all of them, then the writing
    row = "lock=" + S.line(*new); s, n = re.subn(r"(?m)^(?:lock=.*|salt=.*\nhash=.*)$", lambda _: row, doc)
    if n != 1: stop("SECURITY has no check value to replace")
    for p, t in fresh.items(): wr(p, bump(t))
    wr(SEC, bump(s if SEC not in fresh else re.sub(r"(?m)^lock=.*$", lambda _: row, fresh[SEC])))
    if S.corner("open").exists(): S.corner("open").unlink()
    print("The passphrase is set." + (f" {len(all_)} locked line(s) are locked again with it." if all_ else "")); done(SEC, ("🔄", "[vault: changed]"))
c, a = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
{"add": add, "read": read, "list": listed, "drop": drop, "set": set_lock}.get(c, lambda a: (print(__doc__), sys.exit(2)))(a)
