# Text Analysis Project

A simple Python project for analyzing text and word usage in files.

## Features

- Count total words and characters
- Count unique words
- Compute frequency of each word
- Analyze sentence structure and average lengths
- Measure lexical diversity and hapax legomena
- Show top n-grams
- Estimate readability scores
- Analyze multiple files from the command line

## Usage

Install with:

```bash
python -m pip install -e .
```

Install spaCy and the English model:

```bash
python -m pip install spacy
python -m spacy download en_core_web_sm
```

Run the CLI:

```bash
python -m textanalyzer path/to/file.txt
```

Run the classifier:

```bash
python -m textanalyzer --classify path/to/file.txt
```

Run sentence and diversity analysis:

```bash
python -m textanalyzer --sentences --diversity path/to/file.txt
```

Run n-gram analysis:

```bash
python -m textanalyzer --ngrams --ngram-size 2 path/to/file.txt
```

Run readability analysis:

```bash
python -m textanalyzer --readability path/to/file.txt
```

Run lemma analysis:

```bash
python -m textanalyzer --lemmatize path/to/file.txt
```

Run named entity recognition:

```bash
python -m textanalyzer --entities path/to/file.txt
```

Run all spaCy features together:

```bash
python -m textanalyzer --classify --lemmatize --entities path/to/file.txt
```

Or, after installation, run:

```bash
textanalyzer path/to/file.txt
```

Run all analyses at once with `--all`:

```bash
python -m textanalyzer --all path/to/file.txt
```

Output machine-readable JSON for scripting:

```bash
python -m textanalyzer --json --all path/to/file.txt
```

Run tests:

```bash
pytest
```
