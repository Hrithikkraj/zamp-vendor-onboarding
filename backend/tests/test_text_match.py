from app.rules.text_match import compare_names, name_candidates, normalise_company_name


def test_suffix_variants_match():
    first = normalise_company_name("Sri Lakshmi Traders Pvt. Ltd.")
    second = normalise_company_name("SRI LAKSHMI TRADERS PRIVATE LIMITED")
    assert first == second
    assert compare_names("Sri Lakshmi Traders Pvt. Ltd.", "SRI LAKSHMI TRADERS PRIVATE LIMITED").level == "match"


def test_word_order_change_matches():
    match = compare_names("Lakshmi Trading Services", "Services Lakshmi Trading")
    assert match.level == "match"


def test_different_companies_mismatch():
    assert compare_names("Asteria Supplies", "Harbor Pine Exports").level == "mismatch"


def test_proprietorship_candidates():
    candidates = name_candidates("Sneha Rao (Prop. Saffron Bakers)")
    assert "Sneha Rao" in candidates
    assert "Saffron Bakers" in candidates
    assert compare_names("Saffron Bakers", "Sneha Rao (Prop. Saffron Bakers)").level == "match"


def test_empty_input_is_mismatch():
    assert compare_names("", "Some Company").level == "mismatch"
    assert compare_names(None, None).level == "mismatch"
