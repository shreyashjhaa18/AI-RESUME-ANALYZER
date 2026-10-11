from src.text_matcher import calculate_similarity_score, clean_text, get_similarity_label


def test_identical_texts_score_100():
    text = "python developer with machine learning and sql experience"
    assert calculate_similarity_score(text, text) == 100.0


def test_similar_texts_score_higher_than_unrelated_texts():
    job = "looking for python developer with sql and pandas skills"
    similar = "python developer who knows sql and pandas"
    unrelated = "experienced chef who bakes bread and pastries"
    assert calculate_similarity_score(similar, job) > calculate_similarity_score(unrelated, job)


def test_score_is_always_between_0_and_100():
    score = calculate_similarity_score("python sql", "python java html")
    assert 0.0 <= score <= 100.0


def test_empty_inputs_return_zero():
    assert calculate_similarity_score("", "python developer") == 0.0
    assert calculate_similarity_score("python developer", "") == 0.0
    assert calculate_similarity_score("   ", "   ") == 0.0
    assert calculate_similarity_score(None, None) == 0.0


def test_text_with_only_stop_words_returns_zero():
    assert calculate_similarity_score("the and of to", "is it a the") == 0.0


def test_no_shared_words_score_zero():
    assert calculate_similarity_score("python sql", "baking bread") == 0.0


def test_clean_text_lowercases_and_removes_punctuation():
    assert clean_text("Python,  SQL!!") == "python sql"
    assert clean_text("C++ and C#") == "c++ and c#"


def test_labels():
    assert get_similarity_label(80) == "Strong wording overlap"
    assert get_similarity_label(30) == "Moderate wording overlap"
    assert get_similarity_label(5) == "Low wording overlap"
