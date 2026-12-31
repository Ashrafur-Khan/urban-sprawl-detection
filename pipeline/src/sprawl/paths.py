from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "data" / "sources.json"
RAW = ROOT / "data" / "raw"
AUDIT_REPORT = ROOT / "docs" / "data-audit.md"
STABILITY_REPORT = ROOT / "docs" / "stability.md"
SAMPLE_DATA = ROOT / "web" / "public" / "data"
# The public site publishes this one.
REAL_DATA = ROOT / "web" / "real" / "data"
