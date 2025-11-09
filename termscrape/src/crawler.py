"""Recursive web crawling functionality."""

import logging
from collections import deque
from typing import Dict, List, Optional, Set
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from .scraper import Scraper, ScraperError
from .utils import normalize_url


logger = logging.getLogger("termscrape")


class Crawler:
    """Crawl a website recursively with depth control."""

    def __init__(
        self,
        user_agent: str = "TermScrape/1.0",
        max_depth: int = 1,
        respect_robots: bool = True,
        same_domain_only: bool = True,
        exclude_patterns: Optional[List[str]] = None,
    ):
        """
        Initialize crawler.

        Args:
            user_agent: User agent string
            max_depth: Maximum crawl depth (0 = only start URL)
            respect_robots: Check robots.txt
            same_domain_only: Only crawl URLs from same domain
            exclude_patterns: URL patterns to exclude (e.g., ['.pdf', '/login'])
        """
        self.user_agent = user_agent
        self.max_depth = max_depth
        self.respect_robots = respect_robots
        self.same_domain_only = same_domain_only
        self.exclude_patterns = exclude_patterns or []

        self.scraper = Scraper(
            user_agent=user_agent,
            respect_robots=respect_robots,
        )

        self.visited: Set[str] = set()
        self.results: Dict[str, Dict] = {}

    def crawl(
        self,
        start_url: str,
        output_format: str = "markdown",
        use_js: bool = False,
    ) -> Dict[str, Dict]:
        """
        Crawl a website starting from a URL.

        Args:
            start_url: Starting URL
            output_format: Output format for each page
            use_js: Use JavaScript rendering

        Returns:
            Dictionary mapping URLs to their scraped content and metadata
        """
        logger.info(
            f"Starting crawl from {start_url} (max depth: {self.max_depth})"
        )

        # Queue: (url, depth)
        queue: deque = deque([(start_url, 0)])
        base_domain = urlparse(start_url).netloc

        while queue:
            current_url, depth = queue.popleft()

            # Skip if already visited
            if current_url in self.visited:
                continue

            # Skip if depth exceeded
            if depth > self.max_depth:
                continue

            # Skip if matches exclude patterns
            if self._should_exclude(current_url):
                logger.debug(f"Excluding {current_url} (matches exclude pattern)")
                continue

            # Skip if different domain and same_domain_only is True
            if self.same_domain_only:
                if urlparse(current_url).netloc != base_domain:
                    logger.debug(
                        f"Skipping {current_url} (different domain)"
                    )
                    continue

            # Mark as visited
            self.visited.add(current_url)

            # Scrape the page
            try:
                logger.info(f"Crawling {current_url} (depth: {depth})")
                content = self.scraper.scrape(
                    current_url, output_format, use_js
                )

                self.results[current_url] = {
                    "content": content,
                    "depth": depth,
                    "format": output_format,
                }

                # Extract links if not at max depth
                if depth < self.max_depth:
                    links = self._extract_links(current_url, content, use_js)
                    for link in links:
                        normalized_link = normalize_url(link, current_url)
                        if normalized_link not in self.visited:
                            queue.append((normalized_link, depth + 1))

            except ScraperError as e:
                logger.warning(f"Failed to crawl {current_url}: {e}")
                self.results[current_url] = {
                    "error": str(e),
                    "depth": depth,
                }

        logger.info(
            f"Crawl complete. Visited {len(self.visited)} pages, "
            f"successfully scraped {len([r for r in self.results.values() if 'content' in r])} pages"
        )

        return self.results

    def _extract_links(
        self, base_url: str, content: str, use_js: bool
    ) -> List[str]:
        """
        Extract links from scraped content.

        Args:
            base_url: Base URL for resolving relative links
            content: Scraped content (markdown or JSON format)
            use_js: Whether JS was used (affects parsing)

        Returns:
            List of absolute URLs
        """
        links: List[str] = []

        # Re-fetch HTML to extract links (content might be markdown/json)
        try:
            if use_js:
                from .browser import fetch_with_js_sync

                html = fetch_with_js_sync(base_url, self.user_agent)
            else:
                html = self.scraper._fetch_static(base_url)

            soup = BeautifulSoup(html, "html.parser")

            for link_tag in soup.find_all("a", href=True):
                href = link_tag.get("href")
                if href:
                    # Convert relative to absolute
                    absolute_url = urljoin(base_url, href)
                    links.append(absolute_url)

        except Exception as e:
            logger.warning(f"Failed to extract links from {base_url}: {e}")

        return links

    def _should_exclude(self, url: str) -> bool:
        """
        Check if URL matches any exclude pattern.

        Args:
            url: URL to check

        Returns:
            True if URL should be excluded
        """
        for pattern in self.exclude_patterns:
            if pattern in url:
                return True
        return False


def crawl_site(
    start_url: str,
    max_depth: int = 1,
    output_format: str = "markdown",
    use_js: bool = False,
    user_agent: str = "TermScrape/1.0",
    exclude_patterns: Optional[List[str]] = None,
) -> Dict[str, Dict]:
    """
    Convenience function to crawl a website.

    Args:
        start_url: Starting URL
        max_depth: Maximum crawl depth
        output_format: Output format
        use_js: Use JavaScript rendering
        user_agent: Custom user agent
        exclude_patterns: URL patterns to exclude

    Returns:
        Dictionary of crawled results
    """
    crawler = Crawler(
        user_agent=user_agent,
        max_depth=max_depth,
        exclude_patterns=exclude_patterns,
    )
    return crawler.crawl(start_url, output_format, use_js)
