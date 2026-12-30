"""Tests how much the top of the ranking depends on choices we made ourselves.

The report holds counts only. The repository is public, and the ranking is not until the harm
review is done.
"""

from collections import Counter
from itertools import product

import pandas as pd

from .score import SCORED_DISTANCES, SCORED_FLOODS, access_gap, exposure, flood_mapped

TOP = 20
WIDER = 100
WEIGHTS = (30, 50, 70, 90)
CAPS_M = (1000, 2000)
FLOODS = {"all three years": SCORED_FLOODS} | {
    f"without {column[-4:]}": [other for other in SCORED_FLOODS if other != column]
    for column in SCORED_FLOODS
}
SERVICES = {
    "both services": SCORED_DISTANCES,
    "health only": ["health_m"],
    "schools and community centres only": ["shelter_m"],
}
DEFAULT = (50, 2000, "all three years", "both services")


def rank(table: pd.DataFrame, weight: int, cap: int, floods: str, services: str) -> pd.Series:
    """Priority by settlement id, highest first, in the same order as the map's list."""
    kept = table.set_index("id")[lambda rows: flood_mapped(rows, FLOODS[floods])]
    wet, far = exposure(kept, FLOODS[floods]), access_gap(kept, SERVICES[services], cap)
    priority = ((weight * wet + (100 - weight) * far) / 100).round(1)
    return priority.sort_index().sort_values(ascending=False, kind="stable")


def report(table: pd.DataFrame) -> str:
    choices = (WEIGHTS, CAPS_M, FLOODS, SERVICES)
    runs = {setting: rank(table, *setting) for setting in product(*choices)}
    default = runs[DEFAULT]
    top = set(default.index[:TOP])
    unserved = table.set_index("id").loc[default.index[:TOP], "health_m"].isna().sum()
    wider = [set(run.index[:WIDER]) for run in runs.values()]
    steady = sum(all(place in run for run in wider) for place in top)
    seen = Counter(place for run in runs.values() for place in run.index[:TOP])

    lines = [
        "# How steady the ranking is",
        "",
        "Written by `sprawl build`; do not edit.",
        "",
        f"The draft ranks {len(default)} of {len(table)} settlements. "
        f"The other {len(table) - len(default)} have no mapped flooding.",
        "",
        f"Of the top {TOP}, {unserved} have no hospital or clinic mapped within 2 km. That can be "
        "a gap in OpenStreetMap, not in services, so check it before trusting the order.",
        "",
        "## One change at a time",
        "",
        "The default is 50/50 weights, a 2 km cap, three flood years and both services.",
        "",
        f"| Change | Of the default top {TOP}, still there | Rank agreement |",
        "| --- | --- | --- |",
    ]
    for setting, run in runs.items():
        changed = [new for new, old in zip(setting, DEFAULT, strict=True) if new != old]
        if len(changed) == 1:
            kept = len(top & set(run.index[:TOP]))
            lines.append(f"| {_label(setting)} | {kept} | {_agreement(default, run):.2f} |")
    return "\n".join(
        [
            *lines,
            "",
            "Rank agreement runs from -1 to 1 (Spearman), over the settlements both rankings hold.",
            "",
            f"## All {len(runs)} combinations",
            "",
            f"- {sum(count == len(runs) for count in seen.values())} settlements are in the top "
            f"{TOP} every time.",
            f"- {sum(count >= len(runs) / 2 for count in seen.values())} are there at least half "
            "the time.",
            f"- {steady} of the default top {TOP} stay in the top {WIDER} every time.",
            f"- {len(seen)} different settlements reach the top {TOP} at least once.",
            "",
        ]
    )


def _label(setting: tuple) -> str:
    weight, cap, floods, services = setting
    if weight != DEFAULT[0]:
        return f"Weights {weight}% flooding, {100 - weight}% distance"
    if cap != DEFAULT[1]:
        return f"Distance capped at {cap // 1000} km"
    return (floods if floods != DEFAULT[2] else services).capitalize()


def _agreement(one: pd.Series, other: pd.Series) -> float:
    both = pd.concat([one, other], axis=1, join="inner").rank()
    return both.corr().iloc[0, 1]
