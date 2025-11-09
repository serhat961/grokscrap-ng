"""Headless browser automation using Playwright for JS-heavy sites."""

import asyncio
import logging
from typing import Optional

from playwright.async_api import async_playwright, Browser, Page, TimeoutError


logger = logging.getLogger("termscrape")


class HeadlessBrowser:
    """Async headless browser for rendering JavaScript content."""

    def __init__(self, user_agent: Optional[str] = None):
        """
        Initialize headless browser.

        Args:
            user_agent: Custom user agent string
        """
        self.user_agent = user_agent or "TermScrape/1.0"
        self.browser: Optional[Browser] = None
        self.playwright = None

    async def __aenter__(self):
        """Context manager entry."""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        await self.close()

    async def start(self) -> None:
        """Start the browser instance."""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=True)
        logger.debug("Headless browser started")

    async def close(self) -> None:
        """Close the browser instance."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.debug("Headless browser closed")

    async def fetch_page(
        self, url: str, wait_until: str = "networkidle", timeout: int = 30000
    ) -> str:
        """
        Fetch a page with JavaScript rendering.

        Args:
            url: URL to fetch
            wait_until: When to consider page loaded ('load', 'domcontentloaded',
                       'networkidle')
            timeout: Maximum time to wait in milliseconds

        Returns:
            Rendered HTML content

        Raises:
            TimeoutError: If page load times out
            Exception: For other browser errors
        """
        if not self.browser:
            await self.start()

        page: Optional[Page] = None
        try:
            page = await self.browser.new_page(user_agent=self.user_agent)

            logger.info(f"Fetching {url} with JavaScript rendering...")
            await page.goto(url, wait_until=wait_until, timeout=timeout)

            # Wait for page to be fully rendered
            await page.wait_for_load_state("networkidle")

            # Get the fully rendered HTML
            html_content = await page.content()

            logger.debug(f"Successfully fetched {url} ({len(html_content)} bytes)")
            return html_content

        except TimeoutError:
            logger.error(f"Timeout loading {url}")
            raise TimeoutError(f"Page load timeout for {url}")

        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            raise

        finally:
            if page:
                await page.close()

    async def fetch_with_wait(
        self, url: str, selector: Optional[str] = None, timeout: int = 30000
    ) -> str:
        """
        Fetch a page and wait for a specific element.

        Args:
            url: URL to fetch
            selector: CSS selector to wait for
            timeout: Maximum time to wait in milliseconds

        Returns:
            Rendered HTML content
        """
        if not self.browser:
            await self.start()

        page: Optional[Page] = None
        try:
            page = await self.browser.new_page(user_agent=self.user_agent)

            await page.goto(url, wait_until="domcontentloaded", timeout=timeout)

            # Wait for specific selector if provided
            if selector:
                await page.wait_for_selector(selector, timeout=timeout)

            html_content = await page.content()
            return html_content

        finally:
            if page:
                await page.close()


async def fetch_with_js(
    url: str, user_agent: Optional[str] = None, timeout: int = 30000
) -> str:
    """
    Convenience function to fetch a single page with JS rendering.

    Args:
        url: URL to fetch
        user_agent: Custom user agent
        timeout: Timeout in milliseconds

    Returns:
        Rendered HTML content
    """
    async with HeadlessBrowser(user_agent=user_agent) as browser:
        return await browser.fetch_page(url, timeout=timeout)


def fetch_with_js_sync(
    url: str, user_agent: Optional[str] = None, timeout: int = 30000
) -> str:
    """
    Synchronous wrapper for fetching with JS.

    Args:
        url: URL to fetch
        user_agent: Custom user agent
        timeout: Timeout in milliseconds

    Returns:
        Rendered HTML content
    """
    return asyncio.run(fetch_with_js(url, user_agent, timeout))
