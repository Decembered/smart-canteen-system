import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from app.utils import PLOTLY_FONT, PLOTLY_TEMPLATE


def _apply_layout(fig, title=None, height=450):
    layout_kwargs = dict(
        font=PLOTLY_FONT,
        template=PLOTLY_TEMPLATE,
        height=height,
        margin=dict(l=60, r=30, t=50, b=50),
    )
    if title:
        layout_kwargs["title"] = dict(text=title, font_size=16, x=0.5)
    fig.update_layout(**layout_kwargs)
    return fig


def _safe_value(v, default=0):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return default
    return v


def create_gauge(value, max_value, title, color="green"):
    value = _safe_value(value, 0)
    max_value = _safe_value(max_value, 100)
    if max_value == 0:
        max_value = 100

    ratio = value / max_value
    if ratio >= 0.9:
        bar_color = "#e53935"
        level = "拥挤"
    elif ratio >= 0.65:
        bar_color = "#fb8c00"
        level = "较忙"
    else:
        bar_color = "#43a047"
        level = "正常"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={
            "suffix": f" 人 ({level})",
            "font": {"size": 20},
        },
        gauge={
            "axis": {"range": [0, max_value], "ticksuffix": ""},
            "bar": {"color": bar_color, "thickness": 0.3},
            "steps": [
                {"range": [0, max_value * 0.65], "color": "#e8f5e9"},
                {"range": [max_value * 0.65, max_value * 0.9], "color": "#fff3e0"},
                {"range": [max_value * 0.9, max_value], "color": "#ffebee"},
            ],
            "threshold": {
                "line": {"color": "black", "width": 2},
                "thickness": 0.8,
                "value": value,
            },
        },
        title={"text": f"<b>{title}</b>", "font": {"size": 15}},
    ))
    fig.update_layout(height=250, margin=dict(l=20, r=20, t=50, b=20))
    return fig


def create_trend_line(df, x, y, title=None, color=None, labels=None):
    fig = px.line(df, x=x, y=y, color=color, markers=True, labels=labels or {})
    return _apply_layout(fig, title)


def create_bar(df, x, y, title=None, color=None, orientation="v", labels=None):
    fig = px.bar(df, x=x, y=y, color=color, orientation=orientation, labels=labels or {})
    return _apply_layout(fig, title)


def create_scatter(df, x, y, title=None, color=None, trendline=None, labels=None):
    fig = px.scatter(df, x=x, y=y, color=color, trendline=trendline, labels=labels or {})
    return _apply_layout(fig, title)


def create_heatmap(z, x, y, title=None, color_scale="YlOrRd"):
    z_clean = []
    for row in z:
        z_clean.append([_safe_value(v, 0) for v in row])

    x_clean = [str(v)[:10] for v in x]
    y_clean = [str(v)[:10] for v in y]

    text = [[f"{v:.0f}" for v in row] for row in z_clean]
    fig = go.Figure(go.Heatmap(
        z=z_clean, x=x_clean, y=y_clean,
        colorscale=color_scale,
        text=text,
        texttemplate="%{text}",
        hovertemplate="x: %{x}<br>y: %{y}<br>值: %{z:.1f}<extra></extra>",
    ))
    return _apply_layout(fig, title)


def create_pie(df, names, values, title=None):
    fig = px.pie(df, names=names, values=values, hole=0.35)
    fig.update_traces(textinfo="percent+label", textfont_size=13)
    return _apply_layout(fig, title, height=380)


def create_dual_axis(df, x, y1, y2, title=None, y1_name="y1", y2_name="y2"):
    y1_vals = df[y1].fillna(0).tolist()
    y2_vals = df[y2].fillna(0).tolist()

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df[x], y=y1_vals, name=y1_name,
        marker_color="rgba(66, 133, 244, 0.6)", yaxis="y",
    ))
    fig.add_trace(go.Scatter(
        x=df[x], y=y2_vals, name=y2_name,
        mode="lines+markers", line=dict(color="#e53935", width=2), yaxis="y2",
    ))
    fig.update_layout(
        yaxis=dict(title=y1_name, side="left"),
        yaxis2=dict(title=y2_name, side="right", overlaying="y"),
        legend=dict(x=0.01, y=0.99),
    )
    return _apply_layout(fig, title)


def create_box(df, x, y, title=None, labels=None):
    fig = px.box(df, x=x, y=y, labels=labels or {})
    return _apply_layout(fig, title)


def create_histogram(df, x, title=None, nbins=30, labels=None):
    fig = px.histogram(df, x=x, nbins=nbins, labels=labels or {})
    return _apply_layout(fig, title)
