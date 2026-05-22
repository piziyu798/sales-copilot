from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import pandas as pd

from utils.field_mapper import get_missing_required_fields


def prepare_analysis_data(
    dataframe: pd.DataFrame,
    mapped_fields: Dict[str, Optional[str]],
) -> pd.DataFrame:
    """
    将原始数据标准化为分析需要的列，并完成基础清洗。
    """
    missing_fields = get_missing_required_fields(mapped_fields)
    if missing_fields:
        missing_text = "、".join(missing_fields)
        raise ValueError(f"缺少关键字段：{missing_text}。请检查表头命名后重新上传。")

    working_df = dataframe.copy()

    standardized_df = pd.DataFrame()
    standardized_df["order_date"] = pd.to_datetime(
        working_df[mapped_fields["order_date"]],
        errors="coerce",
    )
    standardized_df["region"] = working_df[mapped_fields["region"]].astype("string").str.strip()
    standardized_df["sales_amount"] = pd.to_numeric(
        working_df[mapped_fields["sales_amount"]],
        errors="coerce",
    )

    if mapped_fields.get("order_id"):
        standardized_df["order_id"] = working_df[mapped_fields["order_id"]].astype("string").str.strip()

    if mapped_fields.get("category"):
        standardized_df["category"] = working_df[mapped_fields["category"]].astype("string").str.strip()

    standardized_df = standardized_df.dropna(subset=["order_date", "region", "sales_amount"])
    standardized_df = standardized_df[standardized_df["region"].str.len() > 0]
    standardized_df["order_date"] = standardized_df["order_date"].dt.date

    if standardized_df.empty:
        raise ValueError("清洗后没有可用于分析的有效数据，请检查日期、地区、销售额字段格式。")

    return standardized_df


def calculate_metrics(dataframe: pd.DataFrame) -> Dict[str, float]:
    """
    计算核心指标。
    """
    total_sales = float(dataframe["sales_amount"].sum())
    record_count = int(len(dataframe))

    if "order_id" in dataframe.columns:
        order_count = int(dataframe["order_id"].nunique())
    else:
        # 如果没有订单 ID 字段，则按记录数估算订单数，满足 MVP 要求。
        order_count = record_count

    return {
        "total_sales": total_sales,
        "order_count": order_count,
        "record_count": record_count,
    }


def build_trend_summary(dataframe: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """
    按日期聚合销售额，并输出适合传给 LLM 的摘要文本。
    """
    trend_df = (
        dataframe.groupby("order_date", as_index=False)["sales_amount"]
        .sum()
        .sort_values("order_date")
    )

    summary_lines = [
        f"{row.order_date}: 销售额 {row.sales_amount:,.0f}"
        for row in trend_df.itertuples(index=False)
    ]
    return trend_df, summary_lines


def build_region_summary(dataframe: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """
    按地区聚合销售额，并输出摘要文本。
    """
    region_df = (
        dataframe.groupby("region", as_index=False)["sales_amount"]
        .sum()
        .sort_values("sales_amount", ascending=False)
    )

    summary_lines = [
        f"{row.region}: 销售额 {row.sales_amount:,.0f}"
        for row in region_df.itertuples(index=False)
    ]
    return region_df, summary_lines


def build_category_summary(dataframe: pd.DataFrame) -> Optional[List[str]]:
    """
    如果存在品类字段，则按品类聚合销售额。
    """
    if "category" not in dataframe.columns:
        return None

    category_df = (
        dataframe.groupby("category", as_index=False)["sales_amount"]
        .sum()
        .sort_values("sales_amount", ascending=False)
    )

    if category_df.empty:
        return None

    return [
        f"{row.category}: 销售额 {row.sales_amount:,.0f}"
        for row in category_df.itertuples(index=False)
    ]


def generate_analysis_result(
    dataframe: pd.DataFrame,
    mapped_fields: Dict[str, Optional[str]],
) -> Dict[str, object]:
    """
    统一执行分析流程，便于在 app.py 中直接调用。
    """
    analysis_df = prepare_analysis_data(dataframe, mapped_fields)
    metrics = calculate_metrics(analysis_df)
    trend_df, trend_summary = build_trend_summary(analysis_df)
    region_df, region_summary = build_region_summary(analysis_df)
    category_summary = build_category_summary(analysis_df)

    return {
        "analysis_df": analysis_df,
        "metrics": metrics,
        "trend_df": trend_df,
        "region_df": region_df,
        "trend_summary": trend_summary,
        "region_summary": region_summary,
        "category_summary": category_summary,
    }
