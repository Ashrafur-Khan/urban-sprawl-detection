"""Downloads a source and refuses any file that is not the one in the manifest."""

import hashlib
import shutil
import time
import urllib.error
import urllib.request
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from .sources import Source

ATTEMPTS = 3
TIMEOUT_S = 60
# The World Bank refuses Python's default name, so say plainly what is asking.
HEADERS = {"User-Agent": "open-data-fetch/0.1"}
ZIP = b"PK\x03\x04"
SIGNATURES = {"zip": (0, ZIP), "xlsx": (0, ZIP), "pdf": (0, b"%PDF"), "osm.pbf": (6, b"OSMHeader")}


class FetchError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def fetch(source: Source, raw: Path, *, pin: bool = False, attempts: int = ATTEMPTS) -> Source:
    """Return the source as downloaded. With `pin`, record its checksum if it has none."""
    if source.sha256 is None and not pin:
        raise FetchError("no checksum recorded yet, so run again with --pin to record one")
    target = raw / source.filename
    if source.sha256 and target.exists() and sha256(target) == source.sha256:
        return source

    raw.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    try:
        _download(source.url, partial, attempts)
        _check_signature(source, partial)
        digest = sha256(partial)
        if source.sha256 and digest != source.sha256:
            raise FetchError(f"checksum is {digest}, but the manifest says {source.sha256}")
        partial.replace(target)
    finally:
        partial.unlink(missing_ok=True)

    if source.sha256:
        return source
    today = datetime.now(UTC).date().isoformat()
    return replace(source, sha256=digest, bytes=target.stat().st_size, retrieved=today)


def _download(url: str, path: Path, attempts: int) -> None:
    request = urllib.request.Request(url, headers=HEADERS)
    for attempt in range(1, attempts + 1):
        try:
            with (
                urllib.request.urlopen(request, timeout=TIMEOUT_S) as response,
                path.open("wb") as file,
            ):
                shutil.copyfileobj(response, file)
                expected = response.headers.get("Content-Length")
            if expected is None or path.stat().st_size == int(expected):
                return
            reason = f"got {path.stat().st_size} of {expected} bytes"
        except urllib.error.HTTPError as error:
            error.close()
            reason = f"the server answered {error.code}"
            if error.code < 500 and error.code != 429:
                raise FetchError(reason) from error
        except OSError as error:
            reason = str(error)
        if attempt < attempts:
            time.sleep(2**attempt)
    raise FetchError(f"{reason}, after {attempts} attempts")


def _check_signature(source: Source, path: Path) -> None:
    """Catch an error page saved under the name of the file we asked for."""
    offset, signature = SIGNATURES[source.format]
    with path.open("rb") as file:
        file.seek(offset)
        if file.read(len(signature)) != signature:
            raise FetchError(f"the download is not a {source.format} file")
