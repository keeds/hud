from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import ClassVar, Optional

try:
    import spacy
except ImportError:  # pragma: no cover
    spacy = None

WORD_PATTERN = re.compile(r"\b[\w']+\b")

class TextAnalyzer:
    """Analyze the word and character content of text."""

    SPACY_MODEL_NAME: ClassVar[str] = "en_core_web_sm"
    _nlp: ClassVar[Optional["spacy.language.Language"]] = None

    def __init__(self, text: str) -> None:
        self.text = text
        self.words = self._parse_words(text)
        self._spacy_doc: Optional["spacy.tokens.Doc"] = None

    SENTENCE_PATTERN: ClassVar[re.Pattern] = re.compile(r"(?<=[.!?])\s+")
    SYLLABLE_PATTERN: ClassVar[re.Pattern] = re.compile(r"[aeiouy]+", re.I)

    @staticmethod
    def _parse_words(text: str) -> list[str]:
        return [word.lower() for word in WORD_PATTERN.findall(text)]

    def total_characters(self) -> int:
        return len(self.text)

    def total_words(self) -> int:
        return len(self.words)

    def unique_words(self) -> int:
        return len(set(self.words))

    def word_frequencies(self) -> Counter[str]:
        return Counter(self.words)

    def average_sentence_length(self) -> float:
        sentences = self.sentence_count()
        return len(self.words) / sentences if sentences else 0.0

    def average_word_length(self) -> float:
        return sum(len(w) for w in self.words) / len(self.words) if self.words else 0.0

    def type_token_ratio(self) -> float:
        if not self.words:
            return 0.0
        return len(set(self.words)) / len(self.words)

    def hapax_legomena_count(self) -> int:
        freq = Counter(self.words)
        return sum(1 for count in freq.values() if count == 1)

    def sentence_count(self) -> int:
        text = self.text.strip()
        if not text:
            return 0

        sentences = [sentence.strip() for sentence in self.SENTENCE_PATTERN.split(text) if sentence.strip()]
        return len(sentences)

    def top_ngrams(self, n: int = 10, ngram_size: int = 2) -> list[tuple[str, int]]:
        if ngram_size < 1:
            raise ValueError("ngram_size must be at least 1")

        if len(self.words) < ngram_size:
            return []

        ngram_counts = Counter(
            " ".join(self.words[i : i + ngram_size])
            for i in range(len(self.words) - ngram_size + 1)
        )
        return ngram_counts.most_common(n)

    def top_bigrams(self, n: int = 10) -> list[tuple[str, int]]:
        return self.top_ngrams(n, 2)

    def syllable_count(self) -> int:
        return sum(self._count_syllables(word) for word in self.words)

    @classmethod
    def _count_syllables(cls, word: str) -> int:
        cleaned = re.sub(r"[^a-z]", "", word.lower())
        if not cleaned:
            return 0

        syllables = len(cls.SYLLABLE_PATTERN.findall(cleaned))
        if cleaned.endswith("e") and syllables > 1:
            syllables -= 1
        if syllables == 0:
            syllables = 1
        return syllables

    @classmethod
    def spacy_available(cls) -> bool:
        return spacy is not None

    @classmethod
    def _get_spacy_model(cls):
        if spacy is None:
            raise ImportError("spaCy is not installed. Install it with: pip install spacy")

        if cls._nlp is None:
            try:
                cls._nlp = spacy.load(cls.SPACY_MODEL_NAME)
            except OSError as exc:
                raise OSError(
                    f"spaCy model '{cls.SPACY_MODEL_NAME}' is not installed. "
                    "Install it with: python -m spacy download en_core_web_sm"
                ) from exc

        return cls._nlp

    def _load_spacy_doc(self) -> "spacy.tokens.Doc":
        if self._spacy_doc is None:
            self._spacy_doc = self._get_spacy_model()(self.text)
        return self._spacy_doc

    def word_pos_counts(self) -> Counter[str]:
        doc = self._load_spacy_doc()
        return Counter(token.pos_ for token in doc if token.is_alpha)

    def top_lemmas(self, n: int = 10) -> list[tuple[str, int]]:
        doc = self._load_spacy_doc()
        lemma_freq = Counter(token.lemma_.lower() for token in doc if token.is_alpha)
        return lemma_freq.most_common(n)

    def top_lemmas_with_pos(self, n: int = 10) -> list[tuple[str, str, int]]:
        doc = self._load_spacy_doc()
        lemma_freq = Counter(token.lemma_.lower() for token in doc if token.is_alpha)
        seen: set[str] = set()
        top: list[tuple[str, str, int]] = []

        for token in doc:
            lemma = token.lemma_.lower()
            if token.is_alpha and lemma not in seen:
                seen.add(lemma)
                top.append((lemma, token.pos_, lemma_freq[lemma]))
                if len(top) >= n:
                    break

        return top

    def top_entities(self, n: int = 10) -> list[tuple[str, str, int]]:
        doc = self._load_spacy_doc()
        entity_freq = Counter((ent.text, ent.label_) for ent in doc.ents)
        return [(text, label, count) for (text, label), count in entity_freq.most_common(n)]

    @classmethod
    def from_file(cls, path: str | Path) -> "TextAnalyzer":
        text = Path(path).read_text(encoding="utf-8", errors="replace")
        return cls(text)


def _flesch_reading_ease(text: str, words: list[str], syllables: int) -> float:
    """Calculate Flesch Reading Ease score. Higher is easier to read."""
    sentence_count = max(TextAnalyzer(text).sentence_count(), 1)
    word_count = max(len(words), 1)
    return 206.835 - 1.015 * (word_count / sentence_count) - 84.6 * (syllables / word_count)


def _flesch_kincaid_grade(text: str, words: list[str], syllables: int) -> float:
    """Calculate Flesch-Kincaid Grade Level."""
    sentence_count = max(TextAnalyzer(text).sentence_count(), 1)
    word_count = max(len(words), 1)
    return 0.39 * (word_count / sentence_count) + 11.8 * (syllables / word_count) - 15.59


def analyze_file(
    path: str | Path,
    lemmatize: bool = False,
    entities: bool = False,
    ngrams: bool = False,
    ngram_size: int = 2,
    readability: bool = False,
    sentences: bool = False,
    diversity: bool = False,
    top: int = 10,
) -> dict[str, object]:
    analyzer = TextAnalyzer.from_file(path)
    result = {
        "path": str(path),
        "total_characters": analyzer.total_characters(),
    }

    if lemmatize:
        result["top_lemmas"] = analyzer.top_lemmas(top)
        result["top_lemmas_with_pos"] = analyzer.top_lemmas_with_pos(top)

    if entities:
        result["top_entities"] = analyzer.top_entities(top)

    if ngrams:
        result["top_ngrams"] = analyzer.top_ngrams(top, ngram_size)

    if readability:
        total_syllables = analyzer.syllable_count()
        reading_ease = _flesch_reading_ease(analyzer.text, analyzer.words, total_syllables)
        grade = _flesch_kincaid_grade(analyzer.text, analyzer.words, total_syllables)
        result["readability_scores"] = {
            "flesch_reading_ease": round(reading_ease, 2),
            "flesch_kincaid_grade": round(grade, 2),
        }

    if sentences:
        result["sentence_count"] = analyzer.sentence_count()

    if diversity:
        unique_tokens = set(w.lower() for w in analyzer.words)
        result["type_token_ratio"] = round(len(unique_tokens) / len(analyzer.words), 4) if analyzer.words else 0.0

    return result
