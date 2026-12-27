"""Which picture stands on which page of the board (pictures.json)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GENERAL = {"page": "GFX_report_event_generic_read_write", "laboratory": "GFX_report_event_generic_research_lab"}
TABLE = json.loads((HERE / "pictures.json").read_text(encoding="utf-8"))


def sprite(key):
    return TABLE["existing"].get(key) or f"GFX_report_event_sv_{key}"


def picture(event, general="page"):
    """The sprite for an event id such as USA_SVB.21; the general one if no honest match exists."""
    key = TABLE["pages"].get(event)
    return sprite(key) if key else GENERAL[general]
