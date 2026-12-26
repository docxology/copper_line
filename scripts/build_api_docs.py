#!/usr/bin/env python3
"""Generate docs/api/index.md from Copper Line's public Python source via AST."""

from __future__ import annotations

import argparse
import ast
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "docs" / "api" / "index.md"
TITLE = "Copper Line"
PACKAGE = "copper_line"
PACKAGE_ROOT = Path("src") / PACKAGE


def _project_version() -> str:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    if not match:
        raise SystemExit("pyproject.toml has no [project].version")
    return match.group(1)


def _summary(node: ast.AST | None) -> str:
    doc = ast.get_docstring(node) if node is not None else None
    return doc.splitlines()[0].strip() if doc else ""


def _sig(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    prefix = "async " if isinstance(node, ast.AsyncFunctionDef) else ""
    args = ast.unparse(node.args)
    returns = f" -> {ast.unparse(node.returns)}" if node.returns is not None else ""
    return f"{prefix}{node.name}({args}){returns}"


def _modname(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    if rel.startswith("src/"):
        rel = rel[4:]
    module = rel[:-3].replace("/", ".")
    if module.endswith(".__init__"):
        module = module[: -len(".__init__")]
    return module


def _source_paths() -> list[Path]:
    base = ROOT / PACKAGE_ROOT
    return [path for path in sorted(base.rglob("*.py")) if "__pycache__" not in path.parts]


def _all_names(tree: ast.Module) -> list[str]:
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "__all__":
                    value = node.value
                    if isinstance(value, (ast.List, ast.Tuple)):
                        return [
                            item.value
                            for item in value.elts
                            if isinstance(item, ast.Constant) and isinstance(item.value, str)
                        ]
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            if node.target.id == "__all__" and isinstance(node.value, (ast.List, ast.Tuple)):
                return [
                    item.value
                    for item in node.value.elts
                    if isinstance(item, ast.Constant) and isinstance(item.value, str)
                ]
    return []


def _enum_members(node: ast.ClassDef) -> list[str]:
    bases = " ".join(ast.unparse(base) for base in node.bases)
    if "Enum" not in bases:
        return []
    members = []
    for item in node.body:
        if isinstance(item, ast.Assign):
            for target in item.targets:
                if (
                    isinstance(target, ast.Name)
                    and target.id.isupper()
                    and not target.id.startswith("_")
                ):
                    members.append(target.id)
    return sorted(set(members))


def _module_rows(path: Path) -> list[str]:
    rel = path.relative_to(ROOT).as_posix()
    module = _modname(path)
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return [f"## `{module}`", "", f"Source: `{rel}` (parse error)", ""]

    lines = [f"## `{module}`", "", f"Source: `{rel}`", ""]
    doc = _summary(tree)
    if doc:
        lines.extend([doc, ""])

    functions = []
    classes = []
    constants = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith(
            "_"
        ):
            functions.append((node.name, _sig(node), _summary(node)))
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            fields = []
            methods = []
            for item in node.body:
                if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                    if not item.target.id.startswith("_"):
                        fields.append(item.target.id)
                elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if not item.name.startswith("_"):
                        methods.append(item.name)
            classes.append(
                (
                    node.name,
                    _summary(node),
                    sorted(set(fields)),
                    sorted(set(methods)),
                    _enum_members(node),
                )
            )
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if (
                    isinstance(target, ast.Name)
                    and target.id.isupper()
                    and not target.id.startswith("_")
                ):
                    constants.append(target.id)

    exports = _all_names(tree)
    if exports:
        lines.extend(["Exports: " + ", ".join(f"`{name}`" for name in exports), ""])

    def _cell(text: str) -> str:
        return text.replace("|", "\\|")

    if classes:
        lines.extend(["| Class | Summary | Fields / public methods |", "| --- | --- | --- |"])
        for name, summary, fields, methods, members in sorted(classes):
            details = []
            if fields:
                details.append("fields: " + ", ".join(f"`{field}`" for field in fields))
            if members:
                details.append("members: " + ", ".join(f"`{member}`" for member in members))
            if methods:
                details.append("methods: " + ", ".join(f"`{method}`" for method in methods))
            detail_text = _cell("; ".join(details) or "—")
            lines.append(f"| `{name}` | {_cell(summary)} | {detail_text} |")
        lines.append("")
    if functions:
        lines.extend(["| Function | Signature | Summary |", "| --- | --- | --- |"])
        for name, sig, summary in sorted(functions):
            lines.append(f"| `{name}` | `{_cell(sig)}` | {_cell(summary)} |")
        lines.append("")
    if constants:
        lines.extend(
            ["Constants: " + ", ".join(f"`{name}`" for name in sorted(set(constants))), ""]
        )
    return lines


def generate() -> str:
    version = _project_version()
    paths = _source_paths()
    lines = [
        f"# API Reference — {TITLE}",
        "",
        "> Generated by `scripts/build_api_docs.py --write` from the public Python source",
        f"> under `src/{PACKAGE}/`. Do not edit by hand; verify with",
        "> `python scripts/build_api_docs.py --check`.",
        "",
        f"Package version: `{version}`",
        "",
        "The narrative reference with validation rules and examples remains",
        "[`../api.md`](../api.md); this index is the machine-generated inventory of",
        "public classes, functions, fields, methods, constants, and signatures.",
        "",
        "## Source modules",
        "",
    ]
    if not paths:
        lines.extend([f"_No Python modules were discovered under `src/{PACKAGE}/`._", ""])
        return "\n".join(lines).rstrip() + "\n"
    for path in paths:
        lines.append(f"- `{_modname(path)}` — `{path.relative_to(ROOT).as_posix()}`")
    lines.append("")
    for path in paths:
        lines.extend(_module_rows(path))
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write docs/api/index.md")
    parser.add_argument("--check", action="store_true", help="fail on drift")
    args = parser.parse_args(argv)
    content = generate()
    if args.check:
        if not INDEX.is_file() or INDEX.read_text(encoding="utf-8") != content:
            print("docs/api/index.md is stale; run scripts/build_api_docs.py --write", flush=True)
            return 1
        print("docs/api/index.md is current")
        return 0
    if not args.write:
        parser.print_help()
        return 2
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(content, encoding="utf-8")
    shown = INDEX.relative_to(ROOT) if INDEX.is_relative_to(ROOT) else INDEX
    print(f"wrote {shown}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
