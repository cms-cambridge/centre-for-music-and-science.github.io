"""Smoke tests for topic and news sibling navigation.

The expected order comes from the built section lists, so these tests keep
working when news or topics are added, removed or reordered.
"""

from __future__ import annotations

import unittest

from tests.hugo_smoke import HugoSiteSmokeTest


class SiblingNavSmokeTests(HugoSiteSmokeTest):
    def _check_section(
        self, section: str, item_selector: str, prev_label: str, next_label: str
    ) -> None:
        links = [
            item["href"]
            for item in self._soup(f"{section}/index.html").select(item_selector)
        ]
        pages = [link for link in links if link.startswith(f"/{section}/")]
        self.assertGreater(len(pages), 2)

        for i, page in enumerate(pages):
            with self.subTest(page=page):
                soup = self._soup(f"{page.strip('/')}/index.html")
                actual = {
                    link.select_one(".sibling-nav-dir").get_text().strip("←→ \n"):
                    link["href"]
                    for link in soup.select(".sibling-nav-link")
                }
                expected = {}
                if i > 0:
                    expected[prev_label] = pages[i - 1]
                if i < len(pages) - 1:
                    expected[next_label] = pages[i + 1]
                self.assertEqual(actual, expected)

    def test_news_links_follow_the_news_list(self):
        self._check_section("news", "a.event-list-item", "Newer", "Older")

    def test_topic_links_follow_the_topics_list(self):
        self._check_section(
            "topics", ".brochure-grid a[href]", "Previous topic", "Next topic"
        )


if __name__ == "__main__":
    unittest.main()
