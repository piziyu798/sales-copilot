from __future__ import annotations

import re
from typing import Dict, List, Optional

import pandas as pd


FIELD_CANDIDATES: Dict[str, List[str]] = {
    "order_id": ["order_id", "订单id", "订单编号"],
    "order_date": ["order_date", "date", "日期", "下单日期"],
    "region": ["region", "区域", "地区", "省份"],
    "sales_amount": ["sales_amount", "sales", "amount", "销售额", "销售金额"],
    "category": ["category", "品类", "商品类别"],
}


def normalize_column_name(column_name: str) -> str:
    """
    将列名标准化，方便做中英文兼容匹配。
    """
    normalized = str(column_name).strip().lower()
    normalized = normalized.replace("（", "(").replace("）", ")")
    normalized = re.sub(r"[\s\-_()/]+", "", normalized)
    return normalized


def map_fields(dataframe: pd.DataFrame) -> Dict[str, Optional[str]]:
    """
    自动识别业务字段，返回 canonical_name -> original_column_name 映射。
    """
    normalized_columns = {
        original_name: normalize_column_name(original_name) for original_name in dataframe.columns
    }

    mapped_fields: Dict[str, Optional[str]] = {}
    for canonical_name, candidates in FIELD_CANDIDATES.items():
        mapped_fields[canonical_name] = _find_best_match(normalized_columns, candidates)

    return mapped_fields


def get_missing_required_fields(mapped_fields: Dict[str, Optional[str]]) -> List[str]:
    """
    返回缺失的关键字段中文名称。
    """
    required_fields = {
        "order_date": "日期字段",
        "region": "地区字段",
        "sales_amount": "销售额字段",
    }
    return [
        display_name
        for canonical_name, display_name in required_fields.items()
        if not mapped_fields.get(canonical_name)
    ]


def _find_best_match(
    normalized_columns: Dict[str, str],
    candidates: List[str],
) -> Optional[str]:
    normalized_candidates = [normalize_column_name(item) for item in candidates]

    for candidate in normalized_candidates:
        for original_name, normalized_name in normalized_columns.items():
            if normalized_name == candidate:
                return original_name

    for candidate in normalized_candidates:
        for original_name, normalized_name in normalized_columns.items():
            if candidate in normalized_name or normalized_name in candidate:
                return original_name

    return None
