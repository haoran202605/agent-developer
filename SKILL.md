---
name: agent-developer
description: AI Agent 开发工具集，专注于 OpenClaw 生态下的 agent 项目开发、调试和多 agent 协作。当需要：(1) 初始化新的 agent 项目，(2) 测试和调试 skill，(3) 理解或实现多 agent 协作模式，(4) 检查 agent 状态和上下文，(5) 排查 agent 行为问题时使用。
---

# agent-developer

AI Agent 开发者的工具箱，专注于 OpenClaw 生态。

## 核心工具

### 1. 初始化 agent 项目

```bash
python scripts/init_agent_project.py <project_name> [--template <template_name>]
```

快速搭建标准 OpenClaw agent 项目结构，包含 SKILL.md、配置文件、测试目录。

支持的模板：
- `basic` - 最小化单 agent 项目（默认）
- `multi` - 多 agent 协作项目
- `skill` - 独立 skill 开发项目

### 2. 测试 Skill

```bash
python scripts/test_skill.py <skill_path> --input "<test_prompt>"
```

在隔离环境中运行 skill 并返回输出，用于验证 skill 行为是否符合预期。

### 3. 检查 Agent 状态

```bash
python scripts/inspect_agent_state.py [--session <session_key>]
```

输出当前 agent 的会话状态、上下文窗口使用量、已加载的 skills、活跃的 sub-agents。

### 4. 多 Agent 协作模式参考

详见 [references/patterns.md](references/patterns.md)

包含：
- **Chain** - 串行流水线（上一个 agent 的输出是下一个的输入）
- **Router** - 路由分发（根据输入类型分发给不同 agent）
- **Parallel** - 并行执行（多个 agent 同时处理同一任务的不同部分）
- **Orchestrator-Workers** - 中央编排器 + 多 worker（复杂任务分解）
- **Evaluator-Optimizer** - 迭代优化（agent 评审并改进自己的输出）

### 5. 调试工作流

详见 [references/debugging.md](references/debugging.md)

包含：
- 常见行为问题及排查清单
- 上下文溢出（Context Overflow）的诊断与处理
- Skill 触发失败的调试方法
- 多 agent 通信问题的排查

## 典型工作流

### 开发一个新 Skill

```
1. 用 init_agent_project.py 创建 skill 项目骨架
2. 编写 SKILL.md 和 references/
3. 用 test_skill.py 本地测试
4. 用 inspect_agent_state.py 验证上下文占用
5. 打包发布
```

### 实现多 Agent 协作

```
1. 阅读 references/patterns.md 选择模式
2. 用 init_agent_project.py --template multi 创建项目
3. 参考 patterns.md 实现各 agent 的职责
4. 用 inspect_agent_state.py 监控通信状态
```

## 工具脚本索引

| 脚本 | 作用 | 关键参数 |
|------|------|---------|
| `init_agent_project.py` | 创建项目骨架 | `--template`, `--name` |
| `test_skill.py` | 隔离测试 skill | `--input`, `--model` |
| `inspect_agent_state.py` | 查看 agent 运行时状态 | `--session`, `--format` |
| `trace_agent_reasoning.py` | 追踪 agent 决策路径 | `--session`, `--depth` |