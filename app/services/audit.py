
import json
import logging

from datetime import datetime, timezone
from pathlib import Path


# Store audit logs in the project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = PROJECT_ROOT / "logs"
AUDIT_FILE = LOG_DIR / "audit.jsonl"

LOG_DIR.mkdir(parents=True, exist_ok=True)


def log_interaction(
    question: str,
    source: str,
    status: str,
    duration_seconds: float,
):
    """
    Record an Agentic RAG interaction.
    Each interaction is stored as one JSON line.
    """

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "question": question,
        "source": source,
        "status": status,
        "duration_seconds": round(duration_seconds, 3),
    }

    try:
        with AUDIT_FILE.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")

    except OSError:
        logging.exception("Failed to write audit log.")
