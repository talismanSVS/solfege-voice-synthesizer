# Product Requirements Document (PRD) for Solfège Voice synthesizer

**Document Version:** 1.0
**Status:** Draft
**Primary Implementation Language:** Python
**Product Type:** Digital Musical Voice Synthesis Platform
**Primary Output:** Sung Solfège syllables
**Working Product Name:** Solfège Voice Synthesizer (SVS)

**Revision History:** v1.0 – initial draft (date not recorded). v1.1 – 2026-12-05 – consistency revision (traceability, canonical definitions, real-time scope, missing values, editorial cleanup). Author: TBD.

Version: 1.1 | Status: Draft

# Table of Contents

- Product Overview
- Product Vision
- Problem Statement
- Product Goals
- Non-Goals
- Background and Reference Context
- Target Users
- User Personas
- Product Scope
- Core Product Concepts
- Functional Requirements
- User Stories
- Product Features
- Solfège Mapping Requirements
- Musical Input Requirements
- Vocal Synthesis Requirements
- Voice Profile Requirements
- MIDI Requirements
- Solo and Choir Requirements
- Audio Processing Requirements
- Composition Requirements
- User Interface and API Requirements
- System Architecture Overview
- Data Requirements
- Non-Functional Requirements
- Performance Requirements
- Quality Requirements
- Security and Privacy Requirements
- Compatibility Requirements
- MVP Definition
- Product Roadmap
- Release Plan
- Success Metrics
- Acceptance Criteria
- Risks and Mitigations
- Dependencies
- Future Enhancements
- Requirements Summary
- Glossary

# 1. Product Overview

The Solfège Voice Synthesizer (SVS), is a software platform written primarily in Python that converts musical notes and note sequences into synthesized vocal sounds that sing Solfège syllables rather than conventional lyrical words.

The primary Solfège syllables supported by the system are:

Do

Re

Mi

Fa

Sol

La

Ti

The system is fundamentally **note-driven** rather than text-driven.

A conventional text-to-speech system operates as follows:

Text

```
  ↓
```

Phonetic Analysis

```
  ↓
```

Speech Synthesis

```
  ↓
```

Audio

SVS operates as follows:

Musical Note

```
  ↓
```

Pitch Interpretation

```
  ↓
```

Solfège Mapping

```
  ↓
```

Phonetic Decomposition

```
  ↓
```

Vocal Synthesis

```
  ↓
```

Audio

For example:

```
C4 → 261.63 Hz → Do → Synthesized Sung "Do"
D4 → 293.66 Hz → Re → Synthesized Sung "Re"
E4 → 329.63 Hz → Mi → Synthesized Sung "Mi"
```

The system shall support pre-programmed musical compositions (MVP) and real-time musical performance (Future, post-MVP).

Primary input mechanisms shall include:

- MIDI note events.
- Structured composition files.
- Python API calls.
- Command-line input.
- Optional REST API requests.

Primary output mechanisms shall include:

- Real-time audio playback (Future, post-MVP).
- WAV audio generation.
- Multi-voice audio rendering.
- Solo and choir synthesis.

# 2. Product Vision

The vision of SVS is to provide a flexible, programmable, and extensible software platform capable of transforming musical events into expressive synthesized Solfège vocals.

The long-term product vision is:

**To create a digital vocal instrument that allows musicians, developers, composers, and software systems to perform music through configurable synthesized voices that sing musical Solfège syllables in real time or from pre-composed musical sequences.**

The product shall enable a user to conceptually perform:

Musical Keyboard

```
      ↓
     MIDI
      ↓
     SVS
      ↓
```

Synthesized Alto / Tenor / Soprano / Bass

```
      ↓
```

Do Re Mi Fa Sol La Ti

The product shall be designed as an extensible synthesis platform rather than as a single fixed digital instrument.

# 3. Problem Statement

Existing musical software generally provides one or more of the following capabilities:

- Instrument synthesis.
- Sample playback.
- Speech synthesis.
- Text-to-speech.
- Singing synthesis.
- MIDI-controlled instruments.

However, the target product requires a specialized combination of capabilities:

- Interpret musical note events.
- Determine the intended musical pitch.
- Map the pitch to a Solfège syllable.
- Sustain that syllable musically.
- Generate a vocal-like sound rather than a conventional instrument sound.
- Allow the same musical event to be performed by different voice profiles.
- Support expressive musical controls.
- Support multiple simultaneous synthesized singers.

The product must therefore bridge the following domains:

Music Theory

```
     +
```

MIDI

```
     +
```

Digital Signal Processing

```
     +
```

Phonetics

```
     +
```

Vocal Modeling

```
     +
```

Python Software Architecture

# 4. Product Goals

## 4.1 Primary Goals

The product shall:

- Convert musical notes into synthesized Solfège vocals.
- Be implemented primarily in Python.
- Support offline operation (MVP) and real-time operation (Future, post-MVP).
- Support the seven primary Solfège syllables.
- Support configurable pitch-to-Solfège mapping.
- Support multiple voice profiles.
- Support MIDI input.
- Support solo performance.
- Support multiple simultaneous voices.
- Support choir-style synthesis.
- Generate exportable audio files.
- Provide an extensible API architecture.
- Support expressive controls including vibrato and reverb.
- Separate musical control logic from vocal synthesis logic.
- Establish an architecture capable of supporting future advanced synthesis technologies.

## 4.2 Secondary Goals

The product should:

- Support chromatic Solfège.
- Support Fixed Do.
- Support Movable Do.
- Support configurable voice ranges.
- Support pitch bend.
- Support MIDI velocity.
- Support harmonic generation.
- Support consonant articulation.
- Support vowel modeling.
- Support ADSR envelopes.
- Support configurable vocal timbre.

# 5. Non-Goals

The initial product release shall not require:

- General-purpose text-to-speech.
- Full natural-language singing.
- Lyric interpretation.
- Automatic song transcription.
- Automatic chord recognition.
- Full speech recognition.
- Perfect reproduction of any particular commercial vocal product or performer.
- Reproduction of proprietary voice recordings.
- Reproduction of proprietary hardware or firmware.
- Physical doll or robotic hardware.
- Hardware manufacturing.
- Custom neural voice training in the MVP.

These capabilities may be evaluated as future enhancements.

# 6. Background and Reference Context

The product concept is informed by the previously developed note-driven vocal synthesis guide and the supplied reference materials.

The reference material describes a digital choir concept in which individual members have different vocal tonalities and can perform individually or as part of a larger ensemble. It also describes musical control through external MIDI devices and expressive controls associated with vocal sound, including vibrato, consonant, vowel, and reverb parameters.The reference material also identifies multiple voice categories, including:

- Soprano.
- Mezzo-soprano.
- Alto.
- Tenor.
- Baritone.
- Bass.
- Contralto.

These categories inform the requirement for configurable voice profiles rather than a single uniform synthesized voice.
The SVS product shall use these concepts as architectural inspiration while implementing its own software-based synthesis pipeline.

# 7. Target Users

## 7.1 Primary Users

### Musicians

Users who want to perform Solfège-based synthesized vocals from a MIDI keyboard or controller.

### Composers

Users who want to create musical sequences and render them as synthesized Solfège performances.

### Music Technology Developers

Developers who want to integrate a note-driven vocal synthesis engine into another application.

### Digital Artists

Users who want to create experimental vocal and choir-based digital audio.

### Researchers and Educators

Users exploring:

- Music theory.
- Solfège.
- MIDI.
- Digital signal processing.
- Vocal synthesis.
- Human-computer musical interaction.

# 8. User Personas

## Persona 1: MIDI Performer

**Name:** Alex

Alex connects a MIDI keyboard to a computer and wants each played note to produce a corresponding Solfège syllable.

Example:

```
Press C4 → Hear "Do"
Press D4 → Hear "Re"
Press E4 → Hear "Mi"
```

### Primary Needs

- Low latency.
- Reliable MIDI input.
- Immediate audio feedback.
- Voice selection.
- Expressive control.

## Persona 2: Composer

**Name:** Jordan

Jordan creates a structured composition containing note and duration information and wants to render the composition into a WAV file.

### Primary Needs

- Composition files.
- Multiple voices.
- Repeatable rendering.
- Audio export.
- Choir support.

## Persona 3: Software Developer

**Name:** Morgan

Morgan wants to integrate SVS into another Python application.

### Primary Needs

- Python API.
- Clear data models.
- Documented interfaces.
- Configurable synthesis parameters.
- Testable modules.

# 9. Product Scope

## 9.1 In Scope

The initial product scope includes:

Note Processing

Solfège Mapping

Pitch Conversion

Phoneme Decomposition

Vocal Synthesis

Voice Profiles

Vowel Modeling

Consonant Articulation

Harmonic Generation

ADSR Envelopes

Vibrato

Reverb

MIDI Input

Composition Input

WAV Export

Real-Time Playback (Future, post-MVP; not part of Release 1.0)

Solo Mode

Choir Mode

Python API

CLI

Optional REST API

## 9.2 Out of Scope for MVP

Natural-Language Lyrics

Speech Synthesis

Automatic Music Transcription

Voice Cloning

Commercial Singer Emulation

Custom Neural Model Training

Physical Hardware Production

Embedded Device Firmware

(A possible future SBC and embedded deployment is described in section 37.6; it is not in the MVP.)

Mobile Application Development

Graphical DAW

# 10. Core Product Concepts

## 10.1 Musical Event

A musical event represents one requested vocal performance.

Example:

Note: C4

Duration: 500 ms

Velocity: 100

Voice: Alto

The event becomes:

C4

```
 ↓
```

261.63 Hz

```
 ↓
```

Do

```
 ↓
```

Alto Vocal Profile

```
 ↓
```

Synthesized Audio

## 10.2 Solfège Event

An internal representation shall include:

Syllable

Pitch

Frequency

Duration

Velocity

Voice

Example:

SingingEvent(

```
    midi_note=60,
    frequency=261.63,
    solfege="Do",
    duration_ms=500,
    velocity=100,
    voice_id="alto"
```

)

## 10.3 Voice Profile

A voice profile defines how a synthesized singer behaves.

Minimum attributes:

Voice Name

Minimum Frequency

Maximum Frequency

Formant Configuration

Vibrato Rate

Vibrato Depth

Breathiness

Brightness

Attack

Release

Reverb Amount

# 11. Functional Requirements

## FR-001: Musical Note Input

The system shall accept musical notes from supported input sources.

Supported MVP sources shall include:

- MIDI note numbers.
- Structured composition files.
- Python API calls.

## FR-002: MIDI-to-Frequency Conversion

The system shall convert MIDI note numbers into frequencies.

The initial implementation shall use standard equal-temperament frequency calculation.

Example:

```
MIDI 60 → C4 → approximately 261.63 Hz
```

## FR-003: Fixed Do Mapping

The MVP shall support Fixed Do mapping.

Example:

| Pitch Class | Solfège |
| ----------- | -------- |
| C           | Do       |
| D           | Re       |
| E           | Mi       |
| F           | Fa       |
| G           | Sol      |
| A           | La       |
| B           | Ti       |

## FR-004: Chromatic Mapping

The system should support configurable chromatic Solfège mappings.

Example:

```
C# → Di
D# → Ri
F# → Fi
G# → Si
A# → Li
```

Chromatic mapping shall be configurable to allow future Solfège conventions.

## FR-005: Movable Do

The system shall support Movable Do as a future release capability.

The system shall allow a tonic to be specified.

Example:

Key: G Major

```
G  → Do
A  → Re
B  → Mi
C  → Fa
D  → Sol
E  → La
F# → Ti
```

## FR-006: Solfège Phonetic Decomposition

The system shall represent Solfège syllables as phonetic components.

Example:

```
Do → d + o
Re → r + e
Mi → m + i
Fa → f + a
Sol → s + o + l
La → l + a
Ti → t + i
```

## FR-007: Fundamental Pitch Generation

The system shall generate or control an audio source corresponding to the requested fundamental frequency.

## FR-008: Harmonic Generation

The synthesis engine shall support harmonic generation to create a richer vocal source.

The MVP shall support multiple harmonic partials.

## FR-009: Vowel Synthesis

The system shall synthesize or model vowel components for supported Solfège syllables.

Minimum vowels:

a

e

i

o

The architecture shall allow additional vowel definitions.

## FR-010: Formant Processing

The system shall support configurable formant processing for vowel generation.

Formant parameters shall be configurable by:

- Vowel.
- Voice profile.
- Future voice model.

## FR-011: Consonant Processing

The system shall support articulation of consonant components.

Initial categories may include:

Transient

Noise-Based

Nasal

Resonant

Modulated

## FR-012: ADSR Envelope

The system shall support amplitude envelope processing.

Minimum parameters:

Attack

Decay

Sustain

Release

## FR-013: Vibrato

The system shall support configurable vibrato.

Minimum controls:

Enable/Disable

Rate

Depth

The product shall allow vibrato to vary by voice profile.

## FR-014: Reverb

The system shall support configurable reverb.

Minimum control:

Reverb Amount

Future versions may support:

Room

Hall

Plate

Custom Impulse Response

## FR-015: Voice Profiles

The MVP shall support at least four conceptual voice profiles:

Soprano

Alto

Tenor

Bass

The architecture shall support additional profiles.

## FR-016: Voice Range Validation

The system shall validate requested notes against a selected voice's configured range.

Supported range handling strategies shall include:

Strict

Octave Shift

Pitch Clamp

## FR-017: MIDI Input

The system shall support external MIDI input.

Minimum events:

Note On

Note Off

## FR-018: MIDI Velocity

The system shall interpret MIDI velocity.

Velocity shall be capable of influencing:

- Output amplitude.
- Attack intensity.
- Brightness.
- Consonant intensity.

## FR-019: MIDI Pitch Bend

The system shall support pitch bend in a future real-time release.

Pitch bend shall support continuous pitch modification during note playback.

## FR-020: Real-Time Playback

```
[Release: Future, post-MVP] The system shall support real-time playback.
```

The system should begin synthesis in response to an accepted note event with sufficiently low latency for musical interaction.

The 50 ms latency goal (see section 26 and SRS-PERF-003) applies to real-time operation only and is non-binding for the MVP.

## FR-021: Offline Rendering

The system shall support offline rendering.

A sequence of events shall be renderable into an audio file.

## FR-022: WAV Export

The MVP shall support WAV output.

## FR-023: Solo Mode

The system shall support one active synthesized voice.

## FR-024: Choir Mode

The system shall support multiple simultaneous voice instances.

Each voice instance may have independent:

Pitch

Solfège Syllable

Duration

Voice Profile

Vibrato

Pan Position

Volume

## FR-025: Voice Mixing

The system shall mix multiple voices into a combined audio output.

The mixer shall prevent avoidable clipping.

## FR-026: Composition Files

The system shall support structured composition input.

The initial interchange format shall be JSON.

## FR-027: Python API

The product shall expose programmatic interfaces for:

Create Voice

Create Event

Map Solfège

Synthesize Note

Render Sequence

Export Audio

## FR-028: CLI

The MVP shall provide a command-line interface.

Example conceptual command:

svs sing --voice alto --note C4 --duration 2

## FR-029: Configurable Reference Pitch

*Status: Approved by the Product Owner, 2026-12-07 (Grace review incorporated). Reference range 400.0-480.0 Hz confirmed.*

The system shall allow the reference pitch (the frequency of A4) to be configured. The default shall remain A4 = 440 Hz. A configured reference pitch shall change the frequency of every note consistently and shall not change note names, MIDI numbers, or Solfège mapping.

# 12. User Stories

## US-001: Perform a Solfège Note

**As a musician**, I want to play a note so that the system immediately sings the corresponding Solfège syllable, so that I can use SVS as a musical instrument.

### Acceptance Criteria

- A supported note input is received.
- The note is converted to frequency.
- The note is mapped to Solfège.
- A voice profile is selected.
- Audio is generated.

## US-002: Select a Voice

**As a musician**, I want to choose between voice types, so that the same musical note can have different vocal characteristics.

### Acceptance Criteria

The user can select at minimum:

Soprano

Alto

Tenor

Bass

## US-003: Render a Composition

**As a composer**, I want to provide a sequence of notes and durations, so that the system can render an entire Solfège composition.

## US-004: Control SVS Through MIDI

**As a MIDI performer**, I want SVS to respond to MIDI Note On and Note Off events, so that I can perform Solfège vocals using an external controller.

## US-005: Create a Choir

**As a composer**, I want to assign different notes to multiple voices, so that SVS can create harmonized choir audio.

## US-006: Integrate Through Python

**As a developer**, I want a Python API, so that I can integrate the vocal synthesis engine into my own software.

# 13. Product Features

## Feature 1: Note Interpretation

Input:

C4

Output metadata:

Name: C

Octave: 4

MIDI: 60

Frequency: 261.63 Hz

## Feature 2: Solfège Mapping

Input:

C4

Output:

Do

## Feature 3: Vocal Rendering

Input:

Do + C4 + Alto

Output:

Synthesized sung audio

## Feature 4: Expressive Controls

Supported controls include:

Vibrato

Consonant

Vowel

Reverb

Dynamics

## Feature 5: Choir Rendering

Example:

```
Soprano → Mi5
Alto    → Do4
Tenor   → Sol3
Bass    → Do3
```

Output:

Four-part synthesized Solfège harmony

# 14. Solfège Mapping Requirements

The mapping engine shall be isolated from the synthesis engine.

Architecture:

Musical Note

```
     ↓
```

Solfège Mapping Service

```
     ↓
```

Solfège Symbol

```
     ↓
```

Phonetic Representation

```
     ↓
```

Synthesis Engine

The mapping layer shall not directly generate audio.

This separation allows:

- Fixed Do.
- Movable Do.
- Alternative chromatic naming.
- Future internationalization.
- Future scale systems.

# 15. Musical Input Requirements

## 15.1 Supported Note Data

A note event shall support:

MIDI Number

Frequency

Note Name

Octave

Duration

Velocity

Timestamp

## 15.2 Timing

The system shall support:

- Milliseconds.
- Beat-based timing.
- Tempo-based rendering.

Future releases may support:

- Time signatures.
- Tempo changes.
- Quantization.

# 16. Vocal Synthesis Requirements

The synthesis engine shall be modular.

Recommended stages:

1. Musical Event
2. Solfège Selection
3. Phonetic Decomposition
4. Fundamental Pitch
5. Harmonic Generation
6. Vowel/Formant Processing
7. Consonant Processing
8. Envelope Processing
9. Vibrato
10. Effects
11. Mixing
12. Output

No single module should be responsible for all stages.

# 17. Voice Profile Requirements

Each voice shall be represented by configuration and behavior.

Minimum conceptual configuration (illustrative; field names, units and values are governed by the Canonical Definitions document and the Voice-Profile Configuration Specification):

display_name: Alto

minimum_frequency: 174.61

maximum_frequency: 698.46

vibrato_rate_hz: 5.0

vibrato_depth: 0.01

breathiness: 0.1

brightness: 0.50

attack_seconds: 0.05

release_seconds: 0.20

reverb_amount: 0.20

Voice profiles shall be replaceable without modifying the Solfège mapping engine.

# 18. MIDI Requirements

The MIDI subsystem shall be independent of the core synthesis engine.

Architecture:

MIDI Device

```
    ↓
```

MIDI Adapter

```
    ↓
```

Musical Event

```
    ↓
```

Core Synthesis API

This shall allow future support for:

MIDI

BLE MIDI

Virtual MIDI

Network MIDI

## The reference materials specifically describe external controller integration and BLE MIDI control, making controller-oriented extensibility an important product design principle.

# 19. Solo and Choir Requirements

## Solo Mode

One logical singer:

MIDI C4

```
   ↓
```

Alto

```
   ↓
```

Do

## Choir Mode

Multiple logical singers:

```
        Musical Arrangement
                 │
       ┌─────────┼─────────┐
       ▼         ▼         ▼
    Soprano    Alto      Tenor
       │         │         │
       ▼         ▼         ▼
      Mi        Do        Sol
       │         │         │
       └─────────┼─────────┘
                 ▼
              Mixer
                 ▼
             Audio
```

The product architecture shall support independently configurable voices.

# 20. Audio Processing Requirements

The audio processing system shall support:

- Mono synthesis.
- Multi-voice mixing.
- Stereo output.
- Gain control.
- Normalization.
- Clipping protection.

Recommended sample rate for the initial release:

44,100 Hz

The system should support future configurable sample rates.

# 21. Composition Requirements

An initial JSON composition structure shall support:

```
{
  "tempo": 120,
  "mapping_mode": "fixed_do",
  "voices": [
    {
      "voice": "alto",
      "events": [
        {
          "note": "C4",
          "duration_ms": 500,
          "velocity": 100
        },
        {
          "note": "D4",
          "duration_ms": 500,
          "velocity": 100
        }
      ]
    }
  ]
}
```

The renderer shall derive:

```
C4 → Do
D4 → Re
```

# 22. User Interface and API Requirements

## 22.1 MVP Interface

The MVP shall provide:

- Python API.
- CLI.

## 22.2 Optional Service Interface

A future service layer may provide a REST API.

Example endpoints:

POST /synthesize

POST /synthesize/sequence

GET  /voices

POST /voices

POST /render

GET  /health

# 23. System Architecture Overview

```
┌─────────────────────────────────┐
│          Input Layer            │
│ MIDI │ CLI │ JSON │ Python API  │
└───────────────┬─────────────────┘
                │
                ▼
┌─────────────────────────────────┐
│      Musical Event Engine       │
└───────────────┬─────────────────┘
                │
                ▼
┌─────────────────────────────────┐
│         Solfège Engine          │
│ Fixed Do │ Movable Do │ Scale   │
└───────────────┬─────────────────┘
                │
                ▼
┌─────────────────────────────────┐
│       Phonetic Processing       │
│ Consonant │ Vowel │ Ending      │
└───────────────┬─────────────────┘
                │
                ▼
┌─────────────────────────────────┐
│       Vocal Synthesis Core      │
│ Pitch │ Harmonics │ Formants    │
└───────────────┬─────────────────┘
                │
                ▼
┌─────────────────────────────────┐
│        Expressive DSP           │
│ ADSR │ Vibrato │ Effects        │
└───────────────┬─────────────────┘
                │
                ▼
┌─────────────────────────────────┐
│         Voice Mixer             │
└───────────────┬─────────────────┘
                │
                ▼
┌─────────────────────────────────┐
│       Audio Output Layer        │
│ Playback │ WAV │ Future Stream  │
└─────────────────────────────────┘
```

# 24. Data Requirements

Core data entities shall include:

## MusicalNote

midi_number

frequency

name

octave

## SingingEvent

*(Input shape. The internal model is defined in TDD section 11.5 and 16.1.1; adapters convert velocity by dividing by 127 and milliseconds by 1000.)*

midi_note

frequency

solfege

duration_ms

velocity

voice_id

## VoiceProfile

name

minimum_frequency

maximum_frequency

formants

vibrato_rate

vibrato_depth

breathiness

brightness

attack

release

reverb

## Composition

tempo

mapping_mode

voices

events

# 25. Non-Functional Requirements

## NFR-001: Primary Language

The core product shall be written primarily in Python.

## NFR-002: Modularity

The architecture shall separate:

Input

Music Theory

Solfège Mapping

Phonetics

Synthesis

DSP

Mixing

Output

## NFR-003: Extensibility

New voices shall be addable without changing core note mapping logic.

New Solfège mapping systems shall be addable without rewriting the synthesis engine.

## NFR-004: Testability

Core modules shall support automated unit testing.

## NFR-005: Maintainability

The project shall use:

- Type hints.
- Modular packages.
- Documented public APIs.
- Automated tests.
- Configuration-driven voice profiles.

# 26. Performance Requirements

Initial targets:

| Requirement                        | Target                                                                                                                   |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Sample Rate                        | 44.1 kHz                                                                                                                 |
| MVP Voice Count                    | 4 simultaneous voices minimum                                                                                            |
| Primary Natural Solfège Syllables | 7                                                                                                                        |
| MIDI Input                         | Supported                                                                                                                |
| Offline WAV Rendering              | Supported                                                                                                                |
| Real-Time Operation                | Future, post-MVP. The MVP is offline WAV rendering.                                                                      |
| Solo Synthesis Latency Goal        | Less than 50 ms where hardware and audio backend permit. Applies to future real-time operation; non-binding for the MVP. |

Performance targets shall be validated during implementation because actual latency depends on the operating system, audio hardware, buffer configuration, and selected DSP implementation.

# 27. Quality Requirements

The product shall:

- Avoid unintended audio clipping where possible.
- Produce audio at the requested duration within defined rendering tolerances.
- Maintain pitch consistency with the requested musical event.
- Correctly map supported notes to configured Solfège values.
- Reject or safely handle invalid note events.
- Safely handle unsupported voice ranges.
- Produce deterministic results when deterministic synthesis settings are used.

# 28. Security and Privacy Requirements

The MVP is primarily a local audio processing system.

The system shall:

- Require no user account for core local operation.
- Process local composition data without requiring external transmission.
- Validate external API input if the REST API is enabled.
- Avoid executing arbitrary code contained in composition files.
- Validate JSON composition structure.

Future cloud or hosted capabilities will require additional security requirements.

# 29. Compatibility Requirements

The core architecture should support:

Linux

macOS

Windows

MIDI device compatibility will depend on the available platform drivers and selected Python MIDI backend.

# 30. Minimum Viable Product Definition

The MVP shall deliver a complete end-to-end synthesis path.

## MVP Input

MIDI Note or Structured Event

## MVP Processing

Note

```
 ↓
```

Frequency

```
 ↓
```

Fixed-Do Mapping

```
 ↓
```

Solfège

```
 ↓
```

Phonetic Components

```
 ↓
```

Vocal DSP

```
 ↓
```

Envelope

```
 ↓
```

Audio

## MVP Output

Real-Time Audio

and/or

WAV File

## Required MVP Features

- Python core implementation.
- MIDI note-to-frequency conversion.
- Fixed Do mapping.
- Seven natural Solfège syllables.
- Harmonic source generation.
- Basic vowel processing.
- Basic consonant processing.
- ADSR envelope.
- Vibrato.
- At least four voice profiles.
- Solo mode.
- Four-voice choir mode.
- WAV export.
- JSON composition support.
- Python API.
- CLI.
- Automated unit tests.

# 31. Product Roadmap

## Release 0.1 — Foundation

Musical Note Model

Frequency Conversion

Fixed Do

Basic Tests

## Release 0.2 — Basic Synthesizer

Oscillator

Harmonics

Audio Generation

WAV Export

## Release 0.3 — Solfège Voice

Phonetic Decomposition

Vowels

Consonants

Formant Processing

ADSR

## Release 0.4 — Expressive Voice

Vibrato

Breathiness

Brightness

Reverb

Voice Profiles

## Release 0.5 — Musical Performance

MIDI Input

Note On

Note Off

Velocity

Real-Time Playback (Future, post-MVP; not part of Release 1.0)

## Release 0.6 — Choir

Multiple Voices

Mixing

Stereo Placement

Harmony Rendering

## Release 1.0 — Production MVP

Stable Python API

CLI

JSON Composition

WAV Export

MIDI Support

Solo

Choir

Documentation

Test Suite

# 32. Release Plan

## Alpha

Target users:

- Internal developers.
- DSP experimentation.
- Prototype testers.

Primary purpose:

```
Validate end-to-end note → Solfège → audio pipeline.
```

## Beta

Target users:

- Musicians.
- Composers.
- Developers.

Primary purpose:

Validate musical usability.

## Version 1.0

Primary objective:

Deliver a stable, documented, extensible Python-based

note-driven Solfège vocal synthesizer.

# 33. Success Metrics

## Functional Metrics

- 100% correct mapping for supported natural Fixed-Do notes.
- Successful WAV generation for valid compositions.
- Successful synthesis for all seven primary Solfège syllables.
- Support for at least four simultaneous voice instances.

## Quality Metrics

- No unhandled exceptions during supported synthesis workflows.
- No invalid numerical audio samples.
- No unintended clipping under standard configured gain conditions.

## Usability Metrics

- A user can synthesize a note through the CLI.
- A developer can synthesize a note through the Python API.
- A musician can perform through a supported MIDI input workflow.

# 34. Acceptance Criteria

The MVP shall be accepted when all of the following conditions are met.

### AC-001

Given MIDI note `60`, the system shall calculate the corresponding pitch and map it to `Do` in Fixed-Do mode.

### AC-002

Given a valid duration, the system shall generate an audio signal representing the configured Solfège syllable.

### AC-003

The system shall support all seven primary natural Solfège syllables:

Do

Re

Mi

Fa

Sol

La

Ti

### AC-004

The user shall be able to select at least four voice profiles.

### AC-005

The user shall be able to render a JSON composition to WAV.

### AC-006

The system shall support multiple simultaneous voice instances.

### AC-007

The system shall expose a documented Python API.

### AC-008

The system shall provide automated tests for note mapping and core synthesis components.

# 35. Risks and Mitigations

## Risk 1: Vocal Realism

**Risk:** Basic DSP synthesis may sound artificial.

**Mitigation:**

- Begin with clear musical functionality.
- Improve vowel formants iteratively.
- Add harmonic and noise components.
- Introduce optional advanced synthesis in later releases.

## Risk 2: Real-Time Latency

**Risk:** Python processing and audio buffering may introduce latency.

**Mitigation:**

- Optimize performance-critical DSP paths.
- Use efficient numerical processing.
- Preallocate buffers where appropriate.
- Profile real-time processing.
- Allow configurable audio buffers.

## Risk 3: Polyphony Complexity

**Risk:** Multiple simultaneous voices increase CPU usage.

**Mitigation:**

- Implement voice limits.
- Reuse DSP components.
- Optimize mixing.
- Provide offline rendering as an alternative.

## Risk 4: Phonetic Complexity

**Risk:** Solfège syllables may sound unclear.

**Mitigation:**

- Prioritize intelligibility of the seven primary syllables.
- Tune consonant attacks independently from vowel sustain.
- Create automated and human listening tests.

## Risk 5: Pitch Range

**Risk:** Requested notes may exceed a voice's intended range.

**Mitigation:**

Provide:

Strict Mode

Octave Shift

Pitch Clamp

# 36. Dependencies

## Required Technical Dependencies

The implementation will require suitable Python libraries or equivalent internal components for:

Numerical Processing

Audio I/O

WAV Encoding

MIDI Input

Testing

Potential implementation categories include:

NumPy

SciPy

SoundDevice or equivalent audio backend

SoundFile or equivalent file output

MIDI backend compatible with the selected platform

Final dependency selection shall occur during technical design and implementation.

# 37. Future Enhancements

Future product versions may include:

## 37.1 Advanced Solfège

- Chromatic systems.
- Movable Do.
- Alternate Solfège traditions.
- Microtonal mappings.

## 37.2 Advanced Voice Models

- Neural vocal synthesis.
- Differentiable DSP.
- Learned timbre models.
- Custom voice model training.

## 37.3 Advanced Performance

- BLE MIDI.
- Network MIDI.
- MIDI Control Change mappings.
- Expression pedals.
- Continuous breath controls.

## 37.4 Advanced Audio

- Spatial audio.
- Advanced room simulation.
- Individual choir placement.
- Double tracking.
- Automatic ensemble variation.

## 37.5 Application Interfaces

- Web application.
- Desktop application.
- Mobile controller.
- Visual composition editor.

## 37.6 Single-Board Computer and Embedded Deployment

A future version of SVS may run on low-cost single-board computers (SBCs) so that it can act as a small, headless singing-voice module. This is a Future, post-MVP enhancement; it is not part of Release 1.0, and no requirement here is approved.

Candidate targets fall into two classes that need different work:

| Class                          | Example targets                                      | Runs Python and NumPy?                                                                                          | Approach                                                                                                    |
| ------------------------------ | ---------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| A: Linux single-board computer | Raspberry Pi Zero 2 W, Radxa Zero 3W, MangoPi MQ-Pro | Expected, subject to per-board verification (the MQ-Pro is RISC-V, so prebuilt NumPy wheels may be unavailable) | Same SVS Python package, run headless with a deployment resource profile                                    |
| B: Microcontroller             | Arduino Nano ESP32                                   | No (no Linux, no CPython or NumPy; memory is a small fraction of Class A)                                       | Separate firmware port (C/C++ or MicroPython) of a reduced DSP core, validated against the Python reference |

Board specifications quoted in this project are indicative and shall be verified when the enhancement is specified.

Intended capabilities (to be specified):

- Headless operation through the CLI, with optional MIDI input (USB MIDI or a serial/DIN adapter) and audio output through a USB, I2S or on-board audio device, or WAV files.
- Offline rendering on the device first. Real-time playback depends on the real-time scope in section 37.3 and on measured CPU headroom; the 50 ms latency goal stays non-binding.
- A deployment resource profile that sets maximum sample rate, event length, polyphony and harmonic count for the device, so memory-limited boards are not exposed to desktop defaults.
- Optional single-precision (float32) processing, with the double-precision implementation remaining the reference.
- For Class B, a reduced feature set (for example monophonic output with fewer harmonics) rather than full parity.

Constraints and risks:

- The Arduino Nano ESP32 is not an SBC in the Linux sense. Supporting it is a separate firmware project, not a packaging step, and should begin with a feasibility study. Class A boards should be done first.
- Desktop limits (192,000 Hz, 2^25 frames, about 270 MB per float64 array) are unsuitable for boards with 512 MB of RAM.
- Physical hardware production, enclosures and consumer device certification remain out of scope (section 9.2).
- Success criteria (supported boards, maximum polyphony, render-time ratio, audio-quality parity) are not yet defined.

# 38. Requirements Summary

| Category                  | Requirement                                                                          |
| ------------------------- | ------------------------------------------------------------------------------------ |
| Language                  | Primarily Python                                                                     |
| Core Input                | Musical notes                                                                        |
| Primary Mapping           | Note to Solfège                                                                     |
| Primary Output            | Synthesized vocal audio                                                              |
| Natural Syllables         | Do, Re, Mi, Fa, Sol, La, Ti                                                          |
| Pitch                     | Frequency-driven                                                                     |
| Voice Profiles            | Required                                                                             |
| MIDI                      | Required                                                                             |
| Solo                      | Required                                                                             |
| Choir                     | Required                                                                             |
| WAV                       | Required                                                                             |
| Composition Format        | JSON                                                                                 |
| Vibrato                   | Required                                                                             |
| Reverb                    | Required                                                                             |
| ADSR                      | Required                                                                             |
| Python API                | Required                                                                             |
| CLI                       | Required                                                                             |
| REST API                  | Optional/Future                                                                      |
| Movable Do                | Future                                                                               |
| Neural Synthesis          | Future                                                                               |
| SBC / Embedded Deployment | Future (Class A Linux SBCs first; Class B microcontroller needs a feasibility study) |

# 39. Glossary

## ADSR

A sound envelope consisting of:

Attack

Decay

Sustain

Release

## Choir Mode

A synthesis mode in which multiple independent voice instances are mixed into a combined output.

## Fixed Do

A Solfège mapping system where pitch classes retain fixed syllable assignments.

## Formant

A resonant frequency characteristic that contributes to the perception of a vocal sound, particularly vowels.

## MIDI

A standard mechanism for communicating musical performance events and controls.

## Movable Do

A Solfège system in which `Do` represents the tonic of the selected key rather than a permanently fixed pitch.

## Phoneme

A component used to represent a speech or vocal sound.

## Solfège

A system of syllables used to identify musical scale degrees or pitches.

## Voice Profile

A configurable set of parameters representing a synthesized vocal identity or range.

## Vocal Synthesis

The generation of voice-like audio through computational or signal-processing techniques.

# Conclusion

The **Solfège Voice Synthesizer (SVS)** is intended to provide a modular Python-based platform for transforming musical events into synthesized vocal performances of Solfège syllables.

The product is centered on the following fundamental pipeline:

Musical Input

```
      ↓
```

Note Interpretation

```
      ↓
```

Frequency Calculation

```
      ↓
```

Solfège Mapping

```
      ↓
```

Phonetic Decomposition

```
      ↓
```

Vocal Synthesis

```
      ↓
```

Expressive Processing

```
      ↓
```

Voice Mixing

```
      ↓
```

Audio Output

The product requirements emphasize modularity so that the system can evolve from an initial deterministic DSP-based synthesizer into a more advanced real-time and potentially neural vocal synthesis platform. The architecture also supports individual voice identities and multi-voice ensemble performance, reflecting the core concepts in the supplied reference materials without requiring reproduction of their proprietary implementation.
The recommended next document in the product-development lifecycle is a **Software Requirements Specification (SRS)**, followed by a **Software Architecture Document (SAD)** and a detailed **Technical Design Document (TDD)**.

End of Document
