import sys
import os
import json
import time
import hashlib
import base64
import re
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (
    DATASET_BASE, FREEZE_MANIFEST, GROUP_A_RESULTS,
    GROUP_B_RESULTS, GROUP_C_RESULTS, CACHE_DIR,
    EXP, load_api_key, load_classes, ensure_dirs,
)
from prompts import build_system_prompt, build_b_user_text, build_c_user_text


from openai import OpenAI


def encode_image(path):
    data = path.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    b64 = base64.b64encode(data).decode()
    ext = path.suffix.lower()
    mime = {"png": "image/png", "gif": "image/gif", "webp": "image/webp"}.get(ext, "image/jpeg")
    return sha, b64, mime


def parse_json_response(text):
    text = (text or "").strip()
    if not text:
        return None, "empty response"
    try:
        return json.loads(text), None
    except json.JSONDecodeError:
        pass
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if m:
        try:
            return json.loads(m.group(1)), None
        except json.JSONDecodeError:
            pass
    m = re.search(r"```(?:json)?\s*(\{.*)", text, re.DOTALL)
    if m:
        fragment = m.group(1)
        for i in range(len(fragment) - 1, -1, -1):
            if fragment[i] == "}":
                try:
                    return json.loads(fragment[: i + 1]), None
                except json.JSONDecodeError:
                    continue
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(text[start : end + 1]), None
        except json.JSONDecodeError:
            pass
    return None, text


def get_cache_path(image_sha, group, model, prompt_hash):
    key = f"{image_sha}_{group}_{model}_{prompt_hash}"
    return CACHE_DIR / f"{key}.json"


def call_api(client, system_prompt, user_text, image_b64, mime):
    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{image_b64}"}},
                {"type": "text", "text": user_text},
            ],
        },
    ]
    resp = client.chat.completions.create(
        model=EXP.model,
        messages=messages,
        max_tokens=EXP.max_tokens,
        temperature=EXP.temperature,
    )
    return resp


def run_single(client, system_prompt, user_text, image_path, group, classes):
    image_sha, image_b64, mime = encode_image(image_path)
    prompt_hash = hashlib.sha256((system_prompt + user_text).encode("utf-8")).hexdigest()[:16]
    cache_file = get_cache_path(image_sha, group, EXP.model, prompt_hash)
    if cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8")), True
    last_error = None
    for attempt in range(1, EXP.max_retries + 2):
        try:
            t0 = time.perf_counter()
            resp = call_api(client, system_prompt, user_text, image_b64, mime)
            elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
            raw_text = resp.choices[0].message.content or ""
            parsed, parse_error = parse_json_response(raw_text)
            usage = resp.usage
            result = {
                "group": group,
                "model": EXP.model,
                "image_sha256": image_sha,
                "request_id": resp.id,
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "total_tokens": usage.total_tokens,
                "elapsed_ms": elapsed_ms,
                "raw_response": raw_text,
                "attempt": attempt,
            }
            if parsed is None:
                result.update({
                    "status": "parse_error",
                    "predicted_class": None,
                    "confidence": None,
                    "reasoning": None,
                    "error": f"JSON解析失败: {parse_error[:200] if parse_error else ''}",
                })
            else:
                pred = parsed.get("predicted_class", "")
                if pred not in classes:
                    result.update({
                        "status": "invalid_class",
                        "predicted_class": pred,
                        "confidence": parsed.get("confidence"),
                        "reasoning": parsed.get("reasoning"),
                        "error": f"类别不在8类中: {pred}",
                    })
                else:
                    result.update({
                        "status": "success",
                        "predicted_class": pred,
                        "confidence": parsed.get("confidence"),
                        "reasoning": parsed.get("reasoning"),
                        "error": None,
                    })
            cache_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
            return result, False
        except Exception as e:
            last_error = str(e)
            if attempt <= EXP.max_retries:
                time.sleep(2 ** attempt)
    result = {
        "group": group,
        "model": EXP.model,
        "image_sha256": image_sha,
        "request_id": None,
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
        "elapsed_ms": 0,
        "raw_response": None,
        "status": "api_error",
        "predicted_class": None,
        "confidence": None,
        "reasoning": None,
        "error": last_error,
    }
    cache_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result, False


def run_group(group, limit=None):
    ensure_dirs()
    manifest = json.loads(FREEZE_MANIFEST.read_text(encoding="utf-8"))
    samples = manifest["samples"]
    classes_info = load_classes()
    classes = classes_info["classes"]
    a_results = None
    if group == "C":
        a_data = json.loads(GROUP_A_RESULTS.read_text(encoding="utf-8"))
        a_results = {r["anonymous_id"]: r for r in a_data["results"]}
    client = OpenAI(base_url=EXP.base_url, api_key=load_api_key(), timeout=EXP.timeout)
    system_prompt = build_system_prompt()
    if limit:
        samples = samples[:limit]
    results = []
    cached_count = 0
    print(f"{group}组 API调用：{len(samples)} 个样本（模型={EXP.model}）")
    for s in samples:
        img_path = DATASET_BASE / s["relative_path"]
        if group == "B":
            user_text = build_b_user_text()
        else:
            a_r = a_results[s["anonymous_id"]]
            a_probs = [{"label": k, "probability": v} for k, v in a_r["probabilities"].items()]
            user_text = build_c_user_text(a_probs)
        result, from_cache = run_single(client, system_prompt, user_text, img_path, group, classes)
        result["anonymous_id"] = s["anonymous_id"]
        result["true_label"] = s["true_label"]
        if from_cache:
            cached_count += 1
        results.append(result)
        status_icon = {"success": "✓", "parse_error": "?", "invalid_class": "?", "api_error": "✗"}.get(result["status"], "?")
        correct = "✓" if result["predicted_class"] == s["true_label"] else "✗"
        cache_tag = "(缓存)" if from_cache else ""
        print(
            f"  {s['anonymous_id']}  真值={s['true_label']:<20s}  "
            f"预测={str(result['predicted_class']):<20s}  "
            f"状态={result['status']:<14s}  {status_icon}{correct}  "
            f"token={result['total_tokens']}  耗时={result['elapsed_ms']:.0f}ms  {cache_tag}"
        )
    output_path = GROUP_B_RESULTS if group == "B" else GROUP_C_RESULTS
    output = {
        "group": group,
        "model": EXP.model,
        "total": len(results),
        "cached": cached_count,
        "results": results,
    }
    output_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    success_count = sum(1 for r in results if r["status"] == "success")
    correct_count = sum(1 for r in results if r["predicted_class"] == r["true_label"])
    total_tokens = sum(r["total_tokens"] for r in results)
    print(f"\n{group}组完成：{success_count}/{len(results)} 成功，{correct_count}/{len(results)} 正确，总token={total_tokens}")
    print(f"结果已保存 -> {output_path}")
    return results


def main():
    parser = argparse.ArgumentParser(description="B/C组 DeepSeek 视觉API调用")
    parser.add_argument("--group", choices=["B", "C", "both"], default="both")
    parser.add_argument("--verify", action="store_true", help="仅用1张图验证接口")
    args = parser.parse_args()
    limit = 1 if args.verify else None
    if args.group in ("B", "both"):
        run_group("B", limit=limit)
    if args.group in ("C", "both"):
        run_group("C", limit=limit)


if __name__ == "__main__":
    main()