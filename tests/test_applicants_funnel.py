"""Smoke tests for the applicants / topics page funnel."""

from __future__ import annotations

import unittest

from tests.hugo_smoke import REPO_ROOT, HugoSiteSmokeTest


class ApplicantsFunnelSmokeTests(HugoSiteSmokeTest):
    def _pathway_pages(self) -> list[str]:
        pages = sorted(
            path.relative_to(self.public).as_posix()
            for path in (self.public / "applicants").glob("*/index.html")
        )
        self.assertIn("applicants/phd/index.html", pages)
        return pages

    def test_applicants_hub_links_to_every_pathway_page(self):
        soup = self._soup("applicants/index.html")
        links = {link["href"] for link in soup.select("a[href]")}
        for page in self._pathway_pages():
            with self.subTest(page=page):
                self.assertIn(f"/{page.removesuffix('index.html')}", links)

    def test_pathway_pages_link_back_to_the_hub(self):
        for page in self._pathway_pages():
            with self.subTest(page=page):
                back_link = self._soup(page).select_one("a.back-link")
                self.assertIsNotNone(back_link)
                self.assertEqual(back_link["href"], "/applicants/")

    def test_every_pathway_tab_opens_its_own_panel(self):
        """Tabs and panels match; a page with one section has no tab bar."""
        tab_counts = set()
        for page in self._pathway_pages():
            with self.subTest(page=page):
                soup = self._soup(page)
                tabs = [
                    tab["aria-controls"]
                    for tab in soup.select(".applicants-pathway-tabs [data-tab]")
                ]
                panels = [
                    panel["id"]
                    for panel in soup.select(".applicants-pathway-tabs .tab-panel")
                ]
                self.assertTrue(panels)
                self.assertEqual(tabs, panels if len(panels) > 1 else [])
                tab_counts.add(len(tabs))
        self.assertGreater(max(tab_counts), 1)

    def test_topics_list_shows_every_open_topic(self):
        soup = self._soup("topics/index.html")
        listed = {link["href"] for link in soup.select(".brochure-grid a[href]")}
        expected = {
            f"/topics/{path.stem}/"
            for path in (REPO_ROOT / "content/topics").glob("*.md")
            if not path.name.startswith("_")
            and self._front_matter(path).get("open", True)
        }
        self.assertTrue(expected)
        self.assertEqual(listed, expected)

    def test_topic_detail_shows_related_projects_and_publications(self):
        html = self._read(
            "topics/individual-and-cross-cultural-differences/index.html"
        )
        self.assertIn("Related projects", html)
        self.assertIn("/projects/emotions/", html)
        self.assertIn("Related publications", html)
        # Direct project-tagged publication.
        self.assertIn("lee-globalmood", html)
        # Descendant project (music-mood-regulation under emotions) publication.
        self.assertIn("tan-mood-regulation", html)

    def test_topic_detail_shows_supervisor_and_cosupervisors(self):
        topic = "individual-and-cross-cultural-differences"
        front_matter = self._front_matter(
            REPO_ROOT / f"content/topics/{topic}.md"
        )
        html = self._read(f"topics/{topic}/index.html")
        self.assertIn("Primary contact:", html)
        self.assertIn(f"/people/{front_matter['supervisor']}/", html)
        self.assertIn("Potential collaborators", html)
        self.assertTrue(front_matter["cosupervisors"])
        for person in front_matter["cosupervisors"]:
            self.assertIn(f"/people/{person}/", html)

    def test_collaborators_have_pages_but_are_not_listed_as_people(self):
        self.assertNotIn(
            "/people/nori-jacoby/", self._read("people/index.html")
        )
        self._read("people/nori-jacoby/index.html")


if __name__ == "__main__":
    unittest.main()
