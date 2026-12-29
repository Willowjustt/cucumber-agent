# Cucumber Agent · 青叶

青叶用本地 CrossLevel 模型识别黄瓜图片，显示前三个候选类别。用户可以继续提问、查看资料来源、提交反馈并导出记录。仓库自带识别模型和样例，可以独立运行。

## 本机启动

1. 在仓库根目录打开终端，使用 Python 3.11 环境执行 `python -m pip install -r requirements.txt`。PyTorch 和 torchvision 采用 CPU 版本。
2. 如需使用在线问答，将 [.env.example](.env.example) 复制为 `.env` 并在本地填写 `DEEPSEEK_API_KEY`，或设置同名环境变量。问答会调用外部 API，可能产生费用。请勿提交密钥。
3. 执行以下命令，在浏览器打开 [青叶](http://127.0.0.1:8765)。

```shell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8765
```

可用 [样例图片](legacy_model/program/assets/) 体验识别。手机局域网访问和导出步骤见[使用说明](使用说明.txt)。原始 `start.cmd` 使用开发机的 Python 路径。

## 代码与实验

- [app/](app/) 包含接口、分类、问答、检索与导出逻辑。[static/](static/) 包含桌面和手机页面。
- [legacy_model/](legacy_model/) 保留推理代码和权重。来源清单用 `%USERPROFILE%` 表示原电脑的用户目录。
- [experiment/output/](experiment/output/) 保留对照实验结果。复现实验需另行准备原始图片，部分测试会调用付费接口。

完整目录和离线检查步骤见[源码说明](源码说明.txt)。另见[模型接口配置](docs/llm_config.md)与[开发记录](DEVLOG.md)。
