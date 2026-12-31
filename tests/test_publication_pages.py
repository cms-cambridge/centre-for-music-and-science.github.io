"""Smoke tests for publication pages."""

from __future__ import annotations

import unittest

from tests.hugo_smoke import REPO_ROOT, HugoSiteSmokeTest


class PublicationPageSmokeTests(HugoSiteSmokeTest):
    def test_publication_detail_shows_volume_issue_pages(self):
        html = self._read("publications/cheston-jazz-piano/index.html")
        self.assertIn("Nature Machine Intelligence", html)
        self.assertIn("8(8)", html)
        self.assertIn("1261–1274", html)
        self.assertIn("(2026)", html)

    def test_publication_detail_shows_related_project_and_app(self):
        html = self._read("publications/cheston-jazz-piano/index.html")
        self.assertIn("Related projects", html)
        self.assertIn("href=/projects/jazz/", html)
        self.assertIn("Related apps", html)
        self.assertIn("href=/explore/jazz-piano-styles/", html)

    def test_media_coverage_appears_only_where_it_is_set(self):
        with_coverage = 0
        for path in sorted((REPO_ROOT / "content/publications").glob("*.md")):
            if path.name.startswith("_"):
                continue
            with self.subTest(publication=path.stem):
                items = self._front_matter(path).get("media_coverage") or []
                soup = self._soup(f"publications/{path.stem}/index.html")
                headings = [h.get_text(strip=True) for h in soup.select("h2")]
                self.assertEqual("Media coverage" in headings, bool(items))
                links = {link["href"] for link in soup.select("a[href]")}
                self.assertLessEqual({item["url"] for item in items}, links)
                with_coverage += bool(items)
        self.assertGreater(with_coverage, 0)


if __name__ == "__main__":
    unittest.main()
