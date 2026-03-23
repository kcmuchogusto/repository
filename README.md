# Gmail File Organizer

Scans your Gmail for email attachments, categorizes them by keywords (invoices, receipts, contracts, etc.), and downloads them into organized folders with standardized filenames.

## Setup

### 1. Enable Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable the **Gmail API** under APIs & Services
4. Go to **Credentials** → Create **OAuth 2.0 Client ID** (type: Desktop app)
5. Download the JSON file and save it as `credentials.json` in the project root

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. First run (authenticate)

```bash
python main.py scan
```

This opens a browser for Google OAuth. Sign in and grant read-only access to Gmail. A `token.json` file is saved locally for future runs.

## Usage

### Scan (preview only — no downloads)

```bash
python main.py scan
```

Shows all attachments found in Gmail, grouped by category, with the new filenames they would be given.

### Download and organize

```bash
python main.py download
```

Downloads all attachments and saves them into category folders under `./organized_files/`.

### Custom config

```bash
python main.py --config my_config.json scan
```

## Configuration

Edit `config.json` to customize:

- **`output_dir`** — Where downloaded files are saved
- **`gmail_query`** — Gmail search query (default: `has:attachment`). Examples:
  - `"has:attachment from:boss@company.com"` — Only from a specific sender
  - `"has:attachment after:2025/01/01"` — Only recent emails
  - `"has:attachment filename:pdf"` — Only PDFs
- **`max_results`** — Max number of emails to scan
- **`categories`** — Keyword-to-folder mapping. Each category has:
  - `keywords` — list of strings to match against email subject and filename
  - `file_prefix` — prefix for renamed files (e.g., `INV`, `RCT`)

### File naming convention

Files are renamed to: `{PREFIX}_{DATE}_{original_name}.{ext}`

Example: `INV_2026-03-15_company_invoice_q1.pdf`

## File structure

```
organized_files/
├── Invoices/
│   ├── INV_2026-03-15_company_invoice.pdf
│   └── INV_2026-02-01_vendor_bill.pdf
├── Receipts/
│   ├── RCT_2026-03-10_amazon_order.pdf
│   └── RCT_2026-03-12_store_receipt.jpg
├── Contracts/
│   └── CTR_2026-01-20_service_agreement.pdf
└── Uncategorized/
    └── UNC_2026-03-18_random_doc.docx
```
