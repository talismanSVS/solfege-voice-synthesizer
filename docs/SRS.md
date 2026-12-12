# Software Requirements Specification (SRS)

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
- Definitions, Acronyms, and Abbreviations
- References
- Product Overview
- Product Perspective
- Product Functions
- User Classes and Characteristics
- Operating Environment
- System Constraints
- Assumptions and Dependencies
- Functional Requirements
- External Interface Requirements
- Data Requirements
- Core Processing Requirements
- Solfège Mapping Requirements
- Musical Note Processing Requirements
- Vocal Synthesis Requirements
- Phonetic Processing Requirements
- Voice Profile Requirements
- Expressive Processing Requirements
- MIDI Requirements
- Composition Requirements
- Audio Output Requirements
- Choir and Polyphony Requirements
- API Requirements
- CLI Requirements
- Error Handling Requirements
- Logging and Observability Requirements
- Non-Functional Requirements
- Performance Requirements
- Reliability Requirements
- Maintainability Requirements
- Portability Requirements
- Security Requirements
- Testability Requirements
- Verification and Validation Requirements
- Requirements Traceability
- Acceptance Criteria
- Future Requirements
- Appendix A: Example Data Models
- Appendix B: Example Composition
- Appendix C: Example Processing Flows

# 1. Introduction

The Solfège Voice Synthesizer (SVS), is a software solution designed to synthesize digital vocal sounds from musical note events.

Unlike conventional speech synthesis systems, SVS does not primarily convert arbitrary textual content into speech. Instead, SVS accepts musical information and produces sung or sustained **Solfège syllables** associated with musical notes.

The primary natural Solfège syllables are:

Do

Re

Mi

Fa

Sol

La

Ti

The fundamental processing flow is:

Musical Input

```
      ↓
```

Musical Event Interpretation

```
      ↓
```

Pitch / Frequency Resolution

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

Vocal Signal Synthesis

```
      ↓
```

Expressive DSP Processing

```
      ↓
```

Voice Mixing

```
      ↓
```

Audio Playback or Audio File

SVS shall support both individual synthesized voices and multi-voice ensemble or choir configurations.

# 2. Purpose

The purpose of this Software Requirements Specification is to define the complete software requirements for the SVS system.

This document provides requirements for:

- Software developers.
- Software architects.
- Audio and DSP engineers.
- Test engineers.
- Product owners.
- Music technology specialists.
- Technical writers.
- Future maintainers.

This SRS establishes a detailed and testable specification of the system behavior, interfaces, data, constraints, quality attributes, and acceptance criteria.

# 3. Scope

SVS shall provide software capabilities for converting note-driven musical events into synthesized vocal performances of Solfège syllables.

The system shall support:

- Musical note interpretation.
- MIDI note processing.
- Frequency calculation.
- Fixed Do Solfège mapping.
- Configurable Solfège mappings.
- Phonetic decomposition.
- Consonant generation.
- Vowel synthesis.
- Harmonic generation.
- Formant processing.
- ADSR envelope processing.
- Vibrato.
- Reverb and basic effects.
- Multiple voice profiles.
- Solo performance.
- Choir synthesis.
- Polyphonic audio rendering.
- Real-time playback (Future, post-MVP).
- Offline rendering.
- WAV file generation.
- JSON composition input.
- Python API access.
- Command-line operation.

The system shall be implemented primarily in Python.

# 4. Definitions, Acronyms, and Abbreviations

| Term | Definition |
|---|---|
| SVS | Solfège Voice Synthesizer |
| SRS | Software Requirements Specification |
| DSP | Digital Signal Processing |
| MIDI | Musical Instrument Digital Interface |
| ADSR | Attack, Decay, Sustain, Release |
| Fixed Do | Solfège system where pitch classes have fixed syllable assignments |
| Movable Do | Solfège system where Do represents the tonic of a key |
| Phoneme | A distinct unit of vocal sound |
| Formant | Resonant frequency characteristic important to vocal sound |
| Polyphony | Multiple simultaneous musical voices |
| Voice Profile | Configuration describing synthesized vocal characteristics |
| Note Event | A structured event representing a note and associated performance information |
| Singing Event | An internal event representing a note, Solfège syllable, timing, and voice information |
| Offline Rendering | Generating audio without real-time playback constraints |
| Real-Time Synthesis | Generating audio quickly enough for interactive musical performance |

# 5. References

This SRS is based on:

- The previously created **Step-by-Step Guide for Developing a Solfège Voice Synthesizer (SVS)**.
- The previously created **Product Requirements Document (PRD) for the Solfège Voice Synthesizer (SVS)**.
- The supplied reference materials regarding digital choir concepts, configurable voice types, musical control, external MIDI input, and expressive vocal controls.

The reference concepts include configurable singer types, MIDI-oriented musical control, and expressive parameters such as vibrato, consonant, vowel, and reverb controls.

# 6. Product Overview

SVS is a note-driven digital vocal instrument.

A conventional digital synthesizer may process:

Note

```
  ↓
```

Oscillator

```
  ↓
```

Instrument Timbre

```
  ↓
```

Audio

SVS shall process:

Note

```
  ↓
```

Pitch Resolution

```
  ↓
```

Solfège Assignment

```
  ↓
```

Phonetic Structure

```
  ↓
```

Vocal Timbre Generation

```
  ↓
```

Musical Expression

```
  ↓
```

Audio

Example:

MIDI Note 60

```
     ↓
```

C4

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

Synthesized Vocal Signal

```
     ↓
```

WAV / Audio Playback

# 7. Product Perspective

SVS shall be developed as a modular software platform.

The high-level system context is:

```
┌──────────────────┐
│ MIDI Controller  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   MIDI Adapter   │
└────────┬─────────┘
         │
         ├─────────────────────┐
         ▼                     ▼
┌──────────────────┐   ┌──────────────────┐
│ Python API / CLI │   │ Composition File │
└────────┬─────────┘   └────────┬─────────┘
         │                      │
         └───────────┬──────────┘
                     ▼
        ┌─────────────────────────┐
        │ Musical Event Processor │
        └────────────┬────────────┘
                     ▼
        ┌─────────────────────────┐
        │     Solfège Mapper      │
        └────────────┬────────────┘
                     ▼
        ┌─────────────────────────┐
        │   Phonetic Processor    │
        └────────────┬────────────┘
                     ▼
        ┌─────────────────────────┐
        │ Vocal Synthesis Engine  │
        └────────────┬────────────┘
                     ▼
        ┌─────────────────────────┐
        │   Expressive DSP Layer  │
        └────────────┬────────────┘
                     ▼
        ┌─────────────────────────┐
        │      Voice Mixer        │
        └────────────┬────────────┘
                     ▼
       ┌─────────────┴─────────────┐
       ▼                           ▼
┌───────────────┐          ┌───────────────┐
│ Audio Playback│          │  WAV Export   │
└───────────────┘          └───────────────┘
```

# 8. Product Functions

SVS shall provide the following primary functions:

| Function | Description |
|---|---|
| Note Input | Accept musical notes from supported interfaces |
| Pitch Resolution | Resolve note identity and frequency |
| Solfège Mapping | Convert notes to Solfège |
| Phonetic Processing | Resolve consonants and vowels |
| Vocal Synthesis | Generate vocal-like audio |
| Expression | Apply vibrato and other vocal controls |
| Voice Profiles | Apply voice-specific characteristics |
| MIDI Processing | Process MIDI performance events |
| Composition Processing | Render structured musical compositions |
| Audio Mixing | Combine simultaneous voices |
| Playback | Play generated audio |
| Rendering | Generate audio files |
| API Access | Provide Python interfaces |
| CLI Access | Provide command-line operations |

# 9. User Classes and Characteristics

## 9.1 Musician

The musician shall use the system primarily through MIDI input or direct note commands.

Expected capabilities:

- Select voice.
- Play notes.
- Control note duration.
- Adjust expression.
- Hear real-time output (Future, post-MVP).

## 9.2 Composer

The composer shall provide structured note sequences.

Expected capabilities:

- Define tempo.
- Define notes.
- Define durations.
- Assign voices.
- Create harmonies.
- Render compositions.

## 9.3 Software Developer

The software developer shall integrate SVS using the Python API.

Expected capabilities:

- Instantiate synthesis components.
- Configure voices.
- Submit note events.
- Render audio.
- Access results programmatically.

## 9.4 System Administrator

Where deployed as a service, an administrator may:

- Configure audio behavior.
- Configure logging.
- Configure storage.
- Monitor service health.

Administrative service capabilities are outside the MVP unless explicitly implemented.

# 10. Operating Environment

SVS shall target:

Linux

macOS

Windows

The primary runtime shall require Python 3.10 or later.

The operating environment shall include, where applicable:

- Audio output hardware.
- MIDI input hardware.
- Operating-system audio drivers.
- Supported Python audio libraries.
- Supported numerical processing libraries.

# 11. System Constraints

## SC-001: Primary Language

The core system shall be implemented primarily in Python.

## SC-002: Modular Design

The system shall separate musical processing from audio synthesis.

## SC-003: Local Core Operation

Core synthesis and offline rendering shall not require a network connection.

## SC-004: Supported Syllables

The MVP shall support:

Do

Re

Mi

Fa

Sol

La

Ti

## SC-005: Audio Format

The MVP shall support WAV output.

# 12. Assumptions and Dependencies

## 12.1 Assumptions

The system assumes:

- The host system can execute Python.
- Audio output is available for playback (real-time playback is Future, post-MVP).
- MIDI drivers are available when MIDI input is used.
- Sufficient CPU resources are available for selected synthesis complexity.
- The user provides valid musical input.

## 12.2 Dependencies

The final implementation may depend upon libraries for:

- Numerical computation.
- DSP operations.
- Audio playback.
- WAV encoding.
- MIDI processing.
- JSON parsing.
- Automated testing.

# 13. Functional Requirements

## 13.1 Musical Event Requirements

### SRS-FR-001: Accept Note Events

The system shall accept structured musical note events.

A note event shall support:

- Note name or MIDI note number.
- Optional frequency.
- Duration.
- Velocity.
- Voice identifier.

**Priority:** Critical

### SRS-FR-002: Validate Note Events

The system shall validate incoming note events before synthesis.

The system shall reject or report invalid values including:

- Invalid MIDI values.
- Invalid note names.
- Non-positive durations.
- Invalid frequencies.
- Unknown voice identifiers.

**Priority:** Critical

### SRS-FR-003: Normalize Note Representation

The system shall normalize supported note representations into an internal musical note model.

Example:

Input: MIDI 60

Internal:

Note = C4

MIDI = 60

Frequency = 261.625565 Hz

**Priority:** Critical

# 14. External Interface Requirements

## 14.1 Python API

### SRS-API-001: Public API

The system shall provide a documented Python API.

The API shall provide operations equivalent to:

synthesize_note()

render_sequence()

load_voice()

map_solfege()

export_wav()

The exact method signatures may evolve during detailed design. In the implemented API `load_voice` is `get_voice()` and `render_sequence` is `render_composition()` (TDD 34.1).

## 14.2 MIDI Interface

### SRS-MIDI-001: MIDI Note On

The system shall accept MIDI Note On events.

### SRS-MIDI-002: MIDI Note Off

The system shall accept MIDI Note Off events.

### SRS-MIDI-003: MIDI Velocity

The system shall accept MIDI velocity values.

Velocity shall influence at least output amplitude.

## 14.3 Composition File Interface

### SRS-COMP-001: JSON Input

The system shall support JSON as an initial composition interchange format.

## 14.4 Command-Line Interface

### SRS-CLI-001: CLI Availability

The system shall provide a command-line interface.

Example conceptual usage:

svs sing --voice alto --note C4 --duration 2

# 15. Data Requirements

## 15.1 MusicalNote

The internal `MusicalNote` model shall support:

midi_number

note_name

octave

frequency

pitch_class

## 15.2 SingingEvent

*Note (approved 2026-12-09): this section lists the information a singing event carries when it enters the system (for example from MIDI or a composition file). The internal model passed to the synthesis engine is the `SingingEvent` of TDD section 11.5 and 16.1.1, with `MusicalEvent` (normalized velocity 0.0 to 1.0, duration in seconds); the receiving adapter converts MIDI velocity by dividing by 127 and milliseconds by dividing by 1000.*

The internal `SingingEvent` model shall support:

event_id

midi_note

frequency

solfege

duration

velocity

voice_id

timestamp

## 15.3 VoiceProfile

A `VoiceProfile` shall support:

voice_id

name

minimum_frequency

maximum_frequency

formants

harmonic_profile

vibrato_rate

vibrato_depth

breathiness

brightness

attack_seconds

decay_ms

sustain_level

release_seconds

reverb_amount

## 15.4 Composition

A composition shall support:

composition_id

tempo

mapping_mode

voices

events

metadata

# 16. Core Processing Requirements

### SRS-CORE-001: Processing Pipeline

The system shall process note events through the following logical stages:

Input

```
 ↓
```

Validation

```
 ↓
```

Normalization

```
 ↓
```

Pitch Resolution

```
 ↓
```

Solfège Mapping

```
 ↓
```

Phonetic Processing

```
 ↓
```

Vocal Synthesis

```
 ↓
```

Expression Processing

```
 ↓
```

Mixing

```
 ↓
```

Output

### SRS-CORE-002: Stage Isolation

Each logical processing stage shall be implemented as an independently testable component or service.

### SRS-CORE-003: Offline Rendering

The system shall support processing without real-time playback requirements.

### SRS-CORE-004: Real-Time Processing

The system shall support interactive processing for supported real-time input sources.

Release: Future, post-MVP. Not required for MVP acceptance; the MVP is offline-first (SRS-CORE-003).

# 17. Solfège Mapping Requirements

## 17.1 Fixed Do

### SRS-SOL-001: Fixed Do Support

The MVP shall support Fixed Do.

| Pitch Class | Solfège |
|---|---|
| C | Do |
| D | Re |
| E | Mi |
| F | Fa |
| G | Sol |
| A | La |
| B | Ti |

### SRS-SOL-002: Octave Independence

Fixed Do syllable assignment shall remain consistent across octaves.

Example:

```
C3 → Do
C4 → Do
C5 → Do
```

Pitch frequency shall still differ by octave.

### SRS-SOL-003: Configurable Mapping

The Solfège mapping component shall support configuration or extension without requiring changes to the core vocal synthesis engine.

## 17.2 Chromatic Solfège

### SRS-SOL-004: Extensible Chromatic Support

The architecture shall support future chromatic Solfège mappings.

Initial candidate mappings may include:

```
C# → Di
D# → Ri
F# → Fi
G# → Si
A# → Li
```

The exact chromatic convention shall be configurable.

Until a chromatic convention is approved, the Fixed-Do mapper shall reject accidental notes with a `SolfegeMappingError` and shall not map them to a natural-note syllable.

## 17.3 Movable Do

### SRS-SOL-005: Future Movable Do Support

The architecture shall support a future mapping mode where `Do` represents a configurable tonic.

Movable Do is not required for the MVP.

# 18. Musical Note Processing Requirements

### SRS-NOTE-001: MIDI Range

The system shall support standard MIDI note values from:

0 through 127

### SRS-NOTE-002: Frequency Calculation

When a frequency is not explicitly supplied, the system shall calculate frequency from MIDI note number.

The implementation shall use the equal-temperament relationship:

f = 440 × 2^((n - 69) / 12)

Where:

f = frequency

n = MIDI note number

### SRS-NOTE-003: Frequency Precision

The system shall maintain sufficient floating-point precision for musical pitch processing.

### SRS-NOTE-004: Note Name Resolution

The system shall support note-name resolution for standard note representations such as:

C4

C#4

Db4

A4

Enharmonic normalization: every accepted note shall be normalized to a canonical sharp spelling derived from its MIDI number. Flat spellings and octave-crossing spellings shall be converted without changing pitch. Examples:

Db4 → C#4

Bb3 → A#3

Cb4 → B3

B#3 → C4

Note names are case-sensitive, and only scientific pitch notation is accepted (for example, `Do4` is rejected).

### SRS-NOTE-005: Configurable Reference Pitch

*Status: Approved by the Product Owner, 2026-12-07 (Grace review incorporated). Reference range 400.0-480.0 Hz confirmed.*

The system shall support a configurable reference frequency for A4 (MIDI 69), defaulting to 440.0 Hz.

When a reference frequency `r` is configured, frequency calculation shall use:

f = r × 2^((n - 69) / 12)

The reference frequency shall be a finite number in the inclusive range 400.0 Hz to 480.0 Hz. A value outside this range, a non-numeric value, or a boolean shall be rejected with a `ConfigurationError`.

The reference frequency affects frequency only. It shall not alter note names, MIDI numbers, or Solfège mapping.

# 19. Vocal Synthesis Requirements

### SRS-SYN-001: Fundamental Frequency

The synthesis engine shall generate a vocal source corresponding to the requested fundamental frequency.

### SRS-SYN-002: Harmonic Content

The synthesis engine shall support harmonic partials.

The number and amplitude of harmonic partials shall be configurable directly or through a voice profile.

### SRS-SYN-003: Voice-Like Timbre

The synthesis pipeline shall provide mechanisms for producing a vocal-like rather than purely sinusoidal output.

Minimum mechanisms shall include:

- Harmonic generation.
- Formant processing.
- Envelope processing.

### SRS-SYN-004: Sustained Vowels

The system shall sustain the vowel portion of a Solfège syllable for the requested note duration, subject to ADSR and articulation timing.

### SRS-SYN-005: Offline Determinism

When random variation is disabled, the offline synthesis process shall produce reproducible output for identical input and configuration.

# 20. Phonetic Processing Requirements

### SRS-PHON-001: Phonetic Representation

The system shall represent each supported Solfège syllable as phonetic components.

Initial representations shall conceptually include:

| Syllable | Components |
|---|---|
| Do | d + o |
| Re | r + e |
| Mi | m + i |
| Fa | f + a |
| Sol | s + o + l |
| La | l + a |
| Ti | t + i |

The detailed internal phoneme encoding shall be implementation-defined.

### SRS-PHON-002: Consonant Attack

The system shall support a consonant or onset stage preceding the sustained vowel where applicable.

### SRS-PHON-003: Vowel Sustain

The vowel component shall support sustained synthesis.

### SRS-PHON-004: Sol Ending

The system shall support an optional ending articulation for `Sol`.

# 21. Voice Profile Requirements

### SRS-VOICE-001: Minimum Voice Profiles

The MVP shall provide at least:

Soprano

Alto

Tenor

Bass

### SRS-VOICE-002: Extensible Profiles

The architecture shall support additional voice profiles, including:

Mezzo-soprano

Contralto

Baritone

The supplied reference material similarly identifies multiple vocal categories and ranges as part of the broader digital choir concept.

### SRS-VOICE-003: Independent Configuration

Each voice profile shall support independent synthesis configuration.

### SRS-VOICE-004: Range Validation

The system shall validate a requested pitch against the selected voice profile range.

### SRS-VOICE-005: Range Policies

The system shall support or architecturally permit the following policies:

Strict

Octave Shift

Pitch Clamp

At least one range policy shall be implemented in the MVP.

# 22. Expressive Processing Requirements

### SRS-EXP-001: ADSR

The system shall support:

Attack

Decay

Sustain

Release

### SRS-EXP-002: Vibrato

The system shall support vibrato controls.

Minimum controls:

Enabled

Rate

Depth

### SRS-EXP-003: Reverb

The system shall support configurable reverb.

At minimum:

Reverb Amount

### SRS-EXP-004: Dynamics

The system shall support amplitude variation based on performance intensity.

MIDI velocity shall be one supported source of performance intensity.

### SRS-EXP-005: Breathiness

The architecture shall support configurable breathiness.

Breathiness implementation may be introduced after the initial basic synthesis milestone.

# 23. MIDI Requirements

### SRS-MIDI-004: Device Abstraction

The MIDI subsystem shall isolate device-specific behavior from the core synthesis system.

Architecture:

MIDI Device

```
    ↓
```

Device Adapter

```
    ↓
```

Normalized MIDI Event

```
    ↓
```

Musical Event

```
    ↓
```

SVS Core

### SRS-MIDI-005: Note Lifecycle

The system shall associate MIDI Note On and Note Off events with the lifecycle of a synthesized note.

### SRS-MIDI-006: Multiple Notes

The MIDI subsystem shall support multiple simultaneous note events.

### SRS-MIDI-007: Future Controller Support

The architecture shall support future control mapping for:

- Pitch bend.
- Modulation.
- Expression.
- Sustain.

The reference materials describe external MIDI-oriented control and BLE MIDI connectivity as relevant concepts for musical control extensibility.

# 24. Composition Requirements

### SRS-COMP-002: Composition Events

A composition shall support a sequence of note events.

### SRS-COMP-003: Multiple Voices

A composition shall support multiple independently configured voice tracks.

### SRS-COMP-004: Tempo

A composition shall support a tempo value.

### SRS-COMP-005: Mapping Mode

A composition shall identify the Solfège mapping mode.

Example:

fixed_do

Future:

movable_do

chromatic

### SRS-COMP-006: Validation

The system shall validate composition files before rendering.

# 25. Audio Output Requirements

### SRS-AUDIO-001: Audio Buffer

The synthesis engine shall generate audio buffers suitable for playback or file rendering.

### SRS-AUDIO-002: WAV Export

The MVP shall support WAV file generation.

Default output format: 44.1 kHz, 16-bit PCM, mono or stereo; 24-bit PCM is configurable. Internal processing uses floating-point samples normalized to [-1.0, 1.0].

### SRS-AUDIO-003: Sample Rate

The default sample rate shall be configurable.

The initial recommended default shall be:

44,100 Hz

### SRS-AUDIO-004: Output Channels

The system shall support at least mono synthesis and stereo final output.

### SRS-AUDIO-005: Clipping Protection

The audio output pipeline shall provide clipping detection or clipping mitigation.

### SRS-AUDIO-006: Gain

The system shall support gain adjustment before final output.

# 26. Choir and Polyphony Requirements

### SRS-CHOIR-001: Simultaneous Voices

The system shall support at least four simultaneous logical voice instances in the MVP.

### SRS-CHOIR-002: Independent Voice Parameters

Each simultaneous voice shall support independent:

Pitch

Solfège

Duration

Voice Profile

Volume

Vibrato

Pan Position

### SRS-CHOIR-003: Mixing

The system shall mix simultaneous voice output into a combined audio signal.

### SRS-CHOIR-004: Stereo Placement

The system should support stereo placement for choir voices.

### SRS-CHOIR-005: Ensemble Variation

The architecture shall permit future variation in:

- Timing.
- Pitch.
- Vibrato.
- Timbre.

This is intended to support a more natural ensemble effect.

# 27. API Requirements

### SRS-API-002: Voice Loading

The API shall allow voice profiles to be selected.

Conceptual example:

voice = svs.load_voice("alto")

### SRS-API-003: Note Synthesis

The API shall allow a note to be synthesized.

Conceptual example:

audio = svs.synthesize_note(

```
    note="C4",
    duration=1.5,
    voice="alto"
```

)

### SRS-API-004: Sequence Rendering

The API shall allow multiple events to be rendered.

### SRS-API-005: Error Reporting

The API shall provide meaningful errors for invalid requests.

# 28. CLI Requirements

### SRS-CLI-002: Single Note Command

The CLI shall support synthesis of a single note.

Conceptual example:

svs sing \

```
  --note C4 \
  --voice alto \
  --duration 2 \
  --output do.wav
```

### SRS-CLI-003: Composition Command

The CLI shall support rendering a composition.

Conceptual example:

svs render \

```
  composition.json \
  --output composition.wav
```

The conceptual `svs ...` examples in this section run as the installed `svs` command or `python -m svs ...`, and the implemented composition option is `--input` (TDD 35.2).

### SRS-CLI-004: Voice Listing

The CLI shall support listing available voice profiles.

Conceptual example:

svs voices

# 29. Error Handling Requirements

### SRS-ERR-001: Invalid Notes

Invalid notes shall generate a controlled error.

### SRS-ERR-002: Invalid Duration

A duration less than or equal to zero shall generate a controlled validation error.

### SRS-ERR-003: Unknown Voice

Unknown voice identifiers shall generate a controlled error.

### SRS-ERR-004: Invalid Composition

Invalid composition files shall generate a descriptive error identifying the relevant validation problem where possible.

### SRS-ERR-005: MIDI Device Failure

Failure to access a MIDI device shall not cause the offline rendering subsystem to become unavailable.

# 30. Logging and Observability Requirements

### SRS-LOG-001: Logging

The system shall provide configurable application logging.

### SRS-LOG-002: Error Logging

Errors shall be recorded with sufficient diagnostic information.

Sensitive or unnecessary user content shall not be unnecessarily logged.

### SRS-LOG-003: Debug Mode

The system shall provide a configurable debug logging mode.

### SRS-LOG-004: Health

If a future service interface is implemented, the service shall expose a health status capability.

# 31. Non-Functional Requirements

## SRS-NFR-001: Modularity

The system shall maintain logical separation between:

Input

Musical Processing

Solfège Mapping

Phonetics

Synthesis

Expression

Mixing

Output

## SRS-NFR-002: Extensibility

The architecture shall support adding:

- New voice profiles.
- New Solfège mappings.
- New synthesis algorithms.
- New input adapters.
- New audio output formats.

## SRS-NFR-003: Readability

Python source code shall use clear naming and maintainable module organization.

## SRS-NFR-004: Type Safety

Public Python interfaces should use type annotations.

## SRS-NFR-005: Documentation

Public APIs shall be documented.

# 32. Performance Requirements

### SRS-PERF-001: Default Sample Rate

The system shall support 44.1 kHz as a default configuration.

### SRS-PERF-002: Polyphony

The MVP shall target at least four simultaneous voice instances under supported reference hardware.

### SRS-PERF-003: Real-Time Latency

The target end-to-end synthesis response latency should be less than:

50 milliseconds

when supported by host hardware and audio buffer configuration.

This target excludes unavoidable physical device latency.

Release: Future, post-MVP. The 50 ms target is non-binding for the MVP and applies once real-time processing is implemented (SRS-CORE-004).

### SRS-PERF-004: Offline Rendering

Offline rendering shall not be constrained by real-time playback requirements.

# 33. Reliability Requirements

### SRS-REL-001: Controlled Failure

Invalid user input shall not result in uncontrolled application termination.

### SRS-REL-002: Audio Isolation

Failure of one invalid composition event should be reported without corrupting unrelated successfully generated output where recovery is possible.

### SRS-REL-003: Deterministic Mode

A deterministic synthesis mode shall be supported for testing and repeatable offline generation.

# 34. Maintainability Requirements

### SRS-MAINT-001: Separation of Concerns

Each major subsystem shall have defined responsibilities.

### SRS-MAINT-002: Configuration

Voice profiles and non-core synthesis parameters should be externally configurable.

### SRS-MAINT-003: Automated Testing

Core functionality shall have automated tests.

### SRS-MAINT-004: Versioning

The system shall use source control and versioned releases.

# 35. Portability Requirements

### SRS-PORT-001: Operating Systems

The core offline processing functionality shall be designed for:

Linux

macOS

Windows

### SRS-PORT-002: Audio Abstraction

Platform-specific audio behavior shall be isolated behind an audio abstraction layer where practical.

# 36. Security Requirements

### SRS-SEC-001: Local Processing

Core synthesis shall not require transmission of musical or audio data to an external service.

### SRS-SEC-002: Input Validation

External inputs shall be validated before processing.

### SRS-SEC-003: File Safety

Composition file parsing shall not execute embedded arbitrary code.

### SRS-SEC-004: Service Security

If a network API is implemented, authentication and authorization requirements shall be defined before production deployment.

# 37. Testability Requirements

### SRS-TEST-001: Unit Tests

The following shall have unit tests:

- MIDI-to-frequency conversion.
- Note-name resolution.
- Solfège mapping.
- Phonetic decomposition.
- Voice range validation.
- ADSR generation.
- Vibrato generation.
- Composition validation.

### SRS-TEST-002: Integration Tests

Integration tests shall verify:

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

Synthesis

```
 ↓
```

Audio Buffer

### SRS-TEST-003: End-to-End Tests

End-to-end tests shall verify:

Composition

```
 ↓
```

Validation

```
 ↓
```

Rendering

```
 ↓
```

WAV File

# 38. Verification and Validation Requirements

Each requirement shall be verified using one or more of:

| Method | Description |
|---|---|
| Inspection | Review implementation or configuration |
| Analysis | Mathematical or technical analysis |
| Demonstration | Execute feature and observe result |
| Test | Automated or manual test |

Critical synthesis requirements shall be validated with automated tests where practical.

Audio quality requirements may require both:

- Automated signal analysis.
- Human listening evaluation.

# 39. Requirements Traceability

| PRD Area | SRS Coverage |
|---|---|
| Note Input | SRS-FR-001 through SRS-FR-003 |
| Fixed Do | SRS-SOL-001 through SRS-SOL-003 |
| Chromatic Support | SRS-SOL-004 |
| Movable Do | SRS-SOL-005 |
| Pitch Processing | SRS-NOTE-001 through SRS-NOTE-005 |
| Vocal Synthesis | SRS-SYN-001 through SRS-SYN-005 |
| Phonetics | SRS-PHON-001 through SRS-PHON-004 |
| Voice Profiles | SRS-VOICE-001 through SRS-VOICE-005 |
| Expression | SRS-EXP-001 through SRS-EXP-005 |
| MIDI | SRS-MIDI-001 through SRS-MIDI-007 |
| Composition | SRS-COMP-001 through SRS-COMP-006 |
| Audio | SRS-AUDIO-001 through SRS-AUDIO-006 |
| Choir | SRS-CHOIR-001 through SRS-CHOIR-005 |
| API | SRS-API-001 through SRS-API-005 |
| CLI | SRS-CLI-001 through SRS-CLI-004 |
| Errors | SRS-ERR-001 through SRS-ERR-005 |
| Logging | SRS-LOG-001 through SRS-LOG-004 |
| Performance | SRS-PERF-001 through SRS-PERF-004 |
| Security | SRS-SEC-001 through SRS-SEC-004 |
| Testing | SRS-TEST-001 through SRS-TEST-003 |

# 40. Acceptance Criteria

The initial release shall be considered functionally complete when the following criteria are satisfied.

## AC-001: Note Processing

Given MIDI note `60`, the system shall:

- Validate the note.
- Resolve it as `C4`.
- Calculate approximately `261.625565 Hz`.
- Map it to `Do` in Fixed Do mode.

## AC-002: Primary Solfège Support

The system shall synthesize all of:

Do

Re

Mi

Fa

Sol

La

Ti

## AC-003: Voice Selection

The user shall be able to select:

Soprano

Alto

Tenor

Bass

## AC-004: Audio Output

A valid note event shall produce an audio buffer.

## AC-005: WAV Rendering

A valid composition shall successfully render to a WAV file.

## AC-006: Choir

The system shall synthesize and mix at least four simultaneous voice instances.

## AC-007: MIDI

The system shall process supported MIDI Note On and Note Off events.

## AC-008: API

The system shall provide documented Python interfaces for core synthesis operations.

## AC-009: CLI

The system shall provide a working CLI for:

- Single-note synthesis.
- Composition rendering.
- Voice listing.

## AC-010: Testing

The required core modules shall have automated tests.

# 41. Future Requirements

Future releases may add:

## FR-FUTURE-001: Movable Do

Support tonic-relative Solfège mapping.

## FR-FUTURE-002: Chromatic Solfège

Support configurable chromatic syllables.

## FR-FUTURE-003: Advanced MIDI

Support:

- Pitch bend.
- Modulation.
- Sustain.
- Expression controls.

## FR-FUTURE-004: BLE MIDI

Support Bluetooth Low Energy MIDI devices.

## FR-FUTURE-005: Neural Vocal Synthesis

Support interchangeable neural vocal synthesis backends.

## FR-FUTURE-006: Advanced Choir Modeling

Support:

- Humanized timing.
- Pitch variation.
- Independent vocal identities.
- Spatial placement.

## FR-FUTURE-007: REST API

Expose synthesis functionality as a network service.

## FR-FUTURE-008: GUI

Provide a graphical user interface for composition and performance.

## FR-FUTURE-009: Single-Board Computer Deployment (Class A)

Run SVS headless on Linux single-board computers such as the Raspberry Pi Zero 2 W, Radxa Zero 3W and MangoPi MQ-Pro. Candidate requirements (Future, not approved, no verification yet):

- SRS-EMB-001: The SVS Python package shall install and run on each supported board's Linux distribution, with the supported Python and NumPy versions recorded per board.
- SRS-EMB-002: A deployment resource profile shall let the maximum sample rate, frames per event, polyphony and harmonic count be set lower than the desktop defaults of the Canonical Definitions. A profile shall never raise those limits.
- SRS-EMB-003: SVS shall support an optional float32 processing mode; results shall stay within a tolerance to be defined of the float64 reference.
- SRS-EMB-004: SVS shall render WAV output on-device and, where the board and audio backend permit, play it through USB, I2S or on-board audio.
- SRS-EMB-005: SVS shall operate without a display or GUI (CLI and MIDI input only).
- SRS-EMB-006: Render time and peak memory shall be measured and documented per board against stated targets.

## FR-FUTURE-010: Microcontroller Port (Class B)

Provide a reduced-feature SVS firmware for microcontroller boards such as the Arduino Nano ESP32. This is a separate implementation, not the Python package. Candidate requirements (Future, not approved):

- SRS-EMB-007: A feasibility study shall establish memory, CPU and audio-output limits before a requirement set is written.
- SRS-EMB-008: Any port shall reproduce Canonical Definitions values (frequencies, syllable mapping, formant tables, ADSR and vibrato formulas) and shall be checked against reference vectors generated by the Python implementation.

# Appendix A: Example Data Models

## Musical Note

```
@dataclass
class MusicalNote:
    midi_number: int
    note_name: str
    octave: int
    frequency: float
    pitch_class: str
```

## Singing Event

```
@dataclass
class SingingEvent:
    event_id: str
    midi_note: int
    frequency: float
    solfege: str
    duration_ms: float
    velocity: int
    voice_id: str
```

## Voice Profile

```
@dataclass
class VoiceProfile:
    voice_id: str
    name: str
    minimum_frequency: float
    maximum_frequency: float
    vibrato_rate: float
    vibrato_depth: float
    breathiness: float
    brightness: float
    attack_seconds: float
    decay_ms: float
    sustain_level: float
    release_seconds: float
    reverb_amount: float
```

# Appendix B: Example Composition

```
{
  "composition_id": "example-scale",
  "tempo": 120,
  "mapping_mode": "fixed_do",
  "voices": [
    {
      "voice_id": "alto",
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
        },
        {
          "note": "E4",
          "duration_ms": 500,
          "velocity": 100
        }
      ]
    }
  ]
}
```

Expected mapping:

```
C4 → Do
D4 → Re
E4 → Mi
```

# Appendix C: Example Processing Flows

## Single Note

Input: C4

```
   ↓
```

Validate

```
   ↓
```

Resolve MIDI 60

```
   ↓
```

Calculate 261.625565 Hz

```
   ↓
```

Fixed Do Mapping

```
   ↓
```

Do

```
   ↓
```

Phonetic Decomposition

```
   ↓
```

d + o

```
   ↓
```

Generate Vocal Source

```
   ↓
```

Apply Formants

```
   ↓
```

Apply ADSR

```
   ↓
```

Apply Vibrato

```
   ↓
```

Output Audio

## MIDI Performance

MIDI Controller

```
       ↓
```

Note On

```
       ↓
```

Normalize MIDI Event

```
       ↓
```

Create Musical Event

```
       ↓
```

Resolve Solfège

```
       ↓
```

Select Voice

```
       ↓
```

Begin Synthesis

```
       ↓
```

Audio Playback

```
       ↓
```

Note Off

```
       ↓
```

Release Envelope

```
       ↓
```

Voice Ends

## Choir Rendering

Composition

```
     │
     ├──── Soprano Events
     │
     ├──── Alto Events
     │
     ├──── Tenor Events
     │
     └──── Bass Events
             │
             ▼
       Individual Synthesis
             │
             ▼
         Voice Mixing
             │
             ▼
       Stereo Processing
             │
             ▼
         WAV Output
```

# Conclusion

This Software Requirements Specification defines the functional, technical, interface, quality, security, performance, and validation requirements for the **Solfège Voice Synthesizer (SVS)**.

The system is centered on the following defining transformation:

Musical Note

```
      ↓
```

Pitch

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

Vocal Synthesis

```
      ↓
```

Expression

```
      ↓
```

Audio

The requirements establish a modular Python-based architecture capable of beginning with deterministic DSP-oriented Solfège vocal generation while supporting future expansion into more sophisticated real-time, expressive, polyphonic, and potentially neural synthesis technologies. The next recommended artifact is a **Software Architecture Document (SAD)**that defines the system components, module boundaries, data flows, interfaces, technology selections, deployment architecture, and detailed architectural decisions.

End of Document
