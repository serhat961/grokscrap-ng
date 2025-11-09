"""TermScrape - Terminal-based web scraper with LLM support."""

__version__ = "1.0.0"
__author__ = "TermScrape Team"

from .scraper import scrape_url, Scraper
from .crawler import crawl_site, Crawler
from .parser import parse_html, HTMLParser
from .utils import setup_logging, check_robots_txt

__all__ = [
    "scrape_url",
    "Scraper",
    "crawl_site",
    "Crawler",
    "parse_html",
    "HTMLParser",
    "setup_logging",
    "check_robots_txt",
]
