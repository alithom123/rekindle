"""Convert markdown to EPUB using pandoc."""

import shutil
import subprocess
import tempfile
from pathlib import Path


class PandocNotFoundError(Exception):
    pass


def check_pandoc() -> str:
    """Check that pandoc is installed and return its path."""
    path = shutil.which("pandoc")
    if path is None:
        raise PandocNotFoundError(
            "pandoc is not installed. Install it from https://pandoc.org/installing.html"
        )
    return path


def markdown_to_epub(
    markdown: str,
    output_path: Path,
    title: str = "Rekindle Document",
    author: str = "Rekindle",
) -> Path:
    """Convert a markdown string to an EPUB file using pandoc.

    Args:
        markdown: The markdown content to convert.
        output_path: Where to write the EPUB file.
        title: The ebook title (appears in metadata).
        author: The ebook author (appears in metadata).

    Returns:
        The path to the created EPUB file.
    """
    pandoc = check_pandoc()

    with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
        f.write(markdown)
        md_path = f.name

    try:
        cmd = [
            pandoc,
            md_path,
            "-o", str(output_path),
            "--metadata", f"title={title}",
            "--metadata", f"author={author}",
            "--toc",
            "--standalone",
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            raise RuntimeError(f"pandoc failed: {result.stderr}")

        return output_path
    finally:
        Path(md_path).unlink(missing_ok=True)
