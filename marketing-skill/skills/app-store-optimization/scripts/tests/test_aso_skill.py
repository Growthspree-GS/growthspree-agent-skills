#!/usr/bin/env python3
# GrowthSpree agent-skills library: app-store-optimization (original GrowthSpree file).
"""
Test suite for the app-store-optimization skill scripts (standard library only).

Run from the repository root:
    python -m unittest discover -s marketing-skill/skills/app-store-optimization/scripts/tests -v
"""

import importlib
import inspect
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

TESTS_DIR = pathlib.Path(__file__).resolve().parent
SCRIPTS_DIR = TESTS_DIR.parent
EXAMPLES_DIR = SCRIPTS_DIR.parent / "examples"
sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(TESTS_DIR))

from regenerate_examples import TOOLS, strip_volatile  # noqa: E402

# Public library API inherited from upstream; must stay backward compatible.
UPSTREAM_API = {
    "ab_test_planner": ("plan_ab_test", ["test_type", "variant_a", "variant_b", "hypothesis", "baseline_conversion"]),
    "aso_scorer": ("calculate_aso_score", ["metadata", "ratings", "keyword_performance", "conversion"]),
    "competitor_analyzer": ("analyze_competitor_set", ["category", "competitors_data", "platform"]),
    "keyword_analyzer": ("analyze_keyword_set", ["keywords_data"]),
    "launch_checklist": ("generate_launch_checklist", ["platform", "app_info", "launch_date"]),
    "localization_helper": ("plan_localization_strategy", ["current_market", "budget_level", "monthly_downloads"]),
    "metadata_optimizer": ("optimize_app_metadata", ["platform", "app_info", "target_keywords"]),
    "review_analyzer": ("analyze_reviews", ["app_name", "reviews"]),
}


def run_cli(tool, *args, stdin=None, script_dir=SCRIPTS_DIR):
    return subprocess.run(
        [sys.executable, "-B", str(pathlib.Path(script_dir) / f"{tool}.py"), *args],
        input=stdin, capture_output=True, text=True, encoding="utf-8",
    )


class CliContractTests(unittest.TestCase):
    """Every script honours the shared CLI contract."""

    def test_help_exits_zero(self):
        for tool in TOOLS:
            with self.subTest(tool=tool):
                proc = run_cli(tool, "--help")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertIn("--input", proc.stdout)
                self.assertIn("--json", proc.stdout)

    def test_no_input_exits_two(self):
        for tool in TOOLS:
            with self.subTest(tool=tool):
                self.assertEqual(run_cli(tool).returncode, 2)

    def test_bad_json_exits_two(self):
        for tool in TOOLS:
            with self.subTest(tool=tool):
                proc = run_cli(tool, "--input", "-", stdin="{not json")
                self.assertEqual(proc.returncode, 2)
                self.assertIn("invalid input", proc.stderr)

    def test_missing_file_exits_two(self):
        proc = run_cli("aso_scorer", "--input", str(EXAMPLES_DIR / "does-not-exist.json"))
        self.assertEqual(proc.returncode, 2)

    def test_demo_json_envelope(self):
        for tool in TOOLS:
            with self.subTest(tool=tool):
                proc = run_cli(tool, "--demo", "--json")
                self.assertIn(proc.returncode, (0, 1), proc.stderr)
                envelope = json.loads(proc.stdout)
                self.assertEqual(envelope["tool"], tool)
                self.assertEqual(set(envelope), {"tool", "version", "warnings", "result"})
                self.assertEqual(proc.returncode == 1, bool(envelope["warnings"]))

    def test_demo_text_output(self):
        for tool in TOOLS:
            with self.subTest(tool=tool):
                proc = run_cli(tool, "--demo")
                self.assertIn(proc.returncode, (0, 1), proc.stderr)
                self.assertTrue(proc.stdout.strip())

    def test_golden_examples(self):
        for tool in TOOLS:
            with self.subTest(tool=tool):
                input_path = EXAMPLES_DIR / f"{tool}.input.json"
                expected = json.loads((EXAMPLES_DIR / f"{tool}.output.json").read_text(encoding="utf-8"))
                proc = run_cli(tool, "--input", str(input_path), "--json")
                self.assertIn(proc.returncode, (0, 1), proc.stderr)
                self.assertEqual(strip_volatile(json.loads(proc.stdout)), expected)

    def test_output_independent_of_hash_seed(self):
        """Output must not depend on Python's per-process string hash randomisation."""
        import os
        for tool in TOOLS:
            with self.subTest(tool=tool):
                outputs = set()
                for seed in ("1", "2", "3"):
                    proc = subprocess.run(
                        [sys.executable, "-B", str(SCRIPTS_DIR / f"{tool}.py"), "--demo", "--json"],
                        capture_output=True, text=True, encoding="utf-8",
                        env={**os.environ, "PYTHONHASHSEED": seed},
                    )
                    outputs.add(json.dumps(strip_volatile(json.loads(proc.stdout)), sort_keys=True))
                self.assertEqual(len(outputs), 1)

    def test_scripts_run_standalone(self):
        """Each script works when copied alone into an empty folder (no sibling imports)."""
        for tool in TOOLS:
            with self.subTest(tool=tool), tempfile.TemporaryDirectory() as tmp:
                shutil.copy(SCRIPTS_DIR / f"{tool}.py", tmp)
                proc = run_cli(tool, "--demo", "--json", script_dir=tmp)
                self.assertIn(proc.returncode, (0, 1), proc.stderr)


class UpstreamApiTests(unittest.TestCase):
    def test_wrapper_signatures_unchanged(self):
        for module_name, (func_name, params) in UPSTREAM_API.items():
            with self.subTest(module=module_name):
                func = getattr(importlib.import_module(module_name), func_name)
                self.assertEqual(list(inspect.signature(func).parameters), params)


class BugFixTests(unittest.TestCase):
    def test_competitor_keywords_string_accepted(self):
        from competitor_analyzer import analyze_competitor_set
        base = {"app_name": "A", "title": "A: To-Do List", "description": "task planner", "rating": 4.5,
                "ratings_count": 1000}
        as_string = analyze_competitor_set("Productivity", [dict(base, keywords="todo, task,planner")])
        as_list = analyze_competitor_set("Productivity", [dict(base, keywords=["todo", "task", "planner"])])
        self.assertEqual(as_string, as_list)


class ToolBehaviourTests(unittest.TestCase):
    def test_metadata_over_limit_exits_one(self):
        proc = run_cli("metadata_optimizer", "--platform", "ios", "--title", "X" * 31, "--json")
        self.assertEqual(proc.returncode, 1)
        envelope = json.loads(proc.stdout)
        self.assertEqual(envelope["result"]["platform"], "apple")
        self.assertFalse(envelope["result"]["validation"]["is_valid"])

    def test_metadata_android_description_maps_to_full_description(self):
        proc = run_cli("metadata_optimizer", "--platform", "android", "--description", "Plan your day", "--json")
        fields = json.loads(proc.stdout)["result"]["validation"]["field_status"]
        self.assertIn("full_description", fields)

    def test_ab_sample_size_and_significance(self):
        proc = run_cli("ab_test_planner", "--cvr", "0.05", "--lift", "0.10", "--json")
        sample = json.loads(proc.stdout)["result"]["sample_size_requirements"]
        self.assertEqual(sample["confidence_level"], "high")
        self.assertEqual(sample["sample_size_per_variant"], 31200)
        results = {"results": {"a_conversions": 420, "a_visitors": 10000, "b_conversions": 480, "b_visitors": 10000}}
        proc = run_cli("ab_test_planner", "--input", "-", "--json", stdin=json.dumps(results))
        stats = json.loads(proc.stdout)["result"]["significance"]["statistical_analysis"]
        self.assertAlmostEqual(stats["p_value"], 0.0407, places=3)
        self.assertTrue(stats["is_significant_95"])

    def test_ab_rejects_percent_style_rate(self):
        self.assertEqual(run_cli("ab_test_planner", "--cvr", "5").returncode, 2)

    def test_localization_warns_on_unknown_market(self):
        proc = run_cli("localization_helper", "--downloads", "1000", "--locales", "de-DE,xx-XX",
                       "--cost", "5000", "--json")
        warnings = json.loads(proc.stdout)["warnings"]
        self.assertTrue(any("xx-XX" in w for w in warnings))

    def test_aso_scorer_partial_input_warns(self):
        proc = run_cli("aso_scorer", "--input", "-", "--json", stdin='{"ratings": {"average_rating": 4.0}}')
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(run_cli("aso_scorer", "--input", "-", stdin="{}").returncode, 2)


class PipelineTests(unittest.TestCase):
    def setUp(self):
        from aso_pipeline import analyze_pipeline
        self.analyze = analyze_pipeline

    def test_conversion_cost_and_ladder_math(self):
        result, warnings = self.analyze({
            "funnel": {"installs": 1000, "signups": 400, "sqls": 20, "opportunities": 10, "closed_won": 2},
            "spend": 5000, "average_deal_value": 10000, "closed_won_revenue": 24000,
            "value_ladder": {"signups": 1, "sqls": 50, "opportunities": 300}, "signup_unit_value": 10,
        })
        self.assertEqual(warnings, [])
        stages = {row["stage"]: row for row in result["stages"]}
        self.assertEqual(stages["signups"]["conversion_from_previous"], 0.4)
        self.assertEqual(stages["sqls"]["conversion_from_previous"], 0.05)
        self.assertEqual(stages["sqls"]["previous_stage"], "signups")
        self.assertEqual(result["efficiency"]["cost_per_sqls"], 250.0)
        self.assertEqual(result["pipeline"]["pipeline_value"], 100000)
        self.assertEqual(result["pipeline"]["win_rate"], 0.2)
        self.assertEqual(result["pipeline"]["install_to_sql"], 0.02)
        self.assertEqual(result["efficiency"]["pipeline_to_spend"], 20.0)
        self.assertEqual(result["value_ladder"]["weighted_units"], 400 + 20 * 50 + 10 * 300)
        self.assertEqual(result["value_ladder"]["weighted_value"], 44000.0)

    def test_funnel_inversion_flagged(self):
        _, warnings = self.analyze({"funnel": {"installs": 100, "signups": 150, "sqls": 3}, "spend": 10,
                                    "value_ladder": {"signups": 1}})
        self.assertTrue(any("funnel inversion" in w for w in warnings))

    def test_volume_without_pipeline_flagged(self):
        _, warnings = self.analyze({
            "funnel": {"installs": 1200, "sqls": 20, "opportunities": 8}, "spend": 100,
            "previous": {"installs": 1000, "sqls": 21, "opportunities": 8}, "value_ladder": {"sqls": 1},
        })
        self.assertTrue(any("without pipeline" in w for w in warnings))

    def test_default_ladder_and_missing_pipeline_warn(self):
        _, warnings = self.analyze({"funnel": {"impressions": 1000, "installs": 50}})
        joined = " ".join(warnings)
        self.assertIn("default value ladder", joined)
        self.assertIn("no pipeline stages", joined)
        self.assertIn("no 'spend'", joined)

    def test_invalid_inputs_rejected(self):
        for bad in ({"funnel": {"installs": 10}}, {"funnel": {"installs": -1, "sqls": 1}},
                    {"funnel": {"installs": 10, "leads": 2}}, {"funnel": "x"},
                    {"funnel": {"installs": 10, "sqls": 1}, "value_ladder": {"mqls": 5}}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    self.analyze(bad)


if __name__ == "__main__":
    unittest.main()
