"""Small helpers shared by the app."""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader

load_dotenv(dotenv_path=Path(__file__).resolve().with_name(".env"), override=False)


def get_key(name):
    # Read a real key from environment variables or Streamlit secrets.
    value = os.getenv(name)
    if value:
        value = value.strip().strip("\"'")
        if value:
            return _validate_key(name, value)
    try:
        value = st.secrets[name]
    except Exception:
        value = None
    if value:
        value = str(value).strip().strip("\"'")
        if value:
            return _validate_key(name, value)
    raise Exception(
        f"A required API key is missing: {name}. "
        "Add it in Streamlit Cloud under Settings > Secrets using TOML, "
        "or add it to the local .env file."
    )


def _validate_key(name, value):
    """Reject placeholder values before they are sent to an API provider."""
    placeholders = (
        "paste_your",
        "your_",
        "replace_me",
        "replace_with",
        "change_me",
        "placeholder",
    )
    lowered = value.lower()
    if not value or any(token in lowered for token in placeholders):
        raise Exception(
            f"A required API key is missing: {name}. "
            "Replace the placeholder key in Streamlit Secrets or local .env."
        )
    return value


def read_resume(uploaded_file):
    # Read a PDF safely and return a useful amount of resume text.
    name = getattr(uploaded_file, "name", "")
    if not name.lower().endswith(".pdf"):
        raise Exception("That file is not a PDF. Please upload your resume as a .pdf file.")
    size = getattr(uploaded_file, "size", None)
    if isinstance(size, int) and size > 5 * 1024 * 1024:
        raise Exception("That PDF is larger than 5 MB. Please upload a smaller file.")
    try:
        reader = PdfReader(uploaded_file)
        if reader.is_encrypted:
            raise Exception("encrypted")
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n\n".join(pages).strip()
    except Exception:
        raise Exception(
            "I couldn't open this PDF. It may be damaged or password-protected. Please try another file."
        )
    if len(text) < 100:
        raise Exception(
            "I couldn't find any text in this PDF. It may be a scanned picture. "
            "Please upload a PDF where you can select and copy the text."
        )
    return text[:6000]


def clean_one_line(text, max_length):
    # Remove line breaks and repeated spaces before untrusted text enters instructions.
    cleaned = " ".join(str(text).split())
    return cleaned[:max_length]
