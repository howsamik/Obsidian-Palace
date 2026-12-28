#!/usr/bin/env python3
"""The passphrase of Claude Prime | Obsidian Palace. The rule is SECURITY.md, beside this file.

  python3 sec_check.py ask SECURITY.md   the line that the passphrase window needs, good for one answer within half an hour
  python3 sec_check.py open SECURITY.md  the window's answer ("Open the palace: ...") on standard input; PASS or FAIL
  python3 sec_check.py SECURITY.md       the typed text on standard input, where no window can be drawn; PASS or FAIL
  python3 sec_check.py set               a new phrase on standard input; prints its lock= line (vault_lock.py set writes it down)

The words are stored nowhere. SECURITY keeps a lock: a random key, itself locked with the phrase (scrypt, AES-256-GCM), and
that key's public half (X25519). Whoever knows the phrase can open the key; the key opens the locked lines (vault_lock.py).
A check value of the older kind, salt= and hash=, still works. Nothing needs to be installed.
Changing this file is gated like changing SECURITY.md itself.
"""
import base64, hashlib, hmac, json, os, pathlib, re, secrets, sys, tempfile, time, unicodedata
OPEN_HOURS, ASK_MINUTES = 5, 30

# ---- small, plain versions of X25519, AES-256-GCM and HKDF; the library `cryptography` is used where it is there
try:
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey as _Priv, X25519PublicKey as _Pub
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM as _GCM
    from cryptography.hazmat.primitives import serialization as _s
except Exception:
    _Priv = None
_P = 2 ** 255 - 19
def _ladder(k, u):
    k = int.from_bytes(k, "little") & ((1 << 254) - 8) | (1 << 254); x1 = int.from_bytes(u, "little") & ((1 << 255) - 1)
    x2, z2, x3, z3, swap = 1, 0, x1, 1, 0
    for t in range(254, -1, -1):
        b = (k >> t) & 1
        if swap ^ b: x2, x3, z2, z3 = x3, x2, z3, z2
        swap = b
        A, B, C, D = x2 + z2, x2 - z2, x3 + z3, x3 - z3
        AA, BB, DA, CB = A * A % _P, B * B % _P, D * A % _P, C * B % _P
        E = AA - BB; x3 = (DA + CB) ** 2 % _P; z3 = x1 * (DA - CB) ** 2 % _P; x2 = AA * BB % _P; z2 = E * (AA + 121665 * E) % _P
    if swap: x2, z2 = x3, z3
    return (x2 * pow(z2, _P - 2, _P) % _P).to_bytes(32, "little")
def public(k):
    if _Priv: return _Priv.from_private_bytes(k).public_key().public_bytes(_s.Encoding.Raw, _s.PublicFormat.Raw)
    return _ladder(k, (9).to_bytes(32, "little"))
def shared(k, pub):
    return _Priv.from_private_bytes(k).exchange(_Pub.from_public_bytes(pub)) if _Priv else _ladder(k, pub)
def _x(a): return ((a << 1) ^ 0x1b) & 0xff if a & 0x80 else a << 1
def _box():
    p = q = 1; box = [0] * 256
    while True:
        p ^= _x(p); q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 0xff
        if q & 0x80: q ^= 0x09
        r = lambda n: (q << n | q >> (8 - n)) & 0xff
        box[p] = q ^ r(1) ^ r(2) ^ r(3) ^ r(4) ^ 0x63
        if p == 1: break
    box[0] = 0x63; return box
_S = _box()
def _keys(key):
    w = [list(key[i:i + 4]) for i in range(0, 32, 4)]; c = 1
    for i in range(8, 60):
        t = list(w[i - 1])
        if i % 8 == 0: t = [_S[b] for b in t[1:] + t[:1]]; t[0] ^= c; c = _x(c)
        elif i % 8 == 4: t = [_S[b] for b in t]
        w.append([a ^ b for a, b in zip(w[i - 8], t)])
    return [sum(w[i:i + 4], []) for i in range(0, 60, 4)]
def _aes(ks, block):
    s = [a ^ b for a, b in zip(block, ks[0])]
    for r in range(1, 15):
        s = [_S[s[(i + 4 * (i % 4)) % 16]] for i in range(16)]
        if r < 14:
            o = []
            for c in range(0, 16, 4):
                a = s[c:c + 4]; t = a[0] ^ a[1] ^ a[2] ^ a[3]; o += [a[i] ^ t ^ _x(a[i] ^ a[(i + 1) % 4]) for i in range(4)]
            s = o
        s = [a ^ b for a, b in zip(s, ks[r])]
    return bytes(s)
def _gcm(key, nonce, data, aad, seal):
    ks = _keys(key); h = int.from_bytes(_aes(ks, bytes(16)), "big"); pad = lambda b: b + bytes(-len(b) % 16)
    out = b"".join(bytes(a ^ b for a, b in zip(data[i:i + 16], _aes(ks, nonce + (i // 16 + 2).to_bytes(4, "big")))) for i in range(0, len(data), 16))
    c = out if seal else data; y = 0; m = pad(aad) + pad(c) + (8 * len(aad)).to_bytes(8, "big") + (8 * len(c)).to_bytes(8, "big")
    for i in range(0, len(m), 16):
        x = y ^ int.from_bytes(m[i:i + 16], "big"); v, z = h, 0
        for k in range(127, -1, -1):
            if x >> k & 1: z ^= v
            v = v >> 1 ^ (0xe1 << 120 if v & 1 else 0)
        y = z
    return out, bytes(a ^ b for a, b in zip(y.to_bytes(16, "big"), _aes(ks, nonce + b"\0\0\0\1")))
def seal(key, nonce, data, aad=b""):
    if _Priv: return _GCM(key).encrypt(nonce, data, aad)
    out, tag = _gcm(key, nonce, data, aad, True); return out + tag
def unseal(key, nonce, data, aad=b""):
    """The text, or ValueError when the key is not the right one."""
    if _Priv:
        try: return _GCM(key).decrypt(nonce, data, aad)
        except Exception: raise ValueError("wrong key")
    out, tag = _gcm(key, nonce, data[:-16], aad, False)
    if not hmac.compare_digest(tag, data[-16:]): raise ValueError("wrong key")
    return out
def derive(secret, info):
    return hmac.new(hmac.new(bytes(32), secret, hashlib.sha256).digest(), info + b"\1", hashlib.sha256).digest()

# ---- lines: parts in base64url, joined by dots, and six signs at the end that show a slip in copying
def u64(b): return base64.urlsafe_b64encode(b).decode().rstrip("=")
def total(t): return u64(hashlib.sha256(t.encode()).digest())[:6]
def line(*parts): t = ".".join(u64(b) for b in parts); return t + "." + total(t)
def parts(text, sizes):
    """The parts of the longest such line in the text; ValueError with the reason."""
    t = max(re.findall(r"[\w-]+(?:\.[\w-]+)+", text), key=len, default=""); body, _, end = t.rpartition(".")
    if not body or total(body) != end: raise ValueError("the line was copied with a mistake. Read the message again and copy it exactly.")
    out = [base64.urlsafe_b64decode(x + "=" * (-len(x) % 4)) for x in body.split(".")]
    if len(out) != len(sizes) or any(n and len(b) != n for b, n in zip(out, sizes)): raise ValueError("that is not the line this needs.")
    return out
LOCK = [16, 12, 48, 32]                                             # salt, nonce, the locked key, its public half

# ---- the phrase: accents off, small letters, then only letters and digits
def plain(s): return "".join(c for c in "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower() if c.isalnum())
def kek(phrase, salt): return hashlib.scrypt(phrase.encode(), salt=salt, n=2 ** 16, r=8, p=1, maxmem=2 ** 27, dklen=32)
def lock_of(doc):
    m = re.search(r"(?m)^lock=(\S+)\s*$", doc); return parts(m[1], LOCK) if m and m[1] != "none" else None
def old_of(doc):
    a, b = re.search(r"(?m)^salt=([0-9a-f]{32})\s*$", doc), re.search(r"(?m)^hash=([0-9a-f]{64})\s*$", doc)
    return (a[1], bytes.fromhex(b[1])) if a and b and int(b[1], 16) else None

# ---- what one chat keeps for a while: in the session's own home where it has one, else in the temporary folder
def corner(n):
    home = pathlib.Path.home(); base = home if "/sessions/" in str(home) + "/" else pathlib.Path(tempfile.gettempdir())
    return base / f".obsidian-palace-{n}-{os.getuid() if hasattr(os, 'getuid') else 0}.json"
def keep(n, d): f = corner(n); f.unlink() if f.exists() else None; f.touch(mode=0o600); f.write_text(json.dumps(d))
def kept(n):
    f = corner(n)
    if not f.exists(): return {}
    d = json.loads(f.read_text())
    if d.get("until", 0) < time.time(): f.unlink(); return {}
    return d
def passed(k, pub): keep("open", dict(until=time.time() + OPEN_HOURS * 3600, key=u64(k), of=u64(pub))); print("PASS")
def held(doc):
    """The key of the locked lines, while a PASS holds; None otherwise."""
    d, l = kept("open"), lock_of(doc)
    return base64.urlsafe_b64decode(d["key"] + "=") if d and l and d.get("of") == u64(l[3]) else None

# ---- the older check value, with its tolerance of two slips
def near(s):
    A = "abcdefghijklmnopqrstuvwxyz0123456789"
    for i in range(len(s) + 1):
        for c in A:
            yield s[:i] + c + s[i:]
            if i < len(s): yield s[:i] + c + s[i + 1:]
        if i < len(s): yield s[:i] + s[i + 1:]
        if i < len(s) - 1: yield s[:i] + s[i + 1] + s[i] + s[i + 2:]
def old_check(text, salt, want):
    t = re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", text).lower()); base = hashlib.sha256(salt.encode())
    def ok(s): h = base.copy(); h.update(s.encode()); return h.digest() == want
    if not 20 <= len(t) <= 120: return False
    if ok(t): return True
    one = list(near(t)); return any(ok(v) for v in one) or any(ok(w) for v in one for w in near(v))

def main(a):
    if a[:1] == ["set"]:
        t = plain(sys.stdin.read())
        if not 20 <= len(t) <= 120: sys.exit("NOT SET: the phrase has %d letters and digits; it needs 20 to 120 (spaces and punctuation are not counted)." % len(t))
        k, salt, nonce = secrets.token_bytes(32), secrets.token_bytes(16), secrets.token_bytes(12)
        print("lock=" + line(salt, nonce, seal(kek(t, salt), nonce, k, b"opal-lock"), public(k))); return
    mode = a.pop(0) if a[:1] in (["ask"], ["open"]) else "typed"
    if len(a) != 1: sys.exit(__doc__)
    doc = open(a[0], encoding="utf-8").read(); lock, old = lock_of(doc), old_of(doc)
    if not lock and not old: sys.exit("NOT DONE: no passphrase is set yet.")
    if mode != "typed" and not lock: sys.exit("NOT DONE: this palace has a check value of the older kind, which the window cannot use. Ask in the chat; after a PASS a new passphrase can be set in the window.")
    if mode == "ask":
        me = secrets.token_bytes(32); keep("ask", dict(until=time.time() + ASK_MINUTES * 60, key=u64(me))); print(line(lock[0], lock[1], lock[2], public(me))); return
    if mode == "open":
        e, nonce, sealed = parts(sys.stdin.read(), [32, 12, 48]); d = kept("ask")
        if not d: sys.exit("NOT DONE: this chat is not waiting for an answer, or it waited too long. Show the window again.")
        try: k = unseal(derive(shared(base64.urlsafe_b64decode(d["key"] + "="), e), b"opal-envelope"), nonce, sealed)
        except ValueError: k = b""
        if len(k) != 32 or public(k) != lock[3]: print("FAIL"); return
        corner("ask").unlink(); passed(k, lock[3]); return
    text = sys.stdin.read()
    if not lock: print("PASS" if old_check(text, *old) else "FAIL"); return
    t = plain(text)
    if not 20 <= len(t) <= 120: print("FAIL"); return
    try: passed(unseal(kek(t, lock[0]), lock[1], lock[2], b"opal-lock"), lock[3])
    except ValueError: print("FAIL")
if __name__ == "__main__":
    try: main(sys.argv[1:])
    except ValueError as x: sys.exit("NOT DONE: " + str(x))
