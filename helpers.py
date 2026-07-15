"""
Shared helper functions for the Monad VDP Report
Author: Cortex Global
"""

from functools import lru_cache

import pandas as pd
import numpy as np

import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

FOUNDATION = "#4C78A8"
ORGANIC = "#59A14F"
GRADUATED = "#2E7D32"
UNDERWATER = "#D62728"
REMOVED = "#9E9E9E"
REFERENCE = "#F28E2B"

CATEGORY_COLOURS = {
    "No Data": "#9BA4B0",
    "Growing Ecosystem (>=10%)": "#836EF9",
    "Borderline(5-10%)": REFERENCE,
    "Not Growing (<5%)": "#A0055D"
}

BACKGROUND = "white"
GRID = "#ECECEC"

pio.templates.default = "plotly_white"

@lru_cache(maxsize=1)

def load_data():

    df = pd.read_csv("data/Vdp_dataset.csv")

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    return df

from sqlalchemy import create_engine

DB_PATH = "vdpdata.db"

@lru_cache(maxsize=1)

def get_engine():
    engine = create_engine(f"sqlite:///{DB_PATH}")

    df = load_data()
    df.to_sql(
        "vdp",
        engine,
        if_exists="replace",
        index=False
    )

    return engine

def human_number(x):

    if pd.isna(x):
        return ""

    x = float(x)

    if abs(x) >= 1_000_000_000:
        return f"{x/1e9:.2f}B"

    if abs(x) >= 1_000_000:
        return f"{x/1e6:.1f}M"

    if abs(x) >= 1_000:
        return f"{x/1e3:.1f}K"

    return f"{x:,.0f}"


def human_currency(x):

    if pd.isna(x):
        return ""

    return f"${x:,.0f}"

def style_figure(fig):

    fig.update_layout(

        font=dict(
            family="Inter",
            size=15,
            color="#2A2A2A"
        ),

        title=dict(
            font=dict(size=24)
        ),

        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0
        ),

        paper_bgcolor=BACKGROUND,
        plot_bgcolor=BACKGROUND,

        margin=dict(
            l=30,
            r=30,
            t=60,
            b=30
        ),

        hoverlabel=dict(
            bgcolor="white",
            font_size=14
        )
    )

    fig.update_xaxes(

        showgrid=False,
        zeroline=False

    )

    fig.update_yaxes(

        gridcolor=GRID,
        zeroline=False

    )

    return fig

def add_vertical_reference(fig, x, text):

    fig.add_vline(

        x=x,

        line_dash="dash",

        line_color=REFERENCE,

        annotation_text=text,

        annotation_position="top"

    )

    return fig


def add_horizontal_reference(fig, y, text):

    fig.add_hline(

        y=y,

        line_dash="dash",

        line_color=REFERENCE,

        annotation_text=text,

        annotation_position="right"

    )

    return fig

def metric(title, value):

    return f"""
<div class='metric-box'>
<div class='metric-value'>{value}</div>
<div class='metric-title'>{title}</div>
</div>
"""

def categorize_share(share):
    if pd.isna(share): return "No Data"
    if share >= 0.10: return "Growing Ecosystem (>=10%)"
    elif share <= 0.05: return "Borderline(5-10%)"
    else: return "Not Growing (<5%)"