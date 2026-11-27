
from pathlib import Path

from django import forms


MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt"
}


class DocumentAnalysisForm(forms.Form):

    text = forms.CharField(
        required=False,
        max_length=100000,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 8,
                "placeholder": "Paste your text here..."
            }
        )
    )

    document = forms.FileField(
        required=False,
        widget=forms.ClearableFileInput(
            attrs={
                "class": "form-control",
                "accept": ".pdf,.docx,.txt"
            }
        )
    )

    def clean_document(self):
        file = self.cleaned_data.get("document")

        if not file:
            return file

        extension = Path(file.name).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise forms.ValidationError(
                "Only PDF, DOCX, and TXT files are supported."
            )

        if file.size > MAX_FILE_SIZE:
            raise forms.ValidationError(
                "Maximum file size is 5 MB."
            )

        if file.size == 0:
            raise forms.ValidationError(
                "The uploaded file is empty."
            )

        # Basic file signature checks.
        # These are not complete security validation.
        file.seek(0)
        header = file.read(8)
        file.seek(0)

        if extension == ".pdf" and not header.startswith(b"%PDF-"):
            raise forms.ValidationError(
                "The uploaded file is not a valid PDF."
            )

        if extension == ".docx" and not header.startswith(b"PK"):
            raise forms.ValidationError(
                "The uploaded file is not a valid DOCX."
            )

        return file

    def clean(self):
        cleaned_data = super().clean()

        text = cleaned_data.get("text")
        document = cleaned_data.get("document")

        if not text and not document:
            raise forms.ValidationError(
                "Please enter text or upload a document."
            )

        if text and document:
            raise forms.ValidationError(
                "Please use only one input method at a time."
            )

        return cleaned_data



