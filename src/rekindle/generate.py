"""Generate or transform content using Claude."""

import anthropic


def summarize(text: str, style: str = "article") -> str:
    """Summarize text into a well-structured markdown document using Claude."""
    client = anthropic.Anthropic()

    message = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Rewrite the following content as a well-structured, readable "
                    f"{style} in markdown format. Preserve the key information but "
                    f"make it pleasant to read on an e-reader. Use clear headings, "
                    f"short paragraphs, and concise language.\n\n{text}"
                ),
            }
        ],
    )

    return message.content[0].text


def generate(prompt: str) -> str:
    """Generate original markdown content from a prompt using Claude."""
    client = anthropic.Anthropic()

    message = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Write a well-structured article in markdown format based on "
                    f"the following prompt. Make it pleasant to read on an e-reader "
                    f"with clear headings, short paragraphs, and concise language."
                    f"\n\n{prompt}"
                ),
            }
        ],
    )

    return message.content[0].text
