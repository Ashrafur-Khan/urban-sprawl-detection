import pandas as pd
import pytest

from sprawl.stability import DEFAULT, rank, report


def table(count, **changes):
    """Settlements in falling order of flooding, all 500 m from both services."""
    shares = [1 - n / (count * 2) for n in range(count)]
    columns = {f"flood_{year}": shares for year in (2004, 2007, 2014, 2016)}
    ids = [f"{n:04}" for n in range(count)]
    return pd.DataFrame({"id": ids, **columns, "health_m": 500.0, "shelter_m": 500.0} | changes)


def test_the_default_run_matches_the_rule_in_the_browser():
    row = table(1, flood_2004=[0.5], flood_2007=[0.5], flood_2014=[0.5])
    assert rank(row, *DEFAULT).to_dict() == {"0000": 37.5}


def test_ties_keep_the_order_of_the_ids():
    same = table(3, flood_2004=0.5, flood_2007=0.5, flood_2014=0.5).iloc[::-1]
    assert rank(same, *DEFAULT).index.tolist() == ["0000", "0001", "0002"]


def test_leaving_a_year_out_also_moves_settlements_out_of_the_ranking():
    only_2004 = table(1, flood_2007=0.0, flood_2014=0.0)
    assert len(rank(only_2004, *DEFAULT)) == 1
    assert rank(only_2004, 50, 2000, "without 2004", "both services").empty


def test_one_service_ignores_the_other():
    far_from_schools = table(1, shelter_m=[None])
    assert rank(far_from_schools, 0, 2000, "all three years", "health only").iloc[0] == 25


def test_a_ranking_that_never_moves_reads_as_steady():
    text = report(table(30))
    assert "ranks 30 of 30" in text
    assert "| Weights 90% flooding, 10% distance | 20 | 1.00 |" in text
    assert "- 20 settlements are in the top 20 every time." in text
    assert "- 20 different settlements reach the top 20 at least once." in text


def test_the_report_names_no_settlement(square):
    places = table(150).assign(id=[f"secret-{n:03}" for n in range(150)])
    assert "secret" not in report(places)


@pytest.mark.parametrize("missing", [0, 5])
def test_missing_clinics_at_the_top_are_counted(missing):
    metres = [None] * missing + [500.0] * (30 - missing)
    assert f"Of the top 20, {missing} have no hospital" in report(table(30, health_m=metres))
