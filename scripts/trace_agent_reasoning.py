"""
trace_agent_reasoning.py
追踪 agent 的决策路径。分析会话历史并可视化 agent 的推理链。
"""

import argparse
import json
import sys
from pathlib import Path


def parse_traces(sessions: list, max_depth: int) -> list:
    """解析会话历史，提取决策路径"""
    traces = []
    for session in sessions:
        history = session.get("history", [])
        trace = {
            "session": session.get("key", "unknown"),
            "decisions": [],
        }

        for i, msg in enumerate(history):
            role = msg.get("role", "")
            content = msg.get("content", "")

            if role == "user":
                trace["decisions"].append({
                    "step": i,
                    "type": "input",
                    "content": content[:200],
                    "depth": 0,
                })
            elif role == "assistant":
                # 提取工具调用
                tools = msg.get("tool_calls", [])
                for t in tools:
                    trace["decisions"].append({
                        "step": i,
                        "type": "tool_use",
                        "tool": t.get("function", {}).get("name", "unknown"),
                        "arguments": json.dumps(t.get("function", {}).get("arguments", {}))[:200],
                        "depth": 1,
                    })

                # 提取推理（如果有）
                reasoning = msg.get("reasoning", "")
                if reasoning:
                    trace["decisions"].append({
                        "step": i,
                        "type": "reasoning",
                        "reasoning": reasoning[:500],
                        "depth": 2,
                    })

            elif role == "tool":
                trace["decisions"].append({
                    "step": i,
                    "type": "tool_result",
                    "tool_name": msg.get("name", "unknown"),
                    "result": content[:200],
                    "depth": 1,
                })

            if max_depth and len(trace["decisions"]) >= max_depth * 3:
                break

        traces.append(trace)

    return traces


def visualize_chain(traces: list):
    """用文本可视化的方式展现决策链"""
    for trace in traces:
        print(f"\n{'=' * 60}")
        print(f"📝 Session: {trace['session']}")
        print(f"{'=' * 60}")

        for i, decision in enumerate(trace["decisions"]):
            depth = decision.get("depth", 0)
            indent = "  " * depth
            prefix = f"{indent}[{i}] "

            if decision["type"] == "input":
                print(f"{prefix}👤 输入: {decision['content'][:100]}")
            elif decision["type"] == "tool_use":
                print(f"{prefix}🔧 调用工具: {decision['tool']}")
                print(f"{indent}     参数: {decision.get('arguments', '')[:100]}")
            elif decision["type"] == "tool_result":
                print(f"{indent}  ↳ 结果: {decision.get('result', '')[:100]}")
            elif decision["type"] == "reasoning":
                print(f"{prefix}🤔 推理: {decision.get('reasoning', '')[:150]}")

        print(f"{'─' * 40}")
        print(f"共 {len(trace['decisions'])} 个决策点")


def main():
    parser = argparse.ArgumentParser(description="追踪 agent 决策路径")
    parser.add_argument("--session", help="指定 session key")
    parser.add_argument("--depth", type=int, default=3, help="追踪深度（默认 3）")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    args = parser.parse_args()

    # 尝试从 openclaw CLI 获取会话数据
    import subprocess

    sessions_data = []
    try:
        result = subprocess.run(
            ["openclaw", "sessions", "list", "--json", "--includeHistory"],
            capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0:
            all_sessions = json.loads(result.stdout)
            if args.session:
                all_sessions = [s for s in all_sessions if args.session in s.get("key", "")]
            sessions_data = all_sessions
    except (FileNotFoundError, json.JSONDecodeError, subprocess.TimeoutExpired):
        print("⚠️  无法连接到 OpenClaw gateway，请确认是否运行中")
        sys.exit(1)

    if not sessions_data:
        print("❌ 未找到匹配的会话")
        sys.exit(1)

    traces = parse_traces(sessions_data, args.depth)

    if args.json:
        print(json.dumps(traces, ensure_ascii=False, indent=2))
    else:
        visualize_chain(traces)


if __name__ == "__main__":
    main()