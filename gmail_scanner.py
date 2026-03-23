"""Gmail attachment scanner module.

Searches Gmail for emails with attachments and extracts attachment metadata.
"""

import base64
from dataclasses import dataclass


@dataclass
class AttachmentInfo:
    """Metadata for a single email attachment."""
    message_id: str
    attachment_id: str
    filename: str
    mime_type: str
    size: int
    subject: str
    sender: str
    date: str


def search_emails_with_attachments(service, query="has:attachment", max_results=100):
    """Search Gmail for emails matching the query and return message IDs."""
    message_ids = []
    page_token = None

    while len(message_ids) < max_results:
        batch_size = min(max_results - len(message_ids), 100)
        results = service.users().messages().list(
            userId="me",
            q=query,
            maxResults=batch_size,
            pageToken=page_token,
        ).execute()

        messages = results.get("messages", [])
        if not messages:
            break

        message_ids.extend(msg["id"] for msg in messages)
        page_token = results.get("nextPageToken")
        if not page_token:
            break

    return message_ids[:max_results]


def get_attachment_info(service, message_id):
    """Extract attachment metadata from a single email message."""
    msg = service.users().messages().get(
        userId="me", id=message_id, format="full"
    ).execute()

    headers = {h["name"].lower(): h["value"] for h in msg["payload"].get("headers", [])}
    subject = headers.get("subject", "(no subject)")
    sender = headers.get("from", "(unknown sender)")
    date = headers.get("date", "(unknown date)")

    attachments = []
    _walk_parts(msg["payload"], message_id, subject, sender, date, attachments)
    return attachments


def _walk_parts(part, message_id, subject, sender, date, attachments):
    """Recursively walk MIME parts to find attachments."""
    filename = part.get("filename", "")
    body = part.get("body", {})
    attachment_id = body.get("attachmentId")

    if filename and attachment_id:
        attachments.append(AttachmentInfo(
            message_id=message_id,
            attachment_id=attachment_id,
            filename=filename,
            mime_type=part.get("mimeType", "application/octet-stream"),
            size=body.get("size", 0),
            subject=subject,
            sender=sender,
            date=date,
        ))

    for sub_part in part.get("parts", []):
        _walk_parts(sub_part, message_id, subject, sender, date, attachments)


def download_attachment(service, message_id, attachment_id):
    """Download an attachment and return its raw bytes."""
    att = service.users().messages().attachments().get(
        userId="me", messageId=message_id, id=attachment_id
    ).execute()
    data = att.get("data", "")
    return base64.urlsafe_b64decode(data)
