#!/bin/bash
# The tests of Obsidian Palace. They need no network and touch nothing outside a temporary folder.
#   bash tests/test.sh            from the repository's root; about a minute
# The lines "ok" and "FAIL" judge themselves, and the last line counts them. The people and places in it are made up.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; LOG=$(mktemp)
{
set -u; T=$(mktemp -d); export TMPDIR=$T HOME=$T PYTHONDONTWRITEBYTECODE=1; cd "$T"
G="python3 -B $ROOT/skills/obsidian-initiate/scripts/guide.py"; U="python3 -B $ROOT/skills/obsidian-update/scripts/update.py"; L0="Level 0 - Router"; A="$ROOT/art"
ok(){ if grep -qe "$2" <<<"$1"; then echo "  ok   $3"; else echo "  FAIL $3"; echo "       got: $(head -c 300 <<<"$1")"; fi; }
no(){ if grep -qe "$2" <<<"$1"; then echo "  FAIL $3"; echo "       got: $(grep -e "$2" <<<"$1" | head -c 300)"; else echo "  ok   $3"; fi; }
same(){ if [ "$1" = "$2" ]; then echo "  ok   $3"; else echo "  FAIL $3: '$1' is not '$2'"; fi; }
check(){ ok "$(cd "$1" && python3 "$L0/vault_check.py" | tail -1)" "^OK" "$2"; }

echo "== 1 the release"
R=$(sed -n 's/^release: *//p' "$ROOT/Obsidian Palace/$L0/ROUTER.md"); same "$(python3 -c "import json;print(json.load(open('$ROOT/.claude-plugin/plugin.json'))['version'])")" "$R" "the plugin and the palace carry one release number"
ok "$(cat "$ROOT/skills/obsidian-update/SKILL.md")" "to release $R" "the skill for updates names it"; ok "$(cat "$ROOT/README.md")" "release $R" "the README names it"
same "$(sed -n 's/^script=//p' "$ROOT/Obsidian Palace/$L0/SECURITY.md")" "$(sha256sum "$ROOT/Obsidian Palace/$L0/sec_check.py" | cut -d' ' -f1)" "SECURITY holds the fingerprint of its script"
ok "$(cat "$ROOT/Obsidian Palace/$L0/SECURITY.md")" "^lock=none" "the blank palace has no passphrase"; check "$ROOT/Obsidian Palace" "the blank palace passes its own check"
python3 - "$ROOT" <<'PY'
import subprocess,sys
s=open(sys.argv[1]+"/README.md",encoding="utf-8").read(); a=s.index("```\n",s.index("## The instructions (paste"))+4; t=s[a:s.index("\n```",a)].strip().replace("[user]","Mira")
g=subprocess.run(["python3","-B",sys.argv[1]+"/skills/obsidian-initiate/scripts/guide.py","instructions","--name","Mira"],capture_output=True,text=True).stdout.strip()
print("  ok   the README and the guide give the same instructions" if t==g else "  FAIL the instructions in README and guide differ")
PY

echo "== 2 a new palace"
mkdir new; X=$($G new --name "Mira O'Neil" --out new); P="$T/new/Obsidian Palace"; ok "$X" "for Mira O'Neil, release $R" "it is written with a name"; same "$(find "$P" -type f | wc -l)" "$(($(find "$ROOT/Obsidian Palace" -type f -not -path '*__pycache__*' | wc -l)+1))" "every file is there, and release.json"
check "$P" "its check says OK"; same "$(grep -rl '\[user\]' "$P" | grep -v 'SETUP.md' | wc -l)" 0 "no gap for the name is left"; ok "$(cat "$P/$L0/SETUP.md")" "\[x\] \*\*2. Your name" "setup knows that the name is done"; ok "$($G new --name Eve --out new)" "NOT DONE" "it never writes over a palace"
ok "$(cd "$P" && python3 "$L0/vault_read.py" start)" "Mira" "the first start reads it"; ok "$($G new --name '[x]' --out new2)" "NOT DONE" "no brackets in a name"; ok "$($U look --vault "$P")" "up to date: $R" "a new palace needs no update"

echo "== 3 the passphrase, typed"
cd "$P"; S="$L0/SECURITY.md"; C="$L0/sec_check.py"; K="python3 $L0/vault_lock.py"; lock(){ python3 "$L0/vault_lock.py" "$@" 2>&1; }; W="An Öwl on the roof; a fox, by the gate"
ok "$(echo secret | lock add Identity plan)" "NOT DONE" "no locked line without a passphrase"; ok "$(echo "short one" | python3 "$C" set 2>&1)" "NOT SET" "a short phrase is refused"
V=$(echo "$W" | python3 "$C" set); ok "$V" "^lock=" "it makes a lock"; ok "$(echo "$V" | lock set)" "passphrase is set" "and SECURITY takes it"; check "$P" "the check still says OK"; no "$(cat "$S")" "owl\|fox" "the phrase is not in the file"
ok "$(echo "an owl on the roof a fox by the bridge" | python3 "$C" "$S")" "^FAIL" "other words fail"; ok "$(echo "AN OWL ON THE ROOF A FOX BY THE GATE" | python3 "$C" "$S")" "^PASS" "the right ones pass, however they are written"

echo "== 4 locked lines"
rm -f $T/.obsidian-palace-*; ok "$(echo "Mira is moving to Harbour Street in May." | lock add Identity "the move")" "Locked in Identity" "a line can be locked without the phrase"; no "$(grep -r "Harbour Street" "$P")" "." "its text is in no file"; ok "$(cat "Level 1 - Topics/Identity.md")" "^> \[!lock\]- Locked · 20..-..-.. · the move" "it is a folded box with a label"; check "$P" "the check says OK"
ok "$(lock read)" "NOT DONE: the lines are locked" "it stays shut without a PASS"; ok "$(lock list)" "Identity: .* the move" "but the labels can be listed"; echo "$W" | python3 "$C" "$S" >/dev/null; ok "$(lock read Identity move)" "Harbour Street in May" "after a PASS it opens"
V2=$(echo "Three boats, two lamps and one harbour" | python3 "$C" set); ok "$(echo "$V2" | lock set)" "1 locked line(s) are locked again" "a new passphrase takes the locked lines along"; ok "$(lock read)" "NOT DONE" "the old PASS is over"; ok "$(echo "$W" | python3 "$C" "$S")" "^FAIL" "the old phrase opens nothing"
ok "$(echo "$V" | lock set)" "needs a PASS" "nobody sets a new one without a PASS"; echo "three boats two lamps and one harbour" | python3 "$C" "$S" >/dev/null; ok "$(lock read)" "Harbour Street in May" "the new one opens the line"; ok "$(lock drop Identity move)" "Taken out" "a box can be taken out"; ok "$(lock list)" "No locked lines" "and is gone"; check "$P" "the check says OK"

echo "== 5 the passphrase in its window"
if command -v node >/dev/null; then js(){ node -e 'require(process.argv[1]);const L=globalThis.opalLock,[,,f,...a]=process.argv;Promise.resolve(L[f](...a)).then(x=>console.log(x))' $A/lock.js "$@"; }; rm -f $T/.obsidian-palace-*
mkdir $T/win; $G new --name Mira --out $T/win >/dev/null; cd "$T/win/Obsidian Palace"; X=$(js make "$W"); ok "$(echo "Set the lock: ${X%??}xx" | lock set)" "copied with a mistake" "a slip in copying is caught"; ok "$(echo "Set the lock: a.b.c" | lock set)" "NOT DONE" "nonsense is refused"; ok "$(echo "Set the lock: $X" | lock set)" "passphrase is set" "the window's lock is accepted"; check "$PWD" "the check says OK"
echo "The spare key is under the blue pot." | lock add Tooling "spare key" >/dev/null; Q=$(python3 "$C" ask "$S"); ok "$($G card open --line "$Q")" "data-line=\"$Q\"" "the window gets the question"; ok "$(js ask "$Q")" true "and understands it"; ok "$(js open "an owl on the roof and a fox by the pond" "$Q")" "^null$" "other words open nothing"
Y=$(js open "an owl on the roof a fox by the gate" "$Q"); no "$Y" "owl" "the answer does not hold the words"; ok "$(echo "Open the palace: $Y" | python3 "$C" open "$S" 2>&1)" "^PASS" "the right words open it"; ok "$(lock read)" "blue pot" "and the locked line"; ok "$(echo "$Y" | python3 "$C" open "$S" 2>&1)" "not waiting" "the same answer works once"; python3 "$C" ask "$S" >/dev/null; ok "$(echo "$Y" | python3 "$C" open "$S" 2>&1)" "^FAIL" "an old answer opens nothing later"
else echo "  (no node here: the window's own part is not tested)"; fi
cd "$P/$L0"; ok "$(python3 - <<'PY'
import sys,secrets; sys.path.insert(0,"."); sys.modules["cryptography"]=None
import sec_check as S
a,b=secrets.token_bytes(32),secrets.token_bytes(32); k=S.derive(S.shared(a,S.public(b)),b"t"); n=secrets.token_bytes(12); c=S.seal(k,n,b"harbour",b"x")
try: S.unseal(k,n,c[:-1]+bytes([c[-1]^1]),b"x"); bad=1
except ValueError: bad=0
print("own part works" if S.shared(b,S.public(a))==S.shared(a,S.public(b)) and S.unseal(k,n,c,b"x")==b"harbour" and not bad and S.public(bytes.fromhex("5dab087e624a8a4b79e17f8b83800ee66f3bb1292618b6fd1c2f8b27ff88e0eb")).hex()=="de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f" else "broken")
PY
)" "own part works" "without the library cryptography it uses its own, checked with the example of RFC 7748"; cd $T

echo "== 6 updates from every earlier release"
old(){ # old <release> <folder>: a palace as that release delivered it, named Mira, with a passphrase of the older kind
  mkdir -p "$2"; cp -r "$ROOT/Obsidian Palace" "$2/"; python3 - "$1" "$2/Obsidian Palace" "$ROOT/skills/obsidian-update/known" <<'PY'
import glob,hashlib,json,os,pathlib,re,sys,unicodedata
rel,v,known=sys.argv[1],pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3]); idx=json.loads((known/"index.json").read_text())
sys.path.insert(0,str(known.parents[1]/"obsidian-initiate/scripts")); import guide
for p in guide.RULES:
    t=[k for k in idx.get(p,[]) if k["release"]<=rel]
    if t: (v/p).write_text((known/t[-1]["file"]).read_text(encoding="utf-8"),encoding="utf-8")
    elif (v/p).exists(): (v/p).unlink()
for p in v.rglob("*.md"): p.write_text(p.read_text(encoding="utf-8").replace("[user]","Mira"),encoding="utf-8")
salt="0123456789abcdef"*2; h=hashlib.sha256((salt+"anowlontheroofafoxbythegate").encode()).hexdigest(); s=v/"Level 0 - Router/SECURITY.md"; s.write_text(re.sub(r"(?m)^salt=.*\nhash=.*$",f"salt={salt}\nhash={h}",s.read_text(encoding="utf-8")),encoding="utf-8")
PY
}
for r in 4.0.0 4.0.1 4.0.2 4.0.3 4.0.4; do old $r $T/o$r; V="$T/o$r/Obsidian Palace"; echo "My own note, $r" >> "$V/Noteboard.md"; N=$(sha256sum "$V/Noteboard.md" "$V/Home.md" "$V/Level 1 - Topics/"*.md); X=$($U look --vault "$V" --name Mira); no "$X" "THEY CHANGED" "$r: nothing counts as their change"; ok "$X" "^From $r to" "$r: it knows where the palace stands"; mkdir $T/x$r; ok "$($U make --vault "$V" --name Mira --out $T/x$r)" "to $R" "$r: it writes the update"; cp -r $T/x$r/. "$V/"
  check "$V" "$r: the check says OK"; same "$(sha256sum "$V/Noteboard.md" "$V/Home.md" "$V/Level 1 - Topics/"*.md)" "$N" "$r: their notes are untouched"; ok "$($U look --vault "$V")" "up to date: $R" "$r: now it is up to date"; ok "$(cd "$V" && echo "an owl on the roof a fox by the gatte" | python3 "$C" "$S")" "^PASS" "$r: the old passphrase still passes, with a slip"; no "$(grep -rn '@@\|<<<<<<<\|\[user\]' "$V/Level 0 - Router" --include=*.md | grep -v SETUP.md)" "." "$r: no marks are left"; done
V="$T/o4.0.0/Obsidian Palace"; cd "$V"; X=$(js make "$W" 2>/dev/null || echo "$W" | python3 "$C" set); ok "$(echo "$X" | lock set)" "older kind is set" "an older passphrase is checked before a new one is set"; ok "$(echo "$X" | lock set --after-pass)" "passphrase is set" "after that the window's lock takes its place"; check "$V" "the check says OK"; cd $T
X=$(unzip -p "$V/Level 4 - Outcache/rules before $R.zip" "$S"); ok "$X" "^salt=0123" "the old files are in the zip"; no "$X" "vault_lock" "as they were"

echo "== 7 updates of a palace with own changes"
old 4.0.3 $T/own; V="$T/own/Obsidian Palace"; python3 - "$V" <<'PY'
import sys,re; v=sys.argv[1]+"/Level 0 - Router/"
def c(f,a,b): s=open(v+f,encoding="utf-8").read(); assert s.count(a)>=1,(f,a); open(v+f,"w",encoding="utf-8").write(s.replace(a,b,1))
c("PROTOCOL.md","## 1.3 Session routine","## 1.35 My own rule\n\nEvery note starts with the weather.\n\n## 1.3 Session routine"); c("SECURITY.md","ask in one plain line, with no hint.","ask in one plain line, with a smile.")
s=open(v+"SECURITY.md",encoding="utf-8").read(); open(v+"SECURITY.md","w",encoding="utf-8").write(s.replace("**Setting: `open`**","**Setting: `ask`**"))
PY
X=$($U look --vault "$V" --name Mira); ok "$X" "both changes fit together *$L0/PROTOCOL.md" "a change beside the new text is kept by itself"; ok "$X" "same lines: ask *$L0/SECURITY.md" "a change in the same lines asks"; same "$(grep -c THEY <<<"$X")" 2 "and nothing else counts as changed"
X=$($U card --vault "$V" --name Mira); ok "$X" "You changed PROTOCOL yourself" "the card names the kept change"; ok "$X" "You changed SECURITY yourself,</b> in the same lines" "and the one to decide"; ok "$X" "Your palace today" "it compares today and after"; ok "$($U text --vault "$V" --name Mira)" "today: You type it into the chat" "the same in plain lines"; ok "$($U diff SECURITY --vault "$V" --name Mira)" "with a smile" "diff shows their words"
mkdir $T/oo; ok "$($U make --vault "$V" --name Mira --out $T/oo)" "NOT DONE.*same lines" "it writes nothing before they decide"; same "$(find $T/oo -type f | wc -l)" 0 "really nothing"; $U make --vault "$V" --name Mira --out $T/oo --take "$S" >/dev/null; cp -r $T/oo/. "$V/"; check "$V" "after the decision the check says OK"
ok "$(cat "$V/$L0/PROTOCOL.md")" "starts with the weather" "their rule is still there"; ok "$(cat "$V/$S")" 'Setting: `ask`' "their setting too"; ok "$(cat "$V/$S")" "^salt=0123" "their passphrase too"; ok "$($U look --vault "$V")" "up to date: $R" "a kept change does not ask for the update again"
old 4.0.1 $T/keep; V="$T/keep/Obsidian Palace"; echo "Mira adds a line." >> "$V/Manual.md"; mkdir $T/ko; ok "$($U make --vault "$V" --name Mira --out $T/ko --keep "Manual.md")" "to $R" "a file can be left as it is"; no "$(find $T/ko -name Manual.md)" "." "and is not written"; ok "$($U make --vault "$V" --name Mira --out $T/ko --keep "Identity.md")" "NOT DONE" "only rule files can be named"

echo "== 8 the pictures"
for c in welcome desktop folder project chat lamps passphrase ready ramparts done newkey; do $G card $c --name Mira --place "/Users/mira/Documents" | python3 -c "
import sys,html.parser
class H(html.parser.HTMLParser):
    n=[]; bad=0; ids=[]
    def handle_starttag(s,t,a): a=dict(a); s.ids+=[a['id']] if 'id' in a else []; t in ('br','link','input') or s.n.append(t)
    def handle_endtag(s,t): s.bad+= not s.n or s.n.pop()!=t
h=H(); x=sys.stdin.read(); h.feed(x)
print('  ok   card $c' if not h.n and not h.bad and len(x)<3000 and x.count('integrity=')==2 and h.ids.count('win')==1 and h.ids.count('scene')<=1 else '  FAIL card $c')"; done
for c in welcome desktop folder project chat lamps passphrase ready ramparts done; do ok "$($G text $c --name Mira)" "heart" "text $c"; done
for f in css js; do ok "$($G card done)" "obsidian.$f\" integrity=\"sha384-$(openssl dgst -sha384 -binary $A/obsidian.$f | base64 -w0)\"" "the fingerprint of obsidian.$f fits the file"; done; ok "$(cat $A/obsidian.js)" "LOCK=\"sha384-$(openssl dgst -sha384 -binary $A/lock.js | base64 -w0)\"" "the fingerprint of lock.js fits the file"
no "$($G card welcome)" "0000000000000000" "the pictures come from a real commit"; ok "$($G card ready --name "O'Neil <b>")" "NOT DONE" "a name cannot break a card"; ok "$($G card ready --name "O'Neil & Co")" "O&#x27;Neil &amp; Co" "signs in a name are shown as signs"; ok "$($G card open --line 'x"><script>')" "NOT DONE" "nor can a line"; ok "$($G card passphrase --lang sk)" 'data-lang="sk"' "the window's language"
} 2>&1 | tee $LOG
echo; echo "ok: $(grep -c '^  ok ' $LOG)   FAIL: $(grep -c '^  FAIL ' $LOG)"; ! grep -q '^  FAIL ' $LOG
