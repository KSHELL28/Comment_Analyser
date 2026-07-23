"""Tests for csv_parser service."""

import io
import importlib
import inspect
import pytest

from app.services.csv_parser import parse_csv
from app.utils.exceptions import CSVValidationError


def _make_csv_stream(content: str) -> io.BytesIO:
    """Helper to create a binary stream from CSV string."""
    return io.BytesIO(content.encode("utf-8"))


class TestCSVParserValidation:
    """Tests for CSV validation logic."""

    def test_valid_csv_returns_parsed_comments(self):
        csv_content = 'username,comment\njohn,"Great video!"\njane,"Nice work"'
        stream = _make_csv_stream(csv_content)
        comments, skipped = parse_csv(stream, filename="test.csv")

        assert len(comments) == 2
        assert comments[0].username == "john"
        assert comments[0].comment_text == "Great video!"
        assert comments[1].username == "jane"
        assert skipped == 0

    def test_missing_comment_column_raises_error(self):
        csv_content = "username,text\njohn,hello"
        stream = _make_csv_stream(csv_content)

        with pytest.raises(CSVValidationError, match="Missing required column: comment"):
            parse_csv(stream, filename="test.csv")

    def test_missing_username_column_raises_error(self):
        csv_content = "user,comment\njohn,hello"
        stream = _make_csv_stream(csv_content)

        with pytest.raises(CSVValidationError, match="Missing required column: username"):
            parse_csv(stream, filename="test.csv")

    def test_non_csv_extension_raises_error(self):
        stream = _make_csv_stream("username,comment\njohn,hi")

        with pytest.raises(CSVValidationError, match="File must be a .csv"):
            parse_csv(stream, filename="test.txt")

    def test_non_utf8_raises_error(self):
        # Create bytes that are not valid UTF-8
        stream = io.BytesIO(b"\xff\xfe" + "username,comment\n".encode("utf-16-le"))

        with pytest.raises(CSVValidationError, match="not valid UTF-8"):
            parse_csv(stream, filename="test.csv")

    def test_empty_file_raises_error(self):
        stream = _make_csv_stream("")

        with pytest.raises(CSVValidationError, match="File is empty"):
            parse_csv(stream, filename="test.csv")

    def test_all_empty_comments_raises_error(self):
        csv_content = 'username,comment\njohn,""\njane,""'
        stream = _make_csv_stream(csv_content)

        with pytest.raises(CSVValidationError, match="no valid comments"):
            parse_csv(stream, filename="test.csv")


class TestCSVParserProcessing:
    """Tests for CSV row processing."""

    def test_empty_comments_are_skipped_and_counted(self):
        csv_content = 'username,comment\njohn,"Good"\njane,""\nbob,"Nice"'
        stream = _make_csv_stream(csv_content)
        comments, skipped = parse_csv(stream, filename="test.csv")

        assert len(comments) == 2
        assert skipped == 1

    def test_whitespace_is_normalized(self):
        csv_content = 'username,comment\n  john  ,"  Hello   world  "'
        stream = _make_csv_stream(csv_content)
        comments, _ = parse_csv(stream, filename="test.csv")

        assert comments[0].username == "john"
        assert comments[0].comment_text == "Hello world"

    def test_case_insensitive_headers(self):
        csv_content = 'Username,Comment\njohn,"Hello"'
        stream = _make_csv_stream(csv_content)
        comments, _ = parse_csv(stream, filename="test.csv")

        assert len(comments) == 1
        assert comments[0].comment_text == "Hello"

    def test_empty_username_defaults_to_anonymous(self):
        csv_content = 'username,comment\n,"Nice video"'
        stream = _make_csv_stream(csv_content)
        comments, _ = parse_csv(stream, filename="test.csv")

        assert comments[0].username == "anonymous"


class TestCSVParserImportBoundary:
    """Ensure csv_parser does not import any AI modules."""

    def test_no_ai_imports_in_csv_parser(self):
        """csv_parser must not import transformers, detoxify, langdetect, or torch."""
        import app.services.csv_parser as module
        source = inspect.getsource(module)

        forbidden = ["transformers", "detoxify", "langdetect", "torch", "analyzer"]
        for lib in forbidden:
            assert f"import {lib}" not in source, (
                f"csv_parser.py must not import '{lib}' — "
                f"ingestion and analysis must be decoupled"
            )
