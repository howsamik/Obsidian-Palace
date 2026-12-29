# In ChatGPT, Codex and Antigravity (beta)

The palace is the same folder in every app. What differs is how a card is drawn, how you reach the folder, and where its instructions stand. Say once, in the first milestone, that the palace is a beta in this app.

## Showing a card

`guide` and `update` find the app by themselves; if they take you for Claude, add `--app codex` or `--app antigravity`. They print what to do next: do exactly that.

**ChatGPT and Codex, in the desktop app.** Read the installed skill *Visualize* once in this chat; only its rules for *delivery* apply here, because these cards come finished. Then `guide card <name> --to "<folder>"`, where the folder is this chat's own visualization directory if it is among the writable roots, or else `.cards` under the current folder. The script writes the card as a file and prints one line that shows it. Put that line into your final answer, alone and exactly as printed, under your one to three sentences. Do not open, change or describe the file.

**Antigravity, in the desktop app.** Call the tool `palace_card` of this plugin's server `window` with the card's name and values, for example `{"card": "welcome", "lang": "de"}`. It draws the card itself; there is nothing to embed. If the tool is not there, the program behind it did not start: it needs Node.js and Python 3. Say so in one sentence and go on in words.

**Anywhere else** (a command line, an editor, the web, a phone), or when a card stays empty: `guide text <name>`.

A button's words come back as the person's next message. In ChatGPT a small question comes first, whether to send them. If they say that nothing happens when they press, ask them to write the words of the button.

## The milestones

**0. Welcome** as in SKILL.md.

**1. The heart.** You are on their computer already if you can list their Documents folder; without that, `guide card desktop`. Then `guide card folder --place "<the folder you would propose>"`. When they have chosen, write the palace straight there: `guide new --name "<name>" --out "<the chosen folder>"`. The app may ask them first, since the folder lies outside this chat's own: say in one sentence that they allow it. Then run `vault_check.py` there; it says `OK`.

**2. The keep.** `guide card project`: they open the folder *Obsidian Palace* as a project. There is no text to paste. `AGENTS.md` in the palace's folder holds the instructions, and the app reads it by itself.

**3. The lamps.** `guide card chat`: a new chat in that project, with the message "Set up the palace." The setup goes on there with `first-chat.md`.

If a palace is there already, made in Claude for example, nothing is written: they open its folder as a project, and that is all. Without an `AGENTS.md` in it, it needs the update first (the skill `obsidian-update`).

## Names

Where these pages say Claude, they mean you. Call yourself what this app calls you. In the palace's own files the system's name, *Claude Prime | Obsidian Palace*, stays.
