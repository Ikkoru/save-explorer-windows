"""The doc audit's wording sweeps, over the lines added since a commit.

    py -3 .claude/doc-sweep.py <base commit>

Compares <base> with the working tree (git diff <base>), so edits not yet
committed are swept too. Prints, per added line, by file:
  - change narration and stale status in prose, comments and the settings
    template (.md, .ps1, .psm1, .ini);
  - sentences over 40 words in Markdown, counted per line outside code
    fences, split after '.', '!' or '?' followed by a space, as the
    doc-audit overlay says.
Prints nothing under a heading when that sweep found nothing.
"""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NARRATION = re.compile(
    r"\bused to\b|previously|formerly|\bnow (does|is|has|reads|takes|says)\b"
    r"|no longer|renamed from|the old |earlier attempt", re.I)
STATUS = re.compile(r"not pushed|is built|local branch|handoff|updated 20\d\d")


def added(base, globs):
    out = subprocess.run(["git", "diff", base, "--"] + globs, cwd=REPO,
                         capture_output=True, text=True,
                         encoding="utf-8").stdout
    name = None
    for line in out.splitlines():
        if line.startswith("+++ "):
            name = line[6:]
        elif line.startswith("+") and not line.startswith("+++"):
            yield name, line[1:]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = sys.argv[1]
    print("-- narration / stale status")
    for name, line in added(base, ["*.md", "*.ps1", "*.psm1", "*.ini"]):
        if NARRATION.search(line) or STATUS.search(line):
            print(f"{name} | {line.strip()[:170]}")
    print("-- sentences over 40 words (Markdown)")
    fence = False
    for name, line in added(base, ["*.md"]):
        if line.strip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        for sentence in re.split(r"(?<=[.!?])\s+", line.strip()):
            words = len(sentence.split())
            if words > 40:
                print(f"{words} {name} | {sentence[:150]}")


if __name__ == "__main__":
    main()
