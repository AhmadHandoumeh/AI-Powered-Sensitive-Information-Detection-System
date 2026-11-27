
from django.shortcuts import render

from .forms import DocumentAnalysisForm
from .services.document_extractor import (
    extract_text,
    DocumentExtractionError
)

from .services.detection_handler import (
    highlight
)

from .services.sensitive_detector import (
    detect_sensitive_information
)


MAX_EXTRACTED_CHARACTERS = 100000


def home(request):
    form = DocumentAnalysisForm(
        request.POST or None,
        request.FILES or None
    )

    if request.method == "POST" and form.is_valid():

        text = form.cleaned_data.get("text")
        document = form.cleaned_data.get("document")

        if document:
            try:
                text = extract_text(document)

            except DocumentExtractionError as exc:
                form.add_error("document", str(exc))

                return render(
                    request,
                    "detection/home.html",
                    {"form": form}
                )

        if not text or not text.strip():
            form.add_error(
                None,
                "No readable text was found."
            )

        elif len(text) > MAX_EXTRACTED_CHARACTERS:
            form.add_error(
                None,
                "Extracted text exceeds 100,000 characters."
            )

        else:
            detections = detect_sensitive_information(text)
            return render(
                request,
                "detection/results.html",
                {
                    "text": text,
                    "detections": detections,
                    "highlighted_segments": highlight(text, detections),
                    "total_detections": len(detections),
                    "entities": [],
                    "character_count": len(text),
                    "source": (
                        document.name
                        if document
                        else "Text Input"
                    
                    )
                }
            )

    return render(
        request,
        "detection/home.html",
        {"form": form}
    )
