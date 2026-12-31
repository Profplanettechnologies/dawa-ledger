"""Dawa Ledger: build an email and hand it to the SMTP server."""
import smtplib
import ssl
from email.message import EmailMessage

from flask import current_app


def build(to: str, subject: str, body: str) -> EmailMessage:
    message = EmailMessage()
    message['From'] = current_app.config['MAIL_FROM']
    message['To'] = to
    message['Subject'] = subject
    message.set_content(body)  # plain text
    return message


def send(message: EmailMessage) -> None:
    """Send one message. Raises OSError if the server is not there
    or refuses it (smtplib's own errors are OSErrors too)."""
    config = current_app.config
    with smtplib.SMTP(config['MAIL_HOST'], config['MAIL_PORT'],
                      timeout=10) as smtp:  # never wait for ever
        if config['MAIL_USER']:  # a real provider: encrypt, log in
            smtp.starttls(context=ssl.create_default_context())
            smtp.login(config['MAIL_USER'], config['MAIL_PASSWORD'])
        smtp.send_message(message)
