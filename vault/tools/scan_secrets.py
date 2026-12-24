#!/usr/bin/env python3
"""Second brain secret scanner — Python standard library only.

Usage:
  python tools/scan_secrets.py              # the whole vault
  python tools/scan_secrets.py --staged     # only files staged in git (pre-commit)
  python tools/scan_secrets.py path1 path2  # the given files or folders

Exit code 1 if something is found. The value itself is never printed, only masked.
False positives: add the fingerprint from the output to tools/secret-allowlist.txt (one per line).
Password words are matched in English and Turkish.
"""
import hashlib, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOWLIST = os.path.join(ROOT, "tools", "secret-allowlist.txt")
SKIP_DIRS = {".git", ".obsidian", ".trash", "node_modules"}
SKIP_PATH = re.compile(r"^workspace/[^/]+/tmp$")
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".zip", ".mov", ".mp4", ".mp3", ".ico"}

# (name, pattern, group number of the value)
RULES = [
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"), 0),
    ("aws-key", re.compile(r"\b(AKIA[0-9A-Z]{16})\b"), 1),
    ("github-token", re.compile(r"\b((?:gh[pousr]_[A-Za-z0-9]{30,})|github_pat_[A-Za-z0-9_]{40,})\b"), 1),
    ("openai/anthropic", re.compile(r"\b(sk-(?:ant-|proj-)?[A-Za-z0-9_\-]{20,})"), 1),
    ("google-api", re.compile(r"\b(AIza[0-9A-Za-z_\-]{35})\b"), 1),
    ("slack-token", re.compile(r"\b(xox[abposr]-[A-Za-z0-9-]{10,})"), 1),
    ("jwt", re.compile(r"\b(eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,})"), 1),
    ("bearer", re.compile(r"(?i)\bbearer\s+([A-Za-z0-9._~+/=-]{24,})"), 1),
    ("password-in-url", re.compile(r"\b[a-z][a-z0-9+.-]{1,15}://[^\s:/@\"'<>]{1,64}:([^\s@/\"'<>]{3,128})@"), 1),
    ("connection-string", re.compile(r"(?i)(?:^|[;\"'\s])(?:password|pwd|accountkey|sharedaccesskey)\s*=\s*([^;\"'\s]{3,})"), 1),
    ("ps-securestring", re.compile(r"(?i)ConvertTo-SecureString\s+[\"']([^\"']{3,})[\"']\s+-AsPlainText"), 1),
    ("assignment", re.compile(
        r"(?i)\b(?:password|passwd|passphrase|şifre(?:si|m|miz|niz)?|sifre(?:si|m)?|parola(?:sı|si|m)?|"
        r"secret|client_secret|api[_-]?key|apikey|access[_-]?token|auth[_-]?token|token)\b"
        r"[\"']?\s*(?:[:=]|=>|\bis\b|\b:\s)\s*[\"'`]?([^\s\"'`,;)]{6,})"), 1),
    # Extra rules: key names, backtick values, command flags, setx, the Authorization header.
    ("key-name", re.compile(  # clientSecret, masterKey, ENCRYPTION_KEY, SIGNING_KEY, app_secret …
        r"(?i)\b(?:client|app|master|signing|encryption|private|shared|account)[_-]?(?:secret|key)\b"
        r"[\"']?\s*(?:[:=]|=>)\s*[\"'`]?([^\s\"'`,;)]{6,})"), 1),
    ("backtick-value", re.compile(  # parola `X`, şifre: `X`
        r"(?i)\b(?:password|passwd|şifre(?:si|m)?|sifre(?:si|m)?|parola(?:sı|si|m)?|secret|token|api[_-]?key)\b"
        r"\s*[:=]?\s*`(?!https?://|[.~/\\]|[A-Za-z]:[\\/])([^`\s]{6,})`"), 1),  # addresses and paths do not count
    ("command-flag", re.compile(  # --password X, --client-secret=X
        r"(?i)(?:^|\s)--(?:password|passwd|pass|secret|client-secret|token|api-key|apikey)(?:=|\s+)[\"']?([^\s\"']{4,})"), 1),
    ("command-p", re.compile(  # docker login -p X, mysql -pX, sqlcmd -P X
        r"(?i)(?:^|[\s;&|(])(?:(?:docker|podman|helm(?:\s+registry)?)\s+login|mysql|mysqladmin|mysqldump|sqlcmd|psexec)(?=\s)"
        r"[^\n|;&]*?\s-p\s*[\"']?(?!\d+(?::\d+)*(?:\s|$))([^\s\"'-][^\s\"']{3,})"), 1),  # -p 8080:80 (port) does not count
    ("setx", re.compile(  # setx API_KEY "X"
        r"(?i)\bsetx\s+[A-Za-z0-9_]*(?:password|passwd|pwd|secret|token|key)[A-Za-z0-9_]*\s+[\"']?([^\s\"']{4,})"), 1),
    ("authorization", re.compile(  # Authorization: apikey X / Basic X / token X
        r"(?i)\bauthorization\s*[:=]\s*[\"']?(?:apikey|api-key|basic|token|key)\s+([A-Za-z0-9._~+/=-]{8,})"), 1),
    ("env-variable", re.compile(
        r"\b[A-Z0-9_]*(?:PASSWORD|PASSWD|_PWD|SECRET|TOKEN|API_KEY|APIKEY|ACCESS_KEY)\b\s*[:=]\s*[\"']?([^\s\"'`,;]{4,})"), 1),
    ("quoted-assignment", re.compile(
        r"(?i)\b[A-Za-z_$][A-Za-z0-9_]*(?:password|passwd|pwd|secret|apikey|api_key|token|parola|sifre)\s*"
        r"(?:=|:)\s*[\"']([^\"'\s]{4,})[\"']"), 1),
    ("xml-setting", re.compile(
        r"(?i)(?:key|name)=\"[^\"]*(?:secret|password|pwd|token|apikey|api_key|accountkey|urlkey)\"\s+value=\"([^\"]{4,})\""), 1),
    ("url-key", re.compile(
        r"(?i)[?&](?:k|key|apikey|api_key|token|access_token|code|sig|secret)=([A-Za-z0-9_\-%.~]{8,})"), 1),
    ("iban", re.compile(r"\b(TR\d{2}(?:\s?\d{4}){5}\s?\d{2})\b"), 1),
]

PLACEHOLDER = re.compile(
    r"(?i)^(\[?redacted\]?|\[?gizli\]?|\[GİZLİ\]|\*+|x{3,}|\.{3,}|<[^>]*>|\{[^}]*\}|\$\{?[A-Za-z_]+\}?|%[A-Za-z_]+%|"
    r"your[_-].*|example.*|ornek.*|örnek.*|changeme|placeholder|null|none|true|false|undefined|"
    r"process\.env.*|os\.environ.*|env\(.*|getenv.*|\$env:.*|read-host.*|get-credential.*|"
    r"[A-Za-z_]+\(.*|\$[A-Za-z_][A-Za-z0-9_.]*|[A-Za-z_]+\.[A-Za-z_]+.*|"
    r"<.*|\[.*|.*\.\.\..*|[A-ZÇĞİÖŞÜ_]+|"  # <password…>, [REDACTED], cut-off value, placeholders such as CERT_KEY
    r"password|yourpassword|your_password|mysecret|mysecretpassword|my-secret-pw|secret|dummy|test|"
    r"not-needed|admin)$")


def luhn(digits):
    t, double = 0, False
    for c in reversed(digits):
        d = int(c)
        if double:
            d = d * 2 - 9 if d > 4 else d * 2
        t += d
        double = not double
    return t % 10 == 0


# A status sentence such as "Password: unchanged." is one lower-case word + full stop at the end of the line.
# A real password written the same way cannot be told apart; this is a known exception.
STATUS_WORD = re.compile(r"^[a-zçğıöşü]+\.$")

CARD = re.compile(r"\b((?:\d[ -]?){13,19})\b")


def mask(d):
    d = d.strip()
    return (d[:3] + "…" + f"({len(d)} chars)") if len(d) > 4 else "…"


def fingerprint(path, rule, value):
    return hashlib.sha1(f"{path}|{rule}|{value}".encode("utf-8")).hexdigest()[:12]


def allowlist():
    if not os.path.exists(ALLOWLIST):
        return set()
    with open(ALLOWLIST, encoding="utf-8") as f:
        return {s.split("#")[0].strip() for s in f if s.split("#")[0].strip()}


def files(targets, staged):
    if staged:
        output = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"],
                               cwd=ROOT, capture_output=True, text=True).stdout
        for y in filter(None, output.split("\0")):
            yield os.path.join(ROOT, y)
        return
    for h in targets or [ROOT]:
        if os.path.isfile(h):
            yield h
            continue
        for base, dirs, names in os.walk(h):
            # workspace/<agent>/tmp/ holds temporary files outside git (.gitignore `workspace/*/tmp/`).
            # --staged is not affected: a file force-added from there is still scanned.
            dirs[:] = [k for k in dirs if k not in SKIP_DIRS and not SKIP_PATH.match(
                os.path.relpath(os.path.join(base, k), ROOT).replace("\\", "/"))]
            for a in names:
                yield os.path.join(base, a)


def scan(path, allowed):
    if os.path.splitext(path)[1].lower() in SKIP_EXT or not os.path.isfile(path):
        return []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except OSError:
        return []
    relpath = os.path.relpath(path, ROOT).replace("\\", "/")  # same fingerprint on Windows too
    if relpath == "tools/scan_secrets.py":
        return []
    findings = []
    for no, s in enumerate(lines, 1):
        seen = set()  # report a value once even if two rules catch it
        for name, pattern, group in RULES:
            for m in pattern.finditer(s):
                d = m.group(group)
                if group and PLACEHOLDER.match(d.strip("\"'`")):
                    continue
                if group and STATUS_WORD.match(d) and not s[m.end(group):].strip():
                    continue
                if d in seen:
                    continue
                seen.add(d)
                p = fingerprint(relpath, name, d)
                if p not in allowed:
                    findings.append((relpath, no, name, mask(d), p))
        for m in CARD.finditer(s):
            r = re.sub(r"\D", "", m.group(1))
            if 13 <= len(r) <= 19 and luhn(r) and len(set(r)) > 3:
                p = fingerprint(relpath, "card-number", r)
                if p not in allowed:
                    findings.append((relpath, no, "card-number", mask(r), p))
    return findings


def main():
    arg = sys.argv[1:]
    staged = "--staged" in arg
    targets = [a for a in arg if not a.startswith("--")]
    allowed = allowlist()
    found = []
    for y in files(targets, staged):
        found.extend(scan(y, allowed))
    for g, no, name, m, p in found:
        print(f"{g}:{no}\t{name}\t{m}\t{p}")
    if found:
        print(f"\n{len(found)} possible secret(s) found. If real, mask with [REDACTED]; "
              f"if a false positive, add the fingerprint to tools/secret-allowlist.txt.", file=sys.stderr)
        sys.exit(1)
    print("Clean: no secrets found.", file=sys.stderr)


if __name__ == "__main__":
    main()
