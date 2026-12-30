import argparse
import sys

from . import audit, export, sample, sources
from .fetch import FetchError, fetch
from .paths import AUDIT_REPORT, MANIFEST, RAW, WEB_DATA


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sprawl", description="Data pipeline for the Dhaka map")
    commands = parser.add_subparsers(dest="command", required=True)

    fetch_parser = commands.add_parser("fetch", help="download every source and verify it")
    fetch_parser.add_argument("names", nargs="*", help="only these sources")
    fetch_parser.add_argument("--pin", action="store_true", help="record checksums still missing")
    commands.add_parser("audit", help="describe the downloads in docs/data-audit.md")
    commands.add_parser("sample", help="write the made-up settlements the map uses for now")

    args = parser.parse_args(argv)
    if args.command == "fetch":
        return _fetch(args.names, args.pin)
    if args.command == "audit":
        AUDIT_REPORT.write_text(audit.report(sources.load(MANIFEST), RAW))
        print(f"wrote {AUDIT_REPORT}")
    else:
        export.write(*sample.build(), WEB_DATA)
        print(f"wrote {WEB_DATA}")
    return 0


def _fetch(names: list[str], pin: bool) -> int:
    """Try every source, so one dead link does not hide the state of the others."""
    manifest = sources.load(MANIFEST)
    if unknown := set(names) - set(manifest):
        print(f"unknown source: {', '.join(sorted(unknown))}", file=sys.stderr)
        return 2
    failed = False
    for name in names or list(manifest):
        try:
            manifest[name] = fetch(manifest[name], RAW, pin=pin)
            if pin:
                sources.save(manifest, MANIFEST)
            print(f"ok      {name}")
        except FetchError as error:
            failed = True
            print(f"failed  {name}: {error}", file=sys.stderr)
    return int(failed)
