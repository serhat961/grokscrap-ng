"""Utility functions for TermScrape."""

import logging
import random
import time
from typing import Optional
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser


def setup_logging(verbose: bool = False) -> logging.Logger:
    """
    Set up logging configuration.

    Args:
        verbose: Enable verbose logging (DEBUG level) if True

    Returns:
        Configured logger instance
    """
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler()],
    )
    return logging.getLogger("termscrape")


def random_delay(min_seconds: float = 1.0, max_seconds: float = 5.0) -> None:
    """
    Sleep for a random duration to avoid rate limiting.

    Args:
        min_seconds: Minimum delay in seconds
        max_seconds: Maximum delay in seconds
    """
    delay = random.uniform(min_seconds, max_seconds)
    time.sleep(delay)


def check_robots_txt(url: str, user_agent: str = "TermScrape/1.0") -> bool:
    """
    Check if URL is allowed to be scraped according to robots.txt.

    Args:
        url: Target URL to check
        user_agent: User agent string to use for checking

    Returns:
        True if scraping is allowed, False otherwise
    """
    try:
        parsed_url = urlparse(url)
        robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"

        rp = RobotFileParser()
        rp.set_url(robots_url)
        rp.read()

        return rp.can_fetch(user_agent, url)
    except Exception as e:
        # If robots.txt cannot be fetched, allow by default
        logging.getLogger("termscrape").warning(
            f"Could not fetch robots.txt for {url}: {e}"
        )
        return True


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing/replacing invalid characters.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename safe for filesystem
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, "_")
    return filename


def normalize_url(url: str, base_url: Optional[str] = None) -> str:
    """
    Normalize a URL by handling relative paths and fragments.

    Args:
        url: URL to normalize
        base_url: Base URL for resolving relative paths

    Returns:
        Normalized absolute URL
    """
    from urllib.parse import urljoin, urldefrag

    # Remove fragment
    url, _ = urldefrag(url)

    # Resolve relative URLs
    if base_url:
        url = urljoin(base_url, url)

    return url


def is_valid_url(url: str) -> bool:
    """
    Validate if string is a properly formed URL.

    Args:
        url: URL string to validate

    Returns:
        True if URL is valid, False otherwise
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False
