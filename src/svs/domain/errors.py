"""SVS exception tree (CD section 3). Only the members needed so far are defined."""


class SVSError(Exception):
    """Base class for all SVS errors."""


class ValidationError(SVSError):
    """Input failed validation."""


class InvalidNoteError(ValidationError):
    """A note name or MIDI number is not valid."""


class ConfigurationError(SVSError):
    """A configuration value is invalid."""


class SolfegeMappingError(SVSError):
    """A note cannot be mapped to a Solfege syllable (includes unsupported accidentals)."""


class InvalidDurationError(ValidationError):
    """A duration is not a positive finite number."""


class PhoneticResolutionError(SVSError):
    """A syllable cannot be resolved to phonetic components."""


class VoiceNotFoundError(SVSError):
    """A requested voice_id is not registered."""


class VoiceRangeError(SVSError):
    """A frequency is outside a voice's range and the policy requires rejection."""


class AudioError(SVSError):
    """Audio data or an audio operation is invalid."""


class SynthesisError(SVSError):
    """A synthesis engine received invalid or mismatched inputs."""
