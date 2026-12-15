# Technical Design Document (TDD)

## Solfège Voice Synthesizer (SVS)

Document Version: 1.1

Revision History: v1.0 – initial draft (date not recorded). v1.1 – 2026-12-05 – consistency revision (traceability, canonical definitions, real-time scope, missing values, editorial cleanup). Author: TBD.

Status: Draft

Primary Implementation Language: Python

Architecture: Modular, Layered, Pipeline-Based

Product Name: Solfège Voice Synthesizer (SVS)

# Table of Contents

1. Introduction

2. Purpose

3. Scope

4. Relationship to Previous Documents

5. Technical Design Goals

6. Design Principles

7. System Overview

8. Technical Architecture Summary

9. Technology Stack

10. Detailed Component Design

11. Core Domain Model

12. Musical Note Processing Design

13. Pitch and Frequency Calculation Design

14. Solfège Mapping Design

15. Phonetic Processing Design

16. Vocal Synthesis Engine Design

17. Harmonic Synthesis Design

18. Formant Processing Design

19. ADSR Envelope Design

20. Vibrato Design

21. Breathiness Design

22. Effects and Reverb Design

23. Voice Profile Design

24. Voice Range Validation Design

25. Polyphony and Voice Allocation Design

26. Choir Synthesis and Mixing Design

27. Composition Processing Design

28. JSON Composition Format

29. MIDI Processing Design

30. Audio Buffer Design

31. Audio Mixing Design

32. WAV Export Design

33. Real-Time Audio Design

34. Python API Design

35. Command-Line Interface Design

36. Configuration Design

37. Error Handling Design

38. Logging Design

39. Performance and Optimization Design

40. Concurrency Design

41. Security Design

42. Testing Design

43. Build and Packaging Design

44. CI/CD Design

45. Detailed Module Design

46. Data Flow Designs

47. Sequence Designs

48. Key Algorithms

49. Technical Interfaces

50. File and Directory Structure

51. Implementation Phases

52. Risks and Technical Mitigations

53. Future Technical Evolution

54. Appendix A: Python Data Models

55. Appendix B: Interface Definitions

56. Appendix C: Configuration Examples

57. Appendix D: Composition Examples

58. Appendix E: Processing Examples

# 1. Introduction

The Solfège Voice Synthesizer (SVS), is a Python-based software solution designed to synthesize digital vocal audio from musical note events.

Unlike a general-purpose text-to-speech or lyric-based singing system, SVS is specifically designed to convert musical notes into vocalized Solfège syllables.

The initial vocabulary is:

Do

Re

Mi

Fa

Sol

La

Ti

The primary technical transformation implemented by the system is:

Musical Input

```
      │
      ▼
```

Note Normalization

```
      │
      ▼
```

Pitch Resolution

```
      │
      ▼
```

Solfège Mapping

```
      │
      ▼
```

Phonetic Resolution

```
      │
      ▼
```

Vocal Source Synthesis

```
      │
      ▼
```

Formant and Timbre Processing

```
      │
      ▼
```

Expressive DSP

```
      │
      ▼
```

Mixing

```
      │
      ▼
```

Audio Output

This Technical Design Document defines how the architecture and requirements established in the previous Step-by-Step Guide, PRD, SRS, and SAD will be translated into implementable Python components, interfaces, data models, algorithms, and processing flows.

# 2. Purpose

The purpose of this TDD is to provide a sufficiently detailed technical blueprint for implementing the SVS platform.

This document defines:

- Python package organization.
- Internal component responsibilities.
- Class and interface design.
- Data structures.
- Processing pipelines.
- Core algorithms.
- Audio processing strategies.
- Voice configuration structures.
- MIDI event handling.
- Composition rendering.
- Error handling.
- Testing strategies.
- Performance considerations.
- Implementation sequencing.

The intended audience includes:

- Software architects.
- Python developers.
- Audio/DSP engineers.
- QA engineers.
- Technical leads.
- Future maintainers of the SVS platform.

# 3. Scope

This document covers the technical design for the following SVS capabilities:

## 3.1 Musical Processing

- Note parsing.
- MIDI note processing.
- Pitch-class resolution.
- Octave resolution.
- Frequency calculation.
- Note duration processing.

## 3.2 Solfège Processing

- Fixed Do mapping.
- Extensible mapping architecture.
- Future chromatic mapping support.
- Future Movable Do support.

## 3.3 Phonetic Processing

- Syllable decomposition.
- Consonant onset processing.
- Vowel sustain processing.
- Final consonant processing.

## 3.4 Vocal Synthesis

- Fundamental generation.
- Harmonic generation.
- Additive synthesis.
- Formant filtering.
- Envelope generation.
- Vibrato.
- Breathiness.
- Reverb.

## 3.5 Voice Processing

- Voice profiles.
- Soprano.
- Alto.
- Tenor.
- Bass.
- Voice range validation.
- Timbre configuration.

## 3.6 Composition Processing

- JSON composition input.
- Validation.
- Track processing.
- Event scheduling.
- Multi-voice rendering.

## 3.7 Audio

- Internal audio buffers.
- Mono voice generation.
- Stereo output.
- Mixing.
- WAV export.
- Future real-time playback.

## 3.8 External Interfaces

- Python API.
- Command-line interface.
- MIDI input.

# 4. Relationship to Previous Documents

This TDD refines the design established by the preceding documents.

Step-by-Step Development Guide

```
             │
             ▼
            PRD
             │
             ▼
            SRS
             │
             ▼
            SAD
             │
             ▼
            TDD
             │
             ▼
```

Implementation

The document hierarchy is:

| Document | Primary Purpose |
|---|---|
| Step-by-Step Guide | Development approach and implementation progression |
| PRD | Product objectives and capabilities |
| SRS | Functional and non-functional requirements |
| SAD | System-level architecture |
| TDD | Detailed implementation design |

This TDD does not replace the SRS or SAD. It translates their architectural and functional requirements into technical implementation structures.

# 5. Technical Design Goals

## TDG-001: Clear Component Boundaries

The implementation shall separate:

Musical Logic

Solfège Logic

Phonetic Logic

Synthesis Logic

DSP Logic

Voice Logic

Audio Infrastructure

External Interfaces

## TDG-002: Python-First Implementation

The core implementation shall be primarily Python.

Python shall be used for:

- Domain models.
- Musical logic.
- Solfège mapping.
- Phonetic processing.
- Application orchestration.
- Initial DSP implementation.
- Configuration.
- CLI.
- Testing.

## TDG-003: Pluggable Synthesis

The public application flow shall not depend on a single synthesis implementation.

VocalSynthesisEngine

```
        │
        ├── AdditiveVocalEngine
        ├── Future SampleVocalEngine
        └── Future NeuralVocalEngine
```

## TDG-004: Offline Rendering as the Initial Reference Path

The first complete implementation shall support deterministic offline rendering.

Input

```
  ↓
```

Processing Pipeline

```
  ↓
```

Audio Buffer

```
  ↓
```

WAV File

The same domain and synthesis components should later be reusable by real-time playback.

## TDG-005: Testable DSP Components

DSP components shall be independently testable.

Examples:

ADSR Generator

Vibrato Generator

Harmonic Generator

Formant Processor

Mixer

# 6. Design Principles

## 6.1 Single Responsibility

Each class or module should have one primary responsibility.

Example:

NoteParser

```
    → Parses notes
```

FrequencyResolver

```
    → Calculates frequency
```

FixedDoMapper

```
    → Maps pitch classes to Solfège
```

PhoneticResolver

```
    → Resolves phonetic structure
```

VocalSynthesisEngine

```
    → Produces vocal audio
```

## 6.2 Dependency Inversion

Core domain logic shall depend on abstractions rather than hardware implementations.

Application Service

```
        │
        ▼
    Interface
        ▲
        │
```

MIDI / Audio / File Adapter

## 6.3 Immutable Domain Events

Normalized musical and synthesis events should be immutable.

Benefits include:

- Reduced side effects.
- Easier testing.
- Safer concurrent processing.
- Improved debugging.

Python `dataclass(frozen=True)` is recommended for these models.

## 6.4 Configuration-Driven Voice Behavior

Voice-specific behavior shall primarily be represented by data.

The system should avoid:

if voice == "soprano":

```
    ...
```

elif voice == "alto":

```
    ...
```

Instead:

Voice ID

```
   │
   ▼
```

Voice Registry

```
   │
   ▼
```

Voice Profile

```
   │
   ▼
```

Configured Synthesis Parameters

## 6.5 Pure Functions Where Practical

Functions such as:

- Note conversion.
- Frequency calculation.
- Solfège mapping.
- Range validation.

should be deterministic and free of external dependencies.

# 7. System Overview

The detailed implementation consists of the following major layers.

```
┌─────────────────────────────────────────────┐
│          External Interface Layer           │
│                                             │
│     Python API │ CLI │ MIDI Adapter         │
└──────────────────────┬──────────────────────┘
                       ▼
┌─────────────────────────────────────────────┐
│            Application Layer                │
│                                             │
│ Render │ Synthesis │ Performance Services   │
└──────────────────────┬──────────────────────┘
                       ▼
┌─────────────────────────────────────────────┐
│               Domain Layer                  │
│                                             │
│ Notes │ Pitch │ Events │ Validation         │
└──────────────────────┬──────────────────────┘
                       ▼
┌─────────────────────────────────────────────┐
│         Musical and Phonetic Layer          │
│                                             │
│ Solfège Mapper │ Phonetic Resolver          │
└──────────────────────┬──────────────────────┘
                       ▼
┌─────────────────────────────────────────────┐
│            Synthesis and DSP Layer          │
│                                             │
│ Source │ Harmonics │ Formants │ Envelope    │
│ Vibrato │ Breathiness │ Effects             │
└──────────────────────┬──────────────────────┘
                       ▼
┌─────────────────────────────────────────────┐
│              Audio Layer                    │
│                                             │
│ Buffers │ Mixer │ Playback │ WAV            │
└─────────────────────────────────────────────┘
```

# 8. Technical Architecture Summary

The primary rendering service shall coordinate the following sequence:

Render Request

```
      │
      ▼
```

Input Validation

```
      │
      ▼
```

Musical Event Normalization

```
      │
      ▼
```

Pitch Resolution

```
      │
      ▼
```

Solfège Mapping

```
      │
      ▼
```

Phonetic Resolution

```
      │
      ▼
```

Voice Profile Resolution

```
      │
      ▼
```

Vocal Synthesis

```
      │
      ▼
```

DSP Processing

```
      │
      ▼
```

Voice Buffer

```
      │
      ▼
```

Mixing

```
      │
      ▼
```

Output Adapter

A recommended application service is:

```
class SynthesisService:
    def synthesize_note(self, request: SynthesisRequest) -> AudioBuffer:
        ...
```

The service coordinates components but should not contain low-level DSP algorithms.

# 9. Technology Stack

The following technology categories are recommended.

| Layer | Recommended Technology |
|---|---|
| Language | Python |
| Models | dataclasses |
| Type system | Python type hints |
| Numerical processing | NumPy or equivalent |
| Configuration | JSON |
| Optional configuration | YAML |
| CLI | Python CLI framework |
| Testing | pytest-compatible framework |
| Mocking | Python mock tooling |
| Audio files | WAV-compatible Python library |
| MIDI | Cross-platform Python MIDI library |
| Logging | Python logging |
| Packaging | pyproject.toml |

Specific third-party package selection should remain a detailed implementation decision, allowing compatibility and licensing to be evaluated before dependency commitment.

# 10. Detailed Component Design

The major components are:

InputGateway

MusicalNoteParser

FrequencyResolver

SolfègeMapper

PhoneticResolver

VoiceRegistry

VoiceRangeValidator

VocalSynthesisEngine

HarmonicGenerator

FormantProcessor

EnvelopeGenerator

VibratoProcessor

BreathinessProcessor

EffectsProcessor

VoiceManager

AudioMixer

CompositionParser

CompositionScheduler

MidiInputAdapter

WavOutputAdapter

AudioPlaybackAdapter

Each component is described in the following sections.

# 11. Core Domain Model

## 11.1 MusicalNote

```
@dataclass(frozen=True)
class MusicalNote:
    midi_number: int
    note_name: str
    pitch_class: str
    octave: int
    frequency: float
```

### Responsibilities

Represents a fully normalized musical note.

### Invariants

0 <= midi_number <= 127

frequency > 0

pitch_class is valid

octave is valid

## 11.2 MusicalEvent

```
@dataclass(frozen=True)
class MusicalEvent:
    note: MusicalNote
    start_time_seconds: float
    duration_seconds: float
    velocity: float
```

### Validation

start_time_seconds >= 0

duration_seconds > 0

0.0 <= velocity <= 1.0

## 11.3 SolfègeResult

```
@dataclass(frozen=True)
class SolfegeResult:
    syllable: str
    source_pitch_class: str
    mapping_mode: str
```

## 11.4 PhoneticEvent

```
@dataclass(frozen=True)
class PhoneticEvent:
    syllable: str
    onset: str | None
    vowel: str
    ending: str | None
    duration_seconds: float
    onset_duration_seconds: float = 0.0
    ending_duration_seconds: float = 0.0
```

## 11.5 SingingEvent

```
@dataclass(frozen=True)
class SingingEvent:
    musical_event: MusicalEvent
    solfege: SolfegeResult
    phonetics: PhoneticEvent
    voice_id: str
```

This model represents the complete event immediately before synthesis. The contract (validation, conversion boundary) is in section 16.1.1.

# 12. Musical Note Processing Design

## 12.1 NoteParser

The parser shall support note names such as:

C4

D4

E4

F#4

Bb3

Conceptual interface:

```
class NoteParser:
    def parse(self, value: str) -> MusicalNote:
        ...
```

The parser shall:

- Validate the input.
- Extract pitch class.
- Extract accidental.
- Extract octave.
- Calculate MIDI number.
- Calculate frequency.
- Return a normalized `MusicalNote`.

Normalization (SRS-NOTE-004): the parser shall derive every `MusicalNote` from its MIDI number and use a canonical sharp spelling, so flat and octave-crossing spellings convert without changing pitch (`Db4` → `C#4`, `Bb3` → `A#3`, `Cb4` → `B3`, `B#3` → `C4`). Parsing is case-sensitive and accepts scientific pitch notation only (`Do4` is rejected).

A MIDI-domain entry point, `NoteParser.from_midi(midi_number: int) -> MusicalNote`, accepts integers 0–127 (booleans are rejected) and raises `InvalidNoteError` otherwise.

## 12.2 Parsing Flow

"C4"

```
 │
 ▼
```

Lexical Validation

```
 │
 ▼
```

Pitch Class = C

Octave = 4

```
 │
 ▼
```

MIDI Number = 60

```
 │
 ▼
```

Frequency Resolver

```
 │
 ▼
```

261.625565 Hz

```
 │
 ▼
```

MusicalNote

## 12.3 Invalid Input

Examples:

Invalid:

H4

C##

4C

C

-2

The parser shall raise a domain-specific validation error rather than returning an incomplete model.

# 13. Pitch and Frequency Calculation Design

## 13.1 FrequencyResolver

```
class FrequencyResolver:
    A4_FREQUENCY = 440.0
    A4_MIDI = 69

    def resolve(self, midi_number: int) -> float:
        return self.A4_FREQUENCY * (
            2  ((midi_number - self.A4_MIDI) / 12)
        )
```

The mathematical model is:

frequency = 440 × 2^((midi_note - 69) / 12)

### 13.1.1 Configurable Reference Pitch (Approved, SRS-NOTE-005)

*Status: Approved by the Product Owner, 2026-12-07 (Grace review incorporated). Reference range 400.0-480.0 Hz confirmed.*

```
class FrequencyResolver:
    DEFAULT_REFERENCE_FREQUENCY = 440.0
    MIN_REFERENCE_FREQUENCY = 400.0
    MAX_REFERENCE_FREQUENCY = 480.0
    A4_MIDI = 69

    def __init__(self, reference_frequency: float = 440.0) -> None: ...
    @property
    def reference_frequency(self) -> float: ...
    def resolve(self, midi_number: int) -> float: ...
```

- The reference frequency is set at construction and is immutable for the life of the resolver. Changing pitch means creating a new resolver.
- `resolve` returns `reference_frequency * 2 ** ((midi_number - A4_MIDI) / 12)`.
- A reference frequency that is not a finite real number (booleans excluded), or lies outside 400.0-480.0 Hz inclusive, raises `ConfigurationError` at construction.
- `NoteParser` accepts an optional `FrequencyResolver` (default: one with 440 Hz), so `MusicalNote.frequency` follows the configured pitch. Note name, pitch class, octave, and MIDI number are unaffected.
- The existing `A4_FREQUENCY` constant is replaced by `DEFAULT_REFERENCE_FREQUENCY`; callers use `reference_frequency`.
- Surfacing the setting through voice profiles, composition files, or the CLI is out of scope until separately approved.

## 13.2 MIDI Conversion

A note parser shall convert normalized note information into a MIDI number.

Conceptually:

MIDI = (Octave + 1) × 12 + SemitoneOffset

Example:

C4

= (4 + 1) × 12 + 0

= 60

# 14. Solfège Mapping Design

## 14.1 Interface

```
class SolfegeMapper(ABC):

    @abstractmethod
    def map(self, note: MusicalNote) -> SolfegeResult:
        pass
```

## 14.2 FixedDoMapper

The MVP implementation shall use:

```
C → Do
D → Re
E → Mi
F → Fa
G → Sol
A → La
B → Ti
```

Implementation concept:

```
class FixedDoMapper(SolfegeMapper):

    MAPPING = {
        "C": "Do",
        "D": "Re",
        "E": "Mi",
        "F": "Fa",
        "G": "Sol",
        "A": "La",
        "B": "Ti",
    }

    def map(self, note: MusicalNote) -> SolfegeResult:
        syllable = self.MAPPING[note.pitch_class]
        return SolfegeResult(
            syllable=syllable,
            source_pitch_class=note.pitch_class,
            mapping_mode="fixed_do"
        )
```

### 14.2.1 Contract Details (Approved 2026-12-08)

- Module layout: `SolfegeResult` is in `svs.domain.solfege_result`; `SolfegeMapper` and `FixedDoMapper` are in `svs.solfege.mapper`.
- `SolfegeMapper` is an abstract base class; instantiating it directly raises `TypeError`. `FixedDoMapper.map` returns `SolfegeResult(mapping_mode="fixed_do")` and keeps no state.
- Until a chromatic mapping is approved (SRS-SOL-004), `FixedDoMapper` shall reject any accidental pitch class (such as `C#`; `NoteParser` normalizes flats to sharps, so `Bb4` arrives as `A#4`) with `SolfegeMappingError`. It shall never return a natural-note syllable for an accidental.
- An unknown pitch class, or an argument that is not a `MusicalNote`, also raises `SolfegeMappingError`. The error message identifies the offending pitch class or value.

## 14.3 Future Mapping Strategies

The interface supports:

SolfègeMapper

```
     │
     ├── FixedDoMapper
     ├── ChromaticSolfègeMapper
     └── MovableDoMapper
```

The application service shall receive the mapper through dependency injection or configuration.

# 15. Phonetic Processing Design

The phonetic resolver translates Solfège syllables into synthesis-oriented units.

## 15.1 Phonetic Mapping

Initial conceptual mapping:

| Syllable | Onset | Vowel | Ending |
|---|---|---|---|
| Do | d | o | None |
| Re | r | e | None |
| Mi | m | i | None |
| Fa | f | a | None |
| Sol | s | o | l |
| La | l | a | None |
| Ti | t | i | None |

## 15.2 Interface

```
class PhoneticResolver:

    def resolve(
        self,
        solfege: SolfegeResult,
        duration_seconds: float
    ) -> PhoneticEvent:
        ...
```

## 15.2.1 Resolver Contract Details (Approved 2026-12-08)

*Status: Approved by the Product Owner, 2026-12-08 (Grace review incorporated).*

- Module layout: `PhoneticEvent` is in `svs.domain.phonetic_event`; `PhoneticResolver` is in `svs.phonetics.resolver`.
- `resolve` is stateless and returns an immutable `PhoneticEvent` that echoes the syllable and total duration.
- Syllable names are case-sensitive. An unsupported syllable (such as `Di`, `sol`, or an empty string), or an argument that is not a `SolfegeResult`, raises `PhoneticResolutionError`; the message identifies the offending value.
- A duration that is not a positive finite real number (booleans excluded) raises `InvalidDurationError` (SRS-ERR-002).
- Onset and ending durations follow the Canonical Definitions section 7 formula (clamped percentage per synthesis category, with the 40% short-note fallback); the vowel receives the remainder.

## 15.3 Duration Allocation

A simple initial policy is:

Total Duration

```
     │
     ├── Onset = short percentage
     ├── Vowel = majority
     └── Ending = short percentage, if present
```

For example:

1.0 second "Sol"

Onset:  0.08 s

Vowel:  0.84 s

Ending: 0.08 s

The exact allocation shall be configurable.

# 16. Vocal Synthesis Engine Design

## 16.1 Base Interface

```
class VocalSynthesisEngine(ABC):

    @abstractmethod
    def synthesize(
        self,
        event: SingingEvent,
        voice_profile: VoiceProfile,
        sample_rate: int
    ) -> AudioBuffer:
        pass
```

## 16.1.1 Engine Contract, Phase 3 (Approved 2026-12-09)

*Status: Approved by the Product Owner, 2026-12-09 (Grace review incorporated). This is an explicitly interim milestone; see "Scope" below.*

- Modules (section 45.4): the abstract `VocalSynthesisEngine` is in `svs.synthesis.base`; `AdditiveVocalSynthesisEngine` is in `svs.synthesis.additive`. The engine has no constructor arguments and keeps no state between calls.
- Internal event model: `MusicalEvent` (`svs.domain.musical_event`, section 11.2) and `SingingEvent` (`svs.domain.singing_event`, section 11.5) are the internal contract, and the engine's inputs. `MusicalEvent` validates at construction and stores numbers as floats: a non-positive or non-finite duration raises `InvalidDurationError`; a negative or non-finite start time, a velocity outside 0.0 to 1.0, or a note that is not a `MusicalNote` raises `ValidationError`. `SingingEvent` carries its parts without validation of its own.
- Conversion boundary: the `SingingEvent` fields in SRS 15.2 and the PRD (event ID, MIDI note, duration in milliseconds, integer velocity) are the external input shape. The adapter that receives them (MIDI adapter, composition loader, `SynthesisService`) converts to the internal model: `normalized_velocity = midi_velocity / 127.0` (section 29) and `duration_seconds = duration_ms / 1000`. The engine only ever sees normalized values.
- Synthesis: the pitch is `musical_event.note.frequency` and the duration is `musical_event.duration_seconds`. The output is `HarmonicGenerator` (section 17.3) at that frequency with `voice_profile.harmonic_profile`, as a mono `AudioBuffer`, multiplied by the event velocity as a linear gain (velocity 0 gives silence). Gain shaping (section 48.2) is deferred.
- Range validation is the caller's job (`SynthesisService`, section 47.1, via `VoiceRangeValidator`); the engine synthesizes any note the sample rate can represent. An unknown voice is a `VoiceRegistry` lookup error (`VoiceNotFoundError`), not an engine error.
- Errors: an event that is not a `SingingEvent`, a profile that is not a `VoiceProfile`, or `event.voice_id` differing from `voice_profile.voice_id` raises `SynthesisError`. An invalid sample rate or a note at or above Nyquist raises `AudioError`. A duration above 600 seconds raises `InvalidDurationError`, enforced through `HarmonicGenerator`. `SynthesisError` is added to `svs.domain.errors` (Canonical Definitions section 3).
- Scope (interim): this milestone generates the harmonic source only. Formant processing, the ADSR envelope, breathiness and reverb (sections 16.2, 18 to 22) arrive in Phase 4 and 5; vibrato is now applied by the engine itself (17.4, 20.5). There is no release tail in the engine, and the phonetic event is not used for synthesis. This describes the engine on its own: the offline renderer (27.3) applies formants, the envelope, breathiness and reverb around it. SRS-SYN-003 and SRS-SYN-004 stay partial until the listening evaluations.

## 16.2 Initial Engine

The MVP shall implement:

AdditiveVocalSynthesisEngine

Processing:

Phonetic Event

```
      │
      ▼
```

Fundamental Frequency

```
      │
      ▼
```

Harmonic Generation

```
      │
      ▼
```

Vocal Source Signal

```
      │
      ▼
```

Formant Processing

```
      │
      ▼
```

Envelope

```
      │
      ▼
```

Expressive Processing

```
      │
      ▼
```

Audio Buffer

# 17. Harmonic Synthesis Design

The harmonic generator shall produce a fundamental and multiple partials.

Mathematically:

signal(t) =

Σ amplitude(n) × sin(2π × n × f × t)

Where:

n = harmonic number

f = fundamental frequency

amplitude(n) = harmonic amplitude

## 17.1 Interface

```
class HarmonicGenerator:

    def generate(
        self,
        frequency: float,
        duration_seconds: float,
        sample_rate: int,
        harmonic_profile: list[float] | tuple[float, ...]
    ) -> AudioBuffer:
        ...
```

## 17.2 Processing

Example:

Fundamental: f

Harmonic 1: 1 × f

Harmonic 2: 2 × f

Harmonic 3: 3 × f

Harmonic 4: 4 × f

A voice profile can define relative amplitudes:

```
{
  "harmonics": [
    1.0,
    0.6,
    0.4,
    0.25,
    0.15
  ]
}
```

## 17.3 HarmonicGenerator Contract (Approved 2026-12-09)

*Status: Approved by the Product Owner, 2026-12-09 (Grace review incorporated). This section replaces the raw weighted sum in section 17 with the normalized form below.*

- Module and API: `svs.synthesis.harmonics.HarmonicGenerator()` with `generate(frequency, duration_seconds, sample_rate, harmonic_profile) -> AudioBuffer`. `sample_rate` is a per-call argument (section 17.1). The result is a mono `AudioBuffer`. All partials start at phase 0.
- `harmonic_profile` is a list or tuple; `harmonic_profile[n - 1]` is the weight `w_n` of harmonic `n` (`n = 1` is the fundamental).
- Signal: sample `i` is `sum over retained n of w_n * sin(2*pi*n*f*i/sample_rate)`, divided by `sum of all weights in the profile`. The divisor covers the whole profile, so the output never exceeds 1.0 in magnitude (Canonical Definitions section 8) and the level of each retained partial does not change when higher partials are dropped. A partial's amplitude is `w_n / sum(w)`; scaling the whole profile by any positive factor gives identical output.
- Nyquist: harmonic `n` is retained only when `n * f < sample_rate / 2`; others are omitted, not aliased. A fundamental at or above Nyquist raises `AudioError`. If every retained weight is zero the output is silence.
- Profile validation: a list or tuple of one or more finite numbers (booleans excluded), each at least 0, with at least one above 0, otherwise `ConfigurationError`. A zero weight is legal. Any finite weights are accepted: the implementation divides by the largest weight before summing, so very large weights cannot overflow and the output depends only on the weight ratios. `VoiceRegistry` applies the same at-least-one-positive rule when loading a profile.
- Frequency, duration and sample-rate rules and errors match section 45.4.1, including the 600-second maximum duration, the 192,000 Hz maximum sample rate, the 2^25 maximum frame count and the half-up frame count.

## 17.4 Rendering a Frequency Curve (Approved 2026-12-13)

- **API.** `HarmonicGenerator().generate_from_curve(frequency_curve, sample_rate, harmonic_profile) -> AudioBuffer`. The curve is a list, tuple or 1-D numeric array of instantaneous frequencies in Hz, one per output frame; `generate` is unchanged.
- **Phase.** `phase[i] = 2*pi*sum(curve[:i]) / sample_rate` (so `phase[0] = 0`) and partial `n` is `sin(n * phase[i])`. A constant curve equals `generate`, so a voice without vibrato sounds as before.
- **Partials.** Partial `n` is kept only if `n * max(curve) < sample_rate / 2`; none aliases during a sweep. The divisor is still the sum of every weight, so the peak is at most 1.
- **Errors.** A bad sample rate, or a curve value at or above Nyquist, raises `AudioError`; a curve that is not a non-empty 1-D sequence of finite numbers above 0 (booleans rejected) raises `InvalidNoteError`; an empty curve or one longer than 2^25 frames raises `InvalidDurationError` (checked before any copy); a bad harmonic profile raises `ConfigurationError`.

# 18. Formant Processing Design

Formants are used to shape the harmonic signal toward a vocal vowel character.

## 18.1 Design

Harmonic Signal

```
      │
      ▼
```

Vowel Formant Configuration

```
      │
      ▼
```

Formant Filter Bank

```
      │
      ▼
```

Vowel-Shaped Signal

## 18.2 Interface

```
class FormantProcessor:

    def process(
        self,
        samples,
        vowel: str,
        voice_profile: VoiceProfile,
        sample_rate: int
    ):
        ...
```

## 18.3 Configuration

A voice profile may provide vowel formant data conceptually as:

```
{
  "formants": {
    "a": [800, 1150, 2900],
    "e": [500, 1700, 2500],
    "i": [300, 2200, 3000],
    "o": [500, 900, 2400]
  }
}
```

These values shall be treated as configurable synthesis parameters rather than embedded directly into orchestration logic.

## 18.4 FormantProcessor Contract (Approved 2026-12-09)

*Status: Approved by the Product Owner, 2026-12-09 (Grace review incorporated).*

- Module and API: `svs.dsp.formants.FormantProcessor()` with `process(samples, vowel, voice_profile, sample_rate) -> AudioBuffer`. `samples` is a non-empty 1-D array-like of finite numbers; `vowel` is one of `a`, `e`, `i`, `o` (case-sensitive); `sample_rate` is a positive integer up to 192,000, and `samples` has at most 2^25 frames (checked before any copy; `AudioError` otherwise). The result is a mono `AudioBuffer` with exactly as many frames as the input; the filter's ring-out past the end of the input is not appended.
- Processing is stateless with zero initial conditions, linear (scaling the input scales the output), deterministic (SRS-SYN-005), and does not modify its input. Silence in gives silence out.
- Formant source: only `voice_profile.formants[vowel]`, a tuple `(F1, F2, F3)` in Hz. The Canonical Definitions section 4 baseline lives in the voice profiles, not in the processor.
- Filter: a cascade of three second-order resonators centered on F1, F2 and F3 with fixed bandwidths of 80, 100 and 120 Hz (module constants; the voice profile has no bandwidth field). The cascade is scaled so the largest magnitude of its frequency response is exactly 1.0 (unity peak gain), computed over the resonators actually used. Above 8 kHz the response of the shipped formant sets is below 10 percent of its peak.
- Nyquist: a formant is used only when it is below `sample_rate / 2`. A formant at or above Nyquist is omitted and the remaining resonators apply. If F1 is at or above Nyquist, `AudioError` is raised.
- Validation scope: only the selected vowel's entry is validated; whole-profile validation is `VoiceRegistry`'s job. Errors: a vowel other than `a`, `e`, `i`, `o` raises `ValidationError`; a `voice_profile` that is not a `VoiceProfile` raises `SynthesisError`; a profile with no entry for the vowel, or an entry that is not three finite numbers above zero (booleans excluded), raises `ConfigurationError`; invalid samples or an invalid sample rate raise `AudioError`.
- The processor is not yet part of the synthesis engine (section 16.1.1); integration is a later step.

# 19. ADSR Envelope Design

## 19.1 Interface

```
class EnvelopeGenerator:

    def generate(
        self,
        duration_seconds: float,
        sample_rate: int,
        attack_seconds: float,
        decay_seconds: float,
        sustain_level: float,
        release_seconds: float
    ):
        ...
```

## 19.2 Envelope Model

Amplitude

```
    ▲
    │       ┌──────────────
    │      /               \
    │     /                 \
    │____/                   \____
         A   D       S         R
──────────────────────────────────▶ Time
```

## 19.3 Validation

The implementation shall ensure:

Attack >= 0

Decay >= 0

Release >= 0

0 <= Sustain <= 1

Duration > 0

If ADSR segments exceed total duration, the generator shall proportionally adjust or reject the configuration according to the selected validation policy.

## 19.4 EnvelopeGenerator Contract (Approved 2026-12-09)

*Status: Approved by the Product Owner, 2026-12-09 (Grace review incorporated). This is the control curve; the offline renderer applies it to each event (27.3).*

- Module and API: `svs.dsp.envelope.EnvelopeGenerator()` with `generate(duration_seconds, sample_rate, attack_seconds, decay_seconds, sustain_level, release_seconds)` (section 19.1). It is stateless and deterministic (SRS-SYN-005).
- Output: a read-only 1-D `float64` NumPy array of gains, every value in [0.0, 1.0] (a control curve, not an `AudioBuffer`), with `floor(duration_seconds * sample_rate + 0.5)` values (round half up). At least 2 frames are required.
- Duration: `duration_seconds` is the total envelope length including the release, so the release is the last `release_seconds` of the envelope and a note's buffer does not grow by a release tail.
- Sample times: sample `i` is at `t = i / sample_rate`; the envelope ends at `t_end = (frames - 1) / sample_rate`, the time of its last sample.
- Curve (linear segments), with attack `A`, decay `D`, sustain `S`, release `R`:
  - attack, `0 <= t < A`: `t / A` (0 at the first sample);
  - decay, `A <= t < A + D`: `1 - (1 - S) * (t - A) / D`;
  - sustain: `S`;
  - release, `t >= t_end - R` (when `R > 0`): `S * (1 - (t - (t_end - R)) / R)`, exactly 0 at the last sample.
  - `A = 0` starts at full level (at `S` if `D = 0` too); `D = 0` steps from the attack peak to `S`; `R = 0` ends at `S` with no release (an abrupt end, as configured).
- Overlong segments: when `A + D + R` exceeds `t_end`, all three are scaled by `t_end / (A + D + R)`. The sustain segment disappears, the order attack, decay, release is kept, and the envelope runs from 0 to 0. Segments are adjusted, not rejected (section 19.3 allows either policy).
- Validation: `sample_rate` is an integer from 1 to 192,000 (booleans excluded; Canonical Definitions section 8) or `AudioError` is raised. The sample-rate cap keeps the frame calculation representable; memory is bounded by the maximum frame count below, which is checked before any array is allocated. A duration that is non-numeric, boolean, non-finite, not above zero, above 600 seconds, under 2 frames, or more than 2^25 (33,554,432) frames raises `InvalidDurationError`; the frame cap is checked before any array is allocated. At the cap one array is about 270 MB and the generator holds a small multiple of that at peak. An attack, decay or release that is non-numeric, boolean, non-finite or negative, or a sustain level that is such or outside [0, 1], raises `ConfigurationError` (the voice-profile rule, VPC_Spec section 8).
- The lifecycle (attack, decay, sustain, release, complete) is observable from the curve: rising, falling, flat, falling, ending at zero.

# 20. Vibrato Design

Vibrato shall produce periodic frequency variation.

## 20.1 Parameters

Rate

Depth

Delay

Enabled

## 20.2 Conceptual Formula

f(t) = f_base × (1 + depth × sin(2π × rate × t))

## 20.3 Interface

```
class VibratoProcessor:

    def generate_frequency_curve(
        self,
        base_frequency: float,
        duration_seconds: float,
        rate_hz: float,
        depth: float,
        sample_rate: int
    ):
        ...
```

The resulting frequency curve may be supplied to the oscillator.

## 20.4 VibratoProcessor Contract (Approved 2026-12-09)

*Status: Approved by the Product Owner, 2026-12-09 (Grace review incorporated). This is the standalone frequency curve; the oscillators currently take a constant frequency, so a phase-accumulating oscillator that consumes the curve is a later step.*

- Module and API: `svs.dsp.vibrato.VibratoProcessor()` with `generate_frequency_curve(base_frequency, duration_seconds, rate_hz, depth, sample_rate, delay_seconds=0.0, enabled=True)`. The five arguments of section 20.3 keep their order; `delay_seconds` and `enabled` follow them. The processor is stateless and deterministic (SRS-SYN-005).
- Output: a read-only 1-D `float64` array of instantaneous frequency in Hz, with `floor(duration_seconds * sample_rate + 0.5)` values (round half up). Sample `i` is at `t = i / sample_rate`.
- Curve: `base_frequency * (1 + depth * sin(2*pi*rate_hz*(t - delay_seconds)))` for `t >= delay_seconds`, and exactly `base_frequency` before that. Modulation starts at phase zero at the delay, so the curve is continuous, with no fade-in; with no delay it is the Canonical Definitions formula. A delay longer than the event gives a constant curve.
- Disabled: `enabled=False` gives a constant `base_frequency` curve, as does `depth = 0`. A disabled vibrato still has its parameters validated (VPC_Spec section 8).
- Rate: `0 < rate_hz < sample_rate / 2`. A modulation rate at or above the modulation Nyquist limit is undersampled, and the bound also keeps the phase `2*pi*rate_hz*t` finite (no overflow or NaN for any accepted rate). Rejection is `ConfigurationError`, and applies when vibrato is disabled too (approved 2026-12-09).
- Depth: `0 <= depth < 1` (a fraction of the base frequency, not hertz). The highest frequency of the curve, `base_frequency * (1 + depth)`, must be below Nyquist (`sample_rate / 2`); reaching it exactly is rejected.
- Errors: a base frequency that is non-numeric, boolean, non-finite or not above zero raises `InvalidNoteError`; a duration that is invalid, above 600 seconds, more than 2^25 frames, or rounds to zero frames raises `InvalidDurationError`; a sample rate that is invalid or above 192,000 raises `AudioError`, as does a curve that reaches Nyquist; a `rate_hz` that is not a finite number above zero or is at or above `sample_rate / 2`, a `depth` outside [0, 1), a `delay_seconds` that is not a finite number >= 0, or an `enabled` that is not a boolean raises `ConfigurationError` (the voice-profile rule).
- The curve is a control signal. These tests do not establish audible vibrato; oscillator consumption and listening evaluation are later integration and acceptance work.

## 20.5 Rendering Vibrato (Approved 2026-12-13)

- **Where.** `AdditiveVocalSynthesisEngine` builds the curve with `VibratoProcessor().generate_frequency_curve(note frequency, duration, vibrato_rate_hz, vibrato_depth, sample_rate, 0.0, vibrato_enabled)` and renders it with `generate_from_curve` (17.4). The renderer, the voice-profile schema and the public API are unchanged.
- **Behavior.** No delay and no fade-in: modulation starts at phase zero, as in the Canonical Definitions. A vibrato peak at or above Nyquist raises `AudioError` (wrapped with the track and event by the renderer), although the same note without vibrato would render. Vibrato is deterministic and does not change the level.
- **Verification.** TC-VIB-006 to 015 (QA 11.6) measure the signal. They do not establish that the vibrato sounds natural; the listening evaluation is pending, so SRS-EXP-002 stays partial.

# 21. Breathiness Design

Breathiness shall introduce a configurable noise contribution.

Filtered Noise

```
      │
      ▼
```

Gain Control

```
      │
      ▼
```

Signal Blend

```
      ▲
      │
```

Vocal Signal

## 21.1 Interface

```
class BreathinessProcessor:

    def process(
        self,
        vocal_samples,
        amount: float,
        sample_rate: int
    ):
        ...
```

Validation:

0.0 <= amount <= 1.0

## 21.2 BreathinessProcessor Contract (Approved 2026-12-10)

*Status: Approved by the Product Owner, 2026-12-10 (Grace review incorporated). This is the processor; the offline renderer (27.3) applies it per event with the voice profile's `breathiness` as `amount`.*

- Module and API: `svs.dsp.breathiness.BreathinessProcessor()` with `process(samples, amount, sample_rate, seed=0)`, which returns a read-only mono `AudioBuffer` with exactly as many frames as the input. The `seed` keyword extends the section 21.1 signature. The processor is stateless, does not modify its input, and has no enable flag: an `amount` of 0 means disabled.
- Blend: `output = (1 - amount) * samples + amount * noise`, where `noise` is unit noise scaled so that `max|noise| = max|samples|` (the input's own peak). The output peak therefore never exceeds the input peak. `amount = 0` returns the samples exactly; `amount = 1` replaces the signal with noise; a silent input gives silence.
- Noise: seeded white Gaussian noise limited to the aspiration band `[min(1000, high / 2), high]` Hz with `high = min(8000, sample_rate / 2)`, so the band is never empty. At least 99.9 percent of the noise energy lies inside the band for realistic lengths. If the input is so short that no frequency bin falls inside the band (for example one frame), unshaped white noise is used so the output is always finite.
- Determinism (SRS-SYN-005, SRS-REL-003): always deterministic; there is no non-deterministic mode. The unit noise depends only on `(seed, frame count, sample_rate)`, not on `amount` or the samples, so `output(amount) = (1 - amount) * samples + amount * output(1.0)` exactly. Different seeds give different noise. The default seed is 0. A shorter render is not promised to be a prefix of a longer one.
- Validation order: sample rate, `amount`, `seed`, samples. Validation applies even when `amount` is 0.
- Errors: an invalid `sample_rate` (non-integer, boolean, or outside 1 to 192,000) raises `AudioError`; an `amount` that is not a finite number in [0, 1] or is a boolean (never clamped), or a `seed` that is not an integer in [0, 2^32) or is a boolean, raises `ConfigurationError` (the voice-profile rule); samples that are not a non-empty 1-D array-like of finite numbers, or more than 2^25 frames, raise `AudioError`. The frame count is checked before any conversion or copy for NumPy arrays (views) and for any input with a length (lists, tuples, `array.array` and other sized array-likes); an array-like with no length is converted first, so its size is checked after conversion.
- The tests here are signal evidence (spectrum, peak, correlation, determinism). They do not establish that the result sounds natural; a listening evaluation is separate, manual acceptance work, and SRS-EXP-005 stays partial until the processor is integrated and listened to.

# 22. Effects and Reverb Design

The effects layer shall use an effect chain.

Input

```
  │
  ▼
```

Effect 1

```
  │
  ▼
```

Effect 2

```
  │
  ▼
```

Effect N

```
  │
  ▼
```

Output

## 22.1 Interface

```
class AudioEffect(ABC):

    @abstractmethod
    def process(self, samples, sample_rate: int):
        pass
```

Initial implementation:

ReverbEffect

Future implementations:

DelayEffect

ChorusEffect

EqualizerEffect

CompressorEffect

## 22.2 Reverb and EffectChain Contract (Approved 2026-12-10)

*Status: Approved by the Product Owner, 2026-12-10 (Grace review incorporated). These are the effects; the offline renderer (27.3) applies `ReverbEffect` per track with the voice profile's `reverb_amount` as `amount`.*

- Modules and API: `svs.dsp.effects` holds the abstract `AudioEffect` (`process(samples, sample_rate)`, section 22.1) and `EffectChain(effects)`; `svs.dsp.reverb` holds `ReverbEffect(amount, decay_seconds=1.5, seed=0)`. Parameters are set in the constructor, are read-only, and processing keeps no state. `process` returns a read-only mono `AudioBuffer` with exactly as many frames as the input, so the reverb tail is cut at the end of the input; a caller who wants the tail pads the input with silence.
- Validation: `amount` must be a finite number in [0, 1], `decay_seconds` (the RT60) a finite number in [0.1, 10.0], and `seed` an integer in [0, 2^32); a boolean is rejected for each, nothing is clamped, and a violation raises `ConfigurationError` at construction. In `process`, an invalid `sample_rate` (outside 1 to 192,000) raises `AudioError`, then samples that are not a non-empty 1-D array-like of finite numbers, or more than 2^25 frames, raise `AudioError`. The frame count is checked before any conversion or copy for NumPy arrays (views) and for any input with a length; an array-like with no length is converted first. Samples are validated even when `amount` is 0.
- Method: convolution with a synthetic impulse response of seeded Gaussian noise under an exponential envelope that falls 60 dB over `decay_seconds`, `max(1, round(decay_seconds * sample_rate))` frames long. The convolution shall be computed by FFT (NumPy only); direct convolution is not acceptable, because at the maximum input length it would need on the order of 10^12 operations. FFT convolution holds several complex arrays of about the padded input length at once. At the 2^25-frame limit with a long decay this is roughly 1.5 to 2 GB at peak (an estimate, not a measurement), the same order as the other generators (CD section 8); chunked processing is deferred.
- Blend: the wet signal is the convolution scaled so its peak equals the input's peak, and `output = (1 - amount) * samples + amount * wet`. The output never exceeds the input peak; `amount = 0` returns the samples exactly (bypass); a silent input gives silence. The impulse response depends only on `(seed, decay_seconds, sample_rate)`, so `output(amount) = (1 - amount) * samples + amount * output(1.0)` exactly, the reverb is time-invariant, scaling the input scales the output, and processing is always deterministic (SRS-SYN-005). The default seed is 0.
- `EffectChain(effects)`: an `AudioEffect` that applies a sequence of effects in the given order, each receiving the previous output's samples. An empty sequence is a pass-through, with the same frame-count check before conversion as `ReverbEffect`; for a non-empty chain the first effect applies its own check. The chain keeps its own copy of the sequence and chains nest. A member that is not an `AudioEffect`, or an argument that is not a list or tuple, raises `ConfigurationError` at construction. Delay, chorus and other effects are later milestones.
- The tests here are signal evidence (decay time, peak, determinism, order). They do not establish that the reverb sounds natural; a listening evaluation is separate, manual acceptance work, and SRS-EXP-003 stays partial until the effects are integrated and listened to.

# 23. Voice Profile Design

## 23.1 Model

```
@dataclass(frozen=True)
class VoiceProfile:
    voice_id: str
    display_name: str
    minimum_frequency: float
    maximum_frequency: float
    harmonic_profile: tuple[float, ...]
    formants: dict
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
```

## 23.2 Voice Registry

```
class VoiceRegistry:

    def get(self, voice_id: str) -> VoiceProfile:
        ...

    def list(self) -> list[VoiceProfile]:
        ...
```

## 23.2.1 Registry Contract Details (Approved 2026-12-08)

*Status: Approved by the Product Owner, 2026-12-08 (Grace review incorporated).*

- Module layout: `VoiceProfile` is in `svs.domain.voice_profile`; `VoiceRegistry` is in `svs.voices.registry`.
- `VoiceRegistry(voices_directory)` always receives its directory explicitly (there is no implicit default location). The shipped MVP profiles are the JSON files in `config/voices/` (`soprano`, `alto`, `tenor`, `bass`).
- The registry loads every `*.json` file in the directory at construction and ignores other files. Profile files use the JSON keys in the Canonical Definitions section 1; `harmonics`, `adsr.*`, and `vibrato.*` map to the `VoiceProfile` fields of the same meaning, and `formants` is stored as a read-only mapping of vowel to an (F1, F2, F3) tuple.
- `voice_id` lookup is exact and case-sensitive; `get("Alto")` does not return `alto`. An unknown, empty, or non-string identifier raises `VoiceNotFoundError`, and no profile is substituted.
- A missing directory, malformed JSON, a top-level value that is not an object, a missing required key (including the retired `name` key in place of `display_name`), a wrong nested structure or value type (booleans are not numbers), or a duplicate `voice_id` raises `ConfigurationError` naming the file or key. One invalid file rejects the whole load.
- `list()` returns a new list on every call.

## 23.3 Initial Profiles

soprano

alto

tenor

bass

The registry shall load profiles from configuration files or equivalent configuration sources.

# 24. Voice Range Validation Design

```
class VoiceRangeValidator:

    def validate(
        self,
        frequency: float,
        profile: VoiceProfile,
        note_name: str | None = None,
    ) -> float:
        ...
```

*Status: Approved by the Product Owner, 2026-12-08 (Grace review incorporated).*

`validate` returns the frequency to synthesize: the input unchanged when it is in range, or the shifted or clamped frequency when the profile's `range_policy` (`strict`, `octave_shift`, `pitch_clamp`) adapts it.

Validation:

minimum_frequency - 0.01 Hz <= frequency <= maximum_frequency + 0.01 Hz

The 0.01 Hz absolute tolerance absorbs the two-decimal rounding of the configured bounds (Canonical Definitions section 5), so the documented endpoint notes (for example soprano C4 and bass E2) are in range. A frequency within the tolerance is accepted and returned unchanged under every policy.

Failure behavior shall raise:

VoiceRangeError

The error should include:

- Requested frequency.
- Requested note (when `note_name` is supplied).
- Voice ID.
- Supported minimum.
- Supported maximum.

Module layout: `VoiceRangeValidator` is in `svs.voices.range_validator`; `VoiceRangeError` is in `svs.domain.errors`.

Invalid input: a frequency that is not a positive finite real number (booleans, non-numbers, NaN, infinities, and integers too large for a float are all invalid) raises `InvalidNoteError` (SRS-ERR-001). A profile whose `range_policy` is not one of the three policies raises `ConfigurationError`.

# 25. Polyphony and Voice Allocation Design

The `VoiceManager` shall track active synthesis instances.

Note Event

```
    │
    ▼
```

Voice Manager

```
    │
    ├── Active Voice 1
    ├── Active Voice 2
    ├── Active Voice 3
    └── Active Voice N
```

## 25.1 Active Voice Model

```
@dataclass
class ActiveVoice:
    note_id: str
    singing_event: SingingEvent
    voice_profile: VoiceProfile
    state: str
    start_time: float
```

States:

ATTACK

DECAY

SUSTAIN

RELEASE

COMPLETE

## 25.2 Allocation Policy

The initial implementation may use:

First Available

Future policies:

Oldest Voice Stealing

Quietest Voice Stealing

Priority-Based Allocation

# 26. Choir Synthesis and Mixing Design

A choir is represented by multiple voice tracks or multiple simultaneous voice instances.

Composition

```
    │
    ├── Soprano Track
    ├── Alto Track
    ├── Tenor Track
    └── Bass Track
```

Each track produces an audio buffer.

```
Buffer A ─┐
Buffer B ─┼──▶ Mixer ───▶ Master Buffer
Buffer C ─┤
Buffer D ─┘
```

## 26.1 Mixer Interface

```
class AudioMixer:

    def mix(
        self,
        buffers: list[AudioBuffer]
    ) -> AudioBuffer:
        ...
```

The mixer shall:

- Align buffers by timeline.
- Sum samples.
- Apply gain.
- Apply pan when stereo output is enabled.
- Detect or prevent clipping.

# 27. Composition Processing Design

## 27.1 Processing Pipeline

JSON File

```
   │
   ▼
```

CompositionParser

```
   │
   ▼
```

Schema Validation

```
   │
   ▼
```

Composition Model

```
   │
   ▼
```

Track Scheduler

```
   │
   ▼
```

Musical Events

```
   │
   ▼
```

Synthesis Pipeline

## 27.2 Composition Model

```
@dataclass(frozen=True)
class Composition:
    title: str
    tempo_bpm: float
    tracks: tuple
@dataclass(frozen=True)
class Track:
    track_id: str
    voice_id: str
    events: tuple
```

## 27.3 Offline Renderer (approved 2026-12-10)

Modules: `svs/composition/models.py` and `svs/composition/renderer.py` (`OfflineRenderer(voices, sample_rate=44100, reverb_decay_seconds=1.5, engine=None)`, `render(composition, channels=1, clipping="normalize", seed=0)`, `render_to_wav(composition, path, bit_depth=16, channels=1, clipping="normalize", seed=0)`).

- **Models.** `Track` and `Composition` are frozen; lists are stored as tuples. A track needs non-empty `track_id` and `voice_id` and `MusicalEvent` items; a composition needs a `str` title, a finite `tempo_bpm` above 0 (kept for the scheduler, unused by the renderer) and unique track ids. Violations raise `ValidationError`.
- **Construction.** `voices` is any object with `get(voice_id)`; `sample_rate` 1 to 192000 (`AudioError`); `reverb_decay_seconds` 0.1 to 10 (`ConfigurationError`); `engine` defaults to `AdditiveVocalSynthesisEngine`. `render` validates `seed` (integer, 0 to 2^32 - 1), `channels` and `clipping`.
- **Per event.** Solfège syllable (`FixedDoMapper`); the voice's range policy on the note frequency; phonetics for the event duration; engine synthesis; `FormantProcessor`; `EnvelopeGenerator` from the voice ADSR; `BreathinessProcessor`. Events run in composition order.
- **Per track.** All voices are resolved first (`VoiceNotFoundError` before any synthesis). Events are placed at their start frame (round half up) and summed without protection. If `reverb_amount` is above 0, `reverb_decay_seconds` of silence is appended and `ReverbEffect` is applied, so the output is longer than the last event by that amount.
- **Master.** `AudioMixer` with the voice pan, `channels` and `clipping` (default `normalize`). A composition with no tracks, or no events, raises `ValidationError`.
- **Timeline limit.** Before any synthesis, each track's end frame (latest start plus duration, plus the reverb tail) is checked against the shared 2^25-frame limit (`AudioError`).
- **Seeds.** Each event's noise seed derives from `seed`, the track id and the event index; the reverb seed from `seed` and the track id. Rendering is deterministic, and track order does not change any track's audio.
- **Errors.** Errors keep their type and the message is prefixed with the track id (and the event index). A non-`Composition` raises `SynthesisError`. `render_to_wav` renders completely, then writes with `WavOutputAdapter`; nothing is written on failure.
- **Option validation (approved 2026-12-14).** `render` validates, in order, the composition type (`SynthesisError`), `seed`, `channels` and `clipping` (`ConfigurationError`, by the shared `validate_mix_options` of 31.1) before voices are looked up or anything is synthesized, so a bad option fails at once with no work done and no track or event prefix. Because of this order, an option error is reported before an unknown voice (`VoiceNotFoundError`), an empty composition or a timeline error. `render_to_wav` still creates the WAV adapter first, so an invalid `bit_depth` is reported before the options, and nothing is written on failure. Output for valid options is unchanged.
- **Vibrato.** Applied by the engine (17.4, 20.5). JSON parsing and beat-to-second scheduling are separate components (27.4).

## 27.4 Composition Parser and Scheduler (approved 2026-12-11)

Modules: `svs/composition/parser.py` (`CompositionParser`: `parse(text)`, `parse_data(data)`, `parse_file(path)`) and `svs/composition/scheduler.py` (`CompositionScheduler`: `beats_to_seconds(beats, tempo_bpm)`, `schedule(composition)`).

- **Schema (version 1).** Root: `title` (string), `tempo_bpm` (number above 0) and `tracks` (list) are required; `mapping_mode` and `time_unit` are optional. Track: `track_id`, `voice` (stored as `Track.voice_id`) and `events`, all required. Event: `note` (a string such as "C4"), `start`, `duration` and `velocity`, all required; velocity has no default. Empty `tracks` and `events` lists parse; the renderer rejects an empty composition.
- **Strict input (SRS-SEC-003).** Unknown keys, duplicate keys, the JSON literals NaN, Infinity and -Infinity, booleans or strings where a number is required, and a root that is not an object are rejected. Nothing in the file is evaluated.
- **Errors.** `ValidationError` or a subclass: `InvalidNoteError` for a note, `InvalidDurationError` for a duration that is not a finite number above 0 (SRS-ERR-002). Malformed JSON reports the line and column; every other message starts with the field path (for example `tracks[0].events[2].duration`). The first problem is reported and no partial composition is returned.
- **Units.** The default time unit is seconds. `time_unit: "beats"` converts `start` and `duration` with `beats_to_seconds` (`beats * 60 / tempo_bpm`) at the composition tempo. Measures and ticks are not supported. The parser keeps file order.
- **Mapping mode (SRS-COMP-005).** Optional; the default and only accepted value is `fixed_do`. `movable_do` and `chromatic` are rejected as not yet supported; the mode is not stored on `Composition`.
- **Not checked by the parser.** Voice existence, voice range, solfège syllables (so `C#4` parses) and the 600 s event and 2^25-frame limits; the renderer checks these. Notes are strings; MIDI numbers are not accepted in files.
- **Limits.** `MAX_COMPOSITION_BYTES` (10 MiB, checked before a file is read), `MAX_TRACKS` (64), `MAX_EVENTS` (100000 in total) and JSON nesting depth; a missing file, a directory, bad UTF-8 or an unreadable file also raise `ValidationError`.
- **Scheduler.** `schedule` returns a new `Composition` with each track's events in stable start-time order; simultaneous and overlapping events are kept, and no time is changed. Non-`Composition` input raises `SynthesisError`; invalid beats or tempo (including an overflowing result) raise `ValidationError`.
- **Seeds.** The renderer derives noise seeds from the event index, so scheduling an out-of-order composition changes which event gets which noise. This is accepted; output stays deterministic for a given composition and seed.
- **Not implemented.** A render-from-file API function, the CLI, measures and ticks, and movable or chromatic mapping.

# 28. JSON Composition Format

A recommended initial structure is:

```
{
  "title": "Solfège Example",
  "tempo_bpm": 120,
  "tracks": [
    {
      "track_id": "soprano_1",
      "voice": "soprano",
      "events": [
        {
          "note": "C4",
          "start": 0.0,
          "duration": 1.0,
          "velocity": 0.8
        },
        {
          "note": "D4",
          "start": 1.0,
          "duration": 1.0,
          "velocity": 0.8
        }
      ]
    }
  ]
}
```

The parser shall separate:

File Parsing

from:

Domain Validation

and:

Synthesis

# 29. MIDI Processing Design

## 29.1 MIDI Adapter

```
class MidiInputAdapter(ABC):

    @abstractmethod
    def start(self) -> None:
        pass

    @abstractmethod
    def stop(self) -> None:
        pass
```

The adapter converts hardware/library-specific events into internal events.

## 29.2 Internal MIDI Event

```
@dataclass(frozen=True)
class MidiEvent:
    event_type: str
    note_number: int
    velocity: int
    timestamp: float
```

Supported initial events:

NOTE_ON

NOTE_OFF

## 29.3 Conversion

MIDI NOTE_ON

```
      │
      ▼
```

MidiEvent

```
      │
      ▼
```

MusicalNote

```
      │
      ▼
```

Solfège Pipeline

Velocity normalization:

normalized_velocity = midi_velocity / 127.0

# 30. Audio Buffer Design

## 30.1 Model

```
@dataclass
class AudioBuffer:
    samples: object
    sample_rate: int
    channels: int
```

The implementation should use a numerical array representation internally.

## 30.1.1 Buffer Contract Details (Approved 2026-12-08)

*Status: Approved by the Product Owner, 2026-12-08 (Grace review incorporated).*

- Module layout: `AudioBuffer` is in `svs.audio.buffer`; errors are raised as `AudioError` (Canonical Definitions section 3).
- Array library: NumPy. `samples` is stored as a read-only `float64` array that does not alias the caller's array. Mono data has shape `(frames,)`; stereo data has shape `(frames, 2)`. Only 1 or 2 channels are valid.
- `sample_rate` is a positive integer from 1 to 192,000 (booleans excluded; Canonical Definitions section 8). An invalid or larger sample rate, an invalid channel count, array shape, or non-numeric sample data raises `AudioError`. A buffer of more than 2^25 (33,554,432) frames is rejected with `AudioError` before the samples are copied (Canonical Definitions section 8).
- NaN and infinite samples are rejected at construction with `AudioError`, so they cannot reach WAV export.
- An empty buffer (zero frames) is rejected at construction with `AudioError`; every buffer therefore has a positive duration.
- A buffer may hold sample values beyond [-1.0, 1.0] (mixing headroom). `peak` reports them, and clipping protection (SRS-AUDIO-005) is applied at the output stage before export.
- `peak` is the largest absolute sample over all channels; `rms` is the root mean square over all samples and channels; `len(buffer)` is the frame count.

## 30.2 Buffer Requirements

The buffer shall support:

Length

Sample Rate

Channel Count

Duration

Peak Amplitude

Duration calculation:

duration_seconds =

frame_count / sample_rate

where a frame is one sample instant across all channels (a stereo buffer of N frames lasts N / sample_rate).

# 31. Audio Mixing Design

Mixing steps:

Voice Buffers

```
      │
      ▼
```

Timeline Alignment

```
      │
      ▼
```

Channel Normalization

```
      │
      ▼
```

Sample Summation

```
      │
      ▼
```

Gain Management

```
      │
      ▼
```

Clipping Protection

```
      │
      ▼
```

Master Buffer

Potential clipping strategies:

Peak Normalization

Soft Limiting

Hard Clipping

Configurable Limiter

The MVP should select one deterministic strategy and expose the behavior through configuration.

## 31.1 AudioMixer Contract (Approved 2026-12-10)

*Status: Approved by the Product Owner, 2026-12-10 (Grace review incorporated). This is the mixer; the offline renderer (27.3) uses it as its master stage. There is no master gain, soft limiter or humanization yet.*

- Module and API: `svs.audio.mixer` holds `MixerTrack(buffer, start_seconds=0.0, gain=1.0, pan=0.0)`, `AudioMixer` with `mix(tracks, channels=1, clipping="normalize") -> AudioBuffer` and `mix_detailed(...) -> MixResult`, and the frozen `MixResult(buffer, peak_before_protection, clipped, gain_applied, clipped_samples)`. `tracks` is a list or tuple of `MixerTrack`; a bare `AudioBuffer` is accepted as `MixerTrack(buffer)`. This extends the section 26.1 signature, which has no place for start time, gain or pan. The mixer is stateless and deterministic and does not modify its inputs.
- `MixerTrack` is immutable and validated at construction: `buffer` must be an `AudioBuffer` (`AudioError`); `start_seconds` a finite number >= 0, `gain` a finite number from 0 to 16, and `pan` a finite number from -1 (left) to 1 (right), none a boolean (`ConfigurationError`, never clamped).
- Timeline: a track starts at frame `floor(start_seconds * sample_rate + 0.5)` (round half up). All tracks must share one sample rate, which is the output's (`AudioError` otherwise). The output has `max(start_frame + frames)` frames (a gain-0 track still counts), with silence where nothing plays, summed in track order in float64. An output longer than 2^25 frames raises `AudioError` before anything is allocated.
- Option validation: `svs.audio.mixer.validate_mix_options(channels, clipping)` holds the two checks below (approved 2026-12-14) and raises `ConfigurationError` with the messages `channels must be 1 or 2, got ...` and `clipping must be one of normalize, hard_clip, none, got ...`; `mix_detailed` calls it first, and the renderer (27.3) and `render_file` (34.1) call it before doing any work.
- Channels and pan: `channels` is 1 (default) or 2 (`ConfigurationError` otherwise). Gain is applied first. Stereo output: a mono track uses a constant-power pan, `theta = (pan + 1) * pi / 4`, `left = cos(theta) * x`, `right = sin(theta) * x` (centre is `1 / sqrt(2)` per side); a stereo track uses a balance with left gain `1 - max(0, pan)` and right gain `1 + min(0, pan)`. Mono output: a mono track is unchanged and a stereo track is the average of its channels; pan is ignored, so one composition can render mono or stereo.
- Clipping protection (SRS-AUDIO-005): `clipping` is `"normalize"` (default), `"hard_clip"` or `"none"` (case-sensitive; `ConfigurationError` otherwise). `normalize` scales the whole mix by `1 / peak` when the mixed peak exceeds 1.0, so the output peak is exactly 1.0 and the shape is kept; a mix at or below 1.0 is never scaled. `hard_clip` clamps to [-1, 1]. `none` applies no protection (headroom for a later stage; the buffer may exceed 1.0).
- Diagnostics: `mix_detailed` reports the mixed peak before protection, whether it was above 1.0, the gain applied by `normalize` (1.0 otherwise), and how many values had magnitude above 1.0 before protection. `mix` returns only the buffer.
- Errors: an empty list or tuple (there is no sample rate to give a result), an argument that is not a list or tuple, a member that is neither `MixerTrack` nor `AudioBuffer`, or a sample-rate mismatch raises `AudioError`. Validation order: `channels`, `clipping` (`ConfigurationError`), then the tracks. An all-silent mix is valid.

# 32. WAV Export Design

## 32.1 Interface

```
class WavOutputAdapter:

    def write(
        self,
        buffer: AudioBuffer,
        path: str
    ) -> None:
        ...
```

## 32.2 Processing

AudioBuffer

```
    │
    ▼
```

Validate

```
    │
    ▼
```

Sample Conversion

```
    │
    ▼
```

WAV Encoder

```
    │
    ▼
```

File Write

The output implementation shall validate:

- Valid sample rate.
- Non-empty samples.
- Supported channel count.
- Writable output path.

## 32.3 WavOutputAdapter Contract (Approved 2026-12-10)

*Status: Approved by the Product Owner, 2026-12-10 (Grace review incorporated). This is the file writer; `render_to_wav` (27.3), `export_wav()` (34.1) and the CLI (35.2) use it. The name `WavOutputAdapter` (section 32.1) is the one used throughout; "WAV Exporter", "WAVExporter" and "WavFileOutputAdapter" in other documents mean the same component.*

- Module and API: `svs.audio.wav.WavOutputAdapter(bit_depth=16)` with `write(buffer, path) -> None`. The adapter is stateless. `bit_depth` is 16 (default) or 24 and is read-only; anything else (including a boolean) raises `ConfigurationError`.
- Format: a plain PCM WAV file (format tag 1), little-endian, containing only the `fmt ` and `data` chunks, so the file is exactly 44 bytes plus the sample data. The sample rate and channel count (mono or stereo, interleaved left then right) come from the buffer. The file is written with the standard-library `wave` module.
- Sample conversion: a value `x` becomes `rint(x * full_scale)`, rounding half to even, with `full_scale = 2^(bit_depth - 1) - 1` (32,767 or 8,388,607). So 1.0 and -1.0 are the largest codes, 0.0 is 0, and the most negative code is never used. There is no dither, so the same buffer always gives the same bytes (SRS-REL-003). 24-bit samples are three bytes each.
- Range: a buffer with any value of magnitude above 1.0 (headroom the mixer's `none` strategy can leave) raises `AudioError` and writes nothing. The exporter never clips or wraps silently; clipping protection is the mixer's job (CD section 8), so a caller applies `normalize` or `hard_clip` first.
- Path: `path` is a `str` or `os.PathLike` whose name ends in `.wav` (case-insensitive). The parent directory must already exist (nothing is created), and the path must not be a directory, empty or blank, or contain a null character. A buffer that is not an `AudioBuffer`, a non-path, or any of these path problems raises `AudioError`. Validation (buffer, then path, then range) happens before the file system is touched.
- Overwrite and failure: an existing file is replaced. The data is written to a temporary file in the same directory and moved into place with `os.replace`, so a failed export (including a failure while writing, or an operating system error) raises `AudioError`, leaves any existing file unchanged, leaves no temporary file behind, and never reports success when the file was not written. A reader never sees a half-written file.
- The tests read files back with the standard-library `wave` module and by parsing the RIFF header directly, so they do not depend on the exporter's own reader. They do not establish listening quality.

# 33. Real-Time Audio Design

Real-time operation is a future extension, but the design shall support it.

MIDI Input Thread

```
       │
       ▼
```

Event Queue

```
       │
       ▼
```

Audio Processing Thread

```
       │
       ▼
```

Output Buffer

```
       │
       ▼
```

Audio Device

The design should avoid:

- File I/O in audio callbacks.
- Logging at high sample frequency.
- Large dynamic allocations in the audio callback.
- Blocking network operations.

# 34. Python API Design

The public API shall expose application-level operations.

Example:

synth = SolfegeVoiceSynthesizer()

audio = synth.synthesize_note(

```
    note="C4",
    duration=1.5,
    voice="alto"
```

)

synth.export_wav(

```
    audio=audio,
    path="output.wav"
```

)

The public API should provide:

synthesize_note()

render_composition()

render_file()

export_wav()

list_voices()

get_voice()

validate_note()

Low-level DSP classes should not normally be required by API consumers.

## 34.1 Implemented Facade (approved 2026-12-11)

Module `svs/api.py`; `svs` exports `SolfegeVoiceSynthesizer` and the types and exceptions API users need.

- **One facade.** `SolfegeVoiceSynthesizer(voices_directory=None, sample_rate=44100, reverb_decay_seconds=1.5)` is a thin layer over the registry, `NoteParser`, `FixedDoMapper`, `CompositionParser`, `CompositionScheduler`, `OfflineRenderer` and `WavOutputAdapter`. Methods: `list_voices()`, `get_voice(voice_id)`, `validate_note(note)`, `map_solfege(note)`, `synthesize_note(note, duration, voice, velocity=0.8, seed=0)`, `render_composition(composition, channels=1, clipping="normalize", seed=0)`, `render_file(path, channels=1, clipping="normalize", seed=0)` and `export_wav(audio, path, bit_depth=16)`.
- **Names.** SRS-API-001 names map to these: `load_voice` is `get_voice` and `render_sequence` is `render_composition`; no duplicate methods exist. `map_solfege` (SRS and SAD) is included.
- **Voices.** `voices_directory` is a string or `Path`; the registry is read once at construction. `svs.api.DEFAULT_VOICES_DIRECTORY` is the packaged `svs/voices/profiles` directory when it exists (an installed wheel), else the checkout's `config/voices`; if neither exists a `ConfigurationError` asks for a directory (see 43). `list_voices` returns the sorted ids as a tuple.
- **Notes.** `validate_note` parses a note name (no voice range check); `map_solfege` returns the Fixed-Do result (`SolfegeMappingError` for accidentals).
- **Render options (approved 2026-12-14).** `render_file` validates `channels` and `clipping` (`validate_mix_options`, 31.1) before it reads or parses the file, so a bad option is reported even for a missing or malformed file and costs no parse; `render_composition` is checked by the renderer before any synthesis (27.3).
- **Rendering.** `synthesize_note` renders one event (start 0) through the full renderer chain, so formants, ADSR, breathiness, range policy and reverb apply and a reverb voice returns a buffer longer than the note by the decay time. `render_composition` schedules (stable start-time order) and renders; `render_file` parses a JSON file first. There is no combined render-to-file method; the CLI composes `render_file` and `export_wav`.
- **Errors (SRS-API-005).** Every invalid argument to a public method raises an `SVSError` subclass (never `TypeError`, `ValueError`, `OverflowError` or an OS error) for ordinary Python inputs, and nothing is written on failure. Objects whose conversion hooks raise are outside the guarantee.
- **Exports.** `svs.__all__` is exactly: `SolfegeVoiceSynthesizer`, `AudioBuffer`, `Composition`, `Track`, `MusicalEvent`, `MusicalNote`, `VoiceProfile` and the exceptions `SVSError`, `ValidationError`, `InvalidNoteError`, `InvalidDurationError`, `ConfigurationError`, `SolfegeMappingError`, `PhoneticResolutionError`, `VoiceNotFoundError`, `VoiceRangeError`, `AudioError` and `SynthesisError`. Additions are compatible changes; removals or renames need Product Owner approval. DSP and synthesis classes are not exported.
- **Not implemented.** Nothing from this section; the packaged voice location is in 43.

# 35. Command-Line Interface Design

Suggested commands:

svs sing

svs render

svs validate

svs voices

## 35.1 Example

svs sing \

```
  --note C4 \
  --duration 1.5 \
  --voice alto \
  --output do.wav
```

Processing:

CLI

```
 │
 ▼
```

Argument Parser

```
 │
 ▼
```

Request Object

```
 │
 ▼
```

Application Service

```
 │
 ▼
```

SVS Pipeline

The CLI shall not directly invoke low-level synthesis algorithms.

## 35.2 Implemented CLI (approved 2026-12-11)

Modules `svs/cli.py` (`main(argv=None) -> int`) and `svs/__main__.py` (`python -m svs`). In this document, SRS, TSD, QA and README, `svs ...` is shorthand for `python -m svs ...`: the installed console script `svs` (43) runs the same `main`, and `--version` prints `svs <version>`.

- **Commands.** `sing --note N --duration S --voice V --output FILE [--velocity 0.8] [--seed 0] [--sample-rate 44100] [--bit-depth 16] [--voices-directory DIR]`; `render --input FILE --output FILE [--channels 1] [--clipping normalize] [--seed 0] [--sample-rate 44100] [--bit-depth 16] [--voices-directory DIR]`; `validate --input FILE [--voices-directory DIR]`; `voices [--voices-directory DIR]`. Options are named; the SRS-CLI-003 positional composition example is conceptual. Abbreviations (`--out`) are rejected.
- **Thin layer.** Every command is `SolfegeVoiceSynthesizer` (and `CompositionParser` for `validate`); options are forwarded to the API and no domain validation is repeated.
- **Exit codes.** 0 success; 1 an `SVSError` (`error: <message>`, one line, on stderr); 2 a usage error (missing, unknown or malformed argument, or no command; usage on stderr); 3 an unexpected internal error (`internal error: <Type>: <message>`). `--help` prints to stdout and returns 0. `main` never raises `SystemExit`. Results go to stdout, problems to stderr, and a failed command writes nothing to stdout.
- **Syntax versus values.** Malformed numeric syntax (for example `--velocity loud`) is a usage error (2); a well-formed but out-of-range value (a sample rate of 0, a velocity of 1.5, channels of 3, a negative seed) is an API error (1). The no-traceback guarantee covers ordinary exceptions; `KeyboardInterrupt` and other process-level interrupts are not caught.
- **Output.** `sing` prints `Wrote <path> (<note> = <syllable>, <voice>, <seconds> s)`; `render` prints `Wrote <path> (<seconds> s, <n> channel(s))`; `validate` prints `Valid: <title> (<n> tracks, <m> events)`; `voices` prints one sorted voice id per line.
- **`validate`.** Parses strictly, checks that every track's voice exists and every note has a Fixed-Do syllable, and never synthesizes or writes files. It does not guarantee that a composition will render: voice ranges and timeline limits are applied at render time.
- **Files.** The output must end in `.wav`, is written only after a complete render, replaces an existing file atomically, and a failed command (including a write failure) leaves an existing file unchanged and creates nothing.
- **Not implemented.** Nothing from this section; packaging is in 43.

# 36. Configuration Design

Configuration categories:

System

Voice

Audio

Solfège

Effects

Runtime

Example:

```
{
  "audio": {
    "sample_rate": 44100,
    "channels": 2
  },
  "synthesis": {
    "engine": "additive"
  },
  "solfege": {
    "mapping": "fixed_do"
  }
}
```

Configuration precedence:

Default

```
   ↓
```

Configuration File

```
   ↓
```

Environment

```
   ↓
```

Runtime Override

# 37. Error Handling Design

## 37.1 Base Error

```
class SVSError(Exception):
    pass
```

Hierarchy:

SVSError

```
│
├── ValidationError
│   ├── InvalidNoteError
│   ├── InvalidDurationError
│   └── InvalidCompositionError
│
├── SolfegeMappingError
├── PhoneticResolutionError
├── VoiceRangeError
├── VoiceNotFoundError
├── SynthesisError
├── AudioError
├── MidiError
└── ConfigurationError
```

## 37.2 Error Translation

Low-Level Exception

```
       │
       ▼
```

Infrastructure Adapter

```
       │
       ▼
```

Application Error

```
       │
       ▼
```

Public API / CLI Error

Raw dependency-specific exceptions should be wrapped when they cross architectural boundaries.

# 38. Logging Design

The application shall use centralized Python logging.

Log categories:

svs.domain

svs.solfege

svs.phonetics

svs.synthesis

svs.dsp

svs.audio

svs.midi

svs.application

Recommended levels:

DEBUG

INFO

WARNING

ERROR

CRITICAL

Example:

INFO:

Rendering composition "Solfège Example"

DEBUG:

Resolved C4 to MIDI 60

DEBUG:

Mapped pitch class C to Do

WARNING:

Requested note exceeds preferred voice range

ERROR:

Unable to write WAV output

Sample-by-sample logging shall be prohibited in normal operation.

# 39. Performance and Optimization Design

## 39.1 Primary Performance Targets

Performance-sensitive operations include:

- Sample generation.
- Harmonic summation.
- Formant filtering.
- Mixing.
- Polyphonic rendering.

## 39.2 Optimization Sequence

Correctness

```
    ↓
```

Measurement

```
    ↓
```

Profiling

```
    ↓
```

Identify Bottleneck

```
    ↓
```

Optimize Algorithm

```
    ↓
```

Optimize Memory

```
    ↓
```

Evaluate Acceleration

Premature optimization shall be avoided.

## 39.3 Vectorized Processing

Where practical, operations should process blocks of samples.

Preferred conceptual model:

Audio Array

```
   │
   ▼
```

Vectorized DSP Operation

```
   │
   ▼
```

Processed Audio Array

rather than:

For every sample:

```
    perform high-level Python object operations
```

# 40. Concurrency Design

The initial offline renderer may operate synchronously.

Future concurrent processing may include:

Main Application

```
      │
      ├── MIDI Input
      ├── Event Scheduling
      └── Audio Processing
```

Concurrency shall not be introduced into core domain calculations unless required.

Potential future areas:

- Parallel track rendering.
- Independent choir voice rendering.
- Background WAV rendering.

Concurrency design must ensure deterministic behavior when deterministic rendering is requested.

# 41. Security Design

The initial application is primarily local.

Security controls include:

## 41.1 Input Validation

Validate:

Notes

Durations

Velocities

Frequencies

Voice IDs

JSON structures

Configuration values

File paths

## 41.2 File Handling

Output handling should:

- Validate paths.
- Return meaningful permission errors.
- Avoid unintended code execution from composition data.

## 41.3 Configuration

Configuration files shall be treated as data.

The implementation shall not support executable configuration content.

# 42. Testing Design

## 42.1 Unit Tests

Test:

NoteParser

FrequencyResolver

FixedDoMapper

PhoneticResolver

VoiceRegistry

VoiceRangeValidator

EnvelopeGenerator

VibratoProcessor

HarmonicGenerator

CompositionParser

Example:

Input:

C4

Expected:

MIDI = 60

Frequency ≈ 261.625565

Pitch Class = C

## 42.2 Integration Tests

C4

```
 ↓
```

Parse

```
 ↓
```

Resolve Frequency

```
 ↓
```

Map Do

```
 ↓
```

Resolve Phonetics

```
 ↓
```

Synthesize

```
 ↓
```

Generate Buffer

## 42.3 Audio Validation Tests

Validate:

Buffer is non-empty

No NaN samples

No infinite samples

Correct sample rate

Expected duration

Peak amplitude is valid

Expected dominant fundamental is approximately correct

## 42.4 Composition Tests

JSON

```
 ↓
```

Parse

```
 ↓
```

Validate

```
 ↓
```

Schedule

```
 ↓
```

Render

```
 ↓
```

WAV

## 42.5 Listening Evaluation Protocol (approved 2026-12-14)

- **Purpose.** Signal tests cannot say whether the output sounds right. `svs.evaluation` makes a human listening session repeatable and its result traceable; it does not judge sound. It is a developer tool, separate from the `svs` command and not exported from `svs`.
- **Package.** `build_listening_package(directory, voices_directory=None, sample_rate=44100, seed=0)` renders 22 fixed stimuli with the offline renderer from the shipped voices: seven Fixed-Do syllables, an ascending scale, one Do per voice, a sustained note, vibrato off and on, breathiness none, default and 0.5, reverb off and on, and a four-voice chord in mono and in stereo (pans -0.6, -0.2, 0.2, 0.6, because the shipped voices all have pan 0). A/B pairs differ in one voice-profile field, recorded as `overrides` in the manifest. Files are 16-bit WAV at the real output levels (no loudness matching). The manifest holds sizes, levels, SHA-256 hashes, the software version and seed, and `"blind": false`; it has no timestamps or paths, so the same inputs give identical bytes. Everything is rendered before anything is written, a non-empty directory is refused and nothing is overwritten.
- **Form and scoring.** The blank form is bound to the manifest by its SHA-256 and lists one row per stimulus and category (eleven categories: QA 17.7 plus Stereo Placement). `evaluate_record(record, package_directory)` first checks every WAV against the manifest hash (a changed or missing file, or a file name that is not a plain `.wav` name, is rejected), then validates the record strictly (unknown keys, the exact approved scale, an opaque reviewer id, a valid date, equipment and volume text, integer scores 1 to 5, comments of at most 1000 characters and required below 3) and returns an immutable `EvaluationSummary`. The rule is in QMP 49.1.
- **Command line.** `python -m svs.evaluation prepare DIR [--voices-directory D] [--seed N]` and `summarize --record FILE --package DIR`. `summarize` exits 0 whenever it computes a result (the outcome is printed), 1 for an `SVSError`, 2 for usage errors.
- **Verification.** TC-LISTEN-001 to 008 (QA 14.6).
- **Not implemented.** Recording the session, several reviewers or an aggregate, blind or ABX tests, a GUI, and the numeric baselines of QA 17.8. The first real listening evaluation is manual.

## 42.6 Peak memory measurement (approved 2026-12-14)

- **Purpose.** Measure how much memory the reverb and the renderer need and pin it with a margin, so a change that makes it clearly worse fails. It characterizes the current code; there is no source change, no estimator and no limit. No requirement sets an acceptable ceiling, so the budgets are regression alarms, not an approved requirement.
- **Method.** `tests/unit/memory_probe.py` runs one operation in a fresh process and prints the difference of the operating system's peak memory before and after (Windows: peak working set; Linux: `VmHWM`; macOS and others are not measured). `tracemalloc` is not used: it misses the FFT library's scratch space (about 12 percent of the reverb's peak). The tests use reverb inputs of 4 to 40 MB (2^19 to 5,000,000 frames) and render outputs of 21 MB (mono, 60 s) or 42 MB (stereo), so the largest measured peak is about 0.4 GB; the budgets were derived from exploratory runs at 100 and 200 seconds (up to 142 MB of output) that are not part of the suite.
- **Measured (Windows, Python 3.14, NumPy 2.5.5).** The reverb needs 4.3 to 8.7 times its input's bytes: the convolution uses three arrays of the next power of two above `frames + response length`, so the cost doubles when the input crosses a power of two, which a longer decay time can also cause. A render needs 6.3 times its output's bytes without reverb, 11.8 with one reverb voice, 14.8 with four and 7.7 (of the stereo output) for four in stereo. Memory grows linearly with length and by about one mono buffer per extra track, because every track's master stays in memory until the final mix.
- **Budgets.** Basis per configuration: the one-voice reverb (14) ceiling is about 25 percent above Windows exploratory values and passed on the hosted Linux run (its factor was not reported; WSL2 measured 12.67); the other ceilings are 15 to 32 percent above the hosted Linux run's failing values (reverb 12, one voice without reverb 10) or about 20 percent above the highest value of a second Linux environment, Ubuntu on WSL2 with Python 3.14.4 and NumPy 2.5.5 (four voices 22 for 18.17, four voices stereo 15 for 12.54, stereo against mono 1.7 for 1.38, per-track 2.2 for 1.83; one run each, no spread measured). Reverb at most 12 times the input; render at most 10, 14, 22 and 15 times the output for the four configurations above. The first hosted Linux run measured 10.34, 8.47 and 10.48 (and 1.52 mono buffers per extra track), so the ceilings were raised from 10, 8 and 10 (and 1.5 to 2.0) with that evidence.
- **Estimates, not measurements.** At the 2^25-frame limit: about 2.1 to 2.7 GB for the reverb alone, about 4 GB for a mono render of four reverb voices, and about 20 GB for 64 such tracks (Windows factors; with the WSL2 factors, 18.17 for four voices and 12.67 plus 63 tracks at 1.83 mono buffers, about 4.9 GB and about 34 GB; both extrapolations assuming linear scaling continues). The timeline check allows every track to reach the limit, and nothing checks the total before allocation.
- **Not implemented.** An estimator, a configurable memory limit with a controlled error, incremental mixing, releasing event buffers, a complete Linux baseline (only one hosted run, which reported just its four failures; no repeat), macOS, and measurements at the maximum size. These are separate decisions.
- **Verification.** TC-MEM-001 to 005 (QA 14.8).

# 43. Build and Packaging Design

The project shall use a Python package layout.

## 43.1 Implemented packaging (approved 2026-12-11)

- **Backend and layout.** `setuptools>=77` (`setuptools.build_meta`) with the `src/` layout. The distribution is `solfege-voice-synthesizer` and the import name is `svs`. Packages are listed explicitly in `[tool.setuptools]`, so a new subpackage under `src/svs` must be added there; the wheel tests fail if one is missing.
- **Metadata.** Version `0.1.0`, `requires-python >=3.10`, Apache-2.0 with the LICENSE file, and one runtime dependency, `numpy>=2.2`. Development tools stay in `requirements-dev.txt` (including pinned `setuptools` and, below Python 3.11, `tomli`); there is no `dev` extra.
- **Version.** One number in `pyproject.toml`, mirrored by `svs.__version__` (a test keeps them equal; it is not in `__all__`). `python -m svs --version` prints `svs <version>`.
- **Console script.** `svs = "svs.cli:main"`; `python -m svs` remains.
- **Voices.** `config/voices` stays the single source. The wheel maps it to the package `svs.voices.profiles` (`package-dir` and `package-data`); the default voices directory prefers that packaged directory (34.1).
- **Typing.** An empty `svs/py.typed` ships, because `src/` is Pyright strict.
- **Verification.** TC-PKG-001 to 007 build the wheel offline from a temporary copy (`pip wheel --no-deps --no-build-isolation`), inspect it and install it into a bare directory. See QA 14.3.
- **Editable install.** `pip install -e` of a checkout uses the checkout's sources and its `config/voices` (the packaged `svs/voices/profiles` exists only in a built wheel); source, module and voice-profile edits are seen at once and uninstalling removes the package and the launcher. TC-EDIT-001 to 006 test this in new virtual environments that see only copies of NumPy and setuptools (QA 14.5). Setuptools' default (non-strict) mode only; it needs pip 21.3 or later.
- **Not implemented.** Publishing, installing from the sdist, strict editable mode, tagged releases and macOS verification. (The CI package build is in 44.1.)

Primary build configuration:

pyproject.toml

The build shall support:

Installation

Dependency Management

Testing

Package Distribution

CLI Entry Points

# 44. CI/CD Design

## 44.1 Implemented package build (approved 2026-12-12)

The `checks` job in `.github/workflows/ci.yml` (Ubuntu, Python 3.10 and 3.14) runs, after `Tests`: `.venv/bin/python -m build --no-isolation --outdir dist` (sdist, then the wheel from it, with `build==1.6.1` and `setuptools==84.2.1` from `requirements-dev.txt`); a smoke test that installs the wheel into a fresh environment outside the checkout (dependencies resolved normally) and runs `svs --version`, `svs voices` and `svs sing`; and an upload of `dist/` as the artifact `dist` (7 days, Python 3.14 leg only, `actions/upload-artifact` v7.0.2 pinned to its commit SHA). Nothing is published and permissions stay read-only. TC-CI-001 to 009 check the workflow and the build (QA 14.4). Not verified: a hosted run, sdist installation and macOS.

Recommended pipeline:

Recommended pipeline:

Source Commit

```
     │
     ▼
```

Formatting Check

```
     │
     ▼
```

Linting

```
     │
     ▼
```

Type Checking

```
     │
     ▼
```

Unit Tests

```
     │
     ▼
```

Integration Tests

```
     │
     ▼
```

Audio Regression Tests

```
     │
     ▼
```

Package Build

```
     │
     ▼
```

Artifact Publication

## 44.2 Hosted CI confirmation (approved 2026-12-14)

- **Purpose.** Tests cannot show that GitHub ran the workflow; a person with access has to look at a real run. `svs.ci_confirmation` checks the *evidence* of that run offline, so the claim "hosted CI passed for commit X" is recorded against a verifiable record rather than a memory. It is a developer tool, not exported from `svs` and not part of the `svs` command. It imports no network library and reads no token.
- **Input.** The three REST documents for a run (`GET /repos/{owner}/{repo}/actions/runs/{id}` and its `/jobs` and `/artifacts`) saved as JSON, plus the expected commit (40 lowercase hex digits), repository (`OWNER/NAME`) and workflow id. The repository and workflow id are supplied from outside the evidence, so a run of another repository cannot satisfy the check. Only a few fields are read; a missing or mistyped field raises `ValidationError` (a wrong file never looks like a failed run). The fixtures are synthetic, so the first real run also checks that the field names are right.
- **Confirmed means** every check holds. Run: name `CI`, path `.github/workflows/ci.yml`, the expected commit, repository (case-insensitive, base repository only) and workflow id, a `push` or `pull_request` event, completed with success. Jobs: exactly the Python 3.10 and 3.14 jobs, each completed with success for the same run id and commit on an `ubuntu-latest` runner, with the checkout and setup-python steps and every named step of `ci.yml` in order and successful; `Upload distribution` succeeded on 3.14 and was skipped on 3.10. Artifacts: exactly one, `dist`, not expired, non-empty and belonging to the run. Every failed check is listed. A re-run is confirmed with a note. A test keeps the expected names equal to the workflow.
- **Output and limits.** `confirmed: yes|no`, the facts or one `finding:` line per failed check, and a `scope:` line: one commit, Linux and Python 3.10 and 3.14 only; the artifact is existence evidence (name, size, not expired), not proof of its contents; macOS, Windows, sdist install and release are not covered. Exit 0 only when confirmed, 1 when not confirmed or for an `SVSError`, 2 for usage errors.
- **Verification.** TC-CIHOST-001 to 006 (QA 14.7), plus a manual first-run procedure.
- **Not implemented.** Fetching runs, authentication, other workflows or platforms, and release checks.

# 45. Detailed Module Design

## 45.1 domain

models.py

events.py

pitch.py

validation.py

errors.py

Responsibilities:

- Core domain models.
- Musical validation.
- Pitch calculations.

## 45.2 solfege

base.py

fixed_do.py

chromatic.py

movable_do.py

Responsibilities:

- Mapping interfaces.
- Solfège strategies.

## 45.3 phonetics

models.py

resolver.py

mapping.py

Responsibilities:

- Syllable decomposition.
- Phonetic event generation.

## 45.4 synthesis

base.py

additive.py

oscillator.py

harmonics.py

Responsibilities:

- Vocal source generation.
- Harmonic generation.
- Engine implementations.

### 45.4.1 SineOscillator Contract (Approved 2026-12-09)

*Status: Approved by the Product Owner, 2026-12-09 (Grace review incorporated).*

`SineOscillator` is a separately verifiable component (TC-OSC-001, TC-OSC-002). HarmonicGenerator (TC-OSC-003 to 005) is verified separately and may build on it.

- Module and API: `svs.synthesis.oscillator.SineOscillator(sample_rate=44100)` with a read-only `sample_rate` and `generate(frequency, duration_seconds, amplitude=1.0, phase=0.0) -> AudioBuffer`.
- Output: a mono `AudioBuffer` at the oscillator's sample rate. Sample `n` is `amplitude * sin(2*pi*frequency*n/sample_rate + phase)`, with `phase` in radians (any finite value) as the phase of the first sample.
- Each call renders one event and keeps no state between calls, so identical inputs give bit-identical output (SRS-SYN-005). Samples are computed from their index, so no phase error accumulates in long events.
- Frame count: `floor(duration_seconds * sample_rate + 0.5)` (round half up). A duration that yields zero frames raises `InvalidDurationError`.
- Maximum duration: 600 seconds per `generate()` call (approved 2026-12-09). A longer duration raises `InvalidDurationError` before any frame count is computed or memory allocated, so oversized values cannot leak `OverflowError`, `ValueError` or `MemoryError`.
- `amplitude` must be in [0.0, 1.0]; zero yields silence. Values outside the range raise `AudioError`.
- Errors: an invalid frequency (non-numeric, boolean, non-finite, or not above zero) raises `InvalidNoteError`; a frequency at or above Nyquist (`sample_rate / 2`) raises `AudioError`; an invalid duration (non-numeric, boolean, non-finite, not above zero, or above 600 seconds) raises `InvalidDurationError`; an invalid amplitude or phase (non-numeric, boolean, or non-finite) raises `AudioError`; an invalid `sample_rate` (including one above 192,000) raises `AudioError` (as `AudioBuffer`). An event of more than 2^25 frames raises `InvalidDurationError` before any array is allocated.

## 45.5 dsp

envelope.py

formants.py

vibrato.py

breathiness.py

effects.py

reverb.py

Responsibilities:

- Signal transformation.

## 45.6 voices

models.py

registry.py

validator.py

loader.py

Responsibilities:

- Voice profiles.
- Loading.
- Lookup.
- Range validation.

## 45.7 composition

models.py

parser.py

validator.py

scheduler.py

Responsibilities:

- Composition data.
- Parsing.
- Validation.
- Event scheduling.

## 45.8 audio

buffer.py

mixer.py

wav.py

playback.py

Responsibilities:

- Audio representation.
- Mixing.
- File output.
- Playback abstraction.

## 45.9 midi

events.py

adapter.py

mapper.py

Responsibilities:

- Hardware adaptation.
- MIDI normalization.

## 45.10 application

synthesis_service.py

render_service.py

performance_service.py

Responsibilities:

- Application orchestration.
- Use-case implementation.

# 46. Data Flow Designs

## 46.1 Single Note

SynthesisRequest

```
       │
       ▼
```

NoteParser

```
       │
       ▼
```

MusicalNote

```
       │
       ▼
```

FixedDoMapper

```
       │
       ▼
```

SolfègeResult

```
       │
       ▼
```

PhoneticResolver

```
       │
       ▼
```

PhoneticEvent

```
       │
       ▼
```

VoiceRegistry

```
       │
       ▼
```

VoiceProfile

```
       │
       ▼
```

VocalSynthesisEngine

```
       │
       ▼
```

Raw Samples

```
       │
       ▼
```

DSP Pipeline

```
       │
       ▼
```

AudioBuffer

## 46.2 Composition

Composition File

```
       │
       ▼
```

Parser

```
       │
       ▼
```

Validator

```
       │
       ▼
```

Composition

```
       │
       ▼
```

Scheduler

```
       │
       ▼
```

Singing Events

```
       │
       ├──────────┐
       ▼          ▼
```

Synthesis A    Synthesis B

```
       │          │
       └────┬─────┘
            ▼
          Mixer
            │
            ▼
       Master Buffer
```

# 47. Sequence Designs

## 47.1 synthesize_note()

Client

```
  │
  │ synthesize_note()
  ▼
```

SynthesisService

```
  │
  ├── NoteParser.parse()
  │
  ├── SolfegeMapper.map()
  │
  ├── PhoneticResolver.resolve()
  │
  ├── VoiceRegistry.get()
  │
  ├── VoiceRangeValidator.validate()
  │
  ├── VocalSynthesisEngine.synthesize()
  │
  └── return AudioBuffer
  │
  ▼
```

Client

## 47.2 Composition Rendering

Client

```
  │
  ▼
```

RenderService

```
  │
  ├── CompositionParser.parse()
  │
  ├── CompositionValidator.validate()
  │
  ├── CompositionScheduler.schedule()
  │
  ├── Render each event
  │
  ├── AudioMixer.mix()
  │
  └── WavOutputAdapter.write()
  │
  ▼
```

WAV File

# 48. Key Algorithms

## 48.1 MIDI to Frequency

```
def midi_to_frequency(midi_note: int) -> float:
    return 440.0 * (2  ((midi_note - 69) / 12))
```

## 48.2 Velocity to Gain

```
def velocity_to_gain(velocity: float) -> float:
    return max(0.0, min(1.0, velocity))
```

Future implementations may use nonlinear velocity curves.

## 48.3 Harmonic Generation

Conceptually:

signal = zeros(sample_count)

for harmonic_index, amplitude in enumerate(

```
    harmonic_profile,
    start=1
```

):

```
    harmonic_frequency = (
        fundamental_frequency * harmonic_index
    )

    signal += amplitude * sine(
        harmonic_frequency
    )
```

The production implementation should use vectorized numerical operations where appropriate.

## 48.4 Buffer Duration

sample_count = int(

```
    duration_seconds * sample_rate
```

)

The implementation shall define and consistently apply rounding behavior.

# 49. Technical Interfaces

## 49.1 Synthesis Engine

```
class VocalSynthesisEngine(ABC):

    @abstractmethod
    def synthesize(
        self,
        event: SingingEvent,
        voice_profile: VoiceProfile,
        sample_rate: int
    ) -> AudioBuffer:
        pass
```

## 49.2 Solfège Mapper

```
class SolfegeMapper(ABC):

    @abstractmethod
    def map(
        self,
        note: MusicalNote
    ) -> SolfegeResult:
        pass
```

## 49.3 Audio Effect

```
class AudioEffect(ABC):

    @abstractmethod
    def process(
        self,
        samples,
        sample_rate: int
    ):
        pass
```

## 49.4 Audio Output

```
class AudioOutputAdapter(ABC):

    @abstractmethod
    def output(
        self,
        buffer: AudioBuffer
    ) -> None:
        pass
```

# 50. File and Directory Structure

```
solfege-voice-synthesizer/
│
├── pyproject.toml
├── README.md
├── LICENSE
│
├── docs/
│   ├── development-guide.md
│   ├── PRD.md
│   ├── SRS.md
│   ├── SAD.md
│   └── TDD.md
│
├── config/
│   ├── system.json
│   ├── voices/
│   │   ├── soprano.json
│   │   ├── alto.json
│   │   ├── tenor.json
│   │   └── bass.json
│   └── mappings/
│       └── fixed_do.json
│
├── examples/
│   ├── api/
│   └── compositions/
│
├── src/
│   └── svs/
│       ├── __init__.py
│       │
│       ├── domain/
│       ├── solfege/
│       ├── phonetics/
│       ├── synthesis/
│       ├── dsp/
│       ├── voices/
│       ├── composition/
│       ├── midi/
│       ├── audio/
│       ├── application/
│       ├── api/
│       ├── cli/
│       ├── configuration/
│       └── infrastructure/
│
└── tests/
    ├── unit/
    ├── integration/
    ├── regression/
    └── e2e/
```

# 51. Implementation Phases

## Phase 1: Core Domain

Implement:

MusicalNote

NoteParser

MIDI conversion

FrequencyResolver

Validation

Success criterion:

C4 correctly resolves to MIDI 60

and its calculated frequency.

## Phase 2: Solfège and Phonetics

Implement:

FixedDoMapper

SolfègeResult

PhoneticResolver

PhoneticEvent

Success criterion:

```
C4 → Do → d + o
```

## Phase 3: Basic Audio Synthesis

Implement:

AudioBuffer

Oscillator

HarmonicGenerator

AdditiveVocalSynthesisEngine

WAV Output

Success criterion:

A valid WAV file is generated from a note.

## Phase 4: Vocal Timbre

Implement:

Formants

Voice Profiles

ADSR

Success criterion:

The same note can produce distinguishable

configured voice characteristics.

## Phase 5: Expression

Implement:

Vibrato

Breathiness

Reverb

Velocity-based dynamics

## Phase 6: Composition

Implement:

Composition Models

JSON Parser

Validator

Scheduler

Multi-track Rendering

## Phase 7: Choir and Polyphony

Implement:

VoiceManager

Multiple Active Voices

Mixer

Stereo Processing

Clipping Protection

## Phase 8: MIDI and Real-Time Processing

Implement:

MidiInputAdapter

NOTE_ON

NOTE_OFF

Real-Time Event Scheduling

Playback Adapter

# 52. Risks and Technical Mitigations

| Risk | Technical Mitigation |
|---|---|
| Synthetic sound is not sufficiently vocal | Iteratively refine formants and harmonic profiles |
| High CPU consumption | Profile DSP and use block/vectorized operations |
| Clipping | Implement deterministic gain management |
| MIDI differences between systems | Use adapter abstraction |
| Audio device platform differences | Isolate playback behind adapters |
| Unstable dependencies | Minimize dependency coupling |
| Hard-to-test audio | Test measurable signal characteristics |
| Voice profiles become hard-coded | Use external configuration |
| Real-time latency (Future; 50 ms target per SRS-PERF-003 is non-binding for the MVP) | Keep control and audio paths separate |
| Future neural backend incompatible | Preserve synthesis engine abstraction |

# 53. Future Technical Evolution

The design supports future additions without requiring replacement of the core musical pipeline.

Potential extensions include:

Fixed Do

```
   ↓
```

Chromatic Solfège

```
   ↓
```

Movable Do

Additive DSP Engine

```
   ↓
```

Advanced Source-Filter Engine

```
   ↓
```

Hybrid Sample Engine

```
   ↓
```

Neural Vocal Engine

Additional future capabilities may include:

- GUI.
- Web interface.
- REST API.
- WebSocket performance API.
- BLE MIDI.
- Advanced MIDI controllers.
- Distributed offline rendering.
- Additional audio formats.
- Custom voice profile authoring.

## 53.1 Embedded and Single-Board Computer Deployment (Future)

Future, post-MVP; no design is approved. Technical points already known from the current implementation:

- The shared limits in `svs.audio.limits` (`MAX_SAMPLE_RATE = 192000`, `MAX_FRAMES = 2**25`) are desktop defaults. One float64 array of 2^25 frames is about 270 MB and generators hold a small multiple of it, so the Raspberry Pi Zero 2 W (about 512 MB of RAM) needs lower, configurable limits. A profile may only lower them; the Canonical Definitions values remain the maximum.
- Components compute in float64. A float32 path would need a `dtype` choice at the component boundary and a defined tolerance against the float64 reference (the 1e-9 absolute tolerance used in unit tests would not apply to float32).
- The code uses only NumPy, with no SciPy, which helps portability. NumPy availability on RISC-V (MangoPi MQ-Pro) and on each distribution shall be checked before commitment.
- The component contracts in sections 17.3 (harmonics), 18.4 (formants), 19.4 (envelope) and 20.4 (vibrato) are written as stateless, deterministic functions of their inputs. This lets a reduced C/C++ or MicroPython port for a microcontroller (Arduino Nano ESP32) be validated against reference vectors produced by the Python implementation.
- Open design items before approval: an immutable per-render or per-engine resource policy that reaches every component (including direct-component use, not only the engine) with no mutable global limits and no cross-talk between concurrent profiles; a coherent float32 type policy across `AudioBuffer`, each DSP stage, mixing and WAV conversion, with a reference-vector format; and per-board performance and acceptance targets mapped to TC-EMB-001 to TC-EMB-006.
- Vibrato is rendered offline by a whole-curve phase accumulation (17.4); a real-time port would need a streaming, block-wise version that carries the phase between blocks, which is not specified.

# Appendix A: Python Data Models

```
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class MusicalNote:
    midi_number: int
    note_name: str
    pitch_class: str
    octave: int
    frequency: float

@dataclass(frozen=True)
class MusicalEvent:
    note: MusicalNote
    start_time_seconds: float
    duration_seconds: float
    velocity: float

@dataclass(frozen=True)
class SolfegeResult:
    syllable: str
    source_pitch_class: str
    mapping_mode: str

@dataclass(frozen=True)
class PhoneticEvent:
    syllable: str
    onset: str | None
    vowel: str
    ending: str | None
    duration_seconds: float
    onset_duration_seconds: float = 0.0
    ending_duration_seconds: float = 0.0
@dataclass(frozen=True)
class SingingEvent:
    musical_event: MusicalEvent
    solfege: SolfegeResult
    phonetics: PhoneticEvent
    voice_id: str

@dataclass(frozen=True)
class VoiceProfile:
    voice_id: str
    display_name: str
    minimum_frequency: float
    maximum_frequency: float
    harmonic_profile: tuple
    formants: dict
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
```

# Appendix B: Interface Definitions

```
from abc import ABC, abstractmethod

class SolfegeMapper(ABC):

    @abstractmethod
    def map(self, note):
        pass

class VocalSynthesisEngine(ABC):

    @abstractmethod
    def synthesize(
        self,
        event,
        voice_profile,
        sample_rate
    ):
        pass

class AudioEffect(ABC):

    @abstractmethod
    def process(
        self,
        samples,
        sample_rate
    ):
        pass

class AudioOutputAdapter(ABC):

    @abstractmethod
    def output(self, buffer):
        pass

class MidiInputAdapter(ABC):

    @abstractmethod
    def start(self):
        pass

    @abstractmethod
    def stop(self):
        pass
```

# Appendix C: Configuration Examples

## System Configuration

```
{
  "audio": {
    "sample_rate": 44100,
    "channels": 2
  },
  "synthesis": {
    "engine": "additive"
  },
  "solfege": {
    "mapping": "fixed_do"
  }
}
```

## Voice Configuration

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

# Appendix D: Composition Example

```
{
  "title": "Ascending Solfege",
  "tempo_bpm": 120,
  "tracks": [
    {
      "track_id": "alto_line",
      "voice": "alto",
      "events": [
        {
          "note": "C4",
          "start": 0.0,
          "duration": 1.0,
          "velocity": 0.8
        },
        {
          "note": "D4",
          "start": 1.0,
          "duration": 1.0,
          "velocity": 0.8
        },
        {
          "note": "E4",
          "start": 2.0,
          "duration": 1.0,
          "velocity": 0.8
        },
        {
          "note": "F4",
          "start": 3.0,
          "duration": 1.0,
          "velocity": 0.8
        }
      ]
    }
  ]
}
```

Expected conceptual output:

```
C4 → Do
D4 → Re
E4 → Mi
F4 → Fa
```

# Appendix E: Complete Processing Example

Input:

Note: C4

Duration: 1.5 seconds

Voice: Alto

Velocity: 0.8

Processing:

"C4"

```
  │
  ▼
```

NoteParser

```
  │
  ▼
```

Pitch Class: C

Octave: 4

MIDI: 60

Frequency: 261.625565 Hz

```
  │
  ▼
```

FixedDoMapper

```
  │
  ▼
```

Do

```
  │
  ▼
```

PhoneticResolver

```
  │
  ▼
```

Onset: d

Vowel: o

```
  │
  ▼
```

VoiceRegistry

```
  │
  ▼
```

Alto Profile

```
  │
  ▼
```

Range Validation

```
  │
  ▼
```

Harmonic Generation

```
  │
  ▼
```

Formant Processing

```
  │
  ▼
```

ADSR

```
  │
  ▼
```

Vibrato

```
  │
  ▼
```

Breathiness

```
  │
  ▼
```

Reverb

```
  │
  ▼
```

AudioBuffer

```
  │
  ▼
```

WAV Export

Output:

A synthesized digital vocal sound

performing the Solfège syllable:

Do

# Conclusion

This Technical Design Document provides the implementation-level design for the **Solfège Voice Synthesizer (SVS)**.

The system is structured around a modular transformation pipeline:

Musical Note

```
      ↓
```

Normalized Musical Event

```
      ↓
```

Pitch and Frequency

```
      ↓
```

Solfège Mapping

```
      ↓
```

Phonetic Event

```
      ↓
```

Voice Profile

```
      ↓
```

Vocal Synthesis

```
      ↓
```

Formant and Harmonic Processing

```
      ↓
```

Expressive DSP

```
      ↓
```

Polyphony / Choir Mixing

```
      ↓
```

Audio Buffer

```
      ↓
```

Playback or WAV Output

The design establishes concrete Python-oriented modules, interfaces, data models, algorithms, configuration structures, and implementation phases while preserving extensibility for future Solfège systems, advanced vocal engines, additional voice profiles, real-time MIDI performance, BLE MIDI, graphical interfaces, network services, and future neural vocal synthesis implementations.

End of Document
