"""
init_agent_project.py
在当前 workspace 下初始化一个标准 OpenClaw agent 项目结构。
"""

import argparse
import os
from pathlib import Path

TEMPLATES = {
    "basic": {
        "description": "最小化单 agent 项目",
        "structure": [
            ("SKILL.md", _basic_skill_md()),
            ("AGENTS.md", _basic_agents_md()),
            (".gitignore", "node_modules/\n__pycache__/\n*.pyc\n.env\n"),
        ],
    },
    "multi": {
        "description": "多 agent 协作项目",
        "structure": [
            ("SKILL.md", _multi_skill_md()),
            ("AGENTS.md", _multi_agents_md()),
            ("scripts/orchestrator.py", _orchestrator_script()),
            ("agents/planner/SKILL.md", ""),
            ("agents/executor/SKILL.md", ""),
            ("agents/reviewer/SKILL.md", ""),
            (".gitignore", "node_modules/\n__pycache__/\n*.pyc\n.env\n"),
        ],
    },
    "skill": {
        "description": "独立 skill 开发项目",
        "structure": [
            ("SKILL.md", _skill_skill_md()),
            ("references/overview.md", ""),
            ("scripts/test_skill.py", ""),
            ("scripts/package_skill.py", ""),
            (".gitignore", "dist/\n*.skill\nnode_modules/\n__pycache__/\n.env\n"),
        ],
    },
}


def _basic_skill_md():
    return """---
name: my-agent
description: 描述你的 agent 是做什么的，以及什么时候该调用它。
---

# My Agent

## 功能说明

（描述这个 agent 的核心能力）

## 使用限制

（任何使用约束或注意事项）
"""


def _basic_agents_md():
    return """# AGENTS.md

项目根目录。

## 项目结构

（描述项目结构）
"""


def _multi_skill_md():
    return """---
name: multi-agent-system
description: 多 agent 协作系统，用于（描述适用场景）。当需要（描述什么情况下触发）时使用。
---

# Multi-Agent System

## 架构说明

（描述各 agent 的角色和协作方式）

## Agent 角色

- **planner** - 任务规划
- **executor** - 执行任务
- **reviewer** - 评审结果

## 通信协议

（描述 agent 之间的信息传递方式）
"""


def _multi_agents_md():
    return """# AGENTS.md - Multi-Agent Project

## 架构

本项目采用 Orchestrator-Workers 模式。

- orchestrator.py: 中央编排器，控制工作流
- agents/: 各 agent 的定义目录
"""


def _orchestrator_script():
    return '''"""Orchestrator - 中央编排器脚本"""
import sys
import json


def route_task(task: dict, agents: list) -> dict:
    """根据任务类型路由到合适的 agent"""
    task_type = task.get("type", "default")
    routes = {
        "plan": "planner",
        "execute": "executor",
        "review": "reviewer",
    }
    target = routes.get(task_type, "executor")
    return {"target": target, "task": task}


def run_workflow(task: dict) -> dict:
    """运行完整工作流"""
    agents = ["planner", "executor", "reviewer"]
    result = route_task(task, agents)

    # 串行执行 chain
    for agent in agents:
        if agent == result["target"]:
            return {"agent": agent, "output": f"Processed by {agent}"}
    return {"error": "Unknown route"}


if __name__ == "__main__":
    task_input = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {"type": "execute", "data": {}}
    print(json.dumps(run_workflow(task_input)))
'''


def _skill_skill_md():
    return """---
name: my-skill
description: 描述这个 skill 什么时候该被触发，以及它能做什么。
---

# My Skill

## 使用方法

（描述如何使用这个 skill）

## 触发条件

（描述什么情况下应该调用这个 skill）
"""


def main():
    parser = argparse.ArgumentParser(description="初始化 OpenClaw agent 项目")
    parser.add_argument("name", help="项目名称（将作为目录名）")
    parser.add_argument("--template", default="basic",
                        choices=list(TEMPLATES.keys()),
                        help="项目模板 (default: basic)")
    args = parser.parse_args()

    project_dir = Path.cwd() / args.name

    if project_dir.exists():
        print(f"错误: 目录 '{args.name}' 已存在")
        sys.exit(1)

    template = TEMPLATES[args.template]
    print(f"[agent-developer] 使用模板: {template['description']}")

    # 创建目录结构
    all_dirs = set()
    for file_path, _ in template["structure"]:
        all_dirs.add(project_dir / Path(file_path).parent)

    for d in sorted(all_dirs):
        d.mkdir(parents=True, exist_ok=True)

    # 写入文件
    for file_path, content in template["structure"]:
        full_path = project_dir / file_path
        # 跳过空内容但需要创建的文件
        if content or full_path.suffix in (".gitignore",):
            # 跳过 Python 脚本的空占位符
            if ".py" in file_path and not content:
                continue
            full_path.write_text(content, encoding="utf-8")
            print(f"  created: {file_path}")

    print(f"""
✅ 项目已创建: {args.name}/

进入项目:
  cd {args.name}

下一步:
  1. 编辑 SKILL.md 定义 agent 行为
  2. 运行测试: python scripts/test_skill.py ../{args.name}/SKILL.md --input "测试提示"
  3. 检查状态: python scripts/inspect_agent_state.py
""")


if __name__ == "__main__":
    import sys
    main()