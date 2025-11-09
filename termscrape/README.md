# TermScrape

**TermScrape** is a comprehensive, terminal-based web scraping tool inspired by Firecrawl. It runs entirely locally, handles JavaScript-heavy sites, supports recursive crawling, and integrates with local LLMs for intelligent data extraction.

## Features

- **Single URL Scraping**: Fetch and parse any webpage
- **Recursive Crawling**: Crawl entire websites with depth control
- **Multiple Output Formats**: Markdown, JSON, or plain text
- **JavaScript Support**: Headless browser rendering via Playwright
- **LLM Integration**: Extract structured data using local Ollama models
- **Ethical Scraping**: Respects robots.txt and includes rate limiting
- **CLI Interface**: Easy-to-use command-line interface with Click
- **Modular Design**: Clean, extensible Python codebase

## Installation

### Prerequisites

- Python 3.10 or higher
- pip package manager

### Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/termscrape
cd termscrape

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers (for JavaScript support)
playwright install
```

### Optional: LLM Support

For LLM-based extraction, install Ollama:

```bash
# Install Ollama from https://ollama.ai

# Pull a model
ollama pull llama3

# Install Python package
pip install ollama
```

## Usage

### Scrape a Single URL

```bash
# Basic markdown scrape
python -m src.main scrape --url https://example.com

# With JavaScript rendering
python -m src.main scrape --url https://example.com --js

# Output to JSON
python -m src.main scrape --url https://example.com --format json --output page.json

# Extract data with LLM
python -m src.main scrape --url https://news.example.com \
  --llm-prompt "Extract article title, author, and date"
```

### Crawl a Website

```bash
# Crawl with depth 3
python -m src.main crawl --url https://example.com --depth 3

# Save to directory
python -m src.main crawl --url https://example.com --output ./scraped/

# Exclude patterns
python -m src.main crawl --url https://example.com \
  --exclude .pdf --exclude /login

# Crawl with LLM extraction
python -m src.main crawl --url https://products.example.com \
  --depth 2 \
  --llm-prompt "Extract product names and prices" \
  --output products.json
```

### Command Reference

#### `scrape` Command

| Option | Description | Default |
|--------|-------------|---------|
| `--url` | URL to scrape (required) | - |
| `--format` | Output format: `markdown`, `json`, `text` | `markdown` |
| `--js` | Enable JavaScript rendering | `False` |
| `--output`, `-o` | Output file path | stdout |
| `--user-agent` | Custom User-Agent string | `TermScrape/1.0` |
| `--llm-prompt` | LLM extraction prompt | - |
| `--llm-model` | LLM model name | `llama3` |
| `--verbose` | Enable debug logging | `False` |

#### `crawl` Command

| Option | Description | Default |
|--------|-------------|---------|
| `--url` | Starting URL (required) | - |
| `--depth` | Maximum crawl depth | `1` |
| `--format` | Output format per page | `markdown` |
| `--js` | Enable JavaScript rendering | `False` |
| `--output`, `-o` | Output directory or file | stdout |
| `--user-agent` | Custom User-Agent string | `TermScrape/1.0` |
| `--exclude` | URL patterns to exclude (repeatable) | - |
| `--llm-prompt` | LLM extraction prompt | - |
| `--llm-model` | LLM model name | `llama3` |
| `--verbose` | Enable debug logging | `False` |

## Examples

### Example 1: Documentation Scraping

Scrape documentation and convert to markdown:

```bash
python -m src.main scrape \
  --url https://docs.python.org/3/ \
  --format markdown \
  --output python_docs.md
```

### Example 2: Blog Archive

Archive an entire blog:

```bash
python -m src.main crawl \
  --url https://blog.example.com \
  --depth 2 \
  --format markdown \
  --exclude /tag/ --exclude /category/ \
  --output ./blog_archive/
```

### Example 3: E-commerce Product Data

Extract product information with LLM:

```bash
python -m src.main crawl \
  --url https://shop.example.com/products \
  --depth 1 \
  --js \
  --llm-prompt "Extract: product name, price, description, and stock status" \
  --output products.json
```

### Example 4: Research Papers

Scrape academic papers:

```bash
python -m src.main scrape \
  --url https://arxiv.org/abs/2301.12345 \
  --format markdown \
  --output paper.md
```

## Programmatic Usage

TermScrape can also be used as a Python library:

```python
from src import scrape_url, crawl_site

# Scrape single URL
content = scrape_url(
    url="https://example.com",
    output_format="markdown",
    use_js=False
)
print(content)

# Crawl website
results = crawl_site(
    start_url="https://example.com",
    max_depth=2,
    output_format="json",
    exclude_patterns=[".pdf", "/login"]
)

for url, data in results.items():
    if "content" in data:
        print(f"{url}: {len(data['content'])} chars")
```

### Advanced Usage

```python
from src.scraper import Scraper
from src.parser import HTMLParser
from src.llm_extract import extract_with_llm

# Custom scraper configuration
scraper = Scraper(
    user_agent="MyBot/1.0",
    timeout=60,
    respect_robots=True
)

# Scrape and parse
html = scraper._fetch_static("https://example.com")
parser = HTMLParser(html, url="https://example.com")

# Get structured data
markdown = parser.to_markdown()
json_data = parser.to_json(structured=True)

# LLM extraction
extracted = extract_with_llm(
    content=markdown,
    prompt="Extract all headings and their summaries",
    model="llama3"
)
```

## Project Structure

```
termscrape/
├── src/
│   ├── __init__.py       # Package initialization
│   ├── main.py           # CLI entry point
│   ├── scraper.py        # Single URL scraping
│   ├── crawler.py        # Recursive crawling
│   ├── parser.py         # HTML parsing and formatting
│   ├── browser.py        # Playwright browser automation
│   ├── llm_extract.py    # LLM-based extraction
│   └── utils.py          # Utility functions
├── tests/
│   ├── test_scraper.py   # Scraper tests
│   └── test_crawler.py   # Crawler tests
├── docs/
│   ├── usage.md          # Detailed usage guide
│   └── contributing.md   # Contribution guidelines
├── examples/
│   └── simple_scrape.py  # Example scripts
├── requirements.txt      # Python dependencies
├── pyproject.toml        # Project configuration
└── README.md             # This file
```

## Ethical Guidelines

TermScrape is designed for ethical web scraping:

- ✅ **Respects robots.txt**: Automatically checks and honors robots.txt
- ✅ **Rate limiting**: Random delays (1-5s) between requests
- ✅ **Proper identification**: Clear User-Agent string
- ✅ **No aggressive crawling**: Configurable depth limits

**Please scrape responsibly:**

- Don't overwhelm servers with requests
- Respect website terms of service
- Don't scrape personal data without permission
- Use scraped data ethically and legally

## Technical Details

### Dependencies

- **click**: CLI interface
- **requests**: HTTP requests
- **beautifulsoup4**: HTML parsing
- **markdownify**: HTML to Markdown conversion
- **playwright**: JavaScript rendering
- **ollama** (optional): LLM integration

### Python Version

Requires Python 3.10 or higher.

### Performance

- Static pages: < 1 second per page
- JavaScript pages: 2-5 seconds per page (browser overhead)
- Crawling: Depends on depth and site structure

### Limitations

- No built-in proxy rotation (can be added)
- Context window limits for LLM extraction
- Playwright requires browser installation (~200MB)

## Testing

Run tests with pytest:

```bash
# Run all tests
pytest

# With coverage
pytest --cov=src --cov-report=term-missing

# Specific test file
pytest tests/test_scraper.py
```

## Development

### Setting Up Dev Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dev dependencies
pip install -r requirements.txt
pip install pytest pytest-cov black flake8 mypy

# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type check
mypy src/
```

See [docs/contributing.md](docs/contributing.md) for detailed contribution guidelines.

## Troubleshooting

### Playwright Issues

If Playwright fails to install:

```bash
playwright install chromium
```

### Ollama Connection

Ensure Ollama is running:

```bash
ollama serve
```

### Import Errors

Make sure you're in the project directory:

```bash
cd termscrape
python -m src.main --help
```

## Comparison with Alternatives

| Feature | TermScrape | Crawl4AI | Scrapy | BeautifulSoup |
|---------|-----------|----------|---------|---------------|
| CLI Interface | ✅ | ✅ | ✅ | ❌ |
| JavaScript Support | ✅ | ✅ | ⚠️ (plugin) | ❌ |
| LLM Integration | ✅ | ✅ | ❌ | ❌ |
| Crawling | ✅ | ✅ | ✅ | ❌ |
| Markdown Output | ✅ | ✅ | ⚠️ (custom) | ❌ |
| Learning Curve | Easy | Medium | Steep | Easy |
| Local/Offline | ✅ | ✅ | ✅ | ✅ |

## Roadmap

- [ ] PDF extraction support
- [ ] Proxy rotation
- [ ] API mode (REST server)
- [ ] Distributed crawling
- [ ] Browser fingerprint randomization
- [ ] Screenshot capture
- [ ] CAPTCHA detection

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please read [docs/contributing.md](docs/contributing.md) before submitting PRs.

## Acknowledgments

Inspired by:
- [Firecrawl](https://github.com/mendableai/firecrawl)
- [Crawl4AI](https://github.com/unclecode/crawl4ai)
- [ScrapeGraphAI](https://github.com/ScrapeGraphAI/Scrapegraph-ai)

## Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/termscrape/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/termscrape/discussions)
- **Email**: contact@termscrape.dev

## Authors

Created by the TermScrape Team

---

**Star this repo if you find it useful!** ⭐
