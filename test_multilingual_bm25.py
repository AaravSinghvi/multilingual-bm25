from baseline import english_only
from benchmark import evaluate
from multilingual_bm25 import BM25, lemmatize_for_bm25, lexical_terms, runs, stem_en, stem_es, stem_hi


def test_english_inflections_meet():
    assert stem_en("attending") == stem_en("attends") == stem_en("attend")
    assert stem_en("running") == stem_en("runs") == "run"
    assert stem_en("conferences") == stem_en("conference")
    assert "the" not in lexical_terms("the user is attending the meeting")


def test_spanish_plurals_and_accents():
    assert lexical_terms("¿Dónde trabajan sus hermanas?") == lexical_terms("donde trabaja su hermana")
    assert stem_es("guitarras") == stem_es("guitarra")


def test_hindi_words_survive_and_inflections_meet():
    # str.isalnum() is False for words with vowel signs: the filter that erases Hindi today
    assert not "किताब".isalnum()
    assert english_only("उपयोगकर्ता की बहन मुंबई में डॉक्टर है") == "बहन"  # every word with a vowel sign is gone
    assert not lexical_terms("उपयोगकर्ता")[0].endswith("\u094d")  # no stem ends on a bare virama
    assert stem_hi("किताबें") == stem_hi("किताब") == "किताब"
    assert stem_hi("बहनें") == stem_hi("बहन")
    terms = lexical_terms("उपयोगकर्ता की बहन मुंबई में डॉक्टर है")
    assert "डॉक्टर" in terms and "की" not in terms and "है" not in terms


def test_cjk_bigrams_and_mixed_script():
    assert lexical_terms("火锅") == ["火锅"]
    assert lexical_terms("四川火锅") == ["四川", "川火", "火锅"]
    assert [s for s, _ in runs("Lunch with 田中さん on Friday")] == ["latin", "latin", "cjk", "latin", "latin"]
    assert lexical_terms("Lunch with 田中さん on Friday") == ["lunch", "田中", "中さ", "さん", "friday"]


def test_signature_and_empty_input():
    assert lemmatize_for_bm25("") == ""
    assert isinstance(lemmatize_for_bm25("hello 世界"), str)
    assert lemmatize_for_bm25("?!。、") == ""


def test_bm25_ranks_matching_doc_first():
    docs = [lemmatize_for_bm25(d) for d in ["用户喜欢吃四川火锅", "用户每天早上在公园跑步", "User likes hiking"]]
    s = BM25(docs).scores(lemmatize_for_bm25("火锅"))
    assert s[0] > 0 and s[1] == 0 and s[2] == 0


def test_benchmark_no_english_regression_and_recovers_signal():
    base, new = evaluate(english_only), evaluate(lemmatize_for_bm25)
    assert new["en"]["hit1"] >= base["en"]["hit1"]
    for lang in ("hi", "zh", "ja"):
        assert base[lang]["signal"] == 0 and new[lang]["signal"] == 1
