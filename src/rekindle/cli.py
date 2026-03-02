"""CLI entry point for rekindle."""

import os
from pathlib import Path

import click
from dotenv import load_dotenv

# Load .env — check CWD first, then fall back to the project source tree
_env_candidates = [
    Path.cwd() / ".env",
    Path(__file__).resolve().parents[2] / ".env",
]
for _env_file in _env_candidates:
    if _env_file.exists():
        load_dotenv(_env_file, override=True)
        break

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
@click.option("--to", "kindle_emails", multiple=True, help="Kindle email(s) to send to. Overrides KINDLE_EMAILS env var.")
@click.option("--smtp-host", envvar="SMTP_HOST", default="smtp.gmail.com", help="SMTP server host.")
@click.option("--smtp-port", envvar="SMTP_PORT", default=587, help="SMTP server port.")
@click.option("--sender-email", envvar="SENDER_EMAIL", required=True, help="Your email address.")
@click.option("--sender-password", envvar="SENDER_PASSWORD", required=True, help="Your email password or app password.")
def send(epub_path, kindle_emails, smtp_host, smtp_port, sender_email, sender_password):
    """Send an EPUB file to your Kindle(s).

    By default sends to all addresses in KINDLE_EMAILS. Use --to to override.
    """
    if not kindle_emails:
        env_emails = os.environ.get("KINDLE_EMAILS", "")
        kindle_emails = [e.strip() for e in env_emails.split(",") if e.strip()]

    if not kindle_emails:
        raise click.UsageError("No Kindle emails. Set KINDLE_EMAILS in .env or use --to.")

    for email in kindle_emails:
        click.echo(f"Sending {epub_path} to {email}...")

    send_to_kindle(
        epub_path=Path(epub_path),
        kindle_emails=list(kindle_emails),
        smtp_host=smtp_host,
        smtp_port=smtp_port,
        sender_email=sender_email,
        sender_password=sender_password,
    )
    click.echo(f"Sent to {len(kindle_emails)} device(s)!")
