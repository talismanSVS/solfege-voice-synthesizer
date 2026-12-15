# Quality Assurance Test Plan and Test Case Suite

## Solfège Voice Synthesizer (SVS)

| Document Attribute | Value |
|---|---|
| Document Title | Quality Assurance Test Plan and Test Case Suite |
| System Name | Solfège Voice Synthesizer (SVS) |
| Abbreviation | SVS |
| Document Type | QA Test Plan and Test Case Suite |
| Version | 1.1 |
| Revision History | v1.0 – initial draft (date not recorded). v1.1 – 2026-12-05 – consistency revision (traceability, canonical definitions, real-time scope, missing values, editorial cleanup). Author: TBD. |
| Status | Draft |
| Primary Implementation Language | Python |
| Initial Rendering Mode | Offline Audio Rendering |
| Primary Audio Output | WAV |
| Testing Framework | pytest-compatible automated testing |
| Intended Audience | Software Engineers, QA Engineers, Test Engineers, Technical Leads, Product Owners, and Project Stakeholders |

# 1. Introduction

## 1.1 Purpose

This document defines the comprehensive Quality Assurance (QA) Test Plan and Test Case Suite for the Solfège Voice Synthesizer (SVS).

The purpose of this document is to establish a structured approach for verifying and validating the functional correctness, audio quality, performance, reliability, maintainability, and extensibility of the SVS application.

The document defines:

- Testing objectives and quality goals.
- Scope of testing.
- Testing methodologies and strategies.
- Test environments and supporting tools.
- Test data and configuration requirements.
- Entry and exit criteria.
- Test execution procedures.
- Functional and non-functional test cases.
- Audio synthesis verification procedures.
- Integration and end-to-end test scenarios.
- Regression testing procedures.
- Performance and reliability testing.
- Defect management and reporting.
- Quality metrics and release acceptance criteria.

The test cases are intended to support both manual and automated execution.

This document establishes the initial QA baseline for SVS.

## 1.2 System Overview

The Solfège Voice Synthesizer (SVS) is a Python-based application that synthesizes digital vocal sounds from musical note input.

Unlike conventional text-to-speech or singing synthesis systems that use written lyrics, SVS maps musical notes to Solfège syllables and generates vocal-like audio representations of those syllables.

The initial Fixed-Do mapping is:

| Musical Note | Solfège Syllable |
|---|---|
| C | Do |
| D | Re |
| E | Mi |
| F | Fa |
| G | Sol |
| A | La |
| B | Ti |

Octave changes affect pitch but do not change the Solfège syllable under the initial Fixed-Do mapping.

For example:

| Musical Input | Expected Solfège Output |
|---|---|
| C4 | Do |
| D4 | Re |
| E4 | Mi |
| F4 | Fa |
| G4 | Sol |
| A4 | La |
| B4 | Ti |
| C5 | Do |

The system converts the selected Solfège syllable into phonetic components, generates a vocal source, applies harmonic and formant processing, and produces a rendered audio buffer.

## 1.3 System Processing Pipeline

The principal processing pipeline is:

- Musical Input
- Input Validation
- Musical Note Normalization
- Pitch and Frequency Resolution
- Solfège Mapping
- Phonetic Resolution
- Voice Profile Resolution
- Vocal Source Generation
- Harmonic Processing
- Formant Processing
- Envelope Processing
- Expressive DSP Processing
- Audio Effects
- Voice and Track Mixing
- Master Audio Buffer Generation
- WAV Export or Playback

Testing must verify both individual processing stages and the complete processing pipeline.

## 1.4 Intended Test Audience

This document is intended for:

- QA engineers responsible for test planning and execution.
- Software engineers responsible for implementing automated tests.
- Audio and DSP engineers responsible for synthesis quality.
- Technical leads responsible for technical verification.
- Product owners responsible for acceptance criteria.
- Release managers responsible for release readiness.

# 2. Testing Objectives

## 2.1 Primary Objectives

The primary testing objectives are to verify that:

- Musical note input is correctly parsed and validated.
- MIDI note numbers are correctly converted into frequencies.
- Fixed-Do Solfège mapping produces the correct syllable for every supported pitch class.
- Octave changes preserve the appropriate Solfège syllable.
- Solfège syllables are correctly decomposed into phonetic components.
- Voice profiles are loaded, validated, and applied correctly.
- Vocal source generation produces valid audio signals.
- Harmonic generation produces the expected fundamental and harmonic content.
- Formant processing produces distinguishable vowel characteristics.
- ADSR envelope processing behaves correctly.
- Vibrato processing applies the configured modulation.
- Breathiness processing introduces controlled noise without invalidating the signal.
- Audio effects are applied according to configuration.
- Multiple notes and tracks can be rendered and mixed.
- Composition timing is preserved during rendering.
- WAV output conforms to the selected audio configuration.
- Invalid input produces controlled and meaningful errors.
- Rendering is deterministic when deterministic operation is configured.
- The system meets its defined performance and reliability targets.
- The architecture remains extensible for future synthesis engines and Solfège mapping strategies.

## 2.2 Quality Goals

| Quality Attribute | Goal |
|---|---|
| Functional correctness | All implemented functional requirements operate as specified. |
| Musical correctness | Note-to-frequency and note-to-Solfège conversions are accurate. |
| Phonetic correctness | Syllables resolve to their intended phonetic components. |
| Audio integrity | Generated audio contains valid, finite sample data. |
| Audio quality | Generated audio exhibits expected pitch, envelope, harmonic, and formant characteristics. |
| Reliability | Errors and invalid configurations are handled predictably. |
| Performance | Rendering completes within established performance budgets. |
| Maintainability | Modules remain independently testable. |
| Extensibility | New mappers, synthesis engines, voices, and effects can be introduced through defined interfaces. |
| Portability | The application operates across supported Python environments. |
| Reproducibility | Identical inputs and deterministic configurations produce reproducible results. |

## 2.3 Testing Philosophy

Testing will follow a layered approach:

- Verify individual components before integrating them.
- Validate musical and phonetic correctness independently of audio rendering.
- Validate DSP components using measurable signal characteristics.
- Validate complete rendering workflows through integration and end-to-end testing.
- Use automated regression testing for repeatable verification.
- Use listening evaluations to complement numerical audio analysis.
- Apply negative and boundary testing to all input-facing components.
- Treat audio correctness as a first-class quality requirement.

# 3. Scope of Testing

## 3.1 In-Scope Components

The following components are included in the initial QA scope.

| Component | Testing Coverage |
|---|---|
| Note Parser | Note-name parsing, octave parsing, MIDI normalization, invalid note handling |
| Frequency Resolver | MIDI-to-frequency conversion, reference tuning, pitch accuracy |
| Solfège Mapper | Fixed-Do mapping, octave independence, mapping validation |
| Phonetic Resolver | Syllable decomposition, phoneme sequencing, phonetic configuration |
| Voice Registry | Voice registration, loading, lookup, validation |
| Voice Range Validator | Supported pitch range, boundary handling, range errors |
| Audio Buffer | Sample integrity, dimensions, sample rate, duration, peak, RMS |
| Oscillator | Frequency, amplitude, phase, waveform integrity |
| Harmonic Generator | Harmonic generation, harmonic amplitudes, signal integrity |
| Vocal Synthesis Engine | Source generation and integrated vocal rendering |
| Formant Processor | Vowel characteristics and formant configuration |
| Envelope Generator | Attack, decay, sustain, release |
| Vibrato Processor | Modulation rate, depth, delay, enable/disable |
| Breathiness Processor | Noise generation and signal blending |
| Audio Effects | Reverb and configured effects |
| Mixer | Track combination, timing, clipping, stereo handling |
| Composition Parser | JSON parsing and composition validation |
| Composition Scheduler | Event timing, overlap, sequencing |
| Offline Renderer | Complete composition rendering |
| WavOutputAdapter | File generation, metadata, format validation |
| CLI | Command parsing, execution, validation, error reporting |
| Configuration | Defaults, file configuration, environment overrides |
| Logging and Exceptions | Diagnostic messages and controlled error handling |

## 3.2 Out-of-Scope Features

The following capabilities are future extensions unless they are explicitly implemented in the current release:

- Real-time MIDI playback.
- Real-time audio device rendering.
- Real-time requirements SRS-CORE-004 and SRS-PERF-003 are Future (post-MVP) and have no MVP test cases.
- Neural vocal synthesis.
- Sample-based vocal synthesis.
- Full lyric-based text-to-speech.
- Movable-Do Solfège.
- Advanced chromatic Solfège mapping.
- GUI or web-based composition editor.
- REST and WebSocket services.
- Cloud-based rendering infrastructure.
- Distributed synthesis.
- Advanced choir humanization.
- Automatic musical composition generation.

Out-of-scope capabilities may be included in future test plans when their implementation is approved.

## 3.3 Testing Boundaries

Testing will distinguish between:

- **Component testing:** Individual classes and modules.
- **Integration testing:** Interactions between related components.
- **System testing:** Complete SVS workflows.
- **Acceptance testing:** Verification against product requirements.
- **Audio quality testing:** Measurable and perceptual verification of generated audio.

# 4. Reference Architecture and Test Coverage

## 4.1 Architectural Layers

The system architecture identifies the following layers:

| Architectural Layer | Primary Test Focus |
|---|---|
| External Interface Layer | CLI, Python API, input validation |
| Application Layer | Synthesis service, rendering service |
| Domain Layer | Notes, events, tracks, compositions |
| Musical and Phonetic Layer | Pitch resolution, Solfège mapping, phonetic resolution |
| Synthesis Layer | Vocal source, oscillators, harmonics |
| DSP Layer | Formants, ADSR, vibrato, breathiness, effects |
| Audio Infrastructure Layer | Buffers, mixing, WAV export, playback infrastructure |

## 4.2 Processing Pipeline Verification

Each pipeline stage must be independently verifiable.

| Pipeline Stage | Expected Result | Primary Test Category |
|---|---|---|
| Musical Input | Valid note or composition received | Functional |
| Input Validation | Validated input or controlled error | Negative |
| Note Normalization | Canonical note representation | Unit |
| Frequency Resolution | Correct frequency | Mathematical |
| Solfège Mapping | Correct syllable | Functional |
| Phonetic Resolution | Correct phonetic sequence | Functional |
| Voice Resolution | Valid voice profile | Integration |
| Vocal Source Generation | Valid source signal | DSP |
| Harmonic Processing | Expected harmonic structure | DSP |
| Formant Processing | Configured vowel characteristics | Audio quality |
| Envelope Processing | Correct ADSR behavior | DSP |
| Expressive Processing | Configured modulation and noise | DSP |
| Effects | Correct effect application | DSP |
| Mixing | Correct combined signal | Integration |
| Master Buffer | Valid final audio data | Audio integrity |
| WAV Output | Valid audio file | End-to-end |

## 4.3 Traceability

Every test case should map to one or more requirements in the SVS Requirements Traceability Matrix.

The identifiers in this document are test identifiers, not replacements for the requirement identifiers defined in the RTM.

The project QA repository should maintain a traceability relationship:

```
Requirement ID → Test Case ID → Test Execution Result → Defect ID
```

# 5. Test Strategy

## 5.1 Testing Levels

### 5.1.1 Unit Testing

Unit testing verifies individual modules and classes without relying on the complete application.

Primary targets:

- NoteParser
- FrequencyResolver
- SolfegeMapper
- PhoneticResolver
- VoiceRegistry
- VoiceRangeValidator
- Oscillator
- HarmonicGenerator
- EnvelopeGenerator
- FormantProcessor
- VibratoProcessor
- BreathinessProcessor
- AudioBuffer
- Mixer
- CompositionParser

Unit tests should use controlled input values and isolated dependencies.

### 5.1.2 Integration Testing

Integration testing verifies that related components communicate and exchange data correctly.

Examples:

- NoteParser → FrequencyResolver
- FrequencyResolver → SolfegeMapper
- SolfegeMapper → PhoneticResolver
- PhoneticResolver → VocalSynthesisEngine
- VoiceRegistry → VoiceRangeValidator
- VocalSynthesisEngine → DSP processors
- DSP processors → AudioBuffer
- CompositionParser → CompositionScheduler
- CompositionScheduler → OfflineRenderer
- OfflineRenderer → WavOutputAdapter

### 5.1.3 System Testing

System testing verifies complete application workflows.

Examples:

- Synthesize a single note.
- Render a Solfège scale.
- Render a multi-note composition.
- Render multiple simultaneous tracks.
- Export the result to WAV.
- Execute commands through the CLI.
- Load a custom voice profile and render audio.

### 5.1.4 Acceptance Testing

Acceptance testing verifies that the implemented system satisfies the intended product behavior.

The initial acceptance baseline includes:

- Correct Fixed-Do mapping.
- Correct note-to-frequency conversion.
- Valid phonetic resolution.
- Successful vocal synthesis.
- Configurable voice characteristics.
- Valid ADSR behavior.
- Configurable vibrato and breathiness.
- Valid audio mixing.
- Successful JSON composition rendering.
- Valid WAV export.
- Controlled handling of invalid inputs.

### 5.1.5 Regression Testing

Regression testing verifies that changes do not break previously validated behavior.

Regression tests should cover:

- Musical note parsing.
- Frequency conversion.
- Solfège mapping.
- Phonetic resolution.
- Audio generation.
- DSP processing.
- Voice profile loading.
- Composition timing.
- Mixing.
- WAV export.
- CLI behavior.

# 6. Test Methodologies

## 6.1 Black-Box Testing

Black-box testing verifies observable behavior without depending on implementation details.

Examples:

- Input C4 and verify that the resulting Solfège syllable is Do.
- Submit an invalid note and verify a controlled validation error.
- Render a composition and verify the resulting WAV file.

## 6.2 White-Box Testing

White-box testing verifies internal implementation behavior.

Examples:

- Verify the frequency calculation formula.
- Verify harmonic amplitude calculations.
- Verify ADSR state transitions.
- Verify buffer indexing and sample generation.
- Verify mixer summation and normalization logic.

## 6.3 Boundary Value Analysis

Boundary testing should be applied to:

- MIDI note values: 0 and 127.
- MIDI velocity: 0 and 127.
- Voice frequency ranges.
- ADSR values.
- Vibrato depth and rate.
- Breathiness values.
- Audio buffer dimensions.
- Composition start times and durations.
- Sample rate and channel configuration.

## 6.4 Equivalence Partitioning

Inputs should be divided into valid and invalid classes.

Examples:

| Input | Valid Class | Invalid Class |
|---|---|---|
| Musical note | C4, A4, G#3 | H4, C, C##4 |
| MIDI note | Integer 0–127 | Negative or greater than 127 |
| Velocity | Integer 0–127 | Negative or greater than 127 |
| Breathiness | 0.0–1.0 | Less than 0 or greater than 1 |
| Sustain level | 0.0–1.0 | Less than 0 or greater than 1 |
| Duration | Positive finite value | Zero, negative, NaN, infinity |

## 6.5 Exploratory Testing

Exploratory testing should investigate:

- Unusual note sequences.
- Rapid changes in pitch.
- Large pitch intervals.
- Overlapping notes.
- Extreme voice settings.
- Very short and very long notes.
- High polyphony.
- Repeated rendering.
- Unexpected configuration combinations.
- Audio artifacts and audible discontinuities.

## 6.6 Audio-Oriented Testing

Audio testing combines numerical signal analysis with listening evaluation.

Numerical tests should verify:

- Sample rate.
- Channel count.
- Sample count.
- Duration.
- Peak amplitude.
- RMS amplitude.
- Frequency and pitch.
- Harmonic content.
- Envelope behavior.
- Signal integrity.
- Clipping.
- Silence where silence is expected.

Listening tests should evaluate:

- Whether generated notes are audible.
- Whether pitch changes are perceptible.
- Whether vowels are distinguishable.
- Whether syllable transitions are understandable.
- Whether the output contains clicks, pops, or unwanted noise.
- Whether effects are appropriate for the selected profile.

# 7. Test Environment

## 7.1 Software Environment

The initial test environment should include:

| Component | Requirement |
|---|---|
| Programming Language | Python |
| Package Management | pyproject.toml-compatible environment |
| Test Framework | pytest-compatible |
| Numerical Processing | NumPy or equivalent numerical array library |
| Serialization | JSON |
| Audio Output | WAV |
| Logging | Python logging |
| Version Control | Git |
| CI/CD | Automated build and test pipeline |
| Static Analysis | Python formatter, linter, and type checker |

Specific tool versions should be pinned in the project dependency configuration and recorded in test execution reports.

## 7.2 Supported Operating Systems

The portability test matrix should include the operating systems designated for release support.

Recommended initial environments:

- Windows.
- macOS.
- Ubuntu Linux.
- Debian Linux.

Testing on a platform should not be interpreted as a guarantee of support unless that platform is included in the project's approved support matrix.

## 7.3 Audio Test Configuration

Recommended baseline audio settings:

| Parameter | Baseline |
|---|---|
| Sample Rate | 44,100 Hz (valid range 1 to 192,000 Hz; a higher value raises `AudioError`). Maximum event or buffer length: 2^25 (33,554,432) frames; a longer request is rejected before allocation (`InvalidDurationError` for generators, `AudioError` for `AudioBuffer` and `FormantProcessor`) |
| Output Format | WAV |
| Channels | Mono for individual voice tests; configurable for final output |
| Bit Depth | Configurable; default 16-bit PCM |
| Reference Tuning | A4 = 440 Hz |
| Frequency Calculation | Equal-tempered MIDI frequency formula |
| Floating-Point Tolerance | Formula comparisons: relative 1e-9. Formant peak location (a test-analysis tolerance for TC-FORM-001, not a filter-accuracy requirement): the response maximum within 8 percent of each configured formant, and a local maximum of the response. Synthesized audio samples (bounded by ±1): absolute 1e-9, because relative error is meaningless near zero crossings. Six-decimal reference values (e.g. 261.625565 Hz): absolute 1e-6 Hz. Rounded table values (section 8.1): absolute 5e-4 Hz. WAV export: round trip within 0.5 / full scale plus 1e-12 (16-bit and 24-bit codes round-trip exactly). Mixer: exact sums, gains and pan-law values absolute 1e-12; normalized peak equals 1.0 absolute 1e-9. Reverb: exact blend relations absolute 1e-12, wet peak equals input peak and time-shift equality absolute 1e-9, and decay time (T30 estimate from the impulse response) within 15 percent of the configured decay (a test-analysis tolerance, not a reverb-accuracy requirement). Breathiness: exact blend relations absolute 1e-12, noise peak equals input peak absolute 1e-9, and at least 99.9 percent of noise energy inside the aspiration band `[min(1000, high / 2), high]` Hz with `high = min(8000, sample_rate / 2)` |
| Rendering Mode | Offline |
| Sample Representation | Floating-point during internal processing |

Additional sample rates, including 48 kHz and 96 kHz, may be included in extended compatibility testing.

## 7.4 Test Environment Separation

The following environments are recommended:

| Environment | Purpose |
|---|---|
| Development | Unit tests and developer verification |
| Integration | Component interaction testing |
| QA | Full functional and regression testing |
| Performance | Load and rendering performance tests |
| Release Candidate | Final release verification |
| Production | Operational monitoring and defect reproduction |

## 7.5 Test Environment Controls

The QA environment should control:

- Python version.
- Dependency versions.
- Operating system.
- Audio sample rate.
- Voice profile configuration.
- Solfège mapping configuration.
- Random seeds where applicable.
- Audio effect settings.
- Rendering parameters.
- Output directory permissions.

# 8. Test Data Management

## 8.1 Musical Note Test Data

The following notes should be used as baseline test data.

| Note | MIDI Number | Approximate Frequency | Expected Syllable |
|---|---|---|---|
| C4 | 60 | 261.626 Hz | Do |
| D4 | 62 | 293.665 Hz | Re |
| E4 | 64 | 329.628 Hz | Mi |
| F4 | 65 | 349.228 Hz | Fa |
| G4 | 67 | 391.995 Hz | Sol |
| A4 | 69 | 440.000 Hz | La |
| B4 | 71 | 493.883 Hz | Ti |
| C5 | 72 | 523.251 Hz | Do |

The frequencies are reference values for the standard equal-tempered scale with A4 tuned to 440 Hz.

## 8.2 Solfège Test Data

The initial Fixed-Do mapping must be validated against all seven natural pitch classes.

| Pitch Class | Expected Syllable |
|---|---|
| C | Do |
| D | Re |
| E | Mi |
| F | Fa |
| G | Sol |
| A | La |
| B | Ti |

Accidental and chromatic-note behavior must follow the implemented mapping specification. If chromatic mapping has not been implemented, tests should verify the documented unsupported-input behavior rather than assume a mapping.

## 8.3 Phonetic Test Data

The initial phonetic decomposition is:

| Syllable | Phonetic Components |
|---|---|
| Do | d + o |
| Re | r + e |
| Mi | m + i |
| Fa | f + a |
| Sol | s + o + l |
| La | l + a |
| Ti | t + i |

The initial vowel set includes:

- a
- e
- i
- o

Consonant and vowel sequencing must be verified independently from the audio-generation implementation.

## 8.4 Composition Test Data

A baseline composition should include:

- Title: Ascending Solfège
- Tempo: 120 BPM
- One track.
- Voice: Alto.
- Eight sequential notes.
- One-second event durations.
- Velocity: 0.8.

Example:

```
{
  "title": "Ascending Solfège",
  "tempo_bpm": 120,
  "tracks": [
    {
      "track_id": "alto",
      "voice": "alto",
      "events": [
        {"note": "C4", "start": 0.0, "duration": 1.0, "velocity": 0.8},
        {"note": "D4", "start": 1.0, "duration": 1.0, "velocity": 0.8},
        {"note": "E4", "start": 2.0, "duration": 1.0, "velocity": 0.8},
        {"note": "F4", "start": 3.0, "duration": 1.0, "velocity": 0.8},
        {"note": "G4", "start": 4.0, "duration": 1.0, "velocity": 0.8},
        {"note": "A4", "start": 5.0, "duration": 1.0, "velocity": 0.8},
        {"note": "B4", "start": 6.0, "duration": 1.0, "velocity": 0.8},
        {"note": "C5", "start": 7.0, "duration": 1.0, "velocity": 0.8}
      ]
    }
  ]
}
```

This composition is a standard end-to-end test fixture.

## 8.5 Test Data Rules

- Test fixtures should be version controlled.
- Test outputs should be isolated from production data.
- Randomized tests should use recorded seeds.
- Golden audio fixtures should include metadata and generation settings.
- Test cases should not depend on undocumented local configuration.
- Generated test artifacts should be retained when required for defect analysis.

# 9. Test Execution Procedures

## 9.1 Standard Test Case Structure

Each test case contains:

| Field | Description |
|---|---|
| Test Case ID | Unique test identifier |
| Test Title | Descriptive test name |
| Requirement Mapping | Related RTM requirement IDs |
| Test Category | Unit, integration, system, audio, performance, or other |
| Priority | Critical, High, Medium, or Low |
| Preconditions | Conditions required before execution |
| Test Data | Input values and fixtures |
| Test Steps | Ordered execution instructions |
| Expected Results | Required observable outcome |
| Actual Results | Results recorded during execution |
| Status | Not Run, Pass, Fail, Blocked, or Not Applicable |
| Defect ID | Associated defect, if applicable |
| Automation | Manual, Automated, or Hybrid |

Requirement mappings should be completed against the approved RTM identifiers during test implementation.

## 9.2 Test Case Priority

| Priority | Definition |
|---|---|
| Critical | Failure prevents core synthesis or produces invalid output. |
| High | Failure affects a major feature or important quality requirement. |
| Medium | Failure affects a secondary feature or limited configuration. |
| Low | Failure has limited functional or operational impact. |

## 9.3 Execution Status

| Status | Definition |
|---|---|
| Not Run | Test has not been executed. |
| Pass | Actual result satisfies expected result. |
| Fail | Actual result does not satisfy expected result. |
| Blocked | Test cannot be completed due to an unresolved dependency. |
| Not Applicable | Test is outside the current release scope. |

## 9.4 Test Execution Record

Each execution should record:

- Test Case ID.
- Build or release version.
- Execution date.
- Tester.
- Operating system.
- Python version.
- Dependency versions.
- Configuration profile.
- Test result.
- Actual output.
- Defect reference.
- Relevant logs or audio artifacts.

# 10. Functional Test Case Suite

## 10.1 Musical Note Parsing and Validation

### TC-NOTE-001 — Parse Valid Musical Note

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Unit |
| Component | NoteParser |
| Requirement(s) Covered | SRS-FR-001, SRS-FR-002 |
| Automation | Automated |

**Preconditions**

- NoteParser is initialized.
- Standard musical note notation is enabled.

**Test Data**

C4

D4

E4

A4

C5

**Steps**

- Submit C4 to the note parser.
- Capture the resulting MusicalNote object.
- Verify the note name.
- Verify the pitch class.
- Verify the octave.
- Repeat for the remaining inputs.

**Expected Results**

- Every valid note is parsed successfully.
- The note name, pitch class, and octave are correct.
- The resulting object contains valid normalized musical information.
- No unexpected exceptions occur.

### TC-NOTE-002 — Reject Invalid Musical Note

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Negative |
| Component | NoteParser |
| Requirement(s) Covered | SRS-FR-002, SRS-ERR-001 |
| Automation | Automated |

**Test Data**

H4

X3

C##

**Steps**

- Submit each invalid note.
- Capture the result.
- Verify that invalid input is rejected.

**Expected Results**

- Invalid notes are not silently converted.
- A documented validation exception is raised.
- Error information identifies the invalid input.
- The application remains operational.

### TC-NOTE-003 — Parse Lowest MIDI Boundary

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Boundary |
| Component | NoteParser |
| Requirement(s) Covered | SRS-NOTE-001 |

**Steps**

- Submit MIDI note number 0.
- Verify that the note is accepted by the MIDI-domain parser.
- Verify normalized note information.

**Expected Results**

- MIDI value 0 is accepted.
- The resulting pitch representation is internally consistent.
- No invalid indexing or conversion occurs.

### TC-NOTE-004 — Parse Highest MIDI Boundary

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Boundary |
| Component | NoteParser |
| Requirement(s) Covered | SRS-NOTE-001 |

**Steps**

- Submit MIDI note number 127.
- Verify that the note is accepted.
- Verify the resulting pitch information.

**Expected Results**

- MIDI value 127 is accepted.
- The resulting note representation is valid.

### TC-NOTE-005 — Reject MIDI Values Outside Supported Range

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Boundary / Negative |
| Component | NoteParser |
| Requirement(s) Covered | SRS-NOTE-001, SRS-ERR-001 |

**Test Data**

-1

128

**Expected Results**

- Values outside the MIDI range 0–127 are rejected.
- A controlled validation error is returned.

### TC-NOTE-006 — Verify Musical Note Normalization

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Unit |
| Component | NoteParser |
| Requirement(s) Covered | SRS-FR-003, SRS-NOTE-004 |

**Steps**

- Parse several supported note representations.
- Compare the resulting normalized objects.
- Verify consistent pitch-class and octave values.

**Expected Results**

- Equivalent accepted representations normalize consistently.
- Normalization does not change the represented pitch.
- Unsupported aliases are rejected or handled according to the parser specification.

## 10.2 Frequency Resolution

### TC-FREQ-001 — Resolve A4 Reference Frequency

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Unit |
| Component | FrequencyResolver |
| Requirement(s) Covered | SRS-NOTE-002, SRS-NOTE-003 |
| Automation | Automated |

**Test Data**

MIDI note: 69

Reference frequency: 440.0 Hz

**Steps**

- Submit MIDI note 69.
- Resolve its frequency.
- Compare the result with 440 Hz.

**Expected Results**

- Frequency is approximately 440 Hz.
- Numerical tolerance is within the project's defined floating-point tolerance.

### TC-FREQ-002 — Resolve C4 Frequency

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Unit |
| Component | FrequencyResolver |
| Requirement(s) Covered | SRS-NOTE-002, SRS-NOTE-003 |

**Test Data**

MIDI note: 60

Expected frequency: approximately 261.625565 Hz

**Expected Results**

- Frequency is approximately 261.625565 Hz.
- The value is consistent with equal-tempered tuning.

### TC-FREQ-003 — Verify Frequency Formula

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Mathematical |
| Component | FrequencyResolver |
| Requirement(s) Covered | SRS-NOTE-002, SRS-NOTE-003 |

**Steps**

- Resolve frequencies for MIDI notes 60, 69, and 72.
- Independently calculate reference values using:

```
[
f = 440 \times 2^{(m-69)/12}
]
```

- Compare calculated and application values.

**Expected Results**

- The implementation follows the specified formula.
- All results fall within the configured numerical tolerance.

### TC-FREQ-004 — Verify Octave Frequency Relationship

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Mathematical |
| Component | FrequencyResolver |
| Requirement(s) Covered | SRS-NOTE-002, SRS-NOTE-003 |

**Test Data**

C4 = MIDI 60

C5 = MIDI 72

**Expected Results**

- C5 frequency is approximately twice C4 frequency.
- Frequency calculations remain accurate across the octave.

### TC-FREQ-005 — Verify Frequency Resolver Boundary Values

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Boundary |
| Component | FrequencyResolver |
| Requirement(s) Covered | SRS-NOTE-002, SRS-NOTE-003 |

**Steps**

- Resolve MIDI 0.
- Resolve MIDI 127.
- Verify that both results are positive and finite.

**Expected Results**

- Both frequencies are valid positive numbers.
- No NaN or infinity values are produced.

### TC-FREQ-006 — Verify Invalid Frequency Inputs

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | FrequencyResolver |
| Requirement(s) Covered | SRS-NOTE-002, SRS-ERR-001 |

**Steps**

- Submit a negative MIDI number.
- Submit a value greater than 127.
- Submit a non-integer value if the interface requires integer MIDI values.

**Expected Results**

- Invalid input is rejected.
- No invalid frequency is propagated to the synthesis engine.

### TC-FREQ-007 — Verify Configurable Reference Pitch

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Unit |
| Component | FrequencyResolver, NoteParser |
| Requirement(s) Covered | SRS-NOTE-005 |
| Automation | Automated |
| Status | Approved (Product Owner, 2026-12-07) |

**Test Data**

Reference frequencies: 440.0 (default), 415.0, 432.0, 442.0

MIDI notes: 60, 69, 72

**Steps**

- Create a resolver with no argument and confirm A4 = 440 Hz.
- Create a resolver with each configured reference and resolve A4 (MIDI 69).
- Resolve MIDI 60 and 72 and compare with f = r × 2^((n − 69) / 12).
- Parse C4 and A4 with a NoteParser using the configured resolver.

**Expected Results**

- A4 equals the configured reference frequency.
- All results match the formula within the tolerance in section 7.3.
- Octave doubling and the semitone ratio are preserved.
- Note name, pitch class, octave, and MIDI number do not change with the reference.
- The resolver's reference frequency cannot be changed after construction.

### TC-FREQ-008 — Verify Invalid Reference Pitch

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative / Boundary |
| Component | FrequencyResolver |
| Requirement(s) Covered | SRS-NOTE-005 |
| Automation | Automated |
| Status | Approved (Product Owner, 2026-12-07) |

**Test Data**

Accepted: 400.0, 480.0

Rejected: 399.99, 480.01, 0, -440.0, NaN, infinity, "440", None, True

**Expected Results**

- Boundary values 400.0 and 480.0 are accepted.
- Every rejected value raises `ConfigurationError` at construction, and the message identifies the value.
- No resolver with an invalid reference is created.

## 10.3 Solfège Mapping

### TC-SOL-001 — Verify Complete Fixed-Do Mapping

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Functional |
| Component | SolfegeMapper |
| Requirement(s) Covered | SRS-SOL-001 |
| Automation | Automated |

**Test Data**

| Note | Expected |
|---|---|
| C4 | Do |
| D4 | Re |
| E4 | Mi |
| F4 | Fa |
| G4 | Sol |
| A4 | La |
| B4 | Ti |

**Steps**

- Submit each note to the FixedDoMapper.
- Capture the SolfegeResult.
- Compare the returned syllable with the expected value.

**Expected Results**

- Every pitch class maps to the correct Solfège syllable.
- Mapping is consistent with the Fixed-Do specification.
- No pitch class is omitted.

### TC-SOL-002 — Verify Octave Independence

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Functional |
| Component | SolfegeMapper |
| Requirement(s) Covered | SRS-SOL-002 |

**Test Data**

C2, C3, C4, C5, C6

**Steps**

- Submit each note to the mapper.
- Compare the returned syllables.

**Expected Results**

- Every C note maps to Do.
- Octave information does not change the Fixed-Do syllable.
- The original pitch information remains available for synthesis.

### TC-SOL-003 — Verify All Seven Natural Pitch Classes Across Octaves

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Regression |
| Component | SolfegeMapper |
| Requirement(s) Covered | SRS-SOL-001 |

**Steps**

- Generate a test set covering C through B across several octaves.
- Submit each note.
- Verify the pitch-class mapping.

**Expected Results**

- All seven natural pitch classes map consistently across tested octaves.

### TC-SOL-004 — Verify Unsupported Chromatic Mapping Behavior

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | SolfegeMapper |
| Requirement(s) Covered | SRS-SOL-004 |

**Steps**

- Submit supported accidental notes, such as C#4 and Bb4.
- Observe mapper behavior.

**Expected Results**

- Behavior follows the approved initial mapping specification.
- Unsupported chromatic notes are rejected or handled by an explicitly configured rule.
- The system does not silently assign an incorrect natural-note syllable.

### TC-SOL-005 — Verify Mapper Interface Contract

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Architecture |
| Component | SolfegeMapper |
| Requirement(s) Covered | SRS-SOL-003 |

**Steps**

- Instantiate the FixedDoMapper through the common mapper interface.
- Call its mapping operation.
- Verify the returned result conforms to the expected result structure.

**Expected Results**

- The implementation conforms to the SolfegeMapper contract.
- The mapping strategy can be replaced without changing unrelated synthesis components.

## 10.4 Phonetic Resolution

### TC-PHON-001 — Verify Do Phonetic Decomposition

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Functional |
| Component | PhoneticResolver |
| Requirement(s) Covered | SRS-PHON-001, SRS-PHON-002, SRS-PHON-003 |

**Test Data**

```
Do → d + o
```

**Expected Results**

- The resolver returns the expected phonetic sequence.
- The vowel component is identified as o.
- The sequence is ordered correctly.

### TC-PHON-002 — Verify Complete Solfège Phonetic Mapping

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Functional |
| Component | PhoneticResolver |
| Requirement(s) Covered | SRS-PHON-001, SRS-PHON-004 |

**Test Data**

| Syllable | Expected Components |
|---|---|
| Do | d + o |
| Re | r + e |
| Mi | m + i |
| Fa | f + a |
| Sol | s + o + l |
| La | l + a |
| Ti | t + i |

**Expected Results**

- Every syllable resolves to its defined components.
- Component order is correct.
- Vowel and consonant classifications are correct.

### TC-PHON-003 — Verify Unsupported Syllable Handling

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Negative |
| Component | PhoneticResolver |
| Requirement(s) Covered | SRS-PHON-001 |

**Steps**

- Submit an unsupported syllable.
- Verify the resolver response.

**Expected Results**

- The resolver returns a documented error.
- Invalid phonetic data is not passed to the synthesis engine.

### TC-PHON-004 — Verify Phonetic Sequence Integrity

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Unit |
| Component | PhoneticResolver |
| Requirement(s) Covered | SRS-PHON-001 |

**Steps**

- Resolve each Solfège syllable.
- Verify component count.
- Verify component order.
- Verify that each component belongs to the supported phonetic inventory.

**Expected Results**

- Phonetic sequences are complete and valid.
- No components are duplicated or omitted unexpectedly.

### TC-PHON-005 — Verify Syllable Timing Allocation

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Unit |
| Component | PhoneticResolver |
| Requirement(s) Covered | SRS-PHON-002, SRS-PHON-003, SRS-PHON-004 (timing per CD section 7) |
| Automation | Automated |
| Status | Approved (Product Owner, 2026-12-08) |

**Test Data**

Sol at 1.0 s; Do at 0.5 s; Sol at 0.25 s; each syllable at 0.5 s and 100 s.

**Expected Results**

- Worked examples match CD section 7: Sol at 1.0 s = 80 / 840 / 80 ms; Do at 0.5 s = 20 / 480 ms; Sol at 0.25 s = 20 / 210 / 20 ms (onset / vowel / ending).
- Each onset equals clamp(pct × T, min, max) for its synthesis category (transient d, t; noise-based f, s; nasal m; resonant l; modulated r).
- The Sol ending follows the resonant l category.
- Vowel duration equals total duration minus onset and ending durations.

### TC-PHON-006 — Verify Short-Note Fallback and Timing Invariants

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Boundary |
| Component | PhoneticResolver |
| Requirement(s) Covered | SRS-PHON-002, SRS-PHON-003 (timing per CD section 7) |
| Automation | Automated |
| Status | Approved (Product Owner, 2026-12-08) |

**Test Data**

Sol at 0.05 s; Do at 0.02 s; every syllable at 0.01, 0.05, 0.1, 0.25, 0.5, 1.0, and 4.0 s.

**Expected Results**

- When onset + ending exceeds 40% of the note, both are scaled proportionally so their sum equals 40% of the note.
- Onset and ending are never negative, and onset + ending never exceeds 40% of the note.
- The vowel always receives at least 60% of the note.
- Ending duration is 0 exactly when the syllable has no ending.

### TC-PHON-007 — Verify Invalid Duration Input

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | PhoneticResolver |
| Requirement(s) Covered | SRS-ERR-002 |
| Automation | Automated |
| Status | Approved (Product Owner, 2026-12-08) |

**Test Data**

0, -1.0, NaN, infinity, "1.0", None, True, [1.0]

**Expected Results**

- Any duration that is not a positive finite real number (booleans excluded) raises InvalidDurationError.
- The error message identifies the offending value.
- Positive integers are accepted.

## 10.5 Voice Profiles and Validation

### TC-VOICE-001 — Load Default Voice Profiles

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Functional |
| Component | VoiceRegistry |
| Requirement(s) Covered | SRS-VOICE-001, SRS-VOICE-002 |

**Steps**

- Initialize the voice registry.
- Load the configured voice profiles.
- Query the available voices.

**Expected Results**

- Configured voice profiles are loaded.
- Each profile contains the required configuration fields.
- Registry lookup returns valid profiles.

### TC-VOICE-002 — Retrieve Voice by Identifier

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Unit |
| Component | VoiceRegistry |
| Requirement(s) Covered | SRS-VOICE-002, SRS-API-002 |

**Steps**

- Request the Alto voice profile.
- Verify the returned profile identity.
- Verify the configured properties.

**Expected Results**

- The correct voice profile is returned.
- Profile values are preserved.

### TC-VOICE-003 — Reject Unknown Voice Identifier

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | VoiceRegistry |
| Requirement(s) Covered | SRS-ERR-003 |

**Steps**

- Request a nonexistent voice identifier.
- Capture the result.

**Expected Results**

- A documented voice lookup error is returned.
- The system does not silently substitute an unintended profile.

### TC-VOICE-004 — Verify Voice Profile Parameter Ranges

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Boundary |
| Component | Voice Profile Validator |
| Requirement(s) Covered | SRS-VOICE-003 |

**Steps**

- Load a valid voice profile.
- Verify frequency range values.
- Verify ADSR values.
- Verify vibrato parameters.
- Verify breathiness and brightness settings.
- Verify effect configuration.

**Expected Results**

- All values conform to documented parameter constraints.
- Invalid profile configurations are rejected, including a harmonic profile with no weight above zero (approved 2026-12-09).
- Approved (Product Owner, 2026-12-08): non-finite numbers (NaN, infinity) are rejected in every numeric field, vibrato bounds are enforced even when vibrato is disabled, and a frequency-ordering violation names both frequency fields.

### TC-VOICE-005 — Verify Voice Range Acceptance

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Functional |
| Component | VoiceRangeValidator |
| Requirement(s) Covered | SRS-VOICE-004 |

**Steps**

- Submit a note within the selected voice's configured range.
- Validate the note against the profile.

**Expected Results**

- The note is accepted.
- No voice range error is produced.
- Approved 2026-12-08: the range comparison uses a 0.01 Hz absolute tolerance, so the documented endpoint notes (for example soprano C4 and bass E2) are accepted.

### TC-VOICE-006 — Verify Voice Range Rejection

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | VoiceRangeValidator |
| Requirement(s) Covered | SRS-VOICE-004, SRS-VOICE-005 |

**Steps**

- Submit a note outside the selected voice's configured range.
- Validate the note.

**Expected Results**

- The note is rejected or handled according to the configured range policy.
- A meaningful VoiceRangeError is produced when rejection is required.
- Approved 2026-12-08: the error names the requested frequency, the voice ID, the minimum and the maximum, and the requested note when the caller supplies it. An invalid frequency raises InvalidNoteError.

### TC-VOICE-007 — Verify Soprano, Alto, Tenor, and Bass Profiles

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Functional |
| Component | VoiceRegistry |
| Requirement(s) Covered | SRS-VOICE-001 |

**Steps**

- Load each configured voice profile.
- Verify its identifier and frequency range.
- Verify that the profile can be used by the synthesis engine.

**Expected Results**

- Each configured voice profile loads successfully.
- Each profile is independently selectable.
- Voice characteristics are applied to synthesis.

The exact frequency boundaries and timbral parameters must be taken from the approved voice profile configuration; this test does not prescribe new ranges.

### TC-VOICE-008 — Verify Voice Registry Load Validation

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | VoiceRegistry |
| Requirement(s) Covered | Canonical Definitions section 1 and VPC_Spec section 8 (invalid profile files raise ConfigurationError); no SRS ID |
| Automation | Automated |
| Status | Approved (Product Owner, 2026-12-08) |

**Test Data**

Missing directory; malformed JSON; each required key removed; `name` in place of `display_name`; duplicate `voice_id`; valid JSON whose top level is not an object; profiles with wrong nested types (for example a string for a frequency, a boolean for a number, a non-object `adsr`, a wrong-length formant triple, a non-boolean `vibrato.enabled`).

**Expected Results**

- Every case raises ConfigurationError at registry construction.
- The message identifies the offending file or key.
- One invalid file rejects the whole load; no partial registry is created.
- Non-JSON files in the directory are ignored.
- Value-bound checks (for example minimum below maximum, ratios within 0 to 1) are covered by TC-VOICE-004, not this case.

# 11. Audio Generation and DSP Test Case Suite

## 11.1 Audio Buffer

### TC-AUDIO-001 — Create Valid Audio Buffer

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Unit |
| Component | AudioBuffer |
| Requirement(s) Covered | SRS-AUDIO-001 |

**Steps**

- Create a buffer with a valid sample array.
- Specify a valid sample rate.
- Specify the channel count.
- Verify the buffer metadata.

**Expected Results**

- The buffer is created successfully.
- Sample data and metadata are consistent.
- Duration can be calculated correctly.

### TC-AUDIO-002 — Verify Audio Buffer Duration

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Mathematical |
| Component | AudioBuffer |
| Requirement(s) Covered | SRS-AUDIO-001 |

**Steps**

- Create a buffer with a known sample count and sample rate.
- Calculate duration independently.
- Compare it with the buffer duration property.

**Expected Results**

- Duration equals frame count divided by sample rate, where a frame is one sample instant across all channels (a stereo buffer of N frames lasts N / sample rate, not N / 2 / sample rate).

### TC-AUDIO-003 — Reject Invalid Audio Sample Data

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Negative |
| Component | AudioBuffer |
| Requirement(s) Covered | SRS-AUDIO-001, SRS-REL-001 |

**Test Data**

- NaN samples.
- Positive infinity.
- Negative infinity.

**Expected Results**

- Invalid sample values are rejected or detected before export.
- Invalid samples do not silently propagate into final WAV output.

### TC-AUDIO-004 — Verify Peak and RMS Calculations

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Mathematical |
| Component | AudioBuffer |
| Requirement(s) Covered | SRS-AUDIO-001, SRS-AUDIO-005 |

**Steps**

- Generate a known sample array.
- Calculate its expected peak and RMS.
- Compare with the buffer's reported values.

**Expected Results**

- Peak amplitude is correct.
- RMS amplitude is correct.
- Calculations are consistent with the documented signal representation.

### TC-AUDIO-005 — Verify Empty Buffer Handling

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Negative |
| Component | AudioBuffer |
| Requirement(s) Covered | SRS-AUDIO-001 |

**Steps**

- Attempt to create or export an empty buffer.
- Observe system behavior.

**Expected Results**

- Empty-buffer behavior follows the approved contract (approved 2026-12-08): constructing an AudioBuffer with zero frames raises AudioError, so an empty buffer can never be exported.
- Invalid output is not generated silently.

## 11.2 Oscillator and Harmonic Generation

### TC-OSC-001 — Generate Fundamental Oscillation

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | DSP |
| Component | Oscillator |
| Requirement(s) Covered | SRS-SYN-001, SRS-SYN-002, SRS-SYN-005 |

**Steps**

- Configure an oscillator with a known frequency.
- Generate a fixed-duration signal.
- Analyze its dominant frequency.

**Expected Results**

- The generated signal has the expected frequency within the configured analysis tolerance.
- Samples match the sine formula for the configured frequency and initial phase, including the configured phase offset, within the absolute sample tolerance in section 7.3.
- Frame count equals the duration times the sample rate rounded half up; a duration that yields zero frames, or exceeds the 600-second maximum, is rejected.
- Identical inputs produce bit-identical output.
- Samples are finite.
- The output is non-empty.
- Invalid frequency, duration, phase or sample rate, and a frequency at or above Nyquist, are rejected.

### TC-OSC-002 — Verify Oscillator Amplitude

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | Oscillator |
| Requirement(s) Covered | SRS-SYN-001, SRS-SYN-002 |

**Steps**

- Generate a signal at a known amplitude.
- Measure the signal peak.
- Compare it with the configured amplitude.

**Expected Results**

- The amplitude is consistent with the configured value.
- The output does not exceed the configured amplitude, which must be within [0.0, 1.0]; out-of-range amplitudes are rejected.
- Zero amplitude yields silence.

### TC-OSC-003 — Verify Harmonic Generation

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | DSP |
| Component | HarmonicGenerator |
| Requirement(s) Covered | SRS-SYN-001, SRS-SYN-002, SRS-SYN-005 |

**Steps**

- Configure a fundamental frequency.
- Generate a harmonic signal.
- Analyze its frequency spectrum.

**Expected Results**

- The fundamental is present.
- Configured harmonics are present at the expected multiples of the fundamental.
- Harmonic amplitudes follow the configured harmonic profile.
- Identical inputs produce bit-identical output.
- An invalid harmonic profile (empty, negative, non-finite, non-numeric, or with no weight above zero) is rejected, as are invalid frequency, duration and sample rate.

### TC-OSC-004 — Verify Harmonic Amplitude Configuration

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | HarmonicGenerator |
| Requirement(s) Covered | SRS-SYN-001, SRS-SYN-002 |

**Steps**

- Configure a known harmonic amplitude profile.
- Generate a signal.
- Measure individual harmonic magnitudes.

**Expected Results**

- Measured harmonic relationships are consistent with the configured profile within numerical tolerance.
- Each partial's amplitude equals its weight divided by the sum of all profile weights; scaling the profile does not change the output; samples never exceed 1.0 in magnitude.
- A zero weight removes that harmonic.

### TC-OSC-005 — Verify High-Frequency Harmonic Safety

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Boundary |
| Component | HarmonicGenerator |
| Requirement(s) Covered | SRS-SYN-001, SRS-SYN-002 |

**Steps**

- Generate a high-pitched note.
- Configure harmonic generation.
- Analyze generated components relative to the Nyquist frequency.

**Expected Results**

- A harmonic is retained only when its frequency is below Nyquist (`n * f < sample_rate / 2`); harmonics at or above Nyquist are omitted, not aliased, and leave no aliased energy.
- The level of the retained partials does not change when higher partials are omitted.
- A fundamental at or above Nyquist is rejected.
- No unintended invalid samples are generated.

## 11.3 Vocal Synthesis Engine

*Interim scope (approved 2026-12-09). Where a case below lists SRS-SYN-003 or SRS-SYN-004 as "associated; interim, partial", the case is linked to that requirement but does not yet verify it: until formant processing and the ADSR envelope exist (Phase 4), TC-VOC-001 to TC-VOC-006 verify harmonic source generation only (TDD 16.1.1). They do not yet establish SRS-SYN-003 (voice-like timbre) or SRS-SYN-004 (sustained vowels); those are claimed as covered only after the formant and envelope integration tests (TC-FORM, TC-ADSR) pass. Velocity is a normalized value from 0.0 to 1.0, converted from MIDI before it reaches the engine, and is applied as a linear gain.*

### TC-VOC-001 — Synthesize a Single Solfège Note

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Integration |
| Component | VocalSynthesisEngine |
| Requirement(s) Covered | SRS-SYN-003 (associated; interim, partial), SRS-SYN-004 (associated; interim, partial) |

**Test Data**

Note: C4

Voice: Alto

Duration: 1.0 seconds

Expected Solfège: Do

**Steps**

- Submit the note and synthesis parameters.
- Resolve the Solfège syllable.
- Resolve the phonetic sequence.
- Generate the vocal signal.
- Inspect the resulting AudioBuffer.

**Expected Results**

- C4 resolves to Do.
- Phonetic resolution produces d + o.
- Audio synthesis completes.
- A valid, non-empty AudioBuffer is returned.
- Sample data contains finite values.

### TC-VOC-002 — Synthesize All Seven Solfège Syllables

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | System |
| Component | VocalSynthesisEngine |
| Requirement(s) Covered | SRS-SYN-003 (associated; interim, partial), SRS-SYN-004 (associated; interim, partial) |

**Steps**

- Synthesize C4 through B4.
- Associate each note with its expected syllable.
- Inspect generated audio buffers.

**Expected Results**

- Every natural note generates audio.
- Each note uses the correct Solfège and phonetic mapping.
- No note causes an unexpected synthesis failure.

### TC-VOC-003 — Verify Octave-Dependent Pitch

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Audio |
| Component | VocalSynthesisEngine |
| Requirement(s) Covered | SRS-SYN-001 |

**Steps**

- Synthesize C4.
- Synthesize C5.
- Analyze their dominant fundamental frequencies.
- Compare their Solfège results.

**Expected Results**

- Both notes map to Do.
- C5 is approximately one octave above C4.
- The generated audio reflects the correct pitch difference.

### TC-VOC-004 — Verify Voice Profile Application

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Integration |
| Component | VocalSynthesisEngine |
| Requirement(s) Covered | SRS-VOICE-003 |

**Steps**

- Synthesize the same note with two configured voice profiles.
- Compare the resulting synthesis parameters and signal characteristics.

**Expected Results**

- Each profile's configured characteristics are applied.
- The selected voice is reflected in the generated output.
- Voice selection does not alter the musical note's Solfège mapping.

### TC-VOC-005 — Verify Duration Control

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Functional |
| Component | VocalSynthesisEngine |
| Requirement(s) Covered | SRS-SYN-003 (associated; interim, partial), SRS-SYN-004 (associated; interim, partial) |

**Steps**

- Synthesize a note with a one-second duration.
- Synthesize the same note with a two-second duration.
- Compare the resulting buffer durations.

**Expected Results**

- The generated durations reflect the requested values. In the interim scope there is no envelope and no release tail, so each buffer lasts exactly the requested duration; this expectation is revisited when ADSR is implemented.
- Any documented release-tail behavior is included consistently.

### TC-VOC-006 — Verify Invalid Synthesis Parameters

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Negative |
| Component | VocalSynthesisEngine |
| Requirement(s) Covered | SRS-ERR-002 |

**Steps**

- Submit a negative duration.
- Submit an invalid sample rate.
- Submit an unknown voice.
- Submit an invalid velocity.

**Expected Results**

- Invalid parameters are rejected.
- Appropriate exceptions are raised: negative durations and out-of-range velocities are rejected when the event is created (`InvalidDurationError`, `ValidationError`); an invalid sample rate or a note at or above Nyquist raises `AudioError`; a wrong argument type or a voice that does not match the event raises `SynthesisError`; an unknown voice is rejected by the registry (`VoiceNotFoundError`).
- No invalid audio buffer is returned.

## 11.4 Formant Processing

### TC-FORM-001 — Verify Vowel Formant Configuration

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | FormantProcessor |
| Requirement(s) Covered | SRS-SYN-003 |

**Steps**

- Configure the processor for vowel a.
- Process a known source signal.
- Repeat for e, i, and o.
- Analyze the resulting spectral characteristics.

**Expected Results**

- Each vowel uses its configured formant characteristics: the frequency response (measured from a unit impulse) has a local peak within the section 7.3 tolerance of each configured formant, taken from the voice profile and not from built-in defaults.
- The cascade has unity peak gain, and the response falls away well above the formants.
- The output is finite and valid, has the same length as the input, and is deterministic, linear, stateless, and independent of the source's fundamental pitch.
- A formant at or above Nyquist is omitted; if F1 is at or above Nyquist the input is rejected.
- The processor produces distinguishable configured responses.

### TC-FORM-002 — Verify Vowel Differentiation

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Audio Quality |
| Component | FormantProcessor |
| Requirement(s) Covered | SRS-SYN-003 |

**Steps**

- Generate otherwise equivalent signals using vowels a, e, i, and o.
- Compare their spectral envelopes.
- Conduct a listening evaluation.

**Expected Results**

- The vowel configurations produce distinguishable spectral characteristics (automated: pairwise spectral separation and the ordering of F1 and F2 across vowels).
- Listening evaluation can identify differences consistent with the selected vowel settings. The listening evaluation is a separate manual acceptance activity: the automated spectral tests do not verify perceptual vowel quality, and this case is complete only when a listening evaluation has been performed and recorded.

### TC-FORM-003 — Verify Invalid Formant Configuration

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Negative |
| Component | FormantProcessor |
| Requirement(s) Covered | SRS-SYN-003 |

**Steps**

- Submit missing or invalid formant parameters.
- Process a known source signal.

**Expected Results**

- Invalid configuration is detected: an unknown vowel (`ValidationError`), a missing or malformed formant entry for the selected vowel (`ConfigurationError`), a wrong profile type (`SynthesisError`), invalid samples or sample rate (`AudioError`). Only the selected vowel is validated; whole-profile validation belongs to the voice registry.
- A controlled error or documented default behavior is applied.
- The system does not produce corrupted output.

## 11.5 ADSR Envelope

*Scope (approved 2026-12-09): TC-ADSR-001 to TC-ADSR-006 verify the standalone envelope control curve (TDD 19.4) only. They do not apply the envelope to audio; the renderer does (TC-RENDER-001), and SRS-SYN-004 (sustained vowels) stays partial until a listening evaluation. The curve is linear, the release is part of the total duration, overlong segments are scaled proportionally, and invalid ADSR values raise `ConfigurationError`.*

### TC-ADSR-001 — Verify Attack Phase

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | EnvelopeGenerator |
| Requirement(s) Covered | SRS-EXP-001 |

**Steps**

- Configure a non-zero attack duration.
- Generate an envelope.
- Inspect amplitude progression during attack.

**Expected Results**

- Amplitude increases according to the configured attack behavior.
- The attack phase does not introduce invalid values.
- The attack starts at silence (or at full level for a zero attack) and is linear.

### TC-ADSR-002 — Verify Decay Phase

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | EnvelopeGenerator |
| Requirement(s) Covered | SRS-EXP-001 |

**Steps**

- Configure attack, decay, and sustain values.
- Generate an envelope.
- Inspect the transition from attack to sustain.

**Expected Results**

- The envelope transitions through the decay phase.
- Amplitude approaches the configured sustain level, linearly.

### TC-ADSR-003 — Verify Sustain Level

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | EnvelopeGenerator |
| Requirement(s) Covered | SRS-EXP-001 |

**Steps**

- Configure a sustain level of 0.5.
- Generate an envelope with a sufficiently long sustain period.
- Inspect the sustain region.

**Expected Results**

- The sustain amplitude is consistent with the configured level.

### TC-ADSR-004 — Verify Release Phase

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | EnvelopeGenerator |
| Requirement(s) Covered | SRS-EXP-001 |

**Steps**

- Configure a non-zero release duration.
- Generate a complete note envelope.
- Inspect the release phase.

**Expected Results**

- The envelope decreases during release, as the last `release_seconds` of the total duration.
- The signal reaches the defined completion state: exactly 0.0 at the last sample.
- No unintended abrupt discontinuity occurs.

### TC-ADSR-005 — Verify ADSR Boundary Values

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Boundary |
| Component | EnvelopeGenerator |
| Requirement(s) Covered | SRS-EXP-001 |

**Steps**

- Test zero attack.
- Test zero decay.
- Test sustain values of 0 and 1.
- Test zero release.
- Test invalid negative durations.
- Test sustain values outside 0–1.

**Expected Results**

- Valid boundary configurations are handled according to specification.
- Invalid values are rejected (`ConfigurationError` for ADSR values; `InvalidDurationError` and `AudioError` for duration and sample rate).
- Segments longer than the note are scaled proportionally, never rejected.
- The envelope remains finite and stable.

### TC-ADSR-006 — Verify Envelope Lifecycle

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | State Transition |
| Component | EnvelopeGenerator |
| Requirement(s) Covered | SRS-EXP-001 |

**Steps**

- Generate a complete note envelope.
- Observe the state transitions.

**Expected Results**

The envelope follows the expected lifecycle:

```
ATTACK → DECAY → SUSTAIN → RELEASE → COMPLETE
```

Transitions occur in the expected order.

## 11.6 Vibrato

*Scope (approved 2026-12-09): TC-VIB-001 to TC-VIB-005 verify the standalone frequency control curve (TDD 20.4) only. They do not establish audible vibrato; the rendering of the curve is TC-VIB-006 to 015 and a listening evaluation is still pending, so SRS-EXP-002 stays partial. Invalid vibrato parameters raise `ConfigurationError`; a depth of 1 or more is invalid.*

### TC-VIB-001 — Verify Vibrato Disabled

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | DSP |
| Component | VibratoProcessor |
| Requirement(s) Covered | SRS-EXP-002 |

**Steps**

- Disable vibrato.
- Process a known signal.
- Compare the output against the unmodulated baseline.

**Expected Results**

- No intentional vibrato modulation is applied: the curve is the constant base frequency, and invalid parameters are still rejected.
- The output remains valid.

### TC-VIB-002 — Verify Vibrato Rate

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | VibratoProcessor |
| Requirement(s) Covered | SRS-EXP-002 |

**Steps**

- Enable vibrato with a known modulation rate.
- Generate a sufficiently long signal.
- Analyze the modulation cycle.

**Expected Results**

- Modulation rate is consistent with the configured rate.

### TC-VIB-003 — Verify Vibrato Depth

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | VibratoProcessor |
| Requirement(s) Covered | SRS-EXP-002 |

**Steps**

- Generate a baseline signal without vibrato.
- Generate signals with two different vibrato depths.
- Compare instantaneous frequency variation.

**Expected Results**

- Increased vibrato depth produces increased pitch modulation; depth is a fraction of the base frequency, and the peak deviation equals the configured depth.
- Zero depth produces no intentional pitch deviation.

### TC-VIB-004 — Verify Vibrato Delay

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | DSP |
| Component | VibratoProcessor |
| Requirement(s) Covered | SRS-EXP-002 |

**Steps**

- Configure a vibrato delay.
- Generate a note.
- Analyze the beginning and later portions of the note.

**Expected Results**

- Vibrato is absent during the configured delay period: the curve equals the base frequency exactly.
- Modulation then begins at phase zero at the configured delay, with no jump and no fade-in.

### TC-VIB-005 — Verify Invalid Vibrato Parameters

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Negative |
| Component | VibratoProcessor |
| Requirement(s) Covered | SRS-EXP-002 |

**Expected Results**

- Invalid rate (not finite and above 0, or at or above `sample_rate / 2`; a rate just below that limit is accepted with finite output), depth (outside 0 to below 1), delay, enabled-flag, base-frequency, duration and sample-rate values are rejected (`ConfigurationError` for the vibrato parameters, `InvalidNoteError`, `InvalidDurationError`, `AudioError`); a curve whose highest frequency reaches Nyquist is rejected.
- No NaN or infinity values are introduced.

*Scope (approved 2026-12-13): TC-VIB-006 to TC-VIB-015 verify that vibrato is rendered (TDD 20.5): the phase-accumulating `HarmonicGenerator.generate_from_curve`, its use by `AdditiveVocalSynthesisEngine`, and the renderer, using `tests/unit/test_vibrato_rendering.py`. They measure the signal (instantaneous frequency, level, reference waveforms) and do not establish that the vibrato sounds natural, so SRS-EXP-002 stays partial until a listening evaluation.*

### TC-VIB-006 — Curve Generator Matches Constant Pitch

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | HarmonicGenerator |
| Requirement(s) Covered | SRS-EXP-002, SRS-SYN-005 |

**Steps**

- Render constant curves with `generate_from_curve` and with `generate`.

**Expected Results**

- The outputs agree to 1e-6; the buffer is mono, read-only and as long as the curve; the first sample is 0 and the peak never exceeds 1; a plain list is accepted.

### TC-VIB-007 — Phase Accumulation

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | HarmonicGenerator |
| Requirement(s) Covered | SRS-EXP-002 |

**Steps**

- Render sinusoidal and delayed vibrato curves.
- Compare with an independent reference.

**Expected Results**

- `phase[i] = 2*pi*sum(curve[:i]) / sample_rate` and partial `n` is `sin(n * phase)`; the result matches the reference to 1e-9.

### TC-VIB-008 — No Aliasing During a Sweep

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | HarmonicGenerator |
| Requirement(s) Covered | SRS-EXP-002 |

**Steps**

- Render a curve whose peak pushes a partial past Nyquist while the base frequency would keep it.

**Expected Results**

- A partial is kept only if `n * max(curve) < sample_rate / 2`; the output differs from the base-frequency rule.

### TC-VIB-009 — Curve Validation

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | HarmonicGenerator |
| Requirement(s) Covered | SRS-EXP-002, SRS-API-005 |

**Steps**

- Pass malformed curves, empty and over-long curves (a zero-copy view of 2^25 + 1 frames), values at and just below Nyquist, bad sample rates and bad harmonic profiles.

**Expected Results**

- A curve that is not a 1-D sequence of finite numbers above 0 (booleans rejected) raises `InvalidNoteError`; an empty or over-long curve raises `InvalidDurationError`, checked before any copy.
- A value at or above Nyquist raises `AudioError`; the highest value below it is accepted; a bad sample rate raises `AudioError` and a bad profile `ConfigurationError`; `generate` is unchanged.

### TC-VIB-010 — Engine Without Vibrato

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | AdditiveVocalSynthesisEngine |
| Requirement(s) Covered | SRS-EXP-002, SRS-SYN-005 |

**Steps**

- Synthesize with vibrato disabled and with depth 0.

**Expected Results**

- The output equals the constant-pitch tone scaled by velocity (1e-6).

### TC-VIB-011 — Engine With Vibrato

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | AdditiveVocalSynthesisEngine |
| Requirement(s) Covered | SRS-EXP-002, SRS-SYN-005 |

**Steps**

- Synthesize with vibrato enabled; repeat; change the velocity.

**Expected Results**

- The signal differs from the steady tone and matches the curve reference (1e-9); it is deterministic; velocity scales it exactly; peak at most 1 and RMS within 2 % of the steady tone.

### TC-VIB-012 — The Pitch Moves

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | AdditiveVocalSynthesisEngine |
| Requirement(s) Covered | SRS-EXP-002 |

**Steps**

- Synthesize a single partial for 3 s at depth 0.05 and rate 5 Hz.
- Measure the instantaneous frequency (analytic signal).

**Expected Results**

- The fundamental swings to f0 (1 plus or minus depth) within 1 %, averages f0 within 0.2 % and crosses its mean twice per cycle; without vibrato it is steady within 0.5 Hz.

### TC-VIB-013 — Vibrato Peak at Nyquist

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Negative |
| Component | AdditiveVocalSynthesisEngine |
| Requirement(s) Covered | SRS-EXP-002, SRS-API-005 |

**Steps**

- Synthesize a note just below Nyquist with and without vibrato.

**Expected Results**

- Without vibrato it renders; with vibrato whose peak reaches Nyquist the engine raises `AudioError`.

### TC-VIB-014 — Renderer Applies Vibrato

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Integration |
| Component | OfflineRenderer |
| Requirement(s) Covered | SRS-EXP-002, SRS-CORE-001, SRS-SYN-005 |

**Steps**

- Render the same note with vibrato enabled and disabled; repeat; render a note whose vibrato peak reaches Nyquist.

**Expected Results**

- The audio differs, is deterministic for a seed, and the Nyquist error names `track 't1', event 0`.

### TC-VIB-015 — Shipped Voices

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Integration |
| Component | Voice profiles |
| Requirement(s) Covered | SRS-EXP-002 |

**Steps**

- Synthesize a note in each shipped voice with and without its own vibrato.

**Expected Results**

- Every voice renders and its vibrato changes the signal.

## 11.7 Breathiness

*Scope (approved 2026-12-10): TC-BREATH-001 to TC-BREATH-004 verify the standalone processor (TDD 21.2) with signal measurements only. They do not establish that the result sounds natural: a listening evaluation is a separate manual step, and SRS-EXP-005 stays partial until a listening evaluation; the renderer applies the processor (TC-RENDER-001). An out-of-range amount or seed raises `ConfigurationError`.*

### TC-BREATH-001 — Verify Breathiness Disabled

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | DSP |
| Component | BreathinessProcessor |
| Requirement(s) Covered | SRS-EXP-005 |

**Steps**

- Configure breathiness to zero.
- Process a source signal.
- Compare with the unprocessed signal.

**Expected Results**

- With an amount of 0 the output equals the input exactly, and no high-band noise is introduced.
- The samples are still validated.

### TC-BREATH-002 — Verify Breathiness Blending

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | BreathinessProcessor |
| Requirement(s) Covered | SRS-EXP-005 |

**Steps**

- Generate a baseline vocal signal.
- Apply breathiness at a moderate setting.
- Analyze noise content and output integrity.

**Expected Results**

- Output equals `(1 - amount) * samples + amount * noise`, with the noise peak equal to the input peak, so the output peak never exceeds the input peak.
- The noise lies in the aspiration band (at least 99.9 percent of its energy, section 7.3) and is not correlated with the signal.
- The output remains finite and valid, including for very short inputs.
- High-band energy rises with the configured amount; a silent input stays silent.

### TC-BREATH-003 — Verify Breathiness Boundary Values

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Boundary |
| Component | BreathinessProcessor |
| Requirement(s) Covered | SRS-EXP-005 |

**Steps**

- Test values 0.0 and 1.0.
- Test a negative value.
- Test a value greater than 1.0.

**Expected Results**

- Amounts of 0.0 and 1.0, and values just inside them, are accepted.
- A negative amount, an amount above 1.0, NaN, infinity, a string, `None` or a boolean raises `ConfigurationError`; values are never clamped.
- Sample-rate, sample and frame-count limits raise `AudioError`.

### TC-BREATH-004 — Verify Deterministic Noise Generation

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Regression |
| Component | BreathinessProcessor |
| Requirement(s) Covered | SRS-EXP-005 |

**Steps**

- Configure a fixed random seed.
- Generate the same breathiness signal twice.
- Compare the output samples.

**Expected Results**

- The processor is deterministic by default: the same samples, amount, sample rate and seed always give identical output, across calls and instances (default seed 0).
- Different seeds give different noise; a seed outside [0, 2^32) or a boolean raises `ConfigurationError`.

# 12. Audio Effects and Mixing Test Case Suite

## 12.1 Audio Effects

*Scope (approved 2026-12-10): TC-FX-001 to TC-FX-004 verify the standalone `ReverbEffect` and `EffectChain` (TDD 22.2) with signal measurements only. They do not establish that the reverb sounds natural: a listening evaluation is a separate manual step, and SRS-EXP-003 stays partial until a listening evaluation; the renderer applies the reverb per track (TC-RENDER-001). Invalid effect parameters raise `ConfigurationError` at construction.*

### TC-FX-001 — Verify Reverb Processing

| Attribute | Value |
|---|---|
| Priority | High |
| Category | DSP |
| Component | Reverb |
| Requirement(s) Covered | SRS-EXP-003 |

**Steps**

- Generate a baseline signal.
- Apply reverb.
- Compare the output with the baseline.
- Inspect the decay characteristics.

**Expected Results**

- Reverb is applied: a tail follows a burst and its energy decays over time.
- The decay time, estimated from the impulse response (T30, section 7.3), is within 15 percent of the configured `decay_seconds`.
- The output equals `(1 - amount) * dry + amount * wet`, never exceeds the input peak, is time-invariant, and is finite and valid, including for very short inputs and at 1 Hz to 192,000 Hz sample rates.
- Processing is deterministic for a given seed, and FFT convolution keeps long inputs practical (bounded performance check).

### TC-FX-002 — Verify Reverb Disabled

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Functional |
| Component | Reverb |
| Requirement(s) Covered | SRS-EXP-003 |

**Expected Results**

- With an amount of 0 the output equals the input exactly and no tail is added; the samples are still validated.

### TC-FX-003 — Verify Effect Parameter Validation

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Negative |
| Component | Audio Effects |
| Requirement(s) Covered | SRS-EXP-003 |

**Expected Results**

- An amount outside [0, 1], a decay outside [0.1, 10.0] seconds, an invalid seed, NaN, infinity, a string, `None` or a boolean raises `ConfigurationError` at construction; values are never clamped.
- Sample-rate, sample and frame-count limits raise `AudioError`.
- Effects do not produce invalid or unstable sample values at the boundary values.

### TC-FX-004 — Verify Effect Processing Order

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Integration |
| Component | DSP Pipeline |
| Requirement(s) Covered | SRS-EXP-003 |

**Steps**

- Configure multiple available effects.
- Execute the rendering pipeline.
- Verify that processing follows the configured order.

**Expected Results**

- Effects are applied in the documented sequence (a clip then a gain differs from a gain then a clip), each receiving the previous output.
- Configuration changes are reflected in processing; chains nest, an empty chain is a pass-through, and a non-effect member raises `ConfigurationError`.

## 12.2 Mixing

*Scope (approved 2026-12-10): TC-MIX-001 to TC-MIX-007 verify the standalone `AudioMixer` (TDD 31.1) only, with signal measurements. The renderer uses the mixer as its master stage (TC-RENDER-003). These tests cover objective signal behavior such as gain and clipping; choir mixing and stereo-placement requirements remain partial pending listening acceptance. Invalid track parameters raise `ConfigurationError`; empty or invalid track lists and sample-rate mismatches raise `AudioError`.*

### TC-MIX-001 — Mix Two Sequential Notes

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Integration |
| Component | Mixer |
| Requirement(s) Covered | SRS-CHOIR-003 |

**Steps**

- Create two non-overlapping audio buffers.
- Position them sequentially.
- Mix them into one output buffer.

**Expected Results**

- Both notes appear at their positions (start rounded half up to a frame), with silence in any gap.
- No unintended overlap or timing shift occurs, and the output ends with the last-ending track.

### TC-MIX-002 — Mix Two Simultaneous Notes

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Integration |
| Component | Mixer |
| Requirement(s) Covered | SRS-CHOIR-001 |

**Steps**

- Generate two notes with identical start times.
- Mix the buffers.
- Analyze the combined output.

**Expected Results**

- Both signals are summed and represented in the output (four or more voices are supported).
- The output has valid timing and channel dimensions.
- Clipping is controlled according to the mixer's design.

### TC-MIX-003 — Verify Track Timing Preservation

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Functional |
| Component | Mixer |
| Requirement(s) Covered | SRS-CHOIR-003 |

**Steps**

- Create multiple buffers with different start times.
- Mix the buffers.
- Verify their resulting positions.

**Expected Results**

- Each buffer begins at its configured position; track order does not move events.
- Mixing does not unintentionally shift events.
- A start beyond the 2^25-frame limit is rejected before allocation.

### TC-MIX-004 — Verify Clipping Detection

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Audio Integrity |
| Component | Mixer |
| Requirement(s) Covered | SRS-AUDIO-005 |

**Steps**

- Mix signals whose combined peak exceeds the permitted output range.
- Inspect the final buffer.
- Verify the configured clipping or normalization behavior.

**Expected Results**

- The mixer follows the approved clipping strategy: `normalize` (default) scales the whole mix so the peak is exactly 1.0 and never boosts a quiet mix; `hard_clip` clamps to [-1, 1]; `none` leaves headroom.
- Clipping is detected (peak before protection, clipped flag, applied gain and clipped-sample count) and controlled.
- No NaN or division by zero for silent or cancelling mixes, and an unknown strategy raises `ConfigurationError`.

### TC-MIX-005 — Verify Stereo Output

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Audio |
| Component | Mixer |
| Requirement(s) Covered | SRS-AUDIO-004, SRS-CHOIR-004 |

**Steps**

- Create stereo-compatible input buffers.
- Mix the buffers.
- Verify output dimensions.

**Expected Results**

- The output has the configured channel count (1 or 2; anything else raises `ConfigurationError`).
- A mono track uses a constant-power pan, a stereo track a balance, and a stereo track in a mono mix is averaged; pan is ignored in a mono mix.
- Left and right channel data are valid and channel mapping is preserved.

### TC-MIX-006 — Verify Empty Track Handling

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Negative |
| Component | Mixer |
| Requirement(s) Covered | SRS-CHOIR-003 |

**Expected Results**

- An empty track list, a non-list argument, a member that is not a track, and a sample-rate mismatch raise `AudioError`.
- All-silent and one-frame tracks are valid.
- The application does not crash or produce malformed output.

### TC-MIX-007 — Verify Track Gain

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Functional |
| Component | Mixer |
| Requirement(s) Covered | SRS-AUDIO-006 |

**Steps**

- Mix tracks with different gain values.
- Test the bounds 0 and 16 and values outside them.

**Expected Results**

- Each track is scaled by its own gain before summation (a gain of 0 silences it but still counts toward the output length).
- A gain outside 0 to 16, NaN, infinity, a string or a boolean raises `ConfigurationError` and is never clamped.
- A boosted mix is still protected by the configured clipping strategy.

# 13. Composition and Rendering Test Case Suite

## 13.1 Composition Parsing

*Scope (approved 2026-12-11): TC-COMP-001 to TC-COMP-007 verify `CompositionParser` and `CompositionScheduler` (TDD 27.4). The parser rejects unknown and duplicate keys, non-finite numbers and oversized input; an empty `tracks` or `events` list parses, and the renderer rejects an empty composition (TC-RENDER-004). Voice existence, range and solfège mapping are checked at render time.*

### TC-COMP-001 — Parse Valid JSON Composition

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Integration |
| Component | CompositionParser |
| Requirement(s) Covered | SRS-COMP-001, SRS-COMP-006 |

**Steps**

- Load the baseline Ascending Solfège JSON file.
- Parse the composition.
- Inspect the composition title, tempo, tracks, and events.

**Expected Results**

- JSON is parsed successfully.
- All composition fields are populated correctly.
- All musical events are represented accurately.

### TC-COMP-002 — Reject Malformed JSON

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Negative |
| Component | CompositionParser |
| Requirement(s) Covered | SRS-ERR-004, SRS-COMP-001 |

**Steps**

- Submit malformed JSON.
- Attempt to parse the composition.

**Expected Results**

- Parsing fails with a controlled error.
- Error details identify the parsing problem.
- No partial invalid composition is rendered.

### TC-COMP-003 — Validate Required Composition Fields

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | CompositionParser |
| Requirement(s) Covered | SRS-COMP-001, SRS-COMP-006 |

**Steps**

- Submit a composition missing its title.
- Submit one missing its track collection.
- Submit one missing an event note or duration.

**Expected Results**

- Missing required fields are detected.
- Validation errors identify the affected field.
- Invalid composition data is not silently accepted.

### TC-COMP-004 — Validate Event Duration

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Boundary |
| Component | CompositionParser |
| Requirement(s) Covered | SRS-ERR-002, SRS-COMP-006 |

**Steps**

- Submit a valid positive duration.
- Submit zero duration.
- Submit a negative duration.
- Submit a non-finite duration.

**Expected Results**

- Valid duration is accepted.
- A duration that is zero, negative, non-finite or not a number raises `InvalidDurationError` with the field path.

### TC-COMP-005 — Validate Event Velocity

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Boundary |
| Component | CompositionParser |
| Requirement(s) Covered | SRS-COMP-001, SRS-COMP-006 |

**Test Data**

0

0.5

1.0

-0.1

1.1

**Expected Results**

- Normalized velocity values in the documented 0.0–1.0 range are accepted.
- Values outside 0.0 to 1.0, non-finite values, strings and booleans are rejected with the field path (never clamped).
- Velocity is applied consistently to synthesis amplitude or expression behavior.

### TC-COMP-006 — Validate Composition Tempo

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Boundary |
| Component | CompositionParser |
| Requirement(s) Covered | SRS-COMP-004, SRS-COMP-006 |

**Steps**

- Submit a valid positive tempo.
- Submit zero or negative tempo.
- Submit a non-finite tempo.

**Expected Results**

- Valid tempo is accepted.
- Invalid tempo values are rejected.
- Beat-based timing calculations remain valid.

### TC-COMP-007 — Parse, Schedule and Render the Baseline Composition

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Integration |
| Component | CompositionParser, CompositionScheduler, OfflineRenderer |
| Requirement(s) Covered | SRS-COMP-001, SRS-COMP-002, SRS-CORE-001 |

**Steps**

- Parse the baseline Ascending Solfège file (`tests/fixtures/ascending_solfege.json`).
- Schedule the composition.
- Render it with the shipped voices.

**Expected Results**

- The composition parses to eight events at one-second spacing.
- The render completes with finite samples within full scale.
- The output is at least eight seconds long.

## 13.2 Composition Scheduling

### TC-SCHED-001 — Verify Sequential Event Scheduling

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Integration |
| Component | CompositionScheduler |
| Requirement(s) Covered | SRS-COMP-002, SRS-COMP-004 |

**Steps**

- Create sequential events with known start times.
- Schedule the events.
- Inspect their scheduled positions.

**Expected Results**

- Events are scheduled in the correct order.
- Start times are preserved.

### TC-SCHED-002 — Verify Simultaneous Event Scheduling

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Integration |
| Component | CompositionScheduler |
| Requirement(s) Covered | SRS-COMP-002, SRS-COMP-004 |

**Steps**

- Create two events with the same start time.
- Schedule them.
- Inspect their event positions.

**Expected Results**

- Both events begin at the configured time.
- Neither event is discarded or unintentionally delayed.

### TC-SCHED-003 — Verify Overlapping Event Scheduling

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Functional |
| Component | CompositionScheduler |
| Requirement(s) Covered | SRS-COMP-002, SRS-COMP-004 |

**Steps**

- Create an event that overlaps another event.
- Schedule both.
- Verify the overlap.

**Expected Results**

- The scheduler preserves the intended overlap.
- The renderer receives both events.

### TC-SCHED-004 — Verify Seconds-Based Timing

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Mathematical |
| Component | CompositionScheduler |
| Requirement(s) Covered | SRS-COMP-002, SRS-COMP-004 |

**Steps**

- Create events using canonical second-based timing.
- Schedule the events.
- Verify the resulting offsets.

**Expected Results**

- Internal event timing uses seconds as the canonical representation.
- Timing values are preserved.

### TC-SCHED-005 — Verify Beat-to-Seconds Conversion

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Mathematical |
| Component | CompositionScheduler |
| Requirement(s) Covered | SRS-COMP-004 |

**Steps**

- Configure a known tempo.
- Convert beat-based event positions into seconds.
- Compare the result with independent calculations.

**Expected Results**

- Beat-to-second conversion follows the configured tempo.
- Scheduled events begin at the expected time.

## 13.3 Offline Rendering

*Scope (approved 2026-12-10): TC-RENDER-001 to TC-RENDER-007 verify the `OfflineRenderer` on an in-memory `Composition` (TDD 27.3). JSON parsing and scheduling (TC-COMP, TC-SCHED) are separate work; vibrato is applied by the engine (TC-VIB-006 to 015); signal tests are not listening acceptance. An empty composition raises `ValidationError`. Peak reverb memory for long compositions is unmeasured.*

### TC-RENDER-001 — Render Single-Track Composition

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | End-to-End |
| Component | OfflineRenderer |
| Requirement(s) Covered | SRS-CORE-001, SRS-API-004 |

**Steps**

- Load the baseline composition.
- Initialize the renderer.
- Render the composition.
- Inspect the returned AudioBuffer.

**Expected Results**

- Rendering completes successfully.
- The output buffer contains all expected events.
- Output duration is consistent with the composition timing and configured release behavior.
- Samples are finite and valid.

### TC-RENDER-002 — Render Complete Solfège Scale

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | End-to-End |
| Component | OfflineRenderer |
| Requirement(s) Covered | SRS-CORE-001, SRS-API-004 |

**Steps**

- Render C4 through C5.
- Inspect the rendered output.
- Verify the seven syllables and final octave repetition.

**Expected Results**

- The composition contains the expected Do, Re, Mi, Fa, Sol, La, Ti, Do sequence.
- The final C5 is pitched one octave above C4.
- All events are rendered.

### TC-RENDER-003 — Render Multiple Tracks

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | System |
| Component | OfflineRenderer |
| Requirement(s) Covered | SRS-COMP-003, SRS-CHOIR-001 |

**Steps**

- Create a composition with multiple voice tracks.
- Render the composition.
- Inspect the master buffer.

**Expected Results**

- All configured tracks are rendered.
- Each track uses its assigned voice.
- Track timing is preserved.
- The output is a valid combined audio buffer.

### TC-RENDER-004 — Render Empty Composition

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Negative |
| Component | OfflineRenderer |
| Requirement(s) Covered | SRS-CORE-001, SRS-API-004 |

**Expected Results**

- A composition with no tracks or no events raises `ValidationError` (approved contract).
- No output is returned.
- No malformed WAV file is created.

### TC-RENDER-005 — Verify Repeated Rendering

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Regression |
| Component | OfflineRenderer |
| Requirement(s) Covered | SRS-SYN-005, SRS-REL-003 |

**Steps**

- Render the same composition twice.
- Use identical voice profiles and configuration.
- Enable deterministic mode.
- Compare the outputs.

**Expected Results**

- Identical inputs and deterministic settings produce reproducible results within the project's defined comparison criteria.

### TC-RENDER-006 — Verify Rendering Error Propagation

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | OfflineRenderer |
| Requirement(s) Covered | SRS-API-005, SRS-REL-001 |

**Steps**

- Configure an invalid voice.
- Submit a composition referencing that voice.
- Execute rendering.

**Expected Results**

- The rendering service reports a controlled error.
- The failure is not silently ignored.
- Diagnostic information identifies the affected track or voice.

### TC-RENDER-007 — Render a Composition to a WAV File

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Integration |
| Component | OfflineRenderer, WavOutputAdapter |
| Requirement(s) Covered | SRS-API-004, SRS-AUDIO-002, SRS-REL-001 |

**Steps**

- Render a composition with `render_to_wav` at 16 and 24 bits, mono and stereo.
- Read the file back with an independent reader.
- Repeat the render and compare the bytes.
- Submit invalid compositions, paths, bit depths and out-of-range masters.

**Expected Results**

- The file matches the rendered buffer and the requested format.
- Identical inputs produce identical bytes.
- An invalid bit depth is rejected before rendering.
- A failed render or write leaves no new file and does not alter an existing file.

*Scope (approved 2026-12-14): TC-RENDER-008 to TC-RENDER-011 verify that render options (`channels`, `clipping`) are validated before any work: one shared `validate_mix_options` (TDD 31.1), called by the mixer, `OfflineRenderer.render` (27.3) and `render_file` (34.1), using `tests/unit/test_render_option_validation.py`. This is an efficiency and feedback fix: output for valid options is unchanged and nothing wrong was ever written. It changes error precedence: an invalid option is now reported before an unknown voice, an empty composition or an unreadable input file. `seed`, `bit_depth`, `sample_rate` and the mixer's other checks are unchanged.*

### TC-RENDER-008 — Shared Option Validator

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Robustness |
| Component | svs.audio.mixer |
| Requirement(s) Covered | SRS-CORE-003, SRS-CLI-003, SRS-API-004, SRS-API-005 |

**Steps**

- Call `validate_mix_options` with valid and invalid channels and clipping, and compare its messages with `AudioMixer.mix`.

**Expected Results**

- Valid options (channels 1 or 2; `normalize`, `hard_clip`, `none`) are accepted; anything else raises `ConfigurationError` with the mixer's message; channels are checked before clipping.

### TC-RENDER-009 — Renderer Fails Fast

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Robustness |
| Component | OfflineRenderer |
| Requirement(s) Covered | SRS-CORE-003, SRS-CLI-003, SRS-API-004, SRS-API-005 |

**Steps**

- Render with invalid channels or clipping using a counting engine, alone and combined with other wrong arguments, and through `render_to_wav`.

**Expected Results**

- No event is synthesized and nothing is written; the message has no track or event prefix. The first wrong argument in the order composition type, seed, channels, clipping, then contents is reported (an option error now precedes an unknown voice or an empty composition); `render_to_wav` reports `bit_depth` first. Valid options render as before and a rejected call leaves the renderer usable and deterministic.

### TC-RENDER-010 — API Validates Before Parsing

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Robustness |
| Component | SolfegeVoiceSynthesizer |
| Requirement(s) Covered | SRS-CORE-003, SRS-CLI-003, SRS-API-004, SRS-API-005 |

**Steps**

- Call `render_composition` and `render_file` with invalid options, including a missing and a malformed input file.

**Expected Results**

- The options are rejected before any synthesis and, for `render_file`, before the file is read or parsed; with valid options a missing file is still a `ValidationError`.

### TC-RENDER-011 — Command Rejects Early

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Robustness |
| Component | svs render |
| Requirement(s) Covered | SRS-CORE-003, SRS-CLI-003, SRS-API-004, SRS-API-005 |

**Steps**

- Run `svs render` with `--channels 3`, `--channels 0` and `--clipping soft`, with an existing and a missing input file.

**Expected Results**

- Exit code 1 with one `error:` line, no output file, no parse and no synthesis, also for a missing input file; valid options still render; a non-numeric `--channels` stays a usage error (exit 2).

## 13.4 Public API

*Scope (approved 2026-12-11): TC-API-001 to TC-API-008 verify `svs.SolfegeVoiceSynthesizer` (TDD 34.1) as a facade over the parser, scheduler, renderer, registry and WAV adapter; output is compared with those components. Signal and WAV-determinism checks are not listening acceptance. The error guarantee covers ordinary Python inputs.*

### TC-API-001 — Synthesize a Note

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Integration |
| Component | SolfegeVoiceSynthesizer |
| Requirement(s) Covered | SRS-API-003 |

**Expected Results**

- A mono `AudioBuffer` at the configured sample rate is returned; pitch follows the note; velocity scales loudness; a reverb voice is longer by the decay time.
- The range policy and seed apply, and the output equals the renderer's for the same one-event composition.
- Invalid notes, durations, voices, velocities and seeds raise controlled errors.

### TC-API-002 — List and Retrieve Voices

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Functional |
| Component | SolfegeVoiceSynthesizer |
| Requirement(s) Covered | SRS-API-002 |

**Expected Results**

- `list_voices` returns sorted ids; `get_voice` returns the registry's profile; an unknown or non-string id raises `VoiceNotFoundError`.

### TC-API-003 — Validate Notes and Map Solfège

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Functional |
| Component | SolfegeVoiceSynthesizer |
| Requirement(s) Covered | SRS-FR-002, SRS-API-001 |

**Expected Results**

- `validate_note` returns the normalized note without a range check and raises `InvalidNoteError` otherwise; `map_solfege` returns the Fixed-Do syllable and raises `SolfegeMappingError` for accidentals.

### TC-API-004 — Render a Composition

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Integration |
| Component | SolfegeVoiceSynthesizer |
| Requirement(s) Covered | SRS-API-004 |

**Expected Results**

- The composition is scheduled and rendered, equal to the renderer's output; out-of-order events render as the ordered composition; channels, clipping and seed are passed through.
- A non-composition, an empty composition and an unknown voice raise controlled errors.

### TC-API-005 — Render a Composition File

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Integration |
| Component | SolfegeVoiceSynthesizer |
| Requirement(s) Covered | SRS-API-004, SRS-COMP-001 |

**Expected Results**

- The baseline file renders, equal to parse then render; string and `Path` inputs agree; beat input matches the same piece in seconds.
- A missing file, malformed JSON, an unknown voice or an invalid field raises a controlled error that names the problem.

### TC-API-006 — Export WAV

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Integration |
| Component | SolfegeVoiceSynthesizer |
| Requirement(s) Covered | SRS-AUDIO-002, SRS-API-004 |

**Expected Results**

- A readable PCM file of the requested bit depth and channel count is written with deterministic bytes.
- An invalid bit depth, buffer or path, or a buffer above full scale, raises a controlled error and writes nothing.

### TC-API-007 — API Error Reporting

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | SolfegeVoiceSynthesizer |
| Requirement(s) Covered | SRS-API-005, SRS-ERR-001, SRS-ERR-003 |

**Expected Results**

- Every public method and option rejects wrong types and out-of-range values with an `SVSError` subclass (never a native exception) and a message that identifies the problem; the instance stays usable.

### TC-API-008 — Public Surface and Construction

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Functional |
| Component | SolfegeVoiceSynthesizer, svs package |
| Requirement(s) Covered | SRS-API-001, SRS-API-002, SRS-API-005 |

**Expected Results**

- `svs.__all__` is exactly the documented names; DSP classes are not exported.
- The default voices are the shipped ones; outside a checkout a voices directory is required; invalid directories, sample rates and decay times raise controlled errors; voices are read once.

# 14. WAV Export and CLI Test Case Suite

## 14.1 WAV Export

*Scope (approved 2026-12-10): TC-WAV-001 to TC-WAV-007 verify the standalone `WavOutputAdapter` (TDD 32.3) only, with files read back by an independent reader. Renderer and API integration is verified separately by TC-RENDER-007 (`render_to_wav`) and TC-API-006 (`export_wav()`); only the CLI integration is pending, so the requirements it completes stay partial. A bad bit depth raises `ConfigurationError`; invalid buffers, paths, out-of-range samples and file-system failures raise `AudioError`.*

### TC-WAV-001 — Export Valid WAV File

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | End-to-End |
| Component | WAVExporter |
| Requirement(s) Covered | SRS-AUDIO-002 |

**Steps**

- Generate a valid AudioBuffer.
- Export it to a WAV file.
- Verify that the file exists.
- Open and inspect the file using an independent WAV reader.

**Expected Results**

- A valid plain-PCM WAV file is created (a `fmt ` and a `data` chunk, 44 bytes plus the sample data) and is readable by an independent reader.
- Audio data matches the buffer within half a code step (0.5 / full scale); output is deterministic.
- A file name must end in `.wav`; an existing file is replaced.

### TC-WAV-002 — Verify Sample Rate

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | Audio Format |
| Component | WAVExporter |
| Requirement(s) Covered | SRS-AUDIO-003 |

**Steps**

- Export audio at 44,100 Hz.
- Inspect WAV metadata.

**Expected Results**

- The file declares the buffer's sample rate (checked from 100 Hz to 192,000 Hz).

### TC-WAV-003 — Verify Channel Count

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Audio Format |
| Component | WAVExporter |
| Requirement(s) Covered | SRS-AUDIO-004 |

**Steps**

- Export mono audio.
- Export stereo audio.
- Inspect the resulting metadata.

**Expected Results**

- The channel count matches the buffer (mono or stereo).
- Stereo samples are interleaved left then right and not swapped.

### TC-WAV-004 — Verify Output Duration

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Audio Format |
| Component | WAVExporter |
| Requirement(s) Covered | SRS-AUDIO-002 |

**Steps**

- Export a known-duration AudioBuffer.
- Inspect the WAV duration.
- Compare it with the buffer duration.

**Expected Results**

- The frame count and duration equal the source buffer's.

### TC-WAV-005 — Verify Invalid Output Path

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | WAVExporter |
| Requirement(s) Covered | SRS-ERR-001, SRS-SEC-003 |

**Steps**

- Specify an invalid or inaccessible output path.
- Attempt export.

**Expected Results**

- A controlled `AudioError` is raised for a missing parent directory (not created), a directory, an empty or null-containing path, a non-path, a name not ending in `.wav`, a non-buffer, or samples above full scale; nothing is written.
- A failure while writing or replacing leaves an existing file unchanged and no temporary file behind.
- The application does not report success when the file was not written.

### TC-WAV-006 — Verify Export Does Not Corrupt Source Buffer

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Regression |
| Component | WAVExporter |
| Requirement(s) Covered | SRS-REL-002 |

**Steps**

- Capture the source buffer before export.
- Export the buffer.
- Compare the source buffer afterward.

**Expected Results**

- Export does not mutate the source `AudioBuffer`, including when the export fails; two exports of one buffer are byte-identical.

### TC-WAV-007 — Verify Bit Depth

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Audio Format |
| Component | WavOutputAdapter |
| Requirement(s) Covered | SRS-AUDIO-002 |

**Steps**

- Export known sample values at 16-bit (the default) and 24-bit.
- Inspect the header, the raw bytes and the decoded codes.
- Request an unsupported bit depth.

**Expected Results**

- The header declares the configured bit depth; 16-bit is the default.
- Values convert as `rint(x * (2^(bits - 1) - 1))` with half-to-even rounding; 1.0 and -1.0 map to the largest codes and the most negative code is never used.
- Samples are little-endian (three bytes each at 24-bit), and exported codes round-trip exactly.
- A depth other than 16 or 24, or a boolean, raises `ConfigurationError`.

## 14.2 Command-Line Interface

*Scope (approved 2026-12-11): TC-CLI-001 to TC-CLI-007 verify `python -m svs` (TDD 35.2), in which `svs ...` is shorthand. The CLI forwards options to the API; `validate` checks the schema, voice ids and Fixed-Do mappability but does not guarantee a render (ranges and timeline limits apply at render time). A positional composition path is not supported. Packaging and a console script are not covered.*

### TC-CLI-001 — Verify Single-Note Synthesis Command

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | End-to-End |
| Component | CLI |
| Requirement(s) Covered | SRS-CLI-002 |

**Command**

svs sing --note C4 --duration 1.5 --voice alto --output do.wav

**Expected Results**

- Command executes successfully.
- C4 is mapped to Do.
- Audio is generated using the Alto voice profile.
- The output WAV file is created.

### TC-CLI-002 — Verify Composition Rendering Command

| Attribute | Value |
|---|---|
| Priority | Critical |
| Category | End-to-End |
| Component | CLI |
| Requirement(s) Covered | SRS-CLI-003 |

**Command**

svs render --input composition.json --output composition.wav

**Expected Results**

- The composition is loaded.
- Rendering completes successfully.
- The output WAV is generated.

### TC-CLI-003 — Verify Composition Validation Command

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Functional |
| Component | CLI |
| Requirement(s) Covered | SRS-CLI-003, SRS-COMP-006 |

**Command**

svs validate --input composition.json

**Expected Results**

- Valid input receives a successful validation result.
- Invalid input receives meaningful validation information.
- Validation does not unnecessarily initiate audio rendering.

### TC-CLI-004 — Verify Voice Listing Command

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Functional |
| Component | CLI |
| Requirement(s) Covered | SRS-CLI-004 |

**Command**

svs voices

**Expected Results**

- Available voice profiles are listed.
- The command does not require a composition input.

### TC-CLI-005 — Verify Missing CLI Arguments

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | CLI |
| Requirement(s) Covered | SRS-CLI-001, SRS-ERR-001 |

**Steps**

- Execute the synthesis command without a note.
- Execute the render command without an input file.
- Execute a command with invalid options.

**Expected Results**

- CLI reports the missing or invalid argument.
- Usage information is displayed where appropriate.
- The process exits with an appropriate non-success status.

### TC-CLI-006 — Verify Exit Codes, Streams and File Safety

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Negative |
| Component | CLI |
| Requirement(s) Covered | SRS-CLI-001, SRS-ERR-001, SRS-ERR-004, SRS-API-005 |

**Steps**

- Run commands with valid input, API errors, usage errors and an injected unexpected error.
- Fail a render before the write and fail the write itself, with and without an existing output file.
- Pass malformed numbers and well-formed out-of-range values.

**Expected Results**

- Exit code 0 on success, 1 for an `SVSError` (one `error:` line on stderr), 2 for usage errors, 3 for an unexpected error (no traceback); results go to stdout and problems to stderr.
- Malformed numeric syntax is a usage error; an out-of-range value is exit 1.
- A failed command writes nothing to stdout, creates no file and leaves an existing output file unchanged; `KeyboardInterrupt` is not swallowed.

### TC-CLI-007 — Verify Running as a Module

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | End-to-End |
| Component | CLI |
| Requirement(s) Covered | SRS-CLI-001 |

**Command**

python -m svs voices

**Expected Results**

- `python -m svs` runs the commands in a separate process, writes the files and returns the exit codes above.
- `python -m svs` needs no installation; the installed `svs` command is tested in 14.3 (TC-PKG-006).

## 14.3 Packaging

*Scope (approved 2026-12-11): TC-PKG-001 to TC-PKG-007 verify the installable package (TDD 43, TSD 50): metadata, the setuptools build, the `svs` console script, the shipped voice profiles and an offline wheel build and install into a bare directory, using `tests/unit/test_packaging.py`. The wheel cases need `setuptools` 77 or later and skip with a reason otherwise; CI installs the pinned version. They do not publish anything or run on macOS (the editable install is covered in 14.5); the CI package build (sdist and wheel) is covered in 14.4.*

### TC-PKG-001 — Project Metadata

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Packaging |
| Component | pyproject.toml |
| Requirement(s) Covered | SRS-MAINT-004, SRS-PORT-001 |

**Steps**

- Read `pyproject.toml`.
- Compare the version with `svs.__version__`.

**Expected Results**

- Name `solfege-voice-synthesizer`, `requires-python >=3.10`, Apache-2.0 with the LICENSE file and a README.
- NumPy (`numpy>=2.2`) is the only runtime dependency; development tools are not dependencies or extras.
- The version is a valid number equal to `svs.__version__`, which is not in `svs.__all__`; tool configuration is preserved.

### TC-PKG-002 — Build System

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Packaging |
| Component | pyproject.toml |
| Requirement(s) Covered | SRS-CLI-001, SRS-API-004 |

**Steps**

- Read the build-system and setuptools tables.

**Expected Results**

- The backend is `setuptools.build_meta` requiring `setuptools>=77`.
- `config/voices` is mapped to the package `svs.voices.profiles` and its `*.json` files are package data.

### TC-PKG-003 — Console Script

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Packaging |
| Component | svs.cli |
| Requirement(s) Covered | SRS-CLI-001 |

**Steps**

- Read `[project.scripts]` and resolve its target.

**Expected Results**

- The only script is `svs = svs.cli:main`; the target is `svs.cli.main`, which returns an exit code.

### TC-PKG-004 — Version and Typing Marker

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Packaging |
| Component | svs |
| Requirement(s) Covered | SRS-MAINT-004 |

**Steps**

- Run `--version` in process; check for `src/svs/py.typed`.

**Expected Results**

- `--version` prints `svs <version>` and returns 0; the empty `py.typed` marker exists.

### TC-PKG-005 — Wheel Contents and Metadata

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Packaging |
| Component | wheel |
| Requirement(s) Covered | SRS-CLI-001, SRS-API-004, SRS-MAINT-004 |

**Steps**

- Build a wheel offline from a temporary copy of the sources.
- Inspect the archive.

**Expected Results**

- The wheel is `solfege_voice_synthesizer-<version>-py3-none-any.whl` with every source module, `py.typed` and the four voice profiles byte for byte.
- Only `svs` and the `.dist-info` directory are present (no tests, docs or top-level `config`).
- The metadata records name, version, `Requires-Python`, the single NumPy requirement, the license and the LICENSE file; entry points list only `svs = svs.cli:main`.

### TC-PKG-006 — Installed Copy

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Installation |
| Component | wheel, svs CLI |
| Requirement(s) Covered | SRS-CLI-001, SRS-API-004, SRS-PORT-001 |

**Steps**

- Install the wheel into a bare directory (`pip install --target`), with no checkout on the import path.
- Import `svs`, list the default voices, and run `python -m svs` and the installed `svs` launcher.

**Expected Results**

- `svs` imports from the install location with the expected version; the default voices directory is the packaged `svs/voices/profiles` and lists the four voices.
- `python -m svs --version`, `voices` and `sing` work (the WAV starts with `RIFF`); the launcher runs `--version` and `voices`, and a usage error exits 2.

### TC-PKG-007 — Checkout Behavior Unchanged

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Packaging |
| Component | svs.api |
| Requirement(s) Covered | SRS-API-004 |

**Steps**

- Create the API object in a source checkout.

**Expected Results**

- The default voices directory is still `config/voices` and lists the four voices.

## 14.4 CI Package Build

*Scope (approved 2026-12-12): TC-CI-001 to TC-CI-009 verify that `.github/workflows/ci.yml` builds, installs and smoke-tests the package after the tests (TDD 44, TSD 51), using `tests/unit/test_ci_package_build.py`. They read the workflow file and run the same build command offline; they do not execute GitHub Actions. A green hosted run and the uploaded artifact are still needed before the CI package build counts as verified, and sdist installation, macOS and publishing are out of scope. Cases 008 and 009 need `build`, `pyyaml` and `setuptools` 77 or later (pinned in `requirements-dev.txt`); 009 skips with a reason when they are missing.*

### TC-CI-001 — Existing Pipeline Preserved

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI |
| Component | ci.yml |
| Requirement(s) Covered | SRS-MAINT-003 |

**Steps**

- Read the workflow.

**Expected Results**

- Triggers, the Ubuntu runner, the Python 3.10 and 3.14 matrix, read-only permissions, the 15-minute timeout and the four quality commands are unchanged.

### TC-CI-002 — Step Order

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI |
| Component | ci.yml |
| Requirement(s) Covered | SRS-CLI-001, SRS-MAINT-004 |

**Steps**

- List the steps.

**Expected Results**

- Build, smoke test and upload follow `Tests` in that order; none continues on error or is conditional except the upload.

### TC-CI-003 — Build Step

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI |
| Component | ci.yml |
| Requirement(s) Covered | SRS-MAINT-004 |

**Steps**

- Read the build step.

**Expected Results**

- It runs `.venv/bin/python -m build --no-isolation --outdir dist` with the pinned tools.

### TC-CI-004 — Smoke Test

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI |
| Component | ci.yml |
| Requirement(s) Covered | SRS-CLI-001, SRS-PORT-001 |

**Steps**

- Read the smoke-test step.

**Expected Results**

- A fresh environment outside the checkout installs `dist/*.whl` with its dependencies (no editable install, no requirements file, no `PYTHONPATH`).
- From a directory outside the repository it runs `svs --version`, `svs voices` (all four voices) and `svs sing`, and checks the WAV starts with `RIFF`.

### TC-CI-005 — Artifact Upload

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | CI |
| Component | ci.yml |
| Requirement(s) Covered | SRS-MAINT-004 |

**Steps**

- Read the upload step.

**Expected Results**

- `dist/` is uploaded once, from the Python 3.14 leg, as artifact `dist` for 7 days, and the step fails if no files are found.

### TC-CI-006 — Pinned Actions

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI |
| Component | ci.yml |
| Requirement(s) Covered | SRS-MAINT-004 |

**Steps**

- Read every `uses:` line.

**Expected Results**

- Each action is pinned to a full 40-character commit SHA with a version comment.

### TC-CI-007 — Nothing Published

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI |
| Component | ci.yml |
| Requirement(s) Covered | SRS-SEC-001 |

**Steps**

- Search the workflow text.

**Expected Results**

- No PyPI, twine, release, `id-token`, secret, `contents: write` or `pull_request_target` appears.

### TC-CI-008 — Pinned Build Tools

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI |
| Component | requirements-dev.txt |
| Requirement(s) Covered | SRS-MAINT-004 |

**Steps**

- Read the development requirements.

**Expected Results**

- `build==1.6.1`, `setuptools==84.2.1` and `pyyaml==6.0.3` are pinned exactly.

### TC-CI-009 — The Build Works

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI |
| Component | build, wheel, sdist |
| Requirement(s) Covered | SRS-CLI-001, SRS-MAINT-004 |

**Steps**

- Run the workflow's build command offline in a temporary copy of the sources.

**Expected Results**

- Exactly one sdist and one wheel are produced.
- The sdist holds every source module, the voice profiles, LICENSE, README, `pyproject.toml` and `py.typed`; the wheel built from it ships the voices and the `svs` entry point.

## 14.5 Editable Install

*Scope (approved 2026-12-12): TC-EDIT-001 to TC-EDIT-006 verify `pip install -e` of a temporary copy of the checkout (TDD 43.1), using `tests/unit/test_editable_install.py`. TC-EDIT-001 to 005 share one fresh virtual environment; TC-EDIT-006 uses a second for uninstall. Each environment sees only copies of the NumPy and setuptools files (no network, and no host `svs`: it must fail `import svs` before the install). The tests need pip 21.3 or later (PEP 660) and `setuptools` 77 or later, and skip with a reason otherwise. Only setuptools' default (non-strict) editable mode on the host platform is tested; strict mode, sdist installation and macOS are out of scope.*

### TC-EDIT-001 — Editable Metadata

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Installation |
| Component | pip, pyproject.toml |
| Requirement(s) Covered | SRS-PORT-001, SRS-MAINT-004 |

**Steps**

- Run `pip install --no-deps --no-build-isolation -e` on the copy.
- Run `pip show -f`.

**Expected Results**

- The install succeeds; pip reports the project version and the copy as the editable project location.
- The copy gains no `build` directory and no packaged voices directory.

### TC-EDIT-002 — Import Location

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Installation |
| Component | svs |
| Requirement(s) Covered | SRS-PORT-001, SRS-MAINT-004 |

**Steps**

- Import `svs` from a directory outside the checkout.

**Expected Results**

- `svs` is imported from the copy's `src` and reports the project version.

### TC-EDIT-003 — Default Voices

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Installation |
| Component | svs.api |
| Requirement(s) Covered | SRS-API-004 |

**Steps**

- Read `DEFAULT_VOICES_DIRECTORY` and list the voices.

**Expected Results**

- The default directory is the copy's `config/voices` and lists the four voices.

### TC-EDIT-004 — Commands

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Installation |
| Component | svs CLI |
| Requirement(s) Covered | SRS-CLI-001 |

**Steps**

- Run `svs --version`, `python -m svs --version`, `svs voices` and `svs sing` from outside the checkout.

**Expected Results**

- Both entry paths print `svs <version>`; the voices are listed; `sing` writes a WAV that starts with `RIFF`.

### TC-EDIT-005 — Edits Are Live

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Installation |
| Component | svs |
| Requirement(s) Covered | SRS-API-004, SRS-MAINT-004 |

**Steps**

- Change `__version__`, add a module under `svs`, and add a voice profile in `config/voices`, each without reinstalling; restore afterwards.

**Expected Results**

- The new version, the new module and the new voice are seen by the next process; the originals are seen again after restoring.

### TC-EDIT-006 — Uninstall

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Installation |
| Component | pip |
| Requirement(s) Covered | SRS-PORT-001 |

**Steps**

- Uninstall the distribution from a second environment.

**Expected Results**

- `import svs` fails, the `svs` launcher is removed and the sources are left in place.

## 14.6 Listening Evaluation Protocol

*Scope (approved 2026-12-14): TC-LISTEN-001 to TC-LISTEN-008 verify the listening evaluation protocol (TDD 42.5) with `tests/unit/test_listening_protocol.py`: the stimulus package, the blank form, the scorer and the command line. They verify the instrument, not the sound. They do not replace a listening evaluation, which stays a manual step by a reviewer; no session has been held, so SRS-SYN-003, SRS-SYN-004, SRS-EXP-002, SRS-EXP-003, SRS-EXP-005 and SRS-CHOIR-004 stay Partial. The protocol is not blind, and the first test run builds the package (about 10 seconds).*

### TC-LISTEN-001 — Public Contract

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Process |
| Component | svs.evaluation |
| Requirement(s) Covered | SRS-SYN-003, SRS-SYN-004, SRS-EXP-002, SRS-EXP-003, SRS-EXP-005, SRS-CHOIR-004, SRS-CORE-003 |

**Steps**

- Inspect `CATEGORIES`, `MIN_PASSING_SCORE`, `REQUIREMENTS` and `svs.__all__`.

**Expected Results**

- Eleven categories (the ten of QA 17.7 plus Stereo Placement), a minimum passing score of 3 and the category-to-requirement map are fixed; the module is not part of the public API.

### TC-LISTEN-002 — Stimulus Package

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Process |
| Component | svs.evaluation |
| Requirement(s) Covered | SRS-SYN-003, SRS-SYN-004, SRS-EXP-002, SRS-EXP-003, SRS-EXP-005, SRS-CHOIR-004 |

**Steps**

- Build a package into a new directory, twice, and with other seeds, sample rates and voice directories.
- Read the WAV files with the standard library and compare them with the manifest.

**Expected Results**

- Exactly 22 WAV files, a manifest and a blank form are written; each WAV matches its manifest hash, size, level and channel count; every category is covered; syllable stimuli sing the syllable they are named for and every note is in range.
- The package is byte-identical for the same inputs; the manifest has no timestamps, paths or personal data.
- A non-empty directory is refused and left alone; a failed build leaves no directory.

### TC-LISTEN-003 — Stimuli Differ As Named

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Audio Quality |
| Component | svs.evaluation |
| Requirement(s) Covered | SRS-EXP-002, SRS-EXP-003, SRS-EXP-005, SRS-CHOIR-004 |

**Steps**

- Measure the A/B stimuli: pitch swing, 4 to 8 kHz energy share, tail length, channel centroids.

**Expected Results**

- Vibrato-on swings the fundamental well beyond vibrato-off; breathiness rises from none to default to high; reverb-on keeps a tail; the stereo chord has the recorded pans and the high voice is left. These are signal proxies; they say nothing about how the stimuli sound.

### TC-LISTEN-004 — Blank Form

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Process |
| Component | svs.evaluation |
| Requirement(s) Covered | SRS-CORE-003 |

**Steps**

- Read the generated form.

**Expected Results**

- The form carries the manifest digest, empty reviewer fields, the 1 to 5 scale and one unscored row per stimulus and category (48).

### TC-LISTEN-005 — Record Validation and Package Integrity

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Process |
| Component | svs.evaluation |
| Requirement(s) Covered | SRS-CORE-003 |

**Steps**

- Submit valid and invalid records; modify, remove and rename package files.

**Expected Results**

- A complete record is accepted; each malformed field, score, comment, reviewer detail, unknown key, duplicate, missing row, wrong digest or missing/altered score scale is rejected with a located message.
- A modified or missing WAV, or a manifest file name that is not a plain `.wav` name, is rejected before any score is accepted; extra files are ignored. Inputs and the package are never modified.

### TC-LISTEN-006 — Scoring Rule

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Process |
| Component | svs.evaluation |
| Requirement(s) Covered | SRS-SYN-003, SRS-SYN-004, SRS-EXP-002, SRS-EXP-003, SRS-EXP-005, SRS-CHOIR-004, SRS-CORE-003 |

**Steps**

- Score records with one low score in each mapped category.

**Expected Results**

- Any 1 gives Fail, otherwise any 2 gives Needs Review, otherwise Pass (3 is acceptable); a low score marks only its own requirement; unmapped categories affect only the overall result; the summary is immutable and reports `blind` as false.

### TC-LISTEN-007 — Command Line

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Process |
| Component | svs.evaluation |
| Requirement(s) Covered | SRS-CORE-003 |

**Steps**

- Run `prepare` and `summarize` through `main` and `python -m svs.evaluation`.

**Expected Results**

- `summarize` prints `result:`, `blind: no` and one line per requirement and exits 0 even for Fail; an invalid record or a modified stimulus exits 1 with one `error:` line; usage errors exit 2; `prepare` refuses a non-empty directory.

### TC-LISTEN-008 — Shipped Voices

| Attribute | Value |
|---|---|
| Priority | Low |
| Category | Process |
| Component | svs.evaluation |
| Requirement(s) Covered | SRS-CORE-003 |

**Steps**

- List the voices used by the default package.

**Expected Results**

- The default package uses the four shipped voices.

## 14.7 Hosted CI Confirmation

*Scope (approved 2026-12-14): TC-CIHOST-001 to TC-CIHOST-006 verify the checker for the evidence of a hosted CI run (TDD 44.2) with `tests/unit/test_ci_confirmation.py`, using synthetic documents in the published GitHub REST shape. They do not confirm that any real run happened or passed: hosted CI stays unconfirmed until a person fetches a real run's three documents, verifies them with this tool and records the result in the log. The expected repository and workflow id must come from outside the evidence (the repository's Actions page); values copied from the run JSON prove nothing. The result is existence evidence for one commit on Linux with Python 3.10 and 3.14; it does not cover macOS, Windows, sdist installation, release or the contents of the artifact, and it does not change the RTM.*

**Procedure for the first live run (manual).** Save `GET /repos/{owner}/{repo}/actions/runs/{id}`, `.../runs/{id}/jobs` and `.../runs/{id}/artifacts` as JSON files (a browser works for a public repository; a private one needs an authenticated request, which this tool never makes). Run `python -m svs.ci_confirmation verify --run run.json --jobs jobs.json --artifacts artifacts.json --commit <40-hex sha> --repository OWNER/NAME --workflow-id N`. If the tool reports a malformed field, the real API shape differs from the fixtures: fix the verifier and fixtures together before recording anything. Record the printed result, the run number and the date in the handoff log.

### TC-CIHOST-001 — Expectations Match the Workflow

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI evidence |
| Component | svs.ci_confirmation |
| Requirement(s) Covered | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |

**Steps**

- Compare the module's job names, named steps and artifact name with `.github/workflows/ci.yml`; inspect the module's imports.

**Expected Results**

- The expected job names are the workflow's matrix names, the named steps equal the workflow's named steps in order, and the artifact is the one the workflow uploads.
- The module is not part of the public API and imports no network library and reads no environment variable.

### TC-CIHOST-002 — Good Evidence Is Confirmed

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI evidence |
| Component | svs.ci_confirmation |
| Requirement(s) Covered | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |

**Steps**

- Verify well-formed evidence for a successful run of the right repository, workflow and commit.

**Expected Results**

- The run is confirmed with no findings; the facts describe the run; push and pull_request are accepted; the repository name is compared without regard to case; a fork's pull request is bound by the base repository; extra fields and steps are ignored; a re-run is confirmed but noted.
- Every result carries the same scope line; inputs are not modified; the result is immutable.

### TC-CIHOST-003 — Insufficient Evidence Is Not Confirmed

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI evidence |
| Component | svs.ci_confirmation |
| Requirement(s) Covered | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |

**Steps**

- Break one thing at a time: run name, path, commit, repository, workflow id, event, status, conclusion, each job, step, runner label, the upload step on each Python version, and the artifact (missing, extra, wrong name, expired, empty, from another run).

**Expected Results**

- The result is not confirmed and names the failed check; several failures are all listed; findings contain no URLs.

### TC-CIHOST-004 — Malformed Evidence Is an Error

| Attribute | Value |
|---|---|
| Priority | High |
| Category | CI evidence |
| Component | svs.ci_confirmation |
| Requirement(s) Covered | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |

**Steps**

- Submit documents of the wrong shape, and invalid expected commit, repository or workflow id.

**Expected Results**

- A `ValidationError` names the field; a wrong file never looks like a failed run. A commit must be 40 lowercase hex digits, a repository `OWNER/NAME`, a workflow id a positive integer.

### TC-CIHOST-005 — Command Line

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | CI evidence |
| Component | svs.ci_confirmation |
| Requirement(s) Covered | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |

**Steps**

- Run `verify` through `main` with good, failing, malformed, missing, oversized and wrongly identified evidence.

**Expected Results**

- Confirmed runs print `confirmed: yes`, the facts and the scope line and exit 0; others print `confirmed: no`, one `finding:` line per failed check and the scope line and exit 1; malformed input, an unreadable or oversized file or an invalid identity gives one `error:` line and exit 1; usage errors exit 2; files are not modified.

### TC-CIHOST-006 — As a Module

| Attribute | Value |
|---|---|
| Priority | Low |
| Category | CI evidence |
| Component | svs.ci_confirmation |
| Requirement(s) Covered | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |

**Steps**

- Run `python -m svs.ci_confirmation verify ...` from another directory.

**Expected Results**

- It runs as a module with the same output.

## 14.8 Peak Memory Measurement

*Scope (approved 2026-12-14): TC-MEM-001 to TC-MEM-005 measure the peak memory of the reverb and the renderer (TDD 42.6) with `tests/unit/test_memory_peak.py` and the child process `tests/unit/memory_probe.py`. They are regression ceilings, not an approved memory requirement (most ceilings are 15 to 32 percent above the values measured in the environment that set them; the one-voice reverb ceiling is based on Windows values and is about 10.5 percent above the WSL2 value; the basis per configuration is in TDD 42.6): no requirement sets an acceptable memory limit, so a passing result does not mean the use is acceptable. They characterize the current code and do not change it. Measured on Windows with Python 3.14 and NumPy 2.5.5 using the peak working set; A second Linux environment (Ubuntu on WSL2, Python 3.14.4, NumPy 2.5.5, one run each) measured renders up to 20 percent higher than the hosted run, so the four-voice, four-voice stereo and stereo-against-mono ceilings became 22, 15 and 1.7, and the per-extra-track bound 2.2 (WSL2 measured 1.83). Linux (`VmHWM`) was first measured by the hosted CI run, which failed four budgets and led to this adjustment:  it measured higher in four places (reverb 10.34, render without reverb 8.47, four voices in stereo 10.48, 1.52 mono buffers per extra track), so those ceilings were raised to 12, 10, 12 and 2.0. The tests use reverb inputs of 4 to 40 MB (2^19 to 5,000,000 frames) and render outputs of 21 MB (mono, 60 s) or 42 MB (stereo), so the largest measured peak is about 0.4 GB; the factors quoted from 100 and 200 second renders (up to 142 MB of output) and from an 8.4 million frame reverb come from exploratory runs outside the suite. Figures for the 2^25-frame limit are extrapolated from the measured linear factors and are estimates, not measurements: about 2.1 to 2.7 GB for the reverb alone, about 4 GB for a mono render of four reverb voices, and about 20 GB for 64 such tracks at the maximum length (these use the Windows factors; with the WSL2 factors they are about 4.9 GB and about 34 GB, also extrapolations). There is no estimator, limit or controlled rejection before allocation, so a large composition can still exhaust memory while every test passes. The runtime of the module is about 35 seconds.*

### TC-MEM-001 — Measurement Harness

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Resource Use |
| Component | ReverbEffect, OfflineRenderer |
| Requirement(s) Covered | SRS-EXP-003, SRS-CORE-003 |

**Steps**

- Run `tests/unit/memory_probe.py` for the reverb twice, each in a fresh process.

**Expected Results**

- The probe reports a positive extra peak and the input size, repeats within 15 percent, and exits non-zero on an unsupported platform (only Windows and Linux are measured).

### TC-MEM-002 — Reverb Peak Memory

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Resource Use |
| Component | ReverbEffect, OfflineRenderer |
| Requirement(s) Covered | SRS-EXP-003, SRS-CORE-003 |

**Steps**

- Measure `ReverbEffect.process` for 2^21, 3,000,000 and 5,000,000 frames, for 1,990,000 frames at decay 1.5 s and 10 s, and for 2^21 frames at 10 s.

**Expected Results**

- The extra peak is 3 to 12 times the input's bytes (measured 4.3 to 8.7 on Windows, up to 10.3 on hosted Linux); it is highest when the input plus the impulse response just passes a power of two (the FFT size doubles), which a longer decay time can also cause; it grows linearly with the input.

### TC-MEM-003 — Render Peak Memory

| Attribute | Value |
|---|---|
| Priority | High |
| Category | Resource Use |
| Component | ReverbEffect, OfflineRenderer |
| Requirement(s) Covered | SRS-EXP-003, SRS-CORE-003 |

**Steps**

- Measure `OfflineRenderer.render` of a 60-second mono composition: one voice without reverb, one with reverb, four with reverb, and four with reverb in stereo.

**Expected Results**

- The extra peak is within 10, 14, 22 and 15 times the output's bytes respectively (measured on Windows at 100 to 200 s: 6.3, 11.8, 14.8 and 7.7; hosted Linux at 60 s: 8.5 and 10.5 for the first and last; Ubuntu on WSL2 at 60 s: 8.6, 12.7, 18.2 and 12.5 for the four).

### TC-MEM-004 — What the Cost Depends On

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Resource Use |
| Component | ReverbEffect, OfflineRenderer |
| Requirement(s) Covered | SRS-EXP-003, SRS-CORE-003 |

**Steps**

- Compare the render configurations.

**Expected Results**

- Reverb adds 3 to 8 output-sized buffers; each extra track adds about one mono buffer, because every track's master stays in memory until the final mix; stereo costs at most 70 percent more than mono (1.38 on WSL2).

### TC-MEM-005 — Linear Scaling

| Attribute | Value |
|---|---|
| Priority | Medium |
| Category | Resource Use |
| Component | ReverbEffect, OfflineRenderer |
| Requirement(s) Covered | SRS-EXP-003, SRS-CORE-003 |

**Steps**

- Measure the same render at 30 and 60 seconds.

**Expected Results**

- The memory factor is the same within 20 percent: cost grows linearly with length.

# 15. Configuration, Error Handling, and Logging

## 15.1 Configuration Testing

### TC-CONFIG-001 — Load Default Configuration

**Requirement(s) Covered: SRS-MAINT-002**

**Expected Results**

- The application starts using valid built-in defaults.
- Required configuration fields are available.

### TC-CONFIG-002 — Load Configuration File

**Requirement(s) Covered: SRS-MAINT-002**

**Steps**

- Provide a valid JSON configuration file.
- Initialize the application.
- Verify the loaded settings.

**Expected Results**

- Configuration values are applied correctly.
- Unspecified values retain their defaults.

### TC-CONFIG-003 — Verify Configuration Precedence

**Requirement(s) Covered: SRS-MAINT-002**

**Precedence**

```
Default → Configuration File → Environment → Runtime
```

**Steps**

- Set a default value.
- Override it in a configuration file.
- Override it using an environment variable.
- Override it at runtime.
- Inspect the final effective value.

**Expected Results**

- The highest-precedence applicable value is used.
- The precedence order is consistent across supported configuration fields.

### TC-CONFIG-004 — Reject Invalid Configuration

**Requirement(s) Covered: SRS-MAINT-002, SRS-API-005**

**Expected Results**

- Invalid configuration values are detected.
- Error information identifies the invalid field.
- The application does not continue with corrupted configuration.

### TC-CONFIG-005 — Verify Missing Optional Configuration

**Requirement(s) Covered: SRS-MAINT-002**

**Expected Results**

- Optional configuration fields use documented defaults.
- Required configuration fields produce meaningful errors when missing.

## 15.2 Exception Handling

### TC-ERR-001 — Verify ValidationError

**Requirement(s) Covered: SRS-API-005, SRS-ERR-004**

**Expected Results**

- Invalid user input produces the documented ValidationError or a more specific subclass.

### TC-ERR-002 — Verify InvalidNoteError

**Requirement(s) Covered: SRS-ERR-001**

**Expected Results**

- Invalid musical note input produces InvalidNoteError.

### TC-ERR-003 — Verify VoiceRangeError

**Requirement(s) Covered: SRS-VOICE-004**

**Expected Results**

- Notes outside a voice's supported range produce VoiceRangeError when the configured policy requires rejection.

### TC-ERR-004 — Verify SolfegeMappingError

**Requirement(s) Covered: SRS-SOL-004**

**Expected Results**

- Unsupported or unresolvable mapping requests produce SolfegeMappingError.

### TC-ERR-005 — Verify SynthesisError

**Requirement(s) Covered: SRS-API-005**

**Expected Results**

- Synthesis failures are reported through the defined exception hierarchy.
- Internal implementation details are not unnecessarily exposed to end users.

### TC-ERR-006 — Verify AudioError

**Requirement(s) Covered: SRS-API-005**

**Expected Results**

- Audio buffer and WAV output failures produce meaningful audio-related errors.

### TC-ERR-007 — Verify Error Recovery

**Requirement(s) Covered: SRS-REL-001**

**Steps**

- Submit an invalid synthesis request.
- Capture the error.
- Submit a valid synthesis request using the same application instance.

**Expected Results**

- The invalid request fails safely.
- The subsequent valid request succeeds.
- The application remains in a usable state.

## 15.3 Logging

### TC-LOG-001 — Verify Error Logging

**Requirement(s) Covered: SRS-LOG-002**

**Expected Results**

- Errors are recorded with sufficient diagnostic context.
- Logs identify the relevant operation or component.

### TC-LOG-002 — Verify Successful Rendering Logging

**Requirement(s) Covered: SRS-LOG-001**

**Expected Results**

- Rendering operations can be diagnosed through appropriate log information.
- Logs do not excessively expose internal audio sample data.

### TC-LOG-003 — Verify Logging Configuration

**Requirement(s) Covered: SRS-LOG-003**

**Expected Results**

- Configured logging levels are respected.
- Disabled or reduced logging does not affect synthesis correctness.

# 16. Non-Functional Test Case Suite

## 16.1 Performance Testing

### TC-PERF-001 — Single-Note Rendering Performance

**Requirement(s) Covered: SRS-PERF-004**

**Objective:** Measure the time required to synthesize one note.

**Steps**

- Initialize the system.
- Synthesize a one-second note.
- Record rendering duration.
- Repeat the operation multiple times.
- Calculate average, median, and maximum duration.

**Expected Results**

- Rendering completes successfully.
- Execution time is recorded.
- Results are compared with the approved performance budget.

### TC-PERF-002 — Solfège Scale Rendering Performance

**Requirement(s) Covered: SRS-PERF-004**

**Objective:** Measure performance for an eight-note sequence.

**Steps**

- Render the baseline Solfège scale.
- Record elapsed time.
- Repeat under the same environment.

**Expected Results**

- Rendering completes within the approved budget.
- All events are rendered.
- No memory or processing failures occur.

### TC-PERF-003 — Multi-Track Rendering Performance

**Requirement(s) Covered: SRS-PERF-002**

**Objective:** Measure rendering performance with multiple tracks.

**Steps**

- Create a composition with multiple tracks.
- Increase the number of simultaneous events.
- Record rendering duration.
- Monitor memory consumption.

**Expected Results**

- Rendering completes successfully within the approved workload.
- Performance and memory consumption are recorded.
- No event loss or buffer corruption occurs.

### TC-PERF-004 — Long Composition Rendering

**Requirement(s) Covered: SRS-PERF-004**

**Objective:** Verify sustained offline rendering.

**Steps**

- Create a long composition using repeated note sequences.
- Render the composition.
- Monitor memory and CPU consumption.
- Verify the resulting output.

**Expected Results**

- Rendering completes without unexpected termination.
- Memory consumption remains within the approved resource budget.
- The final output is valid.

### TC-PERF-005 — Rendering Scalability

**Requirement(s) Covered: SRS-PERF-004**

**Objective:** Evaluate how rendering performance changes as composition complexity increases.

**Steps**

- Render a small composition.
- Render a medium composition.
- Render a large composition.
- Compare elapsed time and resource consumption.

**Expected Results**

- Performance characteristics are measurable.
- No unexpected nonlinear degradation occurs beyond the documented design expectations.

## 16.2 Reliability Testing

### TC-REL-001 — Repeated Synthesis Stability

**Requirement(s) Covered: SRS-REL-001**

**Steps**

- Synthesize the same note repeatedly.
- Monitor exceptions, memory, and buffer integrity.

**Expected Results**

- Repeated synthesis does not cause resource leakage or application instability.

### TC-REL-002 — Repeated Composition Rendering Stability

**Requirement(s) Covered: SRS-REL-003**

**Steps**

- Render the same composition repeatedly.
- Verify each output.
- Monitor memory consumption.

**Expected Results**

- All render operations complete or fail in a controlled manner.
- No progressive degradation is observed.

### TC-REL-003 — Recovery After Rendering Failure

**Requirement(s) Covered: SRS-REL-001, SRS-REL-002**

**Steps**

- Trigger a controlled rendering failure.
- Submit a valid composition.
- Verify successful recovery.

**Expected Results**

- The renderer remains usable after a failed request.
- Shared application state is not corrupted.

### TC-REL-004 — Configuration Reload Stability

**Requirement(s) Covered: SRS-MAINT-002**

**Steps**

- Load a valid configuration.
- Reload a different valid configuration.
- Perform synthesis.

**Expected Results**

- The new configuration is applied according to the reload contract.
- Existing rendering operations are not unexpectedly corrupted.

## 16.3 Portability Testing

### TC-PORT-001 — Verify Windows Execution

**Requirement(s) Covered: SRS-PORT-001**

**Expected Results**

- Core synthesis and WAV export operate in the approved Windows environment.

### TC-PORT-002 — Verify macOS Execution

**Requirement(s) Covered: SRS-PORT-001**

**Expected Results**

- Core synthesis and WAV export operate in the approved macOS environment.

### TC-PORT-003 — Verify Ubuntu Execution

**Requirement(s) Covered: SRS-PORT-001**

**Expected Results**

- Core synthesis and WAV export operate in the approved Ubuntu environment.

### TC-PORT-004 — Verify Debian Execution

**Requirement(s) Covered: SRS-PORT-001**

**Expected Results**

- Core synthesis and WAV export operate in the approved Debian environment.

### TC-PORT-005 — Verify Path Handling Across Platforms

**Requirement(s) Covered: SRS-PORT-002**

**Steps**

- Use valid platform-specific paths.
- Load configuration files.
- Export WAV output.
- Verify file access.

**Expected Results**

- Path handling follows the platform's conventions.
- File operations do not depend on hardcoded platform-specific separators.

## 16.4 Security and Dependency Testing

The initial offline synthesis architecture has a relatively limited external attack surface. Nevertheless, input and dependency controls remain important.

### TC-SEC-001 — Validate Composition Input Safety

**Requirement(s) Covered: SRS-SEC-002**

**Steps**

- Submit malformed JSON.
- Submit unexpectedly large composition input.
- Submit unusual strings in metadata fields.
- Verify parser behavior.

**Expected Results**

- Input is parsed as data.
- Unexpected content is not executed as code.
- Invalid data is rejected or safely handled.

### TC-SEC-002 — Verify Configuration Input Safety

**Requirement(s) Covered: SRS-SEC-002**

**Expected Results**

- Configuration files are parsed as data.
- Configuration values cannot unexpectedly execute arbitrary code.

### TC-SEC-003 — Verify Dependency Integrity

**Requirement(s) Covered: SRS-SEC-001**

**Steps**

- Inspect the dependency lock or pinned dependency configuration.
- Execute dependency and vulnerability checks.
- Record findings.

**Expected Results**

- Dependencies are identifiable and reproducible.
- Known vulnerabilities are assessed and addressed according to project policy.

### TC-SEC-004 — Verify Output Path Handling

**Requirement(s) Covered: SRS-SEC-003**

**Expected Results**

- Output operations respect the application's documented file access boundaries.
- Invalid or unauthorized paths fail safely.

# 17. Audio Quality Evaluation Plan

## 17.1 Purpose

Audio quality testing verifies that the system produces signals that are technically valid and perceptually consistent with the intended Solfège vocal synthesis behavior.

Audio quality cannot be established solely through successful execution or valid WAV metadata.

Both numerical analysis and listening evaluation are required.

## 17.2 Objective Audio Measurements

| Metric | Purpose |
|---|---|
| Sample Rate | Verify output sampling configuration |
| Duration | Verify rendered event timing |
| Peak Amplitude | Detect excessive amplitude |
| RMS Amplitude | Measure average signal energy |
| Fundamental Frequency | Verify pitch accuracy |
| Frequency Spectrum | Verify harmonic and formant behavior |
| Harmonic Distribution | Verify harmonic configuration |
| Modulation Rate | Verify vibrato |
| Modulation Depth | Verify vibrato intensity |
| Noise Content | Verify breathiness |
| Envelope Shape | Verify ADSR |
| Clipping Count | Detect signal clipping |
| Invalid Sample Count | Detect NaN or infinity |
| Silence Regions | Verify timing and expected inactive regions |

## 17.3 Pitch Verification

Pitch verification should compare the generated signal's estimated fundamental frequency with the expected note frequency.

For a generated note:

```
[
f = 440 \times 2^{(m-69)/12}
]
```

Where:

- (f) is the expected frequency.
- (m) is the MIDI note number.
- 440 Hz is the default A4 reference.

The test should use an analysis window appropriate to the note duration and avoid interpreting transient attack regions as stable pitch.

The allowable pitch error must be established as a project acceptance threshold. The initial implementation should record measured error rather than assume an unapproved tolerance.

## 17.4 Harmonic Verification

For a fundamental frequency (f_0), harmonic components are expected at integer multiples:

```
[
f_n = n f_0
]
```

The test should verify:

- Fundamental frequency presence.
- Configured harmonic presence.
- Harmonic amplitude relationships.
- Absence of unintended excessive components.
- Behavior near the Nyquist limit.

## 17.5 Formant Verification

Formant testing should examine the spectral envelope of the generated signal.

For each configured vowel:

- Confirm that the appropriate formant configuration is used.
- Compare the resulting spectral envelope.
- Verify that the output remains stable.
- Conduct listening evaluation.

The project should maintain version-controlled formant configuration fixtures so that changes can be evaluated consistently.

## 17.6 ADSR Verification

ADSR tests should examine the amplitude envelope over time.

The test should identify:

- Attack onset.
- Attack completion.
- Decay transition.
- Sustain region.
- Release onset.
- Release completion.

The expected envelope must be derived from the configured ADSR values and the implementation's documented timing model.

## 17.7 Listening Evaluation

Listening evaluation should include the following categories:

| Evaluation Category | Evaluation Criteria |
|---|---|
| Pitch | Note sounds consistent with the intended musical pitch |
| Solfège Identity | Output corresponds to the intended syllable |
| Vowel Quality | Vowel characteristics are perceptibly distinguishable |
| Consonant Articulation | Initial and final consonants are appropriately represented |
| Envelope | Note onset and release sound controlled |
| Vibrato | Modulation is appropriate to configured settings |
| Breathiness | Noise contribution is controlled |
| Effects | Reverb and other effects are not excessively intrusive |
| Artifacts | No unwanted clicks, pops, or discontinuities |
| Stereo Placement | Voices sit at their intended positions in a stereo mix (added 2026-12-14; SRS-CHOIR-004) |
| Overall Quality | Output is acceptable for the intended prototype stage |

Listening evaluation should use consistent playback equipment and documented volume settings.

The repeatable form of this evaluation (a fixed stimulus package, a form and a scorer) is defined in 14.6; the scoring rule is in QMP 49.1. Free-text comments are written by the reviewer and are not screened, so they should not contain names or contact details.

## 17.8 Audio Quality Baselines

The initial release should establish reference audio for:

- Do
- Re
- Mi
- Fa
- Sol
- La
- Ti
- A complete ascending scale
- A descending scale
- Multiple simultaneous notes
- Each initial voice profile
- ADSR variations
- Vibrato variations
- Breathiness variations
- Reverb-enabled and reverb-disabled output

Golden audio fixtures should include:

- Source composition.
- Voice profile.
- Solfège mapping configuration.
- Synthesis configuration.
- Sample rate.
- Random seed, if applicable.
- Software version.
- Expected audio metadata.

Exact waveform comparison should only be used when the rendering configuration and implementation are deterministic. Otherwise, compare signal properties and use listening evaluation.

# 18. Regression Testing

## 18.1 Purpose

Regression testing ensures that new functionality, defect corrections, refactoring, and dependency changes do not break previously validated behavior.

## 18.2 Regression Test Categories

| Category | Minimum Regression Coverage |
|---|---|
| Musical Input | Note parsing and validation |
| Frequency | MIDI conversion and pitch relationships |
| Solfège | Complete Fixed-Do mapping |
| Phonetics | Seven syllable decompositions |
| Voice | Profile loading and range validation |
| Synthesis | Single-note generation |
| DSP | Harmonics, formants, ADSR, vibrato, breathiness |
| Mixing | Sequential and simultaneous notes |
| Composition | JSON parsing and scheduling |
| Rendering | Single-track and multi-track rendering |
| WAV | Export and metadata validation |
| CLI | Main commands and invalid arguments |
| Errors | Exception handling and recovery |

## 18.3 Regression Execution Triggers

Regression testing should be executed when:

- Note parsing changes.
- Frequency calculation changes.
- Solfège mapping changes.
- Phonetic definitions change.
- Voice profile configuration changes.
- Synthesis algorithms change.
- DSP processing changes.
- Mixing logic changes.
- Composition timing changes.
- WAV export changes.
- Dependencies are upgraded.
- Python versions are changed.
- Platform support is modified.

## 18.4 Golden Audio Regression

The project should maintain approved audio reference files.

Regression comparisons may include:

- Duration differences.
- Peak amplitude differences.
- RMS differences.
- Fundamental frequency differences.
- Harmonic distribution differences.
- Spectral envelope differences.
- Sample-level comparison where deterministic.

Changes to golden audio should require review and approval.

# 19. Automated Testing Strategy

## 19.1 Recommended Test Structure

```
tests/
├── unit/
│   ├── test_note_parser.py
│   ├── test_frequency_resolver.py
│   ├── test_solfege_mapper.py
│   ├── test_phonetic_resolver.py
│   ├── test_voice_registry.py
│   ├── test_voice_range_validator.py
│   ├── test_audio_buffer.py
│   ├── test_oscillator.py
│   ├── test_harmonic_generator.py
│   ├── test_envelope_generator.py
│   ├── test_formant_processor.py
│   ├── test_vibrato_processor.py
│   ├── test_breathiness_processor.py
│   └── test_mixer.py
│
├── integration/
│   ├── test_note_to_solfege.py
│   ├── test_phonetic_pipeline.py
│   ├── test_vocal_synthesis.py
│   ├── test_voice_processing.py
│   ├── test_composition_parser.py
│   ├── test_composition_scheduler.py
│   ├── test_offline_renderer.py
│   └── test_wav_export.py
│
├── audio/
│   ├── test_pitch_accuracy.py
│   ├── test_harmonic_content.py
│   ├── test_formant_characteristics.py
│   ├── test_adsr_envelope.py
│   ├── test_vibrato.py
│   ├── test_breathiness.py
│   ├── test_clipping.py
│   └── test_audio_regression.py
│
├── system/
│   ├── test_single_note_workflow.py
│   ├── test_solfege_scale.py
│   ├── test_composition_rendering.py
│   ├── test_multi_track_rendering.py
│   └── test_cli_workflows.py
│
├── performance/
│   ├── test_single_note_performance.py
│   ├── test_scale_performance.py
│   ├── test_polyphony_performance.py
│   └── test_long_composition_performance.py
│
├── regression/
│   ├── test_mapping_regression.py
│   ├── test_synthesis_regression.py
│   └── test_audio_baselines.py
│
├── fixtures/
│   ├── compositions/
│   ├── voices/
│   ├── mappings/
│   ├── audio/
│   └── expected/
│
└── conftest.py
```

## 19.2 Test Automation Requirements

Automated tests should:

- Execute without interactive input.
- Use controlled fixtures.
- Produce repeatable results where deterministic behavior is expected.
- Clearly identify failures.
- Preserve relevant logs.
- Avoid relying on local user-specific settings.
- Clean up temporary files.
- Verify audio output independently of synthesis execution status.

## 19.3 Example Automated Test

The following example illustrates a basic Fixed-Do mapping test.

```
import pytest

from svs.domain.notes import NoteParser
from svs.solfege.fixed_do import FixedDoMapper
```

@pytest.mark.parametrize(

```
    ("note_name", "expected_syllable"),
    [
        ("C4", "Do"),
        ("D4", "Re"),
        ("E4", "Mi"),
        ("F4", "Fa"),
        ("G4", "Sol"),
        ("A4", "La"),
        ("B4", "Ti"),
        ("C5", "Do"),
    ],
```

)

```
def test_fixed_do_mapping(note_name, expected_syllable):
    note = NoteParser.parse(note_name)

    mapper = FixedDoMapper()

    result = mapper.map(note)

    assert result.syllable == expected_syllable
```

## 19.4 Example Audio Integrity Test

```
import numpy as np

def test_audio_buffer_contains_valid_samples(audio_buffer):
    samples = np.asarray(audio_buffer.samples)

    assert samples.size > 0
    assert np.isfinite(samples).all()

def test_audio_buffer_has_valid_sample_rate(audio_buffer):
    assert audio_buffer.sample_rate > 0

def test_audio_buffer_peak_is_finite(audio_buffer):
    assert np.isfinite(audio_buffer.peak)
```

## 19.5 Continuous Integration Pipeline

Recommended CI sequence:

- Source checkout.
- Python environment setup.
- Dependency installation.
- Dependency integrity checks.
- Code formatting validation.
- Linting.
- Static type checking.
- Unit tests.
- Integration tests.
- Audio integrity tests.
- System tests.
- Regression tests.
- Performance smoke tests.
- Package build.
- Test report generation.
- Artifact retention.

Long-running listening evaluations and extended performance tests may run in scheduled or release-candidate pipelines rather than on every commit.

# 20. Requirements Traceability Matrix Alignment

The following matrix establishes test-suite coverage categories. Exact requirement IDs should be linked to these test cases using the approved RTM.

| Requirement Area | Primary Test Cases | Coverage |
|---|---|---|
| Musical Note Parsing | TC-NOTE-001 to TC-NOTE-006 | Valid, invalid, boundary, normalization |
| Frequency Resolution | TC-FREQ-001 to TC-FREQ-008 | Formula, tuning, boundaries |
| Fixed-Do Mapping | TC-SOL-001 to TC-SOL-005 | Complete mapping, octave independence |
| Phonetic Resolution | TC-PHON-001 to TC-PHON-007 | Syllable decomposition, timing, and validation |
| Voice Profiles | TC-VOICE-001 to TC-VOICE-008 | Loading, validation, range |
| Audio Buffer | TC-AUDIO-001 to TC-AUDIO-005 | Integrity and metadata |
| Oscillator and Harmonics | TC-OSC-001 to TC-OSC-005 | Pitch, amplitude, harmonics |
| Vocal Synthesis | TC-VOC-001 to TC-VOC-006 | Note synthesis and parameter validation |
| Formant Processing | TC-FORM-001 to TC-FORM-003 | Vowel configuration |
| ADSR | TC-ADSR-001 to TC-ADSR-006 | Envelope behavior |
| Vibrato | TC-VIB-001 to TC-VIB-015 | Rate, depth, delay, rendering |
| Breathiness | TC-BREATH-001 to TC-BREATH-004 | Noise blending and determinism |
| Effects | TC-FX-001 to TC-FX-004 | Reverb and processing order |
| Mixing | TC-MIX-001 to TC-MIX-007 | Timing, polyphony, clipping |
| Composition | TC-COMP-001 to TC-COMP-007 | Parsing, validation and baseline integration |
| Scheduling | TC-SCHED-001 to TC-SCHED-005 | Timing and overlap |
| Offline Rendering | TC-RENDER-001 to TC-RENDER-011 | Single and multi-track rendering, WAV rendering, early option validation |
| Public API | TC-API-001 to TC-API-008 | Facade, errors and exports |
| WAV Export | TC-WAV-001 to TC-WAV-007 | File validity and metadata |
| CLI | TC-CLI-001 to TC-CLI-007 | Command execution, exit codes, module entry |
| Packaging | TC-PKG-001 to TC-PKG-007 | Metadata, wheel, installed copy, console script |
| CI Package Build | TC-CI-001 to TC-CI-009 | Workflow steps, build, smoke test, pins |
| Editable Install | TC-EDIT-001 to TC-EDIT-006 | Developer install, live edits, uninstall |
| Listening Evaluation Protocol | TC-LISTEN-001 to TC-LISTEN-008 | Stimulus package, form, scorer, integrity |
| Hosted CI Confirmation | TC-CIHOST-001 to TC-CIHOST-006 | Evidence checker for a hosted run |
| Peak Memory | TC-MEM-001 to TC-MEM-005 | Reverb and render memory ceilings |
| Configuration | TC-CONFIG-001 to TC-CONFIG-005 | Configuration precedence |
| Error Handling | TC-ERR-001 to TC-ERR-007 | Exception behavior and recovery |
| Logging | TC-LOG-001 to TC-LOG-003 | Diagnostic output |
| Performance | TC-PERF-001 to TC-PERF-005 | Rendering performance |
| Reliability | TC-REL-001 to TC-REL-004 | Stability and recovery |
| Portability | TC-PORT-001 to TC-PORT-005 | Operating system compatibility |
| Security | TC-SEC-001 to TC-SEC-004 | Input, path, and dependency safety |

The QA team should maintain a detailed traceability report showing:

- Requirements with no associated tests.
- Tests with no associated requirements.
- Requirements with failed tests.
- Requirements with blocked tests.
- Requirements awaiting implementation.
- Requirements approved for release.

# 21. Defect Management

## 21.1 Defect Lifecycle

The recommended defect lifecycle is:

```
New → Triaged → Assigned → In Progress → Fixed → Retest → Verified → Closed
```

Additional states may include:

- Reopened.
- Deferred.
- Rejected.
- Duplicate.
- Cannot Reproduce.

## 21.2 Defect Severity

| Severity | Description | Example |
|---|---|---|
| Critical | Core functionality is unusable or output is fundamentally invalid. | Every note maps to the wrong Solfège syllable. |
| High | Major functionality is broken or important output is incorrect. | WAV rendering fails for all compositions. |
| Medium | A feature is impaired but a workaround exists. | Reverb configuration is ignored. |
| Low | Minor defect with limited impact. | Nonessential CLI formatting issue. |

## 21.3 Defect Priority

| Priority | Description |
|---|---|
| P1 | Must be fixed before release. |
| P2 | Should be fixed before release unless explicitly waived. |
| P3 | Can be scheduled for a subsequent release. |
| P4 | Minor enhancement or low-impact correction. |

Severity and priority should be assigned independently.

## 21.4 Defect Report Template

Defect ID:

Title:

Build Version:

Environment:

Test Case ID:

Requirement ID:

Severity:

Priority:

Status:

Reported By:

Date Reported:

Description:

Preconditions:

Steps to Reproduce:

Expected Result:

Actual Result:

Reproducibility:

Logs / Attachments:

Audio Artifact:

Root Cause:

Corrective Action:

Retest Result:

## 21.5 Audio Defect Evidence

Audio-related defects should include:

- Original composition input.
- Voice profile.
- Mapping configuration.
- Synthesis settings.
- Generated WAV file.
- Expected reference output, if available.
- Audio measurements.
- Relevant logs.
- Steps to reproduce.

# 22. Quality Metrics and Reporting

## 22.1 Test Execution Metrics

| Metric | Calculation |
|---|---|
| Test Execution Rate | Executed tests / Total applicable tests × 100 |
| Pass Rate | Passed tests / Executed tests × 100 |
| Fail Rate | Failed tests / Executed tests × 100 |
| Blocked Rate | Blocked tests / Applicable tests × 100 |
| Requirement Coverage | Requirements with tests / Total applicable requirements × 100 |
| Automation Coverage | Automated test cases / Total applicable test cases × 100 |
| Defect Density | Confirmed defects / Defined software size measure |
| Regression Pass Rate | Passed regression tests / Executed regression tests × 100 |

## 22.2 Audio Quality Metrics

Recommended metrics include:

- Pitch error in Hz or cents.
- RMS amplitude.
- Peak amplitude.
- Clipping count.
- Invalid sample count.
- Signal-to-noise ratio where applicable.
- Harmonic amplitude deviation.
- Formant configuration deviation.
- Envelope timing deviation.
- Rendering duration.
- Audio duration deviation.

## 22.3 Performance Metrics

Record:

- Average rendering time.
- Median rendering time.
- Maximum rendering time.
- Notes rendered per second.
- Tracks rendered per second.
- CPU utilization.
- Peak memory consumption.
- Output duration.
- Real-time factor for offline rendering.

The real-time factor can be calculated as:

```
[
RTF = \frac{\text{Rendering Time}}{\text{Audio Duration}}
]
```

An RTF below 1.0 indicates that the audio was rendered faster than its playback duration.

This is a useful performance indicator but should not be treated as a release requirement until the project establishes an approved threshold.

## 22.4 QA Reporting Frequency

| Report | Frequency |
|---|---|
| Unit Test Report | Every relevant CI execution |
| Integration Test Report | Every integration build |
| Regression Report | Every regression execution |
| Audio Quality Report | Every audio verification cycle |
| Defect Summary | At each QA status review |
| Performance Report | At planned performance milestones |
| Release Readiness Report | Before release approval |

# 23. Test Entry and Exit Criteria

## 23.1 Unit Testing Entry Criteria

- Source code is available.
- Component interfaces are defined.
- Dependencies are installable.
- Test fixtures are available.
- Expected component behavior is documented.

## 23.2 Unit Testing Exit Criteria

- Critical component tests pass.
- No unresolved critical defects remain in the tested components.
- Invalid input behavior is verified.
- Relevant code coverage is recorded.
- Test failures have been reviewed.

## 23.3 Integration Testing Entry Criteria

- Required unit-tested components are available.
- Component contracts are implemented.
- Integration fixtures are available.
- Required configuration is established.

## 23.4 Integration Testing Exit Criteria

- Critical integration tests pass.
- Data flows correctly between components.
- Exceptions propagate appropriately.
- Audio buffers remain valid throughout the integrated pipeline.
- No unresolved critical integration defects remain.

## 23.5 System Testing Entry Criteria

- Integration testing is sufficiently complete.
- The application can execute end-to-end workflows.
- Test compositions and voice profiles are available.
- WAV export is implemented.
- Test environments are stable.

## 23.6 System Testing Exit Criteria

- Core synthesis workflows pass.
- Solfège mapping is correct.
- Composition rendering succeeds.
- WAV files are valid.
- Core error-handling scenarios pass.
- No unresolved critical defects remain.
- High-severity defects have an approved disposition.

## 23.7 Release Acceptance Criteria

A release candidate should satisfy the following baseline:

- All Critical-priority test cases pass.
- All core Fixed-Do mapping tests pass.
- All core frequency-resolution tests pass.
- Single-note synthesis passes.
- Complete Solfège scale rendering passes.
- Valid composition rendering passes.
- Multi-track rendering passes if included in the release.
- WAV export tests pass.
- Audio integrity tests pass.
- No unresolved critical defects remain.
- High-severity defects are resolved or formally accepted.
- Regression testing is completed.
- Required operating-system tests pass for the approved support matrix.
- Release documentation and test reports are available.

A release should not be approved solely because the application executes successfully. The output must also meet the approved musical, audio, and functional requirements.

# 24. Risk-Based Testing

## 24.1 Primary Quality Risks

| Risk ID | Risk | Impact | Testing Mitigation |
|---|---|---|---|
| RISK-001 | Incorrect note parsing | Incorrect downstream output | Extensive parser unit and boundary testing |
| RISK-002 | Incorrect frequency calculation | Incorrect pitch | Mathematical verification and pitch analysis |
| RISK-003 | Incorrect Solfège mapping | Wrong syllable generated | Complete mapping tests |
| RISK-004 | Incorrect phonetic decomposition | Incorrect syllable structure | Phonetic resolver tests |
| RISK-005 | Invalid voice profile | Synthesis failure | Profile validation |
| RISK-006 | Harmonic instability | Poor audio quality | Spectral and signal-integrity tests |
| RISK-007 | Formant processing defects | Indistinguishable or incorrect vowels | Formant analysis and listening tests |
| RISK-008 | ADSR discontinuities | Clicks or abrupt transitions | Envelope and audio artifact testing |
| RISK-009 | Vibrato instability | Unnatural pitch modulation | Modulation analysis |
| RISK-010 | Breathiness instability | Excessive noise or corrupted signal | Noise and signal-integrity tests |
| RISK-011 | Mixing overflow | Clipping and distortion | Peak and clipping tests |
| RISK-012 | Timing inaccuracies | Incorrect composition playback | Scheduler and duration tests |
| RISK-013 | Invalid WAV export | Unusable audio files | Independent WAV validation |
| RISK-014 | Performance degradation | Slow rendering | Performance and scalability testing |
| RISK-015 | Non-deterministic output | Unreliable regression testing | Seeded rendering and baseline testing |

## 24.2 Risk-Based Test Prioritization

The following areas should receive the highest initial test coverage:

- Note parsing and frequency resolution.
- Fixed-Do mapping.
- Phonetic resolution.
- Basic vocal synthesis.
- Audio buffer integrity.
- ADSR and formant processing.
- Composition timing.
- Mixing and polyphony.
- WAV export.
- Error handling.

These components directly affect whether the system can produce valid Solfège-driven audio.

# 25. Test Completion and Release Verification

## 25.1 Final QA Verification Checklist

### Core Musical Processing

- Valid musical notes parse correctly.
- Invalid musical notes are rejected.
- MIDI range 0–127 is validated.
- MIDI-to-frequency conversion is accurate.
- A4 resolves to 440 Hz.
- Fixed-Do mapping is correct.
- Octave changes preserve the correct Solfège syllable.
- Unsupported chromatic inputs follow documented behavior.

### Phonetic Processing

- Do resolves to d + o.
- Re resolves to r + e.
- Mi resolves to m + i.
- Fa resolves to f + a.
- Sol resolves to s + o + l.
- La resolves to l + a.
- Ti resolves to t + i.
- Invalid syllables are handled safely.

### Voice Profiles

- Voice profiles load correctly.
- Voice identifiers resolve correctly.
- Voice parameter constraints are enforced.
- Voice range validation works.
- Configured voice characteristics affect synthesis.

### Synthesis and DSP

- Oscillator generation is valid.
- Fundamental pitch is accurate.
- Harmonic generation is correct.
- Formant processing is applied.
- ADSR processing works.
- Vibrato processing works.
- Breathiness processing works.
- Reverb processing works.
- No invalid samples are produced.

### Composition and Mixing

- JSON compositions parse correctly.
- Invalid compositions are rejected.
- Event timing is preserved.
- Sequential notes render correctly.
- Simultaneous notes render correctly.
- Multiple tracks render correctly.
- Mixing prevents or detects unintended clipping.

### Audio Output

- Audio buffers have valid dimensions.
- Audio duration is correct.
- Sample rate is correct.
- WAV export succeeds.
- WAV metadata is correct.
- WAV files can be independently opened.
- Export does not corrupt the source buffer.

### Operational Quality

- CLI commands work.
- Configuration precedence is correct.
- Exceptions are meaningful.
- Logs contain useful diagnostics.
- Repeated rendering is stable.
- Performance results are recorded.
- Regression tests pass.
- Supported platform tests pass.

## 25.2 Release Verification Report

The final QA report should include:

| Report Section | Required Information |
|---|---|
| Release Identification | Version, build, release candidate |
| Test Environment | OS, Python version, dependencies |
| Test Execution Summary | Total, passed, failed, blocked, not run |
| Requirement Coverage | Requirement-to-test coverage |
| Functional Results | Musical, phonetic, voice, and rendering results |
| Audio Quality Results | Pitch, spectrum, envelope, clipping, listening evaluation |
| Performance Results | Rendering time and resource usage |
| Defect Summary | Open, closed, deferred, and critical defects |
| Regression Results | Regression pass rate and outstanding failures |
| Risk Assessment | Remaining release risks |
| Acceptance Decision | Approved, rejected, or conditionally approved |
| Approvals | QA, engineering, and product sign-off |

## 25.3 Release Approval

Release approval should be based on the documented exit criteria and evidence collected during test execution.

Recommended approval roles:

- QA Lead: Confirms test completion and quality evidence.
- Technical Lead: Confirms technical readiness.
- Product Owner: Confirms functional acceptance.
- Release Manager: Confirms release readiness and documentation.

# 26. Future Testing Considerations

As SVS evolves, the QA strategy should expand to cover additional capabilities.

## 26.1 Chromatic Solfège

Future testing should include:

- Sharp and flat note mappings.
- Chromatic syllable conventions.
- Enharmonic equivalence.
- Configurable mapping strategies.
- Mapping compatibility with existing Fixed-Do behavior.

## 26.2 Movable-Do Mapping

Future testing should verify:

- Key-aware tonic resolution.
- Major and minor mapping rules.
- Key signature handling.
- Modulation.
- Chromatic alterations.
- Consistency between musical context and syllable output.

## 26.3 MIDI Integration

Future tests should include:

- MIDI file parsing.
- NOTE_ON handling.
- NOTE_OFF handling.
- Velocity.
- Note duration.
- Event timing.
- Simultaneous MIDI events.
- Tempo changes.
- MIDI channel handling.
- Malformed MIDI input.

## 26.4 Real-Time Audio

Future real-time testing should cover:

- Audio callback stability.
- Buffer underruns.
- Buffer overruns.
- Event queue timing.
- Latency.
- Voice allocation.
- Note lifecycle.
- Concurrent event processing.
- CPU utilization.
- Device compatibility.

## 26.5 Sample-Based and Neural Synthesis

Future synthesis engines should be tested against the same high-level synthesis interface and acceptance contracts.

Additional testing should include:

- Model or sample loading.
- Model compatibility.
- Inference latency.
- Memory utilization.
- Output consistency.
- Artifact detection.
- Voice identity consistency.
- Reproducibility where supported.

## 26.6 REST, WebSocket, and GUI Interfaces

Future interface testing should include:

- API validation.
- Authentication and authorization where applicable.
- Request and response schemas.
- Concurrent requests.
- Error responses.
- WebSocket event ordering.
- GUI interaction workflows.
- Accessibility.
- Client/server compatibility.

## 26.7 SBC and Embedded Deployment

Future testing (no test cases are defined yet) should include:

- Install and import checks on each supported board and operating system, with recorded Python and NumPy versions.
- Resource-profile tests: limits lower than the canonical defaults are enforced, and a profile that raises them is rejected.
- Reference-vector conformance: output on the board compared with the desktop reference within a defined tolerance (float32 mode needs its own tolerance).
- Render-time and peak-memory measurements per board and per polyphony level.
- Audio output checks for USB, I2S or on-board devices, including underrun detection if real-time playback is attempted.
- For a microcontroller port (Arduino Nano ESP32): feasibility measurements first, then conformance to reference vectors for the reduced feature set.
- Thermal and sustained-load behavior on boards without active cooling.

Proposed test case IDs (reserved, not written): TC-EMB-001 to TC-EMB-006.

# 27. Final QA Strategy

The SVS QA strategy is based on a layered verification model in which musical correctness, phonetic correctness, signal integrity, and complete rendering behavior are independently tested and then validated together.

The recommended quality progression is:

- Establish correctness of the musical domain.
- Verify note parsing and frequency resolution.
- Verify Fixed-Do Solfège mapping.
- Verify phonetic decomposition.
- Establish valid audio buffer behavior.
- Verify oscillators and harmonic generation.
- Verify basic vocal synthesis.
- Validate formant and envelope processing.
- Validate vibrato, breathiness, and effects.
- Verify mixing and composition scheduling.
- Verify complete offline rendering.
- Verify WAV output.
- Establish automated regression baselines.
- Validate performance, reliability, and portability.
- Complete release acceptance testing.

The initial release should prioritize a reliable offline synthesis workflow before introducing more complex real-time, neural, or distributed capabilities.

A successful implementation must demonstrate that a musical note is consistently transformed into the correct Solfège syllable, resolved into the expected phonetic components, synthesized at the correct pitch, processed using the selected voice characteristics, and rendered into a valid audio output.

The QA Test Plan and Test Case Suite should remain a living project artifact. It should be updated whenever requirements, architecture, technical specifications, synthesis algorithms, or supported platform configurations change.

# Appendix A — Test Case Inventory

The following inventory provides a compact reference for the test cases defined in this document.

| Test Group | Test Case Range | Primary Coverage |
|---|---|---|
| Musical Notes | TC-NOTE-001–006 | Parsing, normalization, MIDI boundaries |
| Frequency | TC-FREQ-001–008 | Frequency calculation and validation |
| Solfège | TC-SOL-001–005 | Fixed-Do mapping |
| Phonetics | TC-PHON-001–007 | Phonetic decomposition, timing, duration validation |
| Voices | TC-VOICE-001–008 | Voice profiles and ranges |
| Audio Buffer | TC-AUDIO-001–005 | Buffer integrity |
| Oscillator | TC-OSC-001–005 | Oscillation and harmonics |
| Vocal Synthesis | TC-VOC-001–006 | Note synthesis |
| Formants | TC-FORM-001–003 | Vowel processing |
| ADSR | TC-ADSR-001–006 | Envelope generation |
| Vibrato | TC-VIB-001–005 | Pitch modulation |
| Breathiness | TC-BREATH-001–004 | Noise blending |
| Effects | TC-FX-001–004 | Audio effects |
| Mixing | TC-MIX-001–007 | Mixing and polyphony |
| Composition | TC-COMP-001–007 | Composition parsing |
| Scheduling | TC-SCHED-001–005 | Event timing |
| Rendering | TC-RENDER-001–007 | Offline rendering |
| Public API | TC-API-001–008 | Python API |
| WAV | TC-WAV-001–007 | Audio file export |
| CLI | TC-CLI-001–007 | Command-line workflows |
| Configuration | TC-CONFIG-001–005 | Configuration handling |
| Exceptions | TC-ERR-001–007 | Error handling |
| Logging | TC-LOG-001–003 | Diagnostic logging |
| Performance | TC-PERF-001–005 | Performance and scalability |
| Reliability | TC-REL-001–004 | Stability and recovery |
| Portability | TC-PORT-001–005 | Platform compatibility |
| Security | TC-SEC-001–004 | Input and dependency safety |

The inventory contains 111 individually identified test cases. Test execution records, actual results, defect references, and requirement mappings should be maintained in the project's QA tracking system or test management repository.

# Appendix B — Recommended Test Execution Schedule

| Development Phase | Test Activities | Completion Milestone |
|---|---|---|
| Phase 1: Project Skeleton | Environment, configuration, CI, initial unit tests | Build and test infrastructure established |
| Phase 2: Domain Models | Note parsing, validation, frequency, mapping | Musical domain verified |
| Phase 3: Phonetic Processing | Syllable and phoneme tests | Phonetic layer verified |
| Phase 4: Audio Infrastructure | Buffer, oscillator, harmonic tests | Valid audio generation established |
| Phase 5: Basic Synthesis | Single-note synthesis and pitch tests | Basic vocal output verified |
| Phase 6: DSP Processing | ADSR, formants, vibrato, breathiness, effects | DSP components verified |
| Phase 7: Voice Profiles | Profile loading and range validation | Voice configuration verified |
| Phase 8: Composition | JSON parsing, scheduling, timing | Composition processing verified |
| Phase 9: Offline Rendering | Single-track and multi-track tests | Rendering pipeline verified |
| Phase 10: WAV Export | File format and metadata tests | Audio export verified |
| Phase 11: CLI | Command and error handling tests | User-facing CLI verified |
| Phase 12: Stabilization | Regression, performance, portability, reliability | Release candidate ready |

# Appendix C — Suggested Quality Gates

| Gate | Required Verification |
|---|---|
| QG-01: Source Quality | Formatting, linting, type checking |
| QG-02: Domain Correctness | Note parsing, frequency, Solfège mapping |
| QG-03: Phonetic Correctness | All seven syllable decompositions |
| QG-04: Audio Integrity | Finite samples, valid buffers, correct metadata |
| QG-05: Synthesis Correctness | Fundamental pitch and harmonic generation |
| QG-06: DSP Correctness | ADSR, formants, vibrato, breathiness |
| QG-07: Rendering Correctness | Composition timing, track rendering, mixing |
| QG-08: Output Correctness | Valid WAV output |
| QG-09: Regression Stability | Approved regression suite passes |
| QG-10: Release Readiness | Acceptance criteria and approvals complete |

# Appendix D — Recommended Initial Quality Targets

The following values are proposed starting targets for project planning. They are not asserted to be previously approved product requirements. They should be reviewed and formally adopted before being used as mandatory release gates.

| Quality Measure | Proposed Initial Target |
|---|---|
| Critical test pass rate | 100% |
| Core functional test pass rate | 100% |
| Overall applicable test pass rate | At least 95% |
| Core requirement test coverage | 100% |
| Unit test line coverage | At least 80% |
| Core domain unit test coverage | At least 90% |
| Invalid audio sample count | 0 |
| Unexpected clipping | 0 |
| Fixed-Do mapping correctness | 100% |
| A4 frequency accuracy | Within numerical tolerance of 440 Hz |
| Composition timing | Within an approved sample-based tolerance |
| Critical open defects | 0 |
| High-severity open defects | 0 unless formally accepted |
| Deterministic regression | Reproducible with identical inputs and configuration |

Coverage percentages should be interpreted alongside test quality. High code coverage does not prove musical correctness or perceptual audio quality.

# Appendix E — Test Case Execution Record Template

Use the following template when executing individual test cases.

TEST EXECUTION RECORD

Test Case ID:

Test Case Title:

Requirement ID:

Test Build:

Execution Date:

Executed By:

Environment:

```
  Operating System:
  Python Version:
  Dependency Version:
  Sample Rate:
  Voice Profile:
  Configuration:
```

Preconditions:

```
  [ ]
```

Test Data:

```
  [ ]
```

Execution Steps:

```
  1.
  2.
  3.
```

Expected Results:

Actual Results:

Execution Status:

```
  Not Run / Pass / Fail / Blocked / Not Applicable
```

Defect ID:

Evidence:

```
  Log File:
  Audio File:
  Screenshot:
  Metrics:
```

Additional Notes:

# Appendix F — Audio Evaluation Record Template

AUDIO QUALITY EVALUATION

Evaluation ID:

Test Case ID:

Build Version:

Evaluation Date:

Evaluator:

Input:

```
  Musical Note:
  Solfège Syllable:
  Phonetic Sequence:
  Voice Profile:
  Duration:
  Velocity:
```

Synthesis Configuration:

```
  Sample Rate:
  ADSR:
  Formant Configuration:
  Vibrato:
  Breathiness:
  Effects:
```

Measured Results:

```
  Expected Fundamental:
  Measured Fundamental:
  Pitch Error:
  Peak Amplitude:
  RMS Amplitude:
  Duration:
  Clipping Count:
  Invalid Sample Count:
```

Listening Evaluation:

```
  Pitch Accuracy:
  Syllable Identity:
  Vowel Quality:
  Consonant Articulation:
  Envelope Quality:
  Vibrato Quality:
  Breathiness Quality:
  Effects Quality:
  Audible Artifacts:
```

Overall Result:

```
  Pass / Fail / Needs Review
```

Defect Reference:

Comments:

# Appendix G — Document Maintenance

This document should be maintained in coordination with the other SVS project documentation.

| Related Document | Relationship |
|---|---|
| Product Requirements Document (PRD) | Defines product capabilities and acceptance expectations |
| Software Requirements Specification (SRS) | Defines verifiable functional and non-functional requirements |
| Software Architecture Document (SAD) | Defines components and architectural boundaries tested here |
| Technical Design Document (TDD) | Defines implementation behavior and component-level test targets |
| Technical Specifications Document (TSD) | Defines technical parameters, formats, and interfaces |
| Requirements Traceability Matrix (RTM) | Links requirements to test cases and results |
| Quality Management Plan (QMP) | Establishes the broader quality management approach |
| QA Test Plan and Test Case Suite | Defines test execution and verification procedures |

Changes to any of these documents that affect system behavior should trigger a review of this test plan.

**End of Document**
