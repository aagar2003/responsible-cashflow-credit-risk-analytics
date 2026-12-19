"""Methodology 5 (Section VI): Cash-flow data-source integrity and OCR/LLM extraction validation."""
import numpy as np

def evaluate_ocr_extraction_gates(y_true, y_pred, confidence, min_precision=0.95, min_recall=0.95, max_far=0.03, review_conf_threshold=0.80) -> dict:
    y_true = np.asarray(y_true, dtype=int)
    y_pred = np.asarray(y_pred, dtype=int)
    conf = np.asarray(confidence, dtype=float)

    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))

    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)
    far = fp / max(fp + tn, 1)
    hitl_queue_rate = float(np.mean(conf < review_conf_threshold))

    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "false_acceptance_rate": round(far, 4),
        "hitl_review_queue_rate": round(hitl_queue_rate, 4),
        "gates_passed": bool(precision >= min_precision and recall >= min_recall and far <= max_far),
    }
