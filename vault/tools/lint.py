#!/usr/bin/env python3
"""Second brain lint script — Python standard library only.

Does the mechanical checks and leaves the work that needs judgement (contradictions,
correct wording) to the librarian, handing over the flagged lines.

Usage:
  python tools/lint.py            # print the report
  python tools/lint.py --write    # write the report to inbox/lint-YYYY-MM-DD.md

Exit code: 1 if there are errors, 0 if there are only warnings or questions.
"""
import datetime as dt, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIKI = os.path.join(ROOT, "wiki")
STALE_DAYS = 90
TYPES = {"me", "career", "project", "channel", "rule", "decision", "learning", "knowledge", "person", "private"}
FIELDS = ["title", "type", "sensitivity", "updated", "summary"]
TYPES_NEEDING_STATUS = {"project", "channel"}
# Review queue: pages of these types carry `review_on: YYYY-MM-DD` in the frontmatter (or `none` on a closed page).
# The value is this many days after the day the page was last checked.
REVIEW_DAYS = {"channel": 30, "project": 60, "career": 60, "person": 90}
# Layers the secret scan looks at (raw/ is left out; raw sources are scanned separately during ingest)
SCANNED = ["wiki", "inbox", "workspace", "agents", ".claude", "index.md", "log.md", "CLAUDE.md", "AGENTS.md"]
LIMITS = {"CLAUDE.md": 6000, "workspace/last-session.md": 3000}
CARD_LIMIT = 600
# A wiki page longer than this needs a table of contents near the top
TOC_LIMIT = 15000

DATE = re.compile(r"\b(20\d{2})-(\d{2})(?:-(\d{2}))?\b")
SOURCE = re.compile(r"\(source:([^)]*)\)")
STATUS = re.compile(r"\(status:\s*([^,)]+)([^)]*)\)")
LINK = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
HEADING_LINK = re.compile(r"\[\[([^\]|#]+)#([^\]|]+)")
# File paths inside the vault, in text and in source tags: a path that starts with a layer folder
FILE_PATH = re.compile(r"(?<![\w./~\\-])((?:raw|wiki|inbox|workspace|agents|tools|engine|\.claude)/[^\s`'\"()\[\],;|]*)")
PLACEHOLDER = re.compile(r"[*…<>{}]|YYYY|MM-DD|\bN\b|_N")
# Layers the path check looks at; log.md is history and lint reports and the archive are old, so they are left out
PATH_SCANNED = ["wiki", "inbox", "workspace", "agents", "index.md"]
# Present-tense wording. Notes are written in the user's language, so both English and Turkish are covered.
PRESENT = re.compile(r"(?i)\b(?:is|are|has|currently|still|works|runs|lives|uses)\b"
                     r"|\b[\wçğıöşü]*?(?:ıyor|iyor|uyor|üyor|yor)(?:um|sun|uz|sunuz|lar)?\b|\bvar\b|\bhâlâ\b")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def rel(path):
    return os.path.relpath(path, ROOT).replace("\\", "/")


def latest_date(text):
    """Return the newest date in the text; a month without a day counts as the 1st."""
    newest = None
    for y, m, d in DATE.findall(text):
        try:
            t = dt.date(int(y), int(m), int(d or 1))
        except ValueError:
            continue
        newest = t if newest is None or t > newest else newest
    return newest


def frontmatter(text):
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end < 0:
        return None, text
    fields = {}
    for s in text[3:end].strip().splitlines():
        if ":" in s:
            k, v = s.split(":", 1)
            fields[k.strip()] = v.strip()
    return fields, text[end + 4:]


def sections(body):
    """List of (heading, [(line_no, line)]); line numbers are relative to the body."""
    result, name, lines = [], "(intro)", []
    for i, s in enumerate(body.splitlines(), 1):
        if s.startswith("## "):
            result.append((name, lines))
            name, lines = s[3:].strip(), []
        elif s.strip() and not s.startswith("# "):
            lines.append((i, s))
    result.append((name, lines))
    return [b for b in result if b[1]]


class Report:
    def __init__(self):
        self.errors, self.warnings, self.questions, self.info = [], [], [], []


def wiki_pages():
    for base, _, names in os.walk(WIKI):
        for n in sorted(names):
            if n.endswith(".md"):
                yield os.path.join(base, n)


def check(today):
    r = Report()
    pages = {os.path.splitext(os.path.basename(p))[0]: p for p in wiki_pages()}
    index = read(os.path.join(ROOT, "index.md"))
    index_links = set(LINK.findall(index))
    incoming = {name: 0 for name in pages}
    newest_update = None

    for name, path in pages.items():
        g = rel(path)
        text = read(path)
        fm, body = frontmatter(text)
        offset = text[: len(text) - len(body)].count("\n")
        # 1. Frontmatter
        if fm is None:
            r.errors.append(f"`{g}` — no frontmatter")
            fm = {}
        missing = [a for a in FIELDS if not fm.get(a)]
        if missing:
            r.errors.append(f"`{g}` — missing frontmatter field: {', '.join(missing)}")
        if fm.get("type") and fm["type"] not in TYPES:
            r.errors.append(f"`{g}` — invalid type: {fm['type']}")
        if fm.get("sensitivity") and fm["sensitivity"] not in ("normal", "high"):
            r.errors.append(f"`{g}` — invalid sensitivity: {fm['sensitivity']}")
        if g.startswith("wiki/private/") and fm.get("sensitivity") != "high":
            r.errors.append(f"`{g}` — under wiki/private/ but sensitivity is not 'high'")
        updated = latest_date(fm.get("updated", ""))
        if fm.get("updated") and updated is None:
            r.errors.append(f"`{g}` — cannot read the updated date: {fm['updated']}")
        if updated:
            newest_update = updated if newest_update is None or updated > newest_update else newest_update
            if (today - updated).days > STALE_DAYS:
                r.warnings.append(f"`{g}` — not updated for {(today - updated).days} days ({updated})")
        # 1b. Review queue
        review = fm.get("review_on", "")
        if review and review != "none":
            review_date = latest_date(review)
            if review_date is None:
                r.errors.append(f"`{g}` — cannot read the review_on date: {review}")
            elif review_date <= today:
                r.warnings.append(f"`{g}` — due for review ({review_date}): are the statuses still right? After checking, "
                                  f"review_on = today + {REVIEW_DAYS.get(fm.get('type'), 60)} days")
        elif not review and fm.get("type") in REVIEW_DAYS:
            r.info.append(f"`{g}` — no review_on in the frontmatter (type {fm['type']}: "
                          f"{REVIEW_DAYS[fm['type']]} days; 'none' on a closed page)")
        # 2. Index
        if name not in index_links:
            r.errors.append(f"`{g}` — not in index.md")
        else:
            # index line: [[name]] `path` — title: summary
            m = re.search(r"\[\[" + re.escape(name) + r"\]\]\s*(?:`[^`]*`\s*)?—\s*(.+)", index)
            expected = f"{fm.get('title', '')}: {fm.get('summary', '')}"
            if m and fm.get("summary") and m.group(1).strip() != expected:
                r.warnings.append(f"`{g}` — the summary in index.md differs from the frontmatter")
        # 3. Links
        for target in LINK.findall(body):
            target = target.strip()
            if target not in pages:
                r.errors.append(f"`{g}` — broken link [[{target}]]")
            elif target != name:
                incoming[target] += 1
        # 4. Status tag present (project and channel pages)
        if fm.get("type") in TYPES_NEEDING_STATUS and "(status:" not in body:
            r.questions.append(f"`{g}` — {fm['type']} page without a status tag (rule 10). What is its status today?")
        # 4b. Table of contents on a long page: a ## section with at least 2 links to the page's own headings
        if len(text) > TOC_LIMIT:
            own = "[[" + name + "#"
            if not any(sum(s.count(own) for _, s in lines) >= 2 for _, lines in sections(body)):
                r.warnings.append(f"`{g}` — {len(text)} characters, limit {TOC_LIMIT}: no table of contents; "
                                  f"add a list of sections near the top (e.g. [[{name}#Heading|Heading]])")
        # 5. Sections without a source, old source + present tense, status tags
        for heading, lines in sections(body):
            if not any("source:" in s for _, s in lines):
                r.warnings.append(f"`{g}` › {heading} — no source in this section (rule 3)")
            for no, s in lines:
                line_no = no + offset
                for status, rest in STATUS.findall(s):
                    status = status.strip()
                    status_date = latest_date(rest)
                    if status.startswith("closed"):
                        continue
                    if status_date is None:
                        r.questions.append(f"`{g}:{line_no}` — status tag '{status}' has no date. Is it still valid?")
                    elif (today - status_date).days > STALE_DAYS:
                        r.questions.append(f"`{g}:{line_no}` — status tag '{status}' is {(today - status_date).days} "
                                           f"days old. Is it still valid?")
                sources = SOURCE.findall(s)
                if not sources or "(status:" in s:
                    continue
                source_date = latest_date(" ".join(sources))
                if source_date and (today - source_date).days > STALE_DAYS:
                    sentence = SOURCE.sub("", s)
                    hit = PRESENT.search(sentence)
                    if hit:
                        # content of a high-sensitivity page never goes into the report, only the line number
                        if fm.get("sensitivity") == "high":
                            quote = "(sensitive page, not quoted)"
                        else:
                            quote = '"' + re.sub(r"\s+", " ", sentence).strip()[:110] + '…"'
                        r.questions.append(f"`{g}:{line_no}` — source {source_date} ({(today - source_date).days} days) "
                                           f"but present tense ('{hit.group(0)}'): {quote} Is it still valid? (rule 11)")
    # 6. Orphan pages (no incoming link apart from the index)
    for name, n in incoming.items():
        if n == 0 and name != "identity":
            r.info.append(f"`{rel(pages[name])}` — no other wiki page links here (orphan)")
    # 7. In the index but without a file
    for name in sorted(index_links - set(pages)):
        r.errors.append(f"`index.md` — no page for [[{name}]]")
    m = re.search(r"Last updated:\s*(\S+)", index)
    index_date = latest_date(m.group(1)) if m else None
    if index_date and newest_update and newest_update > index_date:
        r.warnings.append(f"`index.md` — 'Last updated' is {index_date}, but there is a page dated {newest_update}")
    # 8. Broken links in the other layers
    for path in files(["inbox", "workspace"]):
        if path.endswith(".md") and "/archive/" not in rel(path):
            for target in LINK.findall(read(path)):
                if target.strip() not in pages:
                    r.warnings.append(f"`{rel(path)}` — broken link [[{target.strip()}]]")
    # 8b. File paths and heading links
    check_paths(r, pages)
    # 9. Size limits and session cards
    for name, limit in LIMITS.items():
        path = os.path.join(ROOT, name)
        if os.path.exists(path):
            n = len(read(path))
            if n > limit:
                r.warnings.append(f"`{name}` — {n} characters, limit {limit}")
    cards = os.path.join(ROOT, "workspace", "last-session.md")
    if os.path.exists(cards):
        for card in re.split(r"\n(?=## )", read(cards))[1:]:
            if len(card.strip()) > CARD_LIMIT:
                r.warnings.append(f"`workspace/last-session.md` — card is {len(card.strip())} characters, limit "
                                  f"{CARD_LIMIT}: {card.splitlines()[0][3:60]}")
    # 10. Format and order of log.md
    previous = None
    for no, s in enumerate(read(os.path.join(ROOT, "log.md")).splitlines(), 1):
        if not re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2} \|", s):
            continue
        if len(s.split("|")) < 4:
            r.warnings.append(f"`log.md:{no}` — not in the format 'date | agent | action | what'")
        stamp = s[:16]
        if previous and stamp < previous:
            r.info.append(f"`log.md:{no}` — out of time order ({stamp} < {previous})")
        previous = max(previous or stamp, stamp)
    # 11. Number of open questions
    oq = os.path.join(ROOT, "inbox", "open-questions.md")
    if os.path.exists(oq):
        n = len(re.findall(r"^- \[ \]", read(oq), re.M))
        r.info.append(f"`inbox/open-questions.md` — {n} open question(s) waiting")
    # 12. Secret scan (without raw; raw is scanned during ingest)
    scanner = os.path.join(ROOT, "tools", "scan_secrets.py")
    if os.path.exists(scanner):
        targets = [os.path.join(ROOT, h) for h in SCANNED if os.path.exists(os.path.join(ROOT, h))]
        p = subprocess.run([sys.executable, "-X", "utf8", scanner, *targets], capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        for s in p.stdout.splitlines():
            where, rule = s.split("\t")[:2]
            r.errors.append(f"`{where}` — possible secret ({rule}); mask it with [REDACTED] (rule 7)")
    return r, len(pages)


def headings(path):
    """All Markdown headings in the file, lower-cased."""
    return {m.strip().casefold() for m in re.findall(r"^#+\s+(.+?)\s*#*\s*$", read(path), re.M)}


def path_exists(path):
    """Is the path in the vault? A short name without an extension (e.g. inbox/notes/2026-01-21-0400) and a
    path cut off at a space count as present if a file in that folder starts with that name."""
    full = os.path.join(ROOT, path)
    if os.path.exists(full):
        return True
    d, b = os.path.split(full)
    return bool(b) and os.path.isdir(d) and any(x.startswith(b) for x in os.listdir(d))


def check_paths(r, pages):
    """Do the file paths and #heading links in text and source tags really exist?
    Folder paths (ending in /), placeholders (*, …, <type>, YYYY) and line suffixes (:17) are skipped."""
    for path in files(PATH_SCANNED):
        g = rel(path)
        if not path.endswith(".md") or "/archive/" in g or os.path.basename(g).startswith("lint-"):
            continue
        for no, s in enumerate(read(path).splitlines(), 1):
            for found in FILE_PATH.findall(s):
                p = found.rstrip(".:…—-")
                if not p or p.endswith("/") or PLACEHOLDER.search(p):
                    continue
                p, _, heading = p.partition("#")
                p = re.sub(r":\d+(?:[-–]\d+)?$", "", p)
                if not path_exists(p):
                    r.warnings.append(f"`{g}:{no}` — broken file path `{p}`")
                # the path ends at a space, so only the start of a multi-word heading arrives: a prefix match is enough
                elif heading and p.endswith(".md") and os.path.isfile(os.path.join(ROOT, p)) and not any(
                        h.startswith(heading.strip().casefold()) for h in headings(os.path.join(ROOT, p))):
                    r.warnings.append(f"`{g}:{no}` — no heading '{heading}' in `{p}`")
            for name, heading in HEADING_LINK.findall(s):
                name, heading = name.strip(), heading.strip()
                if name in pages and not heading.startswith("^") and heading.casefold() not in headings(pages[name]):
                    r.warnings.append(f"`{g}:{no}` — no heading '{heading}' on the page [[{name}]]")


def files(targets):
    for h in targets:
        path = os.path.join(ROOT, h)
        if os.path.isfile(path):
            yield path
        elif os.path.isdir(path):
            for base, _, names in os.walk(path):
                for n in names:
                    yield os.path.join(base, n)


def render(r, n, today):
    out = [f"---\ntitle: Lint report {today}\nstatus: open\n---",
           f"# Lint report — {today}",
           f"{n} wiki page(s) scanned: {len(r.errors)} error(s), {len(r.warnings)} warning(s), "
           f"{len(r.questions)} question(s). Script: `tools/lint.py`. Finding contradictions needs judgement, so that is "
           f"the librarian's job; the questions below are put to the user one by one, and no tag becomes 'active' "
           f"without an answer."]
    for heading, items in [("Errors", r.errors), ("Warnings", r.warnings),
                           ("Questions for the user (status check)", r.questions), ("Info", r.info)]:
        out.append(f"\n## {heading}")
        out += [f"- [ ] {x}" for x in items] if items else ["- none"]
    return "\n".join(out) + "\n"


def main():
    # The Windows console may use cp1252; printing non-Latin characters must not crash
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    today = dt.date.today()
    r, n = check(today)
    text = render(r, n, today)
    if "--write" in sys.argv:
        # Never overwrite a report from the same day (it may be processed already): add -2, -3 …
        target = os.path.join(ROOT, "inbox", f"lint-{today}.md")
        suffix = 2
        while os.path.exists(target):
            target = os.path.join(ROOT, "inbox", f"lint-{today}-{suffix}.md")
            suffix += 1
        with open(target, "x", encoding="utf-8") as f:
            f.write(text)
        print(f"Written: {rel(target)} — {len(r.errors)} error(s), {len(r.warnings)} warning(s), "
              f"{len(r.questions)} question(s)")
    else:
        print(text)
    sys.exit(1 if r.errors else 0)


if __name__ == "__main__":
    main()
