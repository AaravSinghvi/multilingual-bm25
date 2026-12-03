"""Compare the English-only lexical path with the script-aware one.

All 50 memories go into ONE store (a multilingual user), and each query is
scored against all of them using BM25 alone, which isolates the keyword leg
of hybrid search. Writes results.md next to this file.

  python benchmark.py
"""
from pathlib import Path

from baseline import english_only
from data import MEMORIES, NAMES, QUERIES
from multilingual_bm25 import BM25, lemmatize_for_bm25


def evaluate(normalise):
    docs, offset = [], {}
    for lang, mems in MEMORIES.items():
        offset[lang] = len(docs)
        docs += mems
    index = BM25([normalise(d) for d in docs])
    out = {}
    for lang, qs in QUERIES.items():
        signal = hit1 = hit3 = 0
        rr = 0.0
        for q, gold in qs:
            scores = index.scores(normalise(q))
            g = offset[lang] + gold
            if scores[g] > 0:
                signal += 1
                # rank with ties counted against us
                rank = 1 + sum(s >= scores[g] for i, s in enumerate(scores) if i != g)
                hit1 += rank == 1
                hit3 += rank <= 3
                rr += 1 / rank
        n = len(qs)
        out[lang] = dict(signal=signal / n, hit1=hit1 / n, hit3=hit3 / n, mrr=rr / n)
    return out


def main():
    base, new = evaluate(english_only), evaluate(lemmatize_for_bm25)
    lines = [
        "# BM25 keyword leg: English-only vs script-aware normalisation",
        "",
        f"{sum(map(len, MEMORIES.values()))} memories in one store, {sum(map(len, QUERIES.values()))} queries, BM25 only.",
        "'Signal' is the share of queries where the correct memory gets any BM25 score at all;",
        "without it the keyword leg contributes nothing and hybrid search falls back to vectors alone.",
        "",
        "| Language | Signal: before | after | Hit@1: before | after | MRR: before | after |",
        "|---|---|---|---|---|---|---|",
    ]
    for lang in MEMORIES:
        b, n = base[lang], new[lang]
        lines.append(
            f"| {NAMES[lang]} | {b['signal']:.0%} | {n['signal']:.0%} | {b['hit1']:.0%} | {n['hit1']:.0%} | {b['mrr']:.2f} | {n['mrr']:.2f} |"
        )
    lines += [
        "",
        "'Before' is a plain-Python emulation of the English-only path (see baseline.py), not mem0's spaCy pipeline.",
        "",
        "## What the normaliser emits",
        "",
        "| Input | English-only | Script-aware |",
        "|---|---|---|",
    ]
    for s in [
        "User is attending meetings in Boston",
        "¿Dónde trabajan sus hermanas?",
        "उनकी बहनें कहाँ हैं, क्या कोई डॉक्टर है?",
        "用户喜欢吃四川火锅",
        "寿司が好きです",
        "Lunch with 田中さん on Friday",
    ]:
        lines.append(f"| {s} | `{english_only(s) or '(nothing)'}` | `{lemmatize_for_bm25(s)}` |")
    text = "\n".join(lines) + "\n"
    (Path(__file__).parent / "results.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
