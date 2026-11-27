
import os
from functools import lru_cache
import torch
from transformers import pipeline
from dotenv import load_dotenv

load_dotenv()



MODEL_ID = "AhmadHa01/distilbert-pii-detector"


@lru_cache(maxsize=1)
def get_detector():
    return pipeline(
        task="token-classification",
        model=MODEL_ID,
        tokenizer=MODEL_ID,
        aggregation_strategy="simple",
        device=0 if torch.cuda.is_available() else -1,
        token=os.getenv("HF_TOKEN") or None,
    )


def detect_sensitive_information(text):
    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    if not text.strip():
        return []

    detector = get_detector()

    # Basic inference; longer documents need
    # overlapping-window processing.
    predictions = detector(
        text)

    return [
        {
            "text": text[item["start"]:item["end"]],
            "label": item["entity_group"],
            "score": float(item["score"]),
            "start": item["start"],
            "end": item["end"],
        }
        for item in predictions
    ]


