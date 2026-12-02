from app.demo_vendors import happy_vendor
from app.tax_ids import (
    gstin_check_character,
    gstin_state_code_ok,
    guess_tax_id_country,
    is_valid_ein,
    is_valid_gb_sort_code,
    is_valid_gb_vat,
    is_valid_gstin,
    is_valid_ifsc,
    is_valid_in_account_number,
    is_valid_pan,
    is_valid_us_routing,
)


def test_gstin_validator(db):
    vendor = happy_vendor(db)
    assert is_valid_gstin(vendor.tax_id)
    assert is_valid_gstin("29ABCDE9999F1Z" + gstin_check_character("29ABCDE9999F1Z"))
    assert not is_valid_gstin("29ABCDE0001F1Z0")
    assert not is_valid_gstin("not-a-gstin")
    assert gstin_state_code_ok(vendor.tax_id)
    assert not gstin_state_code_ok("999ABCDE0001F1Z" + "A")


def test_pan_validator():
    assert is_valid_pan("ABCDE1234F")
    assert is_valid_pan("ZZZZZ9999A")
    assert not is_valid_pan("ABC123456")
    assert not is_valid_pan("ABCDE12345")


def test_ein_validator():
    assert is_valid_ein("12-3456789")
    assert is_valid_ein("98-7654321")
    assert not is_valid_ein("123456789")
    assert not is_valid_ein("12-345678")


def test_gb_vat_validator():
    assert is_valid_gb_vat("GB123456789")
    assert is_valid_gb_vat("GB987654321")
    assert not is_valid_gb_vat("123456789")
    assert not is_valid_gb_vat("GB12345")


def test_ifsc_validator():
    assert is_valid_ifsc("HDFC0001234")
    assert is_valid_ifsc("ICIC0001234")
    assert not is_valid_ifsc("HDFC001234")
    assert not is_valid_ifsc("hdfc0001234")


def test_us_routing_checksum():
    assert is_valid_us_routing("111000025")
    assert not is_valid_us_routing("111000026")
    assert not is_valid_us_routing("12345")
    assert not is_valid_us_routing("abcdefghi")


def test_gb_sort_code_validator():
    assert is_valid_gb_sort_code("12-34-56")
    assert is_valid_gb_sort_code("123456")
    assert not is_valid_gb_sort_code("12-345")
    assert not is_valid_gb_sort_code("AB-CD-EF")


def test_indian_account_validator():
    assert is_valid_in_account_number("123456789")
    assert is_valid_in_account_number("123456789012345678")
    assert not is_valid_in_account_number("12345678")
    assert not is_valid_in_account_number("123456789A")


def test_guess_tax_id_country():
    assert guess_tax_id_country("29ABCDE9999F1Z" + gstin_check_character("29ABCDE9999F1Z")) == "IN"
    assert guess_tax_id_country("ABCDE1234F") == "IN"
    assert guess_tax_id_country("12-3456789") == "US"
    assert guess_tax_id_country("GB123456789") == "GB"
    assert guess_tax_id_country("unknown") is None
