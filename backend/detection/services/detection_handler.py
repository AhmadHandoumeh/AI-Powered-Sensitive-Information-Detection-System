def highlight(text, entities):
    segments = []
    last_end = 0

    entities = sorted(
        entities,
        key=lambda entity: entity["start"]
    )

    for entity in entities:
        start = entity["start"]
        end = entity["end"]

        # Skip invalid or overlapping entities
        if not (last_end <= start < end <= len(text)):
            continue

        # Add normal text
        if start > last_end:
            segments.append({
                "text": text[last_end:start],
                "sensitive": False
            })

        # Add sensitive text
        segments.append({
            "text": text[start:end],
            "sensitive": True,
            "label": entity["label"],
            "score": entity["score"]
        })

        last_end = end

    # Add remaining text
    if last_end < len(text):
        segments.append({
            "text": text[last_end:],
            "sensitive": False
        })

    return segments

