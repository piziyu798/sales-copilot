from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


PRIMARY_BLUE = "#4B6B8A"
SECONDARY_BLUE = "#8AA4BF"
GRID_COLOR = "#D9E2EC"
BACKGROUND_COLOR = "#F6F8FB"


def _apply_common_layout(figure: go.Figure, title: str) -> go.Figure:
    figure.update_layout(
        title=title,
        title_font=dict(size=18, color="#274060"),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor=BACKGROUND_COLOR,
        margin=dict(l=24, r=24, t=56, b=24),
        font=dict(color="#334E68"),
        xaxis=dict(showgrid=False, linecolor=GRID_COLOR),
        yaxis=dict(showgrid=True, gridcolor=GRID_COLOR, zeroline=False),
    )
    return figure


def create_sales_trend_chart(trend_df: pd.DataFrame) -> go.Figure:
    """
    创建销售趋势折线图。
    """
    figure = px.line(
        trend_df,
        x="order_date",
        y="sales_amount",
        markers=True,
    )
    figure.update_traces(line=dict(color=PRIMARY_BLUE, width=3), marker=dict(size=8))
    return _apply_common_layout(figure, "销售趋势")


def create_region_sales_chart(region_df: pd.DataFrame) -> go.Figure:
    """
    创建地区销售分布柱状图。
    """
    figure = px.bar(
        region_df,
        x="region",
        y="sales_amount",
        color_discrete_sequence=[SECONDARY_BLUE],
    )
    figure.update_traces(marker_line_color=PRIMARY_BLUE, marker_line_width=1)
    return _apply_common_layout(figure, "地区销售分布")
