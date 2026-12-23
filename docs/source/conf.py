from datetime import datetime, timezone
import os
from pathlib import Path
import time
from urllib.parse import urljoin
from xml.sax.saxutils import escape


project = "PyWorldAtlas"
author = "PyWorldAtlas maintainers"
copyright = "2026, PyWorldAtlas maintainers"
release = "0.13.2"
version = "0.13"
extensions = [
    "sphinx.ext.autodoc", "sphinx.ext.autosummary", "sphinx.ext.napoleon",
    "sphinx.ext.doctest", "sphinx.ext.viewcode", "sphinx.ext.intersphinx",
    "sphinx.ext.githubpages",
]
autosummary_generate = True
autodoc_member_order = "bysource"
autodoc_class_signature = "separated"
autodoc_typehints_format = "short"
python_use_unqualified_type_names = True
nitpicky = True
nitpick_ignore = [
    ("py:class", "pathlib.Path"), ("py:class", "collections.abc.Callable"),
    ("py:class", "collections.abc.Iterator"),
    ("py:class", "datetime.date"), ("py:class", "datetime.datetime"),
]
html_theme = "sphinx_rtd_theme"
pygments_style = "xcode"
html_title = "PyWorldAtlas 0.13.2"
html_short_title = "PyWorldAtlas"
html_baseurl = "https://jcari-dev.github.io/pyworldatlas-documentation/"
html_favicon = "_static/globe.svg"
templates_path = ["_templates"]
html_theme_options = {
    "prev_next_buttons_location": "bottom",
    "style_external_links": True,
    "navigation_depth": 3,
    "collapse_navigation": False,
    "sticky_navigation": True,
    "includehidden": True,
    "titles_only": False,
}
html_context = {
    "display_github": False,
    "current_version": release,
    "site_url": html_baseurl,
    "seo_description": (
        "Offline world atlas for Python: 248 countries, 11 million places, World Bank "
        "statistics since 1960, 3D maps, sun times, and quizzes, with zero dependencies."
    ),
}
html_static_path = ["_static"]
html_extra_path = ["robots.txt", "explore.html", ".gitignore", "README.md"]
html_css_files = ["pyworldatlas.css"]
html_js_files = [("playground.js", {"defer": "defer"}), ("copy.js", {"defer": "defer"})]
rst_prolog = """
.. role:: atlas-flag
   :class: atlas-flag

.. role:: atlas-kicker
   :class: atlas-kicker

.. role:: atlas-example-label
   :class: atlas-example-label

.. |flag-br| image:: /_static/twemoji/1f1e7-1f1f7.svg
   :class: atlas-flag-image
   :width: 1.45em
   :alt: Brazil flag emoji

.. |flag-jp| image:: /_static/twemoji/1f1ef-1f1f5.svg
   :class: atlas-flag-image
   :width: 1.45em
   :alt: Japan flag emoji

.. |flag-ch| image:: /_static/twemoji/1f1e8-1f1ed.svg
   :class: atlas-flag-image
   :width: 1.45em
   :alt: Switzerland flag emoji

.. |flag-cn| image:: /_static/twemoji/1f1e8-1f1f3.svg
   :class: atlas-flag-image
   :width: 1.45em
   :alt: China flag emoji

.. |flag-fr| image:: /_static/twemoji/1f1eb-1f1f7.svg
   :class: atlas-flag-image
   :width: 1.45em
   :alt: France flag emoji

.. |flag-ae| image:: /_static/twemoji/1f1e6-1f1ea.svg
   :class: atlas-flag-image
   :width: 1.45em
   :alt: United Arab Emirates flag emoji
"""
exclude_patterns = ["_build"]


# Generated tables that are linked from the guides but are not worth a search result.
SITEMAP_EXCLUDED = frozenset({"_generated/project_status"})
DESCRIPTION_LIMIT = 155


def _write_sitemap(app, exception):
    """Write a sitemap containing every successfully built documentation page."""

    if exception is not None or app.builder.name != "html":
        return

    urls = [
        html_baseurl
        if docname == "index"
        else urljoin(html_baseurl, app.builder.get_target_uri(docname))
        for docname in sorted(app.env.found_docs)
        if docname not in SITEMAP_EXCLUDED
    ]
    # The site is rebuilt and deployed as a whole with each release, so every
    # page carries the build date. SOURCE_DATE_EPOCH keeps builds reproducible.
    built = datetime.fromtimestamp(
        int(os.environ.get("SOURCE_DATE_EPOCH", time.time())), tz=timezone.utc
    ).date().isoformat()
    entries = "\n".join(
        f"  <url><loc>{escape(url)}</loc><lastmod>{built}</lastmod></url>" for url in urls
    )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n"
        "</urlset>\n"
    )
    Path(app.outdir, "sitemap.xml").write_text(sitemap, encoding="utf-8")


LLMS_SECTIONS = (
    ("Start here", ("quickstart", "playground", "installation")),
    ("Examples and learning", ("learning", "quests", "cheatsheet", "teaching", "recipes")),
    (
        "Explore the atlas",
        (
            "country_profile", "places", "landmarks", "statistics", "maps", "physical_geography", "reference_facts",
            "rankings", "local_names", "capitals_cities", "coordinates_distances", "sun",
            "borders", "discovery", "searching", "serialization",
        ),
    ),
    (
        "Data and trust",
        (
            "why", "educational_principles", "data_sources", "data_quality",
            "_generated/project_status", "roadmap",
        ),
    ),
    ("Reference", ("api", "glossary", "migration", "changelog")),
)
LLMS_SUMMARY = (
    "PyWorldAtlas is an offline world-geography Python package built around one "
    "bundled, source-aware database: country profiles, names, capitals, cities, "
    "a searchable school atlas of 200,000 places (11 million with packs), "
    "physical geography, climate classes, reviewed land borders, travel basics, "
    "sunrise and day length, distances, quizzes, and optional packs for 3D maps, "
    "airports and World Heritage sites, and World Bank statistics since 1960. "
    "It has no core runtime dependencies, needs no API key, and never uses the "
    "network at runtime. It is built to fit the 512 MB of a Raspberry Pi Zero 2 W."
)


def _first_paragraph(doctree):
    """Return the first prose paragraph of a page as one line of text."""

    from docutils import nodes

    for paragraph in doctree.findall(nodes.paragraph):
        if isinstance(paragraph.parent, (nodes.section, nodes.document)):
            text = " ".join(paragraph.astext().split())
            if text:
                return text
    return ""


def _plain_text(app, docname):
    """Render one resolved page as plain text without raw HTML fragments."""

    from docutils import nodes

    doctree = app.env.get_and_resolve_doctree(docname, app.builder)
    for raw in list(doctree.findall(nodes.raw)):
        raw.parent.remove(raw)
    return doctree.astext().strip()


def _write_llms_files(app, exception):
    """Write the llms.txt and llms-full.txt plain-text documentation indexes."""

    if exception is not None or app.builder.name != "html":
        return

    listed = [name for _, names in LLMS_SECTIONS for name in names]
    unlisted = sorted(set(app.env.found_docs) - set(listed) - {"index"})
    missing = sorted(set(listed) - set(app.env.found_docs))
    if unlisted or missing:
        from sphinx.util import logging

        logging.getLogger(__name__).warning(
            "llms.txt sections are out of date (unlisted: %s, missing: %s)",
            ", ".join(unlisted) or "none",
            ", ".join(missing) or "none",
        )

    lines = [
        f"# PyWorldAtlas {release}",
        "",
        f"> {LLMS_SUMMARY}",
        "",
        "Install with `pip install pyworldatlas`. Every value is traced to a pinned "
        "source snapshot; missing data is `None`, never guessed. Each link below "
        "points to the plain-text source of a documentation page. The complete "
        f"documentation as one plain-text file is at {html_baseurl}llms-full.txt",
        "",
    ]
    full = [f"# PyWorldAtlas {release} documentation", "", LLMS_SUMMARY, ""]
    for section, names in LLMS_SECTIONS:
        lines.append(f"## {section}")
        lines.append("")
        for name in names:
            if name not in app.env.found_docs:
                continue
            title = app.env.titles[name].astext()
            source = urljoin(html_baseurl, f"_sources/{name}.rst.txt")
            summary = _first_paragraph(app.env.get_doctree(name))
            entry = f"- [{title}]({source})"
            lines.append(f"{entry}: {summary}" if summary else entry)
            page = urljoin(html_baseurl, app.builder.get_target_uri(name))
            full += ["", "=" * 72, f"{title}", f"Source: {page}", "=" * 72, ""]
            full.append(_plain_text(app, name))
        lines.append("")

    Path(app.outdir, "llms.txt").write_text("\n".join(lines), encoding="utf-8")
    Path(app.outdir, "llms-full.txt").write_text(
        "\n".join(full) + "\n", encoding="utf-8"
    )


def _shorten(text, limit=DESCRIPTION_LIMIT):
    """Cut text at a word boundary so it fits a search-result description."""

    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(",;:.") + "…"


def _set_page_url(app, pagename, templatename, context, doctree):
    """Set the home page's canonical URL and each guide's own description."""

    if pagename == "index":
        context["pageurl"] = html_baseurl
    elif doctree is not None:
        # A guide is described by its own opening paragraph, not a shared sentence.
        summary = _first_paragraph(doctree)
        if summary:
            context["page_summary"] = _shorten(summary)


def _glossary_hover_titles(app, doctree, docname):
    """Show each glossary definition as the hover title of links to its term."""

    from docutils import nodes

    if "glossary" not in app.env.found_docs:
        return
    definitions = {}
    for term in app.env.get_doctree("glossary").findall(nodes.term):
        item = term.parent
        definition = next(iter(item.findall(nodes.definition)), None)
        if definition is not None:
            text = " ".join(definition.astext().split())
            for term_id in term["ids"]:
                definitions[term_id] = text
    for reference in doctree.findall(nodes.reference):
        anchor = reference.get("refuri", "").rpartition("#")[2] or reference.get("refid", "")
        if anchor.startswith("term-") and anchor in definitions:
            reference["reftitle"] = definitions[anchor]


def setup(app):
    """Register small build-time additions used by the public documentation."""

    app.connect("html-page-context", _set_page_url)
    app.connect("doctree-resolved", _glossary_hover_titles)
    app.connect("build-finished", _write_sitemap)
    app.connect("build-finished", _write_llms_files)
