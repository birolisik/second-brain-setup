# Second Brain — your own knowledge vault with Claude Code

**English** · [Türkçe](README.tr.md)

Your notes, conversations, decisions and rules build up in one folder. **Claude** reads them, keeps them in order, links them together, and doesn't have to get to know you from scratch in every session. Setup takes **one message**: Claude asks you a few questions, installs any missing programs and prepares your vault.

> Everything stays on your computer as plain Markdown files. There is no server and no extra account.

**It works in your language.** The files in this repo are in English. During setup you choose a language, and Claude talks to you and writes your notes in it.

**Contents:** [How it works](#how-it-works) · [Setup](#setup) · [First week](#first-week) · [Everyday use](#everyday-use) · [Bring in your sources](#bring-in-your-sources) · [Example wiki page](#example-wiki-page) · [Rules](#rules) · [Automatic safeguards](#automatic-safeguards) · [Health check and backup](#health-check-and-backup) · [Folders](#folders) · [Updating](#updating) · [Add your own agents](#add-your-own-agents-and-skills) · [Privacy](#privacy) · [Troubleshooting](#troubleshooting) · [FAQ](#faq)

## How it works

```
 raw/            →     wiki/              →     you ask
 raw sources           lasting knowledge        Claude answers from the wiki first
 (ChatGPT, Notion,     (who you are, work,
  notes, web)           projects, decisions)
        ↑                    ↑
   you put them in     only the "librarian" agent writes,
                       with your approval
```

- **A raw source is processed once**, and the knowledge builds up in wiki pages (Andrej Karpathy's "LLM Wiki" idea). The same question isn't researched again every time.
- **Approval gate:** a new fact about you or a new rule doesn't become lasting knowledge until you approve it; it first waits in `inbox/` as a proposal.
- **Every piece of knowledge carries its source:** which conversation, which document, which date.
- **Secrets stay out:** passwords, keys and tokens aren't written to files; an automatic scan runs before every save (commit).
- **Continue where you left off:** a short card is written at the end of a session, and the next one starts from it.
- **Few tokens:** in each session Claude reads only a short core and the catalogue, and opens the rest when needed.

## Setup

**You need:** Windows, macOS or Linux · a Claude subscription · Claude Code.

1. **Install Claude Code** — the desktop app: [claude.ai/download](https://claude.ai/download) (Code tab), or the terminal version.
2. **Create an empty folder** for your second brain, for example `SecondBrain` in Documents. Start Claude Code in that folder.
3. **Paste this message:**

```
Read INSTALL.md at https://github.com/birolisik/second-brain-setup and set up my second brain in this folder.
```

Claude does the rest:

- It asks for your language, your name, what you do, what you expect from the vault and which sources you have.
- It installs Git, Python and (if you like) Obsidian if they are missing. Claude Code asks for your permission for each command; you only need to approve.
- If a step needs a password (Homebrew on a Mac, `sudo` on Linux), it gives you the command and you run it yourself.
- It fills in the vault from your answers, runs the health check and makes the first save.

When it's done, close Claude Code and open it again in the vault folder. Setup usually takes 10–20 minutes, mostly waiting for downloads.

## First week

The vault starts out empty, and the first week is about introducing yourself. In order:

1. **Correct your identity page.** `wiki/me/identity.md` was written from your setup answers. Read it and tell Claude what is missing or wrong ("add to my identity: …"). The change waits in `inbox/` as a proposal and goes in when you approve. This page is read in every session, so keep it short and right.
2. **Take in your first source.** The easiest is your ChatGPT or Claude export (see below). The librarian brings what it finds about you as proposals.
3. **Start taking notes.** Write whatever comes to mind as `note: …`. At the end of the day say `process the inbox`; the notes come up one by one.
4. **Open a project page.** Say "add my project X to the wiki" and describe it. The librarian opens a page in `wiki/projects/` with its status and date.
5. **Add your own rules.** For example "add a rule: always keep answers short".
6. **At the end of the week:** `run lint` (consistency scan) and `run a health check`. Take a first backup if you like.

## Everyday use

Say it in your own words and your own language; these are examples.

| You say | What happens |
|---|---|
| `note: …` | The note is saved as it is in `inbox/notes/` |
| `process the inbox` | Notes, proposals and web clippings come up one by one; what you approve goes into the wiki |
| Put a file into `raw/<type>/` and say `ingest it` | The source is processed (ingest: taking in) and the related wiki pages are updated |
| `import from gemini` | Gives you a ready-made prompt to get your knowledge out of another AI |
| `run lint` | Consistency scan: contradictions, outdated knowledge, claims without a source, pages nobody links to |
| `run a health check` | Shows whether backup, secret scan and the automatic safeguards work |
| `take a backup` | Takes the full backup (see below) |
| `close the session` | Writes down where you left off and saves the work |
| `continue where we left off` | Continues from the last card |
| `update` | Updates the engine if a new version is out |
| Any question | Answered from the wiki first; if the wiki doesn't have it, Claude says so instead of inventing something |

## Bring in your sources

**Your AI chat history.** If you have been talking to ChatGPT or Claude for years, this is the source that describes you best.

| Source | Where to get it | Where to put it |
|---|---|---|
| ChatGPT | Settings → Data controls → Export (a zip arrives by email) | `raw/chatgpt/` |
| Claude (claude.ai) | Settings → Privacy → Export data | `raw/claude/` |
| Notion | Settings → Export → Markdown & CSV | `raw/notion/` |

Menu names may change as the apps change. Unpack the zip, put it into the folder and tell Claude `ingest it`. A large export is processed in parts, and proposals come up after each part.

**Other AIs (Gemini, Perplexity …).** For apps without a full export, say `import from <app>`. Claude gives you a prompt to paste into that app ("list everything you know about me and how you know it"), and you bring the answer back. Guesses and inventions in the answer are caught at the approval gate. Details: `tools/import-ai/README.md`.

**Web pages.** If you install the official **Obsidian Web Clipper** in your browser and load the vault's template, a page you're reading lands in `inbox/web/` with one click. On `process the inbox` it moves to the archive, and what matters to you becomes a proposal. Setup: `tools/web-clipper/README.md`.

**Your own files.** PDFs, meeting notes, transcripts… Put them into a suitable folder under `raw/` and say `ingest it`.

## Example wiki page

After a few weeks a project page looks like this:

```markdown
---
title: Book translation
type: project
sensitivity: normal
updated: 2026-03-04
review_on: 2026-05-03
summary: The book being translated for the publisher; deadline, progress and decisions.
---
# Book translation

Translation of a 320-page novel for the publisher. (status: active, as of 2026-03-04) (source: user, session 2026-03-04)

## Progress
- 7 of 12 chapters are done. (source: user, session 2026-03-04)
- The deadline is 30 April. (previously 15 April, until 2026-02-20) (source: chatgpt 2026-02-20 a1b2c3)

## Decisions
- Character names will not be translated. (source: user, session 2026-01-28)
```

Every line says where it comes from, a changed fact keeps its old value, and anything that changes over time carries its status and date. The text is in your language; field names such as `title` and the words `source:` and `status:` stay in English because the tools read them.

## Rules

The vault comes with 14 rules (`engine/RULES.md`). In short:

| # | Rule | What it means |
|---|---|---|
| 1 | One writer | Only the librarian writes to the wiki; other agents leave proposals |
| 2 | Approval gate | New knowledge about you doesn't enter the wiki until you approve it |
| 3 | Source required | Every piece of knowledge carries its source and date |
| 4 | Volatile facts are dated | Prices, balances and follower counts are written with a date, or point to their source |
| 5 | Don't overwrite | The old value is kept as "(previously …)" |
| 6 | No inventing | Anything uncertain goes to `inbox/open-questions.md` as a question |
| 7 | No secrets | Passwords, keys and tokens aren't written; if seen, `[REDACTED]` |
| 8 | Forgotten means forgotten | A topic you want forgotten isn't stored anywhere |
| 9 | One save per job | Every change is a separate commit, so it's easy to undo |
| 10 | Status tag | Projects, jobs and the like carry their status; if unknown, "unclear", never assumed "active" |
| 11 | The past stays past | Old knowledge isn't written as "this is how it is now" without a current source |
| 12 | Session card | At the end of a session, where you left off is written on a short card |
| 13 | Context warning | When a session gets very long, Claude warns you and suggests a new one (long sessions use many tokens) |
| 14 | Open objection | If a request contradicts what is in the vault, Claude says so; you decide |

Add your own rules in the "Extra rules" section of `CLAUDE.md`, or by telling Claude "add a rule: …".

## Automatic safeguards

These run without you saying anything (Claude Code hooks, i.e. automatic triggers):

- **Session start:** when Claude opens, it sees your language, the last session card, the number of unsaved changes and the reading order. The same reminder comes after the context is compacted. If you turned on update notices, it checks once a day for a new version.
- **Lock for shared files:** if two Claude sessions are open in the same vault, they take turns writing to shared files such as `log.md` and `index.md` and saving (commit); one waits until the other is done.
- **Session end:** if there are unsaved changes when Claude finishes a reply, it is reminded once: save, and write the session card if needed.
- **Secret scan before each save:** before every commit the added files are scanned for passwords, API keys, tokens and private keys; if something is found, the save stops. Add false alarms to `tools/secret-allowlist.txt`.

If the session start, session end or lock script fails, it steps aside silently and doesn't block your session. Only the secret scan stops something: the save.

## Health check and backup

**`run a health check`** (or `python tools/health.py`) looks at five things and prints OK or WARN for each: the dates of the last backups, whether the secret scan is connected, whether there are secrets in the vault, whether the automatic safeguards are in place, and unsaved changes. It changes no files.

**Backups** are optional but recommended:

| Backup | What it contains | Where | Command |
|---|---|---|---|
| Full backup | Everything, with the whole history | A separate folder on your computer (ideally another disk) | `take a backup` or `python tools/backup.py full` |
| Off the computer | The same | USB / external disk | `python tools/backup.py full --target E:\backup` |
| Copy without private content | The vault without the private pages | Your own **private** GitHub repo | `python tools/backup.py github` (dry run first), `--push` sends it |

Before the GitHub copy is sent it goes through five checks: no private folders, no sensitive pages, no secrets, none of the **sensitive words** you listed (names, addresses, companies…), and no sentences leaked from private pages. If even one fails, nothing is sent. Details and how to restore: `tools/backup/README.md`.

## Folders

| Folder | What it holds |
|---|---|
| `raw/` | Raw sources; never edited |
| `wiki/` | Lasting knowledge; `wiki/me/identity.md` is the short core read in every session |
| `inbox/` | Proposals and open questions; `inbox/notes/` your raw notes, `inbox/web/` web clippings |
| `workspace/` | Drafts by agents, session cards |
| `agents/`, `.claude/agents/` | Agent definitions and the template for new agents |
| `.claude/skills/` | Skills; `vault-capture` handles commands such as "note: …" and "close the session" |
| `tools/` | Lint, health check, secret scan, backup, automatic safeguards |
| `engine/` | Shared rules and version (replaced by updates) |
| `index.md` | Catalogue of all wiki pages; Claude looks here first |
| `log.md` | Who did what and when |
| `config.json` | Your language, name and update notices |
| `CLAUDE.md` | **Your** file: your name and your own rules |

## Updating

When a new version is out, Claude tells you at the start of a session (if you turned that on). Just say **`update`**:

- Only the **engine** files are replaced (rules, tools, librarian, automatic safeguards).
- Your notes, your wiki and your `CLAUDE.md` are **not touched**.
- An engine file you changed isn't overwritten; Claude shows you the difference and asks: the new one, yours, or merge.
- A save point (commit) is made first, so you can go back if you don't like it.

Changes: [`CHANGELOG.md`](CHANGELOG.md).

## Add your own agents and skills

The template has no personal agents or skills, only the core (the librarian agent and the `vault-capture` skill). You grow the vault to fit your own work:

- **Agent:** copy `agents/_template.md`, or tell Claude "define an agent for this job". It goes into `.claude/agents/` and is listed in `agents/REGISTRY.md`. The rules apply to it too: it doesn't write to the wiki, it leaves proposals.
- **Skill:** lives in `.claude/skills/<name>/SKILL.md`. You can tell Claude "make this a skill".
- **`vault-capture` in a chat:** to say "note: …" in a Claude desktop chat as well, zip the `.claude/skills/vault-capture` folder and upload it as a skill.

**A few ideas:**

- Weekly summary: a short report from last week's log and cards.
- A writing agent with your tone: drafts of emails, posts and texts that follow the style rules in your wiki.
- A meeting-notes agent: takes a transcript into `raw/` and turns decisions and to-dos into proposals.
- A reading list: summaries by topic of the pages you clipped.
- A lead agent with specialists under it: one that understands the task and passes it to the right specialist.

## Privacy

- The vault is on your computer. When you work with Claude, the parts it reads are sent to Claude to be processed, as in any Claude Code session.
- Sensitive pages in `wiki/private/` (health, money, relationships) aren't quoted in anything that goes out (emails, posts, CV drafts).
- For a backup use a **private** GitHub repo or an external disk. Never push to this template repo; the setup doesn't connect your vault to it.
- If update notices are on, only the latest version number is read from GitHub, once a day at the start of a session. To turn it off, set `update_check` to `false` in `config.json`.

## Troubleshooting

**On Windows, `python` opens the Microsoft Store.** That's not the real Python but a Store shortcut. Tell Claude "install Python", then close and reopen Claude Code so it sees the new path.

**No card at the start of a session, or a hook error.** Say `run a health check`. If the "Claude hooks" line says WARN, show it to Claude; usually the name of the Python command (`python` / `python3`) is different, and `.claude/settings.json` has to be rebuilt.

**Setup stopped halfway.** Paste the same message again in the same folder. Claude sees that the folder isn't empty and asks; if setup had already finished, it refuses to install again. To be sure, delete the folder and start over.

**The secret scan stopped a save (commit).** The output says which file and what kind of value (masked). If it's a real secret, take it out of the file; if it's a false alarm, add the fingerprint from the output to `tools/secret-allowlist.txt`.

**"Another session holds the lock".** Another Claude session in the same vault is writing to a shared file; it usually clears within 30 seconds. If it was left by a crashed session, it expires after 10 minutes, or tell Claude "open the lock".

**A reminder about unsaved changes after a reply.** If the work is done, say "save it"; Claude writes the log line and commits.

**It asks for permission for every command.** That's how Claude Code keeps you safe: you see what will happen and approve it. You can allow safe commands you use often in the Claude Code settings.

## FAQ

**Do I need Obsidian?** No. Everything is plain files, and Claude works without it. Obsidian is nice for browsing your notes, following `[[links]]` between pages and using the web clipper.

**Does it work with other tools such as Codex or Gemini?** Yes, with limits. The vault is plain files, so any AI tool that can open the folder can read your notes and follow the rules; `AGENTS.md` in the root points them there (if a tool doesn't read it by itself, say "read AGENTS.md" in your first message). The secret scan before each save works everywhere because it is tied to git, and lint, health check and backup are ordinary Python commands. Specific to Claude Code: the session start and end hooks, the shared-file lock, the librarian agent, the `vault-capture` skill, and setup and updating with one message. It was tested with Claude Code only. Don't run two different tools in the same vault at the same time; the lock only works between Claude Code sessions.

**Can I change the language later?** Yes. Tell Claude, or change `language` in `config.json` and `CLAUDE.md`. Existing notes stay as they are unless you ask for a translation.

**How much space does it take?** An empty vault is less than 1 MB. What grows is the raw sources you add.

**Can I move my vault to another computer?** Yes. Copy the folder (or restore the full backup), open Claude Code in it on the new computer and say "run a health check".

**What if Claude writes something wrong?** New knowledge about you needs your approval, and every change is a separate save; you can say "undo the last change".

## License

MIT — see [`LICENSE`](LICENSE).
