#!/usr/bin/env python3
"""Process all .txt files in the data folder for readability and sentence analysis."""

import json
from pathlib import Path
from textanalyzer.analyzer import analyze_file

def process_all_txt_files(data_dir: str = "data", output_dir: str = "data") -> None:
    """Process all .txt files and output readability/sentence analysis as JSON."""
    data_path = Path(data_dir)
    txt_files = list(data_path.glob("*.txt"))
    
    if not txt_files:
        print(f"No .txt files found in {data_dir}")
        return
    
    for txt_file in txt_files:
        print(f"Processing: {txt_file.name}")
        
        # Get readability and sentence analysis
        results = analyze_file(
            txt_file,
            readability=True,
            sentences=True,
        )
        
        # Create output filename
        output_file = Path(output_dir) / f"{txt_file.stem}_readability.json"
        
        # Write to JSON
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"  → {output_file.name}")
        print(f"    Sentences: {results.get('sentence_count', 'N/A')}")
        scores = results.get("readability_scores", {})
        print(f"    Flesch Reading Ease: {scores.get('flesch_reading_ease', 'N/A')}")
        print(f"    Flesch-Kincaid Grade: {scores.get('flesch_kincaid_grade', 'N/A')}")
        print()

if __name__ == "__main__":
    process_all_txt_files()
