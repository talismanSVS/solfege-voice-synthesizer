# SVS Canonical Definitions (Single Source of Truth)

**Status:** Draft v0.1 | **Date:** 2026-12-05
**Rule:** If any other document disagrees with this one, this one wins. Other documents link here and must not redefine these items.
**Scope:** (1) voice-profile schema and units, (2) `PhoneticEvent`, (3) exception tree, (4) formant baseline.

---

## 1. Voice profile schema and units

Authoritative detail lives in the *Voice-Profile Configuration Specification*; this section fixes names and units.

| JSON key | Dataclass field | Type / unit | Default / constraint |
|---|---|---|---|
| `voice_id` | `voice_id` | str | unique slug, required |
| `display_name` | `display_name` | str | required. `name` is **not** accepted |
| `minimum_frequency` | `minimum_frequency` | float, Hz | > 0 and < maximum |
| `maximum_frequency` | `maximum_frequency` | float, Hz | > minimum |
| `harmonics` | `harmonic_profile` | tuple[float, ...] | non-empty, each >= 0, at least one > 0 |
| `formants` | `formants` | read-only mapping vowel -> (F1, F2, F3) Hz | vowels a, e, i, o; defaults from section 4 |
| `adsr.attack_seconds` | `attack_seconds` | float, **seconds** | >= 0 |
| `adsr.decay_seconds` | `decay_seconds` | float, seconds | >= 0 |
| `adsr.sustain_level` | `sustain_level` | float, ratio | 0..1 |
| `adsr.release_seconds` | `release_seconds` | float, **seconds** | >= 0 |
| `vibrato.enabled` | `vibrato_enabled` | bool | |
| `vibrato.rate_hz` | `vibrato_rate_hz` | float, Hz | > 0 |
| `vibrato.depth` | `vibrato_depth` | float, **dimensionless fraction of f0** | >= 0 and < 1 (0.01 = 1 %); a depth of 1 or more would drive the frequency to zero or below (approved 2026-12-09). Hz deviation is not allowed |
| `breathiness` | `breathiness` | float | 0..1 |
| `brightness` | `brightness` | float | 0..1 |
| `reverb_amount` | `reverb_amount` | float | 0..1 |
| `consonant_intensity` (optional) | `consonant_intensity` | float | default 1.0, >= 0 |
| `pan` (optional) | `pan` | float | default 0.0, -1..+1 |
| `range_policy` (optional) | `range_policy` | str | default `strict`; one of `strict`, `octave_shift`, `pitch_clamp` |

Rules
- All times are seconds, never milliseconds, in files, models and code.
- Vibrato: `f(t) = f0 * (1 + depth * sin(2*pi*rate_hz*t))`.
- Invalid profile files raise `ConfigurationError`. An unknown `voice_id` raises `VoiceNotFoundError`.
- Examples in other documents (PRD section 17 etc.) are illustrative and must use these names and units.

## 2. PhoneticEvent

```python
@dataclass(frozen=True)
class PhoneticEvent:
    syllable: str                  # "Sol"
    onset: str | None              # "s"
    vowel: str                     # "o"
    ending: str | None             # "l" or None
    duration_seconds: float        # total note duration
    onset_duration_seconds: float = 0.0
    ending_duration_seconds: float = 0.0
    # vowel duration = duration_seconds - onset_duration_seconds - ending_duration_seconds
```

- Units are seconds. The vowel duration is derived, not stored.
- Vocabulary: `onset` / `vowel` / `ending` (not nucleus/coda).
- The Phoneme Specification defines how onset and ending durations are computed.

## 3. Exception tree

```
SVSError
├── ValidationError
│   ├── InvalidNoteError
│   ├── InvalidDurationError
│   └── InvalidCompositionError
├── ConfigurationError        # invalid or unreadable config / voice-profile files
├── SolfegeMappingError       # includes unsupported accidentals before chromatic support
├── PhoneticResolutionError
├── VoiceNotFoundError
├── VoiceRangeError
├── SynthesisError
├── AudioError
└── MidiError
```

- Every raised error is one of these types. Wording such as "X or Y" is not allowed in requirements.
- `MappingError` and `VoiceError` (older SAD names) are retired.

## 4. Formant baseline

Profile A is normative. It is the default for `VoiceProfile.formants`, the TDD and all tests. Profile B (Development Guide) is informative only.

| Vowel | Syllables | F1 (Hz) | F2 (Hz) | F3 (Hz) |
|---|---|---|---|---|
| a | Fa, La | 800 | 1150 | 2900 |
| e | Re | 500 | 1700 | 2500 |
| i | Mi, Ti | 300 | 2200 | 3000 |
| o | Do, Sol | 500 | 900 | 2400 |

Voice profiles may override or scale these values.

---

## 5. Voice frequency ranges (A4 = 440 Hz)

Proposed values, to be confirmed. Bounds are inclusive. Scientific pitch notation only (no "Do2"-style names).

| voice_id | Range | minimum_frequency (Hz) | maximum_frequency (Hz) | MVP |
|---|---|---|---|---|
| soprano | C4–A5 | 261.63 | 880.00 | yes |
| mezzo_soprano | A3–F5 | 220.00 | 698.46 | no |
| alto | F3–F5 | 174.61 | 698.46 | yes |
| contralto | D3–D5 | 146.83 | 587.33 | no |
| tenor | C3–A4 | 130.81 | 440.00 | yes |
| baritone | A2–F4 | 110.00 | 349.23 | no |
| bass | E2–E4 | 82.41 | 329.63 | yes |

Rules
- Solfège is octave-independent, but the default `range_policy` is `strict`: a note outside the range is rejected with `VoiceRangeError` (e.g. C2 for alto).
- `octave_shift` moves the note in whole octaves only (f0 x 2^k). If no whole-octave shift lands inside the range, it raises `VoiceRangeError`.
- `pitch_clamp` clamps to the nearest bound.
- Each voice needs a unique `voice_id`, even when two characters share a vocal category.

## 6. Default harmonic profiles

Initial starting values (5 partials, first = 1.0). To be tuned by listening tests; the timbral-differentiation test needs every MVP voice to differ.

| voice_id | harmonics |
|---|---|
| soprano | [1.0, 0.75, 0.50, 0.30, 0.15] |
| mezzo_soprano | [1.0, 0.72, 0.47, 0.27, 0.12] |
| alto | [1.0, 0.70, 0.45, 0.25, 0.10] |
| contralto | [1.0, 0.68, 0.43, 0.23, 0.09] |
| tenor | [1.0, 0.65, 0.40, 0.22, 0.08] |
| baritone | [1.0, 0.62, 0.37, 0.19, 0.07] |
| bass | [1.0, 0.60, 0.35, 0.15, 0.05] |

## 7. Syllable timing formula

For each boundary consonant (onset, ending), with total note duration `T` in seconds:

```
consonant_duration = clamp(pct * T, min_s, max_s)
vowel_duration     = T - onset_duration - ending_duration
```

Defaults by synthesis category:

| Category | Phonemes | pct | min_s | max_s |
|---|---|---|---|---|
| Transient | d, t | 0.04 | 0.010 | 0.040 |
| Noise-based | f, s | 0.08 | 0.020 | 0.080 |
| Nasal | m | 0.06 | 0.020 | 0.060 |
| Resonant | l (onset or ending) | 0.08 | 0.015 | 0.080 |
| Modulated | r | 0.06 | 0.015 | 0.060 |

Short-note fallback: if `onset + ending > 0.40 * T`, scale both proportionally so their sum equals `0.40 * T`.
Defaults may be overridden per phonetic rule or voice profile.

Worked examples: Sol at 1.0 s = 80 / 840 / 80 ms. Do at 0.5 s = 20 / 480 ms. Sol at 0.25 s = 20 / 210 / 20 ms.

## 8. Audio format

- Default output: 44.1 kHz, **16-bit PCM**, WAV. 24-bit PCM is configurable.
- Internal samples: floating point, normalized to [-1.0, 1.0]. An `AudioBuffer` may hold values beyond this range as mixing headroom (approved 2026-12-08); clipping protection (SRS-AUDIO-005) is applied at the output stage, before WAV export.
- Channels: 1 (mono) or 2 (stereo).
- Sample rate: a positive integer from 1 to **192,000 Hz** (approved 2026-12-09). Every component that accepts a sample rate (`AudioBuffer`, `SineOscillator`, `HarmonicGenerator`, `FormantProcessor`, `EnvelopeGenerator`, and the synthesis engine through them) rejects a larger value with `AudioError`. 
- Deployment profiles (future): the sample-rate and frame-count limits above are the desktop maximums. A future deployment resource profile for a single-board computer or other constrained device may set lower limits and shall never raise them.
- Maximum frame count: **2^25 = 33,554,432 frames** per event or buffer (approved 2026-12-09). The sample-rate cap alone does not bound memory (600 seconds at 192 kHz would be 115 million frames), so the same components also reject a larger frame count before allocating anything: the generators (`SineOscillator`, `HarmonicGenerator`, `EnvelopeGenerator`, and the synthesis engine through them) with `InvalidDurationError`, and `AudioBuffer` and `FormantProcessor`, which receive an existing array, with `AudioError`. One float64 array of this size is about 270 MB, and the generators hold a small multiple of that at peak (roughly 1 to 1.5 GB). The 600-second duration cap is still met in full up to 48 kHz; at 96 kHz an event may last about 349 seconds and at 192 kHz about 175 seconds. Longer events are rendered in segments by the composition layer.

## 9. Python version

Minimum **Python 3.10** (the code samples use `X | None` and `tuple[float, ...]`).
