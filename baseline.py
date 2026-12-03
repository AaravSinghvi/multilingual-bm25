"""An emulation of the current English-only path, for comparison.

This is NOT mem0's code and does not run spaCy. It reproduces, in plain
Python, the behaviour that mem0/utils/lemmatization.py documents and that
issue #4884 describes:

  * lowercase, split on whitespace and punctuation (the English tokenizer
    has no word segmentation for Chinese or Japanese, so an unspaced run
    stays one token)
  * drop English stop words
  * keep a token only if str.isalnum() is true. In Python that is False for
    any word containing a combining vowel sign, which is most Hindi, Thai,
    Bengali or Tamil words, so those are discarded outright
  * English lemmatisation (approximated here by a light suffix stemmer)

Swap in the real function to confirm the numbers:
    from mem0.utils.lemmatization import lemmatize_for_bm25 as english_only
"""
import unicodedata

from multilingual_bm25 import EN_STOP, stem_en


def _split(text: str) -> list[str]:
    out, buf = [], []
    for ch in text.lower():
        if ch.isspace() or unicodedata.category(ch)[0] in "PS":
            if buf:
                out.append("".join(buf))
                buf = []
        else:
            buf.append(ch)
    if buf:
        out.append("".join(buf))
    return out


def english_only(text: str) -> str:
    terms = []
    for tok in _split(text):
        if tok in EN_STOP:
            continue
        lemma = stem_en(tok) if tok.isascii() and tok.isalpha() else tok
        if lemma.isalnum():
            terms.append(lemma)
    return " ".join(terms)
