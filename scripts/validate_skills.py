#!/usr/bin/env python3
# GrowthSpree agent-skills library: repository validator (original GrowthSpree file).
"""
Validate every skill and plugin manifest in the GrowthSpree agent-skills library.

Checks (see CONVENTIONS.md):
  manifests    marketplace.json and each plugin.json parse; names, versions and authors are consistent
  frontmatter  only name/description/license/metadata; name matches the folder; description length
  links        every relative markdown link inside each skill (and root docs) resolves
  imports      skills with metadata.upstream have LICENSE, PROVENANCE.md, a register row, a notices
               entry, original copyright preserved, and attribution headers on derived files
  branding     no upstream branding left outside LICENSE / PROVENANCE / attribution headers
  scripts      every scripts/*.py answers --help (mentioning --json), imports only the standard
               library, and makes no network calls

Usage:  python scripts/validate_skills.py [--json]
Exit:   0 all checks pass, 1 warnings only, 2 errors
"""

import argparse
import json
import pathlib
import re
import subprocess
import sys
from typing import Dict, List

ROOT = pathlib.Path(__file__).resolve().parent.parent
ALLOWED_FRONTMATTER = {"name", "description", "license", "metadata"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HEADER_MARK = "GrowthSpree agent-skills library"
BANNED_PHRASES = ["Claude Skills Factory", "Hey Claude—I just added", "Hey Claude-I just added"]
UPSTREAM_ALLOWED_FILES = {"LICENSE", "PROVENANCE.md"}
NETWORK_MODULES = {"urllib", "http", "socket", "requests", "httpx", "aiohttp", "ftplib", "smtplib"}
ROOT_DOCS = ["README.md", "CONVENTIONS.md", "IMPORTED_SKILLS.md", "THIRD_PARTY_NOTICES.md", "CLAUDE.md"]


class Report:
    def __init__(self) -> None:
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.passed: List[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def ok(self, msg: str) -> None:
        self.passed.append(msg)


def rel(path: pathlib.Path) -> str:
    return path.relative_to(ROOT).as_posix()


def load_json(path: pathlib.Path, report: Report):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        report.error(f"{rel(path)}: cannot parse JSON ({exc})")
        return None


def parse_frontmatter(text: str):
    """Return (top-level keys, scalar values) for the YAML frontmatter, or None if absent."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    keys: List[str] = []
    scalars: Dict[str, str] = {}
    for line in text[4:end].splitlines():
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if match:
            keys.append(match.group(1))
            value = match.group(2).strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            scalars[match.group(1)] = value
    return keys, scalars, text[4:end]


def check_manifests(report: Report) -> List[pathlib.Path]:
    marketplace_path = ROOT / ".claude-plugin" / "marketplace.json"
    plugin_dirs: List[pathlib.Path] = []
    marketplace = load_json(marketplace_path, report) if marketplace_path.exists() else None
    if marketplace is None:
        report.error(".claude-plugin/marketplace.json missing or invalid")
        return plugin_dirs
    if not isinstance(marketplace.get("owner"), dict) or not marketplace["owner"].get("name"):
        report.error("marketplace.json: 'owner' must be an object with a name")
    for entry in marketplace.get("plugins", []):
        name = entry.get("name", "?")
        source = ROOT / entry.get("source", "")
        manifest_path = source / ".claude-plugin" / "plugin.json"
        if not manifest_path.exists():
            report.error(f"marketplace plugin '{name}': {rel(manifest_path) if source.exists() else entry.get('source')} not found")
            continue
        plugin_dirs.append(source)
        manifest = load_json(manifest_path, report)
        if manifest is None:
            continue
        if manifest.get("name") != name:
            report.error(f"{rel(manifest_path)}: name '{manifest.get('name')}' != marketplace name '{name}'")
        if not isinstance(manifest.get("author"), dict):
            report.error(f"{rel(manifest_path)}: 'author' must be an object")
        if entry.get("version") and manifest.get("version") != entry.get("version"):
            report.error(f"{rel(manifest_path)}: version {manifest.get('version')} != marketplace {entry.get('version')}")
        if not (source / "README.md").exists():
            report.warn(f"{rel(source)}: no README.md")
        report.ok(f"manifest {name}")
    return plugin_dirs


def check_links(md_file: pathlib.Path, report: Report) -> None:
    text = md_file.read_text(encoding="utf-8")
    text = re.sub(r"```.*?```", "", text, flags=re.S)  # ignore fenced code
    for target in LINK_RE.findall(text):
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            continue
        path_part = target.split("#", 1)[0]
        if path_part and not (md_file.parent / path_part).resolve().exists():
            report.error(f"{rel(md_file)}: broken link '{target}'")


def check_scripts(skill_dir: pathlib.Path, report: Report) -> None:
    stdlib = set(getattr(sys, "stdlib_module_names", ()))
    for script in sorted((skill_dir / "scripts").glob("*.py")):
        source = script.read_text(encoding="utf-8")
        local = {p.stem for p in script.parent.glob("*.py")}
        for module in re.findall(r"^\s*(?:from|import)\s+([A-Za-z_][\w]*)", source, flags=re.M):
            if module in NETWORK_MODULES:
                report.error(f"{rel(script)}: imports network module '{module}'")
            elif stdlib and module not in stdlib and module not in local and module != "__future__":
                report.error(f"{rel(script)}: imports non-standard-library module '{module}'")
            elif module in local:
                report.warn(f"{rel(script)}: imports sibling module '{module}' (scripts should be self-contained)")
        proc = subprocess.run([sys.executable, "-B", str(script), "--help"],
                              capture_output=True, text=True, encoding="utf-8", timeout=60)
        if proc.returncode != 0:
            report.error(f"{rel(script)}: --help exited {proc.returncode}")
        elif "--json" not in proc.stdout:
            report.error(f"{rel(script)}: --help does not offer --json")
        if 'if __name__ == "__main__"' not in source and "if __name__ == '__main__'" not in source:
            report.error(f"{rel(script)}: no __main__ guard")


def check_import_record(skill_dir: pathlib.Path, report: Report) -> None:
    skill_path = rel(skill_dir)
    for required in ("LICENSE", "PROVENANCE.md"):
        if not (skill_dir / required).exists():
            report.error(f"{skill_path}: imported skill has no {required}")
    register = ROOT / "IMPORTED_SKILLS.md"
    if not register.exists() or skill_path not in register.read_text(encoding="utf-8"):
        report.error(f"{skill_path}: no row in IMPORTED_SKILLS.md")
    notices = ROOT / "THIRD_PARTY_NOTICES.md"
    notices_text = notices.read_text(encoding="utf-8") if notices.exists() else ""
    if skill_path not in notices_text:
        report.error(f"{skill_path}: not listed in THIRD_PARTY_NOTICES.md")
    license_path = skill_dir / "LICENSE"
    if license_path.exists():
        lines = license_path.read_text(encoding="utf-8").splitlines()
        upstream_lines = [l for l in lines if l.startswith("Copyright") and "GrowthSpree" not in l]
        if not upstream_lines:
            report.error(f"{skill_path}/LICENSE: original upstream copyright line missing")
        for line in upstream_lines:
            if line not in notices_text:
                report.error(f"{skill_path}/LICENSE: '{line}' not reproduced in THIRD_PARTY_NOTICES.md")
    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file() or path.suffix not in (".py", ".md") or "__pycache__" in path.parts:
            continue
        if path.name in ("SKILL.md", "PROVENANCE.md"):
            continue
        head = "\n".join(path.read_text(encoding="utf-8").splitlines()[:6])
        if HEADER_MARK not in head:
            report.error(f"{rel(path)}: missing GrowthSpree attribution header")


def check_branding(skill_dir: pathlib.Path, report: Report) -> None:
    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file() or path.suffix not in (".py", ".md", ".json") or path.name in UPSTREAM_ALLOWED_FILES:
            continue
        text = path.read_text(encoding="utf-8")
        frontmatter_end = text.find("\n---\n", 4) if path.name == "SKILL.md" else -1
        lines = text.splitlines()
        header_lines = 6 if HEADER_MARK in "\n".join(lines[:6]) else 0
        for number, line in enumerate(lines, 1):
            for phrase in BANNED_PHRASES:
                if phrase in line:
                    report.error(f"{rel(path)}:{number}: upstream branding '{phrase}'")
            if "alirezarezvani" in line and "Derived from" not in line and number > header_lines:
                in_frontmatter = path.name == "SKILL.md" and text[:frontmatter_end].count("\n") >= number
                if not in_frontmatter:
                    report.error(f"{rel(path)}:{number}: upstream reference outside attribution")


def check_skill(skill_md: pathlib.Path, report: Report) -> None:
    skill_dir = skill_md.parent
    text = skill_md.read_text(encoding="utf-8")
    parsed = parse_frontmatter(text)
    if parsed is None:
        report.error(f"{rel(skill_md)}: missing YAML frontmatter")
        return
    keys, scalars, raw = parsed
    extra = set(keys) - ALLOWED_FRONTMATTER
    if extra:
        report.error(f"{rel(skill_md)}: disallowed frontmatter fields {sorted(extra)}")
    name = scalars.get("name", "")
    if name != skill_dir.name:
        report.error(f"{rel(skill_md)}: name '{name}' != folder '{skill_dir.name}'")
    if not NAME_RE.match(name) or len(name) > 64:
        report.error(f"{rel(skill_md)}: name must be kebab-case, <= 64 chars")
    description = scalars.get("description", "")
    if not description:
        report.error(f"{rel(skill_md)}: empty description")
    elif len(description) > 1024:
        report.error(f"{rel(skill_md)}: description is {len(description)} chars (max 1024)")
    if not re.search(r"^\s+version:", raw, flags=re.M):
        report.warn(f"{rel(skill_md)}: no metadata.version")
    for md_file in sorted(skill_dir.rglob("*.md")):
        check_links(md_file, report)
    if (skill_dir / "scripts").is_dir():
        check_scripts(skill_dir, report)
    if re.search(r"^\s+upstream:", raw, flags=re.M):
        check_import_record(skill_dir, report)
    check_branding(skill_dir, report)
    report.ok(f"skill {rel(skill_dir)}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Validate the GrowthSpree agent-skills library.")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    args = parser.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    report = Report()
    plugin_dirs = check_manifests(report)
    skills = sorted(p for d in plugin_dirs for p in (d / "skills").glob("*/SKILL.md"))
    orphans = sorted(set(ROOT.glob("*/skills/*/SKILL.md")) - set(skills))
    for orphan in orphans:
        report.warn(f"{rel(orphan.parent)}: skill is not in any marketplace plugin")
    for skill_md in skills + orphans:
        check_skill(skill_md, report)
    for doc in ROOT_DOCS:
        if (ROOT / doc).exists():
            check_links(ROOT / doc, report)

    if args.json:
        print(json.dumps({"errors": report.errors, "warnings": report.warnings, "passed": report.passed}, indent=2))
    else:
        for item in report.passed:
            print(f"PASS  {item}")
        for item in report.warnings:
            print(f"WARN  {item}")
        for item in report.errors:
            print(f"FAIL  {item}")
        print(f"\n{len(skills) + len(orphans)} skill(s): {len(report.errors)} error(s), {len(report.warnings)} warning(s)")
    if report.errors:
        return 2
    return 1 if report.warnings else 0


if __name__ == "__main__":
    sys.exit(main())
