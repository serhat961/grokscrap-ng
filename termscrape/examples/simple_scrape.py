#!/usr/bin/env python3
"""
Simple scraping examples using TermScrape.

This file demonstrates how to use TermScrape programmatically.
"""

import sys
import os

# Add parent directory to path to import src modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src import scrape_url, crawl_site
from src.scraper import Scraper
from src.parser import HTMLParser
from src.utils import setup_logging


def example_1_simple_scrape():
    """Example 1: Simple URL scraping to markdown."""
    print("=" * 60)
    print("Example 1: Simple Scrape")
    print("=" * 60)

    url = "https://example.com"
    content = scrape_url(url, output_format="markdown")

    print(f"\nScraped {url}:\n")
    print(content[:500])  # Print first 500 chars
    print("\n...")


def example_2_json_output():
    """Example 2: Scraping with JSON output."""
    print("\n" + "=" * 60)
    print("Example 2: JSON Output")
    print("=" * 60)

    url = "https://example.com"
    content = scrape_url(url, output_format="json")

    print(f"\nScraped {url} as JSON:\n")
    print(content[:500])
    print("\n...")


def example_3_custom_scraper():
    """Example 3: Using custom scraper configuration."""
    print("\n" + "=" * 60)
    print("Example 3: Custom Scraper")
    print("=" * 60)

    # Create custom scraper
    scraper = Scraper(
        user_agent="MyCustomBot/1.0",
        timeout=60,
        respect_robots=True,
        use_delay=False,  # Disable delay for example
    )

    url = "https://example.com"
    content = scraper.scrape(url, output_format="text")

    print(f"\nScraped with custom settings:\n")
    print(content[:300])
    print("\n...")


def example_4_crawl_site():
    """Example 4: Crawling a website."""
    print("\n" + "=" * 60)
    print("Example 4: Site Crawling")
    print("=" * 60)

    url = "https://example.com"
    results = crawl_site(
        start_url=url,
        max_depth=1,  # Only crawl 1 level deep
        output_format="markdown",
    )

    print(f"\nCrawled {len(results)} pages from {url}:\n")
    for page_url, data in results.items():
        if "content" in data:
            print(f"- {page_url} ({len(data['content'])} chars)")
        else:
            print(f"- {page_url} (error: {data.get('error', 'unknown')})")


def example_5_html_parser():
    """Example 5: Using HTMLParser directly."""
    print("\n" + "=" * 60)
    print("Example 5: Direct HTML Parsing")
    print("=" * 60)

    # Sample HTML
    html = """
    <html>
        <head><title>Test Page</title></head>
        <body>
            <h1>Welcome to Test Page</h1>
            <p>This is a paragraph with some <strong>bold text</strong>.</p>
            <ul>
                <li>Item 1</li>
                <li>Item 2</li>
            </ul>
            <a href="https://example.com">Link</a>
        </body>
    </html>
    """

    parser = HTMLParser(html, url="https://example.com/test")

    # Get markdown
    markdown = parser.to_markdown()
    print("\nMarkdown output:")
    print(markdown)

    # Get structured JSON
    json_output = parser.to_json(structured=True)
    print("\nStructured JSON:")
    print(json_output[:400])
    print("\n...")


def example_6_with_excludes():
    """Example 6: Crawling with URL exclusions."""
    print("\n" + "=" * 60)
    print("Example 6: Crawling with Exclusions")
    print("=" * 60)

    url = "https://example.com"
    results = crawl_site(
        start_url=url,
        max_depth=1,
        output_format="markdown",
        exclude_patterns=[".pdf", ".zip", "/login", "/admin"],
    )

    print(f"\nCrawled with exclusions: {len(results)} pages")
    for page_url in list(results.keys())[:5]:  # Show first 5
        print(f"- {page_url}")


def example_7_save_to_file():
    """Example 7: Scraping and saving to file."""
    print("\n" + "=" * 60)
    print("Example 7: Save to File")
    print("=" * 60)

    url = "https://example.com"
    content = scrape_url(url, output_format="markdown")

    # Save to file
    output_file = "example_output.md"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"\nSaved content to {output_file}")
    print(f"File size: {len(content)} bytes")


def main():
    """Run all examples."""
    # Enable verbose logging
    setup_logging(verbose=False)

    print("\n" + "=" * 60)
    print("TermScrape Examples")
    print("=" * 60)
    print("\nThese examples demonstrate basic TermScrape usage.")
    print("Some examples use https://example.com for safety.\n")

    try:
        # Run examples
        example_1_simple_scrape()
        example_2_json_output()
        example_3_custom_scraper()
        example_4_crawl_site()
        example_5_html_parser()
        example_6_with_excludes()
        example_7_save_to_file()

        print("\n" + "=" * 60)
        print("All examples completed!")
        print("=" * 60)

    except Exception as e:
        print(f"\nError running examples: {e}")
        print("Make sure you have internet connection and required dependencies.")


if __name__ == "__main__":
    main()
