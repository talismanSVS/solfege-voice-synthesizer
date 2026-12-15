"""Public Python API (TDD section 34, TSD section 38, SRS-API-001 to 005).

``SolfegeVoiceSynthesizer`` is a thin facade over the parser, scheduler, renderer, voice
registry and WAV adapter. SRS names map to these: ``load_voice`` is ``get_voice`` and
``render_sequence`` is ``render_composition``.

Every invalid argument raises a subclass of ``SVSError`` (never TypeError, ValueError or an
OS error) for ordinary Python inputs.
"""

from __future__ import annotations

from pathlib import Path

from svs.audio.buffer import AudioBuffer
from svs.audio.mixer import validate_mix_options
from svs.audio.wav import WavOutputAdapter
from svs.composition.models import Composition, Track
from svs.composition.parser import CompositionParser
from svs.composition.renderer import OfflineRenderer
from svs.composition.scheduler import CompositionScheduler
from svs.domain.errors import ConfigurationError
from svs.domain.musical_event import MusicalEvent
from svs.domain.musical_note import MusicalNote
from svs.domain.note_parser import NoteParser
from svs.domain.numeric import short_repr
from svs.domain.solfege_result import SolfegeResult
from svs.domain.voice_profile import VoiceProfile
from svs.solfege.mapper import FixedDoMapper
from svs.voices.registry import VoiceRegistry

# The voice profiles shipped in the wheel (svs/voices/profiles, built from config/voices) take
# precedence; a source checkout falls back to the repository's config/voices.
_PACKAGED_VOICES = Path(__file__).resolve().parent / "voices" / "profiles"
_CHECKOUT_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"
DEFAULT_VOICES_DIRECTORY = _PACKAGED_VOICES if _PACKAGED_VOICES.is_dir() else _CHECKOUT_VOICES


class SolfegeVoiceSynthesizer:
    """Application-level operations; stateless after construction."""

    def __init__(
        self,
        voices_directory: str | Path | None = None,
        sample_rate: int = 44100,
        reverb_decay_seconds: float = 1.5,
    ) -> None:
        if voices_directory is None:
            if not DEFAULT_VOICES_DIRECTORY.is_dir():
                raise ConfigurationError(
                    "a voices directory is required: the default voice profiles were not found "
                    "in this installation"
                )
            voices_directory = DEFAULT_VOICES_DIRECTORY
        if isinstance(voices_directory, bool) or not isinstance(  # pyright: ignore[reportUnnecessaryIsInstance]
            voices_directory, (str, Path)
        ):
            raise ConfigurationError(
                f"voices_directory must be a string or Path, got {short_repr(voices_directory)}"
            )
        self._voices = VoiceRegistry(voices_directory)
        self._renderer = OfflineRenderer(self._voices, sample_rate, reverb_decay_seconds)

    def list_voices(self) -> tuple[str, ...]:
        """Voice ids, sorted."""
        return tuple(sorted(profile.voice_id for profile in self._voices.list()))

    def get_voice(self, voice_id: str) -> VoiceProfile:
        """The profile for ``voice_id`` (VoiceNotFoundError if unknown)."""
        return self._voices.get(voice_id)

    def validate_note(self, note: str) -> MusicalNote:
        """Parse a note name (InvalidNoteError if invalid); no voice range is checked."""
        return NoteParser().parse(note)

    def map_solfege(self, note: str) -> SolfegeResult:
        """The Fixed-Do solfège result for a note name."""
        return FixedDoMapper().map(NoteParser().parse(note))

    def synthesize_note(
        self, note: str, duration: float, voice: str, velocity: float = 0.8, seed: int = 0
    ) -> AudioBuffer:
        """Render one note (mono) through the full renderer chain, reverb tail included."""
        event = MusicalEvent(NoteParser().parse(note), 0.0, duration, velocity)
        composition = Composition("note", 120.0, (Track("note", voice, (event,)),))
        return self._renderer.render(composition, 1, "normalize", seed)

    def render_composition(
        self,
        composition: Composition,
        channels: int = 1,
        clipping: str = "normalize",
        seed: int = 0,
    ) -> AudioBuffer:
        """Schedule and render a composition."""
        scheduled = CompositionScheduler().schedule(composition)
        return self._renderer.render(scheduled, channels, clipping, seed)

    def render_file(
        self,
        path: str | Path,
        channels: int = 1,
        clipping: str = "normalize",
        seed: int = 0,
    ) -> AudioBuffer:
        """Parse a JSON composition file, then schedule and render it."""
        validate_mix_options(channels, clipping)
        composition = CompositionParser().parse_file(path)
        return self.render_composition(composition, channels, clipping, seed)

    def export_wav(self, audio: AudioBuffer, path: str | Path, bit_depth: int = 16) -> None:
        """Write ``audio`` as a PCM WAV file."""
        WavOutputAdapter(bit_depth).write(audio, path)
