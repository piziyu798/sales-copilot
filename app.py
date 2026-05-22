from __future__ import annotations

import os
from typing import Dict, Optional

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from utils.analyzer import generate_analysis_result
from utils.charts import create_region_sales_chart, create_sales_trend_chart
from utils.field_mapper import get_missing_required_fields, map_fields
from utils.file_parser import load_sales_file
from utils.llm_report import generate_sales_report, is_llm_configured


load_dotenv()

st.set_page_config(
    page_title="Sales Copilot",
    page_icon="📈",
    layout="wide",
)


def inject_custom_style() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(180deg, #eef3f8 0%, #f7f9fc 100%);
            color: #243b53;
        }
        .main .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
            max-width: 1500px;
        }
        .hero-card, .panel-card, .metric-card {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid #d9e2ec;
            border-radius: 18px;
            padding: 1rem 1.2rem;
            box-shadow: 0 12px 32px rgba(41, 73, 112, 0.08);
            margin-bottom: 1rem;
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 700;
            color: #1f3c5b;
            margin-bottom: 0.25rem;
        }
        .hero-subtitle {
            font-size: 1rem;
            color: #52667a;
            margin-bottom: 0;
        }
        .section-title {
            font-size: 1rem;
            font-weight: 700;
            color: #274c77;
            margin-bottom: 0.5rem;
        }
        .metric-card {
            text-align: left;
            min-height: 110px;
        }
        .metric-label {
            font-size: 0.9rem;
            color: #627d98;
            margin-bottom: 0.4rem;
        }
        .metric-value {
            font-size: 1.65rem;
            font-weight: 700;
            color: #102a43;
        }
        .field-item {
            padding: 0.45rem 0.6rem;
            border-radius: 12px;
            background: #f0f4f8;
            margin-bottom: 0.4rem;
            color: #334e68;
            font-size: 0.92rem;
        }
        .report-block {
            padding: 0.8rem 0.9rem;
            border-radius: 14px;
            background: #f8fbff;
            border: 1px solid #d9e7f5;
            margin-bottom: 0.8rem;
        }
        div[data-testid="stFileUploader"] section {
            border: 1px dashed #7b93af;
            border-radius: 16px;
            background: #f8fbff;
        }
        .stButton > button {
            width: 100%;
            border-radius: 12px;
            border: none;
            background: linear-gradient(135deg, #3b5b7a 0%, #587a9b 100%);
            color: white;
            font-weight: 600;
            padding: 0.7rem 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def initialize_state() -> None:
    defaults = {
        "raw_df": None,
        "mapped_fields": None,
        "analysis_result": None,
        "ai_report": None,
        "file_name": None,
        "parse_error": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_analysis_state(file_name: str) -> None:
    st.session_state["analysis_result"] = None
    st.session_state["ai_report"] = None
    st.session_state["file_name"] = file_name


def format_currency(value: float) -> str:
    return f"¥ {value:,.2f}"


def render_header() -> None:
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-title">Sales Copilot</div>
            <p class="hero-subtitle">上传销售数据，自动生成图表与销售洞察</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_field_mapping(mapped_fields: Optional[Dict[str, Optional[str]]]) -> None:
    st.markdown('<div class="section-title">字段自动识别</div>', unsafe_allow_html=True)
    if not mapped_fields:
        st.info("上传文件后，这里会显示自动识别结果。")
        return

    display_names = {
        "order_id": "订单 ID",
        "order_date": "日期字段",
        "region": "地区字段",
        "sales_amount": "销售额字段",
        "category": "品类字段",
    }
    for field_key, label in display_names.items():
        mapped_column = mapped_fields.get(field_key) or "未识别"
        st.markdown(
            f'<div class="field-item"><strong>{label}</strong>：{mapped_column}</div>',
            unsafe_allow_html=True,
        )


def render_metrics(metrics: Dict[str, float]) -> None:
    col1, col2, col3 = st.columns(3)
    metric_items = [
        ("总销售额", format_currency(metrics["total_sales"])),
        ("订单数", f"{metrics['order_count']:,}"),
        ("记录数", f"{metrics['record_count']:,}"),
    ]

    for column, (label, value) in zip([col1, col2, col3], metric_items):
        with column:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_ai_report(report: Optional[Dict[str, str]]) -> None:
    st.markdown('<div class="section-title">AI 洞察摘要</div>', unsafe_allow_html=True)
    if not report:
        st.info("完成分析后，这里会展示 AI 生成的销售洞察。")
        return

    sections = [
        ("摘要", report.get("summary", "")),
        ("核心发现", report.get("findings", "")),
        ("风险提示", report.get("risks", "")),
        ("建议动作", report.get("actions", "")),
    ]
    for title, content in sections:
        st.markdown(
            f"""
            <div class="report-block">
                <strong>{title}</strong><br />
                {content}
            </div>
            """,
            unsafe_allow_html=True,
        )


def build_llm_payload(analysis_result: Dict[str, object]) -> Dict[str, object]:
    return {
        "metrics": analysis_result["metrics"],
        "trend_summary": analysis_result["trend_summary"],
        "region_summary": analysis_result["region_summary"],
        "category_summary": analysis_result["category_summary"],
    }


def main() -> None:
    initialize_state()
    inject_custom_style()
    render_header()

    left_col, center_col, right_col = st.columns([1.05, 1.8, 1.15], gap="large")

    with left_col:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">上传销售文件</div>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "支持 CSV / XLSX 格式",
            type=["csv", "xlsx"],
            label_visibility="collapsed",
        )

        if uploaded_file is not None:
            new_file = st.session_state["file_name"] != uploaded_file.name
            if new_file:
                try:
                    raw_df = load_sales_file(uploaded_file)
                    mapped_fields = map_fields(raw_df)
                    st.session_state["raw_df"] = raw_df
                    st.session_state["mapped_fields"] = mapped_fields
                    st.session_state["parse_error"] = None
                    reset_analysis_state(uploaded_file.name)
                except Exception as exc:
                    st.session_state["raw_df"] = None
                    st.session_state["mapped_fields"] = None
                    st.session_state["analysis_result"] = None
                    st.session_state["ai_report"] = None
                    st.session_state["file_name"] = uploaded_file.name
                    st.session_state["parse_error"] = str(exc)

        if st.session_state["file_name"]:
            st.success(f"当前文件：{st.session_state['file_name']}")
        else:
            st.caption("你也可以使用项目中的示例文件进行体验。")

        if st.session_state["parse_error"]:
            st.error(st.session_state["parse_error"])

        render_field_mapping(st.session_state["mapped_fields"])

        missing_fields = []
        if st.session_state["mapped_fields"]:
            missing_fields = get_missing_required_fields(st.session_state["mapped_fields"])

        if missing_fields:
            st.warning(f"无法开始分析，缺少关键字段：{'、'.join(missing_fields)}")

        if st.button(
            "开始分析",
            disabled=(
                st.session_state["raw_df"] is None
                or bool(missing_fields)
                or bool(st.session_state["parse_error"])
            ),
        ):
            try:
                analysis_result = generate_analysis_result(
                    st.session_state["raw_df"],
                    st.session_state["mapped_fields"],
                )
                st.session_state["analysis_result"] = analysis_result
                llm_payload = build_llm_payload(analysis_result)
                st.session_state["ai_report"] = generate_sales_report(llm_payload)
                st.success("分析完成，右侧已生成 AI 洞察。")
            except Exception as exc:
                st.session_state["analysis_result"] = None
                st.session_state["ai_report"] = None
                st.error(str(exc))

        if not is_llm_configured():
            st.info("未配置 API Key，分析结果仍可查看图表与指标，但暂无法生成 AI 洞察。")

        st.markdown("</div>", unsafe_allow_html=True)

    with center_col:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">数据预览</div>', unsafe_allow_html=True)
        raw_df = st.session_state["raw_df"]
        if isinstance(raw_df, pd.DataFrame):
            st.dataframe(raw_df.head(10), use_container_width=True, hide_index=True)
        else:
            st.info("上传文件后，将在这里展示前 10 行数据。")
        st.markdown("</div>", unsafe_allow_html=True)

        analysis_result = st.session_state["analysis_result"]
        if analysis_result:
            st.markdown('<div class="panel-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">数据概览</div>', unsafe_allow_html=True)
            render_metrics(analysis_result["metrics"])
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('<div class="panel-card">', unsafe_allow_html=True)
            trend_chart = create_sales_trend_chart(analysis_result["trend_df"])
            st.plotly_chart(trend_chart, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('<div class="panel-card">', unsafe_allow_html=True)
            region_chart = create_region_sales_chart(analysis_result["region_df"])
            st.plotly_chart(region_chart, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.markdown('<div class="panel-card">', unsafe_allow_html=True)
            st.info("点击“开始分析”后，这里会展示核心指标和图表。")
            st.markdown("</div>", unsafe_allow_html=True)

    with right_col:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        render_ai_report(st.session_state["ai_report"])
        st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
