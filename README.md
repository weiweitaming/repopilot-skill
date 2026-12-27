# RepoPilot Skill

在 Codex 中静态评估开源项目的复现条件。让宿主阅读源码、对照设备快照、列出阻塞和缺失证据，再由随附的 Python 脚本汇总判断。

**配套项目 · [RepoPilot Agent](https://github.com/weiweitaming/repopilot-agent)**  
需要本地网页、设备探测、持久化工作流、任务恢复或完整报告时，使用独立 Agent。两个项目共享判定规则与摘要工具。

## 安装到 Codex

在 macOS 或 Linux 上准备 Git 和 Python 3.11 以上版本。脚本仅使用标准库。下面的命令将仓库放在个人技能目录下，目标目录已存在时请先检查原有安装。

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/weiweitaming/repopilot-skill.git "${CODEX_HOME:-$HOME/.codex}/skills/repopilot"
```

在新会话中试用以下请求。

> 用 $repopilot 检查这个仓库的单卡推理路径。对照我提供的 Mac 和服务器快照，分别说明入口、必要依赖、未核验的权重和下一步。只做静态分析。

## 两种输入

| 已有材料 | 使用方式 |
|---|---|
| 仓库源码与设备快照 | 宿主核对固定提交、入口和调用关系，按[证据格式](references/evidence.md)为每台设备单独记录检查 |
| Agent 的 0.5 格式 JSON 报告 | 直接提取各设备首要问题及下一步，原报告保留完整依据 |

也可以在本仓库根目录直接运行脚本。文件名请替换为自己的输入。

```bash
python3 -I -S -B scripts/static_outcome.py < evidence.json
python3 -I -S -B scripts/report_summary.py report.json
```

脚本只处理已有证据，不会自动获取仓库、检测设备、安装依赖或执行目标模型。宿主可能误读动态配置或非标准入口。结论只适用于指定版本和设备，文件存在或哈希匹配不能证明模型已成功加载。

[工作流说明](SKILL.md) · [共享源码及测试](https://github.com/weiweitaming/repopilot-agent)
