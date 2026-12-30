import hashlib
import threading
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from sprawl import cli, sources
from sprawl import fetch as fetch_module
from sprawl.fetch import FetchError, fetch

BODY = b"PK\x03\x04" + b"settlement outlines" * 1000
DIGEST = hashlib.sha256(BODY).hexdigest()


@pytest.fixture
def server(monkeypatch):
    """A local site whose answers each test sets, as a list of (status, body, length)."""
    answers, requests, agents = [], [], []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            requests.append(self.path)
            agents.append(self.headers["User-Agent"])
            status, body, length = answers.pop(0) if len(answers) > 1 else answers[0]
            self.send_response(status)
            self.send_header("Content-Length", str(length or len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    site = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=site.serve_forever, daemon=True).start()
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    monkeypatch.setattr(fetch_module.time, "sleep", lambda seconds: None)
    site.answers, site.requests, site.agents = answers, requests, agents
    site.url = f"http://127.0.0.1:{site.server_port}/thing.zip"
    yield site
    site.shutdown()
    site.server_close()


@pytest.fixture
def source(server, make_source):
    source = make_source()
    # The manifest only accepts https, so point the finished record at the local site.
    object.__setattr__(source, "url", server.url)
    return source


@pytest.fixture
def pinned(source, monkeypatch):
    monkeypatch.setattr(sources.Source, "__post_init__", lambda self: None)
    return replace(source, sha256=DIGEST, bytes=len(BODY), retrieved="2026-12-30")


def test_pin_records_checksum_size_and_date(server, source, tmp_path, monkeypatch):
    monkeypatch.setattr(sources.Source, "__post_init__", lambda self: None)
    server.answers.append((200, BODY, None))
    result = fetch(source, tmp_path, pin=True)
    assert (result.sha256, result.bytes) == (DIGEST, len(BODY))
    assert result.retrieved
    assert (tmp_path / "thing.zip").read_bytes() == BODY


def test_an_unpinned_source_is_not_downloaded_without_pin(server, source, tmp_path):
    with pytest.raises(FetchError, match="--pin"):
        fetch(source, tmp_path)
    assert server.requests == []


def test_a_verified_file_is_not_downloaded_again(server, pinned, tmp_path):
    (tmp_path / "thing.zip").write_bytes(BODY)
    assert fetch(pinned, tmp_path) == pinned
    assert server.requests == []


def test_a_damaged_local_file_is_replaced(server, pinned, tmp_path):
    (tmp_path / "thing.zip").write_bytes(BODY[:50])
    server.answers.append((200, BODY, None))
    fetch(pinned, tmp_path)
    assert (tmp_path / "thing.zip").read_bytes() == BODY


@pytest.mark.parametrize("pin", [False, True])
def test_a_changed_file_is_refused_even_with_pin(server, pinned, tmp_path, pin):
    server.answers.append((200, BODY + b"changed", None))
    with pytest.raises(FetchError, match="manifest says"):
        fetch(pinned, tmp_path, pin=pin)
    assert list(tmp_path.iterdir()) == []


def test_an_error_page_is_not_pinned_as_data(server, source, tmp_path):
    server.answers.append((200, b"<html>Sorry</html>", None))
    with pytest.raises(FetchError, match="not a zip"):
        fetch(source, tmp_path, pin=True)
    assert list(tmp_path.iterdir()) == []


def test_a_cut_off_download_is_retried(server, pinned, tmp_path):
    server.answers += [(200, BODY[:100], len(BODY)), (200, BODY, None)]
    fetch(pinned, tmp_path)
    assert len(server.requests) == 2


def test_a_busy_server_is_retried_then_reported(server, pinned, tmp_path):
    server.answers.append((503, b"", None))
    with pytest.raises(FetchError, match="503, after 3 attempts"):
        fetch(pinned, tmp_path)
    assert len(server.requests) == 3


def test_it_does_not_use_the_default_name_that_the_world_bank_refuses(server, pinned, tmp_path):
    server.answers.append((200, BODY, None))
    fetch(pinned, tmp_path)
    assert "urllib" not in server.agents[0]


def test_a_missing_page_is_not_retried(server, pinned, tmp_path):
    server.answers.append((404, b"", None))
    with pytest.raises(FetchError, match="404"):
        fetch(pinned, tmp_path)
    assert len(server.requests) == 1


class TestCommand:
    @pytest.fixture(autouse=True)
    def workspace(self, tmp_path, monkeypatch, make_source):
        self.manifest = tmp_path / "sources.json"
        sources.save({"good": make_source("good"), "bad": make_source("bad")}, self.manifest)
        monkeypatch.setattr(cli, "MANIFEST", self.manifest)
        monkeypatch.setattr(cli, "RAW", tmp_path / "raw")

    def fake(self, monkeypatch):
        def fetch(source, raw, *, pin):
            if source.name == "bad":
                raise FetchError("the server answered 500")
            return replace(source, sha256=DIGEST, bytes=1, retrieved="2026-12-30")

        monkeypatch.setattr(cli, "fetch", fetch)

    def test_one_failure_fails_the_run_but_keeps_the_good_checksum(self, monkeypatch, capsys):
        self.fake(monkeypatch)
        assert cli.main(["fetch", "--pin"]) == 1
        saved = sources.load(self.manifest)
        assert (saved["good"].sha256, saved["bad"].sha256) == (DIGEST, None)
        assert "bad: the server answered 500" in capsys.readouterr().err

    def test_without_pin_the_manifest_is_left_alone(self, monkeypatch):
        self.fake(monkeypatch)
        before = self.manifest.read_text()
        assert cli.main(["fetch", "good"]) == 0
        assert self.manifest.read_text() == before

    def test_an_unknown_name_is_reported(self, capsys):
        assert cli.main(["fetch", "nope"]) == 2
        assert "nope" in capsys.readouterr().err
