# TermScrape Usage Guide

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/termscrape
cd termscrape

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install
```

## CLI Commands

TermScrape provides two main commands: `scrape` and `crawl`.

### Scrape Command

Scrape a single URL and output its content.

```bash
python -m src.main scrape --url <URL> [OPTIONS]
```

**Options:**

- `--url` (required): URL to scrape
- `--format`: Output format - `markdown` (default), `json`, or `text`
- `--js`: Enable JavaScript rendering using headless browser
- `--output`, `-o`: Save to file instead of stdout
- `--user-agent`: Custom User-Agent string (default: "TermScrape/1.0")
- `--llm-prompt`: Extract data using LLM (requires Ollama)
- `--llm-model`: LLM model to use (default: "llama3")
- `--verbose`: Enable debug logging

**Examples:**

```bash
# Basic scrape to markdown
python -m src.main scrape --url https://example.com

# Scrape with JavaScript rendering
python -m src.main scrape --url https://example.com --js

# Scrape to JSON format
python -m src.main scrape --url https://example.com --format json

# Save to file
python -m src.main scrape --url https://example.com --output page.md

# Use LLM to extract specific data
python -m src.main scrape --url https://example.com \
  --llm-prompt "Extract all product titles and prices"
```

### Crawl Command

Recursively crawl a website starting from a URL.

```bash
python -m src.main crawl --url <URL> [OPTIONS]
```

**Options:**

- `--url` (required): Starting URL
- `--depth`: Maximum crawl depth (default: 1)
- `--format`: Output format for each page
- `--js`: Enable JavaScript rendering
- `--output`, `-o`: Output directory or JSON file
- `--user-agent`: Custom User-Agent string
- `--exclude`: URL patterns to exclude (can use multiple times)
- `--llm-prompt`: Extract data from each page using LLM
- `--llm-model`: LLM model to use
- `--verbose`: Enable debug logging

**Examples:**

```bash
# Crawl with depth 2
python -m src.main crawl --url https://example.com --depth 2

# Crawl and save each page to directory
python -m src.main crawl --url https://example.com --output ./scraped/

# Crawl with exclusions
python -m src.main crawl --url https://example.com \
  --exclude .pdf --exclude /login --exclude /admin

# Crawl with LLM extraction
python -m src.main crawl --url https://example.com \
  --llm-prompt "Extract main headings and key points" \
  --output results.json
```

## Global Options

These options work with any command:

- `--verbose`: Enable detailed debug logging
- `--help`: Show help message

## Output Formats

### Markdown

Clean, readable markdown format. Best for documentation and human reading.

```bash
python -m src.main scrape --url https://example.com --format markdown
```

### JSON

Structured JSON with metadata (title, headings, links, images, etc.).

```bash
python -m src.main scrape --url https://example.com --format json
```

### Text

Plain text extraction, removing all HTML tags.

```bash
python -m src.main scrape --url https://example.com --format text
```

## JavaScript Rendering

For dynamic websites that require JavaScript:

```bash
python -m src.main scrape --url https://example.com --js
```

This uses Playwright's headless browser to render the page before scraping.

## LLM Extraction

TermScrape can use local LLMs via Ollama for intelligent data extraction.

**Prerequisites:**

1. Install Ollama: https://ollama.ai
2. Pull a model: `ollama pull llama3`
3. Install Python package: `pip install ollama`

**Usage:**

```bash
# Extract specific information
python -m src.main scrape --url https://news.example.com \
  --llm-prompt "Extract article title, author, and publication date"

# Extract from crawled pages
python -m src.main crawl --url https://products.example.com \
  --depth 2 \
  --llm-prompt "Extract product name, price, and description" \
  --output products.json
```

## Ethical Scraping

TermScrape includes built-in ethical scraping features:

- **Robots.txt respect**: Automatically checks and respects robots.txt
- **Rate limiting**: Random delays (1-5 seconds) between requests
- **User-Agent**: Proper identification in requests

To disable robots.txt checking (not recommended):

```python
# In Python code
from src.scraper import Scraper
scraper = Scraper(respect_robots=False)
```

## Error Handling

TermScrape handles common errors gracefully:

- Network timeouts
- Invalid URLs
- Missing pages (404)
- Malformed HTML
- Robots.txt restrictions

Errors are logged to stderr. Use `--verbose` for detailed error information.

## Performance Tips

1. **Use static requests when possible**: Only use `--js` for JavaScript-heavy sites
2. **Limit crawl depth**: Higher depths exponentially increase scraping time
3. **Use exclude patterns**: Skip unnecessary pages (PDFs, logins, etc.)
4. **Batch operations**: For multiple URLs, use the crawl command

## Examples

### Example 1: Blog Archive

Scrape a blog and extract all articles:

```bash
python -m src.main crawl \
  --url https://blog.example.com \
  --depth 2 \
  --exclude /tag/ --exclude /category/ \
  --format markdown \
  --output ./blog_archive/
```

### Example 2: Product Catalog

Extract product information with LLM:

```bash
python -m src.main crawl \
  --url https://shop.example.com/products \
  --depth 1 \
  --js \
  --llm-prompt "Extract product name, price, description, and availability" \
  --output products.json
```

### Example 3: Research Paper

Scrape a research paper with JavaScript:

```bash
python -m src.main scrape \
  --url https://papers.example.com/paper/12345 \
  --js \
  --format markdown \
  --output paper.md
```

## Programmatic Usage

You can also use TermScrape as a Python library:

```python
from src import scrape_url, crawl_site

# Scrape single URL
content = scrape_url(
    url="https://example.com",
    output_format="markdown",
    use_js=False
)

# Crawl website
results = crawl_site(
    start_url="https://example.com",
    max_depth=2,
    output_format="json"
)
```

## Troubleshooting

### Playwright Installation Issues

If you get Playwright errors:

```bash
playwright install chromium
```

### Ollama Connection Issues

Make sure Ollama is running:

```bash
ollama serve
```

### Permission Errors

Some sites may block scrapers. Try using a custom user agent:

```bash
python -m src.main scrape --url https://example.com \
  --user-agent "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
```
