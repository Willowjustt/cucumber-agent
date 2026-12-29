import json
import os

from openai import OpenAI

from app.config import LLM

client = OpenAI(base_url=LLM.base_url, api_key=LLM.api_key, timeout=LLM.timeout)

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_disease_info",
            "description": "查询黄瓜病害的资料（症状、防治等）",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "病害中文名，如 霜霉病"}
                },
                "required": ["name"],
            },
        },
    }
]

messages = [
    {
        "role": "system",
        "content": "你是黄瓜病害辅助识别助手。需要病害资料时请调用 get_disease_info，拿到资料后用中文简要回答。不调用工具也可直接回答。",
    },
    {
        "role": "user",
        "content": "我刚用图像模型识别出黄瓜可能患有霜霉病（置信度0.95），请查询病害资料并给出简要说明。",
    },
]

total_prompt = 0
total_completion = 0
rounds = 0

for round_i in range(1, LLM.max_tool_rounds + 1):
    rounds = round_i
    resp = client.chat.completions.create(
        model=LLM.model,
        messages=messages,
        tools=tools,
        max_tokens=LLM.max_tokens,
        temperature=LLM.temperature,
    )
    u = resp.usage
    total_prompt += u.prompt_tokens
    total_completion += u.completion_tokens
    print(f"--- 轮 {round_i} ---")
    print(f"finish_reason={resp.choices[0].finish_reason}")
    print(f"usage: prompt={u.prompt_tokens} completion={u.completion_tokens} total={u.total_tokens}")
    msg = resp.choices[0].message
    messages.append(msg.model_dump(exclude_none=True))
    if msg.tool_calls:
        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments)
            print(f"tool_call: {tc.function.name}({args})")
            result = {
                "name": "霜霉病",
                "symptoms": "叶片正面出现多角形黄褐色病斑，湿度大时叶背生灰黑色霉层。",
                "treatment": "选用甲霜灵·锰锌等药剂防治，加强通风降湿。",
            }
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )
    else:
        print("最终回答:", msg.content)
        break
else:
    print("达到最大轮数，强制结束")

print(f"\n=== 汇总 ===")
print(f"轮数: {rounds}")
print(f"总用量: prompt={total_prompt} completion={total_completion} total={total_prompt + total_completion}")
print(f"模型: {LLM.model}  base_url: {LLM.base_url}  thinking: {LLM.thinking}")