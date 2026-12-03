# Script-aware BM25 normalisation for mem0 (issue #4884)

mem0's hybrid search lemmatises every query and memory with an English spaCy
model before BM25. For Hindi, Chinese, Japanese and similar text the keyword
signal disappears without an error (mem0ai/mem0#4884).

`multilingual_bm25.lemmatize_for_bm25(text) -> str` has the same signature as
the function in `mem0/utils/lemmatization.py` and routes each run of text by
Unicode script: stemming for English and Spanish, light suffix stripping for
Hindi, character bigrams for Chinese, Japanese and Korean, trigrams for Thai.
Standard library only, so it adds no model downloads.

## One extra root cause

The current function keeps a lemma only if `lemma.isalnum()`. In Python that
is `False` for any word containing a combining vowel sign, so most Hindi
words (and Thai, Bengali, Tamil) are dropped before BM25 ever sees them:

    >>> "किताब".isalnum()
    False

## Run

    python benchmark.py     # writes results.md
    python -m pytest -q

## Results (see results.md)

50 hand-written memories in five languages in one store, 40 queries, BM25 only.

| Language | Correct memory gets a BM25 score: before | after | Hit@1 before | after |
|---|---|---|---|---|
| English | 100% | 100% | 100% | 100% |
| Spanish | 88% | 100% | 88% | 100% |
| Hindi | 0% | 100% | 0% | 100% |
| Chinese | 0% | 100% | 0% | 100% |
| Japanese | 0% | 100% | 0% | 75% |

## Limits

- "Before" is a plain-Python emulation of the English-only path
  (`baseline.py`), not mem0's spaCy pipeline. Import the real function there
  to confirm the numbers before quoting them.
- The benchmark is small (8 queries per language) and written by the author;
  it shows the failure mode and the fix, not production accuracy.
- Bigrams are a segmentation-free baseline; a real tokenizer for Japanese
  or Chinese would rank better. Stemmers are deliberately light.
- Entity extraction, the other half of the issue, is not addressed.
- Existing stores would need `text_lemmatized` re-computed.
