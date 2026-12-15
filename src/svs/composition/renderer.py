"""Offline renderer: Composition to AudioBuffer or WAV file (TSD section 34).

Per event: solfege, voice range policy, phonetics, engine (with vibrato), formants, ADSR
envelope, breathiness. Per track: placement, summation, optional reverb with its tail kept.
Master: AudioMixer (voice pan, channels, clipping).
"""

from __future__ import annotations

import dataclasses
import math
import zlib
from typing import Any, Protocol

import numpy as np

from svs.audio.buffer import AudioBuffer
from svs.audio.limits import MAX_FRAMES, MAX_SAMPLE_RATE
from svs.audio.mixer import AudioMixer, MixerTrack, validate_mix_options
from svs.audio.wav import WavOutputAdapter
from svs.composition.models import Composition
from svs.domain.errors import (
    AudioError,
    ConfigurationError,
    SVSError,
    SynthesisError,
    ValidationError,
)
from svs.domain.musical_event import MusicalEvent
from svs.domain.numeric import finite_float, short_repr
from svs.domain.singing_event import SingingEvent
from svs.domain.voice_profile import VoiceProfile
from svs.dsp.breathiness import BreathinessProcessor
from svs.dsp.envelope import EnvelopeGenerator
from svs.dsp.formants import FormantProcessor
from svs.dsp.reverb import ReverbEffect
from svs.phonetics.resolver import PhoneticResolver
from svs.solfege.mapper import FixedDoMapper
from svs.synthesis.additive import AdditiveVocalSynthesisEngine
from svs.synthesis.base import VocalSynthesisEngine
from svs.voices.range_validator import VoiceRangeValidator

MIN_REVERB_DECAY_SECONDS = 0.1
MAX_REVERB_DECAY_SECONDS = 10.0
_SEED_LIMIT = 2**32
_EVENT_SEED_STRIDE = 7919


class VoiceSource(Protocol):
    """Anything that resolves a voice id to a VoiceProfile (e.g. VoiceRegistry)."""

    def get(self, voice_id: str) -> VoiceProfile: ...


def _wrap(error: SVSError, prefix: str) -> SVSError:
    try:
        return type(error)(f"{prefix}: {error}")
    except Exception:  # noqa: BLE001 - keep the original error if it cannot be rebuilt
        return error


def _half_up(value: float) -> int:
    return math.floor(value + 0.5)


class OfflineRenderer:
    """Stateless, deterministic renderer."""

    def __init__(
        self,
        voices: VoiceSource,
        sample_rate: int = 44100,
        reverb_decay_seconds: float = 1.5,
        engine: VocalSynthesisEngine | None = None,
    ) -> None:
        if not callable(getattr(voices, "get", None)):
            raise ConfigurationError(f"voices must provide get(voice_id), got {short_repr(voices)}")
        if (
            isinstance(sample_rate, bool)
            or not isinstance(sample_rate, int)  # pyright: ignore[reportUnnecessaryIsInstance]
            or not 0 < sample_rate <= MAX_SAMPLE_RATE
        ):
            raise AudioError(
                f"sample_rate must be an integer from 1 to {MAX_SAMPLE_RATE}, "
                f"got {short_repr(sample_rate)}"
            )
        decay = finite_float(reverb_decay_seconds)
        if decay is None or not MIN_REVERB_DECAY_SECONDS <= decay <= MAX_REVERB_DECAY_SECONDS:
            raise ConfigurationError(
                f"reverb_decay_seconds must be from {MIN_REVERB_DECAY_SECONDS} to "
                f"{MAX_REVERB_DECAY_SECONDS}, got {short_repr(reverb_decay_seconds)}"
            )
        if engine is None:
            engine = AdditiveVocalSynthesisEngine()
        if not isinstance(engine, VocalSynthesisEngine):  # pyright: ignore[reportUnnecessaryIsInstance]
            raise ConfigurationError(
                f"engine must be a VocalSynthesisEngine, got {short_repr(engine)}"
            )
        self._voices = voices
        self._rate = sample_rate
        self._decay = decay
        self._engine = engine

    def render(
        self,
        composition: Composition,
        channels: int = 1,
        clipping: str = "normalize",
        seed: int = 0,
    ) -> AudioBuffer:
        if not isinstance(composition, Composition):  # pyright: ignore[reportUnnecessaryIsInstance]
            raise SynthesisError(
                f"composition must be a Composition, got {short_repr(composition)}"
            )
        if (
            isinstance(seed, bool)
            or not isinstance(seed, int)  # pyright: ignore[reportUnnecessaryIsInstance]
            or not 0 <= seed < _SEED_LIMIT
        ):
            raise ConfigurationError(
                f"seed must be an integer from 0 to {_SEED_LIMIT - 1}, got {short_repr(seed)}"
            )
        validate_mix_options(channels, clipping)
        profiles: list[VoiceProfile] = []
        for track in composition.tracks:
            try:
                profiles.append(self._voices.get(track.voice_id))
            except SVSError as error:
                raise _wrap(error, f"track {track.track_id!r}") from error
        if not any(track.events for track in composition.tracks):
            raise ValidationError("composition has no events to render")
        self._check_timeline(composition, profiles)

        masters: list[MixerTrack] = []
        for track, profile in zip(composition.tracks, profiles, strict=True):
            if not track.events:
                continue
            base = (seed + zlib.crc32(track.track_id.encode())) % _SEED_LIMIT
            placed: list[MixerTrack] = []
            for index, event in enumerate(track.events):
                try:
                    audio = self._render_event(
                        event, profile, (base + _EVENT_SEED_STRIDE * index) % _SEED_LIMIT
                    )
                except SVSError as error:
                    raise _wrap(error, f"track {track.track_id!r}, event {index}") from error
                placed.append(
                    MixerTrack(audio, _half_up(event.start_time_seconds * self._rate) / self._rate)
                )
            try:
                mixed = AudioMixer().mix(placed, channels=1, clipping="none")
                if profile.reverb_amount > 0:
                    head = mixed.samples
                    padded = np.zeros(head.shape[0] + max(1, _half_up(self._decay * self._rate)))
                    padded[: head.shape[0]] = head
                    mixed = ReverbEffect(
                        profile.reverb_amount, self._decay, (base + 1) % _SEED_LIMIT
                    ).process(padded, self._rate)
            except SVSError as error:
                raise _wrap(error, f"track {track.track_id!r}") from error
            masters.append(MixerTrack(mixed, 0.0, 1.0, profile.pan))
        return AudioMixer().mix(masters, channels=channels, clipping=clipping)

    def _frames(self, seconds: float, track_id: str) -> int:
        """Frame count for ``seconds``; non-finite or over-limit values are an AudioError."""
        scaled = seconds * self._rate
        if not math.isfinite(scaled) or scaled > MAX_FRAMES:
            raise AudioError(
                f"track {track_id!r}: time of {short_repr(seconds)} s exceeds "
                f"the limit of {MAX_FRAMES} frames"
            )
        return _half_up(scaled)

    def _check_timeline(self, composition: Composition, profiles: list[VoiceProfile]) -> None:
        """Reject an over-long timeline before any synthesis (including reverb tails)."""
        tail = max(1, _half_up(self._decay * self._rate))
        for track, profile in zip(composition.tracks, profiles, strict=True):
            if not track.events:
                continue
            end = max(
                self._frames(event.start_time_seconds, track.track_id)
                + max(1, self._frames(event.duration_seconds, track.track_id))
                for event in track.events
            )
            if profile.reverb_amount > 0:
                end += tail
            if end > MAX_FRAMES:
                raise AudioError(
                    f"track {track.track_id!r}: timeline of {end} frames exceeds "
                    f"the limit of {MAX_FRAMES}"
                )

    def render_to_wav(
        self,
        composition: Composition,
        path: object,
        bit_depth: int = 16,
        channels: int = 1,
        clipping: str = "normalize",
        seed: int = 0,
    ) -> AudioBuffer:
        adapter = WavOutputAdapter(bit_depth)
        buffer = self.render(composition, channels, clipping, seed)
        adapter.write(buffer, path)
        return buffer

    def _render_event(self, event: MusicalEvent, profile: VoiceProfile, seed: int) -> AudioBuffer:
        note = event.note
        frequency = VoiceRangeValidator().validate(note.frequency, profile, note.note_name)
        if frequency != note.frequency:
            event = dataclasses.replace(event, note=dataclasses.replace(note, frequency=frequency))
        solfege = FixedDoMapper().map(event.note)
        phonetics = PhoneticResolver().resolve(solfege, event.duration_seconds)
        singing = SingingEvent(event, solfege, phonetics, profile.voice_id)
        source = self._engine.synthesize(singing, profile, self._rate)
        shaped = FormantProcessor().process(source.samples, phonetics.vowel, profile, self._rate)
        envelope: Any = EnvelopeGenerator().generate(
            event.duration_seconds,
            self._rate,
            profile.attack_seconds,
            profile.decay_seconds,
            profile.sustain_level,
            profile.release_seconds,
        )
        return BreathinessProcessor().process(
            shaped.samples * envelope, profile.breathiness, self._rate, seed
        )
