import pandas as pd
import pytest

from sprawl.score import FLOOD_COLUMNS, add_scores


def scored(**changes):
    row = dict.fromkeys(FLOOD_COLUMNS, 0.5) | {
        "health_m": 500.0,
        "shelter_m": 1500.0,
        "in_2020_grid": True,
    }
    return add_scores(pd.DataFrame([row | changes])).iloc[0]


def test_the_middle_of_every_range_scores_fifty():
    row = scored()
    assert (row.exposure, row.access_gap, row.confidence) == (50, 50, "high")


@pytest.mark.parametrize(("share", "expected"), [(0.0, 0), (1.0, 100)])
def test_exposure_reaches_both_ends(share, expected):
    assert scored(**dict.fromkeys(FLOOD_COLUMNS, share)).exposure == expected


def test_exposure_ignores_flood_maps_that_miss_the_outline():
    row = scored(flood_2004=None, flood_2007=0.2, flood_2014=0.4, flood_2016=0.6)
    assert row.exposure == 40


@pytest.mark.parametrize(
    ("health", "shelter", "expected"),
    [(0.0, 0.0, 0), (2000.0, 2000.0, 100), (9000.0, 0.0, 50), (None, 0.0, 50), (None, None, 100)],
    ids=["at the door", "at the cap", "past the cap", "none mapped", "nothing mapped"],
)
def test_access_gap(health, shelter, expected):
    assert scored(health_m=health, shelter_m=shelter).access_gap == expected


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({"flood_2004": None}, "medium"),
        ({"health_m": None}, "medium"),
        ({"health_m": None, "shelter_m": None}, "medium"),
        ({"in_2020_grid": False}, "medium"),
        ({"in_2020_grid": None}, "medium"),
        ({"flood_2004": None, "in_2020_grid": False}, "low"),
        ({"flood_2004": None, "health_m": None, "in_2020_grid": None}, "low"),
    ],
)
def test_confidence_drops_with_each_kind_of_doubt(changes, expected):
    assert scored(**changes).confidence == expected


def test_missing_water_changes_nothing_because_water_is_not_scored():
    with_water, without = scored(water_m=10.0), scored(water_m=None)
    columns = ["exposure", "access_gap", "confidence"]
    assert with_water[columns].equals(without[columns])
