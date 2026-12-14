import io
import os
import uuid
from pathlib import Path
from pypdf import PdfReader
from database import (
    save_document,
    get_user_documents,
    get_user_document,
    delete_user_document
)

BASE_DIR = Path("data/users")
MAX_FILE_SIZE = 20 * 1024 * 1024


def upload_pdf(uploaded_file, user_id):

    if uploaded_file.size > MAX_FILE_SIZE:
        raise ValueError("PDF must be smaller than 20 MB.")

    document_id = str(uuid.uuid4())

    user_dir = BASE_DIR / user_id / "documents"

    user_dir.mkdir(parents=True, exist_ok=True)

    # Never use the uploaded filename as the storage path
    file_path = user_dir / f"{document_id}.pdf"

    pdf_bytes = uploaded_file.getvalue()

    reader = PdfReader(io.BytesIO(pdf_bytes))

    if reader.is_encrypted:
        raise ValueError("Encrypted PDFs are not supported.")

    extracted_text = "\n".join(
        page.extract_text() or ""
        for page in reader.pages
    )

    if not extracted_text.strip():
        raise ValueError(
            "No extractable text found in this PDF."
        )

    try:
        with open(file_path, "xb") as file:
            file.write(pdf_bytes)

        save_document(
            document_id,
            user_id,
            uploaded_file.name,
            str(file_path),
            extracted_text
        )

    except Exception:
        if file_path.exists():
            file_path.unlink()
        raise

    return document_id


def list_documents(user_id):

    return get_user_documents(user_id)


def get_document(document_id, user_id):

    # Ownership is checked in the database query
    document = get_user_document(
        document_id,
        user_id
    )

    if not document:
        return None

    return document


def remove_document(document_id, user_id):

    document = get_document(
        document_id,
        user_id
    )

    if not document:
        return False

    # Only allow deletion within this user's document directory
    user_dir = (
        BASE_DIR / user_id / "documents"
    ).resolve()

    file_path = Path(
        document["stored_path"]
    ).resolve()

    if not file_path.is_relative_to(user_dir):
        raise ValueError("Invalid document storage path.")

    deleted = delete_user_document(
        document_id,
        user_id
    )

    if deleted:
        file_path.unlink(missing_ok=True)

    return bool(deleted)
