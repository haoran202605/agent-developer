# Debugging Agent Workflows 调试手册

常见的 agent 行为问题、成因排查和修复方法。

## 常见问题速查

| 症状 | 最可能的原因 | 排查优先级 |
|------|------------|-----------|
| Agent 不响应某个消息 | Skill 未触发 / description 不匹配 | 🔴 高 |
| Agent 输出质量突然下降 | 上下文溢出（Context Overflow） | 🔴 高 |
| Skill 从未被调用 | description 中没有包含正确的触发词 | 🔴 高 |
| Agent 卡在某个循环中 | 缺少终止条件 / 工具调用失败 | 🟡 中 |
| Agent 输出重复内容 | 工具结果重复加载 / 上下文重复 | 🟡 中 |
| 多 agent 之间通信丢失 | 消息格式不匹配 / session key 错误 | 🟡 中 |
| Agent 产生幻觉式 output | 上下文不足 / 缺少检索步骤 | 🟢 低 |

---

## 1. 上下文溢出（Context Overflow）

**诊断方法：** 运行 `python scripts/inspect_agent_state.py` 查看 context estimate。

**判断标准：**
- 使用占比 > 70% → 注意，可能需要干预
- 使用占比 > 90% → 可能已影响输出质量

**修复方案：**

```python
# 思路：在需要长对话时，定期做上下文压缩
def compress_context(history: list, max_messages=20) -> list:
    """保留最近 N 条消息 + 最老的系统提示"""
    if len(history) <= max_messages:
        return history
    # 保留第0条（系统提示）和最近的 max_messages-1 条
    return [history[0]] + history[-(max_messages - 1):]
```

**OpenClaw 具体操作：**
- 使用 `openclaw session reset <session_key>` 重置会话
- 或者在 agent 中主动触发 summarization 压缩历史

---

## 2. Skill 触发失败

**排查步骤：**

1. **检查 description 是否包含用户话术中的关键词**
   - 用户的描述必须包含在 skill 的 `description` 字段里
   - Skill 的 description 是 OpenClaw 决定"什么时候调用这个 skill"的唯一依据

2. **运行 test_skill.py 测试匹配度**
   ```bash
   python scripts/test_skill.py ../my-skill/SKILL.md --input "用户的实际问题"
   ```
   查看输出中的 `test_input_matched` 字段

3. **检查 description 长度**
   - 太短（< 30 字）→ 补充更多触发场景
   - 太长（> 300 字）→ 精简，保留核心触发词

4. **检查技能目录**
   - `openclaw skill list` 确认 skill 已安装
   - `openclaw skill inspect <skill_name>` 检查配置

---

## 3. 多 Agent 通信问题

**排查清单：**

- [ ] 各 agent 的 session key 是否正确？
- [ ] 消息格式是否一致？（JSON / 纯文本 / Markdown）
- [ ] 目标 agent 是否正在处理其他任务？（并发冲突）
- [ ] Agent 之间共享的状态是否一致？

**最佳实践：**
- 使用统一的消息格式（推荐 JSON）
- 每个消息带唯一 ID（trace_id）方便追踪

```json
{
  "trace_id": "msg-001",
  "source": "planner",
  "target": "executor",
  "type": "task",
  "payload": { ... },
  "timestamp": "2026-06-24T22:00:00+08:00"
}
```

---

## 4. Agent 行为异常

**排查流程：**

```
1. 确认模型版本 —— 不同模型行为差异大
2. 检查 system prompt —— 太长或相互矛盾？
3. 检查 skill 冲突 —— 多个 skill 同时触发？
4. 检查上下文 —— 历史消息是否污染了当前判断？
5. 检查工具调用 —— 工具返回了什么？
```

**快速诊断：** 使用 trace_agent_reasoning.py 追踪决策路径（需要 OpenClaw 支持 verbose 输出）

---

## 5. 性能问题

| 问题 | 可能原因 | 解决方案 |
|------|---------|---------|
| 响应慢 | 模型太大 / 上下文太长 | 换小模型 / 压缩上下文 |
| 频繁调用工具 | Agent 过度探索 | 限制 tool_use_limit |
| 内存占用高 | 长时间运行累积历史 | 定期 reset 会话 |

---

## 调试小技巧

1. **复现问题** — 用同样的输入和 context 试两次，排除随机性
2. **减到最小** — 禁用所有其他 skill，只保留目标 skill 测试
3. **加日志** — 在关键步骤加 `print` 或写日志文件
4. **问你自己** — "如果我是 Agent，给我这些信息我能做对吗？"