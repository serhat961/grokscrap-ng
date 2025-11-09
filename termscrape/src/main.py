"""TermScrape CLI - Terminal-based web scraper."""

import json
import sys
from pathlib import Path
from typing import Optional

import click

from .crawler import crawl_site
from .llm_extract import extract_with_llm, is_ollama_available
from .scraper import scrape_url
from .utils import sanitize_filename, setup_logging


@click.group()
@click.option(
    "--verbose", is_flag=True, help="Enable verbose logging (DEBUG level)"
)
@click.pass_context
def cli(ctx, verbose: bool):
    """TermScrape: Terminal-based web scraper with LLM support."""
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose
    setup_logging(verbose)


@cli.command()
@click.option("--url", required=True, help="URL to scrape")
@click.option(
    "--format",
    type=click.Choice(["markdown", "json", "text"], case_sensitive=False),
    default="markdown",
    help="Output format",
)
@click.option("--js", is_flag=True, help="Enable JavaScript rendering")
@click.option(
    "--output", "-o", type=click.Path(), help="Output file (default: stdout)"
)
@click.option(
    "--user-agent",
    default="TermScrape/1.0",
    help="Custom User-Agent string",
)
@click.option(
    "--llm-prompt",
    help="Optional LLM extraction prompt (requires Ollama)",
)
@click.option(
    "--llm-model",
    default="llama3",
    help="LLM model to use for extraction (default: llama3)",
)
@click.pass_context
def scrape(
    ctx,
    url: str,
    format: str,
    js: bool,
    output: Optional[str],
    user_agent: str,
    llm_prompt: Optional[str],
    llm_model: str,
):
    """Scrape a single URL and output content."""
    try:
        # Scrape the URL
        click.echo(f"Scraping {url}...", err=True)
        content = scrape_url(
            url=url,
            output_format=format,
            use_js=js,
            user_agent=user_agent,
        )

        # Apply LLM extraction if requested
        if llm_prompt:
            if not is_ollama_available():
                click.echo(
                    "Error: Ollama is not available. "
                    "Install with: pip install ollama",
                    err=True,
                )
                sys.exit(1)

            click.echo(f"Extracting with LLM ({llm_model})...", err=True)
            content = extract_with_llm(
                content=content,
                prompt=llm_prompt,
                model=llm_model,
                structured=False,
            )

        # Output result
        if output:
            output_path = Path(output)
            output_path.write_text(content, encoding="utf-8")
            click.echo(f"Saved to {output}", err=True)
        else:
            click.echo(content)

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--url", required=True, help="Starting URL to crawl")
@click.option(
    "--depth",
    type=int,
    default=1,
    help="Maximum crawl depth (default: 1)",
)
@click.option(
    "--format",
    type=click.Choice(["markdown", "json", "text"], case_sensitive=False),
    default="markdown",
    help="Output format for each page",
)
@click.option("--js", is_flag=True, help="Enable JavaScript rendering")
@click.option(
    "--output", "-o", type=click.Path(), help="Output directory or file"
)
@click.option(
    "--user-agent",
    default="TermScrape/1.0",
    help="Custom User-Agent string",
)
@click.option(
    "--exclude",
    multiple=True,
    help="URL patterns to exclude (can be used multiple times)",
)
@click.option(
    "--llm-prompt",
    help="Optional LLM extraction prompt (requires Ollama)",
)
@click.option(
    "--llm-model",
    default="llama3",
    help="LLM model to use for extraction (default: llama3)",
)
@click.pass_context
def crawl(
    ctx,
    url: str,
    depth: int,
    format: str,
    js: bool,
    output: Optional[str],
    user_agent: str,
    exclude: tuple,
    llm_prompt: Optional[str],
    llm_model: str,
):
    """Crawl a website recursively."""
    try:
        # Crawl the site
        click.echo(
            f"Crawling {url} (depth: {depth})...", err=True
        )
        results = crawl_site(
            start_url=url,
            max_depth=depth,
            output_format=format,
            use_js=js,
            user_agent=user_agent,
            exclude_patterns=list(exclude) if exclude else None,
        )

        # Apply LLM extraction if requested
        if llm_prompt:
            if not is_ollama_available():
                click.echo(
                    "Error: Ollama is not available. "
                    "Install with: pip install ollama",
                    err=True,
                )
                sys.exit(1)

            click.echo(
                f"Extracting with LLM ({llm_model})...", err=True
            )
            for page_url, data in results.items():
                if "content" in data:
                    data["llm_extraction"] = extract_with_llm(
                        content=data["content"],
                        prompt=llm_prompt,
                        model=llm_model,
                        structured=False,
                    )

        # Output results
        if output:
            output_path = Path(output)

            # If output is a directory, save each page as separate file
            if output_path.suffix == "" or output_path.is_dir():
                output_path.mkdir(parents=True, exist_ok=True)

                for page_url, data in results.items():
                    if "content" not in data:
                        continue

                    # Create filename from URL
                    filename = sanitize_filename(page_url)
                    if format == "markdown":
                        filename += ".md"
                    elif format == "json":
                        filename += ".json"
                    else:
                        filename += ".txt"

                    file_path = output_path / filename
                    file_path.write_text(
                        data["content"], encoding="utf-8"
                    )

                click.echo(
                    f"Saved {len(results)} pages to {output_path}",
                    err=True,
                )

            else:
                # Save as single JSON file
                output_path.write_text(
                    json.dumps(results, indent=2, ensure_ascii=False),
                    encoding="utf-8",
                )
                click.echo(f"Saved to {output}", err=True)

        else:
            # Print to stdout as JSON
            click.echo(json.dumps(results, indent=2, ensure_ascii=False))

        click.echo(
            f"Crawled {len(results)} pages successfully.", err=True
        )

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
def version():
    """Show TermScrape version."""
    click.echo("TermScrape v1.0.0")


if __name__ == "__main__":
    cli(obj={})
