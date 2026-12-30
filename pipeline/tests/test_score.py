import pandas as pd
import pytest

from sprawl.score import FLOOD_COLUMNS, SCORED_FLOODS, access_gap, add_scores


def scored(**changes):
    row = dict.fromkeys(FLOOD_COLUMNS, 0.5) | {
        "health_m": 500.0,
        "shelter_m": 1500.0,
        "mapped_places": 500,
    }
    return add_scores(pd.DataFrame([row | changes])).iloc[0]


def test_the_middle_of_every_range_scores_fifty():
    row = scored()
    assert (row.exposure, row.access_gap, row.confidence) == (50, 50, "medium")


@pytest.mark.parametrize(("share", "expected"), [(0.0, 0), (1.0, 100)])
def test_exposure_reaches_both_ends(share, expected):
    assert scored(**dict.fromkeys(FLOOD_COLUMNS, share)).exposure == expected


def test_exposure_ignores_flood_maps_that_miss_the_outline():
    assert scored(flood_2004=None, flood_2007=0.2, flood_2014=0.4).exposure == 30


@pytest.mark.parametrize("share", [0.0, 1.0, None])
def test_2016_changes_nothing_because_it_is_not_scored(share):
    columns = ["exposure", "flood_mapped", "access_gap", "confidence"]
    assert scored(flood_2016=share)[columns].equals(scored()[columns])


@pytest.mark.parametrize(
    ("shares", "expected"),
    [
        ((0.0, 0.0, 0.0), False),
        ((0.009, 0.009, 0.009), False),
        ((0.0, 0.01, 0.0), True),
        ((None, 0.0, 0.0), False),
        ((None, None, 0.3), True),
    ],
)
def test_flood_mapped_needs_one_percent_in_one_scored_map(shares, expected):
    row = scored(flood_2016=1.0, **dict(zip(SCORED_FLOODS, shares, strict=True)))
    assert row.flood_mapped == expected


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
        ({"flood_2004": None, "health_m": None}, "low"),
        ({"mapped_places": 100}, "medium"),
        ({"mapped_places": 99}, "low"),
        ({"mapped_places": 0, "health_m": None}, "low"),
    ],
)
def test_confidence_drops_with_each_kind_of_doubt(changes, expected):
    assert scored(**changes).confidence == expected


def test_missing_water_changes_nothing_because_water_is_not_scored():
    with_water, without = scored(water_m=10.0), scored(water_m=None)
    columns = ["exposure", "access_gap", "confidence"]
    assert with_water[columns].equals(without[columns])


def test_a_shorter_cap_counts_a_missing_service_as_that_cap():
    table = pd.DataFrame({"health_m": [500.0, 1500.0, None], "shelter_m": [500.0, 500.0, 0.0]})
    assert access_gap(table, cap=1000).tolist() == [50, 75, 50]
    assert access_gap(table, ["health_m"], cap=1000).tolist() == [50, 100, 100]
