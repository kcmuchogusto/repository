"""File categorization and organization module.

Categorizes attachments by matching keywords against email subject and filename,
then renames and saves files into category folders.
"""

import os
import re
from datetime import datetime


def categorize_attachment(attachment, categories):
    """Determine which category an attachment belongs to based on keywords.

    Matches against the email subject and filename (case-insensitive).
    Returns the first matching category name, or 'Uncategorized' if no match.
    """
    searchable = f"{attachment.subject} {attachment.filename}".lower()

    for category, config in categories.items():
        if category == "Uncategorized":
            continue
        for keyword in config.get("keywords", []):
            if keyword.lower() in searchable:
                return category

    return "Uncategorized"


def generate_filename(attachment, category, config):
    """Generate a standardized filename for the attachment.

    Format: {PREFIX}_{DATE}_{sanitized_original_name}.{ext}
    Example: INV_2026-03-23_company_invoice.pdf
    """
    prefix = config.get("file_prefix", "UNC")

    try:
        date_str = _parse_date(attachment.date)
    except (ValueError, IndexError):
        date_str = datetime.now().strftime("%Y-%m-%d")

    name, ext = os.path.splitext(attachment.filename)
    sanitized = re.sub(r"[^\w\-.]", "_", name)
    sanitized = re.sub(r"_+", "_", sanitized).strip("_")

    return f"{prefix}_{date_str}_{sanitized}{ext}"


def _parse_date(date_header):
    """Parse an email date header into YYYY-MM-DD format."""
    # Strip timezone name in parentheses like "(UTC)"
    cleaned = re.sub(r"\s*\(.*?\)\s*$", "", date_header.strip())

    formats = [
        "%a, %d %b %Y %H:%M:%S %z",
        "%d %b %Y %H:%M:%S %z",
        "%a, %d %b %Y %H:%M:%S",
        "%d %b %Y %H:%M:%S",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(cleaned, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue

    raise ValueError(f"Could not parse date: {date_header}")


def save_file(data, output_dir, category, filename):
    """Save file bytes to the appropriate category folder.

    Returns the full path where the file was saved.
    Avoids overwriting by appending a counter if the file already exists.
    """
    category_dir = os.path.join(output_dir, category)
    os.makedirs(category_dir, exist_ok=True)

    filepath = os.path.join(category_dir, filename)

    # Avoid overwriting existing files
    if os.path.exists(filepath):
        name, ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(filepath):
            filepath = os.path.join(category_dir, f"{name}_{counter}{ext}")
            counter += 1

    with open(filepath, "wb") as f:
        f.write(data)

    return filepath
