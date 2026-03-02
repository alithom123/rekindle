"""Scrape web pages and convert them to markdown."""

import httpx
from bs4 import BeautifulSoup
from markdownify import markdownify


def fetch_url(url: str) -> str:
    """Fetch a URL and return the HTML content."""
    response = httpx.get(url, follow_redirects=True, timeout=30)
    response.raise_for_status()
    return response.text


def html_to_markdown(html: str) -> str:
    """Convert HTML to clean markdown, extracting the main content."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove script, style, nav, header, footer elements
    for tag in soup.find_all(["script", "style", "nav", "header", "footer", "aside"]):
        tag.decompose()

    # Try to find the main content area
    main = soup.find("article") or soup.find("main") or soup.find("body")
    if main is None:
        main = soup

    return markdownify(str(main), heading_style="ATX", strip=["img"])


def scrape(url: str) -> str:
    """Scrape a URL and return its content as markdown."""
    html = fetch_url(url)
    return html_to_markdown(html)
