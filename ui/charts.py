from __future__ import annotations

import plotly.graph_objects as go


CHART_SURFACE = "#172337"
CHART_ELEVATED = "#1E293B"
CHART_TEXT = "#F8FAFC"
CHART_SECONDARY = "#CBD5E1"
CHART_GRID = "#334155"


def apply_dark_chart_theme(
    figure: go.Figure,
    height: int = 360,
    margin: dict | None = None,
) -> go.Figure:
    figure.update_layout(
        template="plotly_dark",
        paper_bgcolor=CHART_SURFACE,
        plot_bgcolor=CHART_SURFACE,
        font={"family": "Inter, Manrope, sans-serif", "color": CHART_TEXT},
        title={"font": {"color": CHART_TEXT}},
        legend={"font": {"color": CHART_SECONDARY}},
        hoverlabel={
            "bgcolor": CHART_ELEVATED,
            "bordercolor": CHART_GRID,
            "font": {"color": CHART_TEXT},
        },
        margin=margin or {"l": 48, "r": 24, "t": 28, "b": 48},
        height=height,
    )
    figure.update_xaxes(
        tickfont={"color": CHART_SECONDARY},
        title_font={"color": CHART_SECONDARY},
        gridcolor=CHART_GRID,
        zerolinecolor=CHART_GRID,
        linecolor=CHART_GRID,
    )
    figure.update_yaxes(
        tickfont={"color": CHART_SECONDARY},
        title_font={"color": CHART_SECONDARY},
        gridcolor=CHART_GRID,
        zerolinecolor=CHART_GRID,
        linecolor=CHART_GRID,
    )
    return figure
