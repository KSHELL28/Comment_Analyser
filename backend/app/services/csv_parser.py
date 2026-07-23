"""CSV ingestion service.

Responsibility: read → validate → drop empty rows → normalize whitespace → return ParsedComment list.

IMPORT BOUNDARY: This module must NOT import anything from services/analyzer.py
or any AI library (transformers, detoxify, langdetect, torch). This boundary
is enforced by a test in tests/test_csv_parser.py.
"""

import csv
import io
import re
from typing import BinaryIO

from ..schemas.upload import ParsedComment
from ..utils.exceptions import CSVValidationError


def parse_csv(file_stream: BinaryIO, filename: str = "") -> tuple[list[ParsedComment], int]:
    """Parse and validate a CSV file of comments.

    Args:
        file_stream: Binary file stream from the upload.
        filename: Original filename for extension validation.

    Returns:
        Tuple of (list of valid ParsedComment objects, count of skipped rows).

    Raises:
        CSVValidationError: If the CSV is invalid.
    """
    # --- Extension check ---
    if filename and not filename.lower().endswith(".csv"):
        raise CSVValidationError(f"File must be a .csv, got: {filename}")

    # --- Read and decode ---
    try:
        raw_bytes = file_stream.read()
        content = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        raise CSVValidationError("File is not valid UTF-8 encoded")

    if not content.strip():
        raise CSVValidationError("File is empty")

    # --- Parse CSV ---
    reader = csv.DictReader(io.StringIO(content))

    if reader.fieldnames is None:
        raise CSVValidationError("CSV file has no headers")

    # Case-insensitive header matching
    header_map = {h.strip().lower(): h.strip() for h in reader.fieldnames}

    if "username" not in header_map:
        raise CSVValidationError("Missing required column: username")
    if "comment" not in header_map:
        raise CSVValidationError("Missing required column: comment")

    username_col = header_map["username"]
    comment_col = header_map["comment"]

    # --- Process rows ---
    comments = []
    skipped = 0

    for row in reader:
        raw_comment = (row.get(comment_col) or "").strip()
        raw_username = (row.get(username_col) or "").strip()

        # Skip rows with empty comment
        if not raw_comment:
            skipped += 1
            continue

        # Normalize whitespace: collapse multiple spaces/newlines
        normalized_comment = re.sub(r"\s+", " ", raw_comment).strip()
        normalized_username = re.sub(r"\s+", " ", raw_username).strip() or "anonymous"

        comments.append(ParsedComment(
            username=normalized_username,
            comment_text=normalized_comment,
        ))

    if not comments:
        raise CSVValidationError("CSV contains no valid comments (all rows have empty comment field)")

    return comments, skipped
