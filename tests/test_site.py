import json
from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1] / "docs"


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.links = []
        self.images = []
        self.metadata = []
        self.json_blocks = []
        self.in_json = False
        self.elements = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        if tag in ("a", "link") and "href" in attrs:
            self.links.append(attrs["href"])
        if tag == "img":
            self.images.append(attrs)
        if tag == "script" and "src" in attrs:
            self.links.append(attrs["src"])
        if tag == "meta":
            self.metadata.append(attrs)
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.in_json = True
            self.json_blocks.append("")

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_json = False

    def handle_data(self, data):
        if self.in_json:
            self.json_blocks[-1] += data


class SiteTests(unittest.TestCase):
    def test_local_links_and_images(self):
        for file in ROOT.rglob("*.html"):
            page = Page(file.read_text(encoding="utf-8"))
            for link in page.links + [image["src"] for image in page.images]:
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                target = (file.parent / unquote(url.path)).resolve()
                self.assertTrue(target.is_relative_to(ROOT.resolve()), str(target))
                self.assertTrue(target.exists(), f"{file}: {link}")
            for image in page.images:
                self.assertIn("alt", image, str(file))
            for block in page.json_blocks:
                json.loads(block)

    def test_localized_hero_and_share_images(self):
        for language in ("en", "ja"):
            page = Page((ROOT / language / "index.html").read_text(encoding="utf-8"))
            self.assertTrue(any(f"hero-phone-{language}.webp" in image["src"] for image in page.images))
            for key in ("og:image", "twitter:image"):
                meta = next(item for item in page.metadata if item.get("property", item.get("name")) == key)
                self.assertTrue(meta["content"].endswith(f"og-image-{language}.png"))

    def test_sitemap_has_seven_real_page_urls(self):
        tree = ET.parse(ROOT / "sitemap.xml")
        locations = [node.text for node in tree.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        self.assertEqual(len(locations), 7)
        self.assertEqual(len(set(locations)), 7)

    def test_custom_domain_matches_page_and_search_metadata(self):
        self.assertEqual((ROOT / "CNAME").read_text(encoding="utf-8").strip(), "kingboard.site")
        for file in ROOT.rglob("*.html"):
            page = Page(file.read_text(encoding="utf-8"))
            canonical = [attrs["href"] for tag, attrs in page.elements if tag == "link" and attrs.get("rel") == "canonical"]
            self.assertEqual(len(canonical), 1)
            self.assertEqual(urlsplit(canonical[0]).hostname, "kingboard.site")
            for meta in page.metadata:
                if meta.get("property", meta.get("name")) in ("og:url", "og:image", "twitter:image"):
                    self.assertEqual(urlsplit(meta["content"]).hostname, "kingboard.site")
        tree = ET.parse(ROOT / "sitemap.xml")
        self.assertTrue(all(urlsplit(node.text).hostname == "kingboard.site" for node in tree.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")))

    def test_small_screen_controls_do_not_force_grid_width(self):
        css = (ROOT / "assets/site.css").read_text(encoding="utf-8")
        self.assertIn(".ex-list{display:grid;grid-template-columns:minmax(0,1fr)", css)
        self.assertIn(".chips{display:flex;gap:8px;flex-wrap:wrap}", css)
        self.assertIn(".tb span{min-width:0;flex:1 0 auto;padding-inline:2px;gap:4px}", css)

    def test_all_pages_share_design_and_navigation(self):
        for file in ROOT.rglob("*.html"):
            page = Page(file.read_text(encoding="utf-8"))
            self.assertTrue(any(link.endswith("assets/site.css") for link in page.links), str(file))
            classes = {value for _, attrs in page.elements for value in attrs.get("class", "").split()}
            self.assertTrue({"nav", "navr", "lsw", "foot", "foot-links"}.issubset(classes), str(file))

    def test_privacy_has_three_languages_and_localized_navigation(self):
        page = Page((ROOT / "privacy.html").read_text(encoding="utf-8"))
        articles = [attrs for tag, attrs in page.elements if tag == "article"]
        self.assertEqual([attrs.get("data-l") for attrs in articles], ["ko", "en", "ja"])
        buttons = [attrs for tag, attrs in page.elements if tag == "button" and "data-set" in attrs]
        self.assertEqual([attrs["data-set"] for attrs in buttons], ["ko", "en", "ja"])
        self.assertEqual(sum(tag == "h2" for tag, _ in page.elements), 30)
        self.assertIn("./assets/privacy.js", page.links)


if __name__ == "__main__":
    unittest.main()
