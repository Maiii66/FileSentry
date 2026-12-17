"""Tests for S3 upload helpers."""

from aws.s3_upload import build_upload_key, sanitize_filename


def test_sanitize_filename_replaces_unsafe_characters():
    assert sanitize_filename("Students Social Media Addiction.csv") == "Students_Social_Media_Addiction.csv"


def test_build_upload_key_sanitizes_filename_and_keeps_prefix():
    key = build_upload_key("Students Social Media Addiction.csv", "uploads/")
    assert key.startswith("uploads/")
    assert key.endswith("_Students_Social_Media_Addiction.csv")
    prefix, name = key.rsplit("/", 1)
    timestamp, sanitized = name.split("_", 1)
    assert prefix == "uploads"
    assert len(timestamp) == 15
    assert timestamp[:8].isdigit()
    assert timestamp[8] == "-"
    assert timestamp[9:].isdigit()
    assert sanitized == "Students_Social_Media_Addiction.csv"
