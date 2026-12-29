import sys
import json
import csv
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (
    FREEZE_MANIFEST, GROUP_A_RESULTS, GROUP_B_RESULTS, GROUP_C_RESULTS,
    METRICS_JSON, SAMPLE_CSV, CONFUSION_CSV, ensure_dirs, load_classes,
)


def load_results(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["results"]


def get_pred(r):
    p = r.get("predicted_class")
    if p is None:
        return "__unclassified__"
    return p


def accuracy(y_true, y_pred):
    if not y_true:
        return 0.0
    return sum(1 for t, p in zip(y_true, y_pred) if t == p) / len(y_true)


def per_class_metrics(y_true, y_pred, classes):
    metrics = {}
    for c in classes:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == c and p == c)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != c and p == c)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == c and p != c)
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        metrics[c] = {"precision": round(precision, 4), "recall": round(recall, 4), "f1": round(f1, 4), "tp": tp, "fp": fp, "fn": fn}
    return metrics


def macro_f1(per_class, classes):
    f1s = [per_class[c]["f1"] for c in classes]
    return round(sum(f1s) / len(f1s), 4) if f1s else 0.0


def confusion_matrix(y_true, y_pred, classes):
    labels = list(classes) + ["__unclassified__"]
    matrix = {t: {p: 0 for p in labels} for t in labels}
    for t, p in zip(y_true, y_pred):
        if t not in labels:
            t = "__unclassified__"
        if p not in labels:
            p = "__unclassified__"
        matrix[t][p] += 1
    return matrix


def count_status(results):
    counts = {}
    for r in results:
        s = r.get("status", "success")
        counts[s] = counts.get(s, 0) + 1
    return counts


def evaluate():
    ensure_dirs()
    classes_info = load_classes()
    classes = classes_info["classes"]
    manifest = json.loads(FREEZE_MANIFEST.read_text(encoding="utf-8"))
    true_labels = {s["anonymous_id"]: s["true_label"] for s in manifest["samples"]}
    ids = [s["anonymous_id"] for s in manifest["samples"]]
    a_data = json.loads(GROUP_A_RESULTS.read_text(encoding="utf-8"))
    b_data = json.loads(GROUP_B_RESULTS.read_text(encoding="utf-8"))
    c_data = json.loads(GROUP_C_RESULTS.read_text(encoding="utf-8"))
    a_by_id = {r["anonymous_id"]: r for r in a_data["results"]}
    b_by_id = {r["anonymous_id"]: r for r in b_data["results"]}
    c_by_id = {r["anonymous_id"]: r for r in c_data["results"]}
    y_true = [true_labels[i] for i in ids]
    y_a = [a_by_id[i]["predicted_class"] for i in ids]
    y_b = [get_pred(b_by_id[i]) for i in ids]
    y_c = [get_pred(c_by_id[i]) for i in ids]
    groups = {}
    for name, y_pred, results in [("A", y_a, a_data["results"]), ("B", y_b, b_data["results"]), ("C", y_c, c_data["results"])]:
        pcm = per_class_metrics(y_true, y_pred, classes)
        groups[name] = {
            "accuracy": round(accuracy(y_true, y_pred), 4),
            "macro_f1": macro_f1(pcm, classes),
            "per_class": pcm,
            "confusion_matrix": confusion_matrix(y_true, y_pred, classes),
            "status_counts": count_status(results) if name != "A" else {"success": len(results)},
            "correct": sum(1 for t, p in zip(y_true, y_pred) if t == p),
            "total": len(y_pred),
        }
    a_wrong_b_right = sum(1 for t, a, b in zip(y_true, y_a, y_b) if a != t and b == t)
    a_right_b_wrong = sum(1 for t, a, b in zip(y_true, y_a, y_b) if a == t and b != t)
    c_corrected_a = sum(1 for t, a, c in zip(y_true, y_a, y_c) if a != t and c == t)
    c_introduced_error = sum(1 for t, a, c in zip(y_true, y_a, y_c) if a == t and c != t)
    c_introduced_wrong = sum(
        1 for i in ids
        if a_by_id[i]["predicted_class"] == true_labels[i]
        and c_by_id[i].get("status") == "success"
        and c_by_id[i].get("predicted_class") != true_labels[i]
    )
    c_introduced_unclassified = sum(
        1 for i in ids
        if a_by_id[i]["predicted_class"] == true_labels[i]
        and c_by_id[i].get("status") != "success"
    )
    paired = {
        "a_wrong_b_right": a_wrong_b_right,
        "a_right_b_wrong": a_right_b_wrong,
        "c_corrected_a": c_corrected_a,
        "c_introduced_error": c_introduced_error,
        "c_introduced_wrong": c_introduced_wrong,
        "c_introduced_unclassified": c_introduced_unclassified,
        "c_net_correction": c_corrected_a - c_introduced_error,
    }
    b_tokens = sum(r.get("total_tokens", 0) for r in b_data["results"])
    c_tokens = sum(r.get("total_tokens", 0) for r in c_data["results"])
    b_time = sum(r.get("elapsed_ms", 0) for r in b_data["results"])
    c_time = sum(r.get("elapsed_ms", 0) for r in c_data["results"])
    usage = {
        "b_total_tokens": b_tokens,
        "c_total_tokens": c_tokens,
        "b_total_ms": round(b_time, 1),
        "c_total_ms": round(c_time, 1),
        "b_avg_ms": round(b_time / len(b_data["results"]), 1) if b_data["results"] else 0,
        "c_avg_ms": round(c_time / len(c_data["results"]), 1) if c_data["results"] else 0,
    }
    metrics = {
        "classes": classes,
        "sample_count": len(ids),
        "groups": groups,
        "paired_analysis": paired,
        "usage": usage,
    }
    METRICS_JSON.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(SAMPLE_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "anonymous_id", "true_label",
            "a_pred", "a_conf", "a_preprocess_ms", "a_inference_ms", "a_total_ms",
            "b_pred", "b_conf", "b_status", "b_tokens", "b_ms",
            "c_pred", "c_conf", "c_status", "c_tokens", "c_ms",
        ])
        for i in ids:
            a = a_by_id[i]
            b = b_by_id[i]
            c = c_by_id[i]
            w.writerow([
                i, true_labels[i],
                a["predicted_class"], a["confidence"], a["preprocess_ms"], a["inference_ms"], a["total_ms"],
                b.get("predicted_class", ""), b.get("confidence", ""), b.get("status", ""), b.get("total_tokens", 0), b.get("elapsed_ms", 0),
                c.get("predicted_class", ""), c.get("confidence", ""), c.get("status", ""), c.get("total_tokens", 0), c.get("elapsed_ms", 0),
            ])
    with open(CONFUSION_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        labels = list(classes) + ["__unclassified__"]
        for gname in ("A", "B", "C"):
            cm = groups[gname]["confusion_matrix"]
            w.writerow([f"=== {gname}组 混淆矩阵 ==="])
            w.writerow(["真值\\预测"] + labels)
            for t in labels:
                w.writerow([t] + [cm[t][p] for p in labels])
            w.writerow([])
    print(f"指标已保存 -> {METRICS_JSON}")
    print(f"逐样本CSV -> {SAMPLE_CSV}")
    print(f"混淆矩阵CSV -> {CONFUSION_CSV}")
    print()
    for gname in ("A", "B", "C"):
        g = groups[gname]
        print(f"{gname}组: 准确率={g['accuracy']:.4f}  Macro-F1={g['macro_f1']:.4f}  正确={g['correct']}/{g['total']}")
    print()
    print(f"配对分析: A错B对={paired['a_wrong_b_right']}  A对B错={paired['a_right_b_wrong']}  "
          f"C纠正A={paired['c_corrected_a']}  C错分新增={paired['c_introduced_wrong']}  "
          f"C无结果新增={paired['c_introduced_unclassified']}  净纠错={paired['c_net_correction']}")
    return metrics


if __name__ == "__main__":
    evaluate()