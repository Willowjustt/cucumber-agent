SCHEMA = {
    "type": "function",
    "function": {
        "name": "image_classify",
        "description": "对上传的黄瓜图片进行病害分类识别，返回Top-3候选病害及置信度。由系统在用户上传图片后自动调用一次。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}


def execute(predictor, image_path):
    result = predictor.predict(image_path, topk=3)
    return {
        "label": result["label"],
        "confidence": result["confidence"],
        "topk": result["topk"],
    }