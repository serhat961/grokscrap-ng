"""Tests for scraper module."""

import pytest
from unittest.mock import Mock, patch

from src.scraper import Scraper, ScraperError, scrape_url


class TestScraper:
    """Test cases for Scraper class."""

    def test_scraper_initialization(self):
        """Test scraper initializes with correct defaults."""
        scraper = Scraper()
        assert scraper.user_agent == "TermScrape/1.0"
        assert scraper.timeout == 30
        assert scraper.respect_robots is True

    def test_invalid_url(self):
        """Test that invalid URLs raise error."""
        scraper = Scraper()
        with pytest.raises(ScraperError, match="Invalid URL"):
            scraper.scrape("not-a-valid-url")

    @patch("src.scraper.check_robots_txt")
    @patch("src.scraper.requests.Session.get")
    def test_scrape_static_page(self, mock_get, mock_robots):
        """Test scraping a static page."""
        # Mock robots.txt check
        mock_robots.return_value = True

        # Mock HTTP response
        mock_response = Mock()
        mock_response.text = """
        <html>
            <head><title>Test Page</title></head>
            <body><h1>Hello World</h1></body>
        </html>
        """
        mock_response.headers = {"Content-Type": "text/html"}
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        scraper = Scraper(use_delay=False)
        result = scraper.scrape("https://example.com", output_format="text")

        assert "Hello World" in result
        mock_robots.assert_called_once()

    @patch("src.scraper.check_robots_txt")
    def test_robots_txt_disallowed(self, mock_robots):
        """Test that robots.txt disallowed URLs are blocked."""
        mock_robots.return_value = False

        scraper = Scraper()
        with pytest.raises(ScraperError, match="disallowed by robots.txt"):
            scraper.scrape("https://example.com")

    @patch("src.scraper.check_robots_txt")
    @patch("src.scraper.requests.Session.get")
    def test_scrape_markdown_format(self, mock_get, mock_robots):
        """Test markdown output format."""
        mock_robots.return_value = True

        mock_response = Mock()
        mock_response.text = """
        <html>
            <body>
                <h1>Heading</h1>
                <p>Paragraph text</p>
            </body>
        </html>
        """
        mock_response.headers = {"Content-Type": "text/html"}
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        scraper = Scraper(use_delay=False)
        result = scraper.scrape(
            "https://example.com", output_format="markdown"
        )

        assert "# Heading" in result or "Heading" in result
        assert "Paragraph text" in result

    @patch("src.scraper.check_robots_txt")
    @patch("src.scraper.requests.Session.get")
    def test_request_timeout(self, mock_get, mock_robots):
        """Test handling of request timeouts."""
        mock_robots.return_value = True
        mock_get.side_effect = Exception("Timeout")

        scraper = Scraper(use_delay=False)
        with pytest.raises(ScraperError):
            scraper.scrape("https://example.com")


def test_scrape_url_convenience_function():
    """Test the scrape_url convenience function."""
    with patch("src.scraper.Scraper.scrape") as mock_scrape:
        mock_scrape.return_value = "Test content"

        result = scrape_url("https://example.com")

        assert result == "Test content"
        mock_scrape.assert_called_once()
