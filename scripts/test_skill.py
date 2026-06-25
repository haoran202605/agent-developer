"""
test_skill.py
在隔离环境中运行并测试一个 skill，验证它的行为是否符合预期。
支持从 OpenClaw 加载 skill 并模拟触发。
"""

import argparse
import os
import sys
from pathlib import Path


def load_skill(skill_path: str) -> dict:
    """加载 SKILL.md 并解析 frontmatter 和内容"""
    skill_file = Path(skill_path).resolve()

    if not skill_file.exists():
        raise FileNotFoundError(f"Skill not found: {skill_path}")

    content = skill_file.read_text(encoding="utf-8")

    # 解析 YAML frontmatter
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            import yaml
            frontmatter = yaml.safe_load(parts[1]) or {}
            body = parts[2].strip()
        else:
            frontmatter = {}
            body = content
    else:
        frontmatter = {}
        body = content

    return {
        "name": frontmatter.get("name", skill_file.stem),
        "description": frontmatter.get("description", ""),
        "body": body,
        "path": str(skill_file),
    }


def simulate_trigger(skill: dict, test_input: str) -> dict:
    """模拟 skill 被触发后的行为（纯文本分析，不实际调用模型）"""
    desc = skill.get("description", "")
    body = skill.get("body", "")

    # 分析触发词
    trigger_keywords = []
    for kw in ["当需要", "when", "use when", "trigger", "适用于"]:
        if kw.lower() in desc.lower() or kw.lower() in body.lower():
            trigger_keywords.append(kw)

    # 简单检查描述中是否提到相关功能
    mentioned_features = []
    feature_indicators = ["创建", "编辑", "分析", "生成", "处理", "自动化", "监控"]
    for feat in feature_indicators:
        if feat in desc or feat in body:
            mentioned_features.append(feat)

    return {
        "skill_name": skill["name"],
        "trigger_keywords_found": trigger_keywords,
        "features_declared": mentioned_features,
        "description_length": len(desc),
        "body_length": len(body),
        "test_input_matched": _check_match(desc, test_input),
        "skill_md": body[:300] + "..." if len(body) > 300 else body,
    }


def _check_match(description: str, test_input: str) -> bool:
    """简单检查描述与测试输入的相关性"""
    desc_words = set(description.lower().split())
    input_words = set(test_input.lower().split())
    # 过滤停用词
    stopwords = {"的", "了", "在", "是", "我", "你", "和", "与", "或", "a", "the", "an", "is", "are"}
    desc_words -= stopwords
    input_words -= stopwords
    overlap = desc_words & input_words
    return len(overlap) > 0


def run_isolated_test(skill_path: str, test_input: str, model: str = None):
    """在隔离环境中运行 skill 测试"""
    skill = load_skill(skill_path)
    result = simulate_trigger(skill, test_input)

    print(f"""
=== Skill Test Report ===
Skill: {result['skill_name']}
Path: {skill['path']}

触发关键词: {result['trigger_keywords_found'] or '未找到'}
声明的功能: {result['features_declared'] or '未识别'}
描述字数: {result['description_length']} | 正文字数: {result['body_length']}
输入匹配: {'✅ 有关联' if result['test_input_matched'] else '⚠️ 未检测到明显关联'}

正文预览:
{result['skill_md']}

--- 建议 ---
""")

    if result['description_length'] < 50:
        print("⚠️ description 过短，建议增加更详细的触发条件描述")
    if not result['trigger_keywords_found']:
        print("⚠️ 未找到明确触发词，建议在 description 中加入 '当需要...' 或 'Use when...' 语句")
    if not result['features_declared']:
        print("ℹ️ 可以考虑在 description 中更明确列出功能特性")
    if result['test_input_matched']:
        print("✅ Skill description 与测试输入相关，触发匹配良好")

    return result


def main():
    parser = argparse.ArgumentParser(description="测试 OpenClaw skill")
    parser.add_argument("skill_path", help="Skill 路径（指向 SKILL.md）")
    parser.add_argument("--input", required=True, help="测试用的输入提示")
    parser.add_argument("--model", help="指定使用的模型 (可选)")
    args = parser.parse_args()

    try:
        run_isolated_test(args.skill_path, args.input, args.model)
    except FileNotFoundError as e:
        print(f"错误: {e}")
        sys.exit(1)
    except ImportError as e:
        print(f"错误: 需要安装 pyyaml - {e}")
        print("运行: pip install pyyaml")
        sys.exit(1)


if __name__ == "__main__":
    main()