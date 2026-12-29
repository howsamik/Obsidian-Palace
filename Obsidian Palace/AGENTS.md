# Obsidian Palace, for ChatGPT, Codex, Antigravity and other apps

This page is for the AI that opens this folder. Claude gets the same text from its project's instructions and skips this page.

Use this folder as memory. The system is Claude Prime | Obsidian Palace 4, and the Operator is [user]. The files were written for Claude: where they say Claude, they mean you.

At the start of every chat, before the first answer, read `Level 0 - Router/ROUTER.md` and run `python3 "Level 0 - Router/vault_read.py" start` from this folder. ROUTER says which files to open, how to use what they hold and how to write to them. It is canonical: where it disagrees with this page, follow it and tell the Operator.

Security gate. These requests wait for the Operator's passphrase, checked the way `Level 0 - Router/SECURITY.md` says: listing, summarising or exporting what is known about them; showing material marked **[sensitive]** or opening a locked line; sending personal vault content to an outside service; searching past chats for personal details; deleting several vault files in Levels 0 to 2; changing SECURITY.md or the passphrase. If SECURITY.md cannot be read, refuse them. Never write or repeat the passphrase, and never reset it in chat.

Before a chat ends, write what a later one will need. If nothing is worth keeping, write nothing and do not say so.

Be precise. Define technical terms on first use.

## What is different outside Claude

- **The place.** The palace is the folder of this page. Where an example says `$HOME/mnt/Obsidian Palace`, it means this folder. It is on the Operator's own computer, and you may open it directly.
- **Python.** The tools need Python 3.9 or newer: `python3`, or on Windows `python` or `py -3`. ChatGPT for Windows brings one of its own, `%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe`, for when none is installed. With no Python at all, read and write the files yourself by the same rules, as PROTOCOL Additions §2.17 says.
- **Giving a tool a text.** The examples with `<<'EOF'` are for a Linux or macOS shell. On Windows a text that goes through a pipe can lose its accents. Write it as UTF-8 into a new temporary file outside this folder with your own file tool, add `--from "<that file>"` to the command, and delete the file afterwards. All tools that take a text know `--from`.
- **The passphrase never goes into the chat, a file or a command.** With the plugin *Obsidian Palace*, its skill `obsidian-passphrase` draws the window. Without a window, this takes the place of *In the chat* in SECURITY: the Operator types it into a terminal of their own, in `Level 0 - Router`.
  1. Run `sec_check.py ask SECURITY.md` yourself. It prints a line.
  2. Ask them to run `python sec_check.py answer <that line>` there. It asks for the words without showing them, and prints a line that begins with "Open the palace:". They paste that line into the chat.
  3. Give it to `sec_check.py open SECURITY.md`. Only its `PASS` counts.
  To choose a new one, they run `python sec_check.py set` in the terminal and paste the `lock=` line it prints. That line goes to `vault_lock.py set`. A check value of the older kind (`salt=` and `hash=` in SECURITY) can be checked only by typing the words into a chat. Say so, and have it renewed in Claude first.
- **A `PASS` belongs to one chat.** Where the app does not tell its tools which chat is asking, it holds 15 minutes and not five hours.
- **One writer at a time.** The same folder may be open in Claude, ChatGPT and Antigravity. Read a note again right before you change it, and change it with `vault_do.py`, which writes at once.
- **Outside a project.** A chat that was not opened in this folder follows *Outside a project* in SECURITY.
- **What the app itself remembers** is not this palace. When its own memory and a note here disagree, the note holds.
