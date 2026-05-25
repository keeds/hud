import pytest
from textanalyzer.analyzer import TextAnalyzer, analyze_file


def test_spacy_top_lemmas_and_entities():
    if not TextAnalyzer.spacy_available():
        pytest.skip("spaCy is not installed")

    text = "Apple is looking at buying U.K. startup for $1 billion."
    analyzer = TextAnalyzer(text)

    lemmas = analyzer.top_lemmas(5)
    assert any(lemma == "apple" for lemma, _ in lemmas)

    lemmas_with_pos = analyzer.top_lemmas_with_pos(5)
    assert any(lemma == "apple" and pos for lemma, pos, _ in lemmas_with_pos)

    entities = analyzer.top_entities(5)
    assert any(label == "ORG" or label == "GPE" for _, label, _ in entities)


def test_analyze_file_with_spacy_flags(tmp_path):
    if not TextAnalyzer.spacy_available():
        pytest.skip("spaCy is not installed")

    sample = tmp_path / "sample.txt"
    sample.write_text("Amazon bought a startup in New York.", encoding="utf-8")

    results = analyze_file(sample, classify=True, lemmatize=True, entities=True)

    assert "top_words_with_pos" in results
    assert "top_lemmas" in results
    assert "top_entities" in results
    assert results["top_entities"]
