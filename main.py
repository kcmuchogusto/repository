#!/usr/bin/env python3
"""Gmail File Organizer - Scans Gmail for attachments and organizes them by category."""

import argparse
import json
import sys

from gmail_auth import get_gmail_service
from gmail_scanner import (
    search_emails_with_attachments,
    get_attachment_info,
    download_attachment,
)
from file_organizer import categorize_attachment, generate_filename, save_file


def load_config(config_path):
    with open(config_path) as f:
        return json.load(f)


def run_scan(config, dry_run=False):
    """Scan Gmail and display all found attachments with their categories."""
    print("Authenticating with Gmail...")
    service = get_gmail_service()

    query = config.get("gmail_query", "has:attachment")
    max_results = config.get("max_results", 100)
    categories = config.get("categories", {})

    print(f"Searching for emails matching: {query}")
    message_ids = search_emails_with_attachments(service, query, max_results)
    print(f"Found {len(message_ids)} email(s) with attachments.\n")

    all_attachments = []
    for i, msg_id in enumerate(message_ids, 1):
        print(f"  Scanning email {i}/{len(message_ids)}...", end="\r")
        attachments = get_attachment_info(service, msg_id)
        all_attachments.extend(attachments)

    print(f"\nFound {len(all_attachments)} attachment(s) total.\n")

    # Group by category for display
    by_category = {}
    for att in all_attachments:
        category = categorize_attachment(att, categories)
        cat_config = categories.get(category, categories.get("Uncategorized", {}))
        new_name = generate_filename(att, category, cat_config)
        by_category.setdefault(category, []).append((att, new_name))

    for category, items in sorted(by_category.items()):
        print(f"{'=' * 60}")
        print(f"  {category} ({len(items)} file(s))")
        print(f"{'=' * 60}")
        for att, new_name in items:
            size_kb = att.size / 1024
            print(f"  {att.filename}")
            print(f"    -> {new_name}")
            print(f"       From: {att.sender}")
            print(f"       Subject: {att.subject}")
            print(f"       Size: {size_kb:.1f} KB")
            print()

    return all_attachments, by_category


def run_download(config):
    """Scan Gmail, categorize, download, and organize all attachments."""
    all_attachments, by_category = run_scan(config, dry_run=False)

    if not all_attachments:
        print("No attachments to download.")
        return

    output_dir = config.get("output_dir", "./organized_files")
    categories = config.get("categories", {})

    total = sum(len(items) for items in by_category.values())
    print(f"\nDownloading and organizing {total} file(s) to {output_dir}/\n")

    service = get_gmail_service()
    count = 0

    for category, items in sorted(by_category.items()):
        for att, new_name in items:
            count += 1
            print(f"  [{count}/{total}] Downloading {att.filename}...")
            data = download_attachment(service, att.message_id, att.attachment_id)
            path = save_file(data, output_dir, category, new_name)
            print(f"           Saved to {path}")

    print(f"\nDone! {count} file(s) organized into {output_dir}/")


def main():
    parser = argparse.ArgumentParser(
        description="Gmail File Organizer - Search, categorize, and organize email attachments"
    )
    parser.add_argument(
        "--config", default="config.json",
        help="Path to config file (default: config.json)"
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    subparsers.add_parser("scan", help="Scan Gmail and show attachments with categories (no download)")
    subparsers.add_parser("download", help="Scan, categorize, download, and organize attachments")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    config = load_config(args.config)

    if args.command == "scan":
        run_scan(config)
    elif args.command == "download":
        run_download(config)


if __name__ == "__main__":
    main()
