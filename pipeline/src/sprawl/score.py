"""The draft score. The 2 km cap, the averages and the confidence rule are our own choices.

The browser combines exposure and access gap into the priority, so that is not done here.
"""

import pandas as pd

FLOOD_YEARS = (2004, 2007, 2014, 2016)
FLOOD_COLUMNS = [f"flood_{year}" for year in FLOOD_YEARS]
SCORED_DISTANCES = ["health_m", "shelter_m"]
CAP_M = 2000


def exposure(table: pd.DataFrame) -> pd.Series:
    """Mean share of the outline flooded, 0 to 100, over the flood maps that cover it."""
    return (table[FLOOD_COLUMNS].mean(axis=1) * 100).round(1)


def access_gap(table: pd.DataFrame) -> pd.Series:
    """Mean distance to health and shelter as a share of the cap, 0 to 100.

    A missing distance means none is mapped within the cap, so it counts as the full cap.
    """
    capped = table[SCORED_DISTANCES].fillna(CAP_M).clip(upper=CAP_M)
    return (capped.mean(axis=1) / CAP_M * 100).round(1)


def confidence(table: pd.DataFrame) -> pd.Series:
    """High with no doubts, medium with one, low with two or more."""
    doubts = (
        table[FLOOD_COLUMNS].isna().any(axis=1).astype(int)
        + table[SCORED_DISTANCES].isna().any(axis=1).astype(int)
        + (table["in_2020_grid"] != True).astype(int)  # noqa: E712 (unknown is a doubt too)
    )
    return doubts.map(lambda count: ("high", "medium", "low")[min(count, 2)])


def add_scores(table: pd.DataFrame) -> pd.DataFrame:
    return table.assign(
        exposure=exposure(table), access_gap=access_gap(table), confidence=confidence(table)
    )
