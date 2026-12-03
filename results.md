# BM25 keyword leg: English-only vs script-aware normalisation

50 memories in one store, 40 queries, BM25 only.
'Signal' is the share of queries where the correct memory gets any BM25 score at all;
without it the keyword leg contributes nothing and hybrid search falls back to vectors alone.

| Language | Signal: before | after | Hit@1: before | after | MRR: before | after |
|---|---|---|---|---|---|---|
| English | 100% | 100% | 100% | 100% | 1.00 | 1.00 |
| Spanish | 88% | 100% | 88% | 100% | 0.88 | 1.00 |
| Hindi | 0% | 100% | 0% | 100% | 0.00 | 1.00 |
| Chinese | 0% | 100% | 0% | 100% | 0.00 | 1.00 |
| Japanese | 0% | 100% | 0% | 75% | 0.00 | 0.88 |

'Before' is a plain-Python emulation of the English-only path (see baseline.py), not mem0's spaCy pipeline.

## What the normaliser emits

| Input | English-only | Script-aware |
|---|---|---|
| User is attending meetings in Boston | `user attend meeting boston` | `user attend meeting boston` |
| ¿Dónde trabajan sus hermanas? | `dónde trabajan sus hermana` | `trabaj herman` |
| उनकी बहनें कहाँ हैं, क्या कोई डॉक्टर है? | `(nothing)` | `उनक बहन कोई डॉक्टर` |
| 用户喜欢吃四川火锅 | `用户喜欢吃四川火锅` | `用户 户喜 喜欢 欢吃 吃四 四川 川火 火锅` |
| 寿司が好きです | `寿司が好きです` | `寿司 司が が好 好き きで です` |
| Lunch with 田中さん on Friday | `lunch 田中さん friday` | `lunch 田中 中さ さん friday` |
