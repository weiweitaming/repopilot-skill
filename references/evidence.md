# 单设备证据输入

每次提交一个 JSON 对象，限定一条路径和一台设备。仅写入保留阶段。以下为虚构示例，使用时替换为实际证据。

```json
{
  "repository_url": "https://github.com/example/project",
  "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "goal": "单卡推理",
  "entrypoint": "infer.py",
  "device_id": "local",
  "stages": [{
    "stage_id": "inference",
    "checks": [{
      "category": "software", "field": "cuda", "status": "unmet",
      "required": true, "detail": "入口无条件调用 .cuda()",
      "path": "runner.py", "line": 10,
      "device_evidence": "local 快照中 torch.cuda.is_available() 为 false"
    }]
  }]
}
```

- commit 使用完整的 40 位小写提交哈希。stage_id 唯一。每项 category 为 hardware、software、artifact 或 coverage。field 标明资源或路径，detail 说明依据。
- status 取 met、unmet、unknown。仅明确必需且确认不满足的条件使用 unmet。required 默认 true，必要性不明用 null 且状态为 unknown。未选分支不纳入判定。可选未知项用 false。
- 有结论的检查提供 path、从 1 开始的 line 和该设备的 device_evidence。coverage 只需要源码依据。若附上检查自身的 commit 或 device_id，必须与顶层一致。缺少设备、输入文件或版本的证据时用 unknown，不能凭空填写。
- 仅当有可引用的完整阶段要求清单，并已逐项检查时，才补充 category 为 coverage、field 为 stage_requirements、status 为 met 的必需项，附清单位置及说明。其他情况省略。任何阶段缺少覆盖证明或没有必需条件检查，结果最多为待确认，已知阻塞优先。
- 输入不合规时核对原证据，不要为通过校验编造数据。保留采集的行号和细节供用户复核。
