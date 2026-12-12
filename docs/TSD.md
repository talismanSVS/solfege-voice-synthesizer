# Technical Specifications Document (TSD)

## Solfège Voice Synthesizer (SVS)

**Document Version:** 1.0  
**Document Status:** Draft  
**Product:** Solfège Voice Synthesizer (SVS)  
**Primary Language:** Python  
**Architecture:** Modular, Layered, Pipeline-Based  
**Primary Processing Mode:** Offline Rendering  
**Future Processing Mode:** Real-Time MIDI / Audio  
**Document Type:** Technical Specifications Document (TSD)

**Revision History:** v1.0 – initial draft (date not recorded). v1.1 – 2026-12-05 – consistency revision (traceability, canonical definitions, real-time scope, missing values, editorial cleanup). Author: TBD.

Version: 1.1 | Status: Draft

# Table of Contents

- Introduction
- Purpose
- Scope
- Document Relationships
- Product Technical Objectives
- Technical Specification Conventions
- System Technical Overview
- System Architecture
- Execution Environment
- Software Technology Stack
- Project Structure
- Core Data Specifications
- Musical Note Specifications
- MIDI Specifications
- Pitch and Frequency Specifications
- Solfège Specifications
- Phonetic Specifications
- Voice Profile Specifications
- Vocal Synthesis Specifications
- Harmonic Synthesis Specifications
- Oscillator Specifications
- Formant Specifications
- Envelope Specifications
- Vibrato Specifications
- Breathiness Specifications
- Audio Effects Specifications
- Audio Buffer Specifications
- Audio Mixing Specifications
- Composition Specifications
- Composition File Format
- Timing and Scheduling Specifications
- Voice Management Specifications
- Choir and Polyphony Specifications
- Rendering Specifications
- WAV Output Specifications
- Real-Time Audio Specifications
- Configuration Specifications
- Python API Specifications
- Command-Line Specifications
- Logging Specifications
- Error Handling Specifications
- Validation Specifications
- Performance Specifications
- Memory Specifications
- Concurrency Specifications
- Security Specifications
- Testing Specifications
- Audio Quality Specifications
- Regression Specifications
- Build and Packaging Specifications
- CI/CD Specifications
- Observability Specifications
- Extensibility Specifications
- Implementation Specifications
- Traceability
- Acceptance Criteria
- Technical Risks
- Future Specifications
- Appendix A — Python Data Models
- Appendix B — JSON Schemas
- Appendix C — Configuration Examples
- Appendix D — Processing Examples
- Appendix E — Recommended Implementation Sequence

# 1. Introduction

The Solfège Voice Synthesizer (SVS), is a Python-based software system for generating digital vocal audio from musical note information.

The defining characteristic of SVS is that it does not primarily synthesize conventional spoken or sung lyrics.

Instead, musical notes are converted into **Solfège syllables**.

The initial Solfège vocabulary is:

Do

Re

Mi

Fa

Sol

La

Ti

For the initial Fixed-Do implementation:

```
C → Do
D → Re
E → Mi
F → Fa
G → Sol
A → La
B → Ti
```

The system transforms musical input through a deterministic processing pipeline:

Musical Input

```
      │
      ▼
```

Input Validation

```
      │
      ▼
```

Musical Note Normalization

```
      │
      ▼
```

Pitch / Frequency Resolution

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

Vocal Source Generation

```
      │
      ▼
```

Harmonic Processing

```
      │
      ▼
```

Formant Processing

```
      │
      ▼
```

Envelope Processing

```
      │
      ▼
```

Expressive DSP

```
      │
      ▼
```

Effects

```
      │
      ▼
```

Voice / Track Mixing

```
      │
      ▼
```

Master Audio Buffer

```
      │
      ▼
```

WAV / Playback Output

This document defines the concrete technical specifications necessary to implement, test, deploy, and maintain that system.

# 2. Purpose

The purpose of this TSD is to establish precise technical specifications for the implementation described by the previously created:

- Step-by-Step Development Guide
- Product Requirements Document (PRD)
- Software Requirements Specification (SRS)
- Software Architecture Document (SAD)
- Technical Design Document (TDD)

The TSD provides the technical constraints and measurable characteristics against which the implementation can be developed and evaluated.

# 3. Scope

## 3.1 Included

The system shall support:

- Musical note input.
- MIDI note input.
- Note-name parsing.
- MIDI normalization.
- Frequency calculation.
- Fixed-Do Solfège mapping.
- Phonetic Solfège representation.
- Configurable vocal profiles.
- Additive vocal synthesis.
- Harmonic synthesis.
- Formant processing.
- ADSR envelopes.
- Vibrato.
- Breathiness.
- Reverb/effects.
- Multi-note compositions.
- Multi-track compositions.
- Polyphonic rendering.
- Choir-style rendering.
- Audio mixing.
- WAV output.
- Python API.
- Command-line interface.
- Configuration files.
- Automated testing.

## 3.2 Future Scope

The architecture shall permit future support for:

- Chromatic Solfège.
- Movable Do.
- Additional Solfège systems.
- Advanced vocal synthesis.
- Sample-based synthesis.
- Neural vocal synthesis.
- Real-time MIDI.
- Real-time audio playback.
- BLE MIDI.
- GUI applications.
- Web applications.
- REST APIs.
- WebSocket APIs.
- Additional audio formats.

# 4. Document Relationships

The documentation hierarchy is:

Development Guide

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
      TSD
       │
       ▼
```

Implementation

```
       │
       ▼
```

Testing / Verification

Each document serves a distinct purpose.

| Document | Primary Concern |
|---|---|
| Development Guide | How to build the product |
| PRD | What product should be built and why |
| SRS | What the software must do |
| SAD | How the system is architected |
| TDD | How components are technically designed |
| TSD | Exact technical specifications and constraints |

# 5. Product Technical Objectives

## TS-OBJ-001 — Python-First

The core system shall be implemented primarily in Python.

## TS-OBJ-002 — Deterministic Rendering

Offline synthesis shall support deterministic rendering when supplied identical:

- Input.
- Configuration.
- Voice profiles.
- Sample rate.
- Synthesis parameters.
- Randomization seed, where applicable.

## TS-OBJ-003 — Modular Synthesis

The synthesis engine shall be replaceable without requiring changes to the musical-domain layer.

## TS-OBJ-004 — Configurable Voices

Voice characteristics shall be represented by configuration rather than hard-coded application logic.

## TS-OBJ-005 — Testable Audio

Audio processing shall produce measurable intermediate outputs that can be validated independently.

# 6. Technical Specification Conventions

Requirements are identified using the following pattern:

TS-[CATEGORY]-[NUMBER]

Examples:

TS-MUS-001

TS-SYN-001

TS-AUD-001

TS-MIDI-001

Priority levels:

| Priority | Meaning |
|---|---|
| P0 | Mandatory / core system |
| P1 | Required for initial production implementation |
| P2 | Important future enhancement |
| P3 | Optional enhancement |

# 7. System Technical Overview

The primary technical pipeline is:

Input

```
 ↓
```

Parser

```
 ↓
```

Normalizer

```
 ↓
```

Domain Model

```
 ↓
```

Musical Resolver

```
 ↓
```

Solfège Resolver

```
 ↓
```

Phonetic Resolver

```
 ↓
```

Voice Resolver

```
 ↓
```

Synthesis Engine

```
 ↓
```

DSP Pipeline

```
 ↓
```

Audio Buffer

```
 ↓
```

Mixer

```
 ↓
```

Output Adapter

The application layer shall coordinate these operations.

Low-level DSP components shall not directly access CLI arguments, configuration files, or external input streams.

# 8. System Architecture

## 8.1 Layer Structure

```
┌───────────────────────────────────────────────┐
│ External Interface Layer                      │
│ CLI │ Python API │ MIDI │ Future REST / GUI   │
├───────────────────────────────────────────────┤
│ Application Layer                             │
│ Synthesis Service │ Render Service            │
├───────────────────────────────────────────────┤
│ Domain Layer                                  │
│ Notes │ Events │ Composition │ Validation      │
├───────────────────────────────────────────────┤
│ Musical / Phonetic Layer                      │
│ Pitch │ Solfège │ Phonetics                   │
├───────────────────────────────────────────────┤
│ Synthesis Layer                               │
│ Vocal Engine │ Oscillator │ Harmonics         │
├───────────────────────────────────────────────┤
│ DSP Layer                                     │
│ Formants │ ADSR │ Vibrato │ Breath │ Effects  │
├───────────────────────────────────────────────┤
│ Audio Infrastructure                          │
│ Buffer │ Mixer │ WAV │ Playback               │
└───────────────────────────────────────────────┘
```

# 9. Execution Environment

## 9.1 Supported Operating Systems

The initial implementation should target:

- macOS
- Windows
- Linux

The core synthesis engine shall avoid unnecessary operating-system-specific dependencies.

## 9.2 Python

The project shall require Python 3.10 or later.

Python version requirements shall be declared in:

pyproject.toml

## 9.3 Hardware

Offline synthesis should operate on general-purpose modern hardware.

Real-time operation will impose stricter requirements on:

- CPU.
- Memory.
- Audio device.
- Driver/API.
- Buffer size.

# 10. Software Technology Stack

| Area | Specification |
|---|---|
| Language | Python |
| Numerical computation | NumPy-class numerical array library |
| Data models | Python dataclasses |
| Configuration | JSON |
| Testing | pytest-compatible framework |
| Logging | Python logging |
| Packaging | pyproject.toml |
| Audio output | WAV |
| MIDI | MIDI-compatible Python library |
| Source control | Git |
| CI | Automated CI pipeline |

Third-party libraries shall be isolated behind adapters when they interface with operating-system or hardware services.

# 11. Project Structure

The implementation shall follow a structure similar to:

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
│   ├── TDD.md
│   └── TSD.md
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
│
├── src/
│   └── svs/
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
│       └── infrastructure/
│
└── tests/
    ├── unit/
    ├── integration/
    ├── regression/
    └── e2e/
```

# 12. Core Data Specifications

The system shall use explicit typed models.

Recommended implementation:

```
from dataclasses import dataclass
from typing import Optional
```

Domain objects should generally be immutable.

# 13. Musical Note Specifications

## TS-MUS-001 — Musical Note Model

A musical note shall contain:

MIDI number

Note name

Pitch class

Octave

Frequency

Recommended model:

```
@dataclass(frozen=True)
class MusicalNote:
    midi_number: int
    note_name: str
    pitch_class: str
    octave: int
    frequency: float
```

## TS-MUS-002 — MIDI Range

Standard MIDI note numbers shall be constrained to:

0–127

## TS-MUS-003 — Pitch Classes

The normalized pitch-class set shall support:

C

C#

D

D#

E

F

F#

G

G#

A

A#

B

Equivalent flat notation shall be normalized internally.

For example:

```
Bb → A#
Db → C#
Eb → D#
Gb → F#
Ab → G#
```

The system should preserve the original spelling separately if musical notation fidelity becomes necessary.

# 14. MIDI Specifications

## TS-MIDI-001

MIDI `NOTE_ON` events shall be supported.

## TS-MIDI-002

MIDI `NOTE_OFF` events shall be supported.

## TS-MIDI-003

Velocity values shall be normalized:

```
0–127 → 0.0–1.0
```

## TS-MIDI-004

MIDI input shall be translated into internal domain events before synthesis.

External MIDI

```
     ↓
```

MIDI Adapter

```
     ↓
```

Internal MIDI Event

```
     ↓
```

Musical Event

# 15. Pitch and Frequency Specifications

The system shall use equal-tempered pitch calculation using A4 = 440 Hz as the default reference.

Formula:

f = 440 × 2^((m - 69) / 12)

where:

f = frequency

m = MIDI note number

Example:

MIDI 69 = 440 Hz

MIDI 60 ≈ 261.625565 Hz

The reference frequency shall be configurable in the future.

# 16. Solfège Specifications

## TS-SOL-001 — Fixed Do

The initial mapping shall be:

| Pitch Class | Solfège |
|---|---|
| C | Do |
| D | Re |
| E | Mi |
| F | Fa |
| G | Sol |
| A | La |
| B | Ti |

## TS-SOL-002 — Mapping Interface

The mapping implementation shall use an abstraction:

```
class SolfegeMapper:
    def map(self, note: MusicalNote) -> SolfegeResult:
        ...
```

## TS-SOL-003 — Octave Independence

In Fixed Do mode:

```
C3 → Do
C4 → Do
C5 → Do
```

The octave affects pitch but not the Solfège syllable.

# 17. Phonetic Specifications

The initial phonetic model shall represent each syllable as:

Onset

Vowel

Ending

Initial mappings:

| Solfège | Onset | Vowel | Ending |
|---|---|---|---|
| Do | d | o | — |
| Re | r | e | — |
| Mi | m | i | — |
| Fa | f | a | — |
| Sol | s | o | l |
| La | l | a | — |
| Ti | t | i | — |

The phonetic representation shall be independent of the synthesis engine.

# 18. Voice Profile Specifications

A voice profile shall contain:

Voice identity

Frequency range

Harmonic characteristics

Formant characteristics

Envelope

Vibrato

Breathiness

Brightness

Effects

Recommended structure:

```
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

# 19. Vocal Synthesis Specifications

## TS-SYN-001

The initial synthesis engine shall be additive.

## TS-SYN-002

The engine shall accept:

SingingEvent

VoiceProfile

Sample Rate

## TS-SYN-003

The engine shall return:

AudioBuffer

Interface:

```
class VocalSynthesisEngine:

    def synthesize(
        self,
        event,
        voice_profile,
        sample_rate
    ) -> AudioBuffer:
        ...
```

# 20. Harmonic Synthesis Specifications

The synthesized vocal source shall consist of a fundamental plus configurable harmonics.

The signal can be represented conceptually as:

x(t) = Σ Aₙ sin(2πnf t + φₙ)

where:

Aₙ = harmonic amplitude

n  = harmonic number

f  = fundamental frequency

φₙ = phase

The implementation shall support configurable harmonic amplitudes.

# 21. Oscillator Specifications

The initial oscillator shall generate a periodic waveform suitable for vocal source construction.

Minimum requirements:

- Configurable frequency.
- Configurable duration.
- Configurable sample rate.
- Phase continuity within a rendered event.
- Optional frequency modulation for vibrato.

The oscillator shall avoid unnecessary per-sample object creation.

# 22. Formant Specifications

Formants shall shape the synthetic source toward vowel characteristics.

Each vowel shall support configurable formant frequencies.

Minimum initial vowel set:

a

e

i

o

The system shall provide formant configuration independently of voice identity where practical.

Voice profiles may scale or modify formant characteristics.

# 23. Envelope Specifications

The envelope processor shall support:

Attack

Decay

Sustain

Release

Parameters:

attack_seconds >= 0

decay_seconds >= 0

0 <= sustain_level <= 1

release_seconds >= 0

The envelope shall be applied to the generated vocal signal before final mixing.

# 24. Vibrato Specifications

Vibrato shall be represented by:

Rate

Depth

Delay

Enable/Disable

The default vibrato rate shall be configurable.

A typical conceptual modulation is:

f(t) = f₀ × (1 + d × sin(2πrt))

where:

f₀ = base frequency

d  = depth

r  = vibrato rate

# 25. Breathiness Specifications

Breathiness shall be implemented as controlled noise mixed with the vocal signal.

Vocal Source

```
     │
     ├───────────────┐
     │               │
     ▼               ▼
```

Vocal Signal     Noise Generator

```
     │               │
     └──────┬────────┘
            ▼
          Mixer
            │
            ▼
       Breathier Voice
```

Breathiness shall be constrained to:

0.0–1.0

# 26. Audio Effects Specifications

The effects subsystem shall support an extensible chain.

Initial effect:

Reverb

Future effects:

Delay

Chorus

Equalization

Compression

Limiting

Effects shall implement a common interface.

```
class AudioEffect:

    def process(
        self,
        samples,
        sample_rate
    ):
        ...
```

# 27. Audio Buffer Specifications

The internal audio representation shall contain:

Samples

Sample Rate

Channel Count

Example:

```
@dataclass
class AudioBuffer:
    samples: object
    sample_rate: int
    channels: int
```

## Required Properties

An `AudioBuffer` shall provide or permit determination of:

- Sample count.
- Duration.
- Channel count.
- Sample rate.
- Peak amplitude.
- RMS level.

# 28. Audio Mixing Specifications

The mixer shall:

- Determine output duration.
- Align tracks by start time.
- Expand the master buffer as necessary.
- Sum track samples.
- Apply gain.
- Apply stereo positioning if applicable.
- Prevent unacceptable clipping.
- Produce a master buffer.

Conceptual flow:

```
Track 1 ─┐
Track 2 ─┤
Track 3 ─┼──► Alignment ─► Summation ─► Gain ─► Master
Track N ─┘
```

# 29. Composition Specifications

A composition shall contain:

Title

Tempo

Tracks

Each track shall contain:

Track ID

Voice ID

Musical Events

Each event shall contain:

Note

Start time

Duration

Velocity

# 30. Composition File Format

The initial external format shall be JSON.

Example:

```
{
  "title": "Ascending Solfège",
  "tempo_bpm": 120,
  "tracks": [
    {
      "track_id": "soprano",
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

The composition parser shall reject malformed input. The implemented schema, error contract and limits are in TDD 27.4 (approved 2026-12-11).

# 31. Timing and Scheduling Specifications

All internal scheduling shall use seconds as the canonical timing representation.

The system may accept musical timing through:

BPM

Beats

Measures

Ticks

Seconds

but shall normalize events into absolute time.

Example:

start_time_seconds

duration_seconds

shall be the canonical internal representation.

# 32. Voice Management Specifications

The Voice Manager shall:

- Resolve voice profiles.
- Track active voices.
- Allocate synthesis instances.
- Track voice state.
- Support polyphonic rendering.
- Provide voice lifecycle information.

Voice lifecycle:

ATTACK

```
  ↓
```

DECAY

```
  ↓
```

SUSTAIN

```
  ↓
```

RELEASE

```
  ↓
```

COMPLETE

# 33. Choir and Polyphony Specifications

The system shall support multiple simultaneous voice tracks.

Example:

Soprano

```
    C4
```

Alto

```
    G3
```

Tenor

```
    E3
```

Bass

```
    C2
```

The tracks shall be rendered independently and mixed.

Future implementations may introduce:

- Randomized micro-detuning.
- Timing variation.
- Per-voice expression variation.
- Stereo spread.

Any intentional randomization shall be controllable and seedable.

# 34. Rendering Specifications

The offline renderer shall support:

Single Note

Single Track

Multiple Tracks

Polyphony

Choir

Rendering sequence:

Parse

```
 ↓
```

Validate

```
 ↓
```

Normalize

```
 ↓
```

Schedule

```
 ↓
```

Resolve

```
 ↓
```

Synthesize

```
 ↓
```

Process

```
 ↓
```

Mix

```
 ↓
```

Export

## 34.1 Implemented Renderer Scope (approved 2026-12-10)

The implemented renderer covers the Resolve, Synthesize, Process, Mix and Export steps for an in-memory `Composition` whose events are already in seconds. Parse, Validate, Normalize and Schedule remain separate milestones. The detailed rules are in TDD 27.3.

# 35. WAV Output Specifications

The initial required audio file format shall be WAV.

Output configuration shall include:

Sample Rate

Bit Depth

Channel Count

Recommended initial sample rate:

44100 Hz

Default bit depth: 16-bit PCM (24-bit PCM configurable).

The implementation shall permit future configuration of:

48000 Hz

96000 Hz

if required.

# 36. Real-Time Audio Specifications

Real-time processing is a future capability (SRS-CORE-004 and SRS-PERF-003 are Future, post-MVP).

The architecture shall separate:

Control/Event Path

from:

Audio Path

Real-time flow:

MIDI

```
 │
 ▼
```

Event Queue

```
 │
 ▼
```

Voice Manager

```
 │
 ▼
```

Audio Renderer

```
 │
 ▼
```

Audio Buffer

```
 │
 ▼
```

Audio Device

The real-time audio path shall avoid blocking operations.

# 37. Configuration Specifications

Configuration shall be externalized.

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

Default Configuration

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

Runtime Parameters

Higher-priority configuration shall override lower-priority configuration.

# 38. Python API Specifications

The public Python API shall expose high-level operations.

Example:

```
from svs import SolfegeVoiceSynthesizer
```

synth = SolfegeVoiceSynthesizer()

audio = synth.synthesize_note(

```
    note="C4",
    duration=1.0,
    voice="alto"
```

)

synth.export_wav(

```
    audio,
    "do.wav"
```

)

Recommended API:

synthesize_note()

render_composition()

render_file()

export_wav()

list_voices()

get_voice()

validate_note()

# 39. Command-Line Specifications

The CLI shall expose:

svs sing

svs render

svs validate

svs voices

Example:

svs sing \

```
    --note C4 \
    --duration 1.5 \
    --voice alto \
    --output do.wav
```

Composition rendering:

svs render \

```
    --input composition.json \
    --output composition.wav
```

Validation:

svs validate \

```
    --input composition.json
```

Voice discovery:

svs voices

In this section `svs ...` is shorthand for `python -m svs ...`; the implemented options, exit codes and validation scope are in TDD 35.2 (approved 2026-12-11).

# 40. Logging Specifications

Logging shall use Python's logging infrastructure.

Recommended namespaces:

svs.domain

svs.solfege

svs.phonetics

svs.synthesis

svs.dsp

svs.audio

svs.midi

svs.application

Normal logs shall not contain sample-by-sample output.

# 41. Error Handling Specifications

The system shall use application-specific exception types.

```
class SVSError(Exception):
    pass

class ValidationError(SVSError):
    pass

class InvalidNoteError(ValidationError):
    pass

class VoiceRangeError(SVSError):
    pass

class SolfegeMappingError(SVSError):
    pass

class SynthesisError(SVSError):
    pass

class AudioError(SVSError):
    pass

class MidiError(SVSError):
    pass

class InvalidDurationError(ValidationError):
    pass

class InvalidCompositionError(ValidationError):
    pass

class ConfigurationError(SVSError):
    pass

class PhoneticResolutionError(SVSError):
    pass

class VoiceNotFoundError(SVSError):
    pass
```

Errors crossing external boundaries shall be translated into user-readable messages.

# 42. Validation Specifications

The following values shall be validated.

## Musical Inputs

MIDI number

Note name

Pitch class

Octave

## Timing

Start >= 0

Duration > 0

## Dynamics

0 <= velocity <= 1

## Voice

Valid voice ID

Valid frequency range

## DSP

Valid ADSR

Valid vibrato parameters

Valid breathiness

Valid effect configuration

# 43. Performance Specifications

Performance optimization shall be driven by measurement.

The implementation should prioritize:

- Vectorized numerical processing.
- Efficient memory allocation.
- Block processing.
- Reuse of buffers where safe.
- Avoidance of redundant pitch calculations.
- Caching immutable voice configuration.

The system shall not sacrifice correctness for premature optimization.

# 44. Memory Specifications

The renderer shall estimate output buffer size before allocation where practical.

For mono audio:

samples =

duration_seconds × sample_rate

For multiple channels:

total_sample_values =

samples × channel_count

Long compositions shall be designed to avoid unnecessary duplication of full intermediate buffers.

# 45. Concurrency Specifications

The initial offline implementation may be synchronous.

Future parallel rendering may partition:

Composition

```
   │
   ├── Track A
   ├── Track B
   ├── Track C
   └── Track D
```

into independent render jobs.

Parallel processing shall only be introduced where:

- It improves performance.
- Determinism can be maintained.
- Memory consumption remains acceptable.

# 46. Security Specifications

The system shall treat composition and configuration files as untrusted data.

The implementation shall:

- Validate JSON.
- Validate numerical values.
- Restrict unsupported operations.
- Avoid dynamic code execution.
- Validate output paths.
- Handle filesystem errors safely.

The system shall not execute arbitrary Python code from composition files or configuration files.

# 47. Testing Specifications

Testing shall be divided into:

Unit

Integration

Audio Verification

Regression

End-to-End

Performance

## 47.1 Unit Testing

Required unit-test targets include:

NoteParser

FrequencyResolver

SolfègeMapper

PhoneticResolver

VoiceRegistry

VoiceRangeValidator

HarmonicGenerator

EnvelopeGenerator

VibratoProcessor

BreathinessProcessor

FormantProcessor

Mixer

CompositionParser

## 47.2 Integration Testing

At minimum:

Note

```
 ↓
```

Solfège

```
 ↓
```

Phonetics

```
 ↓
```

Voice

```
 ↓
```

Synthesis

```
 ↓
```

Audio

shall be tested as a complete pipeline.

# 48. Audio Quality Specifications

Audio validation shall include measurable checks.

## 48.1 Structural

Verify:

Correct sample rate

Correct channel count

Expected duration

Non-empty output

## 48.2 Numerical

Verify:

No NaN values

No infinite values

No unexpected DC explosion

Peak amplitude within defined limits

## 48.3 Musical

Verify:

Correct pitch

Correct Solfège mapping

Correct event duration

Correct timing

# 49. Regression Specifications

Audio regression testing shall use stable test compositions.

Example:

C4 Do

D4 Re

E4 Mi

F4 Fa

G4 Sol

A4 La

B4 Ti

Regression checks may include:

Duration

Peak level

RMS level

Fundamental frequency

Spectral characteristics

Exact waveform comparison should only be used when the rendering pipeline is guaranteed to be deterministic across the test environment.

# 50. Build and Packaging Specifications

*Implemented 2026-12-11: see TDD 43.1 for the approved metadata, `setuptools` build, `svs = svs.cli:main` console script and packaged voice profiles, and QA 14.3 for TC-PKG-001 to 007; the editable install is tested by TC-EDIT-001 to 006 (QA 14.5).*

The project shall be packaged using:

pyproject.toml

The package shall define:

- Python version.
- Dependencies.
- Optional development dependencies.
- CLI entry point.
- Package metadata.
- Test configuration.

Example conceptual entry point:

svs = svs.cli:main

# 51. CI/CD Specifications

*Implemented 2026-12-12: the Package Build stage is in `.github/workflows/ci.yml`; see TDD 44.1 and QA 14.4 (TC-CI-001 to 009). It has not run on GitHub yet.*

The CI pipeline shall execute:

Checkout

```
   ↓
```

Dependency Installation

```
   ↓
```

Formatting

```
   ↓
```

Linting

```
   ↓
```

Type Checking

```
   ↓
```

Unit Tests

```
   ↓
```

Integration Tests

```
   ↓
```

Audio Tests

```
   ↓
```

Package Build

A build shall not be considered production-ready if mandatory tests fail.

# 52. Observability Specifications

The system shall provide sufficient diagnostics to determine:

- What composition was rendered.
- What voice was selected.
- What synthesis engine was used.
- What sample rate was used.
- How many events were processed.
- How long rendering took.
- Whether clipping occurred.
- Whether warnings occurred.

A render summary should conceptually contain:

Composition: Ascending Solfège

Tracks: 4

Events: 32

Sample Rate: 44100

Duration: 32.0 sec

Engine: additive

Peak: ...

Render Time: ...

Warnings: 0

# 53. Extensibility Specifications

The architecture shall allow implementations to be added through interfaces rather than modifications to unrelated components.

## Solfège

SolfègeMapper

```
├── FixedDoMapper
├── ChromaticMapper
└── MovableDoMapper
```

## Synthesis

VocalSynthesisEngine

```
├── AdditiveVocalEngine
├── SampleVocalEngine
└── NeuralVocalEngine
```

## Effects

AudioEffect

```
├── Reverb
├── Delay
├── Chorus
├── Equalizer
└── Compressor
```

# 54. Implementation Specifications

The implementation shall proceed incrementally.

## Stage 1 — Domain

Implement:

MusicalNote

MusicalEvent

Pitch

Frequency

Validation

## Stage 2 — Solfège

Implement:

SolfègeResult

FixedDoMapper

## Stage 3 — Phonetics

Implement:

PhoneticEvent

PhoneticResolver

## Stage 4 — Basic Synthesis

Implement:

AudioBuffer

Oscillator

HarmonicGenerator

## Stage 5 — Vocal Timbre

Implement:

Formants

Voice Profiles

ADSR

## Stage 6 — Expression

Implement:

Vibrato

Breathiness

Reverb

## Stage 7 — Composition

Implement:

JSON Parser

Composition Model

Scheduler

Renderer

Mixer

## Stage 8 — MIDI

Implement:

MIDI Adapter

NOTE_ON

NOTE_OFF

## Stage 9 — Real-Time

Implement:

Event Queue

Voice Manager

Audio Playback

# 55. Traceability

The major technical requirements shall map to the previously defined requirements.

| Technical Area | Related Requirement Area |
|---|---|
| Note Parsing | Musical Input |
| Frequency Resolver | Pitch Processing |
| Solfège Mapper | Solfège Generation |
| Phonetic Resolver | Vocalization |
| Voice Profiles | Voice Configuration |
| Additive Engine | Vocal Synthesis |
| Formants | Vocal Timbre |
| ADSR | Dynamics |
| Vibrato | Expression |
| Breathiness | Expression |
| Mixer | Polyphony |
| JSON Parser | Composition |
| MIDI Adapter | MIDI Input |
| WAV Adapter | Audio Output |
| CLI | User Interface |
| Python API | Programmatic Interface |
| Automated Tests | Quality Assurance |

# 56. Acceptance Criteria

The implementation shall be considered technically acceptable when the following baseline capabilities are demonstrated.

## AC-001 — Single Note

Given:

C4

the system produces:

Do

with the corresponding C4 pitch.

## AC-002 — Solfège Scale

Given:

C4 D4 E4 F4 G4 A4 B4 C5

the system produces:

Do Re Mi Fa Sol La Ti Do

## AC-003 — Audio

The system produces a valid WAV file.

## AC-004 — Voice Profiles

At least the conceptual voice profiles shall be supported:

Soprano

Alto

Tenor

Bass

## AC-005 — Composition

A JSON composition can be parsed, validated, rendered, mixed, and exported.

## AC-006 — Polyphony

Multiple simultaneous note events can be rendered.

## AC-007 — Error Handling

Invalid notes, invalid durations, invalid voice identifiers, and malformed compositions shall generate controlled errors.

## AC-008 — Testing

Core musical, phonetic, synthesis, and rendering components shall have automated tests.

# 57. Technical Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Synthetic voice sounds artificial | High | Improve harmonic/formant models |
| Formant model insufficient | High | Configurable formant profiles |
| CPU usage too high | Medium | Vectorized DSP |
| Real-time latency (Future; 50 ms target per SRS-PERF-003 is non-binding for the MVP) | High | Block-based processing |
| Polyphony consumes memory | Medium | Streaming / buffer management |
| MIDI hardware differences | Medium | Adapter architecture |
| Dependency compatibility | Medium | Encapsulate dependencies |
| Audio regression instability | Medium | Deterministic rendering |
| Poor vowel intelligibility | High | Improve phonetic and formant modeling |
| Voice range conflicts | Medium | Explicit range validation |

# 58. Future Specifications

Future versions may specify:

## TSD 2.x

- Chromatic Solfège.
- Movable Do.
- More detailed phoneme timing.
- Advanced formant synthesis.
- Stereo choir modeling.
- More sophisticated vocal articulation.

## TSD 3.x

- Real-time MIDI.
- Real-time audio.
- GUI.
- Performance controls.
- Automation.

## TSD 4.x

- Neural synthesis.
- Learned vocal models.
- Voice cloning where legally and ethically appropriate.
- Advanced singing expression.
- Humanization models.

## TSD 5.x

- Single-board computer deployment (Class A): Raspberry Pi Zero 2 W, Radxa Zero 3W, MangoPi MQ-Pro.
- Deployment resource profiles, optional float32 processing, headless CLI and MIDI operation.
- Microcontroller feasibility (Class B): Arduino Nano ESP32, with a reduced DSP core and reference-vector validation.
- Per-board dependency verification (NumPy availability, especially on RISC-V) and render-time budgets.

# Appendix A — Python Data Models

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
    onset: Optional[str]
    vowel: str
    ending: Optional[str]
    duration_seconds: float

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

# Appendix B — JSON Schemas

## B.1 Composition

Conceptual schema:

```
{
  "type": "object",
  "required": [
    "title",
    "tempo_bpm",
    "tracks"
  ],
  "properties": {
    "title": {
      "type": "string"
    },
    "tempo_bpm": {
      "type": "number",
      "exclusiveMinimum": 0
    },
    "tracks": {
      "type": "array"
    }
  }
}
```

## B.2 Musical Event

```
{
  "type": "object",
  "required": [
    "note",
    "start",
    "duration",
    "velocity"
  ],
  "properties": {
    "note": {
      "type": "string"
    },
    "start": {
      "type": "number",
      "minimum": 0
    },
    "duration": {
      "type": "number",
      "exclusiveMinimum": 0
    },
    "velocity": {
      "type": "number",
      "minimum": 0,
      "maximum": 1
    }
  }
}
```

# Appendix C — Configuration Examples

## C.1 System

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

## C.2 Voice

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
    "decay_seconds": 0.1,
    "sustain_level": 0.8,
    "release_seconds": 0.2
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

# Appendix D — Processing Examples

## D.1 Single Note

Input:

Note: C4

Duration: 1.5 seconds

Voice: Alto

Velocity: 0.8

Processing:

C4

```
 ↓
```

MIDI 60

```
 ↓
```

261.625565 Hz

```
 ↓
```

Do

```
 ↓
```

d + o

```
 ↓
```

Alto Voice Profile

```
 ↓
```

Harmonics

```
 ↓
```

Formants

```
 ↓
```

ADSR

```
 ↓
```

Vibrato

```
 ↓
```

Breathiness

```
 ↓
```

Reverb

```
 ↓
```

AudioBuffer

```
 ↓
```

WAV

## D.2 Scale

Input:

C4 D4 E4 F4 G4 A4 B4 C5

Output mapping:

Do Re Mi Fa Sol La Ti Do

## D.3 Choir

```
Soprano ──► Synth ──┐
Alto ─────► Synth ──┤
Tenor ────► Synth ──┼──► Mixer ──► Master
Bass ─────► Synth ──┘
```

# Appendix E — Recommended Implementation Sequence

The complete implementation should follow this dependency order:

1. Project Skeleton

```
       ↓
```

2. Domain Models

```
       ↓
```

3. Note Parser

```
       ↓
```

4. Frequency Resolver

```
       ↓
```

5. Solfège Mapper

```
       ↓
```

6. Phonetic Resolver

```
       ↓
```

7. Audio Buffer

```
       ↓
```

8. Oscillator

```
       ↓
```

9. Harmonic Generator

```
       ↓
```

10. Basic Vocal Engine

```
       ↓
```

11. ADSR

```
       ↓
```

12. Formant Processing

```
       ↓
```

13. Voice Profiles

```
       ↓
```

14. Vibrato

```
       ↓
```

15. Breathiness

```
       ↓
```

16. Reverb

```
       ↓
```

17. Mixer

```
       ↓
```

18. Composition Parser

```
       ↓
```

19. Composition Scheduler

```
       ↓
```

20. Offline Renderer

```
       ↓
```

21. WAV Export

```
       ↓
```

22. CLI

```
       ↓
```

23. MIDI Adapter

```
       ↓
```

24. Polyphony

```
       ↓
```

25. Choir Processing

```
       ↓
```

26. Real-Time Audio

# Final Technical Summary

The SVS technical implementation is centered on a strict separation between musical semantics and audio synthesis.

The complete transformation is:

NOTE

```
 │
 ├── Pitch
 │     └── Frequency
 │
 └── Pitch Class
       └── Solfège
             └── Phonetics
                   └── Vocal Synthesis
                         ├── Harmonics
                         ├── Formants
                         ├── ADSR
                         ├── Vibrato
                         ├── Breathiness
                         └── Effects
                               │
                               ▼
                          Audio Buffer
                               │
                               ▼
                             Mixer
                               │
                               ▼
                        WAV / Real-Time
```

The resulting implementation provides a foundation for a Python-based digital vocal instrument whose fundamental semantic input is **musical notation rather than textual lyrics**.

The architecture intentionally isolates the following concerns:

Musical Meaning

```
      ≠
```

Phonetic Representation

```
      ≠
```

Vocal Timbre

```
      ≠
```

Audio Processing

```
      ≠
```

Audio Output

This separation is critical to allowing future development of more sophisticated vocal synthesis technologies without redesigning the musical and Solfège processing layers.

The initial implementation therefore establishes a progression from:

C4

to:

Do

to:

/d/ + /o/

to:

Vocalized "Do" at C4

and ultimately to:

Complete Solfège Composition

```
        ↓
```

Multi-Voice Vocal Synthesis

```
        ↓
```

Mixed Audio Performance

while maintaining a modular Python architecture suitable for continued development, testing, optimization, and eventual real-time operation.

End of Document
