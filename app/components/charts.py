"""Pure Plotly chart builders used by the Streamlit application."""

import colorsys
from functools import lru_cache

import numpy as np
import pandas as pd
import plotly.express as px

MUTED_ASSET_COLOR = "#808080"
PALETTE_RESERVED_COLORS = ("#00C853", "#FF1493", "#0E1117", "#FFFFFF")


@lru_cache(maxsize=16)
def _distinct_color_palette(size: int) -> tuple[str, ...]:
    """Build a stable, widely spaced palette, excluding strategy and theme colors."""
    if not size:
        return ()

    candidates = np.array(
        [
            tuple(round(channel * 255) for channel in colorsys.hsv_to_rgb(hue / 360, saturation, value))
            for hue in range(360)
            for saturation in (0.72, 0.86, 1.0)
            for value in (0.72, 0.86, 0.96)
        ],
        dtype=np.int32,
    )
    candidates = np.unique(candidates, axis=0)
    reserved = np.array(
        [
            tuple(int(color[index : index + 2], 16) for index in (1, 3, 5))
            for color in PALETTE_RESERVED_COLORS
        ],
        dtype=np.int32,
    )
    min_distances = np.square(candidates[:, None] - reserved).sum(axis=2).min(axis=1)
    min_distances[min_distances < 70**2] = -1

    palette = []
    for _ in range(size):
        index = int(np.argmax(min_distances))
        if min_distances[index] < 0:
            raise ValueError(f"Could not generate {size} distinct chart colors")
        color = candidates[index]
        palette.append("#" + "".join(f"{channel:02X}" for channel in color))
        distances = np.square(candidates - color).sum(axis=1)
        min_distances = np.minimum(min_distances, distances)
        min_distances[index] = -1
    return tuple(palette)


def fit_legend(fig, mobile: bool):
    """Place legends below charts on narrow screens."""
    if mobile:
        fig.update_layout(legend={"orientation": "h", "x": 0, "y": -0.12, "yanchor": "top"})
    return fig


def create_main_chart(
    compare_df: pd.DataFrame,
    line_names: dict[str, str],
    line_colors: dict[str, str],
    show_benchmarks: bool,
    mobile: bool,
    color_order: list[str] | None = None,
    benchmark_names: set[str] | None = None,
):
    """Create the strategy, asset, and optional benchmark comparison chart."""
    title = (
        "Strategy vs. benchmarks & assets (start = 1)"
        if show_benchmarks
        else "Strategy vs. assets held alone (start = 1)"
    )
    names = color_order or list(compare_df.columns)
    colors = dict(zip(names, _distinct_color_palette(len(names))))
    chart_colors = {
        name: color if name in (benchmark_names or set()) else MUTED_ASSET_COLOR
        for name, color in colors.items()
    }
    chart_colors.update({line_names[name]: line_colors[name] for name in line_names})
    fig = px.line(compare_df, log_y=True, title=title, color_discrete_map=chart_colors)
    legend_names = (benchmark_names or set()) | set(line_names.values())
    for trace in fig.data:
        trace.showlegend = trace.name in legend_names
    fig.update_traces(line_width=0.8, opacity=0.18)
    for benchmark in benchmark_names or ():
        fig.update_traces(
            line={"width": 2.4},
            opacity=1,
            selector={"name": benchmark},
        )
    for name, line_name in line_names.items():
        fig.update_traces(
            line={"width": 3.5, "color": line_colors[name]},
            opacity=1,
            selector={"name": line_name},
        )
    fig.update_layout(legend_title_text="", xaxis_title="", yaxis_title="", margin={"t": 60})
    return fit_legend(fig, mobile), colors


def create_drawdown_chart(results: dict, line_colors: dict[str, str], mobile: bool, both: bool):
    """Create a drawdown chart for one or both strategies."""
    if both:
        fig = px.line(
            pd.DataFrame({name: result.drawdown * 100 for name, result in results.items()}),
            title="Strategy drawdown (%)",
            color_discrete_map=line_colors,
        )
    else:
        drawdown = next(iter(results.values())).drawdown * 100
        fig = px.line(
            pd.DataFrame({"Strategy": drawdown}),
            title="Strategy drawdown (%)",
        )
    for name in results:
        line_name = name if both else "Strategy"
        fig.update_traces(
            line={"color": line_colors[name], "width": 3.5},
            selector={"name": line_name},
        )
    fig.update_layout(
        legend_title_text="",
        xaxis_title="",
        yaxis_title="",
        yaxis_ticksuffix="%",
        hovermode="x unified",
    )
    return fit_legend(fig, mobile) if both else fig


def create_composition_chart(result, label_map: dict, colors: dict, mobile: bool, strategy_name: str, both: bool):
    """Create a portfolio composition chart."""
    fig = px.area(
        result.composition.rename(columns=label_map) * 100,
        groupnorm="percent",
        title="Portfolio composition (%)" + (f" · {strategy_name}" if both else ""),
        color_discrete_map=colors,
    )
    fig.update_layout(legend_title_text="", xaxis_title="", yaxis_title="", yaxis_ticksuffix="%")
    return fit_legend(fig, mobile)
