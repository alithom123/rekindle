"""CLI entry point for rekindle."""

from pathlib import Path

import click
from dotenv import load_dotenv

# Load .env from the project root (walk up from this file)
_env_file = Path(__file__).resolve().parents[3] / ".env"
load_dotenv(_env_file, override=True)

from rekindle.convert import markdown_to_epub
from rekindle.generate import generate, summarize
from rekindle.scrape import scrape
from rekindle.send import send_to_kindle


@click.group()
def main():
    """Rekindle: Convert web content and AI-generated text to Kindle-ready ebooks."""


@main.command()
@click.argument("url")
@click.option("-o", "--output", type=click.Path(), default=None, help="Output EPUB path.")
@click.option("--title", default=None, help="Ebook title.")
@click.option("--author", default="Rekindle", help="Ebook author.")
@click.option("--summarize", "do_summarize", is_flag=True, help="Summarize with AI before converting.")
def url(url, output, title, author, do_summarize):
    """Scrape a URL and convert it to an EPUB."""
    click.echo(f"Scraping {url}...")
    markdown = scrape(url)

    if do_summarize:
        click.echo("Summarizing with AI...")
        markdown = summarize(markdown)

    if title is None:
        title = url.split("/")[-1] or "Web Article"

    if output is None:
        safe_title = title.replace(" ", "_").lower()[:50]
        output = f"{safe_title}.epub"

    output_path = Path(output)
    click.echo(f"Converting to EPUB...")
    markdown_to_epub(markdown, output_path, title=title, author=author)
    click.echo(f"Created {output_path}")


@main.command()
@click.argument("prompt")
@click.option("-o", "--output", type=click.Path(), default="generated.epub", help="Output EPUB path.")
@click.option("--title", default="Generated Article", help="Ebook title.")
@click.option("--author", default="Rekindle", help="Ebook author.")
def create(prompt, output, title, author):
    """Generate an ebook from a prompt using AI."""
    click.echo("Generating content...")
    markdown = generate(prompt)

    output_path = Path(output)
    click.echo("Converting to EPUB...")
    markdown_to_epub(markdown, output_path, title=title, author=author)
    click.echo(f"Created {output_path}")


@main.command()
@click.argument("epub_path", type=click.Path(exists=True))
@click.option("--kindle-email", required=True, help="Your @kindle.com email address.")
@click.option("--smtp-host", default="smtp.gmail.com", help="SMTP server host.")
@click.option("--smtp-port", default=587, help="SMTP server port.")
@click.option("--sender-email", required=True, help="Your email address.")
@click.option("--sender-password", required=True, help="Your email password or app password.")
def send(epub_path, kindle_email, smtp_host, smtp_port, sender_email, sender_password):
    """Send an EPUB file to your Kindle."""
    click.echo(f"Sending {epub_path} to {kindle_email}...")
    send_to_kindle(
        epub_path=Path(epub_path),
        kindle_email=kindle_email,
        smtp_host=smtp_host,
        smtp_port=smtp_port,
        sender_email=sender_email,
        sender_password=sender_password,
    )
    click.echo("Sent!")
