from app.documents import llm_fallback
from app.documents.llm_fallback import ExtractedFields


def test_llm_present_value_is_kept(monkeypatch):
    monkeypatch.setattr(llm_fallback.llm, "is_available", lambda: True)
    monkeypatch.setattr(llm_fallback.llm, "ask", lambda *_args, **_kwargs: ExtractedFields(ifsc="HDFC0123456"))
    fields, notes = llm_fallback.fill_missing(
        "CANCELLED CHEQUE IFSC : HDFC0123456",
        "bank_proof",
        {},
    )
    assert fields["ifsc"] == "HDFC0123456"
    assert notes == []


def test_llm_ifsc_not_in_text_discarded(monkeypatch):
    monkeypatch.setattr(llm_fallback.llm, "is_available", lambda: True)
    monkeypatch.setattr(llm_fallback.llm, "ask", lambda *_args, **_kwargs: ExtractedFields(ifsc="SBIN0123456"))
    fields, notes = llm_fallback.fill_missing("CANCELLED CHEQUE IFSC : HDFC0123456", "bank_proof", {})
    assert "ifsc" not in fields
    assert any("ignored" in note for note in notes)


def test_llm_cannot_override_rule_value(monkeypatch):
    monkeypatch.setattr(llm_fallback.llm, "is_available", lambda: True)
    monkeypatch.setattr(llm_fallback.llm, "ask", lambda *_args, **_kwargs: ExtractedFields(account_number="999999999"))
    fields, notes = llm_fallback.fill_missing("ACCOUNT NUMBER : 123456789", "bank_proof", {"account_number": "123456789"})
    assert fields["account_number"] == "123456789"
    assert notes == []


def test_llm_exception_falls_back(monkeypatch):
    monkeypatch.setattr(llm_fallback.llm, "is_available", lambda: True)
    def fail(*_args, **_kwargs):
        raise llm_fallback.llm.LLMUnavailable("offline")
    monkeypatch.setattr(llm_fallback.llm, "ask", fail)
    fields, notes = llm_fallback.fill_missing("GSTIN : 29ABCDE0001F1Z9", "tax_certificate", {"tax_id": "29ABCDE0001F1Z9"})
    assert fields["tax_id"] == "29ABCDE0001F1Z9"
    assert notes == []


def test_llm_unavailable_never_calls(monkeypatch):
    monkeypatch.setattr(llm_fallback.llm, "is_available", lambda: False)
    def should_not_run(*_args, **_kwargs):
        raise AssertionError("ask called")
    monkeypatch.setattr(llm_fallback.llm, "ask", should_not_run)
    fields, notes = llm_fallback.fill_missing("CANCELLED CHEQUE", "bank_proof", {})
    assert fields == {}
    assert notes == []
