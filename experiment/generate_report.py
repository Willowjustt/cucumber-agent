import sys
import json
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (
    FREEZE_MANIFEST, GROUP_A_RESULTS, GROUP_B_RESULTS, GROUP_C_RESULTS,
    METRICS_JSON, REPORT_MD, ensure_dirs,
)


def cm_table(cm, classes):
    labels = list(classes) + ["__unclassified__"]
    lines = ["| 真值 \\ 预测 | " + " | ".join(labels) + " |"]
    lines.append("| " + " | ".join(["---"] * (len(labels) + 1)) + " |")
    for t in labels:
        row = [t] + [str(cm[t][p]) for p in labels]
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def generate():
    ensure_dirs()
    metrics = json.loads(METRICS_JSON.read_text(encoding="utf-8"))
    manifest = json.loads(FREEZE_MANIFEST.read_text(encoding="utf-8"))
    a_data = json.loads(GROUP_A_RESULTS.read_text(encoding="utf-8"))
    b_data = json.loads(GROUP_B_RESULTS.read_text(encoding="utf-8"))
    c_data = json.loads(GROUP_C_RESULTS.read_text(encoding="utf-8"))
    classes = metrics["classes"]
    groups = metrics["groups"]
    paired = metrics["paired_analysis"]
    usage = metrics["usage"]
    lines = []
    lines.append("# 黄瓜病害视觉识别对照实验报告")
    lines.append("")
    lines.append(f"> 生成时间：{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("")
    lines.append("## 1. 实验概述")
    lines.append("")
    lines.append(f"- **样本数量**：{metrics['sample_count']} 张（全量测试集）")
    lines.append(f"- **数据来源**：全部191张测试集")
    lines.append(f"- **A组模型**：CrossLevel480_seed44（本地PyTorch推理）")
    lines.append(f"- **B/C组模型**：{b_data['model']}（DeepSeek视觉API）")
    lines.append(f"- **B组输入**：图片 + 八类别定义")
    lines.append(f"- **C组输入**：图片 + 八类别定义 + A组全部八类概率（标注可能不准确）")
    b_fail = groups["B"]["status_counts"].get("parse_error", 0)
    c_fail = groups["C"]["status_counts"].get("parse_error", 0)
    if b_fail or c_fail:
        lines.append(f"- **解析失败**：B组{b_fail}次，C组{c_fail}次")
    lines.append("")
    lines.append("## 2. 结果汇总")
    lines.append("")
    lines.append("| 组别 | 模型 | 准确率 | Macro-F1 | 正确数/总数 |")
    lines.append("| --- | --- | --- | --- | --- |")
    for gname in ("A", "B", "C"):
        g = groups[gname]
        model = "CrossLevel480" if gname == "A" else b_data["model"]
        lines.append(f"| {gname} | {model} | {g['accuracy']:.4f} | {g['macro_f1']:.4f} | {g['correct']}/{g['total']} |")
    lines.append("")
    lines.append("## 3. 各类别指标")
    lines.append("")
    for gname in ("A", "B", "C"):
        g = groups[gname]
        lines.append(f"### {gname}组")
        lines.append("")
        lines.append("| 类别 | Precision | Recall | F1 | TP | FP | FN |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- |")
        for c in classes:
            m = g["per_class"][c]
            lines.append(f"| {c} | {m['precision']:.4f} | {m['recall']:.4f} | {m['f1']:.4f} | {m['tp']} | {m['fp']} | {m['fn']} |")
        lines.append("")
    lines.append("## 4. 混淆矩阵")
    lines.append("")
    for gname in ("A", "B", "C"):
        lines.append(f"### {gname}组")
        lines.append("")
        lines.append(cm_table(groups[gname]["confusion_matrix"], classes))
        lines.append("")
    lines.append("## 5. 配对错误分析")
    lines.append("")
    lines.append("| 分析项 | 数量 |")
    lines.append("| --- | --- |")
    lines.append(f"| A错B对（A错误但B正确） | {paired['a_wrong_b_right']} |")
    lines.append(f"| A对B错（A正确但B错误） | {paired['a_right_b_wrong']} |")
    lines.append(f"| C纠正A（A错误且C正确） | {paired['c_corrected_a']} |")
    lines.append(f"| C错分新增（A正确但C给出错误分类） | {paired['c_introduced_wrong']} |")
    lines.append(f"| C无有效结果新增（A正确但C解析失败） | {paired['c_introduced_unclassified']} |")
    lines.append(f"| C引入错误合计 | {paired['c_introduced_error']} |")
    lines.append(f"| C端到端净纠错（纠正-引入） | {paired['c_net_correction']} |")
    lines.append("")
    lines.append("## 6. 耗时与Token用量")
    lines.append("")
    a_times = [r["total_ms"] for r in a_data["results"]]
    a_pre = [r["preprocess_ms"] for r in a_data["results"]]
    a_inf = [r["inference_ms"] for r in a_data["results"]]
    lines.append("| 组别 | 总耗时(ms) | 平均耗时(ms) | 总Token |")
    lines.append("| --- | --- | --- | --- |")
    lines.append(f"| A（预处理+推理） | {sum(a_times):.1f} | {sum(a_times)/len(a_times):.1f} | - |")
    lines.append(f"| A（纯前向） | {sum(a_inf):.1f} | {sum(a_inf)/len(a_inf):.1f} | - |")
    lines.append(f"| B（API请求） | {usage['b_total_ms']:.1f} | {usage['b_avg_ms']:.1f} | {usage['b_total_tokens']} |")
    lines.append(f"| C（API请求） | {usage['c_total_ms']:.1f} | {usage['c_avg_ms']:.1f} | {usage['c_total_tokens']} |")
    lines.append("")
    total_tokens = usage["b_total_tokens"] + usage["c_total_tokens"]
    cost_off = total_tokens / 1_000_000 * 0.15
    cost_peak = total_tokens / 1_000_000 * 0.30
    lines.append(f"- B+C 总Token：{total_tokens}")
    lines.append(f"- 预估费用：非高峰约 ${cost_off:.4f}，高峰约 ${cost_peak:.4f}")
    lines.append("")
    lines.append("## 7. 逐样本结果")
    lines.append("")
    lines.append("| ID | 真值 | A预测 | A置信 | B预测 | B状态 | C预测 | C状态 |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    a_by = {r["anonymous_id"]: r for r in a_data["results"]}
    b_by = {r["anonymous_id"]: r for r in b_data["results"]}
    c_by = {r["anonymous_id"]: r for r in c_data["results"]}
    for s in manifest["samples"]:
        sid = s["anonymous_id"]
        a = a_by[sid]
        b = b_by[sid]
        c = c_by[sid]
        lines.append(
            f"| {sid} | {s['true_label']} | {a['predicted_class']} | {a['confidence']:.4f} "
            f"| {b.get('predicted_class', '')} | {b.get('status', '')} "
            f"| {c.get('predicted_class', '')} | {c.get('status', '')} |"
        )
    lines.append("")
    lines.append("## 8. 局限性说明")
    lines.append("")
    lines.append(f"- 本轮实验使用全部 **{metrics['sample_count']}张** 测试集，结果具有参考价值，但仅限单一测试集、单一提示词配置。")
    lines.append("- B/C组的提示词和配置在本轮实验中固定，未根据结果进行调整后重新评价。")
    lines.append("- B组存在解析失败（模型返回内容无法解析为JSON），实际有效分类数少于191。")
    lines.append("- C组引入A组概率作为参考后净纠错为负，说明A组错误概率可能误导视觉模型，需谨慎使用。")
    lines.append("")
    REPORT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"报告已生成 -> {REPORT_MD}")


if __name__ == "__main__":
    generate()