"""VoiceProfile domain model (VPC_Spec section 7.1, Canonical Definitions section 1)."""

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class VoiceProfile:
    voice_id: str
    display_name: str
    minimum_frequency: float
    maximum_frequency: float
    harmonic_profile: tuple[float, ...]
    formants: Mapping[str, tuple[float, float, float]]
    attack_seconds: float
    decay_seconds: float
    sustain_level: float
    release_seconds: float
    vibrato_enabled: bool
    vibrato_rate_hz: float
    vibrato_depth: float
    breathiness: float
    brightness: float
    reverb_amount: float
    consonant_intensity: float = 1.0
    pan: float = 0.0
    range_policy: str = "strict"
