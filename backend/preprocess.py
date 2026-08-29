import re

def clean_text(text: str) -> str:
    """Normalize text while retaining common technology names."""
    text = text.lower()
    text = text.replace("c++", "cplusplus").replace("c#", "csharp")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()
