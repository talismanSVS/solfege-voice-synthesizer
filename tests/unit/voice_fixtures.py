"""Shared voice-profile test helpers (valid JSON documents and file writers)."""

import json
from pathlib import Path
from typing import Any

BASELINE_FORMANTS = {
    "a": (800, 1150, 2900),
    "e": (500, 1700, 2500),
    "i": (300, 2200, 3000),
    "o": (500, 900, 2400),
}


def profile_json(**overrides: Any) -> dict[str, Any]:
    """A valid profile document in the VPC_Spec section 4 JSON shape."""
    doc: dict[str, Any] = {
        "voice_id": "custom",
        "display_name": "Custom Voice",
        "minimum_frequency": 200.0,
        "maximum_frequency": 600.0,
        "harmonics": [1.0, 0.5, 0.25],
        "formants": {k: list(v) for k, v in BASELINE_FORMANTS.items()},
        "adsr": {
            "attack_seconds": 0.07,
            "decay_seconds": 0.11,
            "sustain_level": 0.65,
            "release_seconds": 0.23,
        },
        "vibrato": {"enabled": True, "rate_hz": 5.5, "depth": 0.02},
        "breathiness": 0.15,
        "brightness": 0.45,
        "reverb_amount": 0.25,
    }
    doc.update(overrides)
    return doc


def write_profiles(directory: Path, *docs: dict[str, Any]) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    for doc in docs:
        (directory / f"{doc['voice_id']}.json").write_text(json.dumps(doc), encoding="utf-8")
    return directory
