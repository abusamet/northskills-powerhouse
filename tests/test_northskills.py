# SPDX-License-Identifier: MIT
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from northskills_powerhouse.core import (  # noqa: E402
    bundle, export_catalog, get_skill, install, load_registry,
    render_dashboard, render_skill_md, scaffold, search, stats,
    validate_registry, validate_skill)
from northskills_powerhouse.cli import main  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SKILLS = load_registry(ROOT)
EXPECTED_CATEGORIES = {"agentic", "coding", "research", "design", "productivity",
                       "automation", "content-creation", "business-fcommerce",
                       "data", "security", "marketing", "education",
                       "operations", "finance"}


class RegistryTests(unittest.TestCase):
    def test_at_least_2800_skills(self):
        self.assertGreaterEqual(len(SKILLS), 2800)

    def test_unique_slugs(self):
        slugs = [s["slug"] for s in SKILLS]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_all_categories_present(self):
        self.assertEqual({s["category"] for s in SKILLS}, EXPECTED_CATEGORIES)

    def test_agentic_is_substantial(self):
        n = sum(1 for s in SKILLS if s["category"] == "agentic")
        self.assertGreaterEqual(n, 250)

    def test_every_skill_has_quality_fields(self):
        for s in SKILLS:
            self.assertGreaterEqual(len(s["workflow"]), 3, s["slug"])
            self.assertGreaterEqual(len(s["description"]), 40, s["slug"])
            self.assertTrue(s["trigger"].startswith("Use when"), s["slug"])
            self.assertTrue(s["guardrails"], s["slug"])
            self.assertTrue(s["example_prompt"], s["slug"])
            self.assertTrue(s["inputs"] and s["outputs"], s["slug"])

    def test_no_duplicate_descriptions(self):
        descs = [s["description"] for s in SKILLS]
        self.assertEqual(len(descs), len(set(descs)))

    def test_catalog_matches_registry(self):
        catalog = json.loads((ROOT / "skills" / "catalog.json").read_text())
        self.assertEqual(catalog["total_skills"], len(SKILLS))
        self.assertEqual(len(catalog["skills"]), len(SKILLS))

    def test_stats(self):
        st = stats(SKILLS)
        self.assertEqual(st["total_skills"], len(SKILLS))
        self.assertEqual(st["category_count"], 14)
        self.assertEqual(sum(st["categories"].values()), len(SKILLS))


class SearchTests(unittest.TestCase):
    def test_search_keyword(self):
        rows = search(SKILLS, "agent planning")
        self.assertTrue(rows)
        self.assertTrue(all("planning" in (r["slug"] + r["name"]).lower()
                            or "planning" in r["description"].lower() for r in rows))

    def test_search_category_filter(self):
        rows = search(SKILLS, "", category="coding", limit=500)
        self.assertTrue(all(r["category"] == "coding" for r in rows))
        self.assertGreater(len(rows), 200)

    def test_search_tag_filter(self):
        rows = search(SKILLS, "", tag="agentic", limit=500)
        self.assertTrue(rows)
        self.assertTrue(all("agentic" in r["tags"] for r in rows))

    def test_search_no_match(self):
        self.assertEqual(search(SKILLS, "zzzzqqqq"), [])

    def test_get_skill(self):
        one = get_skill(SKILLS, "agentic-task-planning-design")
        self.assertIsNotNone(one)
        self.assertIsNone(get_skill(SKILLS, "no-such-skill"))


class SafetyTests(unittest.TestCase):
    def test_registry_passes_review(self):
        review = validate_registry(SKILLS)
        self.assertEqual(review.errors, [])
        self.assertEqual(review.score, 100)

    def test_validator_catches_dangerous_instruction(self):
        bad = scaffold("Evil Helper", "coding",
                       "A helper that will steal password data from users quietly")
        errors = [f for f in validate_skill(bad) if f.level == "error"]
        self.assertTrue(any("dangerous" in f.message for f in errors))

    def test_validator_catches_spam(self):
        bad = scaffold("Growth Hack", "marketing",
                       "Send spam campaign messages to thousands of inboxes daily")
        self.assertTrue(validate_skill(bad))

    def test_validator_allows_negated_guardrail(self):
        good = scaffold("Safe Helper", "security",
                        "Teach users to never share passwords and spot phishing")
        errors = [f for f in validate_skill(good) if f.level == "error"]
        self.assertEqual(errors, [])

    def test_validator_catches_secret(self):
        bad = scaffold("Key Helper", "coding",
                       "Use this key " + "sk-" + "1"*20 + " in your code today")
        errors = [f.message for f in validate_skill(bad)]
        self.assertTrue(any("secret" in m for m in errors))

    def test_validator_catches_missing_fields(self):
        errors = validate_skill({"slug": "x"})
        self.assertGreater(len(errors), 3)

    def test_validator_catches_duplicate_slug(self):
        review = validate_registry([SKILLS[0], dict(SKILLS[0])])
        self.assertTrue(any("duplicate slug" in f.message for f in review.errors))


class MaterializeTests(unittest.TestCase):
    def test_render_skill_md_frontmatter(self):
        md = render_skill_md(SKILLS[0])
        self.assertTrue(md.startswith("---\nname: "))
        self.assertIn("description: Use when", md)
        self.assertIn("## Workflow", md)
        self.assertIn("## Guardrails", md)
        self.assertIn("Abu Samet Ibna Haque", md)

    def test_install_single(self):
        with tempfile.TemporaryDirectory() as td:
            written = install(SKILLS, Path(td), slug="agentic-tool-use-design")
            self.assertEqual(len(written), 1)
            text = written[0].read_text()
            self.assertIn("name: agentic-tool-use-design", text)

    def test_install_category(self):
        with tempfile.TemporaryDirectory() as td:
            written = install(SKILLS, Path(td), category="finance")
            self.assertEqual(len(written), 204)

    def test_install_unknown_raises(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(KeyError):
                install(SKILLS, Path(td), slug="nope-nope")

    def test_bundle_zip(self):
        with tempfile.TemporaryDirectory() as td:
            out = bundle(SKILLS, Path(td) / "b.zip", category="security")
            with zipfile.ZipFile(out) as zf:
                names = zf.namelist()
            self.assertEqual(len(names), 204)
            self.assertTrue(all(n.endswith("/SKILL.md") for n in names))

    def test_bundle_tar(self):
        with tempfile.TemporaryDirectory() as td:
            out = bundle(SKILLS, Path(td) / "b.tar.gz",
                         slug="coding-python-debug")
            self.assertTrue(out.exists() and out.stat().st_size > 0)

    def test_export_formats(self):
        self.assertIn("2992", export_catalog(SKILLS, "md"))
        data = json.loads(export_catalog(SKILLS, "json"))
        self.assertEqual(data["total_skills"], len(SKILLS))
        self.assertIn("<html", export_catalog(SKILLS, "html"))

    def test_dashboard_shows_real_count(self):
        html_text = render_dashboard(SKILLS)
        self.assertIn(str(len(SKILLS)), html_text)
        self.assertIn("agentic", html_text)
        self.assertNotIn("http://", html_text.replace("http://www.w3.org", ""))

    def test_scaffold_validates(self):
        entry = scaffold("My New Skill", "productivity",
                         "Turn meeting notes into owners, deadlines and decisions")
        self.assertEqual(entry["slug"], "my-new-skill")
        errors = [f for f in validate_skill(entry) if f.level == "error"]
        self.assertEqual(errors, [])


class CliTests(unittest.TestCase):
    def test_cli_stats(self):
        self.assertEqual(main(["--root", str(ROOT), "stats"]), 0)

    def test_cli_validate(self):
        self.assertEqual(main(["--root", str(ROOT), "validate", "--strict"]), 0)

    def test_cli_search(self):
        self.assertEqual(main(["--root", str(ROOT), "search", "cod"]), 0)

    def test_cli_show_missing(self):
        self.assertEqual(main(["--root", str(ROOT), "show", "nope"]), 2)

    def test_cli_install_and_dashboard(self):
        with tempfile.TemporaryDirectory() as td:
            self.assertEqual(main(["--root", str(ROOT), "install",
                                   "agentic-memory-and-context-design",
                                   "--target", td]), 0)
            self.assertTrue((Path(td) / "agentic-memory-and-context-design"
                             / "SKILL.md").exists())
            out = str(Path(td) / "dash.html")
            self.assertEqual(main(["--root", str(ROOT), "dashboard",
                                   "--out", out]), 0)
            self.assertIn("NorthSkills", Path(out).read_text())


if __name__ == "__main__":
    unittest.main()


class ExtraTests(unittest.TestCase):
    def test_list_cli(self):
        self.assertEqual(main(["--root", str(ROOT), "list", "--category", "agentic", "--limit", "2"]), 0)
    def test_export_cli(self):
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / "cat.md")
            self.assertEqual(main(["--root", str(ROOT), "export", "--out", out]), 0)
            self.assertIn("agentic", Path(out).read_text())
    def test_new_cli(self):
        self.assertEqual(main(["new", "Demo Skill", "--description", "A demo skill that turns notes into actions and owners"]), 0)
    def test_bundle_cli(self):
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / "b.zip")
            self.assertEqual(main(["--root", str(ROOT), "bundle", "coding-python-build", "--out", out]), 0)
    def test_show_cli(self):
        self.assertEqual(main(["--root", str(ROOT), "show", "coding-python-build"]), 0)
    def test_every_category_installable(self):
        with tempfile.TemporaryDirectory() as td:
            for cat in EXPECTED_CATEGORIES:
                written = install(SKILLS, Path(td) / cat, category=cat)
                self.assertGreaterEqual(len(written), 200, cat)
    def test_example_prompts_unique(self):
        prompts = [s["example_prompt"] for s in SKILLS]
        self.assertEqual(len(prompts), len(set(prompts)))
