from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "data" / "sources.json"
RAW = ROOT / "data" / "raw"
AUDIT_REPORT = ROOT / "docs" / "data-audit.md"
STABILITY_REPORT = ROOT / "docs" / "stability.md"
SAMPLE_DATA = ROOT / "web" / "public" / "data"
# Git ignores this one. The real ranking stays private until the harm review.
REAL_DATA = ROOT / "web" / "real" / "data"
