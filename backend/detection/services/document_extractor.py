from pathlib import Path
from io import BytesIO

import pymupdf
from docx import Document


class DocumentExtractionError(Exception):
    pass


def extract_pdf(file):
    try:
        pdf_bytes = file.read()

        with pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as document:
            if document.needs_pass:
                raise DocumentExtractionError(
                    "Password-protected PDFs are not supported."
                )

            return "\n".join(
                page.get_text("text")
                for page in document
            )

    except DocumentExtractionError:
        raise
    except Exception as exc:
        raise DocumentExtractionError(
            "Unable to extract text from this PDF."
        ) from exc


def extract_docx(file):
    try:
        document = Document(BytesIO(file.read()))

        paragraphs = [
            p.text for p in document.paragraphs
        ]

        for table in document.tables:
            for row in table.rows:
                paragraphs.append(
                    " | ".join(cell.text for cell in row.cells)
                )

        return "\n".join(paragraphs)

    except Exception as exc:
        raise DocumentExtractionError(
            "Unable to extract text from this DOCX."
        ) from exc



def extract_txt(file):
    try:
        
        return file.read().decode("utf-8-sig")

    except UnicodeDecodeError as exc:
        raise DocumentExtractionError(
            "TXT files must use UTF-8 encoding."
        ) from exc


def extract_text(file):
    extension = Path(file.name).suffix.lower()

    file.seek(0)

    if extension == ".pdf":
        return extract_pdf(file)

    if extension == ".docx":
        return extract_docx(file)

    if extension == ".txt":
        return extract_txt(file)

    raise DocumentExtractionError(
        "Unsupported file format."
    )
