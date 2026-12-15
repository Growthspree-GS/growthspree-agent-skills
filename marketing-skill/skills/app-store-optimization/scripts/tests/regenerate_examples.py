#!/usr/bin/env python3
# GrowthSpree agent-skills library: app-store-optimization (original GrowthSpree file).
"""
Regenerate the golden example pairs in ../../examples/.

For every tool, writes <tool>.input.json (the tool's embedded DEMO_INPUT) and
<tool>.output.json (the real --json output for that input). Run this only after
an intentional behaviour change, then review the diff before committing:

    python scripts/tests/regenerate_examples.py
"""

import importlib
import json
import pathlib
import subprocess
import sys

TESTS_DIR = pathlib.Path(__file__).resolve().parent
SCRIPTS_DIR = TESTS_DIR.parent
EXAMPLES_DIR = SCRIPTS_DIR.parent / "examples"
TOOLS = [
    "keyword_analyzer", "metadata_optimizer", "competitor_analyzer", "aso_scorer",
    "ab_test_planner", "review_analyzer", "launch_checklist", "localization_helper", "aso_pipeline",
]
VOLATILE_KEYS = {"test_id"}  # ab_test_planner ids are time-based


def strip_volatile(value):
    if isinstance(value, dict):
        return {k: strip_volatile(v) for k, v in value.items() if k not in VOLATILE_KEYS}
    if isinstance(value, list):
        return [strip_volatile(v) for v in value]
    return value


def run_tool(tool: str, input_path: pathlib.Path) -> dict:
    proc = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS_DIR / f"{tool}.py"), "--input", str(input_path), "--json"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if proc.returncode not in (0, 1):
        raise SystemExit(f"{tool} failed ({proc.returncode}): {proc.stderr}")
    return strip_volatile(json.loads(proc.stdout))


def main() -> None:
    sys.path.insert(0, str(SCRIPTS_DIR))
    EXAMPLES_DIR.mkdir(exist_ok=True)
    for tool in TOOLS:
        module = importlib.import_module(tool)
        input_path = EXAMPLES_DIR / f"{tool}.input.json"
        input_path.write_text(json.dumps(module.DEMO_INPUT, indent=2, ensure_ascii=False) + "\n",
                              encoding="utf-8", newline="\n")
        output = run_tool(tool, input_path)
        (EXAMPLES_DIR / f"{tool}.output.json").write_text(
            json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {tool}.input.json / {tool}.output.json")


if __name__ == "__main__":
    main()
