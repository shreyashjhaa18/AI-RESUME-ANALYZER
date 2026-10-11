from src.skills_extractor import compare_skills, extract_skills, get_category_breakdown


def test_finds_skills_case_insensitively():
    found = extract_skills("I know PYTHON, Sql and NumPy.")
    assert {"Python", "SQL", "NumPy"} <= found


def test_java_does_not_match_inside_javascript():
    assert extract_skills("I build websites with JavaScript") == {"JavaScript"}


def test_git_does_not_match_inside_github():
    found = extract_skills("My code is on GitHub")
    assert "GitHub" in found
    assert "Git" not in found


def test_cpp_is_detected():
    assert "C++" in extract_skills("Wrote programs in C++, mostly.")


def test_alias_and_hyphen_variants():
    assert "scikit-learn" in extract_skills("used sklearn for models")
    assert "scikit-learn" in extract_skills("used scikit learn for models")
    assert "OOP" in extract_skills("object-oriented design")


def test_skill_inside_longer_word_is_ignored():
    assert "SQL" not in extract_skills("I like NoSQL databases")
    assert "Python" not in extract_skills("pythonic style")


def test_empty_text_returns_empty_set():
    assert extract_skills("") == set()
    assert extract_skills(None) == set()


def test_custom_dictionary_is_supported():
    custom = {"Cooking": {"Baking": ["baking", "bake"]}}
    assert extract_skills("I love baking", custom) == {"Baking"}


def test_compare_skills_matched_missing_additional():
    result = compare_skills({"Python", "Git", "HTML"}, {"Python", "SQL", "Git"})
    assert result["matched"] == ["Git", "Python"]
    assert result["missing"] == ["SQL"]
    assert result["additional"] == ["HTML"]
    assert result["required_count"] == 3
    assert result["coverage_percent"] == 66.7


def test_compare_with_no_required_skills():
    result = compare_skills({"Python"}, set())
    assert result["required_count"] == 0
    assert result["coverage_percent"] == 0.0


def test_category_breakdown_counts():
    rows = get_category_breakdown(["Python"], ["SQL", "Git"])
    by_name = {row["category"]: row for row in rows}
    assert by_name["Programming"] == {"category": "Programming", "matched": 1, "missing": 1}
    assert by_name["Web & Tools"]["missing"] == 1
