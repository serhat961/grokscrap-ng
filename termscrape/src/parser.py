"""HTML parsing and output formatting for TermScrape."""

import json
import logging
from typing import Any, Dict, List, Optional

from bs4 import BeautifulSoup
from markdownify import markdownify as md


logger = logging.getLogger("termscrape")


class HTMLParser:
    """Parse HTML content and convert to various formats."""

    def __init__(self, html_content: str, url: Optional[str] = None):
        """
        Initialize parser with HTML content.

        Args:
            html_content: Raw HTML string
            url: Source URL (optional, for metadata)
        """
        self.html_content = html_content
        self.url = url
        self.soup = BeautifulSoup(html_content, "html.parser")

    def to_markdown(self, strip_tags: Optional[List[str]] = None) -> str:
        """
        Convert HTML to markdown format.

        Args:
            strip_tags: List of HTML tags to remove before conversion

        Returns:
            Markdown formatted string
        """
        soup_copy = BeautifulSoup(str(self.soup), "html.parser")

        # Remove unwanted tags (scripts, styles, etc.)
        default_strip = ["script", "style", "nav", "footer", "header"]
        tags_to_strip = strip_tags or default_strip

        for tag in tags_to_strip:
            for element in soup_copy.find_all(tag):
                element.decompose()

        # Convert to markdown
        markdown_content = md(
            str(soup_copy),
            heading_style="ATX",
            bullets="-",
            strip=["img"],
        )

        return markdown_content.strip()

    def to_json(self, structured: bool = True) -> str:
        """
        Convert HTML to JSON format.

        Args:
            structured: If True, extract structured data; else raw HTML dict

        Returns:
            JSON formatted string
        """
        if structured:
            data = self._extract_structured_data()
        else:
            data = {"url": self.url, "html": self.html_content}

        return json.dumps(data, indent=2, ensure_ascii=False)

    def _extract_structured_data(self) -> Dict[str, Any]:
        """
        Extract structured data from HTML.

        Returns:
            Dictionary containing title, headings, paragraphs, links, etc.
        """
        data: Dict[str, Any] = {
            "url": self.url,
            "title": self._get_title(),
            "meta": self._get_meta_tags(),
            "headings": self._get_headings(),
            "paragraphs": self._get_paragraphs(),
            "links": self._get_links(),
            "images": self._get_images(),
        }

        return data

    def _get_title(self) -> Optional[str]:
        """Extract page title."""
        title_tag = self.soup.find("title")
        return title_tag.get_text(strip=True) if title_tag else None

    def _get_meta_tags(self) -> Dict[str, str]:
        """Extract meta tags."""
        meta_tags = {}
        for meta in self.soup.find_all("meta"):
            name = meta.get("name") or meta.get("property")
            content = meta.get("content")
            if name and content:
                meta_tags[name] = content
        return meta_tags

    def _get_headings(self) -> List[Dict[str, Any]]:
        """Extract all headings (h1-h6)."""
        headings = []
        for level in range(1, 7):
            for heading in self.soup.find_all(f"h{level}"):
                headings.append(
                    {"level": level, "text": heading.get_text(strip=True)}
                )
        return headings

    def _get_paragraphs(self) -> List[str]:
        """Extract all paragraph text."""
        paragraphs = []
        for p in self.soup.find_all("p"):
            text = p.get_text(strip=True)
            if text:
                paragraphs.append(text)
        return paragraphs

    def _get_links(self) -> List[Dict[str, Optional[str]]]:
        """Extract all links."""
        links = []
        for link in self.soup.find_all("a", href=True):
            links.append(
                {
                    "text": link.get_text(strip=True),
                    "href": link.get("href"),
                    "title": link.get("title"),
                }
            )
        return links

    def _get_images(self) -> List[Dict[str, Optional[str]]]:
        """Extract all images."""
        images = []
        for img in self.soup.find_all("img"):
            images.append(
                {
                    "src": img.get("src"),
                    "alt": img.get("alt"),
                    "title": img.get("title"),
                }
            )
        return images

    def get_text(self) -> str:
        """
        Extract plain text from HTML.

        Returns:
            Plain text content
        """
        # Remove scripts and styles
        for element in self.soup(["script", "style"]):
            element.decompose()

        return self.soup.get_text(separator="\n", strip=True)


def parse_html(
    html_content: str,
    url: Optional[str] = None,
    output_format: str = "markdown",
) -> str:
    """
    Parse HTML and convert to specified format.

    Args:
        html_content: Raw HTML string
        url: Source URL
        output_format: Output format ('markdown', 'json', or 'text')

    Returns:
        Formatted content as string
    """
    parser = HTMLParser(html_content, url)

    if output_format == "markdown":
        return parser.to_markdown()
    elif output_format == "json":
        return parser.to_json(structured=True)
    elif output_format == "text":
        return parser.get_text()
    else:
        logger.warning(f"Unknown format '{output_format}', using markdown")
        return parser.to_markdown()
