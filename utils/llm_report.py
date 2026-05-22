from __future__ import annotations

import os
from typing import Dict, List, Optional

from openai import OpenAI


def is_llm_configured() -> bool:
    """
    检查 DeepSeek 所需环境变量是否已配置。
    """
    return bool(os.getenv("DEEPSEEK_API_KEY"))


def generate_sales_report(summary_payload: Dict[str, object]) -> Dict[str, str]:
    """
    调用 DeepSeek 生成中文销售洞察。

    注意:
    这里只发送本地汇总后的结构化信息，不发送整张原始表。
    """
    api_key = os.getenv("DEEPSEEK_API_KEY")
    base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

    if not api_key:
        return {
            "summary": "未配置 API Key，暂无法生成 AI 洞察。",
            "findings": "未配置 API Key，暂无法生成核心发现。",
            "risks": "未配置 API Key，暂无法生成风险提示。",
            "actions": "未配置 API Key，暂无法生成建议动作。",
        }

    client = OpenAI(api_key=api_key, base_url=base_url)
    prompt = build_report_prompt(summary_payload)

    try:
        response = client.chat.completions.create(
            model=model,
            temperature=0.3,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是一名专业中文销售数据分析助手。"
                        "请基于给定摘要输出简洁、专业、偏业务分析风格的洞察。"
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        )
        content = response.choices[0].message.content or ""
        return parse_report_sections(content)
    except Exception as exc:
        return {
            "summary": f"AI 洞察生成失败：{exc}",
            "findings": "暂未生成核心发现。",
            "risks": "暂未生成风险提示。",
            "actions": "暂未生成建议动作。",
        }


def build_report_prompt(summary_payload: Dict[str, object]) -> str:
    trend_summary = "\n".join(summary_payload.get("trend_summary", []))
    region_summary = "\n".join(summary_payload.get("region_summary", []))
    category_summary_list = summary_payload.get("category_summary")
    category_summary = "\n".join(category_summary_list) if category_summary_list else "无品类摘要"

    metrics = summary_payload.get("metrics", {})
    return f"""
请根据以下销售数据摘要，生成中文销售分析报告。

请严格输出以下四段，每段都要有内容：
摘要：
核心发现：
风险提示：
建议动作：

写作要求：
1. 语言简洁专业，偏业务分析表达。
2. 不要复述“你提供了什么数据”，直接给结论。
3. 每个部分 2-4 句即可。
4. 不要输出 Markdown 标题符号，不要输出表格。

核心指标：
- 总销售额：{metrics.get("total_sales", 0):,.2f}
- 订单数：{metrics.get("order_count", 0)}
- 记录数：{metrics.get("record_count", 0)}

销售趋势摘要：
{trend_summary}

地区销售摘要：
{region_summary}

品类摘要：
{category_summary}
""".strip()


def parse_report_sections(content: str) -> Dict[str, str]:
    """
    将模型文本尽量拆成页面需要的 4 个部分。
    """
    sections = {
        "summary": "暂未生成 AI 摘要。",
        "findings": "暂未生成核心发现。",
        "risks": "暂未生成风险提示。",
        "actions": "暂未生成建议动作。",
    }

    normalized_content = content.replace("###", "").replace("##", "").strip()
    markers = {
        "summary": ["摘要：", "摘要:"],
        "findings": ["核心发现：", "核心发现:"],
        "risks": ["风险提示：", "风险提示:"],
        "actions": ["建议动作：", "建议动作:"],
    }

    positions = []
    for section_name, aliases in markers.items():
        for alias in aliases:
            index = normalized_content.find(alias)
            if index != -1:
                positions.append((index, section_name, alias))
                break

    if not positions:
        sections["summary"] = normalized_content or sections["summary"]
        return sections

    positions.sort(key=lambda item: item[0])
    for current_index, (start, section_name, alias) in enumerate(positions):
        content_start = start + len(alias)
        content_end = positions[current_index + 1][0] if current_index + 1 < len(positions) else len(normalized_content)
        sections[section_name] = normalized_content[content_start:content_end].strip() or sections[section_name]

    return sections
