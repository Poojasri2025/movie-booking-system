import os, smtplib
from email.message import EmailMessage
from flask import current_app
from .extensions import db
from .models import Notification

def send_ticket_email(to_email, subject, body, attachments=None):
    attachments = attachments or []
    notification = Notification(recipient=to_email, message=subject + " - " + body, category="email")
    db.session.add(notification)
    db.session.commit()

    host = current_app.config.get("SMTP_HOST")
    if not host:
        return False  # demo mode, notification is logged only

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = current_app.config["MAIL_SENDER"]
    msg["To"] = to_email
    msg.set_content(body)

    for file_path in attachments:
        with open(file_path, "rb") as f:
            data = f.read()
        msg.add_attachment(data, maintype="application", subtype="octet-stream", filename=os.path.basename(file_path))

    with smtplib.SMTP(host, current_app.config["SMTP_PORT"]) as server:
        if current_app.config["USE_TLS"]:
            server.starttls()
        if current_app.config["SMTP_USER"]:
            server.login(current_app.config["SMTP_USER"], current_app.config["SMTP_PASSWORD"])
        server.send_message(msg)
    return True
