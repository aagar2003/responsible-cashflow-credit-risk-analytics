from src.m5_source_integrity_ocr import evaluate_ocr_extraction_gates

def test_ocr_gates_perfect():
    res = evaluate_ocr_extraction_gates([1, 0, 1, 0], [1, 0, 1, 0], [0.99, 0.98, 0.95, 0.70])
    assert res["gates_passed"] is True
    assert res["hitl_review_queue_rate"] == 0.25
