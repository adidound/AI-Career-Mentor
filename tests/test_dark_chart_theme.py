import plotly.graph_objects as go

from ui.charts import apply_dark_chart_theme
from ui.theme import THEMES, get_theme, initialize_theme


def test_dark_chart_theme_uses_consistent_surface_and_text_colors():
    figure = apply_dark_chart_theme(
        go.Figure(go.Bar(x=[1], y=["Python"])),
        height=400,
    )

    assert figure.layout.paper_bgcolor == "#172337"
    assert figure.layout.plot_bgcolor == "#172337"
    assert figure.layout.font.color == "#F8FAFC"
    assert figure.layout.title.font.color == "#F8FAFC"
    assert figure.layout.xaxis.tickfont.color == "#CBD5E1"
    assert figure.layout.xaxis.gridcolor == "#334155"
    assert figure.layout.legend.font.color == "#CBD5E1"
    assert figure.layout.hoverlabel.bgcolor == "#1E293B"
    assert figure.layout.height == 400


def test_theme_is_dark_only_while_retaining_light_tokens():
    assert initialize_theme() == "Dark"
    assert get_theme()["background"] == "#0B1120"
    assert get_theme()["sidebar"] == "#111827"
    assert get_theme()["accent"] == "#4F46E5"
    assert THEMES["Light"]["background"] == "#F1F5F9"
