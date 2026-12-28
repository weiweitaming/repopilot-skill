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

## 使用示例

### 1. Mac 上能跑 VideoMAE 默认预训练吗？

附上自己的设备快照，在 Codex 新会话中粘贴以下请求。

```text
用 $repopilot 检查 https://github.com/MCG-NJU/VideoMAE
固定提交 14ef8d856287c94ef1f985fe30f958eb4ec2c55d。
目标是从头做视频掩码预训练。按我上传的 Mac 快照核对默认入口。
如果只把设备参数改成 MPS，训练循环里还有 CUDA 调用吗？
请给出文件和行号，只读源码，不运行项目或下载权重。
```

**示例回答节选**　假设快照为 `cuda=false`、`mps=true`，默认路径阻塞。[入口第 94 行](https://github.com/MCG-NJU/VideoMAE/blob/14ef8d856287c94ef1f985fe30f958eb4ec2c55d/run_mae_pretraining.py#L94) 默认指定 CUDA，[训练循环第 72 行](https://github.com/MCG-NJU/VideoMAE/blob/14ef8d856287c94ef1f985fe30f958eb4ec2c55d/engine_for_pretraining.py#L72) 还直接调用 `torch.cuda.synchronize()`。只改设备参数仍有阻塞。MPS 移植可行性尚未验证。

### 2. 本机有权重，服务器能跳过训练吗？

```text
用 $repopilot 对照当前仓库和我提供的两台设备快照。
本机有权重校验记录和预处理数据清单，服务器只有设备快照。
请分别列出保留阶段、跳过阶段与证据缺口，核对训练是否还会生成其他必需文件。
```

核对回答时注意设备归属。即使本机可以复用权重，也不能据此跳过服务器上的训练。服务器还需提供自己的产物路径与兼容性依据。

### 3. 离线试一次证据判定

在本仓库根目录执行。命令读取[随附的虚构示例](references/evidence.md)，无需 GPU、联网或安装第三方包。

```bash
sed -n '/^```json$/,/^```$/p' references/evidence.md | sed '1d;$d' | python3 -I -S -B scripts/static_outcome.py
```

预期输出包含 `"outcome": "software_missing"`。查看 `stages.inference.checks` 可见，示例中 `runner.py` 第 10 行要求 CUDA，设备快照显示不可用。启动、产物加载和目标验证三个字段都应为 `not_run`。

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
