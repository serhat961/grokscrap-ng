# Contributing to TermScrape

Thank you for your interest in contributing to TermScrape! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Follow ethical scraping practices

## Getting Started

### 1. Fork and Clone

```bash
git clone https://github.com/yourusername/termscrape
cd termscrape
```

### 2. Set Up Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright
playwright install

# Install development dependencies
pip install pytest pytest-cov black flake8 mypy
```

### 3. Create a Branch

```bash
git checkout -b feature/your-feature-name
```

## Development Guidelines

### Code Style

TermScrape follows PEP8 with these specifications:

- **Line length**: 88 characters (Black default)
- **Formatter**: Black
- **Linter**: Flake8
- **Type hints**: Use type hints for all functions

```bash
# Format code
black src/ tests/

# Check linting
flake8 src/ tests/

# Type checking
mypy src/
```

### Project Structure

```
termscrape/
├── src/              # Source code
│   ├── main.py       # CLI entry point
│   ├── scraper.py    # Single URL scraping
│   ├── crawler.py    # Multi-page crawling
│   ├── parser.py     # HTML parsing
│   ├── browser.py    # Playwright integration
│   ├── llm_extract.py # LLM extraction
│   └── utils.py      # Helper functions
├── tests/            # Test files
├── docs/             # Documentation
└── examples/         # Example scripts
```

### Coding Standards

#### 1. Modularity

Each module should handle one concern:

```python
# Good
from src.scraper import scrape_url
from src.parser import parse_html

# Bad - mixing concerns
from src.everything import do_everything
```

#### 2. Type Hints

Use type hints for clarity:

```python
from typing import Optional, List, Dict

def scrape_url(
    url: str,
    output_format: str = "markdown",
    use_js: bool = False
) -> str:
    """Scrape a URL and return content."""
    pass
```

#### 3. Error Handling

Handle errors gracefully with specific exceptions:

```python
try:
    response = requests.get(url, timeout=30)
    response.raise_for_status()
except Timeout:
    raise ScraperError(f"Request timeout for {url}")
except RequestException as e:
    raise ScraperError(f"Request failed: {e}")
```

#### 4. Logging

Use the logging module, not print statements:

```python
import logging

logger = logging.getLogger("termscrape")

logger.info("Starting scrape...")
logger.debug(f"Fetched {len(content)} bytes")
logger.error(f"Failed to scrape: {e}")
```

#### 5. Documentation

Document all public functions and classes:

```python
def scrape_url(url: str, output_format: str = "markdown") -> str:
    """
    Scrape a single URL.

    Args:
        url: URL to scrape
        output_format: Output format ('markdown', 'json', 'text')

    Returns:
        Scraped content in specified format

    Raises:
        ScraperError: If scraping fails
    """
    pass
```

## Testing

### Writing Tests

All new features must include tests. Use pytest:

```python
# tests/test_myfeature.py
import pytest
from src.mymodule import my_function

def test_my_function():
    """Test that my_function works correctly."""
    result = my_function("input")
    assert result == "expected"

def test_my_function_error():
    """Test error handling."""
    with pytest.raises(ValueError):
        my_function(None)
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=term-missing

# Run specific test file
pytest tests/test_scraper.py

# Run specific test
pytest tests/test_scraper.py::test_scrape_url
```

### Test Coverage

Aim for 80%+ code coverage. Check with:

```bash
pytest --cov=src --cov-report=html
# Open htmlcov/index.html in browser
```

## Ethical Scraping Guidelines

All contributions must respect ethical scraping practices:

### 1. Robots.txt

Always check robots.txt before scraping:

```python
from src.utils import check_robots_txt

if not check_robots_txt(url):
    raise ScraperError("Disallowed by robots.txt")
```

### 2. Rate Limiting

Add delays between requests:

```python
from src.utils import random_delay

random_delay(min_seconds=1, max_seconds=5)
```

### 3. User-Agent

Always identify your scraper:

```python
headers = {"User-Agent": "TermScrape/1.0 (+your.email)"}
```

### 4. Respect Terms of Service

- Don't scrape login-protected content
- Don't bypass paywalls
- Don't scrape personal data without consent
- Don't use scraped data for illegal purposes

## Pull Request Process

### 1. Before Submitting

- [ ] Code follows style guidelines (run Black)
- [ ] All tests pass (run pytest)
- [ ] New features have tests
- [ ] Documentation is updated
- [ ] Commit messages are clear

### 2. Commit Messages

Use clear, descriptive commit messages:

```bash
# Good
git commit -m "Add support for custom timeout in scraper"
git commit -m "Fix robots.txt parsing for URLs with ports"

# Bad
git commit -m "Fix bug"
git commit -m "Update code"
```

### 3. Submit Pull Request

1. Push your branch to your fork
2. Open a pull request on GitHub
3. Describe your changes clearly
4. Link any related issues
5. Wait for review

### 4. PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
How was this tested?

## Checklist
- [ ] Tests pass
- [ ] Code formatted with Black
- [ ] Documentation updated
```

## Feature Requests

Have an idea? Open an issue:

1. Check if it already exists
2. Describe the feature clearly
3. Explain the use case
4. Provide examples if possible

## Bug Reports

Found a bug? Report it:

1. Check if it's already reported
2. Provide clear steps to reproduce
3. Include error messages
4. Specify your environment (OS, Python version)

### Bug Report Template

```markdown
## Bug Description
Clear description of the bug

## Steps to Reproduce
1. Run command...
2. See error...

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- OS:
- Python version:
- TermScrape version:

## Error Output
```
Paste error messages here
```
```

## Development Workflow

### Adding a New Feature

1. Create an issue to discuss the feature
2. Get approval from maintainers
3. Create a branch: `feature/feature-name`
4. Implement the feature with tests
5. Update documentation
6. Submit pull request

### Fixing a Bug

1. Create an issue (if not exists)
2. Create a branch: `fix/bug-description`
3. Write a failing test that reproduces the bug
4. Fix the bug
5. Ensure test passes
6. Submit pull request

## Code Review

### As a Reviewer

- Be constructive and respectful
- Test the changes locally
- Check code quality and tests
- Suggest improvements clearly

### As an Author

- Respond to feedback promptly
- Don't take criticism personally
- Make requested changes
- Thank reviewers for their time

## Documentation

Update documentation when:

- Adding new features
- Changing CLI commands
- Updating dependencies
- Fixing bugs that affect usage

## Questions?

- Open an issue for questions
- Check existing documentation
- Review closed issues for similar problems

## Recognition

Contributors will be:

- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Appreciated in the community!

Thank you for contributing to TermScrape!
