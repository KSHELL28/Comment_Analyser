"""Tests for upload API endpoint."""

import io
import pytest


class TestUploadEndpoint:
    """Tests for POST /upload."""

    def test_successful_upload_returns_202(self, client):
        csv_content = b'username,comment\njohn,"Great video!"\njane,"Nice work"'
        data = {"file": (io.BytesIO(csv_content), "test.csv")}

        response = client.post("/upload", data=data, content_type="multipart/form-data")

        assert response.status_code == 202
        body = response.get_json()
        assert body["post_id"] >= 1
        assert body["comments_ingested"] == 2
        assert body["comments_skipped"] == 0

    def test_upload_with_empty_rows_reports_skipped(self, client):
        csv_content = b'username,comment\njohn,"Good"\njane,""\nbob,"Nice"'
        data = {"file": (io.BytesIO(csv_content), "test.csv")}

        response = client.post("/upload", data=data, content_type="multipart/form-data")

        assert response.status_code == 202
        body = response.get_json()
        assert body["comments_ingested"] == 2
        assert body["comments_skipped"] == 1

    def test_no_file_returns_422(self, client):
        response = client.post("/upload", data={}, content_type="multipart/form-data")

        assert response.status_code == 422
        body = response.get_json()
        assert body["error"] == "invalid_csv"

    def test_invalid_csv_missing_column_returns_422(self, client):
        csv_content = b'username,text\njohn,hello'
        data = {"file": (io.BytesIO(csv_content), "test.csv")}

        response = client.post("/upload", data=data, content_type="multipart/form-data")

        assert response.status_code == 422
        body = response.get_json()
        assert body["error"] == "invalid_csv"
        assert "comment" in body["detail"].lower()

    def test_non_csv_file_returns_422(self, client):
        data = {"file": (io.BytesIO(b"not a csv"), "test.txt")}

        response = client.post("/upload", data=data, content_type="multipart/form-data")

        assert response.status_code == 422
        body = response.get_json()
        assert body["error"] == "invalid_csv"

    def test_error_response_shape(self, client):
        """All errors must have {error, detail} shape."""
        response = client.post("/upload", data={}, content_type="multipart/form-data")

        body = response.get_json()
        assert "error" in body
        assert "detail" in body
        assert isinstance(body["error"], str)
        assert isinstance(body["detail"], str)
