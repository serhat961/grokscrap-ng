"""Single URL scraping functionality."""

import logging
from typing import Optional

import requests
from requests.exceptions import RequestException, Timeout

from .browser import fetch_with_js_sync
from .parser import parse_html
from .utils import check_robots_txt, is_valid_url, random_delay


logger = logging.getLogger("termscrape")


class ScraperError(Exception):
    """Base exception for scraper errors."""

    pass


class Scraper:
    """Scrape content from a single URL."""

    def __init__(
        self,
        user_agent: str = "TermScrape/1.0",
        timeout: int = 30,
        respect_robots: bool = True,
        use_delay: bool = True,
    ):
        """
        Initialize scraper.

        Args:
            user_agent: User agent string for requests
            timeout: Request timeout in seconds
            respect_robots: Check robots.txt before scraping
            use_delay: Add random delay between requests
        """
        self.user_agent = user_agent
        self.timeout = timeout
        self.respect_robots = respect_robots
        self.use_delay = use_delay
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.user_agent})

    def scrape(
        self,
        url: str,
        output_format: str = "markdown",
        use_js: bool = False,
    ) -> str:
        """
        Scrape a single URL.

        Args:
            url: URL to scrape
            output_format: Output format ('markdown', 'json', 'text')
            use_js: Use headless browser for JavaScript rendering

        Returns:
            Scraped content in specified format

        Raises:
            ScraperError: If scraping fails
        """
        # Validate URL
        if not is_valid_url(url):
            raise ScraperError(f"Invalid URL: {url}")

        # Check robots.txt
        if self.respect_robots:
            if not check_robots_txt(url, self.user_agent):
                raise ScraperError(
                    f"Scraping {url} is disallowed by robots.txt"
                )

        # Add delay if enabled
        if self.use_delay:
            random_delay()

        # Fetch content
        try:
            if use_js:
                logger.info(f"Fetching {url} with JavaScript rendering...")
                html_content = fetch_with_js_sync(
                    url, self.user_agent, self.timeout * 1000
                )
            else:
                logger.info(f"Fetching {url} with static request...")
                html_content = self._fetch_static(url)

            # Parse and format
            result = parse_html(html_content, url, output_format)
            logger.info(f"Successfully scraped {url}")

            return result

        except Exception as e:
            logger.error(f"Failed to scrape {url}: {e}")
            raise ScraperError(f"Failed to scrape {url}: {e}")

    def _fetch_static(self, url: str) -> str:
        """
        Fetch page content using static HTTP request.

        Args:
            url: URL to fetch

        Returns:
            HTML content

        Raises:
            ScraperError: If request fails
        """
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()

            # Check content type
            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type:
                logger.warning(
                    f"URL {url} returned non-HTML content: {content_type}"
                )

            return response.text

        except Timeout:
            raise ScraperError(f"Request timeout for {url}")
        except RequestException as e:
            raise ScraperError(f"Request failed for {url}: {e}")


def scrape_url(
    url: str,
    output_format: str = "markdown",
    use_js: bool = False,
    user_agent: str = "TermScrape/1.0",
    respect_robots: bool = True,
) -> str:
    """
    Convenience function to scrape a single URL.

    Args:
        url: URL to scrape
        output_format: Output format ('markdown', 'json', 'text')
        use_js: Use JavaScript rendering
        user_agent: Custom user agent
        respect_robots: Check robots.txt

    Returns:
        Scraped content in specified format
    """
    scraper = Scraper(
        user_agent=user_agent,
        respect_robots=respect_robots,
    )
    return scraper.scrape(url, output_format, use_js)
