"""Helper utility to inspect, unlock, and extract text from PDF statements.

Requires PyMuPDF (`pip install pymupdf`). Never stores or logs passwords.
"""

import argparse
import os
import sys
from datetime import datetime


def load_pymupdf(lib_dir: str | None = None):
    if lib_dir:
        sys.path.insert(0, lib_dir)
    try:
        import pymupdf  # type: ignore

        return pymupdf
    except ImportError:
        print(
            "ERROR: PyMuPDF is not installed. Run: python -m pip install pymupdf",
            file=sys.stderr,
        )
        sys.exit(3)


def list_pdfs(directory: str, pymupdf):
    if not os.path.isdir(directory):
        print(f"ERROR: Directory not found: {directory}", file=sys.stderr)
        sys.exit(1)

    pdfs = [
        os.path.join(directory, f)
        for f in os.listdir(directory)
        if f.lower().endswith(".pdf")
    ]
    pdfs.sort(key=lambda p: os.path.getmtime(p))

    if not pdfs:
        print(f"No PDF files found in {directory}")
        return

    for path in pdfs:
        mtime = datetime.fromtimestamp(os.path.getmtime(path)).strftime(
            "%Y-%m-%d %H:%M:%S"
        )
        try:
            doc = pymupdf.open(path)
            enc = doc.is_encrypted
            pages = len(doc)
            doc.close()
            status = "encrypted" if enc else "unlocked"
            print(f"{mtime} | {status:9s} | {pages:2d} pages | {os.path.basename(path)}")
        except Exception as exc:
            print(f"{mtime} | ERROR     | -- pages | {os.path.basename(path)} ({exc})")


def extract_pdf(pdf_path: str, password: str | None, out_path: str | None, pymupdf):
    if not os.path.isfile(pdf_path):
        print(f"ERROR: File not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)

    doc = pymupdf.open(pdf_path)
    if doc.is_encrypted:
        if not password:
            print(
                f"ENCRYPTED: {os.path.basename(pdf_path)} ({len(doc)} pages) requires a password.",
                file=sys.stderr,
            )
            doc.close()
            sys.exit(2)
        if not doc.authenticate(password):
            print(
                f"AUTH_FAILED: Incorrect password for {os.path.basename(pdf_path)}.",
                file=sys.stderr,
            )
            doc.close()
            sys.exit(2)

    chunks = []
    for idx, page in enumerate(doc, start=1):
        chunks.append(f"=== PAGE {idx} ===\n{page.get_text('text')}")
    doc.close()

    text = "\n".join(chunks)
    if out_path:
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"Extracted {len(chunks)} page(s) to {out_path}")
    else:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        print(text)


def main():
    parser = argparse.ArgumentParser(
        description="Inspect and extract text from password-protected PDF statements."
    )
    parser.add_argument("pdf", nargs="?", help="Path to a PDF file to extract.")
    parser.add_argument(
        "--list",
        dest="list_dir",
        help="List all PDFs in a directory with encryption status and page counts.",
    )
    parser.add_argument("--password", help="Password to unlock an encrypted PDF.")
    parser.add_argument(
        "--out", help="Optional output file path to write extracted UTF-8 text."
    )
    parser.add_argument(
        "--lib-dir",
        help="Optional extra Python library path containing pymupdf.",
    )
    args = parser.parse_args()

    pymupdf = load_pymupdf(args.lib_dir)

    if args.list_dir:
        list_pdfs(args.list_dir, pymupdf)
    elif args.pdf:
        extract_pdf(args.pdf, args.password, args.out, pymupdf)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
