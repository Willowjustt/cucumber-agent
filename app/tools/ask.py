SCHEMA = {
    "type": "function",
    "function": {
        "name": "ask_user",
        "description": "向用户提出一个澄清问题。仅当图片特征不足以区分相似病害、需要用户补充现场观察信息时使用。每次只问一个问题。",
        "parameters": {
            "type": "object",
            "properties": {
                "question": {"type": "string", "description": "简短的澄清问题，涉及用户可现场观察的特征（如：病斑颜色、形状、分布位置、叶背是否有霉层）"}
            },
            "required": ["question"],
        },
    },
}


def execute(args):
    return {"ask": args.get("question", "请补充更多信息。")}