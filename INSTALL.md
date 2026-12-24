# INSTALL — setup recipe for Claude

> **Claude Code** reads this file and follows it step by step. If you are a person, see `README.md` (English) or `README.tr.md` (Türkçe).

Repo: `https://github.com/birolisik/second-brain-setup` · the `main` branch is always the latest released version.

## How you work (during the whole setup)

- **Talk to the user in their language.** Take it from their first message; you confirm it in Step 1. This file is in English, but everything you say, ask and write for the user is in their language.
- Keep it plain. Explain a technical term briefly: hook (an automatic check), commit (a save point), winget (the Windows program installer).
- Say in one sentence what you will do before each step. Before installing programs, **say what you will install and from where, and get approval** (one approval for all of them is fine).
- **Never ask** for passwords, tokens or card details. Give commands that need a password (sudo, the Homebrew installer) to the user to run in their own terminal.
- Use flags that accept a licence (such as `--accept-package-agreements`) only after the user says yes.
- Do not delete or overwrite any file; ask if the target folder is not empty.
- Never **connect the user's vault to this template repo with git** (no remote). The template is downloaded to a temporary folder and copied from there.
- If a step fails, stop, explain the error in plain words and suggest a fix; do not carry on by guessing.

## Step 0 — Welcome and look around

1. Explain briefly: "I'm going to set up a second brain for you: your notes, sources and rules in one folder, which Claude reads and keeps in order. First a few questions, then any missing programs, then the setup. It takes 10–20 minutes. Claude Code will ask for your permission for each command; you only need to approve."
2. Find the operating system (Windows / macOS / Linux) and the package manager:
   - Windows: `winget --version` (if missing, no problem; Step 2 has the official installers)
   - macOS: `brew --version` (if missing, see Step 2)
   - Linux: `apt --version` or `dnf --version`

## Step 1 — First questions (multiple choice)

Ask all at once with AskUserQuestion:

1. **Which language should I use for our conversations and your notes?** Options: the language the user is writing in (recommended) · English (or, if they write in English, another common one). The user can type any other. Folder names and the template files stay in English in every case.
2. **Where should the vault go?** "The folder that is open now" (give its path; recommended if it is empty) · "A new 'SecondBrain' folder in Documents". The user can type another path.
3. **Install Obsidian?** (A free app for browsing the notes, optional.) "Yes (recommended)" · "No, maybe later".
4. **Tell you when a new version is out?** "Yes (recommended)": at the start of a session, once a day, only the version number is read from GitHub; your notes go nowhere. · "No".

## Step 2 — Install missing programs

Check each program first; skip it if it is there. List what is missing, get approval, install.

| Program | Check | Windows (winget) | macOS (brew) | Linux (Debian/Ubuntu) |
|---|---|---|---|---|
| Git | `git --version` | `winget install --id Git.Git -e --source winget` | `xcode-select --install` or `brew install git` | `sudo apt install -y git` (the user runs it) |
| Python 3.10+ | `python --version`, `python3 --version` | `winget install --id Python.Python.3.12 -e --source winget` | `brew install python` | `sudo apt install -y python3` (the user runs it) |
| Obsidian (if wanted) | Windows: `winget list --id Obsidian.Obsidian` · macOS: is `/Applications/Obsidian.app` there | `winget install --id Obsidian.Obsidian -e --source winget` | `brew install --cask obsidian` | `flatpak install -y flathub md.obsidian.Obsidian` or the AppImage from obsidian.md |

Watch out:
- **If `python` opens the Microsoft Store on Windows** or prints nothing, it is not the real Python but a Store shortcut; install Python with the command above.
- **After an install on Windows** the new program may not be visible in the same window. Refresh the path in PowerShell: `$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')`, then check again. If it is still not visible, use the full path (Python is usually at `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`).
- **No brew on macOS:** the Homebrew installer asks for a password. Give the user the official command from brew.sh to run in Terminal and carry on when it is done. If they don't want it: `xcode-select --install` for Git, the installer from python.org for Python.
- If winget asks about a licence, tell the user; if they say yes, add `--accept-package-agreements --accept-source-agreements`.
- **No winget on Windows** (Windows Sandbox, some company computers, older Windows 10): do not try to install winget. Let the user install what is missing with the official installers, and give only these addresses:
  - Git: `https://git-scm.com/download/win` → "64-bit Git for Windows Setup", default options.
  - Python: `https://www.python.org/downloads/windows/` → latest 3.x "Windows installer (64-bit)"; on the first screen tick **"Add python.exe to PATH"**.
  - Obsidian (if wanted): `https://obsidian.md/download`.
  When the user says it is done, refresh the path (command above) and check again. Do not suggest installers from other sites.

At the end of this step `git --version` and Python (3.10 or newer) must work. Below, PY stands for the Python command that works (`python` or `python3`).

## Step 3 — Getting to know the user (free text)

Ask in one message, numbered; the user can answer in one reply and skip anything:

1. What is your name? How should I address you?
2. Who are you, briefly? (Work, city, main roles in your life; as much as you like.)
3. What work, projects or interests keep you busy now?
4. What do you want from this second brain? (E.g. "not forgetting what I did", "collecting ideas", "keeping work knowledge in order".)
5. Do you have sources to bring in? (ChatGPT / Claude / Notion export, notes, documents.)
6. How should Claude behave with you? Write your rules if you have any. (E.g. "keep answers short", "ask before you act".)
7. Optional: a name and email for git (only visible in the history on this computer; if you skip it, your name and a local address are used).

If an answer contains something sensitive such as a password or an ID number, do not write it down; tell the user. Do not add anything the user did not say; what they skip stays empty.

## Step 4 — Download the package and install

1. Download the template to the temporary folder of the operating system (not into the vault):
   `git clone --depth 1 https://github.com/birolisik/second-brain-setup.git "<TEMP>/second-brain-package"`
2. Write the answers to `<TEMP>/second-brain-answers.json` as UTF-8:
   ```json
   {"language": "", "name": "", "call_me": "", "about": "", "work": "", "expectations": "", "sources": "",
    "extra_rules": ["..."], "update_check": true, "git_name": "", "git_email": ""}
   ```
   Keep the keys in English. Write `language` as the language calls itself (`English`, `Türkçe`, `Deutsch`) and the texts in the user's language, tidied up but in their own words; make nothing up.
3. Install: `PY "<TEMP>/second-brain-package/install.py" --target "<VAULT PATH>" --answers "<TEMP>/second-brain-answers.json"`
   - Exit 2 + "not empty": tell the user what is in the folder; if they agree, run again with `--allow-non-empty`. If it says "already a second brain", offer an update instead (UPDATE.md).
   - Exit 4: the vault was installed but the first commit failed; show the error, fix it, then try `git add -A` + `git commit -m "install"`.
   - If `kept_existing_files` in the output is not empty, tell the user.
4. Delete the temporary folder and the answers file (it contains personal information).

## Step 5 — Verify

In the vault folder: `PY -I -X utf8 tools/health.py`. On a new vault three warnings about backups are expected; explain them in plain words. Do not finish with any other warning unresolved.

## Step 6 — Obsidian (if installed)

Open Obsidian. On first start the user chooses "Open folder as vault" and picks the vault folder; describe this to them.

## Step 7 — Finish

Give the user a short summary in their language:
- Where the vault is, which version was installed, which programs were installed.
- **"Close Claude Code and open it again in the vault folder."** (The hooks, i.e. the automatic checks at the start and end of a session, only work in a new session, and newly installed programs are only visible then.)
- 3 sentences to try, in the user's language:
  - `note: I set up my second brain today` → saved in `inbox/notes/`
  - put a ChatGPT export into `raw/chatgpt/` and say `ingest it` (take it in)
  - `close the session` → where you left off is written down for the next session
- Backup: the notes are only on this computer. If they want a backup: `tools/backup/README.md` (a **private** GitHub repo or an external disk). Never push to the template repo.
- When a new version is out, saying `update` to Claude is enough.
