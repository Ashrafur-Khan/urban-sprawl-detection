"""The manifest: one entry per download, with its link, licence and checksum."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

FORMATS = {"zip", "xlsx", "pdf", "osm.pbf"}


class ManifestError(ValueError):
    pass


@dataclass(frozen=True)
class Source:
    name: str
    title: str
    used_for: str
    page: str
    url: str
    licence: str
    published: str
    format: str
    retrieved: str | None
    bytes: int | None
    sha256: str | None

    def __post_init__(self):
        if not self.url.startswith("https://"):
            raise ManifestError(f"{self.name}: the link must use https")
        if self.format not in FORMATS:
            raise ManifestError(f"{self.name}: unknown format {self.format!r}")

    @property
    def filename(self) -> str:
        return f"{self.name}.{self.format}"


def load(path: Path) -> dict[str, Source]:
    entries = json.loads(path.read_text())
    try:
        return {name: Source(name=name, **entry) for name, entry in entries.items()}
    except TypeError as error:
        raise ManifestError(f"{path.name}: {error}") from error


def save(sources: dict[str, Source], path: Path) -> None:
    entries = {name: asdict(source) for name, source in sources.items()}
    for entry in entries.values():
        del entry["name"]
    path.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n")
