"""Fail when checked-in Markdown references a missing local link or image."""

from pathlib import Path
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRECTORIES = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "build",
    "dist",
    "output",
}
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:")


def iter_links(text: str):
    in_fence = False
    for line_number, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in LINK.finditer(line):
            yield line_number, match.group(1)


def check_file(path: Path) -> list[str]:
    problems = []
    text = path.read_text(encoding="utf-8")
    for line_number, target in iter_links(text):
        if target.startswith(EXTERNAL_PREFIXES) or target.startswith("#"):
            continue
        local_target = unquote(target.split("#", 1)[0])
        if not local_target:
            continue
        resolved = (path.parent / local_target).resolve()
        if not resolved.exists():
            problems.append(f"{path.relative_to(ROOT)}:{line_number}: missing {target}")
    return problems


def main() -> int:
    problems = []
    for path in sorted(ROOT.rglob("*.md")):
        if any(part in SKIP_DIRECTORIES for part in path.relative_to(ROOT).parts):
            continue
        problems.extend(check_file(path))
    if problems:
        print("\n".join(problems))
        return 1
    print("All checked-in Markdown links resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
