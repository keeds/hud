import pytest
from textanalyzer.analyzer import TextAnalyzer


def test_spacy_classification_available():
    if not TextAnalyzer.spacy_available():
        pytest.skip("spaCy is not installed")

    try:
        analyzer = TextAnalyzer("Hello world from spaCy.")
        results = analyzer.top_words_with_pos(5)
    except OSError as exc:
        pytest.skip(str(exc))

    assert results
    assert any(word == "hello" for word, _, _ in results)
