#!/usr/bin/env python3
"""Daily SECURITY AUDIT (user 2026-12-28: "24 ghante mein security audit karna").

Checks the 4 public repos and the 3 websites. It only READS and REPORTS; it never deletes, rewrites history or changes settings.
A secret is never printed: matches show the file, line number, rule and the first 4 characters only.

  python3 auto/tools/security_audit.py            -> report to stdout + auto/security/<date>.json
Exit code 0 = no HIGH finding, 1 = at least one HIGH finding.
"""
import json, os, re, subprocess, sys, time, urllib.request

HOME = "/home/user"
REPOS = ["mushtari-videos", "mushtaritrader", "Mushtari-gemstone", "mushtarifancylight"]
SITES = ["https://mushtaritrader.com", "https://mushtarigemjewller.com", "https://mushtarifancylight.com"]
OUT = os.path.join(HOME, "mushtari-videos", "auto", "security")

RULES = [  # (name, regex, severity)
    ("Google/Gemini API key", r"AIza[0-9A-Za-z_\-]{35}", "HIGH"),
    ("ElevenLabs key", r"\bsk_[0-9a-f]{40,}\b", "HIGH"),
    ("OpenAI-style key", r"\bsk-(proj-)?[A-Za-z0-9_\-]{30,}", "HIGH"),
    ("GitHub token", r"\b(ghp|gho|ghs|ghu|github_pat)_[A-Za-z0-9_]{30,}", "HIGH"),
    ("Slack/Discord token", r"\b(xox[abpr]-[A-Za-z0-9-]{20,}|[MN][A-Za-z\d]{23}\.[\w-]{6}\.[\w-]{27})", "HIGH"),
    ("AWS key", r"\bAKIA[0-9A-Z]{16}\b", "HIGH"),
    ("Private key block", r"-----BEGIN (RSA |EC |OPENSSH |DSA |)PRIVATE KEY-----", "HIGH"),
    ("Facebook/Meta token", r"\bEAA[A-Za-z0-9]{60,}", "HIGH"),
    ("Windsor key in URL", r"api_key=[A-Za-z0-9]{24,}", "HIGH"),
    ("Password assignment", r"(?i)\b(store_?pass(word)?|key_?pass(word)?|password|passwd)\s*[:=]\s*['\"][^'\"\s]{6,}['\"]", "MEDIUM"),
]
BAD_FILES = [  # (regex on path, severity, why)
    (r"\.(jks|keystore|p12|pfx|pem|key)$", "HIGH", "signing key / certificate file in a public repo"),
    (r"(^|/)PASSWORDS?\.txt$|(^|/)\.env(\..*)?$|(^|/)credentials\.json$|(^|/)secrets?\.(json|ya?ml)$", "HIGH", "secret file in a public repo"),
    (r"(^|/)google-services\.json$|(^|/)key\.properties$|(^|/)local\.properties$", "MEDIUM", "Android config that may hold keys"),
]
SKIP_EXT = (".mp4", ".mp3", ".m4a", ".wav", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".pdf", ".ttf", ".otf", ".woff", ".woff2", ".aab", ".apk", ".zip", ".pt", ".onnx")
SECURITY_HEADERS = ["strict-transport-security", "x-content-type-options", "content-security-policy", "x-frame-options", "referrer-policy"]

def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, errors="ignore").stdout

def mask(s):
    return s[:4] + "…" if len(s) > 4 else "…"

B64 = re.compile(r"[A-Za-z0-9+/=_-]")

def scan_text(text, where, findings, line0=1):
    for i, line in enumerate(text.splitlines(), line0):
        if len(line) > 4000: line = line[:4000]
        for name, rx, sev in RULES:
            for m in re.finditer(rx, line):
                # 2026-12-31: a key is at most a few hundred characters. A match inside a much longer unbroken base64 run
                # (data:image/...;base64, packed game map data in games/*/kdata) is a chance pattern, not a key.
                a, b = m.start(), m.end()
                while a > 0 and B64.match(line[a - 1]): a -= 1
                while b < len(line) and B64.match(line[b]): b += 1
                if b - a > 400 and (b - a) - len(m.group(0)) > 200: continue
                findings.append({"severity": sev, "rule": name, "where": f"{where}:{i}", "match": mask(m.group(0))})

def audit_repo(name):
    repo = os.path.join(HOME, name); f = []
    if not os.path.isdir(os.path.join(repo, ".git")): return [{"severity": "INFO", "rule": "repo missing", "where": name, "match": ""}]
    files = git(repo, "ls-files").splitlines()
    for p in files:
        for rx, sev, why in BAD_FILES:
            if re.search(rx, p, re.I): f.append({"severity": sev, "rule": why, "where": f"{name}/{p}", "match": ""})
        if p.lower().endswith(SKIP_EXT): continue
        fp = os.path.join(repo, p)
        try:
            if os.path.getsize(fp) > 2_000_000: continue
            scan_text(open(fp, encoding="utf-8", errors="ignore").read(), f"{name}/{p}", f)
        except OSError: pass
    # history of the last 3 days: a secret committed and then deleted is still public in git history
    log = git(repo, "log", "--since=3.days", "-p", "--no-color", "--unified=0", "--", ".", ":(exclude)*.mp4", ":(exclude)*.jpg", ":(exclude)*.png", ":(exclude)*.mp3")
    added = "\n".join(l[1:] for l in log.splitlines() if l.startswith("+") and not l.startswith("+++"))
    before = len(f); scan_text(added, f"{name} (git history, last 3 days)", f)
    seen = {(x["rule"], x["match"]) for x in f[:before]}
    f[before:] = [x for x in f[before:] if (x["rule"], x["match"]) not in seen]  # already reported from the live files
    deleted = git(repo, "log", "--since=3.days", "--diff-filter=D", "--name-only", "--pretty=format:")
    for p in set(deleted.split()):
        for rx, sev, why in BAD_FILES:
            if re.search(rx, p, re.I): f.append({"severity": sev, "rule": why + " (deleted, but still in git history)", "where": f"{name}/{p}", "match": ""})
    gi = os.path.join(repo, ".gitignore")
    if not os.path.exists(gi) or not re.search(r"\.env|\.jks|PASSWORDS", open(gi).read(), re.I):
        f.append({"severity": "LOW", "rule": ".gitignore does not block .env / *.jks / PASSWORDS.txt", "where": f"{name}/.gitignore", "match": ""})
    return f

def audit_site(url):
    f = []; host = url.split("//")[1]
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 security-audit"}), timeout=25)
        hd = {k.lower(): v for k, v in r.headers.items()}; body = r.read(400_000).decode("utf-8", "ignore")
        if r.geturl().startswith("http://"): f.append({"severity": "HIGH", "rule": "site not on HTTPS", "where": host, "match": ""})
        miss = [h for h in SECURITY_HEADERS if h not in hd]
        if miss: f.append({"severity": "INFO", "rule": "missing security headers (GitHub Pages cannot set most of them)", "where": host, "match": ", ".join(miss)})
        scan_text(body, f"{host} (live page)", f)
        if re.search(r"<script[^>]+src=[\"']http://", body, re.I): f.append({"severity": "MEDIUM", "rule": "script loaded over plain http", "where": host, "match": ""})
        ext = sorted(set(re.findall(r"<script[^>]+src=[\"']https?://([^/\"']+)", body, re.I)))
        f.append({"severity": "INFO", "rule": "outside script hosts", "where": host, "match": ", ".join(ext) or "none"})
    except Exception as e:
        f.append({"severity": "MEDIUM", "rule": "site did not answer", "where": host, "match": str(e)[:120]})
    try:
        r = urllib.request.urlopen(urllib.request.Request("http://" + host, headers={"User-Agent": "Mozilla/5.0 security-audit"}), timeout=25)
        if not r.geturl().startswith("https://"):
            js = "location.protocol" in r.read(20000).decode("utf-8", "ignore")  # page itself sends browsers to https
            f.append({"severity": "LOW" if js else "MEDIUM", "rule": "http:// does not redirect to https:// on the server" + (" (page script redirects browsers; turn on GitHub Settings > Pages > Enforce HTTPS)" if js else ""), "where": host, "match": ""})
    except Exception: pass
    return f

def main():
    os.makedirs(OUT, exist_ok=True); day = time.strftime("%Y-%m-%d", time.gmtime())
    res = {"date": day, "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "repos": {}, "sites": {}}
    for r in REPOS: res["repos"][r] = audit_repo(r)
    for s in SITES: res["sites"][s] = audit_site(s)
    allf = [x for v in list(res["repos"].values()) + list(res["sites"].values()) for x in v]
    count = {s: sum(1 for x in allf if x["severity"] == s) for s in ("HIGH", "MEDIUM", "LOW", "INFO")}
    res["count"] = count
    json.dump(res, open(os.path.join(OUT, f"{day}.json"), "w"), ensure_ascii=False, indent=1)
    for x in sorted(allf, key=lambda x: ["HIGH", "MEDIUM", "LOW", "INFO"].index(x["severity"])):
        print(f"{x['severity']:6} {x['rule']} | {x['where']} {('| ' + x['match']) if x['match'] else ''}")
    print(f"AUDIT {day}: HIGH {count['HIGH']}, MEDIUM {count['MEDIUM']}, LOW {count['LOW']}, INFO {count['INFO']}")
    sys.exit(1 if count["HIGH"] else 0)

if __name__ == "__main__":
    main()
