"""Interpretation parameters kept in one JSON file."""
import json
from pathlib import Path


def load_params(path):
    return json.loads(Path(path).read_text())


def save_params(params, path):
    Path(path).write_text(json.dumps(params, indent=2) + "\n")
