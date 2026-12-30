from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "data" / "sources.json"
RAW = ROOT / "data" / "raw"
AUDIT_REPORT = ROOT / "docs" / "data-audit.md"
WEB_DATA = ROOT / "web" / "public" / "data"
