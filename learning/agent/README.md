# Hello-Agents 学习练习

每个小练习独立放在 `exercises/章节/练习名/` 中，代码和该练习的笔记放在一起。

## 当前练习

- `exercises/chapter01/01_travel_agent/`：教材 1.3，第一个智能旅行助手。
- 运行入口：该文件夹内的 `main.py`。
- PyCharm 解释器：已有的 agent Conda 环境。
- 运行配置中继续设置 `DEEPSEEK_API_KEY` 和 `TAVILY_API_KEY`，不要写入代码。

## 后续练习

例如新增 `exercises/chapter01/02_练习名/`，每个练习保留自己的入口与依赖模块。
在 PyCharm 中右键对应的 `main.py` 运行，并检查该运行配置的环境变量。

## 自动同步

同步仍以桌面 agent 为根目录，递归上传练习子文件夹，保留目录结构。
每 30 分钟的 Codex 自动任务和根目录的“同步到GitHub.cmd”保持原路径。
远端位置：`learning/agent/exercises/`。密钥、缓存和 IDE 设置继续排除。
