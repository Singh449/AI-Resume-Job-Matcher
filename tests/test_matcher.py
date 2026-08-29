from backend.matcher import analyze_match
from backend.preprocess import clean_text


def test_clean_text_preserves_common_technology_names():
    assert clean_text("C++, C# and Python!") == "cplusplus csharp and python"


def test_analyze_match_finds_shared_and_missing_terms():
    result = analyze_match(
        "Python developer building FastAPI services and REST APIs.",
        "Python developer needed for FastAPI, REST APIs, and Docker.",
    )
    assert result["match_percent"] > 0
    assert "python" in result["matched_keywords"]
    assert "docker" in result["missing_keywords"]
