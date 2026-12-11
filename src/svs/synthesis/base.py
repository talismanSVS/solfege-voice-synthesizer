"""VocalSynthesisEngine: the abstract synthesis interface (TDD section 16.1)."""

from abc import ABC, abstractmethod

from svs.audio.buffer import AudioBuffer
from svs.domain.singing_event import SingingEvent
from svs.domain.voice_profile import VoiceProfile


class VocalSynthesisEngine(ABC):
    @abstractmethod
    def synthesize(
        self, event: SingingEvent, voice_profile: VoiceProfile, sample_rate: int
    ) -> AudioBuffer:
        """Render ``event`` with ``voice_profile`` as a mono AudioBuffer."""
