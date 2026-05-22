from __future__ import annotations

from io import BytesIO
from typing import BinaryIO

import pandas as pd


SUPPORTED_EXTENSIONS = (".csv", ".xlsx")


def load_sales_file(uploaded_file: BinaryIO) -> pd.DataFrame:
    """
    解析用户上传的 CSV / Excel 文件。

    参数:
        uploaded_file: Streamlit 上传组件返回的文件对象。

    返回:
        清洗后的 DataFrame。
    """
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".csv"):
        dataframe = pd.read_csv(uploaded_file)
    elif file_name.endswith(".xlsx"):
        dataframe = pd.read_excel(BytesIO(uploaded_file.getvalue()))
    else:
        raise ValueError("仅支持上传 CSV 或 XLSX 文件。")

    return clean_dataframe(dataframe)


def clean_dataframe(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    做 MVP 所需的基础数据清洗。

    说明:
    - 移除全空行和全空列
    - 统一列名中的前后空格
    - 对字符串值做 trim
    """
    if dataframe.empty:
        raise ValueError("文件内容为空，请上传包含销售数据的文件。")

    cleaned_df = dataframe.copy()
    cleaned_df = cleaned_df.dropna(how="all").dropna(axis=1, how="all")
    cleaned_df.columns = [str(column).strip() for column in cleaned_df.columns]

    for column in cleaned_df.select_dtypes(include=["object"]).columns:
        cleaned_df[column] = cleaned_df[column].astype(str).str.strip()
        cleaned_df[column] = cleaned_df[column].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})

    if cleaned_df.empty or cleaned_df.columns.empty:
        raise ValueError("文件清洗后无有效数据，请检查文件内容。")

    return cleaned_df
