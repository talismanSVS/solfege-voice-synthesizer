"""AdditiveVocalSynthesisEngine: the Phase 3 harmonic-source engine (TDD 16.1.1).

The output is the voice's harmonic profile at the note frequency for the event duration,
frequency-modulated by the voice's vibrato (a phase-accumulating curve, TDD 20), and scaled
by the (normalized) event velocity. Formants, the envelope and breathiness are applied by
the renderer. Range validation is the caller's job; this engine synthesizes any note the
sample rate can represent, and a vibrato peak at Nyquist raises AudioError.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

from svs.audio.buffer import AudioBuffer
from svs.domain.errors import SynthesisError
from svs.domain.numeric import short_repr
from svs.domain.singing_event import SingingEvent
from svs.domain.voice_profile import VoiceProfile
from svs.dsp.vibrato import VibratoProcessor
from svs.synthesis.base import VocalSynthesisEngine
from svs.synthesis.harmonics import HarmonicGenerator


class AdditiveVocalSynthesisEngine(VocalSynthesisEngine):
    def synthesize(
        self, event: SingingEvent, voice_profile: VoiceProfile, sample_rate: int
    ) -> AudioBuffer:
        if not isinstance(event, SingingEvent):
            raise SynthesisError(f"event must be a SingingEvent, got {short_repr(event)}")
        if not isinstance(voice_profile, VoiceProfile):
            raise SynthesisError(
                f"voice_profile must be a VoiceProfile, got {short_repr(voice_profile)}"
            )
        if event.voice_id != voice_profile.voice_id:
            raise SynthesisError(
                f"Event voice {short_repr(event.voice_id)} does not match profile "
                f"{short_repr(voice_profile.voice_id)}"
            )

        musical = event.musical_event
        curve = VibratoProcessor().generate_frequency_curve(
            musical.note.frequency,
            musical.duration_seconds,
            voice_profile.vibrato_rate_hz,
            voice_profile.vibrato_depth,
            sample_rate,
            0.0,
            voice_profile.vibrato_enabled,
        )
        source = HarmonicGenerator().generate_from_curve(
            curve, sample_rate, voice_profile.harmonic_profile
        )
        return AudioBuffer(source.samples * musical.velocity, sample_rate)
