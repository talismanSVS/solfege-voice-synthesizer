# Quality Management Plan (QMP)

## Solfège Voice Synthesizer (SVS)

**Document Type: Quality Management Plan  
System: Solfège Voice Synthesizer (SVS)  
Alternative Name: Solfège Voice Synthesizer  
Abbreviation: SVS  
Version: 1.1  
Status: Draft  
Primary Implementation Language: Python  
Initial Rendering Mode: Offline  
Primary Audio Output: WAV  
Primary Musical Mapping: Fixed-Do Solfège**

# 1. Document Control

| Field | Value |
|---|---|
| Document Title | Quality Management Plan |
| Product | Solfège Voice Synthesizer (SVS) |
| Abbreviation | SVS |
| Version | 1.1 |
| Revision History | v1.0 – initial draft (date not recorded). v1.1 – 2026-12-05 – consistency revision (traceability, canonical definitions, real-time scope, missing values, editorial cleanup). Author: TBD. |
| Status | Draft |
| Primary Language | Python |
| Architecture | Modular, Layered, Pipeline-Based |
| Initial Rendering | Offline |
| Primary Output | WAV |
| Quality Scope | Product, Software, Architecture, DSP, Audio, Testing, Documentation, Release |
| Related Documents | Development Guide, PRD, SRS, SAD, TDD, TSD, RTM |
| Primary Verification Strategy | Unit, Integration, Audio, Regression, E2E, Performance |
| Primary Quality Objective | Correct, deterministic, maintainable, extensible, and audibly valid Solfège vocal synthesis |

# 2. Purpose

This Quality Management Plan defines the quality strategy, processes, standards, responsibilities, measurements, verification activities, quality gates, and release criteria for the Solfège Voice Synthesizer (SVS).

The QMP establishes how the project will ensure that the system:

- Satisfies approved product and software requirements.
- Correctly maps musical notes to Solfège syllables.
- Produces audio corresponding to requested musical pitches.
- Produces intelligible Solfège-oriented vocal sounds.
- Preserves musical timing and duration.
- Produces technically valid audio.
- Provides consistent and reproducible synthesis behavior.
- Maintains modularity and extensibility.
- Handles invalid input predictably.
- Remains maintainable as additional synthesis technologies are introduced.
- Preserves previously validated functionality during subsequent development.
- Provides sufficient evidence for release acceptance.

The QMP complements the Requirements Traceability Matrix by defining **how requirements are verified and how overall product quality is measured and controlled**.

# 3. Quality Management Objectives

The primary quality objectives are:

- **Requirements Compliance**
  - Every approved mandatory requirement shall be traceable to implementation and verification.
- **Musical Correctness**
  - Musical notes shall resolve to the correct pitch and Fixed-Do Solfège syllable.
- **Phonetic Correctness**
  - Solfège syllables shall resolve to the expected phonetic structures.
- **Vocal Synthesis Quality**
  - Synthesized audio shall contain a recognizable pitched vocal character.
- **Audio Integrity**
  - Generated audio shall be numerically and structurally valid.
- **Timing Accuracy**
  - Note onset, duration, release, and composition timing shall conform to input requirements.
- **DSP Correctness**
  - ADSR, formants, vibrato, breathiness, and effects shall behave according to their configured parameters.
- **Reliability**
  - Invalid input and runtime failures shall be handled deterministically and predictably.
- **Maintainability**
  - System components shall remain modular and independently testable.
- **Extensibility**
  - Future synthesis engines, Solfège systems, effects, interfaces, and real-time processing shall be supportable without unnecessary redesign.
- **Regression Protection**
  - Existing validated behavior shall remain intact after changes.
- **Release Quality**
  - No critical unresolved defects shall remain at release.

# 4. Quality Philosophy

SVS quality shall be managed as a combination of:

Requirements Quality

```
        +
```

Design Quality

```
        +
```

Implementation Quality

```
        +
```

Musical Correctness

```
        +
```

DSP Correctness

```
        +
```

Audio Quality

```
        +
```

Test Quality

```
        +
```

Documentation Quality

```
        +
```

Release Quality

The project shall follow a **quality-by-design** approach rather than relying exclusively on end-of-cycle testing.

Quality shall therefore be addressed throughout:

Requirements

```
     ↓
```

Architecture

```
     ↓
```

Technical Design

```
     ↓
```

Implementation

```
     ↓
```

Unit Verification

```
     ↓
```

Integration Verification

```
     ↓
```

Audio Verification

```
     ↓
```

System Verification

```
     ↓
```

Regression

```
     ↓
```

Release

# 5. Quality Scope

The QMP covers the following areas.

## 5.1 Functional Quality

- Musical note input
- Note parsing
- MIDI note representation
- Frequency calculation
- Fixed-Do mapping
- Phonetic resolution
- Voice profiles
- Vocal synthesis
- ADSR
- Formants
- Vibrato
- Breathiness
- Effects
- Composition rendering
- Polyphony
- Audio mixing
- WAV output
- CLI
- Python API
- Configuration
- Error handling

## 5.2 Non-Functional Quality

- Performance
- Reliability
- Maintainability
- Portability
- Determinism
- Extensibility
- Testability
- Documentation
- Operational robustness

## 5.3 Audio Quality

- Pitch
- Duration
- Timing
- Sample integrity
- Peak level
- RMS
- Spectral characteristics
- Formant characteristics
- Vibrato
- Breathiness
- Reverb
- Vocal distinguishability

## 5.4 Development Quality

- Code correctness
- Code organization
- Static analysis
- Type checking
- Test coverage
- Documentation
- CI/CD quality gates
- Configuration management

# 6. Quality Standards

The project shall follow these engineering principles.

## 6.1 Requirements

Requirements shall be:

- Unique.
- Unambiguous.
- Testable.
- Traceable.
- Consistent.
- Prioritized.
- Version controlled.

## 6.2 Architecture

Architecture shall be:

- Modular.
- Layered.
- Loosely coupled.
- Testable.
- Replaceable where practical.
- Independent of unnecessary external interfaces.

## 6.3 Implementation

Implementation shall emphasize:

- Readability.
- Explicit interfaces.
- Small cohesive components.
- Appropriate type annotations.
- Deterministic behavior.
- Defensive validation.
- Controlled error handling.
- Unit-testable logic.

## 6.4 Testing

Tests shall:

- Be repeatable.
- Be deterministic where possible.
- Have clear expected results.
- Trace to requirements.
- Detect regressions.
- Validate both technical and audio behavior.

# 7. Applicable Project Baseline

The quality program is based on the following previously established artifacts:

| Document | Quality Relevance |
|---|---|
| Development Guide | Development sequence and engineering practices |
| PRD | Product goals and product-level requirements |
| SRS | Detailed functional and non-functional requirements |
| SAD | Architectural quality and component boundaries |
| TDD | Detailed technical design |
| TSD | Technical implementation specifications |
| RTM | Requirement-to-test traceability |

The RTM serves as the primary linkage between requirements and verification.

# 8. Quality Organization

Quality activities shall be integrated into the development lifecycle rather than treated as a separate final-stage activity.

Recommended responsibilities:

| Role | Quality Responsibilities |
|---|---|
| Product Owner | Product acceptance and requirement prioritization |
| Software Architect | Architectural quality and design consistency |
| Technical Lead | Technical quality and implementation standards |
| Software Engineer | Implementation and unit testing |
| DSP/Audio Engineer | DSP correctness and audio quality |
| QA Engineer | Test strategy, test execution, defect management |
| Automation Engineer | Automated test infrastructure and CI |
| Documentation Owner | Documentation accuracy and traceability |
| Release Owner | Release quality gates and readiness |

For a small development team, one person may perform multiple roles.

# 9. Quality Assurance vs. Quality Control

## 9.1 Quality Assurance

Quality Assurance focuses on preventing defects.

Examples:

- Requirements reviews.
- Architecture reviews.
- Design reviews.
- Coding standards.
- Static analysis.
- Automated testing.
- CI validation.
- Documentation reviews.
- Traceability reviews.

## 9.2 Quality Control

Quality Control focuses on detecting defects.

Examples:

- Unit tests.
- Integration tests.
- Audio tests.
- Regression tests.
- E2E tests.
- Performance tests.
- Manual listening evaluation.
- Output validation.
- Release verification.

# 10. Quality Lifecycle

The project quality lifecycle shall follow:

1. Define

```
   ↓
```

2. Review

```
   ↓
```

3. Design

```
   ↓
```

4. Implement

```
   ↓
```

5. Verify

```
   ↓
```

6. Measure

```
   ↓
```

7. Correct

```
   ↓
```

8. Re-verify

```
   ↓
```

9. Release

```
   ↓
```

10. Monitor

# 11. Requirements Quality Management

Every requirement shall be reviewed before implementation.

## 11.1 Requirement Review Criteria

A requirement shall be evaluated for:

- Clarity.
- Uniqueness.
- Feasibility.
- Testability.
- Necessity.
- Traceability.
- Priority.
- Dependencies.
- Acceptance criteria.

## 11.2 Requirement Quality Gate

A requirement may enter implementation when:

- It has a unique ID.
- Its intent is understood.
- Its scope is defined.
- Its acceptance criteria are identifiable.
- Its dependencies are known.
- Its verification approach is defined.

# 12. Requirements Traceability

The RTM shall maintain:

PRD

```
 ↓
```

SRS

```
 ↓
```

SAD

```
 ↓
```

TDD

```
 ↓
```

TSD

```
 ↓
```

Implementation

```
 ↓
```

Tests

```
 ↓
```

Acceptance

No mandatory requirement should be considered release-ready without corresponding verification evidence.

# 13. Architecture Quality Management

The architecture shall be periodically reviewed against the SAD.

## 13.1 Architectural Quality Attributes

The following attributes shall be evaluated:

- Modularity.
- Cohesion.
- Coupling.
- Extensibility.
- Testability.
- Portability.
- Performance.
- Separation of concerns.
- Dependency management.

## 13.2 Architectural Review Questions

Reviewers shall ask:

- Can the Solfège mapping strategy be replaced?
- Can the vocal synthesis engine be replaced?
- Can additional audio effects be added without redesign?
- Can the audio output layer be replaced?
- Can MIDI be introduced without modifying core musical domain objects?
- Can future real-time rendering coexist with offline rendering?
- Are DSP components independently testable?
- Are domain objects independent of UI concerns?

# 14. Technical Design Quality

The TDD shall be reviewed to ensure that:

- Interfaces match requirements.
- Data models are internally consistent.
- Error conditions are defined.
- Algorithms have deterministic behavior where required.
- Numerical boundaries are defined.
- Configuration parameters have valid ranges.
- Components have clear responsibilities.

# 15. Coding Quality Management

## 15.1 Coding Standards

The implementation shall follow established Python engineering practices.

Code should emphasize:

- PEP-compatible formatting.
- Descriptive names.
- Small cohesive functions.
- Clear interfaces.
- Appropriate type annotations.
- Dataclasses where suitable.
- Explicit exception handling.
- Avoidance of unnecessary global state.
- Clear module boundaries.

## 15.2 Code Review

Code review should verify:

- Requirement compliance.
- Design consistency.
- Correctness.
- Test coverage.
- Error handling.
- Performance.
- Maintainability.
- Security where applicable.
- Documentation.

# 16. Static Quality Controls

The CI environment should perform:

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

Regression Tests

```
   ↓
```

E2E Tests

Typical tooling may include:

- Python formatter.
- Python linter.
- Static type checker.
- Pytest-compatible test framework.
- Coverage measurement.
- Package/build validation.

Specific tools may be selected during implementation without changing the quality objectives.

# 17. Testing Strategy

Testing shall be performed at multiple levels.

```
                SYSTEM
                    │
              E2E TESTING
                    │
           INTEGRATION TESTING
                    │
               UNIT TESTING
                    │
          COMPONENT IMPLEMENTATION
```

Audio-specific verification shall operate across these levels.

# 18. Unit Testing

Unit testing shall validate individual components in isolation.

Primary targets include:

- Note parser.
- Frequency resolver.
- Solfège mapper.
- Phonetic resolver.
- Voice profile validator.
- Harmonic generator.
- Oscillator.
- ADSR envelope.
- Formant processor.
- Vibrato processor.
- Breathiness processor.
- Effects.
- AudioBuffer.
- Mixer.
- Configuration manager.
- Composition parser.
- Scheduler.
- Error handling.

# 19. Unit Test Quality Criteria

Each unit test should:

- Have one primary purpose.
- Have deterministic inputs.
- Have deterministic expected results where possible.
- Validate both valid and invalid inputs.
- Avoid unnecessary dependencies.
- Clearly identify failures.

# 20. Integration Testing

Integration testing shall verify interactions between subsystems.

Required integration paths include:

Note

```
 ↓
```

Frequency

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

and:

Composition JSON

```
 ↓
```

Parser

```
 ↓
```

Composition Model

```
 ↓
```

Scheduler

```
 ↓
```

Vocal Renderer

```
 ↓
```

Mixer

```
 ↓
```

AudioBuffer

```
 ↓
```

WAV

# 21. End-to-End Testing

E2E testing shall validate complete user-facing workflows.

Minimum E2E scenarios:

- Single-note synthesis.
- C-major Solfège scale.
- JSON composition rendering.
- Multiple voice rendering.
- WAV export.
- CLI synthesis.
- CLI composition rendering.
- CLI validation.
- Python API synthesis.
- Invalid-input handling.

# 22. Audio Quality Management

Audio quality is a primary quality dimension of SVS and shall not be treated as a secondary implementation detail.

Audio verification shall combine:

- Numerical analysis.
- Signal analysis.
- Spectral analysis.
- Pitch analysis.
- Duration analysis.
- Parameter validation.
- Controlled listening evaluation.

# 23. Audio Integrity Requirements

Every generated audio buffer should be checked for:

- Valid sample rate.
- Valid channel count.
- Non-empty samples.
- Valid numerical range.
- No NaN values.
- No infinite values.
- Expected duration.
- Expected peak behavior.
- Expected RMS behavior.

Example validation:

AudioBuffer

```
    │
    ├── Sample Rate ─────── Valid?
    ├── Channels ────────── Valid?
    ├── Samples ─────────── Non-empty?
    ├── NaN ─────────────── None?
    ├── Infinity ────────── None?
    ├── Peak ────────────── Valid?
    ├── RMS ─────────────── Valid?
    └── Duration ────────── Correct?
```

# 24. Pitch Quality Management

Pitch accuracy shall be verified independently of perceived vocal quality.

For a MIDI note `m`, frequency shall follow:

f = 440 × 2^((m - 69) / 12)

with:

MIDI 69 = A4 = 440 Hz

Example:

MIDI 60 = C4 ≈ 261.625565 Hz

Quality verification shall determine whether synthesized output contains a fundamental frequency consistent with the requested note.

# 25. Solfège Quality Management

The Fixed-Do mapping shall be treated as a core functional quality requirement.

| Pitch Class | Expected Syllable |
|---|---|
| C | Do |
| D | Re |
| E | Mi |
| F | Fa |
| G | Sol |
| A | La |
| B | Ti |

The following sequence shall be a mandatory regression test:

C4 D4 E4 F4 G4 A4 B4 C5

Expected:

Do Re Mi Fa Sol La Ti Do

Octave changes shall affect pitch but shall not alter Fixed-Do syllable identity.

# 26. Phonetic Quality Management

Initial phonetic definitions shall include:

| Syllable | Phonetic Components |
|---|---|
| Do | d + o |
| Re | r + e |
| Mi | m + i |
| Fa | f + a |
| Sol | s + o + l |
| La | l + a |
| Ti | t + i |

Quality controls shall verify:

- Correct syllable decomposition.
- Correct phonetic sequence.
- Correct association between phonetic components and synthesis.
- Configurability for future phonetic models.

# 27. Vocal Synthesis Quality

The initial synthesis engine shall be evaluated for:

- Pitch accuracy.
- Stable fundamental.
- Harmonic structure.
- Vocal character.
- Duration.
- Envelope behavior.
- Formant behavior.
- Vibrato behavior.
- Breathiness.
- Effects.

The initial additive model may use:

x(t) = Σ Aₙ sin(2π n f t + φₙ)

Quality testing shall determine whether the generated waveform behaves consistently with the configured harmonic parameters.

# 28. ADSR Quality Management

The envelope lifecycle shall be:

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

Quality verification shall confirm:

- Attack duration.
- Decay duration.
- Sustain level.
- Release duration.
- Boundary behavior.
- No unintended discontinuities.
- No invalid parameter values.

# 29. Formant Quality Management

Formant processing shall be evaluated for:

- Correct parameter application.
- Stable processing.
- Vowel differentiation.
- Voice-specific configuration.
- Independence from fundamental pitch where designed.

The quality objective is not merely numerical processing but creation of distinguishable vowel characteristics.

# 30. Vibrato Quality Management

Vibrato shall be evaluated for:

- Rate.
- Depth.
- Delay.
- Enable/disable behavior.
- Stable nominal pitch.
- Smooth modulation.

The conceptual modulation model is:

f(t) = f₀ × (1 + d × sin(2πrt))

where:

- f₀ = nominal frequency.
- `d` = vibrato depth.
- `r` = vibrato rate.

# 31. Breathiness Quality Management

Breathiness shall be evaluated for:

- Parameter bounds.
- Controlled noise generation.
- Stable noise behavior.
- Appropriate signal mixing.
- Voice-profile-specific configuration.

The system shall avoid uncontrolled noise amplification or numerical instability.

# 32. Effects Quality Management

Initial effects quality shall focus on reverb.

Future effects shall use the same quality framework:

- Delay.
- Chorus.
- Equalization.
- Compression.
- Limiting.

Effects shall be:

- Configurable.
- Testable.
- Chainable where supported.
- Bypassable.
- Stable at boundary values.

# 33. Voice Profile Quality

Initial voice profiles shall include conceptual:

- Soprano.
- Alto.
- Tenor.
- Bass.

Each profile should define appropriate:

- Frequency range.
- Harmonic characteristics.
- Formants.
- ADSR.
- Vibrato.
- Breathiness.
- Brightness.
- Effects.

Quality validation shall ensure that voice configuration remains internally consistent.

# 34. Voice Range Quality

If a note is outside a voice profile's supported range, the system shall either:

- Reject the note with a controlled `VoiceRangeError`; or
- Apply an explicitly configured policy.

The system shall never silently produce unexpected behavior.

# 35. Composition Quality Management

Composition quality shall include:

- Valid composition structure.
- Valid track definitions.
- Valid events.
- Valid timing.
- Valid note references.
- Valid voice references.
- Correct event ordering.
- Correct simultaneous events.
- Correct duration.
- Correct tempo interpretation.

# 36. Timing Quality

Canonical internal timing shall use seconds.

Supported input representations may include:

- Seconds.
- Beats.
- Measures.
- Ticks.
- BPM-derived timing.

The timing normalization process shall produce deterministic internal event timing.

Quality tests shall verify:

- Onset.
- Duration.
- Ordering.
- Overlap.
- Release.
- Track synchronization.

# 37. Polyphony Quality

Polyphonic rendering shall be evaluated for:

- Correct simultaneous notes.
- Correct track assignment.
- Correct voice assignment.
- Correct pitch.
- Correct timing.
- Correct mixing.
- Absence of unexpected clipping.
- Absence of missing events.

A four-part SATB composition shall serve as a representative quality test.

# 38. Mixing Quality

The mixer shall be tested for:

- Correct summation.
- Track isolation.
- Channel consistency.
- Peak management.
- No unexpected clipping.
- Correct track timing.
- Deterministic output.

# 39. WAV Output Quality

Every exported WAV shall be validated for:

- File existence.
- File readability.
- Correct sample rate.
- Correct channel count.
- Correct bit depth where configured.
- Correct duration.
- Non-empty audio.
- Valid sample values.
- Expected signal level.

# 40. Configuration Quality Management

Configuration shall follow the established precedence:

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

Runtime

Quality tests shall verify:

- Defaults.
- File overrides.
- Environment overrides.
- Runtime overrides.
- Invalid values.
- Missing configuration.
- Configuration compatibility.

# 41. Error Management Quality

The error hierarchy shall include:

SVSError

```
├── ValidationError
├── InvalidNoteError
├── VoiceRangeError
├── SolfegeMappingError
├── SynthesisError
├── AudioError
└── MidiError
```

Quality requirements include:

- Correct exception type.
- Meaningful error message.
- No silent failure.
- No unhandled expected input errors.
- Appropriate logging.
- Predictable failure behavior.

# 42. Negative Testing

Negative tests shall verify:

- Invalid note names.
- Invalid octaves.
- Invalid MIDI numbers.
- Invalid duration.
- Invalid timing.
- Invalid velocity.
- Unknown voices.
- Notes outside voice ranges.
- Unknown Solfège mappings.
- Invalid ADSR parameters.
- Invalid vibrato parameters.
- Invalid breathiness values.
- Malformed JSON.
- Missing required fields.
- Invalid configuration.
- Invalid audio paths.

# 43. Performance Quality Management

Performance shall be measured rather than assumed.

Measurements should include:

- Render time.
- Real-time factor where applicable.
- CPU utilization.
- Memory utilization.
- Composition size.
- Number of simultaneous voices.
- Number of events.
- Audio duration.

A useful metric is:

Real-Time Factor =

Audio Duration / Processing Duration

For example, if 60 seconds of audio requires 10 seconds to render:

RTF = 60 / 10 = 6

The exact release threshold shall be established through performance baselining.

# 44. Performance Test Scenarios

Minimum performance scenarios:

| Scenario | Purpose |
|---|---|
| Single note | Baseline |
| 8-note scale | Musical baseline |
| 1-minute monophonic composition | Sustained rendering |
| 5-minute composition | Long-duration rendering |
| 4-voice SATB | Polyphonic baseline |
| High-event composition | Scheduler scalability |
| Multiple effects | DSP scalability |
| Large composition | Memory behavior |

# 45. Determinism and Reproducibility

Where configured identically, the system should produce deterministic results.

Determinism shall be particularly important for:

- Regression testing.
- Automated audio comparison.
- Choir humanization when a seed is specified.
- Configuration testing.
- Bug reproduction.

Randomized features shall provide a seedable randomization mechanism when deterministic behavior is required.

# 46. Audio Regression Testing

Audio regression testing shall compare subsequent output against approved baselines.

Potential comparison methods include:

- Duration.
- Peak.
- RMS.
- Fundamental frequency.
- Spectral characteristics.
- Sample-level comparisons where deterministic.
- Tolerance-based waveform comparison.

Exact waveform comparison shall only be used when the synthesis path is deterministic enough to justify it.

# 47. Audio Baseline Management

Approved audio baselines shall be maintained for representative scenarios.

Recommended baseline set:

baseline_c4_do.wav

baseline_c_major_scale.wav

baseline_soprano.wav

baseline_alto.wav

baseline_tenor.wav

baseline_bass.wav

baseline_satb.wav

baseline_vibrato.wav

baseline_breathiness.wav

baseline_reverb.wav

Baseline files shall be version controlled or stored in an appropriate artifact repository.

# 48. Listening Evaluation

Because vocal synthesis is inherently perceptual, automated testing shall be supplemented by controlled listening evaluation.

Reviewers should evaluate:

- Pitch identity.
- Solfège identity.
- Vocal character.
- Vowel clarity.
- Consonant clarity.
- Smoothness.
- Naturalness.
- Vibrato.
- Breathiness.
- Effects.
- Artifacts.
- Clipping or distortion.

Listening evaluations shall be documented when used as release evidence.

# 49. Audio Quality Scoring

A qualitative scoring scale may be used:

| Score | Description |
|---|---|
| 5 | Excellent |
| 4 | Good |
| 3 | Acceptable |
| 2 | Poor |
| 1 | Unacceptable |

Core release scenarios should generally meet an agreed minimum score before release.

## 49.1 Agreed Thresholds for the Listening Protocol (approved 2026-12-14)

The minimum score is 3 ("Acceptable"). For a completed listening record the result is **Fail** if any score is 1, otherwise **Needs Review** if any score is 2, otherwise **Pass**. Every stimulus and category in the package is scored, and a score below 3 needs a comment. The per-category result is the lowest score in that category, and a requirement's result applies the same rule to the categories mapped to it (Vowel Quality to SRS-SYN-003, Envelope to SRS-SYN-004, Vibrato to SRS-EXP-002, Breathiness to SRS-EXP-005, Effects to SRS-EXP-003, Stereo Placement to SRS-CHOIR-004, Overall Quality to SRS-CORE-003).

These results are evidence, not a status change: one reviewer's Pass does not by itself move an RTM row to Covered, and the reviewer, not the tool, decides perceptual acceptance. The protocol is not blind (stimulus names and order are visible), so comparative A/B scores are not blind results. The package and form carry no personal data (the reviewer is an opaque id), but comments are free text and should not contain names or contact details. Tooling: `python -m svs.evaluation` (TDD 42.5, QA 14.6).

# 50. Test Data Management

Test data shall include:

## Musical Data

- Individual notes.
- Chromatic notes.
- Multiple octaves.
- Scales.
- Arpeggios.
- Chords.
- Polyphonic compositions.

## Voice Data

- Soprano.
- Alto.
- Tenor.
- Bass.

## Configuration Data

- Default configuration.
- Valid custom configuration.
- Invalid configuration.
- Boundary values.

## Negative Data

- Malformed notes.
- Invalid durations.
- Invalid velocity.
- Invalid JSON.
- Unsupported voices.
- Invalid parameters.

# 51. Boundary Testing

Boundary testing shall cover:

- MIDI 0.
- MIDI 127.
- Lowest supported voice frequency.
- Highest supported voice frequency.
- Zero duration where permitted.
- Minimum non-zero duration.
- Zero velocity.
- Maximum velocity.
- ADSR values at zero.
- ADSR values at maximum valid limits.
- Vibrato depth minimum/maximum.
- Breathiness minimum/maximum.
- Empty compositions.
- Single-event compositions.
- Maximum supported channel count.

# 52. Test Environment Management

The test environment shall document:

- Python version.
- Operating system.
- Package versions.
- Audio libraries.
- Test framework.
- Numerical libraries.
- MIDI libraries.
- Audio output configuration where applicable.

Environment configuration shall be reproducible.

# 53. CI/CD Quality Management

The CI pipeline shall enforce automated quality gates.

Recommended pipeline:

Checkout

```
   ↓
```

Dependency Installation

```
   ↓
```

Environment Validation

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

Audio Verification

```
   ↓
```

Regression Tests

```
   ↓
```

E2E Tests

```
   ↓
```

Performance Smoke Tests

```
   ↓
```

Package Build

```
   ↓
```

Artifact Validation

# 54. CI Quality Gates

A build shall fail when:

- Required tests fail.
- Static checks fail where configured as blocking.
- Type checking fails where required.
- Audio output contains invalid values.
- Mandatory regression tests fail.
- Required artifacts cannot be generated.
- Packaging fails.
- Critical quality thresholds are violated.

# 55. Test Coverage Management

Coverage shall be measured at multiple levels.

## 55.1 Code Coverage

Measure:

- Statement coverage.
- Branch coverage where practical.
- Function coverage.

## 55.2 Requirement Coverage

Measure:

Verified Requirements

--------------------- × 100

Approved Requirements

## 55.3 Test Coverage

Measure:

Requirements with Tests

---------------------- × 100

Testable Requirements

## 55.4 Critical Requirement Coverage

All P0 requirements should have complete verification coverage before release.

# 56. Quality Metrics

The following metrics shall be tracked.

| Metric | Purpose |
|---|---|
| Requirement Coverage | Measures requirements with verification |
| Test Pass Rate | Measures test stability |
| Code Coverage | Measures implementation coverage |
| Defect Density | Measures defect concentration |
| Escaped Defects | Measures production quality |
| Regression Failure Rate | Measures change stability |
| Build Success Rate | Measures CI stability |
| Audio Validation Pass Rate | Measures audio integrity |
| Pitch Accuracy | Measures musical correctness |
| Render Performance | Measures synthesis efficiency |
| Memory Usage | Measures scalability |
| RTM Completeness | Measures traceability |

# 57. Requirement Coverage Metric

Target:

Requirement Coverage =

Verified Requirements / Approved Requirements × 100

Release target:

100% of mandatory P0 requirements

No mandatory P0 requirement should remain without verification evidence.

# 58. Test Pass Rate

Formula:

Test Pass Rate =

Passed Tests / Executed Tests × 100

Release expectation:

- All mandatory tests pass.
- No unexplained failures.
- Known failures have approved dispositions.

# 59. Defect Density

Defect density may be measured using:

Defect Density =

Confirmed Defects / KLOC

or another project-appropriate unit such as:

Defects / Module

The metric should primarily be used for trend analysis rather than as an absolute quality judgment.

# 60. Defect Severity

| Severity | Definition |
|---|---|
| Critical | Prevents core system operation or corrupts output |
| High | Major feature is unusable or produces materially incorrect output |
| Medium | Feature operates incorrectly but has a workaround |
| Low | Minor defect with limited impact |
| Cosmetic | Presentation/documentation issue |

# 61. Critical Defects

Examples include:

- System cannot synthesize audio.
- WAV output is corrupt.
- Core note-to-frequency mapping is incorrect.
- Fixed-Do mapping is fundamentally incorrect.
- Audio contains uncontrolled NaN/infinite values.
- Core composition rendering fails.
- Severe data corruption occurs.
- A critical regression breaks baseline functionality.

Critical defects shall block release.

# 62. High-Severity Defects

Examples:

- Major voice profile unavailable.
- Significant timing errors.
- Polyphony fails.
- Formant processing crashes.
- Vibrato produces unstable output.
- CLI core command fails.
- Python API core function fails.

High-severity defects generally block production release unless formally waived.

# 63. Defect Lifecycle

Detected

```
   ↓
```

Logged

```
   ↓
```

Triaged

```
   ↓
```

Assigned

```
   ↓
```

Investigated

```
   ↓
```

Fixed

```
   ↓
```

Unit Tested

```
   ↓
```

Regression Tested

```
   ↓
```

Verified

```
   ↓
```

Closed

Possible alternative states:

Deferred

Rejected

Duplicate

Cannot Reproduce

Won't Fix

# 64. Defect Management Requirements

Every defect should contain:

- Defect ID.
- Summary.
- Description.
- Severity.
- Priority.
- Affected requirement.
- Affected component.
- Reproduction steps.
- Expected result.
- Actual result.
- Environment.
- Evidence.
- Assigned owner.
- Fix version.
- Verification result.

# 65. Defect Root Cause Analysis

Critical and recurring defects should receive root cause analysis.

Potential root causes:

- Requirement ambiguity.
- Design error.
- Implementation error.
- Numerical instability.
- Incorrect configuration.
- Test gap.
- Integration failure.
- Environment mismatch.
- Regression.
- Documentation mismatch.

Corrective actions shall address the underlying cause rather than only the observed symptom.

# 66. Corrective and Preventive Action

Corrective actions may include:

- Code correction.
- Test addition.
- Design modification.
- Requirement clarification.
- Configuration correction.
- Documentation update.

Preventive actions may include:

- New validation rules.
- Additional automated tests.
- Static analysis.
- Architectural safeguards.
- Additional CI gates.
- New regression baselines.

# 67. Configuration Management

Quality depends on maintaining controlled versions of:

- Source code.
- Requirements.
- Architecture documents.
- Design documents.
- Technical specifications.
- RTM.
- Test cases.
- Test data.
- Voice profiles.
- Solfège mappings.
- Audio baselines.
- Configuration files.

All controlled artifacts should have identifiable versions.

# 68. Baseline Management

The following baselines should be established:

### Requirements Baseline

PRD

SRS

RTM

### Architecture Baseline

SAD

### Engineering Baseline

TDD

TSD

Source Code

### Verification Baseline

Test Plan

Test Cases

Test Data

Audio Baselines

### Release Baseline

Validated Source

Configuration

Artifacts

Documentation

Test Results

# 69. Change Management

Changes shall be evaluated for impact before implementation.

Change analysis shall consider:

Requirement

```
 ↓
```

Architecture

```
 ↓
```

Design

```
 ↓
```

Implementation

```
 ↓
```

Tests

```
 ↓
```

Audio Baselines

```
 ↓
```

Documentation

```
 ↓
```

Release

The RTM shall be updated when requirements change.

# 70. Change Quality Gate

A change shall be approved for implementation when:

- Change reason is documented.
- Affected requirements are identified.
- Impact is understood.
- Required design changes are identified.
- Test impact is understood.
- Regression impact is identified.
- Release impact is understood.

# 71. Documentation Quality Management

Required project documents include:

- Development Guide.
- PRD.
- SRS.
- SAD.
- TDD.
- TSD.
- RTM.
- QMP.
- Test Plan.
- Test Case Suite.
- User/Developer documentation.

Documentation shall be:

- Version controlled.
- Internally consistent.
- Traceable.
- Updated with significant implementation changes.

# 72. Documentation Review

Documentation review shall verify:

- Terminology consistency.
- Requirement IDs.
- Architecture consistency.
- Interface consistency.
- Code examples.
- Configuration examples.
- Test references.
- Version information.

# 72A. Documentation Consistency Gate

The documentation set shall pass an automated consistency gate before any document is baselined or a release is cut. The gate is the script Documentation/tools/check_ids.py; it exits non-zero on any violation and shall also run in CI (see section 54).

The gate shall verify:

Every SRS requirement ID cited in the RTM or the QA Test Plan is defined in the SRS (no dangling IDs).

Every SRS requirement ID appears in the RTM, and every test ID cited in the RTM exists in the QA Test Plan.

Every QA test case lists the requirement(s) it covers.

Field names, units and defaults match the Canonical Definitions document: seconds only, display_name, vibrato depth as a fraction of f0. Millisecond-suffixed field names and the retired legacy names listed in the script are absent.

Every exception name used belongs to the canonical exception tree.

Every document has a revision history and a status consistent with the rest of the set.

Authority: the document Canonical Definitions - Single Source of Truth governs the voice-profile schema and units, PhoneticEvent, the exception tree, the formant baseline, voice ranges, default harmonics, the syllable timing formula and the audio format. Other documents shall reference it rather than redefine these items.

Change rule: any change to a requirement ID, test ID, schema field, unit or exception type shall update the Canonical Definitions document and re-run the gate in the same change.

Coverage claims, such as 100% of mandatory P0 requirements verified, are valid only while the gate passes and every requirement marked GAP in the RTM section 43 has been dispositioned as covered, deferred (Future) or removed.

# 73. Security Quality

Although SVS is primarily an offline audio synthesis system, security quality shall include:

- Dependency management.
- Secure handling of configuration.
- Safe file handling.
- Input validation.
- Avoidance of arbitrary command execution.
- Safe parsing of external input.
- Controlled access to future APIs.
- Dependency vulnerability monitoring.

Future network-facing functionality shall receive additional security requirements before implementation.

# 74. Dependency Quality

External dependencies shall be evaluated for:

- Stability.
- Compatibility.
- Licensing.
- Maintenance.
- Security.
- Performance.
- Python version compatibility.
- Platform compatibility.

Dependency versions should be controlled for reproducible builds.

# 75. Portability Quality

The application should remain independent of:

- Specific GUI frameworks.
- Specific audio hardware.
- Specific operating systems.
- Specific MIDI hardware.

The offline rendering architecture should allow audio generation without requiring real-time audio hardware.

# 76. Maintainability Quality

Maintainability shall be evaluated through:

- Module size.
- Dependency complexity.
- Code duplication.
- Interface clarity.
- Testability.
- Documentation.
- Configuration separation.
- Change impact.

Major functionality should be isolated behind appropriate interfaces.

# 77. Extensibility Quality

The architecture shall preserve extension points for:

SolfegeMapper

```
├── FixedDoMapper
├── ChromaticMapper
└── MovableDoMapper
```

and:

VocalSynthesisEngine

```
├── AdditiveVocalEngine
├── SampleVocalEngine
└── NeuralVocalEngine
```

and:

AudioEffect

```
├── Reverb
├── Delay
├── Chorus
├── Equalizer
└── Compressor
```

Quality review shall ensure these abstractions remain viable as new features are introduced.

# 78. Test Automation Strategy

Testing shall be automated wherever practical.

Priority for automation:

- Note parsing.
- Frequency calculation.
- Solfège mapping.
- Phonetic mapping.
- Configuration validation.
- Voice validation.
- DSP parameter validation.
- AudioBuffer validation.
- Composition parsing.
- Scheduling.
- WAV validation.
- E2E rendering.
- Audio regression.

Manual testing shall primarily supplement automated testing where perception or exploratory behavior is involved.

# 79. Exploratory Testing

Exploratory testing should investigate:

- Unusual note sequences.
- Rapid note changes.
- Long notes.
- Very short notes.
- Overlapping notes.
- Extreme voice ranges.
- Extreme DSP settings.
- Multiple simultaneous effects.
- Large compositions.
- Repeated rendering.
- Configuration changes.

# 80. Stress Testing

Stress testing shall evaluate behavior under increasing load.

Examples:

1 voice

```
→ 2 voices
→ 4 voices
→ 8 voices
→ 16 voices
```

and:

100 events

```
→ 1,000 events
→ 10,000 events
```

The precise supported limits shall be established through performance benchmarking.

# 81. Reliability Testing

Reliability testing shall include:

- Repeated rendering.
- Repeated CLI execution.
- Repeated API calls.
- Long compositions.
- Repeated configuration loading.
- Repeated voice selection.
- Multiple consecutive exports.

The system should not degrade unexpectedly across repeated operations.

# 82. Recovery Testing

The system shall be tested for controlled recovery from:

- Invalid input.
- Missing configuration.
- Missing voice.
- Invalid audio destination.
- Malformed composition.
- Unsupported MIDI event.
- Synthesis failure.

The system should fail clearly rather than silently generating invalid output.

# 83. Release Verification

Before release, the following shall be executed:

Requirements Review

```
        ↓
```

Code Quality Checks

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

Audio Verification

```
        ↓
```

Regression Tests

```
        ↓
```

E2E Tests

```
        ↓
```

Performance Tests

```
        ↓
```

Documentation Review

```
        ↓
```

RTM Review

```
        ↓
```

Release Approval

# 84. Release Quality Gates

A release candidate shall satisfy:

| Gate | Requirement |
|---|---|
| Requirements | Mandatory requirements approved |
| Traceability | Mandatory requirements fully traced |
| Code | Quality checks pass |
| Unit Tests | All mandatory tests pass |
| Integration | All mandatory tests pass |
| Audio | Core audio tests pass |
| Regression | No critical regression failures |
| E2E | Core workflows pass |
| Performance | No unacceptable degradation |
| Documentation | Required documentation updated |
| Defects | No unresolved release-blocking defects |
| Packaging | Release artifact successfully built |

# 85. Release Classification

## Alpha

Characteristics:

- Core architecture established.
- Major functionality implemented.
- Significant defects may remain.
- Audio quality under active development.

## Beta

Characteristics:

- Core functionality complete.
- Major defects resolved.
- Audio quality stabilized.
- Regression suite established.
- Broader testing underway.

## Release Candidate

Characteristics:

- Mandatory requirements implemented.
- Mandatory tests passing.
- Audio baselines approved.
- No release-blocking defects.
- Documentation substantially complete.

## Production Release

Characteristics:

- All mandatory quality gates passed.
- RTM complete.
- Release artifacts validated.
- Documentation approved.
- Release owner approval obtained.

# 86. Quality Gate Matrix

| Gate | Alpha | Beta | RC | Production |
|---|---|---|---|---|
| Core requirements implemented | ✓ | ✓ | ✓ | ✓ |
| Unit tests | Partial | ✓ | ✓ | ✓ |
| Integration tests | Partial | ✓ | ✓ | ✓ |
| Audio verification | Partial | ✓ | ✓ | ✓ |
| Regression suite | Partial | ✓ | ✓ | ✓ |
| E2E tests | Partial | ✓ | ✓ | ✓ |
| Performance baseline | — | ✓ | ✓ | ✓ |
| RTM completeness | Partial | ✓ | ✓ | ✓ |
| Documentation | Partial | ✓ | ✓ | ✓ |
| Critical defects = 0 | — | ✓ | ✓ | ✓ |
| High defects = 0 | — | — | ✓ | ✓ |

# 87. Quality Risk Management

Quality risks shall be tracked throughout development.

| Risk | Impact | Probability | Mitigation |
|---|---|---|---|
| Incorrect Solfège mapping | High | Medium | Automated mapping tests |
| Incorrect pitch | High | Medium | Frequency and audio analysis |
| Poor vowel intelligibility | High | Medium | Formant testing and listening |
| Numerical instability | High | Medium | NaN/infinity checks |
| Clipping | High | Medium | Peak monitoring |
| Timing errors | High | Medium | Scheduler tests |
| Voice range errors | Medium | Medium | Range validation |
| Regression | High | Medium | Automated regression |
| Poor performance | Medium | Medium | Benchmarking |
| Configuration inconsistency | Medium | Medium | Configuration tests |
| Dependency incompatibility | Medium | Low/Medium | Dependency pinning/testing |
| Architecture rigidity | Medium | Low | Interface-based design |
| Inadequate audio regression | High | Medium | Approved audio baselines |

# 88. Risk Scoring

A simple risk model may be used:

Risk Score = Probability × Impact

Suggested scales:

| Score | Rating |
|---|---|
| 1–4 | Low |
| 5–9 | Medium |
| 10–16 | High |
| 17–25 | Critical |

The project team may adjust the scoring model as development matures.

# 89. Quality Risk: Perceptual Audio

One of the most important unique risks is that technically valid audio may still sound poor.

For example:

Valid WAV

+

Correct Frequency

+

Correct Duration

≠

Good Vocal Synthesis

Therefore SVS quality management must combine objective and subjective verification.

# 90. Quality Risk: Phonetic Intelligibility

A synthesis engine may correctly process:

```
Do → d + o
```

while still producing audio that does not sound recognizably like "Do."

Therefore:

- Phonetic mapping shall be unit tested.
- Spectral/formant behavior shall be tested.
- Representative audio shall be evaluated perceptually.

# 91. Quality Risk: DSP Instability

DSP processing can introduce:

- Clipping.
- DC offsets.
- NaN values.
- Infinity.
- Excessive amplitude.
- Unexpected oscillation.
- Abrupt discontinuities.

Every major DSP stage should therefore have appropriate numerical validation.

# 92. Quality Risk: Voice Model Changes

Changes to voice profiles can affect:

- Pitch perception.
- Harmonic balance.
- Formants.
- Vibrato.
- Breathiness.
- Loudness.
- Overall character.

Voice profile changes shall therefore trigger appropriate audio regression testing.

# 93. Quality Risk: Randomized Humanization

Future choir humanization introduces controlled randomness.

Quality requirements:

- Randomization shall remain bounded.
- Randomized output shall not violate musical requirements.
- A deterministic seed shall be supported when reproducibility is required.
- Regression tests shall use fixed seeds.

# 94. Quality Risk: Future Real-Time Processing

Real-time synthesis introduces additional quality dimensions:

- Latency.
- Buffer underruns.
- Scheduling jitter.
- MIDI timing.
- CPU utilization.
- Audio device compatibility.

These shall receive a dedicated quality strategy when real-time processing is implemented.

# 95. Quality Review Meetings

Quality reviews should occur at major milestones:

- Requirements baseline.
- Architecture baseline.
- Technical design baseline.
- Core synthesis implementation.
- Audio quality milestone.
- Composition rendering milestone.
- Beta release.
- Release candidate.
- Production release.

# 96. Quality Review Checklist

Each major review should evaluate:

### Requirements

- Requirements are approved.
- Requirements are testable.
- RTM is updated.
- Acceptance criteria exist.

### Architecture

- Components have clear responsibilities.
- Interfaces are appropriate.
- Dependencies are controlled.
- Extension points remain viable.

### Implementation

- Code standards followed.
- Static checks pass.
- Tests exist.
- Errors are handled.

### Audio

- Pitch verified.
- Duration verified.
- Audio integrity verified.
- Solfège intelligibility evaluated.
- No unacceptable artifacts.

### Release

- Regression passes.
- E2E passes.
- Documentation updated.
- Release blockers resolved.

# 97. Quality Audit

Periodic quality audits should verify that:

- Requirements remain traceable.
- Tests remain aligned with requirements.
- Code matches architecture.
- Documentation matches implementation.
- Test results are retained.
- Defects are properly classified.
- Release criteria are being followed.

# 98. Audit Evidence

Potential quality evidence includes:

- Requirement documents.
- RTM.
- Code reviews.
- CI results.
- Unit test results.
- Integration test results.
- Audio analysis.
- Audio baselines.
- E2E results.
- Performance reports.
- Defect records.
- Release checklists.
- Configuration snapshots.

# 99. Quality Records

The project should retain:

Requirements

Architecture

Design

Specifications

Source Code

Test Cases

Test Results

Audio Baselines

Defects

Code Reviews

CI Results

Performance Results

Release Reports

These records provide evidence that the product was developed and verified according to the established quality process.

# 100. Quality Dashboard

A project quality dashboard should track at minimum:

Requirements

```
├── Approved
├── Implemented
├── Verified
└── Unverified
```

Tests

```
├── Passed
├── Failed
├── Blocked
└── Skipped
```

Defects

```
├── Critical
├── High
├── Medium
└── Low
```

Audio

```
├── Pitch
├── Duration
├── Integrity
├── Spectral
└── Perceptual
```

Performance

```
├── Render Time
├── CPU
├── Memory
└── Real-Time Factor
```

# 101. Suggested Quality KPIs

| KPI | Initial Goal |
|---|---|
| P0 Requirement Verification | 100% |
| Mandatory Test Pass Rate | 100% |
| Critical Open Defects at Release | 0 |
| High Open Defects at Production Release | 0 |
| Core Audio Integrity Pass Rate | 100% |
| Core Solfège Mapping Pass Rate | 100% |
| Core WAV Validation Pass Rate | 100% |
| RTM Coverage | 100% mandatory requirements |
| Automated Regression Pass Rate | 100% |
| Build Success | ≥ 95% during active development |
| Reproducibility | 100% for deterministic test cases |

These targets may be refined after baseline measurements are collected.

# 102. Quality Improvement Process

Quality shall continuously improve through:

Measure

```
   ↓
```

Analyze

```
   ↓
```

Identify Problem

```
   ↓
```

Determine Root Cause

```
   ↓
```

Implement Improvement

```
   ↓
```

Verify

```
   ↓
```

Update Standards

Examples include:

- Adding a regression test after a defect.
- Adding validation after a numerical failure.
- Improving formant models after listening feedback.
- Refactoring an unstable subsystem.
- Improving documentation after recurring implementation errors.

# 103. Lessons Learned

At each major release, the team should record:

- What worked.
- What failed.
- Which defects recurred.
- Which tests were missing.
- Which requirements were ambiguous.
- Which architectural decisions created difficulty.
- Which audio-processing techniques improved quality.
- Which performance bottlenecks were discovered.

Lessons learned shall inform subsequent releases.

# 104. Quality Exit Criteria

A release shall satisfy all applicable exit criteria.

## Functional

- Core note processing works.
- Fixed-Do mapping works.
- Phonetic mapping works.
- Vocal synthesis works.
- Voice profiles work.
- Composition rendering works.
- WAV export works.

## Audio

- Pitch is validated.
- Duration is validated.
- Audio integrity is validated.
- Core Solfège output is distinguishable.
- No unacceptable artifacts exist.

## Engineering

- Unit tests pass.
- Integration tests pass.
- Regression tests pass.
- E2E tests pass.
- Static quality checks pass.
- Packaging succeeds.

## Traceability

- RTM updated.
- Mandatory requirements verified.
- Tests linked to requirements.
- Acceptance criteria satisfied.

## Defects

- No critical open defects.
- No release-blocking high defects.
- Deferred defects have documented dispositions.

## Documentation

- PRD current.
- SRS current.
- SAD current.
- TDD current.
- TSD current.
- RTM current.
- QMP current.

# 105. Quality Approval

Release approval should require confirmation from the responsible stakeholders.

| Approval Area | Responsible Role | Status |
|---|---|---|
| Product Requirements | Product Owner | Pending |
| Architecture | Architect | Pending |
| Technical Implementation | Technical Lead | Pending |
| Testing | QA Lead | Pending |
| Audio Quality | Audio/DSP Reviewer | Pending |
| Documentation | Documentation Owner | Pending |
| Release | Release Owner | Pending |

# 106. QMP-to-RTM Relationship

The RTM answers:

**"What requirement is being verified, and where is the evidence?"**

The QMP answers:

**"How will the project ensure that the product and that evidence meet acceptable quality standards?"**

Together:

PRD

```
 ↓
```

SRS

```
 ↓
```

SAD

```
 ↓
```

TDD

```
 ↓
```

TSD

```
 ↓
```

RTM

```
 ↓
```

QMP

```
 ↓
```

Test Plan

```
 ↓
```

Test Cases

```
 ↓
```

Test Results

```
 ↓
```

Release Decision

# 107. QMP-to-Test Plan Relationship

The QMP establishes **quality policy and strategy**.

The Test Plan will establish:

- Specific test scope.
- Test environments.
- Test schedules.
- Test responsibilities.
- Test entry/exit criteria.
- Test execution procedures.

The Test Case Suite will establish:

- Individual test cases.
- Inputs.
- Preconditions.
- Expected results.
- Actual results.
- Pass/fail status.

Therefore:

QMP

```
 ↓
```

Test Plan

```
 ↓
```

Test Case Suite

```
 ↓
```

Test Execution

```
 ↓
```

Test Results

# 108. Recommended Next-Level Quality Artifacts

The following artifacts should be developed from this QMP:

- **QA Test Plan**
- **Comprehensive QA Test Case Suite**
- **Audio Quality Test Specification**
- **Performance Test Plan**
- **Defect Management Procedure**
- **Release Readiness Checklist**
- **Test Data Specification**
- **Audio Regression Baseline Specification**
- **Requirements-to-Test Coverage Report**
- **Release Quality Report**

# 109. Initial SVS Quality Baseline

The initial quality baseline should establish the following minimum working scenario:

Input:

C4

Pitch:

≈ 261.625565 Hz

Solfège:

Do

Phonetics:

d + o

Voice:

Configured voice profile

Synthesis:

Additive vocal source

DSP:

ADSR + Formant Processing

Output:

Valid WAV

The next baseline should establish:

C4 D4 E4 F4 G4 A4 B4 C5

```
↓
```

Do Re Mi Fa Sol La Ti Do

The next baseline should establish:

Soprano

Alto

Tenor

Bass

```
↓
```

Simultaneous rendering

```
↓
```

Mixed WAV

These baselines provide progressive quality milestones.

# 110. Quality Maturity Model

The project may use the following maturity model.

## Level 1 — Functional

- Basic note input works.
- Basic synthesis works.
- WAV output works.

## Level 2 — Verified

- Unit tests exist.
- Integration tests exist.
- Core requirements are traceable.

## Level 3 — Audio Validated

- Pitch is validated.
- Solfège intelligibility is evaluated.
- Audio regression exists.

## Level 4 — Production Quality

- Full regression suite.
- Automated CI.
- Performance baselines.
- Defect management.
- Release gates.
- Documentation synchronization.

## Level 5 — Advanced Quality

- Real-time quality controls.
- Neural/sample synthesis validation.
- Advanced perceptual evaluation.
- Automated audio quality scoring.
- Large-scale performance testing.

# 111. Quality Management for Future Capabilities

Future functionality shall enter the quality process before implementation.

## Chromatic Solfège

Quality additions:

- Chromatic mapping tests.
- Accidentals.
- Enharmonic handling.
- Phonetic mapping.
- Audio verification.

## Movable Do

Quality additions:

- Key-dependent mapping.
- Key signature validation.
- Modulation testing.

## Sample-Based Synthesis

Quality additions:

- Sample consistency.
- Pitch shifting.
- Sample boundaries.
- Looping.
- Artifact detection.

## Neural Synthesis

Quality additions:

- Model validation.
- Determinism policy.
- Model versioning.
- Inference performance.
- Audio quality evaluation.

## Real-Time Synthesis

Quality additions:

- Latency.
- Jitter.
- Underrun detection.
- CPU utilization.
- MIDI timing.

## SBC and Embedded Deployment

Quality additions:

- Per-board verification of supported Python and NumPy versions.
- Resource-profile enforcement.
- Float32 versus float64 tolerance.
- Render-time and memory budgets.
- Conformance to reference vectors from the Python implementation.
- Thermal and sustained-load behavior.
- Separate quality plan for any microcontroller firmware port.

# 112. Final Quality Management Model

The SVS quality model can be summarized as:

```
                        QUALITY
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
   REQUIREMENTS          SOFTWARE             AUDIO
        │                   │                   │
        ▼                   ▼                   ▼
   Traceability         Architecture        Pitch
   Acceptance           Design              Timing
   Priorities           Code                Phonetics
                        Testing              Formants
                                             Vibrato
                                             Dynamics
        │                   │                   │
        └───────────────────┼───────────────────┘
                            ▼
                       VERIFICATION
                            │
            ┌───────────────┼───────────────┐
            ▼               ▼               ▼
          Unit        Integration          E2E
            │               │               │
            └───────────────┼───────────────┘
                            ▼
                       REGRESSION
                            │
                            ▼
                     QUALITY GATES
                            │
                            ▼
                         RELEASE
```

# 113. Conclusion

The Quality Management Plan establishes the quality framework for the Solfège Voice Synthesizer (SVS).

SVS requires a broader quality strategy than conventional application software because successful operation depends on both **software correctness** and **audio correctness**.

The project therefore treats quality as the combination of:

- Requirements compliance.
- Architectural integrity.
- Technical correctness.
- Musical correctness.
- Phonetic correctness.
- DSP correctness.
- Audio integrity.
- Perceptual vocal quality.
- Performance.
- Reliability.
- Maintainability.
- Extensibility.
- Testability.
- Documentation.
- Release discipline.

The most important quality principle for the system is:

**A technically valid waveform is not sufficient; the system must produce audio that correctly represents the requested musical note and recognizable Solfège vocal identity.**

The QMP establishes the processes necessary to demonstrate that result through objective testing, audio analysis, controlled listening evaluation, requirements traceability, regression testing, defect management, and release quality gates.

The QMP should remain a living project artifact and be revised as the SVS architecture, synthesis technology, test strategy, performance requirements, and product scope evolve.

# Appendix A — Core Quality Checklist

```
[ ] Requirements approved
[ ] Requirements traceable
[ ] Architecture reviewed
[ ] Technical design reviewed
[ ] Technical specifications reviewed

[ ] Note parser tested
[ ] Frequency resolver tested
[ ] Fixed-Do mapper tested
[ ] Phonetic resolver tested
[ ] Voice profiles tested
[ ] Vocal engine tested
[ ] ADSR tested
[ ] Formants tested
[ ] Vibrato tested
[ ] Breathiness tested
[ ] Effects tested
[ ] Composition parser tested
[ ] Scheduler tested
[ ] Mixer tested
[ ] AudioBuffer tested
[ ] WAV exporter tested

[ ] Pitch verified
[ ] Timing verified
[ ] Duration verified
[ ] Solfège identity verified
[ ] Audio integrity verified
[ ] Audio regression verified

[ ] CLI tested
[ ] Python API tested
[ ] Configuration tested
[ ] Error handling tested

[ ] Performance baseline established
[ ] Regression suite passed
[ ] E2E suite passed
[ ] Documentation synchronized
[ ] RTM updated
[ ] Critical defects = 0
[ ] Release blockers = 0
[ ] Release approved
```

# Appendix B — Core Quality Scenarios

| Scenario | Expected Quality Result |
|---|---|
| C4 | Correct pitch and Do |
| D4 | Correct pitch and Re |
| E4 | Correct pitch and Mi |
| F4 | Correct pitch and Fa |
| G4 | Correct pitch and Sol |
| A4 | 440 Hz and La |
| B4 | Correct pitch and Ti |
| C5 | Correct octave pitch and Do |
| C-major scale | Do Re Mi Fa Sol La Ti Do |
| Single vocal event | Valid synthesized audio |
| JSON composition | Correct rendered composition |
| SATB composition | Correct polyphonic output |
| Invalid note | Controlled validation error |
| Invalid configuration | Controlled configuration error |
| Invalid audio output | Detected before release |

# Appendix C — Core Quality Metrics

Requirement Coverage

```
    = Verified Requirements / Approved Requirements × 100
```

Test Pass Rate

```
    = Passed Tests / Executed Tests × 100
```

Defect Density

```
    = Confirmed Defects / KLOC
```

Regression Pass Rate

```
    = Passed Regression Tests / Executed Regression Tests × 100
```

Audio Integrity Pass Rate

```
    = Valid Audio Outputs / Tested Audio Outputs × 100
```

Real-Time Factor

```
    = Audio Duration / Processing Duration
```

# Appendix D — Core SVS Quality Gate

The minimum release-quality workflow is:

C4

```
 ↓
```

Note Validation

```
 ↓
```

Frequency Resolution

```
 ↓
```

Fixed-Do Mapping

```
 ↓
```

Do

```
 ↓
```

Phonetic Resolution

```
 ↓
```

d + o

```
 ↓
```

Voice Profile

```
 ↓
```

Vocal Source

```
 ↓
```

Harmonic Processing

```
 ↓
```

Formant Processing

```
 ↓
```

ADSR

```
 ↓
```

Vibrato / Breathiness

```
 ↓
```

Effects

```
 ↓
```

AudioBuffer

```
 ↓
```

Validation

```
 ↓
```

WAV

```
 ↓
```

Audio Verification

```
 ↓
```

Regression

```
 ↓
```

Acceptance

**End of Quality Management Plan**
