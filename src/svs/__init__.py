"""Solfège Voice Synthesizer (SVS): public API.

Import the facade and the types it works with from this package; DSP and synthesis classes
are internal. Additions to ``__all__`` are compatible changes; removals or renames need
Product Owner approval.
"""

__version__ = "0.1.0"  # keep equal to pyproject.toml (a test checks this)

from svs.api import SolfegeVoiceSynthesizer
from svs.audio.buffer import AudioBuffer
from svs.composition.models import Composition, Track
from svs.domain.errors import (
    AudioError,
    ConfigurationError,
    InvalidDurationError,
    InvalidNoteError,
    PhoneticResolutionError,
    SolfegeMappingError,
    SVSError,
    SynthesisError,
    ValidationError,
    VoiceNotFoundError,
    VoiceRangeError,
)
from svs.domain.musical_event import MusicalEvent
from svs.domain.musical_note import MusicalNote
from svs.domain.voice_profile import VoiceProfile

__all__ = [
    "AudioBuffer",
    "AudioError",
    "Composition",
    "ConfigurationError",
    "InvalidDurationError",
    "InvalidNoteError",
    "MusicalEvent",
    "MusicalNote",
    "PhoneticResolutionError",
    "SVSError",
    "SolfegeMappingError",
    "SolfegeVoiceSynthesizer",
    "SynthesisError",
    "Track",
    "ValidationError",
    "VoiceNotFoundError",
    "VoiceProfile",
    "VoiceRangeError",
]
