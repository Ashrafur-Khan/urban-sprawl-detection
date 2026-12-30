"""The draft score. The 2 km cap, the averages and the confidence rule are our own choices.

The browser combines exposure and access gap into the priority, so that is not done here.
"""

import pandas as pd

FLOOD_YEARS = (2004, 2007, 2014, 2016)
FLOOD_COLUMNS = [f"flood_{year}" for year in FLOOD_YEARS]
# The 2016 map marks flooding in 1 of 1,624 settlements, so it is shown and not scored.
SCORED_FLOODS = [f"flood_{year}" for year in (2004, 2007, 2014)]
MIN_FLOODED = 0.01
SCORED_DISTANCES = ["health_m", "shelter_m"]
CAP_M = 2000
# With fewer places of any kind mapped within the cap, a missing clinic says more about the map.
MIN_PLACES = 100


def exposure(table: pd.DataFrame, floods: list[str] = SCORED_FLOODS) -> pd.Series:
    """Mean share flooded, 0 to 100, over the scored maps that cover the settlement.

    Flooded means river and open water only. The maps leave out permanent water, and they
    miss most water between buildings.
    """
    return (table[floods].mean(axis=1) * 100).round(1)


def flood_mapped(table: pd.DataFrame, floods: list[str] = SCORED_FLOODS) -> pd.Series:
    """Whether any scored map shows at least 1% flooded.

    The rest get a group of their own. Ranked together they would all tie at zero and look
    safe, when the maps may only have missed the water.
    """
    return table[floods].ge(MIN_FLOODED).any(axis=1)


def access_gap(
    table: pd.DataFrame, distances: list[str] = SCORED_DISTANCES, cap: int = CAP_M
) -> pd.Series:
    """Mean distance to health and shelter as a share of the cap, 0 to 100.

    A missing distance means none is mapped within the cap, so it counts as the full cap.
    """
    capped = table[distances].fillna(cap).clip(upper=cap)
    return (capped.mean(axis=1) / cap * 100).round(1)


def confidence(table: pd.DataFrame) -> pd.Series:
    """One doubt for a missing flood map and one for a missing service. Two make it low.

    Never above medium for now, because OpenStreetMap has only about a third of the city's
    registered private hospitals and clinics. Raise the first label once that improves.

    Always low where OpenStreetMap is nearly empty, because then no distance can be trusted.
    """
    missing = [table[columns].isna().any(axis=1) for columns in (SCORED_FLOODS, SCORED_DISTANCES)]
    doubts = missing[0].astype(int) + missing[1].astype(int)
    doubts = doubts.mask(table["mapped_places"] < MIN_PLACES, 2)
    return doubts.map({0: "medium", 1: "medium", 2: "low"})


def add_scores(table: pd.DataFrame) -> pd.DataFrame:
    return table.assign(
        exposure=exposure(table),
        flood_mapped=flood_mapped(table),
        access_gap=access_gap(table),
        confidence=confidence(table),
    )
