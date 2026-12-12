# Software Architecture Document (SAD)

## Solfège Voice Synthesizer (SVS)

**Document Version:** 1.0  
**Status:** Draft  
**Primary Implementation Language:** Python  
**Product Type:** Digital Musical Vocal Synthesis Platform  
**Product Name:** Solfège Voice Synthesizer (SVS)

**Revision History:** v1.0 – initial draft (date not recorded). v1.1 – 2026-12-05 – consistency revision (traceability, canonical definitions, real-time scope, missing values, editorial cleanup). Author: TBD.

Version: 1.1 | Status: Draft

# Table of Contents

- Introduction
- Purpose
- Scope
- Architectural Goals
- Architectural Drivers
- Architectural Principles
- References
- System Context
- High-Level Architecture
- Architectural Style
- Technology Architecture
- Logical Architecture
- Core Component Architecture
- Musical Processing Architecture
- Solfège Mapping Architecture
- Phonetic Processing Architecture
- Vocal Synthesis Architecture
- DSP and Expressive Processing Architecture
- Voice Profile Architecture
- Composition Architecture
- MIDI Architecture
- Polyphony and Choir Architecture
- Audio Architecture
- Data Architecture
- API Architecture
- CLI Architecture
- Configuration Architecture
- Error Handling Architecture
- Logging and Observability Architecture
- Security Architecture
- Performance Architecture
- Deployment Architecture
- Development Architecture
- Testing Architecture
- Module Structure
- Key Data Flows
- Architectural Interfaces
- Architectural Decisions
- Scalability and Future Evolution
- Requirements Traceability
- Risks and Mitigations
- Implementation Roadmap
- Appendix A: Suggested Project Structure
- Appendix B: Core Data Models
- Appendix C: Example Processing Sequences

# 1. Introduction

The Solfège Voice Synthesizer (SVS), is a Python-based software platform for generating digital vocal audio from musical note events.

The defining characteristic of SVS is that it does not synthesize arbitrary spoken language as its primary function. Instead, it transforms musical pitch information into vocalized **Solfège syllables**.

The initial Solfège vocabulary consists of:

Do

Re

Mi

Fa

Sol

La

Ti

The fundamental architectural transformation is:

Musical Input

```
      │
      ▼
┌──────────────────────┐
│ Input Normalization  │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ Musical Processing   │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ Pitch Resolution     │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ Solfège Mapping      │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ Phonetic Processing  │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ Vocal Synthesis      │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ Expressive DSP       │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ Voice / Choir Mixer  │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ Audio Output         │
└──────────────────────┘
```

The architecture is designed to support both an initial deterministic DSP-oriented implementation and future evolution toward more advanced synthesis methods.

# 2. Purpose

The purpose of this Software Architecture Document is to define the high-level and detailed architecture of the SVS platform.

This document describes:

- Architectural principles.
- Major software components.
- Component responsibilities.
- Module boundaries.
- Data flow.
- External interfaces.
- Core data models.
- Audio processing architecture.
- MIDI integration architecture.
- Voice and choir architecture.
- Technology decisions.
- Deployment architecture.
- Performance considerations.
- Security considerations.
- Testing architecture.
- Future extensibility.

This SAD is intended to provide an architectural foundation for implementation of the requirements defined in the previously created PRD and SRS.

# 3. Scope

This architecture covers the core SVS software platform, including:

- Musical input processing.
- MIDI processing.
- Note normalization.
- Pitch and frequency calculation.
- Fixed Do Solfège mapping.
- Extensible Solfège mapping.
- Phonetic decomposition.
- Vocal synthesis.
- Harmonic generation.
- Formant processing.
- ADSR envelope generation.
- Vibrato.
- Breathiness architecture.
- Reverb and effects processing.
- Voice profiles.
- Polyphonic synthesis.
- Choir synthesis.
- Composition processing.
- JSON composition input.
- WAV generation.
- Audio playback abstraction.
- Python API.
- Command-line interface.
- Logging.
- Error handling.
- Automated testing.

The initial implementation shall be primarily Python-based.

# 4. Architectural Goals

The architecture shall achieve the following goals.

## AG-001: Modularity

Each major processing concern shall be isolated.

Musical Logic

≠

Solfège Logic

≠

Phonetic Logic

≠

Synthesis Logic

≠

Audio Device Logic

This separation allows the implementation of one subsystem to evolve without requiring extensive changes to unrelated subsystems.

## AG-002: Extensibility

The architecture shall support future addition of:

- New Solfège systems.
- Chromatic syllables.
- Movable Do.
- New voice types.
- New synthesis engines.
- Neural synthesis backends.
- New MIDI controllers.
- BLE MIDI.
- GUI clients.
- Network APIs.
- Additional audio formats.

## AG-003: Testability

Musical and synthesis components shall be independently testable.

For example:

Input C4

```
   ↓
```

Expected MIDI = 60

Expected Frequency ≈ 261.625565 Hz

Expected Solfège = Do

These operations shall be testable without requiring physical audio hardware.

## AG-004: Determinism

The architecture shall support deterministic operation for:

- Automated testing.
- Regression testing.
- Offline rendering.
- Reproducible audio generation.

Randomized humanization features shall be optional and controllable.

## AG-005: Real-Time Readiness

The architecture shall support future real-time synthesis while allowing offline rendering to be implemented first.

## AG-006: Platform Independence

The core musical and synthesis logic shall avoid unnecessary dependencies on a specific operating system.

Target operating systems are:

Linux

macOS

Windows

# 5. Architectural Drivers

The primary architectural drivers are derived from the previously defined product and software requirements.

| Driver | Architectural Impact |
|---|---|
| Python primary implementation | Python packages and interfaces |
| Note-driven operation | Central musical event model |
| Solfège output | Dedicated mapping subsystem |
| Vocal timbre | Harmonic and formant architecture |
| Multiple voices | Profile-based voice configuration |
| MIDI support | Input adapter layer |
| Polyphony | Voice allocation and mixing |
| Choir support | Multi-instance synthesis and spatial mixing |
| WAV export | Audio rendering subsystem |
| Real-time target | Buffer-oriented processing |
| Offline rendering | Deterministic render pipeline |
| Extensibility | Strategy and adapter patterns |
| Automated testing | Independent pure-function components |

# 6. Architectural Principles

## AP-001: Separation of Concerns

Each subsystem shall have a narrowly defined responsibility.

## AP-002: Dependency Direction

High-level musical logic shall not depend directly on low-level audio device implementations.

Preferred dependency direction:

Interfaces

```
    ↑
```

Application Services

```
    ↑
```

Domain Logic

```
    ↑
```

Infrastructure Adapters

Core domain components shall remain independent of physical MIDI and audio devices.

## AP-003: Interface-Driven Design

Subsystem boundaries shall be defined using explicit Python interfaces or abstract base classes where appropriate.

Example:

```
class SynthesisEngine(ABC):
    @abstractmethod
    def synthesize(self, event, voice_profile):
        pass
```

## AP-004: Configuration Over Hard-Coding

Voice characteristics and configurable mappings should reside outside core algorithm code where practical.

## AP-005: Offline First

The initial implementation shall prioritize a reliable offline synthesis path.

Real-time processing shall reuse the same core processing pipeline wherever practical.

## AP-006: Immutable Event Flow

Musical events should be treated as immutable once validated and normalized.

This reduces accidental state coupling between processing stages.

# 7. References

This SAD is based on:

- The previously created **Step-by-Step Guide for Developing a Solfège Voice Synthesizer (SVS)**.
- The previously created **Product Requirements Document (PRD)**.
- The previously created **Software Requirements Specification (SRS)**.
- The attached reference materials previously used to establish concepts around digital choir behavior, configurable voice types, external MIDI control, and expressive controls.

The architecture therefore preserves the previously established emphasis on configurable singer or voice types, musical control, MIDI-oriented input, and expressive vocal parameters.

# 8. System Context

SVS receives musical information from multiple sources and produces synthesized audio.

```
                  ┌─────────────────┐
                   │ MIDI Controller │
                   └────────┬────────┘
                            │
                            ▼
                      ┌───────────┐
                      │ MIDI Input│
                      └─────┬─────┘
                            │
                            │
┌────────────────┐          ▼
│ Python Client  │    ┌──────────────┐
└───────┬────────┘    │     SVS      │
        │             │ Core Platform│
        ▼             └──────┬───────┘
   Python API                │
                             ▼
┌────────────────┐    ┌──────────────┐
│ JSON Composition│───▶│ Audio Output │
└────────────────┘    └──────┬───────┘
                             │
                    ┌────────┴────────┐
                    ▼                 ▼
              Audio Playback       WAV File
```

# 9. High-Level Architecture

SVS shall use a layered and modular architecture.

```
┌──────────────────────────────────────────────┐
│              Presentation Layer              │
│                                              │
│  Python API │ CLI │ Future GUI │ Future API  │
└───────────────────────┬──────────────────────┘
                        ▼
┌──────────────────────────────────────────────┐
│             Application Layer                │
│                                              │
│  Synthesis Service │ Render Service          │
│  Composition Service │ Performance Service   │
└───────────────────────┬──────────────────────┘
                        ▼
┌──────────────────────────────────────────────┐
│               Domain Layer                   │
│                                              │
│ Musical Events │ Pitch │ Solfège │ Phonetics │
│ Voice Profiles │ Expression │ Composition    │
└───────────────────────┬──────────────────────┘
                        ▼
┌──────────────────────────────────────────────┐
│             Synthesis Layer                  │
│                                              │
│ Source Generator │ Harmonics │ Formants      │
│ Envelope │ Vibrato │ Effects                 │
└───────────────────────┬──────────────────────┘
                        ▼
┌──────────────────────────────────────────────┐
│             Infrastructure Layer             │
│                                              │
│ MIDI │ Audio Device │ WAV │ File │ Logging   │
└──────────────────────────────────────────────┘
```

# 10. Architectural Style

SVS shall use a combination of:

- Layered architecture.
- Domain-oriented architecture.
- Pipeline processing.
- Adapter pattern.
- Strategy pattern.
- Dependency inversion.

## 10.1 Pipeline Architecture

The central synthesis path shall be a processing pipeline:

Input

```
 ↓
```

Normalize

```
 ↓
```

Validate

```
 ↓
```

Resolve Pitch

```
 ↓
```

Map Solfège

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

Express

```
 ↓
```

Mix

```
 ↓
```

Output

Each pipeline stage shall expose a defined input and output contract.

## 10.2 Strategy Pattern

The following components should be interchangeable strategies:

SolfègeMapper

SynthesisEngine

FormantProcessor

EffectProcessor

RangePolicy

AudioOutputAdapter

This allows future replacement without modifying application orchestration.

## 10.3 Adapter Pattern

External technologies shall be isolated behind adapters.

Examples:

MIDI Hardware

```
      ↓
```

MidiInputAdapter

```
      ↓
```

Normalized Musical Event

Audio Buffer

```
      ↓
```

AudioOutputAdapter

```
      ├── Playback Adapter
      └── WAV Adapter
```

# 11. Technology Architecture

The primary technology is:

Python

Recommended technology categories include:

| Concern | Technology Type |
|---|---|
| Core language | Python |
| Data models | Dataclasses / typed models |
| Numerical processing | Numerical array library |
| DSP | Python DSP implementation and/or DSP library |
| Audio buffers | Numerical arrays |
| MIDI | Python MIDI adapter/library |
| Audio playback | Cross-platform audio abstraction |
| File format | Standard WAV writer |
| Configuration | JSON and/or YAML |
| CLI | Python CLI framework |
| Testing | Python testing framework |
| Type checking | Python type analysis |
| Formatting | Python formatter |
| Linting | Python linter |

Specific third-party libraries should be selected during detailed technical design based on:

- Licensing.
- Platform support.
- Real-time behavior.
- Maintenance activity.
- Performance.
- API stability.

# 12. Logical Architecture

The logical architecture consists of the following primary packages:

svs

```
├── application
├── domain
├── solfege
├── phonetics
├── synthesis
├── dsp
├── voices
├── composition
├── midi
├── audio
├── infrastructure
├── api
├── cli
├── configuration
└── tests
```

Dependency direction:

api / cli

```
    ↓
```

application

```
    ↓
```

domain

```
    ↓
```

solfege / phonetics / voices

```
    ↓
```

synthesis / dsp

```
    ↓
```

audio / infrastructure

Infrastructure dependencies shall not leak into core musical domain models.

# 13. Core Component Architecture

The primary components are:

```
┌────────────────────────────────────────────┐
│              Input Gateway                 │
│ API │ CLI │ MIDI │ Composition             │
└────────────────────┬───────────────────────┘
                     ▼
┌────────────────────────────────────────────┐
│         Musical Event Normalizer           │
└────────────────────┬───────────────────────┘
                     ▼
┌────────────────────────────────────────────┐
│          Musical Domain Processor          │
│ Note Resolution │ Pitch │ Timing           │
└────────────────────┬───────────────────────┘
                     ▼
┌────────────────────────────────────────────┐
│             Solfège Mapper                 │
└────────────────────┬───────────────────────┘
                     ▼
┌────────────────────────────────────────────┐
│           Phonetic Resolver                │
└────────────────────┬───────────────────────┘
                     ▼
┌────────────────────────────────────────────┐
│           Vocal Synthesis Engine           │
└────────────────────┬───────────────────────┘
                     ▼
┌────────────────────────────────────────────┐
│          Expressive DSP Processor          │
└────────────────────┬───────────────────────┘
                     ▼
┌────────────────────────────────────────────┐
│           Polyphony / Choir Mixer          │
└────────────────────┬───────────────────────┘
                     ▼
┌────────────────────────────────────────────┐
│             Audio Output Layer             │
│ Playback │ WAV Export                      │
└────────────────────────────────────────────┘
```

# 14. Musical Processing Architecture

The musical processing subsystem shall convert external note representations into a normalized internal representation.

## 14.1 Responsibilities

The subsystem shall:

- Validate note values.
- Resolve note names.
- Resolve MIDI values.
- Calculate frequency.
- Resolve pitch class.
- Resolve octave.
- Validate duration.
- Normalize velocity.

## 14.2 Core Flow

C4

```
 │
 ▼
```

Note Parser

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

MIDI Resolver

```
 │
 ▼
```

MIDI = 60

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

## 14.3 Frequency Resolution

The domain layer shall use:

frequency = 440 × 2^((midi_note - 69) / 12)

The pitch calculation implementation shall remain independent from synthesis algorithms.

# 15. Solfège Mapping Architecture

The Solfège subsystem shall transform a normalized note into a syllable.

## 15.1 Interface

Conceptually:

```
class SolfegeMapper(ABC):

    @abstractmethod
    def map(self, note: MusicalNote) -> str:
        pass
```

## 15.2 Fixed Do Implementation

Initial implementation:

```
C → Do
D → Re
E → Mi
F → Fa
G → Sol
A → La
B → Ti
```

Architecture:

MusicalNote

```
     │
     ▼
```

Solfège Mapping Strategy

```
     │
     ├── FixedDoMapper
     │
     ├── ChromaticMapper
     │
     └── MovableDoMapper
             │
             ▼
       SolfègeResult
```

Only `FixedDoMapper` is required initially.

The remaining strategies are architectural extension points.

# 16. Phonetic Processing Architecture

The phonetic subsystem transforms a Solfège syllable into synthesis-oriented components.

Example:

Do

```
 │
 ▼
```

Phonetic Resolver

```
 │
 ├── Onset: d
 └── Vowel: o
```

Conceptual mappings:

| Syllable | Onset | Sustain | Ending |
|---|---|---|---|
| Do | d | o | none |
| Re | r | e | none |
| Mi | m | i | none |
| Fa | f | a | none |
| Sol | s | o | l |
| La | l | a | none |
| Ti | t | i | none |

## 16.1 Phonetic Event Model

A phonetic result shall support the fields defined in the Canonical Definitions document (PhoneticEvent), in particular:

onset

vowel

ending

onset_duration_seconds

duration_seconds (total; vowel duration is derived)

ending_duration_seconds

The phonetic model shall remain independent of the final synthesis algorithm.

# 17. Vocal Synthesis Architecture

The vocal synthesis engine is responsible for generating the primary audio waveform.

## 17.1 Synthesis Interface

Conceptually:

```
class VocalSynthesisEngine(ABC):

    @abstractmethod
    def synthesize(
        self,
        phonetic_event,
        pitch,
        duration,
        voice_profile
    ):
        pass
```

## 17.2 Internal Stages

Pitch

```
  │
  ▼
```

Fundamental Generator

```
  │
  ▼
```

Harmonic Generator

```
  │
  ▼
```

Vocal Source

```
  │
  ▼
```

Formant Processor

```
  │
  ▼
```

Vowel Timbre

## 17.3 Fundamental Generator

The generator shall use the requested note frequency as its fundamental frequency.

Conceptually:

x(t) = sin(2πft)

The architecture shall not require the final implementation to use a sine oscillator.

Alternative synthesis engines may later include:

- Additive synthesis.
- Wavetable synthesis.
- Source-filter synthesis.
- Sample-based synthesis.
- Neural synthesis.

## 17.4 Harmonic Generator

The harmonic generator shall produce partials:

f

2f

3f

4f

...

nf

The voice profile may define relative harmonic amplitudes.

Example:

Voice Profile

```
      │
      ▼
```

Harmonic Profile

```
      │
      ▼
```

Partial Amplitudes

```
      │
      ▼
```

Additive Source Signal

# 18. DSP and Expressive Processing Architecture

The DSP layer shall process synthesized voice signals.

Raw Vocal Signal

```
       │
       ▼
```

Envelope Processor

```
       │
       ▼
```

Vibrato Processor

```
       │
       ▼
```

Formant Processing

```
       │
       ▼
```

Breathiness Processor

```
       │
       ▼
```

Effects Processor

```
       │
       ▼
```

Processed Voice Signal

The exact order may be refined during detailed DSP implementation, but the components shall remain independently configurable.

## 18.1 ADSR Architecture

The envelope processor shall generate:

Attack

```
  ↓
```

Decay

```
  ↓
```

Sustain

```
  ↓
```

Release

Amplitude

```
    ▲
    │       ┌─────────────
    │      /              \
    │     /                \
    │____/                  \____
         A    D      S        R
──────────────────────────────────▶ Time
```

The envelope generator shall be parameterized by the selected voice profile.

## 18.2 Vibrato Architecture

Vibrato shall be modeled as controlled pitch variation.

Conceptually:

Base Frequency

```
       │
       ├──────────────┐
       ▼              │
Pitch Modulator ◀─────┘
       │
       ▼
```

Time-Varying Frequency

```
       │
       ▼
```

Synthesis Engine

Voice configuration shall provide:

vibrato_enabled

vibrato_rate

vibrato_depth

## 18.3 Breathiness Architecture

Breathiness shall be modeled as an optional noise contribution.

Noise Generator

```
      │
      ▼
```

Noise Filter

```
      │
      ▼
```

Blend

```
      ▲
      │
```

Vocal Signal

The architecture shall support enabling or disabling breathiness independently per voice.

## 18.4 Effects Architecture

Effects shall use an extensible processing chain.

Audio Signal

```
    │
    ▼
```

Effect Chain

```
    ├── Reverb
    ├── Future Delay
    ├── Future Chorus
    └── Future Equalization
    │
    ▼
```

Processed Signal

The MVP shall include configurable reverb architecture.

# 19. Voice Profile Architecture

Voice profiles shall represent configuration rather than separate hard-coded synthesis implementations.

VoiceProfile

```
     │
     ├── Soprano
     ├── Alto
     ├── Tenor
     └── Bass
```

Each profile shall provide:

Identity

Pitch Range

Formant Configuration

Harmonic Profile

ADSR Parameters

Vibrato Parameters

Breathiness

Brightness

Effects Configuration

## 19.1 Configuration Model

Voice Profile

```
      │
      ├── Range
      ├── Timbre
      ├── Expression
      └── Effects
```

## 19.2 Voice Factory

A voice profile registry or factory should be responsible for loading profiles.

VoiceRegistry

```
      │
      ├── get("soprano")
      ├── get("alto")
      ├── get("tenor")
      └── get("bass")
```

Future profiles can be registered without modifying core synthesis orchestration.

The architecture preserves the previously established concept of multiple configurable vocal categories and voice ranges.

# 20. Composition Architecture

The composition subsystem shall manage structured musical content.

## 20.1 Composition Model

Composition

```
    │
    ├── Metadata
    ├── Tempo
    ├── Mapping Mode
    └── Tracks
          │
          ├── Voice Track
          │     └── Events
          │
          ├── Voice Track
          │     └── Events
          │
          └── Voice Track
                └── Events
```

## 20.2 Composition Processing

JSON

```
 │
 ▼
```

Composition Parser

```
 │
 ▼
```

Schema Validation

```
 │
 ▼
```

Domain Composition

```
 │
 ▼
```

Event Scheduler

```
 │
 ▼
```

Synthesis Requests

The parser shall not contain synthesis logic.

# 21. MIDI Architecture

The MIDI subsystem shall be implemented as an infrastructure adapter.

Physical MIDI Device

```
        │
        ▼
```

MIDI Library

```
        │
        ▼
```

MidiInputAdapter

```
        │
        ▼
```

Normalized MIDI Event

```
        │
        ▼
```

Performance Service

```
        │
        ▼
```

SVS Domain Pipeline

## 21.1 Supported Event Model

The initial event architecture shall support:

NOTE_ON

NOTE_OFF

VELOCITY

Future support may include:

PITCH_BEND

MODULATION

EXPRESSION

SUSTAIN

## 21.2 Device Isolation

No core synthesis class shall directly communicate with MIDI hardware.

This ensures:

- Testability.
- Portability.
- Device replacement.
- Future BLE MIDI support.

The architecture is also consistent with the reference material's emphasis on external MIDI control and potential BLE MIDI extensibility.

# 22. Polyphony and Choir Architecture

SVS shall use logical voice instances to support simultaneous notes.

```
                   ┌──────────────┐
Note Event ────────▶│ Voice Manager│
                    └──────┬───────┘
                           │
          ┌────────────────┼────────────────┐
          ▼                ▼                ▼
     Voice Instance   Voice Instance   Voice Instance
          │                │                │
          ▼                ▼                ▼
       Audio A          Audio B          Audio C
          └────────────────┼────────────────┘
                           ▼
                       Voice Mixer
                           │
                           ▼
                      Mixed Output
```

## 22.1 Voice Manager Responsibilities

The voice manager shall:

- Create synthesis instances.
- Track active notes.
- Handle note release.
- Support simultaneous voices.
- Enforce polyphony limits if configured.

## 22.2 Choir Mixer

The choir mixer shall support:

- Gain.
- Stereo pan.
- Independent voice parameters.
- Audio summation.
- Clipping mitigation.

Future humanization may add:

- Small timing offsets.
- Small pitch variation.
- Timbre variation.
- Vibrato variation.

## 22.3 Offline Renderer Composition (approved 2026-12-10)

`composition/renderer.py` composes the per-event chain (mapper, range policy, phonetics, engine, formants, envelope, breathiness), a per-track reverb stage and the `AudioMixer` master stage. It depends on a voice source with `get(voice_id)`, so it is independent of the registry implementation. See TDD 27.3.

## 22.4 Composition Parser and Scheduler (approved 2026-12-11)

`composition/parser.py` turns JSON text, decoded data or a file into the `Composition` model with strict validation, and `composition/scheduler.py` converts beats to seconds and orders events. Both are stateless and independent of the renderer and voice registry; a caller composes parser, scheduler and renderer. See TDD 27.4.

# 23. Audio Architecture

The audio subsystem shall operate on internal audio buffers.

Synthesis

```
    │
    ▼
```

Mono Voice Buffer

```
    │
    ▼
```

Voice Processing

```
    │
    ▼
```

Mixer

```
    │
    ▼
```

Master Audio Buffer

```
    │
    ├───────────────┐
    ▼               ▼
```

Playback Adapter  WAV Writer

## 23.1 Audio Buffer Model

The internal audio format should include:

Sample Data

Sample Rate

Channels

Duration

## 23.2 Sample Rate

The default configuration shall support:

44,100 Hz

The sample rate shall remain configurable.

## 23.3 Output Adapters

Conceptually:

```
class AudioOutputAdapter(ABC):

    @abstractmethod
    def output(self, buffer):
        pass
```

Initial implementations:

PlaybackOutputAdapter

WavOutputAdapter

# 24. Data Architecture

The initial system is primarily configuration and file-oriented.

Persistent database storage is not required for the core MVP.

Data categories include:

Runtime Data

```
    ├── Musical Events
    ├── Singing Events
    └── Audio Buffers
```

Configuration Data

```
    ├── Voice Profiles
    ├── Solfège Mappings
    └── System Settings
```

Composition Data

```
    └── JSON Files
```

Generated Data

```
    └── WAV Files
```

## 24.1 Domain Models

Core models include:

MusicalNote

MusicalEvent

SingingEvent

PhoneticEvent

VoiceProfile

Composition

Track

AudioBuffer

# 25. API Architecture

The Python API shall act as a presentation boundary over application services.

Python Application

```
       │
       ▼
```

Public SVS API

```
       │
       ▼
```

Application Services

```
       │
       ▼
```

Domain / Synthesis Pipeline

The public API should avoid exposing unnecessary internal DSP implementation details.

Conceptual operations:

synthesize_note()

render_sequence()

render_composition()

load_voice()

list_voices()

map_solfege()

export_wav()

The implemented facade is `svs.SolfegeVoiceSynthesizer` (TDD 34.1); the conceptual `load_voice` is `get_voice` and `render_sequence` is `render_composition`.

# 26. CLI Architecture

The implemented CLI (`python -m svs`; see TDD 35.2) is a command handler over `svs.SolfegeVoiceSynthesizer`.

The CLI shall be a thin interface layer.

User

```
 │
 ▼
```

CLI Parser

```
 │
 ▼
```

Command Handler

```
 │
 ▼
```

Application Service

```
 │
 ▼
```

SVS Core

The CLI shall not duplicate domain logic.

Initial command categories:

svs sing

svs render

svs voices

svs validate

# 27. Configuration Architecture

Configuration shall be divided into separate logical categories.

Configuration

```
      │
      ├── System Configuration
      │
      ├── Voice Profiles
      │
      ├── Solfège Mapping
      │
      ├── Audio Configuration
      │
      └── Effects Configuration
```

Suggested loading order:

Default Configuration

```
       │
       ▼
```

Environment Configuration

```
       │
       ▼
```

Application Configuration

```
       │
       ▼
```

Voice Configuration

```
       │
       ▼
```

Runtime Overrides

# 28. Error Handling Architecture

The system shall use a structured error hierarchy.

Conceptually:

SVSError

```
│
├── ValidationError
│   ├── InvalidNoteError
│   ├── InvalidDurationError
│   └── InvalidCompositionError
│
├── SolfegeMappingError
│
├── PhoneticResolutionError
├── VoiceRangeError
│
├── SynthesisError
│
├── AudioError
│
├── MidiError
├── VoiceNotFoundError
└── ConfigurationError
```

Error translation:

Infrastructure Error

```
       │
       ▼
```

Domain/Application Error

```
       │
       ▼
```

API / CLI Response

The architecture shall prevent low-level implementation details from unnecessarily leaking through public interfaces.

# 29. Logging and Observability Architecture

Logging shall be centralized.

Subsystem

```
   │
   ▼
```

Application Logger

```
   │
   ├── Console
   ├── File
   └── Future Monitoring Adapter
```

Logging levels:

DEBUG

INFO

WARNING

ERROR

CRITICAL

The default production configuration should avoid excessive logging within high-frequency sample-processing loops.

# 30. Security Architecture

SVS is primarily a local audio-processing application.

The initial architecture shall emphasize:

## 30.1 Input Validation

Validate:

- MIDI values.
- Note names.
- Frequencies.
- Durations.
- JSON composition structures.
- Configuration values.

## 30.2 Safe Parsing

Composition formats shall be treated as data and shall not execute embedded code.

## 30.3 Least Privilege

The application shall require access only to resources necessary for:

- Input files.
- Output files.
- Audio devices.
- MIDI devices.

## 30.4 Future Network Boundary

If SVS later exposes a REST or network API, security shall be expanded to include:

Authentication

Authorization

TLS

Rate Limiting

Input Size Limits

Audit Logging

# 31. Performance Architecture

Performance-sensitive processing shall be concentrated in synthesis and DSP components.

## 31.1 Processing Model

Control Plane

```
    │
    ├── Event Processing
    ├── Configuration
    └── Scheduling
```

Audio Plane

```
    │
    ├── Sample Generation
    ├── DSP
    └── Mixing
```

The control plane should avoid performing expensive work inside high-frequency audio loops.

## 31.2 Optimization Strategy

Optimization should proceed in stages:

- Establish correctness.
- Profile actual workloads.
- Identify bottlenecks.
- Optimize numerical operations.
- Reduce unnecessary allocations.
- Evaluate native acceleration only when justified.

Potential future acceleration options include:

- Vectorized numerical processing.
- JIT compilation.
- Native extensions.
- GPU-assisted processing where appropriate.

The architecture shall not prematurely require a particular optimization technology.

# 32. Deployment Architecture

## 32.1 Local Desktop Deployment

Initial deployment:

```
┌─────────────────────────────┐
│        User Computer        │
│                             │
│  ┌───────────────────────┐  │
│  │ Python Runtime        │  │
│  │                       │  │
│  │ SVS Application       │  │
│  │                       │  │
│  │ Core + DSP + CLI/API  │  │
│  └───────────┬───────────┘  │
│              │              │
│      ┌───────┴────────┐     │
│      ▼                ▼     │
│ MIDI Device      Audio Device│
└─────────────────────────────┘
```

## 32.2 Offline Rendering Deployment

Input Composition

```
       │
       ▼
```

Python SVS Runtime

```
       │
       ▼
```

Offline Renderer

```
       │
       ▼
```

WAV File

This deployment mode does not require an active audio playback device.

## 32.3 Future Service Deployment

Future architecture may expose:

Client

```
  │
  ▼
```

REST / WebSocket API

```
  │
  ▼
```

SVS Application Service

```
  │
  ▼
```

Render Worker

```
  │
  ▼
```

Object/File Storage

This is outside the MVP.

## 32.4 Future Single-Board Computer and Embedded Deployment

Class A targets (Linux SBCs such as the Raspberry Pi Zero 2 W, Radxa Zero 3W and MangoPi MQ-Pro) would run the same local, single-process architecture as section 32.1, headless:

```
MIDI (USB / serial) or CLI
        │
        ▼
SVS Application (Python, NumPy)  ◄── Deployment Resource Profile
        │
        ▼
Audio Adapter ──► USB / I2S / on-board audio, or WAV file
```

The existing audio and MIDI adapter layers keep platform differences out of the core. A deployment resource profile (limits on sample rate, frame count, polyphony and harmonics) would be loaded through the configuration layer. The core pipeline is unchanged.

Class B targets (a microcontroller such as the Arduino Nano ESP32) cannot host this architecture. They would need a separate firmware implementation of a reduced DSP core (harmonics, formants, ADSR, vibrato) that shares only the Canonical Definitions and reference test vectors with the Python implementation. This is outside the MVP, and Class B needs a feasibility study before design.

# 33. Development Architecture

The project shall use standard Python development practices.

Recommended development pipeline:

Source Code

```
    │
    ▼
```

Static Analysis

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

Build / Package

Recommended quality controls include:

- Formatting.
- Linting.
- Type checking.
- Unit testing.
- Integration testing.
- End-to-end rendering tests.

# 34. Testing Architecture

Testing shall be layered.

## 34.1 Unit Testing

Test independently:

Note Parser

Frequency Resolver

Solfège Mapper

Phonetic Resolver

Voice Registry

Range Validator

Envelope Generator

Vibrato Generator

Composition Validator

## 34.2 Integration Testing

Test complete paths:

C4

```
 ↓
```

MusicalNote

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

Synthesis

```
 ↓
```

Audio Buffer

## 34.3 Audio Regression Testing

Where practical, generated audio shall be tested using measurable characteristics such as:

- Buffer length.
- Sample rate.
- Absence of invalid samples.
- Peak amplitude.
- Fundamental frequency.
- Envelope duration.

Audio regression tests should not rely exclusively on subjective human listening.

## 34.4 End-to-End Testing

JSON Composition

```
       ↓
```

Validation

```
       ↓
```

Scheduling

```
       ↓
```

Voice Synthesis

```
       ↓
```

Mixing

```
       ↓
```

WAV Export

```
       ↓
```

Verify File

# 35. Module Structure

The recommended module structure is:

```
svs/
│
├── __init__.py
│
├── api/
│   ├── __init__.py
│   └── client.py
│
├── application/
│   ├── services.py
│   ├── render_service.py
│   └── performance_service.py
│
├── domain/
│   ├── models.py
│   ├── events.py
│   ├── pitch.py
│   └── validation.py
│
├── solfege/
│   ├── base.py
│   ├── fixed_do.py
│   ├── chromatic.py
│   └── movable_do.py
│
├── phonetics/
│   ├── models.py
│   └── resolver.py
│
├── synthesis/
│   ├── base.py
│   ├── oscillator.py
│   ├── harmonics.py
│   └── additive.py
│
├── dsp/
│   ├── envelope.py
│   ├── formants.py
│   ├── vibrato.py
│   ├── breathiness.py
│   └── effects.py
│
├── voices/
│   ├── models.py
│   ├── registry.py
│   ├── soprano.py
│   ├── alto.py
│   ├── tenor.py
│   └── bass.py
│
├── composition/
│   ├── models.py
│   ├── parser.py
│   ├── validator.py
│   └── scheduler.py
│
├── midi/
│   ├── adapter.py
│   └── events.py
│
├── audio/
│   ├── buffer.py
│   ├── mixer.py
│   ├── playback.py
│   └── wav.py
│
├── configuration/
│   ├── loader.py
│   └── defaults.py
│
├── infrastructure/
│   ├── logging.py
│   └── errors.py
│
├── cli/
│   ├── main.py
│   ├── sing.py
│   └── render.py
│
└── tests/
    ├── unit/
    ├── integration/
    ├── regression/
    └── e2e/
```

# 36. Key Data Flows

## 36.1 Single Note Synthesis

API / CLI

```
    │
    ▼
```

Note Input

```
    │
    ▼
```

Validation

```
    │
    ▼
```

Normalization

```
    │
    ▼
```

MusicalNote

```
    │
    ▼
```

Pitch Resolver

```
    │
    ▼
```

Solfège Mapper

```
    │
    ▼
```

Phonetic Resolver

```
    │
    ▼
```

Voice Profile

```
    │
    ▼
```

Vocal Synthesis Engine

```
    │
    ▼
```

DSP Pipeline

```
    │
    ▼
```

Audio Buffer

```
    │
    ▼
```

Playback / WAV

## 36.2 Composition Rendering

JSON File

```
    │
    ▼
```

Parser

```
    │
    ▼
```

Schema Validator

```
    │
    ▼
```

Composition

```
    │
    ▼
```

Event Scheduler

```
    │
    ▼
```

Synthesis Requests

```
    │
    ├───────────────┐
    ▼               ▼
```

Voice A          Voice B

```
    │               │
    ▼               ▼
```

Audio A          Audio B

```
    │               │
    └───────┬───────┘
            ▼
          Mixer
            │
            ▼
       Master Buffer
            │
            ▼
         WAV File
```

## 36.3 MIDI Performance

MIDI Controller

```
      │
      ▼
```

MIDI Adapter

```
      │
      ▼
```

Normalized Event

```
      │
      ├── NOTE_ON
      └── NOTE_OFF
             │
             ▼
        Voice Manager
             │
             ▼
      Real-Time Pipeline
             │
             ▼
       Audio Playback
```

# 37. Architectural Interfaces

| Interface | Input | Output |
|---|---|---|
| Input Gateway | Raw request | Musical event |
| Note Resolver | Note representation | MusicalNote |
| Pitch Resolver | MusicalNote | Frequency |
| Solfège Mapper | MusicalNote | SolfègeResult |
| Phonetic Resolver | SolfègeResult | PhoneticEvent |
| Voice Registry | Voice ID | VoiceProfile |
| Synthesis Engine | Phonetics + pitch | Audio buffer |
| DSP Processor | Audio buffer | Processed buffer |
| Mixer | Voice buffers | Master buffer |
| WAV Adapter | Master buffer | WAV file |
| MIDI Adapter | Device event | Normalized event |

# 38. Architectural Decisions

## ADR-001: Python as the Primary Implementation Language

**Decision:** Use Python as the primary implementation language.

**Rationale:**

- Product requirement.
- Strong support for numerical processing.
- Suitable for rapid DSP prototyping.
- Supports CLI, API, testing, and MIDI integration.

## ADR-002: Pipeline-Based Core Processing

**Decision:** Implement the primary synthesis workflow as a modular pipeline.

**Rationale:**

- Matches the note-to-Solfège-to-audio model.
- Improves testability.
- Allows replacement of individual stages.

## ADR-003: Dedicated Solfège Mapping Layer

**Decision:** Keep Solfège mapping separate from pitch and synthesis.

**Rationale:**

- Allows Fixed Do, Movable Do, and chromatic systems.
- Avoids coupling musical notation to synthesis implementation.

## ADR-004: Voice Profiles as Configuration

**Decision:** Represent Soprano, Alto, Tenor, and Bass as configurable profiles.

**Rationale:**

- Reduces code duplication.
- Supports future voice additions.
- Allows profile-specific timbre and expression.

## ADR-005: Adapter-Based Hardware Integration

**Decision:** Use adapters for MIDI and audio devices.

**Rationale:**

- Maintains domain independence.
- Improves portability.
- Simplifies testing.

## ADR-006: Offline Rendering First

**Decision:** Prioritize offline WAV rendering before full real-time optimization.

**Rationale:**

- Simplifies initial implementation.
- Enables deterministic testing.
- Allows synthesis quality to be established before latency optimization.

## ADR-007: Pluggable Synthesis Engines

**Decision:** Define an abstraction for synthesis engines.

**Rationale:**

The system can evolve from:

DSP Synthesis

```
      ↓
```

Advanced DSP

```
      ↓
```

Sample Hybrid

```
      ↓
```

Neural Synthesis

without requiring redesign of the entire application.

# 39. Scalability and Future Evolution

The MVP architecture is primarily local and single-process.

Future scaling options include:

## 39.1 Higher Polyphony

Increase concurrent synthesis capacity through:

- Efficient buffer management.
- Vectorized DSP.
- Worker processing where suitable.

## 39.2 Neural Backends

Phonetic Event

```
      │
      ▼
```

Synthesis Engine Interface

```
      │
      ├── DSP Engine
      └── Neural Engine
```

## 39.3 Distributed Rendering

Render Request

```
      │
      ▼
```

Render Queue

```
      │
      ├── Worker 1
      ├── Worker 2
      └── Worker N
              │
              ▼
          Audio Storage
```

## 39.4 GUI

A GUI shall consume the application/API layer rather than directly access synthesis internals.

## 39.5 Embedded and SBC Targets

Resource-constrained deployment is a further evolution path. It relies on the same abstractions as the other items above: the synthesis engine interface, the audio adapter, the MIDI adapter and the configuration layer. See section 32.4.

# 40. Requirements Traceability

| Requirement Area | Architectural Component |
|---|---|
| Musical notes | domain |
| Pitch resolution | domain.pitch |
| Solfège mapping | solfege |
| Phonetics | phonetics |
| Vocal synthesis | synthesis |
| Formants | dsp.formants |
| ADSR | dsp.envelope |
| Vibrato | dsp.vibrato |
| Breathiness | dsp.breathiness |
| Reverb | dsp.effects |
| Voice profiles | voices |
| Composition | composition |
| MIDI | midi |
| Polyphony | Voice Manager |
| Choir mixing | audio.mixer |
| WAV | audio.wav |
| Playback | audio.playback |
| Python API | api |
| CLI | cli |
| Configuration | configuration |
| Logging | infrastructure.logging |
| Errors | infrastructure.errors |
| Tests | tests |

# 41. Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Unnatural vocal timbre | High | Incremental synthesis refinement |
| Real-time latency (Future; 50 ms target per SRS-PERF-003 is non-binding for the MVP) | High | Offline-first design and profiling |
| Excessive CPU usage | High | Profile before optimization |
| Platform-specific audio behavior | Medium | Audio adapter abstraction |
| MIDI device differences | Medium | MIDI adapter layer |
| DSP complexity | High | Independent DSP modules |
| Difficult audio regression testing | Medium | Signal-based measurable tests |
| Voice range inconsistencies | Medium | Centralized range policies |
| Clipping during choir mixing | High | Gain management and clipping detection |
| Resource limits of SBC and microcontroller targets (Future) | Medium | Deployment resource profiles; Class A first; Class B feasibility study |
| Random humanization affects tests | Medium | Deterministic test mode |

# 42. Implementation Roadmap

## Phase 1: Domain Foundation

Implement:

- Core data models.
- Note parsing.
- MIDI conversion.
- Frequency calculation.
- Fixed Do mapping.
- Validation.

## Phase 2: Basic Synthesis

Implement:

- Fundamental generation.
- Harmonic generation.
- Basic vowel synthesis.
- ADSR.
- WAV export.

Expected result:

```
C4 → Do → Audio
```

## Phase 3: Phonetics and Voice Profiles

Implement:

- Phonetic events.
- Onsets.
- Vowel sustain.
- Soprano.
- Alto.
- Tenor.
- Bass.
- Range validation.

## Phase 4: Expressive DSP

Implement:

- Formants.
- Vibrato.
- Breathiness.
- Reverb.
- Dynamics.

## Phase 5: Composition Rendering

Implement:

- JSON parser.
- Composition validator.
- Scheduler.
- Multi-voice rendering.
- WAV rendering.

## Phase 6: Polyphony and Choir

Implement:

- Voice manager.
- Simultaneous notes.
- Stereo panning.
- Mixing.
- Clipping protection.

## Phase 7: MIDI and Real-Time Operation

Implement:

- MIDI adapters.
- Note On.
- Note Off.
- Velocity.
- Audio streaming.
- Latency measurement.

## Phase 8: Advanced Evolution

Potential additions:

- Chromatic Solfège.
- Movable Do.
- Advanced controllers.
- BLE MIDI.
- GUI.
- REST API.
- Neural vocal synthesis.

# Appendix A: Suggested Project Structure

```
solfege-voice-synthesizer/
│
├── pyproject.toml
├── README.md
├── LICENSE
├── docs/
│   ├── PRD.md
│   ├── SRS.md
│   └── SAD.md
│
├── src/
│   └── svs/
│       ├── api/
│       ├── application/
│       ├── domain/
│       ├── solfege/
│       ├── phonetics/
│       ├── synthesis/
│       ├── dsp/
│       ├── voices/
│       ├── composition/
│       ├── midi/
│       ├── audio/
│       ├── configuration/
│       ├── infrastructure/
│       └── cli/
│
├── config/
│   ├── voices/
│   ├── mappings/
│   └── defaults/
│
├── examples/
│   ├── compositions/
│   └── api/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── regression/
│   └── e2e/
│
└── output/
```

# Appendix B: Core Data Models

## MusicalNote

```
@dataclass(frozen=True)
class MusicalNote:
    midi_number: int
    note_name: str
    octave: int
    frequency: float
    pitch_class: str
```

## SolfègeResult

```
@dataclass(frozen=True)
class SolfegeResult:
    syllable: str
    mapping_mode: str
    source_pitch_class: str
```

## PhoneticEvent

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

## VoiceProfile

```
@dataclass(frozen=True)
class VoiceProfile:
    voice_id: str
    display_name: str
    minimum_frequency: float
    maximum_frequency: float
    vibrato_rate_hz: float
    vibrato_depth: float
    breathiness: float
    brightness: float
    attack_seconds: float
    decay_ms: float
    sustain_level: float
    release_seconds: float
    reverb_amount: float
```

## AudioBuffer

```
@dataclass
class AudioBuffer:
    samples: object
    sample_rate: int
    channels: int
```

# Appendix C: Example Processing Sequences

## C.1 Single Note

Input

C4, 1.5 seconds, Alto

```
        │
        ▼
```

Validate

```
        │
        ▼
```

MusicalNote

C4 / MIDI 60 / 261.625565 Hz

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

Phonetic Resolver

```
        │
        ▼
```

d + o

```
        │
        ▼
```

Load Alto VoiceProfile

```
        │
        ▼
```

Vocal Synthesis

```
        │
        ▼
```

Harmonics + Formants

```
        │
        ▼
```

ADSR + Vibrato

```
        │
        ▼
```

Audio Buffer

```
        │
        ▼
```

WAV / Playback

## C.2 Choir

```
               Composition
                     │
       ┌─────────────┼─────────────┐
       ▼             ▼             ▼
    Soprano         Alto          Tenor
       │             │             │
       ▼             ▼             ▼
  Synthesis A   Synthesis B   Synthesis C
       │             │             │
       └─────────────┼─────────────┘
                     ▼
                   Mixer
                     │
                     ▼
               Master Buffer
                     │
                     ▼
                 WAV Output
```

# Conclusion

This Software Architecture Document defines a modular, layered, and extensible architecture for the **Solfège Voice Synthesizer (SVS)**.

The core architectural principle is the explicit transformation:

Musical Event

```
      ↓
```

Pitch

```
      ↓
```

Solfège Mapping

```
      ↓
```

Phonetic Structure

```
      ↓
```

Vocal Synthesis

```
      ↓
```

Expressive DSP

```
      ↓
```

Voice / Choir Mixing

```
      ↓
```

Audio Output

The architecture supports the initial Python-based implementation requirements while providing clearly separated extension points for future development, including chromatic and Movable Do systems, advanced MIDI capabilities, larger choir configurations, GUI and network interfaces, distributed rendering, and interchangeable advanced or neural vocal synthesis engines.

End of Document
