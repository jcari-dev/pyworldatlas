from dataclasses import fields
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import re
import unittest

from pyworldatlas import Atlas, Country, __version__


ROOT = Path(__file__).resolve().parents[1]


class EducationalPolicyTests(unittest.TestCase):
    def test_documentation_discovery_metadata_is_published(self):
        docs_config = (ROOT / "docs/source/conf.py").read_text(encoding="utf-8")
        layout = (ROOT / "docs/source/_templates/layout.html").read_text(
            encoding="utf-8"
        )
        robots = (ROOT / "docs/source/robots.txt").read_text(encoding="utf-8")

        self.assertIn("html_baseurl", docs_config)
        self.assertIn('html_favicon = "_static/globe.svg"', docs_config)
        self.assertIn('templates_path = ["_templates"]', docs_config)
        self.assertIn('app.connect("html-page-context", _set_page_url)', docs_config)
        self.assertIn('app.connect("build-finished", _write_sitemap)', docs_config)
        self.assertIn("| PyWorldAtlas</title>", layout)
        self.assertNotIn("&" + "mdash;", layout)
        self.assertIn('name="description"', layout)
        self.assertIn('property="og:title"', layout)
        self.assertIn('type="application/ld+json"', layout)
        self.assertIn("/sitemap.xml", robots)
        self.assertTrue((ROOT / "docs/source/_static/globe.svg").is_file())

    def test_changelog_release_headings_do_not_include_dates(self):
        dated_heading = r"(?m)^(?:## )?\d+\.\d+\.\d+.*\b20\d{2}-\d{2}-\d{2}\b"
        for path in (ROOT / "CHANGELOG.md", ROOT / "docs/source/changelog.rst"):
            with self.subTest(path=path):
                self.assertNotRegex(path.read_text(encoding="utf-8"), dated_heading)

    def test_repository_presentation_is_current(self):
        obsolete = {
            "MIGRATION_FROM_0.0.md",
            "MILESTONE_0_1_REPORT.md",
            "RELEASE_0_2_STATUS.md",
            "RELEASE_0_3_STATUS.md",
            "RELEASE_0_3_1_STATUS.md",
            "RELEASE_0_4_STATUS.md",
            "RELEASE_0_5_STATUS.md",
            "RELEASE_0_6_STATUS.md",
            "RELEASE_0_7_STATUS.md",
        }
        self.assertFalse(any((ROOT / name).exists() for name in obsolete))

        references = {
            "BOUNDARIES_AND_DISPUTES.md",
            "COUNTRY_IDENTITY_DATA_SPEC.md",
            "DATA_MODEL.md",
            "DATA_QUALITY.md",
            "DATA_SOURCES.md",
            "EDUCATIONAL_AND_NEUTRALITY_POLICY.md",
            "RELEASING.md",
            "ROADMAP_STATUS.md",
        }
        for name in references:
            self.assertFalse((ROOT / name).exists(), name)
            self.assertTrue((ROOT / "docs/project" / name).is_file(), name)

        for stem in (
            "baseline_0_2_0",
            "country_discovery_pilot_0_2_0",
            "release_candidate_0_2_0",
        ):
            self.assertFalse((ROOT / "build_data/reports" / f"{stem}.json").exists())
            self.assertFalse((ROOT / "build_data/reports" / f"{stem}.md").exists())

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        roadmap = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        status = json.loads(
            (ROOT / "build_data/reports/status.json").read_text(encoding="utf-8")
        )

        self.assertIn("browser playground", readme)
        self.assertIn("classrooms", readme)
        self.assertIn("Current release: Friendly by default (0.13)", roadmap)
        self.assertIn("does not publish their coordinates", roadmap)
        self.assertEqual(status["milestones"][-2]["name"], "12: The world in numbers")
        self.assertEqual(status["milestones"][-2]["status"], "complete")
        self.assertEqual(status["milestones"][-1]["release"], "Published as v0.13.0")

        for path in (
            "SECURITY.md",
            ".github/PULL_REQUEST_TEMPLATE.md",
            ".github/ISSUE_TEMPLATE/bug_report.yml",
            ".github/ISSUE_TEMPLATE/data_correction.yml",
            ".github/ISSUE_TEMPLATE/feature_request.yml",
        ):
            self.assertTrue((ROOT / path).is_file(), path)

    def test_browser_playground_is_versioned_and_published(self):
        playground = (ROOT / "docs/source/playground.rst").read_text(
            encoding="utf-8"
        )
        docs_index = (ROOT / "docs/source/index.rst").read_text(encoding="utf-8")
        docs_config = (ROOT / "docs/source/conf.py").read_text(encoding="utf-8")
        recipes = (ROOT / "docs/source/recipes.rst").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        worker = (ROOT / "docs/source/_static/playground-worker.mjs").read_text(
            encoding="utf-8"
        )
        interface = (ROOT / "docs/source/_static/playground.js").read_text(
            encoding="utf-8"
        )

        self.assertIn(
            f'data-package="pyworldatlas=={__version__}"',
            playground,
        )
        self.assertIn("playground", docs_index)
        self.assertIn("recipes", docs_index)
        self.assertIn("/playground.html", readme)
        self.assertIn("/recipes.html", readme)
        self.assertIn("micropip.install", worker)
        self.assertIn("import(`${provider.moduleBase}pyodide.mjs`)", worker)
        self.assertIn("https://unpkg.com/pyodide@", worker)
        self.assertIn("https://cdn.jsdelivr.net/pyodide/", worker)
        self.assertIn('const PYODIDE_VERSION = "314.0.3"', worker)
        self.assertNotIn("import { loadPyodide }", worker)
        self.assertIn('sys.platform == "emscripten"', worker)
        self.assertIn('kwargs["uri"] = False', worker)
        self.assertIn("Preparing browser-safe dataset access", worker)
        self.assertIn("json.dumps(_details)", worker)
        initialize = worker[worker.index("async function initialize") :]
        self.assertLess(
            initialize.index("Starting the browser Python worker"),
            initialize.index("loadBrowserPython()"),
        )
        self.assertIn("new Worker", interface)
        self.assertIn('{"defer": "defer"}', docs_config)
        self.assertIn("Python startup timed out", interface)
        self.assertIn("within 45 seconds", interface)

        preset_ids = re.findall(r'\n\s+id: "([^"]+)"', interface)
        recipe_links = re.findall(r"playground\.html#recipe=([a-z-]+)", recipes)
        self.assertEqual(len(preset_ids), 21)
        self.assertEqual(len(set(preset_ids)), 21)
        self.assertTrue(set(recipe_links).issubset(preset_ids))

    def test_documentation_has_one_primary_onboarding_path(self):
        docs_index = (ROOT / "docs/source/index.rst").read_text(encoding="utf-8")
        start_here = docs_index.split(":caption: Start here", 1)[1].split(
            ".. toctree::", 1
        )[0]
        redirect = (ROOT / "docs/source/explore.html").read_text(encoding="utf-8")
        docs_config = (ROOT / "docs/source/conf.py").read_text(encoding="utf-8")

        self.assertEqual(
            [
                line.strip()
                for line in start_here.splitlines()
                if line.startswith("   ") and line.strip()
            ],
            ["quickstart", "playground", "installation"],
        )
        self.assertFalse((ROOT / "docs/source/explore.rst").exists())
        self.assertIn("url=index.html#explore-the-atlas", redirect)
        self.assertIn(
            'html_extra_path = ["robots.txt", "explore.html", ".gitignore", "README.md"]',
            docs_config,
        )

    def test_installation_and_api_are_reader_friendly(self):
        installation = (ROOT / "docs/source/installation.rst").read_text(
            encoding="utf-8"
        )
        api = (ROOT / "docs/source/api.rst").read_text(encoding="utf-8")
        maps = (ROOT / "docs/source/maps.rst").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        styles = (ROOT / "docs/source/_static/pyworldatlas.css").read_text(
            encoding="utf-8"
        )
        rendered_installation = re.sub(r"\s+", " ", installation)

        self.assertIn("python -m pip install pyworldatlas", installation)
        self.assertIn("pyworldatlas --version", installation)
        self.assertIn("python -m pyworldatlas", installation)
        self.assertIn("pyworldatlas --version", readme)
        self.assertIn(
            'pyworldatlas = "pyworldatlas.__main__:main"',
            (ROOT / "pyproject.toml").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "only needed when replacing an older installed version",
            rendered_installation,
        )
        self.assertIn("Find the right object", api)
        self.assertIn("How to read an entry", api)
        self.assertIn("Country profile", api)
        self.assertIn(".rst-content dl.py.class > dd > dl.py", styles)
        self.assertNotIn("Drau", maps)

    def test_map_warning_is_specific_and_candid(self):
        maps = (ROOT / "docs/source/maps.rst").read_text(encoding="utf-8")
        rendered_words = re.sub(r"\s+", " ", maps)
        other_pages = "\n".join(
            path.read_text(encoding="utf-8")
            for path in (ROOT / "docs/source").glob("*.rst")
            if path.name != "maps.rst"
        )

        self.assertIn(".. warning::", maps)
        self.assertIn("Experimental feature", maps)
        self.assertIn("bug-shaped headache", rendered_words)
        self.assertNotIn("Experimental feature", other_pages)
        self.assertNotIn("bug-shaped headache", other_pages)

    def test_documentation_publishes_plain_text_indexes(self):
        docs_config = (ROOT / "docs/source/conf.py").read_text(encoding="utf-8")
        index = (ROOT / "docs/source/index.rst").read_text(encoding="utf-8")

        self.assertIn('app.connect("build-finished", _write_llms_files)', docs_config)
        self.assertIn('Path(app.outdir, "llms.txt")', docs_config)
        self.assertIn('Path(app.outdir, "llms-full.txt")', docs_config)
        self.assertIn('"README.md"]', docs_config)
        site_readme = (ROOT / "docs/source/README.md").read_text(encoding="utf-8")
        self.assertIn("github.com/jcari-dev/pyworldatlas/issues", site_readme)
        for page in re.findall(r"^   ([a-z_/]+)$", index, flags=re.MULTILINE):
            self.assertIn(f'"{page}"', docs_config, page)

    def test_documentation_offers_a_skip_link_and_readable_colors(self):
        layout = (ROOT / "docs/source/_templates/layout.html").read_text(encoding="utf-8")
        css = (ROOT / "docs/source/_static/pyworldatlas.css").read_text(encoding="utf-8")
        self.assertIn('href="#main-content">Skip to main content</a>', layout)
        self.assertIn('<span id="main-content" tabindex="-1"></span>', layout)
        self.assertIn(".atlas-skip-link:focus", css)

        def luminance(color: str) -> float:
            channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        def contrast(first: str, second: str) -> float:
            high, low = sorted((luminance(first), luminance(second)), reverse=True)
            return (high + 0.05) / (low + 0.05)

        variables = dict(re.findall(r"--(atlas-[a-z-]+):\s*(#[0-9a-f]{6})", css))
        for name in ("atlas-blue", "atlas-teal", "atlas-ink", "atlas-muted"):
            with self.subTest(color=name):
                self.assertGreaterEqual(contrast(variables[name], variables["atlas-blue-soft"]), 4.5)

    def test_project_text_uses_no_em_dashes(self):
        paths = [
            *ROOT.glob("*.md"),
            *(ROOT / "docs/project").glob("*.md"),
            *(ROOT / "docs/source").rglob("*.rst"),
            *(ROOT / "docs/source").glob("*.py"),
            *(ROOT / "docs/source").glob("*.md"),
            *(ROOT / "docs/source/_static").glob("*.js"),
            *(ROOT / "docs/source/_static").glob("*.css"),
            *(ROOT / "docs/source/_templates").glob("*.html"),
            *(ROOT / "src").rglob("*.py"),
            *(ROOT / "packages").rglob("*.py"),
            *(ROOT / "pipeline/src").rglob("*.py"),
            *(ROOT / "examples").rglob("*.py"),
            *(ROOT / "tests").rglob("*.py"),
            ROOT / "build_data/reports/status.json",
        ]
        forms = ("\N{EM DASH}", "\\" + "u2014", "&" + "mdash;")
        offenders = [
            str(path.relative_to(ROOT))
            for path in paths
            if any(form in path.read_text(encoding="utf-8") for form in forms)
        ]
        self.assertEqual(offenders, [])

    def test_documentation_deploy_excludes_build_caches(self):
        maintainer = (ROOT / "maintain.py").read_text(encoding="utf-8")
        generated_ignore = (ROOT / "docs/source/.gitignore").read_text(
            encoding="utf-8"
        )
        workflow = (ROOT / ".github/workflows/docs.yml").read_text(
            encoding="utf-8"
        )

        self.assertIn('"-d", "docs/_build/doctrees/html"', maintainer)
        self.assertIn('"-d", "docs/_build/doctrees/doctest"', maintainer)
        self.assertIn("/.doctrees/", generated_ignore)
        self.assertIn("https://pypi.org/pypi/pyworldatlas/${VERSION}/json", workflow)
        self.assertEqual(
            workflow.count("if: steps.pypi.outputs.published == 'true'"),
            2,
        )

    def test_map_showcase_is_published_on_both_front_pages(self):
        docs_index = (ROOT / "docs/source/index.rst").read_text(encoding="utf-8")
        maps = (ROOT / "docs/source/maps.rst").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        image = ROOT / "docs/source/_static/iceland-standard-map.png"
        animation = ROOT / "docs/source/_static/iceland-rotation.gif"
        compatibility_image = ROOT / "docs/source/_static/iceland-standard-map.svg"

        self.assertTrue(image.is_file())
        self.assertGreater(image.stat().st_size, 300_000)
        self.assertEqual(image.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        self.assertTrue(animation.is_file())
        self.assertGreater(animation.stat().st_size, 1_000_000)
        self.assertIn(animation.read_bytes()[:6], {b"GIF87a", b"GIF89a"})
        self.assertGreater(compatibility_image.stat().st_size, 400_000)
        self.assertIn(
            'viewBox="0 0 1702 1138"',
            compatibility_image.read_text(encoding="utf-8"),
        )
        self.assertIn("iceland-standard-map.png", docs_index)
        self.assertIn("iceland-rotation.gif", docs_index)
        self.assertIn("iceland-rotation.gif", maps)
        self.assertIn("iceland-rotation.gif", readme)
        self.assertIn('atlas.map("Iceland").show(auto_rotate=True)', docs_index)
        self.assertIn('atlas.map("Iceland").show(auto_rotate=True)', readme)
        self.assertIn("tools/create_map_gif.py", maps)

    def test_release_publishes_one_package_and_attaches_data_packs(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(
            encoding="utf-8"
        )

        self.assertIn("name: pypi\n", workflow)
        self.assertEqual(workflow.count("name: pypi-core-distributions"), 2)
        self.assertEqual(workflow.count("uses: pypa/gh-action-pypi-publish@"), 1)
        self.assertIn("dist/*.pack", workflow)
        self.assertIn('gh release create "$GITHUB_REF_NAME" dist/*', workflow)
        for retired in ("mapview", "mapdata", "packages/"):
            for path in (ROOT / ".github/workflows").glob("*.yml"):
                with self.subTest(retired=retired, workflow=path.name):
                    self.assertNotIn(retired, path.read_text(encoding="utf-8"))

    def test_workflow_actions_are_pinned_to_commits(self):
        pinned = re.compile(r"uses: [\w./-]+@[0-9a-f]{40} # v\d+\.\d+\.\d+$")
        seen = 0
        for path in (ROOT / ".github/workflows").glob("*.yml"):
            for line in path.read_text(encoding="utf-8").splitlines():
                if "uses:" in line:
                    seen += 1
                    with self.subTest(workflow=path.name, line=line.strip()):
                        self.assertRegex(line, pinned)
        self.assertGreater(seen, 10)

    def test_browser_playground_examples_execute(self):
        interface = (ROOT / "docs/source/_static/playground.js").read_text(
            encoding="utf-8"
        )
        examples = re.findall(
            r"code: `(.+?)`,\n\s+},",
            interface,
            flags=re.DOTALL,
        )

        self.assertEqual(len(examples), 21)
        for number, example in enumerate(examples, 1):
            with self.subTest(example=number), redirect_stdout(StringIO()):
                exec(
                    compile(example, f"<browser-playground-{number}>", "exec"),
                    {},
                )

    def test_policy_is_published_in_the_repository_and_documentation(self):
        policy = (
            ROOT / "docs/project/EDUCATIONAL_AND_NEUTRALITY_POLICY.md"
        ).read_text(
            encoding="utf-8"
        )
        conduct = (ROOT / "CODE_OF_CONDUCT.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        docs_index = (ROOT / "docs/source/index.rst").read_text(encoding="utf-8")

        for heading in (
            "## Editorial commitments",
            "## Source-selection policy",
            "## Country names, areas, and borders",
            "## Publication boundaries",
            "## Corrections and accountability",
        ):
            self.assertIn(heading, policy)
        self.assertIn("Unacceptable participation", conduct)
        self.assertIn(
            "docs/project/EDUCATIONAL_AND_NEUTRALITY_POLICY.md", readme
        )
        self.assertIn("educational_principles", docs_index)

    def test_country_profile_has_no_unused_classification(self):
        with Atlas() as atlas:
            self.assertTrue(all(not hasattr(country, "status") for country in atlas))

    def test_country_profile_contains_only_reviewed_fields(self):
        self.assertEqual(
            {field.name for field in fields(Country)},
            {
                "aliases",
                "anthems",
                "calling_codes",
                "capitals",
                "codes",
                "currency",
                "demonyms",
                "flag",
                "formal_name",
                "geography",
                "languages",
                "local_names",
                "major_cities",
                "mottos",
                "name",
                "names",
                "observed_timezones",
                "official_name",
                "population",
                "postal_code",
                "sources",
                "timezones",
                "travel",
                "top_level_domain",
            },
        )

    def test_every_runtime_source_has_a_declared_field_role(self):
        matrix = json.loads(
            (ROOT / "pipeline/config/field_sources.json").read_text(encoding="utf-8")
        )
        declared_sources = {
            source_id
            for field, source_ids in matrix.items()
            if field != "optional_map_surfaces"
            for source_id in source_ids
        }
        with Atlas() as atlas:
            runtime_sources = {
                source.id: source
                for country in atlas
                for source in country.sources
            }
        self.assertEqual(set(runtime_sources), declared_sources)
        self.assertEqual(
            set(matrix["optional_map_surfaces"]),
            {
                "geonames",
                "koppen-geiger-1991-2020",
                "natural-earth-map-viewer",
                "noaa-etopo-2022-ice-surface",
            },
        )
        self.assertTrue(
            all(
                source.name
                and source.homepage.startswith("https://")
                and source.retrieved_at
                for source in runtime_sources.values()
            )
        )


if __name__ == "__main__":
    unittest.main()
