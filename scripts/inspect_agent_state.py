"""
inspect_agent_state.py
检查并报告当前 OpenClaw agent 的运行时状态：
- 会话列表和基本信息
- 上下文窗口使用量估算
- 已加载的 skills
- 活跃的 sub-agents
"""

import argparse
import json
import os
import sys
from pathlib import Path

# 尝试通过 OpenClaw CLI 获取状态
def get_gateway_status() -> dict:
    """通过 openclaw status 获取运行时状态"""
    import subprocess
    try:
        result = subprocess.run(
            ["openclaw", "status", "--json"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            return json.loads(result.stdout)
    except (subprocess.CalledProcessError, FileNotFoundError, json.JSONDecodeError):
        pass
    return {}


def get_sessions() -> list:
    """获取当前会话列表"""
    import subprocess
    try:
        result = subprocess.run(
            ["openclaw", "sessions", "list", "--json"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            return json.loads(result.stdout)
    except (subprocess.CalledProcessError, FileNotFoundError, json.JSONDecodeError):
        pass
    return []


def get_skills_dir() -> Path:
    """获取当前配置的 skills 目录"""
    # 尝试从配置文件读取
    config_paths = [
        Path.home() / ".openclaw" / "config.json",
        Path.home() / ".openclaw" / "config.yaml",
    ]
    for p in config_paths:
        if p.exists():
            try:
                import yaml
                data = yaml.safe_load(p.read_text())
                skills_dir = data.get("skills", {}).get("directory")
                if skills_dir:
                    return Path(skills_dir)
            except Exception:
                pass
    # 默认路径
    return Path.home() / ".openclaw" / "skills"


def list_installed_skills(skills_dir: Path) -> list:
    """列出已安装的 skills"""
    if not skills_dir.exists():
        return []
    skills = []
    for item in skills_dir.iterdir():
        if item.is_dir():
            skill_md = item / "SKILL.md"
            if skill_md.exists():
                try:
                    content = skill_md.read_text(encoding="utf-8")
                    name = item.name
                    desc = ""
                    if content.startswith("---"):
                        parts = content.split("---", 2)
                        if len(parts) >= 3:
                            import yaml
                            fm = yaml.safe_load(parts[1]) or {}
                            desc = fm.get("description", "")[:80]
                    skills.append({"name": name, "description": desc, "path": str(item)})
                except Exception:
                    skills.append({"name": item.name, "description": "(解析失败)", "path": str(item)})
    return skills


def estimate_context_usage(session_history: list = None) -> dict:
    """估算上下文窗口使用量（基于会话历史）"""
    # 这是一个估算，实际 token 使用取决于模型
    # 假设平均每条消息 200 tokens，每条工具结果 100 tokens
    if not session_history:
        return {"estimated_tokens": 0, "estimated_messages": 0, "usage_percent": 0}

    total_tokens = sum(
        len(msg.get("content", "").split()) * 1.3  # words -> tokens rough ratio
        for msg in session_history
    )
    # 假设 128k context window
    max_tokens = 128000
    usage_pct = min(100, (total_tokens / max_tokens) * 100)

    return {
        "estimated_tokens": int(total_tokens),
        "estimated_messages": len(session_history),
        "context_window": max_tokens,
        "usage_percent": round(usage_pct, 2),
    }


def print_report(session_key: str = None, output_format: str = "text"):
    """输出 agent 状态报告"""
    skills_dir = get_skills_dir()
    skills = list_installed_skills(skills_dir)
    sessions = get_sessions()
    gateway = get_gateway_status()

    # 过滤指定 session
    if session_key:
        sessions = [s for s in sessions if session_key in s.get("key", "")]

    context_est = estimate_context_usage([])

    report = {
        "gateway": gateway or {"status": "未检测到 gateway，请确认 openclaw gateway 是否运行中"},
        "active_sessions": len(sessions),
        "sessions": sessions[:5],  # 最多显示 5 个
        "skills_directory": str(skills_dir),
        "installed_skills_count": len(skills),
        "skills": skills,
        "context_estimate": context_est,
    }

    if output_format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    # 文本格式输出
    print("=" * 50)
    print("  🔍 OpenClaw Agent State Inspector")
    print("=" * 50)

    gw = report["gateway"]
    if isinstance(gw, dict) and "status" in gw and "未检测" in gw["status"]:
        print(f"\n⚠️  {gw['status']}")
    else:
        print(f"\n✅ Gateway: 运行中")

    print(f"\n📋 会话 (活跃: {report['active_sessions']})")
    if sessions:
        for s in sessions:
            print(f"  - {s.get('key', 'unknown')} | {s.get('title', 'untitled') or s.get('label', 'no label')}")
    else:
        print("  (无活跃会话)")

    print(f"\n📦 Skills 目录: {report['skills_directory']}")
    print(f"   已安装 {report['installed_skills_count']} 个 skills:")
    if skills:
        for sk in skills[:10]:
            desc = sk["description"] or "(无描述)"
            print(f"   • {sk['name']} - {desc}")
        if len(skills) > 10:
            print(f"   ... 还有 {len(skills) - 10} 个")
    else:
        print("   (目录为空)")

    print(f"\n🧠 上下文估算")
    ce = report["context_estimate"]
    print(f"   约 {ce['estimated_tokens']:,} tokens ({ce['usage_percent']}%)")
    print(f"   基于约 {ce['estimated_messages']} 条消息")


def main():
    parser = argparse.ArgumentParser(description="检查 OpenClaw agent 运行时状态")
    parser.add_argument("--session", help="指定会话 key（模糊匹配）")
    parser.add_argument("--format", default="text", choices=["text", "json"], help="输出格式")
    args = parser.parse_args()

    print_report(session_key=args.session, output_format=args.format)


if __name__ == "__main__":
    main()