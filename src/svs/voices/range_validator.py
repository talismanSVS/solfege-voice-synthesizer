"""VoiceRangeValidator: apply a voice profile's range policy (VPC_Spec section 6).

``validate`` returns the frequency to synthesize. A frequency inside the
profile's range (widened by a 0.01 Hz absolute tolerance that absorbs the
rounding of the configured bounds) is returned unchanged under every policy.
Otherwise the profile's ``range_policy`` applies:

* ``strict``: raise ``VoiceRangeError``.
* ``octave_shift``: halve or double until the frequency fits; raise
  ``VoiceRangeError`` if no whole-octave shift lands in range.
* ``pitch_clamp``: clamp to the nearest bound.
"""

from svs.domain.errors import ConfigurationError, InvalidNoteError, VoiceRangeError
from svs.domain.numeric import finite_float, short_repr
from svs.domain.voice_profile import VoiceProfile

_POLICIES = ("strict", "octave_shift", "pitch_clamp")


class VoiceRangeValidator:
    TOLERANCE_HZ = 0.01

    def validate(
        self,
        frequency: float,
        profile: VoiceProfile,
        note_name: str | None = None,
    ) -> float:
        value = finite_float(frequency)
        if value is None or value <= 0:
            raise InvalidNoteError(
                f"Frequency must be a positive finite number, got {short_repr(frequency)}"
            )
        policy = profile.range_policy
        if policy not in _POLICIES:
            raise ConfigurationError(
                f"Unknown range policy {policy!r} for voice {profile.voice_id!r}"
            )

        low = profile.minimum_frequency - self.TOLERANCE_HZ
        high = profile.maximum_frequency + self.TOLERANCE_HZ
        if low <= value <= high:
            return value

        if policy == "pitch_clamp":
            return profile.minimum_frequency if value < low else profile.maximum_frequency
        if policy == "octave_shift":
            # Scaling by 2 is exact in floating point; only one direction can help.
            shifted = value
            while shifted > high:
                shifted /= 2
            while shifted < low:
                shifted *= 2
            if low <= shifted <= high:
                return shifted
        raise VoiceRangeError(self._message(value, profile, note_name, policy))

    @staticmethod
    def _message(value: float, profile: VoiceProfile, note_name: str | None, policy: str) -> str:
        subject = f"Frequency {value} Hz"
        if note_name is not None:
            subject += f" (note {note_name})"
        reason = (
            "no whole-octave shift fits"
            if policy == "octave_shift"
            else "outside the supported range"
        )
        return (
            f"{subject} is not available to voice {profile.voice_id!r}: {reason} "
            f"({profile.minimum_frequency} to {profile.maximum_frequency} Hz)"
        )
