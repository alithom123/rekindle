"""Send EPUB files to a Kindle device via email."""

import smtplib
from email.message import EmailMessage
from pathlib import Path


def send_to_kindle(
    epub_path: Path,
    kindle_email: str,
    smtp_host: str,
    smtp_port: int,
    sender_email: str,
    sender_password: str,
) -> None:
    """Send an EPUB file to a Kindle device via email.

    Amazon's Send-to-Kindle service accepts EPUB attachments sent to your
    device's @kindle.com address. The sender email must be in your
    Approved Personal Document E-mail List in Amazon settings.

    Args:
        epub_path: Path to the EPUB file to send.
        kindle_email: Your Kindle email address (e.g. yourname@kindle.com).
        smtp_host: SMTP server hostname (e.g. smtp.gmail.com).
        smtp_port: SMTP server port (e.g. 587 for TLS).
        sender_email: The email address to send from.
        sender_password: The password or app password for the sender email.
    """
    if not epub_path.exists():
        raise FileNotFoundError(f"EPUB file not found: {epub_path}")

    msg = EmailMessage()
    msg["From"] = sender_email
    msg["To"] = kindle_email
    msg["Subject"] = "convert"  # Amazon recognizes this subject line

    msg.set_content("Sent via Rekindle")

    epub_data = epub_path.read_bytes()
    msg.add_attachment(
        epub_data,
        maintype="application",
        subtype="epub+zip",
        filename=epub_path.name,
    )

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
