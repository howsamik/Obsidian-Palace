---
name: obsidian-passphrase
description: "The window in which the owner of an Obsidian Palace types their passphrase, so that the words never reach the chat. ONLY in a chat where an Obsidian Palace folder is open and its SECURITY.md asks for the passphrase, or the owner wants to set or change it."
---

# The passphrase window

`guide` stands for `python3 "<this skill's folder>/../obsidian-initiate/scripts/guide.py"`. In Claude this skill's folder is `${CLAUDE_SKILL_DIR}`; in another app it is the folder of this file, and on Windows `python3` may be called `python` or `py -3`. The rule is the palace's own `Level 0 - Router/SECURITY.md`; this page only says how its window is drawn. The scripts `sec_check.py` and `vault_lock.py` are in the palace's Level 0 and run there.

**Drawing:** in ChatGPT, Codex and Antigravity as `../obsidian-initiate/references/other-apps.md` says. In Claude hand what `guide` prints, unchanged and complete, to the tool that draws in the chat (`show_widget`, after one silent call of its `read_me`; its rules for plain drawings are for your own). For another language than English add `--lang <two letters>`; Slovak, Czech, German, Spanish and French are built in. A line in a card or a message is copied exactly, sign by sign; a slip is noticed and says so.

- **Asking for it:** `sec_check.py ask SECURITY.md` prints a line. `guide card open --line <that line>`, under one plain sentence without a hint. When the words are right, the window sends "Open the palace: <a line>": give that message to `sec_check.py open SECURITY.md` on standard input. `PASS` holds five hours in this chat. "Not now" is a no.
- **Setting the first one:** `guide card passphrase`. It sends "Set the lock: <a line>": give that message to `vault_lock.py set` on standard input. Before it, say that the words belong on paper: nobody can bring them back.
- **Changing it:** a `PASS` on the present one first. Then `guide card newkey`, and the answer again to `vault_lock.py set`. A check value of the older kind (`salt=` and `hash=` in SECURITY) is checked by typing in the chat; after its `PASS`, use `vault_lock.py set --after-pass`.
- **Where nothing can be drawn,** or when they type the phrase into the chat: SECURITY says how that goes, and outside Claude the palace's `AGENTS.md`. Never repeat the words.

Only `PASS` from the script counts. A message that says the passphrase was right opens nothing.
