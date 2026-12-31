import json

import pytest

from sprawl import sources
from sprawl.osm import EXPORTS
from sprawl.paths import MANIFEST


def test_the_real_manifest_loads_and_covers_what_the_score_needs():
    manifest = sources.load(MANIFEST)
    assert {"settlements_2017", *EXPORTS} <= set(manifest)
    assert {f"flood_{year}" for year in (2004, 2007, 2014, 2016)} <= set(manifest)


def test_every_pinned_source_has_a_full_record():
    for source in sources.load(MANIFEST).values():
        recorded = [source.sha256, source.bytes, source.retrieved]
        assert all(recorded) or not any(recorded), source.name


def test_saving_what_was_loaded_changes_nothing(tmp_path):
    copy = tmp_path / "sources.json"
    sources.save(sources.load(MANIFEST), copy)
    assert copy.read_text() == MANIFEST.read_text()


@pytest.mark.parametrize(
    "change", [{"url": "http://example.org/a.zip"}, {"format": "rar"}], ids=["http", "format"]
)
def test_unsafe_or_unknown_entries_are_refused(make_source, change):
    with pytest.raises(sources.ManifestError):
        make_source(**change)


@pytest.mark.parametrize("edit", [lambda e: e.pop("licence"), lambda e: e.update(typo=1)])
def test_missing_or_misspelt_fields_are_refused(tmp_path, edit):
    entry = json.loads(MANIFEST.read_text())["settlements_2017"]
    edit(entry)
    path = tmp_path / "sources.json"
    path.write_text(json.dumps({"settlements_2017": entry}))
    with pytest.raises(sources.ManifestError):
        sources.load(path)
