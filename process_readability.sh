#!/bin/bash
# Process all .txt files in the data folder for readability and sentence analysis

DATA_DIR="data"

for txt_file in "$DATA_DIR"/*.txt; do
    [ -f "$txt_file" ] || continue
    
    stem=$(basename "$txt_file" .txt)
    output="$DATA_DIR/${stem}_readability.json"
    
    echo "Processing: $txt_file"
    
    .venv/bin/python -m textanalyzer --readability --sentences --json "$txt_file" > "$output"
    
    echo "  → $output"
done

echo "Done."
