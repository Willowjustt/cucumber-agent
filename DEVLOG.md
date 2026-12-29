# 青叶 Agent 开发记录

## 第一阶段：FastAPI 服务 + 单页界面 + 图片上传 + Top-3 展示

完成日期：2026-10-30

### 本阶段范围
- FastAPI 后端服务（本机运行，uvicorn 直接启动）
- 单页界面（单 HTML + 原生 JS，无前端框架）
- 图片上传接口（jpg/jpeg/png/webp，≤15MB）
- 调用现有 `legacy_model/predictor.py` 展示 Top-3 结果（含中文映射）

本阶段不包含：大模型 API、知识库检索、多轮问答、CSV 导出。

### 新增文件
| 文件 | 说明 |
|---|---|
| app/__init__.py | 包标识 |
| app/main.py | FastAPI 入口；启动时创建 Predictor 单例；POST /api/predict；GET / |
| app/schemas.py | Pydantic 响应模型 PredictResponse |
| app/test_phase1.py | 第一阶段测试脚本（TestClient 进程内测试） |
| static/index.html | 单页界面：选图/预览/上传/Top-3 概率条展示 |

未修改 legacy_model 下任何文件。

### 新增依赖（装到现有环境 D:\yolo\envs\cucumber-yolo）
- fastapi 0.162.0
- uvicorn 0.54.0
- python-multipart 0.0.32
- httpx 0.28.1（仅测试用）

原模型依赖未升级：torch 2.14.0+cpu / torchvision 0.29.0+cpu / ultralytics 8.4.150 / Pillow 12.3.0 / numpy 2.4.6 保持不变。

### 复用约束遵守情况
- 直接 import `legacy_model/predictor.py` 的 Predictor 类，未改动其权重加载、类别顺序、预处理（classify_transforms(size=480)）。
- 启动时创建一次 Predictor(threads=2) 并复用；推理用 threading.Lock 限制并发，避免 CPU 推理争抢。
- 未训练、未升级原模型依赖、未执行 reference 下任何脚本。
- 中文映射取自 legacy_model/data/classes.json，未自行定义类别顺序。

### 启动命令
在 qingye-agent 目录下打开 PowerShell：
```
& 'D:\yolo\envs\cucumber-yolo\python.exe' -m uvicorn app.main:app --host 127.0.0.1 --port 8765
```
浏览器打开 http://127.0.0.1:8765

### 测试命令
```
& 'D:\yolo\envs\cucumber-yolo\python.exe' -m app.test_phase1
```

### 测试结果（sample_1.jpg）
- HTTP 200
- label: Anthracnose，label_cn: 炭疽病
- confidence: 0.9940013289451599
- Top-3: 炭疽病 0.99400 / 蔓枯病 0.00484 / 霜霉病 0.00100
- 与 legacy_model/verification/inference_comparison.json 记录逐位一致
- 核对结论：通过

### 备注
- 前端对"判为健康类"和"置信度<0.5"两种情形给出初筛复核提示，符合"图片初筛+人工复核辅助"定位。
- sample_2（困难样例，真值炭疽病、模型判健康叶片 0.938）已在前置检查中确认，提示仅靠置信度阈值不足以触发复核，后续 Agent 阶段需补充"健康类判定也建议复核"的逻辑。
### 浏览器实测记录（2026-10-30）
- 启动方式：双击 start.cmd（或带 --app-dir 的命令行），服务在 127.0.0.1:8765 监听。
- 实测过程：浏览器打开 http://127.0.0.1:8765，选择图片并上传，界面成功显示 Top-3 识别结果。
- 实测结论：第一阶段端到端可用——图片上传、模型调用、Top-3 展示、中文映射、概率条渲染均正常。
- 前置问题：首次因启动命令工作目录不对导致 ERR_CONNECTION_REFUSED，已通过新增 start.cmd（内置 --app-dir）修复，不再依赖当前目录。
### 大模型连通性测试（2026-10-30，DeepSeek）
- 测试脚本：app/test_llm.py（OpenAI 兼容 SDK，指向 DeepSeek）
- 配置：base_url=https://api.deepseek.com，model=deepseek-flash，原生 tool calls，非思考模式，密钥从环境变量 DEEPSEEK_API_KEY 读取
- 结果：连通成功，完整两轮工具调用循环正常
  - 轮1：finish_reason=tool_calls，调用 get_disease_info({'name':'霜霉病'})，usage prompt=368 completion=62 total=430
  - 轮2：finish_reason=stop，生成最终回答，usage prompt=498 completion=206 total=704
  - 汇总：2 轮，总用量 prompt=866 completion=268 total=1134 token
- 验证项：API 连通 ✓ / 原生 tool calls ✓ / 非思考模式 ✓ / token 用量记录 ✓ / 多轮工具循环 ✓
- 费用：本次约 1134 token，几分钱量级，用户账户已充值 10 元
- 新增依赖：openai 3.41.0（+httpx2/jiter/sniffio/truststore，原模型依赖未动）
- 备注：环境变量需在运行终端的会话级或用户级设置；跨终端会话级变量互不可见
---

## 第二阶段：Agent 工具调用循环 + FTS5 检索 + 多轮问答 + CSV 导出

完成日期：2026-10-30

### 本阶段范围
- 病害资料库（8 类，data/diseases.json，含症状/病因/防治/预防/鉴别要点）
- SQLite + FTS5 + jieba 分词检索（app/db.py、app/retrieval.py）
- Agent 工具层：image_classify / knowledge_search / ask_user（app/tools/）
- 大模型封装：DeepSeek 原生 tool calls，非思考模式，token 用量记录（app/chat.py）
- 工具调用循环：轮数限制(3)、失败降级、过程记录（app/agent.py）
- FastAPI 新端点：/api/session、/api/chat、/api/export（更新 app/main.py）
- 单页界面：问答区 + 导出按钮（更新 static/index.html）
- CSV 导出（app/export.py，utf-8-sig 带 BOM 兼容 Excel）

### 新增文件
- data/diseases.json（8 类病害资料）
- app/db.py、app/retrieval.py、app/chat.py、app/agent.py、app/export.py、app/config.py
- app/tools/__init__.py、classify.py、search.py、ask.py
- app/test_phase2.py（端到端测试）
- docs/llm_config.md（大模型配置说明）

### 新增依赖
- jieba 0.42.1（中文分词，原模型依赖未动）

### 工具调用机制
- image_classify：agent 在用户上传图片后主动执行一次（不占 LLM 轮），记录为轮0工具调用
- knowledge_search / ask_user：由 LLM 通过原生 tool calls 决定调用，最多 3 轮
- 每次工具调用记录：工具名、入参、出参、是否成功、耗时，写入 tool_calls 表
- 每次 LLM 调用记录 prompt/completion/total token，写入 llm_usage 表
- 失败降级：LLM 异常时基于识别结果返回初筛提示，不崩溃
- 达到最大轮数：强制不带 tools 再调一次让模型总结

### 端到端测试结果（app/test_phase2.py，sample_1.jpg）
- 创建会话 → 上传图片+问答 → 追问 → 导出 CSV，全链路通过
- 识别：Anthracnose 炭疽病，confidence=0.9940013289451599（与原推理逐位一致）
- 工具调用轨迹：image_classify(轮0,107ms) + knowledge_search(由 LLM 调用)
- 消息数 4，工具调用与 token 用量均正确记录
- CSV 导出成功（含会话/消息/工具调用/用量四类记录）
- 模型回答质量良好：给出症状对照、鉴别要点、防治方案，并附初筛复核提示
- 费用：本次约数千 token，几分钱量级

### 复用约束遵守情况
- 未改动 legacy_model 任何文件；predictor 原样复用，权重/类别顺序/预处理不变
- 未训练、未升级原模型依赖（torch/torchvision/ultralytics/Pillow/numpy 保持原版本）
- 图片仅本地保存，不传给大模型；仅传识别结果与检索文本
- 密钥从环境变量读取，未写入代码

### 启动与测试命令
- 启动：双击 start.cmd，浏览器打开 http://127.0.0.1:8765
- 端到端测试：在 qingye-agent 目录运行 `& 'D:\yolo\envs\cucumber-yolo\python.exe' -m app.test_phase2`（需已设置 DEEPSEEK_API_KEY）
---

## 第三阶段：对照实验 + 网站完善 + Agent 增强

完成日期：2026-11-02

### 3.1 191张全量对照实验

实验目的：对比本地CrossLevel480模型与DeepSeek视觉模型在黄瓜病害分类上的表现。

| 组别 | 模型 | 准确率 | Macro-F1 | 正确/总数 |
|------|------|--------|----------|-----------|
| A | CrossLevel480（本地） | 92.15% | 0.9210 | 176/191 |
| B | deepseek-flash（纯视觉） | 65.45% | 0.6381 | 125/191 |
| C | deepseek-flash（视觉+A组参考） | 89.53% | 0.9007 | 171/191 |

配对错误分析：C纠正A=3，C错分新增=5，C无有效结果新增=3，端到端净纠错=−5。
解析失败：B组5次，C组3次。
费用：B+C总Token 864,107，约0.9-1.8元。

结论：本地模型在准确率、速度、成本三方面均优于视觉API。决定保留CrossLevel为默认分类入口。

归档位置：experiment/archive/191_full_20261102/（代码8文件+结果8文件+缓存382文件）。
报告位置：experiment/output/report.md。

### 3.2 网站完善

- **模型预测 vs 助手建议**：前端蓝色徽章标注"模型预测"卡片，绿色徽章标注"助手建议"消息，视觉明确区分。
- **工具调用记录**：每条助手回复下方展示工具链（✓模型推理 56ms / ✓资料检索 查询:炭疽病 病害资料库（精确匹配））。
- **异常引导**：新增"结果不对？"按钮，点击后显示补拍/人工复核建议，不覆盖原分类，同时在聊天中记录反馈。
- **后端改动**：agent.py 返回 tool_log（含工具名/标签/耗时/详情），_tool_detail() 生成可读摘要。

### 3.3 Agent 增强

**系统提示词结构化**（agent.py）：
- 改为 ## 角色 / ## 工具使用规则 / ## 置信度处理 / ## 输出格式 四段结构
- 置信度分三档（≥0.8高/0.5~0.8中/<0.5低），LLM按档走不同话术
- _classify_summary 增加置信度等级标注

**检索结果格式化**（retrieval.py + tools/search.py）：
- format_disease 增加"资料来源：病害资料库"标注，字段加粗
- search.execute 返回新增 source 和 match_type 字段

**工具schema优化**（tools/search.py + ask.py）：
- knowledge_search：description明确获取内容，参数示例更具体
- ask_user：强调"仅当图片特征不足以区分时使用"，限定"用户可现场观察的特征"

**导出记录完善**（export.py）：
- 新增"工具链"汇总行：image_classify(OK 56ms) -> knowledge_search(OK 3ms)
- 工具调用行增加命中信息：命中1条: 炭疽病 / 分类: Anthracnose (0.991)
- 新增"用量汇总"行

**上下文窗口管理**（agent.py + db.py）：
- 新增 _build_context() 函数，MAX_CONTEXT_MESSAGES=12
- 换图后从最后一条带image_id的消息开始保留，不混用旧图信息
- 超长对话保留首轮（含分类结果）+最近N轮，中间插入省略提示
- 完整历史仍保存在数据库及导出记录中，仅限制发送给大模型的上下文
- 修复了原代码中当前用户消息被重复追加的问题
- db.py 新增 get_messages_with_meta() 返回含 image_id 的消息

### 3.4 端到端测试

测试脚本：app/test_e2e.py（31项检查，全部通过）

覆盖场景：
- [1] 模型推理：3张样例图Top-3结果正确
- [2] 知识检索：精确查询/关键词检索/无资料/来源标注
- [3] 上下文管理：截断提示/换图隔离旧信息/消息数限制
- [4] API降级：mock API异常→fallback标记/分类结果保留/人工复核提示
- [5] CSV导出：工具链/工具调用命中信息/用量汇总
- [6] 工具详情格式：检索/推理/追问三类

需用户在终端验证（需真实API调用）：正常识别+LLM问答、健康类追问、连续多轮问答、换图后新识别。

### 复用约束遵守情况
- 未改动 legacy_model 任何文件
- 未训练、未升级原模型依赖
- 密钥从环境变量/.env读取，未写入代码
- 图片仅本地保存，不传给大模型


## 2026-11-08 提交材料同步（Codex 辅助整理，非新增码道开发记录）

- 同步方案、使用说明、源码说明与痕迹索引；修正 Belly Rot 为腹腐病。
- 替换为手机顺序已修订的 4:38.17 成片及对应 59 条字幕，生成八段实际配音脚本。
- 原 test_sources 两条预期仍要求炭疽病“来源待核实”，与已填充来源不符；仅更新这两条测试预期。原结果 47 通过/2 失败；修正后 49 通过。手机结构检查 43 通过。
- 上述不替代历史记录，不算 92 项真实设备端到端测试；旧 test_e2e 的 CSV 预期未同步，不用作本版通过证明。
- 未修改应用业务代码、legacy_model、实验结果或标签；未调用付费 API。
