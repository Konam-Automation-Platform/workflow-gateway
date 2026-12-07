#!/usr/bin/env python3
"""Documentation consistency checks for the Workflow Gateway repository.

Checks: (1) relative Markdown links resolve; (2) retired terms appear only in allowed files;
(3) historical and superseded files keep their warning banners; (4) the ADR register agrees
with each ADR file on filename and Accepted/Proposed status.
Standard library only; no network; exits 1 on any failure.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKIP = {".git", "node_modules"}
files = [p for p in ROOT.rglob("*") if p.is_file() and p.suffix in (".md", ".yaml", ".yml") and not (SKIP & set(p.parts))]
rel = lambda p: p.relative_to(ROOT).as_posix()
text = {rel(p): p.read_text(encoding="utf-8", errors="ignore") for p in files}
problems = []

# 1. relative links
LINK = re.compile(r"\]\(([^)\s]+)\)")
for path, t in text.items():
    if not path.endswith(".md"):
        continue
    for target in LINK.findall(t):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_path = target.split("#")[0]
        if not target_path:
            continue
        resolved = (ROOT / path).parent / target_path
        if not resolved.resolve().exists():
            problems.append(f"broken link in {path}: {target}")

# 2. retired terms: term -> files where it may still appear
RETIRED = {
    "status_ref": {"api/konam/konam-api-v1.consumer-proposal.yaml"},
    "purge-context": set(),
    "ADR-003-SUPABASE-DATABASE-AUTH": set(),
    "7 days on the Pro plan": set(),
    "conversation_export_jobs": {"docs/GATEWAY_DATABASE_SPECIFICATION.md", "docs/DATABASE_SPECIFICATION.md"},
}
for term, allowed in RETIRED.items():
    for path, t in text.items():
        if term in t and path not in allowed and path != "scripts/check_docs.py":
            problems.append(f"retired term '{term}' found in {path}")

# 3. banners that must stay
BANNERS = {
    "docs/DATABASE_SPECIFICATION.md": "HISTORICAL",
    "docs/DATABASE_SPECIFICATION_REVIEW.md": "HISTORICAL",
    "api/konam/konam-api-v1.consumer-proposal.yaml": "SUPERSEDED",
    "docs/KONAM_API_CONSUMER_CONTRACT_PROPOSAL.md": "superseded",
}
for path, word in BANNERS.items():
    if path not in text:
        problems.append(f"expected file missing: {path}")
    elif word not in text[path][:3000]:
        problems.append(f"{path} must keep its '{word}' banner near the top")

# 4. ADR register agrees with each ADR file
register = text.get("docs/decisions/README.md", "")
rows = re.findall(r"^\| \[(ADR-\d{3})\]\(([^)]+)\) \|[^|]*\|\s*([^|]+?)\s*\|", register, re.M)
by_id = {rid: (fname, status) for rid, fname, status in rows}
adr_files = {p: t for p, t in text.items() if re.match(r"docs/decisions/ADR-\d{3}-.*\.md$", p)}
for path, t in adr_files.items():
    rid = re.match(r"docs/decisions/(ADR-\d{3})-", path).group(1)
    if rid not in by_id:
        problems.append(f"{rid} is not listed in docs/decisions/README.md")
        continue
    fname, reg_status = by_id[rid]
    if fname != pathlib.PurePosixPath(path).name:
        problems.append(f"register links {rid} to {fname} but the file is {pathlib.PurePosixPath(path).name}")
    m = re.search(r"^- \*\*Status:\*\*\s*(\w+)", t, re.M)
    file_status = m.group(1).lower() if m else "missing"
    if not reg_status.lower().startswith(file_status):
        problems.append(f"{rid}: register says '{reg_status[:40]}' but the ADR file says '{file_status}'")
for rid in by_id:
    if not any(p.startswith(f"docs/decisions/{rid}-") for p in adr_files):
        problems.append(f"{rid} is in the register but its file is missing")

print(f"checked {len(text)} files, {sum(1 for p in text if p.endswith('.md'))} Markdown, {len(adr_files)} ADRs; {len(problems)} problem(s)")
for p in problems:
    print("PROBLEM:", p)
sys.exit(1 if problems else 0)
