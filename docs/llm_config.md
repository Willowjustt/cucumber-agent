# 大模型接入配置说明（提交版 2026-11-08）

当前应用已实现问答与工具调用。实际配置以 `app/config.py` 与 `app/chat.py` 为准，本文件不表示重新进行了在线模型可用性验证。

| 项目 | 当前代码配置 |
|---|---|
| base_url | https://api.deepseek.com |
| 模型 ID | deepseek-flash |
| 请求方式 | OpenAI SDK 的 chat.completions.create |
| 最大输出 Token | 1024 |
| 工具循环上限 | 3 轮 |
| 请求超时 | 30 秒 |
| temperature | 0.3 |

密钥优先读取进程环境变量 `DEEPSEEK_API_KEY`，没有时读取项目根目录 `.env`。提交的 `.env.example` 只有占位内容，真实密钥需运行者自行设置，不能上传到仓库或公开包中。

`thinking=False` 和 `max_retries=2` 存在于配置类，但当前 chat.py 未将这两个字段显式传入请求/客户端，不能仅凭配置字段宣称已强制关闭思考或验证了重试策略。实际行为以调用代码、服务端响应与所用 SDK 为准。

成功响应中的 prompt_tokens、completion_tokens、total_tokens 写入 SQLite 的 llm_usage 表，导出可以查看。Token 记录不是服务商账单；失败请求及重试是否计费应以账户账单为准。云端问答需要网络和相应账户余额，本次材料更新未发起付费请求。

常规应用只发送分类结果、检索资料及用户对话文字，不发送图片。历史 B/C 视觉对照实验位于 experiment/，其图像上传属于另行授权的实验流程。应用本身不依赖大模型再次识图。

图片分类由应用固定触发；检索和追问由大模型通过原生 tool calls 选择。API 失败会触发初筛降级提示，不能把降级文本当作在线问答验证成功。
