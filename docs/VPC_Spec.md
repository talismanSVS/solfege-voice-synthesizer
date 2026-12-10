# Voice-Profile Configuration Specification

**Product:** Solfège Voice Synthesizer (SVS)

**Primary Implementation Language:** Python

**Configuration Format:** JSON

**Document Type:** Voice-Profile Configuration Specification

**Revision History:** v1.0 – initial draft (date not recorded). v1.1 – 2026-12-05 – consistency revision (traceability, canonical definitions, real-time scope, missing values, editorial cleanup). Author: TBD.

Version: 1.1 | Status: Draft

## 1. Purpose and Scope

This specification defines the schema, data models, parameter constraints, pitch-range management policies, registry/loading architecture, and ensemble vocal archetypes for configurable **Voice Profiles** in the **Solfège Voice Synthesizer (SVS)**.

In SVS, vocal identity and timbre are driven strictly by externalized configuration data rather than hard-coded conditional logic. Decoupling voice configuration from the Solfège mapping layer and synthesis engine allows a single musical event or composition to be performed by distinct vocal personalities (solo or in multi-voice choir arrangements) and enables new voice profiles to be added without modifying core application code.

## 2. Architectural Principles and File Organization

### 2.1 Design Principles

- **Configuration Over Hard-Coding:** Synthesis and DSP modules must read parameters from a resolved `VoiceProfile` instance rather than branching on voice identifiers (e.g., avoiding `if voice == "soprano": ...`).
- **Immutability:** Once loaded and validated, `VoiceProfile` objects are represented as immutable Python data structures (`@dataclass(frozen=True)`) to prevent accidental state mutation during polyphonic or parallel rendering.
- **Precedence Hierarchy:** Voice profile defaults may be overridden via external configuration files, environment settings, or runtime parameters (Default → Configuration File → Environment → Runtime Override).

### 2.2 Directory Structure

Voice profile configuration files reside in JSON format under the system configuration directory:

```
config/
├── system.json
├── mappings/
│   └── fixed_do.json
└── voices/
    ├── soprano.json
    ├── alto.json
    ├── tenor.json
    ├── bass.json
    ├── mezzo_soprano.json   # Extended profile
    ├── baritone.json        # Extended profile
    └── contralto.json       # Extended profile
```

## 3. Voice Profile Schema and Parameter Specification

### 3.1 Core Attribute Definitions

Every voice profile configuration must define vocal identity, frequency bounds, harmonic weighting, vowel formants, amplitude envelope (ADSR), pitch modulation (vibrato), noise/timbre characteristics, and spatial/effects parameters:

Field names, units and defaults are governed by the Canonical Definitions document; this specification elaborates on them.

| Parameter | JSON Key / Field | Type | Constraints / Unit | Description |
|---|---|---|---|---|
| Voice ID | voice_id | string | Non-empty, unique slug (e.g., "alto") | Canonical identifier used by API, CLI, and composition tracks. |
| Display Name | display_name | string | Non-empty string (e.g., "Alto") | Human-readable label for UI, CLI discovery, and diagnostics. |
| Minimum Frequency | minimum_frequency | float | $> 0.0\text{ Hz}$, $< \text{maximum\_frequency}$ | Lowest fundamental frequency ($f_0$) supported by the voice. |
| Maximum Frequency | maximum_frequency | float | $> \text{minimum\_frequency}$ | Highest fundamental frequency ($f_0$) supported by the voice. |
| Harmonic Profile | harmonics(harmonic_profile) | list[float] | Non-empty array of floats $\ge 0.0$ | Relative amplitudes $[A_1, A_2, \dots, A_n]$for fundamental and upper partials ($n \cdot f_0$). |
| Formants | formants | dict[str, list[float]] | Keys for vowels (a, e, i, o), each $[F_1, F_2, F_3]$ in Hz | Vowel-specific resonant center frequencies ($F_1, F_2, F_3$) applied by the FormantProcessor. |
| Attack | adsr.attack_seconds | float | $\ge 0.0\text{ s}$ | Time required for amplitude to rise from silence to peak level. |
| Decay | adsr.decay_seconds | float | $\ge 0.0\text{ s}$ | Time required to transition from peak amplitude to sustain level. |
| Sustain | adsr.sustain_level | float | $0.0 \le \text{sustain} \le 1.0$ | Normalized steady-state amplitude held during the vowel nucleus. |
| Release | adsr.release_seconds | float | $\ge 0.0\text{ s}$ | Time for amplitude to fall to silence after note-off. |
| Vibrato Enabled | vibrato.enabled | bool | true or false | Enables or disables periodic LFO frequency modulation. |
| Vibrato Rate | vibrato.rate_hz | float | $> 0.0\text{ Hz}$ (typically $4.5\text{–}6.5\text{ Hz}$) | Modulation frequency ($r$) of the vibrato oscillator. |
| Vibrato Depth | vibrato.depth | float | ≥ 0.0 and < 1.0, dimensionless fraction of f0 (e.g. 0.01 = 1%) | Modulation intensity ($d$) applied to base frequency $f_0$. |
| Breathiness | breathiness | float | $0.0 \le \text{breathiness} \le 1.0$ | Mix ratio of filtered aspiration noise blended with the harmonic vocal source. |
| Brightness | brightness | float | $0.0 \le \text{brightness} \le 1.0$ | High-frequency spectral tilt / upper-harmonic emphasis control. |
| Reverb Amount | reverb_amount | float | $0.0 \le \text{reverb\_amount} \le 1.0$ | Wet/dry send level for the spatial reverb processor. |

### 3.2 Extended Articulation and Ensemble Parameters

To align with the Solfège Phoneme Specification and Choir Mixing requirements, profiles may optionally declare:

- **Consonant Intensity (**`consonant_intensity`**):** Scaling factor controlling consonant onset transient/noise prominence relative to the sustained vowel.
- **Default Stereo Pan (**`pan`**):** Default stereo field placement ($-1.0$ full left to $+1.0$ full right) when rendering in Choir Mode.
- **Range Policy (**`range_policy`**):** Default out-of-range handling strategy (`strict`, `octave_shift`, or `pitch_clamp`).

## 4. Reference JSON Configuration Example

The canonical JSON configuration format for a voice profile (exemplified by the `alto` profile from the TSD and TDD) is structured as follows:

```
{
  "voice_id": "alto",
  "display_name": "Alto",
  "minimum_frequency": 174.61,
  "maximum_frequency": 698.46,
  "harmonics": [
    1.0,
    0.7,
    0.45,
    0.25,
    0.1
  ],
  "formants": {
    "a": [800, 1150, 2900],
    "e": [500, 1700, 2500],
    "i": [300, 2200, 3000],
    "o": [500, 900, 2400]
  },
  "adsr": {
    "attack_seconds": 0.05,
    "decay_seconds": 0.10,
    "sustain_level": 0.8,
    "release_seconds": 0.20
  },
  "vibrato": {
    "enabled": true,
    "rate_hz": 5.0,
    "depth": 0.01
  },
  "breathiness": 0.1,
  "brightness": 0.5,
  "reverb_amount": 0.2
}
```

## 5. Standard and Ensemble Voice Archetypes

### 5.1 MVP Core Profiles (SATB)

The MVP must ship with four core voice profiles supporting solo and four-part choir synthesis:

| Voice ID | Display Name | Pitch / Frequency Guidance | Timbral & Expressive Profile Guidance |
|---|---|---|---|
| soprano | Soprano | 261.63 Hz – 880.00 Hz (C4–A5) | Brighter harmonic roll-off, higher formant scaling, faster/lighter vibrato. |
| alto | Alto | 174.61 Hz – 698.46 Hz (F3–F5) | Warm harmonic balance ([1.0, 0.7, 0.45, 0.25, 0.1]), moderate vibrato (~5.0–5.2 Hz). |
| tenor | Tenor | 130.81 Hz – 440.00 Hz (C3–A4) | Focused mid-range harmonics, moderate vibrato depth. |
| bass | Bass | 82.41 Hz – 329.63 Hz (E2–E4) | Strong fundamental and lower partials, lower formant centers, slower/deeper vibrato. |

### 5.2 Extended Choir Roster Mapping

Inspired by the eight-member Teenage Engineering Choir reference architecture, SVS supports extending the registry with intermediate vocal categories (`mezzo_soprano`, `baritone`, `contralto`) and character-specific profiles:

| Reference Ensemble Member | Vocal Category (voice_id) | Reference Origin / Inspiration | Architectural Role in SVS |
|---|---|---|---|
| Leila | Soprano (soprano) | Palestine | Core MVP high treble voice. |
| Giesela | Mezzo-Soprano (mezzo_soprano) | Germany | Extended upper-middle female profile. |
| Hatshepsut | Mezzo-Soprano (mezzo_soprano_2) | Egypt | Extended upper-middle female profile (distinct timbre/formants). |
| Ivana | Alto (alto) | Netherlands | Core MVP lower treble voice (174.61–698.46 Hz). |
| Olga | Contralto (contralto) | Russia | Extended lowest female vocal register. |
| Miki | Tenor (tenor) | Japan | Core MVP upper male voice. |
| Carlo | Baritone (baritone) | Italy | Extended middle male vocal register. |
| Bogdan | Bass (bass) | Ukraine (to be confirmed) | Core MVP lowest bass voice. |

### 5.3 Frequency Ranges and Default Harmonics (see Canonical Definitions, sections 5 and 6)

soprano: 261.63–880.00 Hz (C4–A5); harmonics [1.0, 0.75, 0.50, 0.30, 0.15]

mezzo_soprano: 220.00–698.46 Hz (A3–F5); harmonics [1.0, 0.72, 0.47, 0.27, 0.12]

alto: 174.61–698.46 Hz (F3–F5); harmonics [1.0, 0.70, 0.45, 0.25, 0.10]

contralto: 146.83–587.33 Hz (D3–D5); harmonics [1.0, 0.68, 0.43, 0.23, 0.09]

tenor: 130.81–440.00 Hz (C3–A4); harmonics [1.0, 0.65, 0.40, 0.22, 0.08]

baritone: 110.00–349.23 Hz (A2–F4); harmonics [1.0, 0.62, 0.37, 0.19, 0.07]

bass: 82.41–329.63 Hz (E2–E4); harmonics [1.0, 0.60, 0.35, 0.15, 0.05]

Harmonic values are initial starting values to be tuned by listening tests. Each voice must have a unique voice_id.

## 6. Pitch Range Validation and Handling Policies

When a note event is assigned to a `VoiceProfile`, `VoiceRangeValidator` evaluates the target fundamental frequency ($f_0$) against the profile's bounds:

$$\text{minimum\_frequency} \le f_0 \le \text{maximum\_frequency}$$

The comparison uses an absolute tolerance of 0.01 Hz at both bounds (approved 2026-12-08) so that the rounded configured bounds still contain the documented endpoint notes; a frequency within the tolerance is in range and is returned unchanged.

If $f_0$ falls outside the configured range, the system applies one of three configurable range policies:

- `strict (Default MVP Validation): Rejects the out-of-range note and raises a controlled VoiceRangeError containing the requested note, requested frequency, voice_id, minimum_frequency, and maximum_frequency.`
- `octave_shift`**:** Automatically transposes the requested frequency up or down in whole-octave increments ($f_0 \times 2^k$) until it falls within $[\text{minimum\_frequency}, \text{maximum\_frequency}]$ (e.g., shifting `C6` down to `C5` for an Alto voice).
- `octave_shift moves the note in whole octaves only; if no whole-octave shift places it inside the range, VoiceRangeError is raised. Solfège is octave-independent, but strict is the default policy, so an out-of-range note (e.g. C2 for alto) is rejected rather than silently transposed.`
- `pitch_clamp`**:** Clamps the synthesized frequency to the nearest boundary (`minimum_frequency` or `maximum_frequency`).

## 7. Python Data Models and Registry Interfaces

### 7.1 VoiceProfile Data Model

```
from dataclasses import dataclass

@dataclass(frozen=True)
class VoiceProfile:
    voice_id: str
    display_name: str
    minimum_frequency: float
    maximum_frequency: float
    harmonic_profile: tuple[float, ...]
    formants: dict[str, tuple[float, float, float]]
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
```

### 7.2 VoiceRegistry and VoiceRangeValidator Interfaces

```
class VoiceRegistry:
    """Loads, validates, caches, and serves immutable VoiceProfile configurations."""
    def get(self, voice_id: str) -> VoiceProfile:
        """Returns the VoiceProfile for voice_id or raises VoiceNotFoundError."""
        ...

    def list(self) -> list[VoiceProfile]:
        """Returns all registered VoiceProfile instances."""
        ...

class VoiceRangeValidator:
    """Validates or adapts a requested frequency against a VoiceProfile's range."""
    def validate(
        self,
        frequency: float,
        profile: VoiceProfile,
        note_name: str | None = None,
    ) -> float:
        """Validates frequency or applies range policy; raises VoiceRangeError in strict mode.

        note_name is optional and appears in the error message when supplied."""
        ...
```

## 8. Validation and Testing Requirements

- **Schema & Bounds Validation: Loading a voice profile JSON file must validate that 0 < minimum_frequency < maximum_frequency, attack_seconds >= 0, decay_seconds >= 0, 0 <= sustain_level <= 1, release_seconds >= 0, 0.0 <= breathiness <= 1.0, 0.0 <= brightness <= 1.0, 0.0 <= reverb_amount <= 1.0, and harmonics is non-empty with every weight >= 0 and at least one weight > 0 (approved 2026-12-09). Invalid configurations must raise ConfigurationError.**
- **Finite Numbers and Disabled Vibrato (Approved 2026-12-08):** every numeric field, including each harmonic weight and formant frequency, must be a finite number; NaN and infinity raise `ConfigurationError`. The vibrato bounds (`rate_hz` > 0, 0 <= `depth` < 1; the upper depth bound approved 2026-12-09) apply even when `vibrato.enabled` is false. A minimum frequency that is not below the maximum frequency raises `ConfigurationError` naming both frequency fields.
- **Unknown Voice Handling:** Requesting an unregistered `voice_id` via `VoiceRegistry.get()`, the Python API, CLI (`--voice`), or a JSON composition track must raise a controlled `VoiceNotFoundError`.
- **Range Enforcement Tests:** Unit tests for `VoiceRangeValidator` must verify boundary acceptance (`f == minimum_frequency` and `f == maximum_frequency`), `VoiceRangeError` raising in `strict` mode, and accurate octave transposition in `octave_shift` mode.
- **Timbral Differentiation:** Integration tests must confirm that synthesizing the identical note and syllable (e.g., `C4` / `"Do"`) with different voice profiles (e.g., `soprano` vs. `bass`) yields measurably distinct spectral profiles while maintaining identical fundamental frequency and duration.

# References

Derived from TSD Section 11, TDD Section 50, PRD Section 6, and SRS Section 21.2.

Adapted from TSD Appendix C.2, TDD Appendix C, and TDD Section 18.3.

Adapted from TSD Appendix A and TDD Section 23.1.

Adapted from TDD Sections 23.2, 24, and 37.1.
