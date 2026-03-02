"""Send EPUB files to Kindle devices via email."""

import smtplib
from email.message import EmailMessage
from pathlib import Path


def send_to_kindle(
    epub_path: Path,
    kindle_emails: list[str],
    smtp_host: str,
    smtp_port: int,
    sender_email: str,
    sender_password: str,
) -> None:
    """Send an EPUB file to one or more Kindle devices via email.

    Amazon's Send-to-Kindle service accepts EPUB attachments sent to your
    device's @kindle.com address. The sender email must be in your
    Approved Personal Document E-mail List in Amazon settings.

    Args:
        epub_path: Path to the EPUB file to send.
        kindle_emails: List of Kindle email addresses to send to.
        smtp_host: SMTP server hostname (e.g. smtp.gmail.com).
        smtp_port: SMTP server port (e.g. 587 for TLS).
        sender_email: The email address to send from.
        sender_password: The password or app password for the sender email.
    """
    if not epub_path.exists():
        raise FileNotFoundError(f"EPUB file not found: {epub_path}")

    if not kindle_emails:
        raise ValueError("No Kindle email addresses provided.")

    epub_data = epub_path.read_bytes()

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(sender_email, sender_password)

        for kindle_email in kindle_emails:
            msg = EmailMessage()
            msg["From"] = sender_email
            msg["To"] = kindle_email
            msg["Subject"] = "convert"

            msg.set_content("Sent via Rekindle")
            msg.add_attachment(
                epub_data,
                maintype="application",
                subtype="epub+zip",
                filename=epub_path.name,
            )

            server.send_message(msg)
