"""links: every relative link and anchor of the changed pages must exist."""
import re
import subprocess
from pathlib import Path

ROOT = Path("<tutorials>")


def slugs(path):
    out, seen = set(), {}
    for line in path.read_text().split("\n"):
        if line.startswith("#"):
            text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line.lstrip("#").strip())
            slug = re.sub(r"[^\w\- ]", "", text.lower().replace("`", "")).replace(" ", "-")
            n = seen.get(slug, 0); seen[slug] = n + 1
            out.add(slug if n == 0 else f"{slug}-{n}")
    return out


changed = [l[3:] for l in subprocess.run(["git", "status", "--short"], cwd=ROOT, capture_output=True, text=True).stdout.split("\n") if l.endswith(".md")]
bad = 0
for rel in changed:
    page = ROOT / rel
    for target in re.findall(r"\]\(([^)\s]+)\)", page.read_text()):
        if target.startswith("http"):
            continue
        file, _, anchor = target.partition("#")
        dest = page if not file else (page.parent / file).resolve()
        if not dest.exists():
            print("MISSING FILE", rel, target); bad += 1
        elif anchor and dest.suffix == ".md" and anchor not in slugs(dest):
            print("MISSING ANCHOR", rel, target); bad += 1
print(len(changed), "pages checked,", bad, "broken")
