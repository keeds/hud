from pathlib import Path

import pytest

from textanalyzer.analyzer import TextAnalyzer, analyze_file


def test_text_analyzer_counts():
    text = "Hello world! Hello, Python."
    analyzer = TextAnalyzer(text)

    assert analyzer.total_words() == 4
    assert analyzer.unique_words() == 3
    assert analyzer.total_characters() == len(text)
    assert analyzer.word_frequencies()["hello"] == 2
    assert analyzer.word_frequencies()["world"] == 1
    assert analyzer.word_frequencies()["python"] == 1


def test_analyzer_from_file(tmp_path: Path):
    sample = tmp_path / "sample.txt"
    sample.write_text("One two three two.", encoding="utf-8")

    analyzer = TextAnalyzer.from_file(sample)

    assert analyzer.total_words() == 4
    assert analyzer.unique_words() == 3
    assert analyzer.word_frequencies()["two"] == 2


def test_text_analyzer_sentence_and_diversity_metrics():
    text = "Hello world! This is a test. Hello again."
    analyzer = TextAnalyzer(text)

    assert analyzer.sentence_count() == 3
    assert analyzer.average_sentence_length() == pytest.approx(2.67, rel=1e-2)
    assert analyzer.average_word_length() == pytest.approx(3.875)
    assert analyzer.top_bigrams(2) == [("hello world", 1), ("world this", 1)]
    assert analyzer.type_token_ratio() == pytest.approx(7 / 8)
    assert analyzer.hapax_legomena_count() == 6


def test_analyze_file_with_new_flags(tmp_path: Path):
    sample = tmp_path / "sample.txt"
    sample.write_text("Hello world. Hello again.", encoding="utf-8")

    results = analyze_file(
        sample,
        sentences=True,
        diversity=True,
        ngrams=True,
        ngram_size=2,
        readability=True,
    )

    assert results["sentence_count"] == 2
    assert results["type_token_ratio"] == pytest.approx(3 / 4)
    assert results["top_ngrams"][:2] == [("hello world", 1), ("world hello", 1)]
    assert ("hello again", 1) in results["top_ngrams"]
    assert "flesch_reading_ease" in results["readability_scores"]
    assert "flesch_kincaid_grade" in results["readability_scores"]
