from pathlib import Path

from textanalyzer.analyzer import TextAnalyzer


def test_analyzer_from_file_non_utf8(tmp_path: Path):
    sample = tmp_path / "sample-iso.txt"
    sample.write_bytes(b"Hello world! \xd5\xd5\n")

    analyzer = TextAnalyzer.from_file(sample)

    assert analyzer.total_words() == 2
    assert analyzer.unique_words() == 2
    assert analyzer.word_frequencies()["hello"] == 1
    assert analyzer.word_frequencies()["world"] == 1
