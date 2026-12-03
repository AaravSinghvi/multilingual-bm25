"""Script-aware lexical normalisation for BM25, with no model downloads.

Aimed at mem0 issue #4884: the BM25 leg of hybrid search runs every query
and memory through an English spaCy lemmatiser, so for Hindi, Chinese,
Japanese and similar text the keyword signal silently disappears.

`lemmatize_for_bm25(text) -> str` keeps the signature of the function in
mem0/utils/lemmatization.py, so it can be tried as a drop-in: it returns a
space-joined string of index terms. Routing is by Unicode script, per run
of characters, so mixed-language text ("meeting with 田中 on Friday") works.

  Latin        words, accent-folded, stop words removed, light English or
               Spanish stemming (language picked by stop-word vote)
  Devanagari   words (combining vowel signs kept), normalised, Hindi stop
               words removed, light suffix stripping
  Han / Kana   overlapping character bigrams (the standard segmentation-free
               approach for CJK retrieval)
  Hangul       syllable bigrams within each word
  Thai / Lao   character trigrams (no spaces between words)
  other        lowercased words

Standard library only.
"""
from __future__ import annotations

import math
import unicodedata
from collections import Counter

# ------------------------------------------------------------ script ranges


def script_of(ch: str) -> str:
    o = ord(ch)
    if ch.isascii():
        return "latin" if ch.isalnum() else "sep"
    if 0x0900 <= o <= 0x097F:
        return "sep" if o in (0x0964, 0x0965) else "devanagari"  # danda marks are punctuation
    if 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF or 0x3040 <= o <= 0x30FF or o == 0x3005:
        return "sep" if o in (0x30FB, 0x3000) else "cjk"
    if 0xAC00 <= o <= 0xD7AF or 0x1100 <= o <= 0x11FF:
        return "hangul"
    if 0x0E00 <= o <= 0x0EFF:
        return "thai"
    cat = unicodedata.category(ch)
    if cat[0] in "LN":
        return "latin" if "LATIN" in unicodedata.name(ch, "") else "other"
    if cat[0] == "M":
        return "mark"  # attaches to whatever run it sits in
    return "sep"


def runs(text: str):
    """Yield (script, substring) for maximal same-script runs; marks join their run."""
    cur, buf = None, []
    for ch in text:
        s = script_of(ch)
        if s == "mark":
            if buf:
                buf.append(ch)
            continue
        if s != cur:
            if buf and cur != "sep":
                yield cur, "".join(buf)
            cur, buf = s, []
        buf.append(ch)
    if buf and cur != "sep":
        yield cur, "".join(buf)


# ------------------------------------------------------------------- Latin

EN_STOP = set(
    "a an the and or but if of to in on at for with by from as is are was were be been am do does did "
    "have has had i me my we our you your he she it its they them their this that these those not no "
    "so than then too very can will just about into over after before up down out off again s t".split()
)
ES_STOP = set(
    "el la los las un una unos unas y o pero si de del a al en con por para como es son era fue ser "
    "estar esta estan soy yo mi mis tu tus su sus nos se lo le les que este estos esa ese esas "
    "no muy mas ya tambien cuando donde porque sobre entre hasta desde hay he ha han todo todos".split()
)


def fold(word: str) -> str:
    """Lowercase and strip accents: 'Música' -> 'musica'."""
    return "".join(c for c in unicodedata.normalize("NFKD", word.lower()) if unicodedata.category(c) != "Mn")


def stem_en(w: str) -> str:
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    for suf in ("ing", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3 and not w.endswith("ss"):
            w = w[: -len(suf)]
            break
    if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "lsz":  # running -> runn -> run
        w = w[:-1]
    if len(w) > 4 and w.endswith("e"):
        w = w[:-1]
    return w


ES_SUFFIXES = (
    "amientos", "imientos", "amiento", "imiento", "aciones", "acion", "mente", "ando", "iendo",
    "aron", "ieron", "aban", "ian", "amos", "emos", "imos", "ar", "er", "ir", "an", "en",
    "es", "os", "as", "o", "a", "e", "s",
)


def stem_es(w: str) -> str:
    for suf in ES_SUFFIXES:
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


def latin_terms(words: list[str]) -> list[str]:
    folded = [fold(w) for w in words]
    es_votes = sum(w in ES_STOP for w in folded) + sum(any(c in "ñáéíóú¿¡" for c in w.lower()) for w in words)
    en_votes = sum(w in EN_STOP for w in folded)
    spanish = es_votes > en_votes
    stop, stem = (ES_STOP, stem_es) if spanish else (EN_STOP, stem_en)
    return [stem(w) if w.isalpha() else w for w in folded if w not in stop and w]


# -------------------------------------------------------------- Devanagari

HI_STOP = set(
    "का की के को से में पर और है हैं था थी थे हो हूँ हूं यह वह ये वे मैं मेरा मेरी मेरे हम हमारा तुम आप "
    "एक भी तो ही कि जो ने लिए साथ बहुत या नहीं कर करता करती करते रहा रही रहे गया गई गए कुछ अपने अपनी अपना "
    "उस इस उसे उसकी उसका उनके मुझे क्या कब कहाँ कौन किस कैसे".split()
)
# light Hindi suffixes, longest first (after Ramanathan & Rao's lightweight stemmer)
HI_SUFFIXES = sorted(
    "ाएंगे ाएंगी ाऊंगा ाऊंगी ियाँ ियों ाओं ाएँ ाएं ुओं ुएं ता ती ते ना नी ने ों ें ाँ ां ियां ा ी े ो ू ु ि".split(),
    key=len,
    reverse=True,
)


def normalise_hi(w: str) -> str:
    w = unicodedata.normalize("NFC", w)
    return w.replace("़", "").replace("ँ", "ं")  # drop nukta; chandrabindu -> anusvara


def stem_hi(w: str) -> str:
    for suf in HI_SUFFIXES:
        stem = w[: -len(suf)]
        if w.endswith(suf) and len(stem) >= 2 and not stem.endswith("\u094d"):  # never cut after a virama
            return stem
    return w


HI_STOP_N = {normalise_hi(w) for w in HI_STOP}


# ------------------------------------------------------------------ n-grams


def ngrams(s: str, n: int) -> list[str]:
    return [s] if len(s) <= n else [s[i : i + n] for i in range(len(s) - n + 1)]


# --------------------------------------------------------------- public API


def lexical_terms(text: str) -> list[str]:
    """Index terms for BM25, routed by script."""
    out: list[str] = []
    latin_buf: list[str] = []

    def flush():
        if latin_buf:
            out.extend(latin_terms(latin_buf))
            latin_buf.clear()

    for script, chunk in runs(text):
        if script == "latin":
            latin_buf.append(chunk)
            continue
        flush()
        if script == "devanagari":
            w = normalise_hi(chunk)
            if w not in HI_STOP_N:
                out.append(stem_hi(w))
        elif script == "cjk":
            out.extend(ngrams(chunk, 2))
        elif script == "hangul":
            out.extend(ngrams(chunk, 2))
        elif script == "thai":
            out.extend(ngrams(chunk, 3))
        else:
            out.append(chunk.lower())
    flush()
    return out


def lemmatize_for_bm25(text: str) -> str:
    """Same signature as mem0.utils.lemmatization.lemmatize_for_bm25."""
    return " ".join(lexical_terms(text))


class BM25:
    """Okapi BM25 over pre-normalised, space-joined documents."""

    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.tf = [Counter(d.split()) for d in docs]
        self.len = [sum(t.values()) for t in self.tf]
        self.avg = (sum(self.len) / len(docs)) if docs else 0.0
        df = Counter(term for t in self.tf for term in t)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}
        self.k1, self.b = k1, b

    def scores(self, query: str) -> list[float]:
        q = [t for t in query.split() if t in self.idf]
        out = []
        for tf, dl in zip(self.tf, self.len):
            s = 0.0
            for t in q:
                f = tf.get(t, 0)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / (self.avg or 1)))
            out.append(s)
        return out
