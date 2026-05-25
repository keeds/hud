from __future__ import annotations

import argparse
from pathlib import Path
import json

from .analyzer import analyze_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze text and word usage in one or more files.")
    parser.add_argument("paths", nargs="+", help="One or more files to analyze.")
    parser.add_argument("--top", type=int, default=10, help="Number of top items to display.")
    parser.add_argument("--lemmatize", action="store_true", help="Show top lemmas and lemma POS with spaCy.")
    parser.add_argument("--entities", action="store_true", help="Show named entity recognition results using spaCy.")
    parser.add_argument("--ngrams", action="store_true", help="Show top n-grams from the text.")
    parser.add_argument("--ngram-size", type=int, default=2, help="Size of n-grams when showing n-grams.")
    parser.add_argument("--readability", action="store_true", help="Show readability scores (Flesch Reading Ease, Flesch-Kincaid Grade).")
    parser.add_argument("--sentences", action="store_true", help="Show sentence count.")
    parser.add_argument("--diversity", action="store_true", help="Show type-token ratio (vocabulary diversity).")
    parser.add_argument("--all", action="store_true", help="Enable all analysis features.")
    parser.add_argument("--json", dest="json_out", action="store_true", help="Output results as JSON for scripting.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    for file_path in args.paths:
        path = Path(file_path)
        if not path.exists():
            print(f"File not found: {path}")
            continue

        # If --all is set, enable all analysis features
        if getattr(args, "all", False):
            args.lemmatize = True
            args.entities = True
            args.ngrams = True
            args.readability = True
            args.sentences = True
            args.diversity = True

        result = analyze_file(
            path,
            lemmatize=args.lemmatize,
            entities=args.entities,
            ngrams=args.ngrams,
            ngram_size=args.ngram_size,
            readability=args.readability,
            sentences=args.sentences,
            diversity=args.diversity,
            top=args.top,
        )
        if getattr(args, "json_out", False):
            print(json.dumps(result, indent=2, ensure_ascii=False))
            continue

        print(f"\nAnalysis for {result['path']}")
        print(f"Total characters: {result['total_characters']}")

        if args.sentences:
            print(f"Sentence count: {result.get('sentence_count', 'N/A')}")

        if args.diversity:
            print(f"Type-token ratio: {result.get('type_token_ratio', 'N/A')}")

        if args.readability:
            scores = result.get("readability_scores", {})
            print("Readability scores:")
            print(f"  Flesch Reading Ease: {scores.get('flesch_reading_ease', 'N/A')}")
            print(f"  Flesch-Kincaid Grade: {scores.get('flesch_kincaid_grade', 'N/A')}")

        if args.lemmatize:
            print("Top lemmas:")
            for lemma, count in result.get("top_lemmas", []):
                print(f"  {lemma}: {count}")
            print("Top lemmas with POS:")
            for lemma, pos, count in result.get("top_lemmas_with_pos", []):
                print(f"  {lemma} ({pos}): {count}")

        if args.entities:
            print("Top entities:")
            for text, label, count in result.get("top_entities", []):
                print(f"  {text} ({label}): {count}")

        if args.ngrams:
            print(f"Top {args.ngram_size}-grams:")
            for phrase, count in result.get("top_ngrams", []):
                print(f"  {phrase}: {count}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
