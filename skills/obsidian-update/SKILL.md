---
name: obsidian-update
description: "Updates the rules and tools of an Obsidian Palace to release 4.2.0 and keeps what its owner changed. ONLY in a chat where an Obsidian Palace folder is open: when the owner asks for an update, or once, as an offer, when the palace's start names an older release or none and the chat has no task of its own."
---

# Updating an Obsidian Palace

`update` stands for `python3 "<this skill's folder>/scripts/update.py"`. In Claude this skill's folder is `${CLAUDE_SKILL_DIR}`; in another app it is the folder of this file, and on Windows `python3` may be called `python` or `py -3`. It compares three texts of every rule file: how it was delivered, how it is in this palace, and how it is in the new release. A file that nobody changed is replaced; a change that the owner made is kept and joined with the new text; where both touch the same lines, the owner decides. Notes, projects, preferences and logs are never touched.

1. **Look.** `update files` lists the files it needs. In a cloud session copy those that exist out of the palace into one folder of your workspace, with their folders kept (`device_stage_files`); in a session on the computer itself, use the palace directly. Then `update look --vault <that folder>`, with `--name "<the owner's name as it stands in the rules>"` when it asks for one.
2. **Show.** `update card --vault <folder>` prints the card: what the palace does today, what changes, and what the owner changed themselves. In Claude hand it, unchanged and complete, to the tool that draws in the chat (`show_widget`, after one silent call of its `read_me`; its rules for plain drawings are for your own); in ChatGPT, Codex and Antigravity do as `../obsidian-initiate/references/other-apps.md` says. In another language than English, translate its words, those in `data-title` included, and leave links and fingerprints alone. Where nothing can be drawn, give `update text`. Say at most one sentence beside it, and wait.
   - *Tell me more*: `update diff "<file>"` shows both sides for a file they changed. Explain in plain words what each change means for them, a sentence or two for each; no code unless they ask.
   - *Not now*: leave it, and do not raise it again in this chat.
3. **Passphrase.** Changing SECURITY and its script is gated by the palace's own rule: where a passphrase is set, it is checked first, the way the palace does it today.
4. **Decide collisions.** For each file marked *ask*, tell the owner in plain words what they changed and what the release changes in the same place. Offer three ways: keep theirs, take the new text, or both together. For both, write the joined text yourself, show the lines in question, and use it after their yes.
5. **Write.** `update make --vault <folder> --out <a new empty folder>`, with `--keep "<file>"`, `--take "<file>"` or `--with "<file>=<path>"` for what was decided. Bring what it lists to the same places in the palace, the zip with the old files first. Before that, make sure that none of these files changed since you copied them.
6. **Finish.** Run `vault_check.py` in the palace. Add the entry that the script names to the Changelog with `vault_do.py`, with what the owner decided. Say in two or three sentences what is new for them. With an older passphrase, offer once to set it anew in the window (the skill `obsidian-passphrase`): that is what lines that can be locked need.

If something fails half-way, put the old files back from the zip and say so.
