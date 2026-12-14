import zipfile
from pathlib import Path
from pypdf import PdfReader

from backend.cognitive.llm_adapter import OptionalGeminiAdapter
from research.datasets.preprocess_and_validate import validate_datasets


def test_optional_gemini_adapter_deterministic_fallback(monkeypatch):
    monkeypatch.setenv("ENABLE_EXTERNAL_LLM", "false")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    adapter = OptionalGeminiAdapter()
    res = adapter.explain({"selected_decision": "Plan A", "expected_utility": 0.81, "confidence": 0.85})
    assert res["used_external_llm"] is False
    assert res["provider"] == "deterministic_local_fallback"
    assert "Plan A" in res["summary"]


def test_reproducible_dataset_and_knowledge_base_valid():
    summary = validate_datasets()
    assert summary["status"] == "valid"
    assert summary["knowledge_base_entries"] >= 4
    assert summary["benchmark_scenarios"] >= 2


def test_final_delivery_pdfs_and_source_zip_integrity():
    fd = Path("FINAL_DELIVERY")
    assert fd.exists()
    for pdf_name in [
        "MINDTRACE_Final_Technical_Report.pdf",
        "MINDTRACE_User_Guide.pdf",
        "MINDTRACE_Developer_Guide.pdf",
        "MINDTRACE_Testing_and_Evaluation_Report.pdf",
    ]:
        reader = PdfReader(str(fd / pdf_name))
        assert len(reader.pages) >= 1
        assert len((reader.pages[0].extract_text() or "").strip()) > 20

    with zipfile.ZipFile(fd / "MINDTRACE_Source_Code.zip", "r") as zf:
        names = zf.namelist()
        assert len(names) > 50
        assert not any(n.endswith(".env") or n.endswith(".db") or ".venv/" in n or "node_modules/" in n for n in names)
