# Multi-Agent Patterns 多 Agent 协作模式

> 参考：多 Agent 系统中最常用的五种协作模式。选择适合你场景的模式，避免重复造轮子。

## 1. Chain — 串行流水线

**场景：** 一个 agent 的输出是下一个 agent 的输入，线性执行。

```
输入 → Agent A → Agent B → Agent C → 输出
```

```
(任务描述) → (任务分解) → (执行子任务1) → (执行子任务2) → (汇总结果)
```

**适用：** 文档处理流水线、数据 ETL 管道、代码审查链

**关键点：**
- 每个 agent 专注于一个步骤
- 前一步失败需要优雅降级
- 适合确定性流程

```python
def chain_run(agents, input_data):
    result = input_data
    for agent in agents:
        result = agent.process(result)
        if result.get("status") == "error":
            break  # 链中断，返回部分结果
    return result
```

## 2. Router — 路由分发

**场景：** 根据输入类型将任务分发给不同的 agent。

```
           → Agent A (分类)
输入 → Router → Agent B (计算)
           → Agent C (生成)
```

**适用：** 客服分类、不同类型文档处理、按意图路由

**关键点：**
- Router 需要做好分类逻辑
- 路由决策消耗较小（通常一个 prompt 即可）
- 支持 "unknown" 回退策略

```python
def route_classify(input_text, routes):
    """简单的关键词匹配路由"""
    for route_name, keywords in routes.items():
        if any(kw in input_text for kw in keywords):
            return route_name
    return "default"
```

## 3. Parallel — 并行执行

**场景：** 同一输入分发给多个 agent 独立处理，结果聚合。

```
输入 → Agent A → \
输入 → Agent B →  → 聚合器 → 输出
输入 → Agent C → /
```

**适用：** 多角度分析、多源验证、批量处理

**关键点：**
- 各 agent 独立执行，互不依赖
- 聚合器负责去重和优先级排序
- 可以设置超时（timeout per agent）

## 4. Orchestrator-Workers — 中央编排 + 多 Worker

**场景：** 一个中央编排器 agent 拆解任务，分配到多个 worker agent，收集结果。

```
           → Worker A (爬虫)
Orchestrator → Worker B (解析)
           → Worker C (写入)
```

**适用：** 复杂的多步骤任务、需要动态规划的场景、搜索+分析+报告

**关键点：**
- Orchestrator 负责任务拆解和结果整合（是"战略层"）
- Worker 执行具体任务（是"执行层"）
- Orchestrator 可以根据 worker 结果调整后续计划
- 这是最通用的多 agent 模式

```python
class Orchestrator:
    def plan(self, task: str) -> list[dict]:
        """将任务分解为多个子任务"""
        # 调用模型分解任务
        sub_tasks = [
            {"id": "fetch", "worker": "crawler", "params": {"url": "..."}},
            {"id": "parse", "worker": "parser", "params": {"data": "..."}},
            {"id": "report", "worker": "writer", "params": {"format": "md"}},
        ]
        return sub_tasks

    def execute(self, task: str) -> dict:
        plan = self.plan(task)
        results = []
        for step in plan:
            worker = self.get_worker(step["worker"])
            result = worker.run(step["params"])
            results.append(result)
        return self.synthesize(results)
```

## 5. Evaluator-Optimizer — 迭代优化

**场景：** 一个 agent 生成输出，另一个评估并给出改进建议，循环迭代。

```
Agent (生成) → Evaluator (评估)
    ↑                ↓
    └── 改进建议 ────┘
```

**适用：** 代码优化、文案润色、翻译、内容审核

**关键点：**
- 需要设定最大迭代次数防止无限循环
- 评估标准要明确可衡量
- 适合质量要求高于速度的场景

```python
def iterative_refine(generator, evaluator, input_data, max_iter=3):
    output = generator(input_data)
    for i in range(max_iter):
        feedback = evaluator(input_data, output)
        if feedback["score"] >= feedback["threshold"]:
            break  # 达标
        output = generator(input_data, context=feedback)
    return output
```

## 如何选择模式

| 场景 | 推荐模式 |
|------|---------|
| 步骤固定、线性 | Chain |
| 结果质量需要多角度验证 | Parallel 或 Evaluator-Optimizer |
| 复杂任务需要动态规划 | Orchestrator-Workers |
| 不同类型输入需要不同处理 | Router |
| 需要多次调优 | Evaluator-Optimizer |

> **最佳实践：** 不要一上来就用最复杂的模式。从 Chain 开始，在确实需要并行或动态规划时再升级模式。过度设计是多 agent 系统最常见的失败原因。