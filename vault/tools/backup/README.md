# Backing up the vault

There are separate backups. All are optional, but recommended for a vault with private notes.

| Backup | What it contains | Where | When |
|---|---|---|---|
| Full backup (not encrypted) | Everything: the git history (bundle) and a mirror of the whole folder, private pages and raw exports included | `~/<vault-name>-backup`, or the folder in the `SECOND_BRAIN_BACKUP` environment variable (ideally a separate physical disk) | Once a week |
| Full backup, off the computer | The same | USB / external disk | Once a month, you plug it in |
| Copy without private content | Snapshot of HEAD without the paths in `github-exclude.txt`, the inbox proposals that target them and the related lines in `index.md`/`log.md` | Private GitHub repo (local copy: `~/<vault-name>-github`) | When you approve |

## Commands

Full backup to the main target (bundle + mirror + verification):

```
python tools/backup.py full
```

The same backup to a USB disk (use your disk's path instead of E:):

```
python tools/backup.py full --target E:\second-brain-backup
```

Prepare and check the copy without private content. This is a dry run, nothing is pushed:

```
python tools/backup.py github
```

Send the copy to GitHub, with your approval every time:

```
python tools/backup.py github --push
```

Dates of the last backups:

```
python tools/backup.py status
```

## Safety checks (github)

If one check fails, nothing is committed or pushed. The same checks run once more in the `pre-push` hook of the copy (a check before sending).

- **a)** The paths in the exclude list are not in the copy.
- **b)** No page has `sensitivity: high`.
- **c)** `scan_secrets.py` finds nothing.
- **d)** The words in `sensitive-words.txt` do not appear in the copy. The installer creates this file empty and you fill it in (one word per line; put `!` in front to make it case-sensitive). It is in `.gitignore`: it never goes to git or GitHub, only into the full backup.
- **e)** No line longer than 40 characters from the excluded wiki pages was copied as it is into another file.

On a false alarm, add the fingerprint from the output to `sensitive-allowlist.txt`. To treat another folder as private, add it to `github-exclude.txt`.

## Restore

- **From the bundle** (the whole history):

  ```
  git clone <backup-folder>\bundle\second-brain-YYYY-MM-DD.bundle MyBrain
  ```

  Then: `git config core.hooksPath tools/git-hooks`. Take files outside git (such as `.env` and `sensitive-words.txt`) from the mirror.
- **From the mirror:** copy the folder `<backup-folder>\mirror\` back as it is. `.git` is included.
- **From GitHub:** clone it. This copy has no private folders; add them from the full backup.
