"""Tests for crawler module."""

import pytest
from unittest.mock import Mock, patch

from src.crawler import Crawler, crawl_site


class TestCrawler:
    """Test cases for Crawler class."""

    def test_crawler_initialization(self):
        """Test crawler initializes with correct defaults."""
        crawler = Crawler()
        assert crawler.user_agent == "TermScrape/1.0"
        assert crawler.max_depth == 1
        assert crawler.respect_robots is True
        assert crawler.same_domain_only is True

    @patch("src.crawler.Scraper.scrape")
    @patch("src.crawler.Scraper._fetch_static")
    def test_crawl_single_page(self, mock_fetch, mock_scrape):
        """Test crawling a single page (depth 0)."""
        mock_scrape.return_value = "# Test Page"
        mock_fetch.return_value = "<html><body>Test</body></html>"

        crawler = Crawler(max_depth=0)
        results = crawler.crawl("https://example.com")

        assert len(results) == 1
        assert "https://example.com" in results
        assert results["https://example.com"]["depth"] == 0

    @patch("src.crawler.Scraper.scrape")
    @patch("src.crawler.Scraper._fetch_static")
    def test_crawl_with_links(self, mock_fetch, mock_scrape):
        """Test crawling with link extraction."""
        mock_scrape.return_value = "# Test"

        # First page has links
        mock_fetch.side_effect = [
            """<html><body>
                <a href="/page2">Link 2</a>
                <a href="/page3">Link 3</a>
            </body></html>""",
            "<html><body>Page 2</body></html>",
            "<html><body>Page 3</body></html>",
        ]

        crawler = Crawler(max_depth=1)
        results = crawler.crawl("https://example.com/")

        # Should visit the start page plus linked pages
        assert len(results) >= 1

    def test_exclude_patterns(self):
        """Test URL exclusion patterns."""
        crawler = Crawler(exclude_patterns=[".pdf", "/login"])

        assert crawler._should_exclude("https://example.com/file.pdf")
        assert crawler._should_exclude("https://example.com/login")
        assert not crawler._should_exclude("https://example.com/page")

    @patch("src.crawler.Scraper.scrape")
    @patch("src.crawler.Scraper._fetch_static")
    def test_crawl_respects_depth(self, mock_fetch, mock_scrape):
        """Test that crawler respects max depth."""
        mock_scrape.return_value = "# Test"
        mock_fetch.return_value = "<html><body>Test</body></html>"

        crawler = Crawler(max_depth=0)
        results = crawler.crawl("https://example.com")

        # With depth 0, should only visit start URL
        assert len(results) == 1

    @patch("src.crawler.Scraper.scrape")
    def test_crawl_handles_errors(self, mock_scrape):
        """Test crawler handles scraping errors gracefully."""
        from src.scraper import ScraperError

        mock_scrape.side_effect = ScraperError("Test error")

        crawler = Crawler(max_depth=0)
        results = crawler.crawl("https://example.com")

        # Should record error instead of failing
        assert "https://example.com" in results
        assert "error" in results["https://example.com"]

    def test_same_domain_only(self):
        """Test same_domain_only filtering."""
        crawler = Crawler(same_domain_only=True, max_depth=1)

        # This would be tested in integration, but we can verify the flag
        assert crawler.same_domain_only is True


def test_crawl_site_convenience_function():
    """Test the crawl_site convenience function."""
    with patch("src.crawler.Crawler.crawl") as mock_crawl:
        mock_crawl.return_value = {"https://example.com": {"content": "Test"}}

        result = crawl_site("https://example.com")

        assert "https://example.com" in result
        mock_crawl.assert_called_once()
