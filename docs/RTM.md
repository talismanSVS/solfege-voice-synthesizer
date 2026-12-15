# Requirements Traceability Matrix (RTM)

## Solfège Voice Synthesizer (SVS)

**Document Type: Requirements Traceability Matrix (RTM)  
System: Solfège Voice Synthesizer (SVS)  
Version: 1.1  
Status: Draft  
Primary Implementation Language: Python  
Architecture: Modular, Layered, Pipeline-Based  
Initial Rendering Mode: Offline Audio Synthesis  
Primary Audio Output: WAV  
Primary Musical Mapping: Fixed-Do Solfège**

# 1. Document Control

| Field | Value |
|---|---|
| Document Title | Requirements Traceability Matrix |
| Product | Solfège Voice Synthesizer (SVS) |
| Abbreviation | SVS |
| Version | 1.1 |
| Revision History | v1.0 – initial draft (date not recorded). v1.1 – 2026-12-05 – consistency revision (traceability, canonical definitions, real-time scope, missing values, editorial cleanup). Author: TBD. |
| Status | Draft |
| Primary Language | Python |
| Initial Platform | Cross-platform desktop/server |
| Initial Rendering | Offline |
| Primary Output | WAV |
| Primary Mapping | Fixed-Do Solfège |
| Architecture | Layered / Modular / Pipeline |
| Related Documents | Development Guide, PRD, SRS, SAD, TDD, TSD |
| Verification Strategy | Automated Unit, Integration, Audio, Regression, E2E, and Performance Testing |

# 2. Purpose

This Requirements Traceability Matrix establishes bidirectional traceability between the requirements defined for the Solfège Voice Synthesizer (SVS) and the corresponding:

- Product requirements
- Software requirements
- Architecture components
- Technical design components
- Technical specifications
- Implementation modules
- Test cases
- Verification methods
- Acceptance criteria

The RTM provides evidence that each defined requirement is:

- Identified.
- Uniquely traceable.
- Implemented by one or more system components.
- Covered by one or more verification activities.
- Testable and measurable.
- Traceable back to the product objective from which it originated.

# 3. Traceability Objectives

The RTM shall provide:

- **Forward traceability:** Product requirement → Software requirement → Design → Implementation → Test.
- **Backward traceability:** Test → Implementation → Design → Software requirement → Product requirement.
- **Bidirectional coverage:** Every requirement must have corresponding implementation and verification coverage.
- **Requirement completeness:** No approved requirement should exist without a verification method.
- **Test completeness:** No requirement-specific test should exist without a traceable requirement.
- **Change impact analysis:** Changes to requirements can identify affected architectural, technical, implementation, and test artifacts.
- **Release readiness:** Requirements can be evaluated against verification status before release.

# 4. Requirement Identification Scheme

Requirements use the following identifiers.

| Prefix | Requirement Type |
|---|---|
| PRD-FR | Product Functional Requirement |
| PRD-NFR | Product Non-Functional Requirement |
| SRS-FR | Software Functional Requirement |
| SRS-NFR | Software Non-Functional Requirement |
| ARC | Architecture Requirement / Component |
| TDD | Technical Design Requirement |
| TSD | Technical Specification |
| TC-UNIT | Unit Test |
| TC-INT | Integration Test |
| TC-AUD | Audio Verification Test |
| TC-REG | Regression Test |
| TC-E2E | End-to-End Test |
| TC-PERF | Performance Test |
| AC | Acceptance Criterion |

# 5. Requirement Status Definitions

| Status | Definition |
|---|---|
| Proposed | Requirement identified but not yet formally baselined |
| Approved | Requirement approved for implementation |
| Implemented | Implementation exists |
| Verified | Requirement has successfully passed verification |
| Partially Verified | Some verification has passed, but complete coverage is outstanding |
| Deferred | Requirement intentionally postponed |
| Rejected | Requirement removed from scope |
| Blocked | Verification or implementation cannot proceed because of an unresolved dependency |

# 6. Verification Method Definitions

| Code | Verification Method |
|---|---|
| INS | Inspection |
| DEM | Demonstration |
| ANA | Analysis |
| TEST | Automated or manual test |
| AUD | Audio analysis |
| PERF | Performance measurement |
| REVIEW | Code/design/document review |

# 7. Product-to-Software Requirements Traceability

*Note: the `PRD-FR-nnn` identifiers in this RTM are RTM-local sequence numbers and do not match the `FR-nnn` headings in the PRD (for example, RTM PRD-FR-008 is configurable reference pitch, sourced from PRD FR-029; RTM PRD-FR-029 is configurable mapping). Each row names its PRD source where the two differ. A full renumbering is a separate change.*

## 7.1 Core Musical Input and Note Processing

| PRD ID | Product Requirement | SRS ID | Architecture / Design | Implementation | Verification | Test ID | Status |
|---|---|---|---|---|---|---|---|
| PRD-FR-001 | System shall accept musical note input | SRS-FR-001 | ARC-INPUT | domain.note, composition | TEST | TC-NOTE-001 | Approved |
| PRD-FR-002 | System shall support standard note names | SRS-FR-002 | ARC-NORMALIZE | NoteParser | TEST | TC-NOTE-001 | Approved |
| PRD-FR-003 | System shall support octave notation | SRS-FR-003 | ARC-NORMALIZE | NoteParser | TEST | TC-NOTE-006 | Approved |
| PRD-FR-004 | System shall support MIDI note numbers | SRS-NOTE-001 | ARC-INPUT | MidiNoteAdapter | TEST | TC-NOTE-003, TC-NOTE-004, TC-NOTE-005 | Approved |
| PRD-FR-005 | System shall validate note input | SRS-FR-002 | ARC-VALIDATION | ValidationService | TEST | TC-NOTE-002 | Approved |
| PRD-FR-006 | System shall resolve notes to pitch frequencies | SRS-NOTE-002, SRS-NOTE-003 | ARC-PITCH | FrequencyResolver | ANA/TEST | TC-FREQ-001, TC-FREQ-002, TC-FREQ-003, TC-FREQ-004, TC-FREQ-005, TC-FREQ-006 | Approved |
| PRD-FR-007 | System shall use A4 = 440 Hz by default | SRS-NOTE-002 | ARC-PITCH | FrequencyResolver | TEST | TC-FREQ-001 | Approved |
| PRD-FR-008 | System shall support configurable reference pitch (source: PRD section 11, FR-029) | SRS-NOTE-005 | ARC-PITCH | FrequencyResolver (TDD 13.1.1) | TEST | TC-FREQ-007, TC-FREQ-008 | Approved |
| PRD-FR-009 | System shall preserve note timing | SRS-COMP-002 | ARC-COMPOSITION | MusicalEvent | TEST | TC-NOTE-001 | Approved |
| PRD-FR-010 | System shall support note duration | SRS-COMP-002 | ARC-COMPOSITION | MusicalEvent.duration | TEST | TC-SCHED-004 | Approved |
| PRD-FR-011 | System shall support note velocity | SRS-MIDI-003 | ARC-COMPOSITION | MusicalEvent.velocity | TEST | TC-COMP-004 | Approved |

# 8. Solfège Mapping Traceability

| PRD ID | Product Requirement | SRS ID | Design Component | Implementation | Verification | Test ID | Status |
|---|---|---|---|---|---|---|---|
| PRD-FR-020 | System shall map notes to Solfège | SRS-SOL-001 | SolfegeMapper | solfege/mapper.py | TEST | TC-SOL-005 | Approved |
| PRD-FR-021 | C shall map to Do | SRS-SOL-001 | Fixed-Do Mapper | FixedDoMapper | TEST | TC-SOL-001, TC-SOL-003 | Approved |
| PRD-FR-022 | D shall map to Re | SRS-SOL-001 | Fixed-Do Mapper | FixedDoMapper | TEST | TC-SOL-001, TC-SOL-003 | Approved |
| PRD-FR-023 | E shall map to Mi | SRS-SOL-001 | Fixed-Do Mapper | FixedDoMapper | TEST | TC-SOL-001, TC-SOL-003 | Approved |
| PRD-FR-024 | F shall map to Fa | SRS-SOL-001 | Fixed-Do Mapper | FixedDoMapper | TEST | TC-SOL-001, TC-SOL-003 | Approved |
| PRD-FR-025 | G shall map to Sol | SRS-SOL-001 | Fixed-Do Mapper | FixedDoMapper | TEST | TC-SOL-001, TC-SOL-003 | Approved |
| PRD-FR-026 | A shall map to La | SRS-SOL-001 | Fixed-Do Mapper | FixedDoMapper | TEST | TC-SOL-001, TC-SOL-003 | Approved |
| PRD-FR-027 | B shall map to Ti | SRS-SOL-001 | Fixed-Do Mapper | FixedDoMapper | TEST | TC-SOL-001, TC-SOL-003 | Approved |
| PRD-FR-028 | Octave shall not alter Fixed-Do syllable | SRS-SOL-002 | Solfège Mapping Layer | FixedDoMapper | TEST | TC-SOL-002 | Approved |
| PRD-FR-029 | Mapping shall be configurable/extensible | SRS-SOL-003 | Mapper Strategy | SolfegeMapper | REVIEW/TEST | TC-SOL-005 | Approved |
| PRD-FR-030 | Architecture shall support future chromatic Solfège | SRS-SOL-004 | Mapper abstraction | ChromaticMapperextension point | REVIEW | TC-SOL-004 | Deferred |

### 8.1 Canonical Fixed-Do Mapping

| Pitch Class | Solfège |
|---|---|
| C | Do |
| D | Re |
| E | Mi |
| F | Fa |
| G | Sol |
| A | La |
| B | Ti |

### 8.2 Canonical Verification Sequence

Input:

C4 D4 E4 F4 G4 A4 B4 C5

Expected:

Do Re Mi Fa Sol La Ti Do

# 9. Phonetic Processing Traceability

| PRD ID | Requirement | SRS ID | Design | Implementation | Verification | Test |
|---|---|---|---|---|---|---|
| PRD-FR-040 | System shall convert Solfège syllables into phonetic components | SRS-PHON-001 | Phonetic Layer | PhoneticResolver | TEST | TC-PHON-002 |
| PRD-FR-041 | Do shall resolve to d + o | SRS-PHON-001, SRS-PHON-002, SRS-PHON-003 | Phonetic Dictionary | phonetics/do | TEST | TC-PHON-001 |
| PRD-FR-042 | Re shall resolve to r + e | SRS-PHON-001 | Phonetic Dictionary | phonetics/re | TEST | TC-PHON-002 |
| PRD-FR-043 | Mi shall resolve to m + i | SRS-PHON-001 | Phonetic Dictionary | phonetics/mi | TEST | TC-PHON-002 |
| PRD-FR-044 | Fa shall resolve to f + a | SRS-PHON-001 | Phonetic Dictionary | phonetics/fa | TEST | TC-PHON-002 |
| PRD-FR-045 | Sol shall resolve to s + o + l | SRS-PHON-001, SRS-PHON-004 | Phonetic Dictionary | phonetics/sol | TEST | TC-PHON-002 |
| PRD-FR-046 | La shall resolve to l + a | SRS-PHON-001 | Phonetic Dictionary | phonetics/la | TEST | TC-PHON-002 |
| PRD-FR-047 | Ti shall resolve to t + i | SRS-PHON-001 | Phonetic Dictionary | phonetics/ti | TEST | TC-PHON-002 |
| PRD-FR-048 | Phonetic definitions shall be extensible | SRS-PHON-001 | Phonetic abstraction | phonetics/ | REVIEW/TEST | TC-PHON-003, TC-PHON-004 |

# 10. Vocal Synthesis Traceability

| PRD ID | Requirement | SRS ID | TDD Component | TSD Component | Test |
|---|---|---|---|---|---|
| PRD-FR-060 | System shall synthesize digital vocal audio | SRS-SYN-001, SRS-SYN-003 | Vocal Synthesis Engine | VocalSynthesisEngine | TC-VOC-001, TC-VOC-002 |
| PRD-FR-061 | System shall generate pitched vocal sources | SRS-SYN-001 | Oscillator / Harmonic Generator | SineOscillator, HarmonicGenerator | TC-OSC-001, TC-OSC-002 |
| PRD-FR-062 | System shall support additive synthesis | SRS-SYN-002 | Additive Engine | AdditiveVocalSynthesisEngine | TC-OSC-003, TC-VOC-004 |
| PRD-FR-063 | System shall support configurable harmonic amplitudes | SRS-SYN-002 | Harmonic Processor | HarmonicGenerator | TC-OSC-004, TC-OSC-005 |
| PRD-FR-064 | System shall support phase configuration | SRS-SYN-002 | Oscillator | SineOscillator | TC-OSC-001 |
| PRD-FR-065 | System shall synthesize phoneme/vowel components | SRS-SYN-004, SRS-PHON-003 | Phonetic Synthesizer | PhoneticResolver / VocalEngine | TC-VOC-002 |
| PRD-FR-066 | System shall produce distinguishable Solfège syllables | SRS-SYN-003 | Vocal Pipeline | Full synthesis pipeline | TC-VOC-002, TC-FORM-002 |
| PRD-FR-067 | System shall maintain requested pitch | SRS-SYN-001 | Pitch/Frequency Layer | FrequencyResolver / oscillator | TC-VOC-003 |
| PRD-FR-068 | System shall maintain requested note duration | SRS-SYN-004 | Envelope/Scheduler | ADSR, scheduler | TC-VOC-005 |

# 11. Voice Profile Traceability

| PRD ID | Requirement | SRS ID | Architecture | Implementation | Verification | Test |
|---|---|---|---|---|---|---|
| PRD-FR-080 | System shall support voice profiles | SRS-VOICE-001, SRS-VOICE-002 | Voice Layer | VoiceProfile | TEST | TC-VOICE-001, TC-VOICE-002 |
| PRD-FR-081 | Profiles shall contain vocal identity | SRS-VOICE-002 | Voice Registry | VoiceProfile.identity | TEST | TC-VOICE-002 |
| PRD-FR-082 | Profiles shall define frequency ranges | SRS-VOICE-004, SRS-VOICE-005 | Voice Registry | VoiceProfile.range | TEST | TC-VOICE-005, TC-VOICE-006 |
| PRD-FR-083 | System shall support Soprano | SRS-VOICE-001 | Voice Registry | voices/soprano.json | TEST | TC-VOICE-007 |
| PRD-FR-084 | System shall support Alto | SRS-VOICE-001 | Voice Registry | voices/alto.json | TEST | TC-VOICE-007 |
| PRD-FR-085 | System shall support Tenor | SRS-VOICE-001 | Voice Registry | voices/tenor.json | TEST | TC-VOICE-007 |
| PRD-FR-086 | System shall support Bass | SRS-VOICE-001 | Voice Registry | voices/bass.json | TEST | TC-VOICE-007 |
| PRD-FR-087 | Voice profiles shall support harmonic characteristics | SRS-VOICE-003, SRS-SYN-002 | Vocal Engine | VoiceProfile.harmonics | TEST | TC-VOICE-004, TC-VOC-004 |
| PRD-FR-088 | Voice profiles shall support formant characteristics | SRS-VOICE-003, SRS-SYN-003 | Formant Processor | VoiceProfile.formants | TEST | TC-FORM-001 |
| PRD-FR-089 | Voice profiles shall support ADSR parameters | SRS-VOICE-003, SRS-EXP-001 | Envelope Processor | VoiceProfile.adsr | TEST | TC-VOICE-004 |
| PRD-FR-090 | Voice profiles shall support vibrato | SRS-VOICE-003, SRS-EXP-002 | Vibrato Processor | VoiceProfile.vibrato | TEST | TC-VOICE-004 |
| PRD-FR-091 | Voice profiles shall support breathiness | SRS-VOICE-003, SRS-EXP-005 | Breath Processor | VoiceProfile.breathiness | TEST | TC-VOICE-004 |
| PRD-FR-092 | Voice profiles shall support brightness | SRS-VOICE-003 | Harmonic/Formant DSP | VoiceProfile.brightness | TEST | TC-VOICE-004 |
| PRD-FR-093 | Voice profiles shall support effects | SRS-VOICE-003, SRS-EXP-003 | Effects Layer | VoiceProfile.effects | TEST | TC-VOICE-004 |

# 12. ADSR Envelope Traceability

| Requirement | SRS ID | Design Component | Test | Expected Result |
|---|---|---|---|---|
| Attack shall be configurable | SRS-EXP-001 | EnvelopeGenerator | TC-ADSR-001 | Signal rises during attack |
| Decay shall be configurable | SRS-EXP-001 | EnvelopeGenerator | TC-ADSR-002 | Signal transitions toward sustain |
| Sustain level shall be configurable | SRS-EXP-001 | EnvelopeGenerator | TC-ADSR-003 | Sustain amplitude matches configuration |
| Release shall be configurable | SRS-EXP-001 | EnvelopeGenerator | TC-ADSR-004 | Signal falls during release |
| Invalid ADSR values shall be rejected | SRS-EXP-001 | Validation Layer | TC-ADSR-005 | ConfigurationError |
| Envelope lifecycle shall be deterministic | SRS-EXP-001 | Voice Lifecycle | TC-ADSR-006 | ATTACK → DECAY → SUSTAIN → RELEASE → COMPLETE |

# 13. Formant Processing Traceability

| Requirement | SRS ID | Design | Implementation | Verification |
|---|---|---|---|---|
| System shall support formant processing | SRS-SYN-003 | Formant Processor | FormantProcessor | TC-FORM-001 |
| Formants shall be configurable | SRS-SYN-003 | Formant Configuration | Voice profiles | TC-FORM-001 |
| Vowels shall have distinguishable spectral characteristics | SRS-SYN-003 | Formant Model | Formant filters | TC-FORM-002 |
| Formant processing shall operate independently of pitch | SRS-SYN-003 | DSP Layer | Formant processor | TC-FORM-002 |
| Formant configuration shall be voice-specific | SRS-SYN-003, SRS-VOICE-003 | Voice Layer | Voice profiles | TC-FORM-001, TC-FORM-003 |

# 14. Vibrato Traceability

| Requirement | SRS ID | Design | Implementation | Test |
|---|---|---|---|---|
| Vibrato shall be configurable | SRS-EXP-002 | Vibrato Processor | VibratoProcessor | TC-VIB-005 |
| Vibrato shall support rate | SRS-EXP-002 | LFO | Vibrato.rate | TC-VIB-002 |
| Vibrato shall support depth | SRS-EXP-002 | Pitch Modulation | Vibrato.depth | TC-VIB-003 |
| Vibrato shall support delay | SRS-EXP-002 | Envelope/Automation | Vibrato.delay | TC-VIB-004 |
| Vibrato shall be optionally disabled | SRS-EXP-002 | Voice Profile | enabled | TC-VIB-001 |
| Vibrato shall preserve nominal pitch | SRS-EXP-002 | Pitch Processor | VibratoProcessor | TC-VIB-001 |

# 15. Breathiness Traceability

| Requirement | SRS ID | Design | Implementation | Test |
|---|---|---|---|---|
| System shall support breathiness | SRS-EXP-005 | Breathiness Processor | BreathinessProcessor | TC-BREATH-001, TC-BREATH-002 |
| Breathiness shall be configurable | SRS-EXP-005 | Voice Profile | breathiness | TC-BREATH-002 |
| Breathiness shall remain bounded | SRS-EXP-005 | Validation Layer | Parameter validation | TC-BREATH-003 |
| Breathiness shall use controlled noise | SRS-EXP-005 | Noise Generator | NoiseGenerator | TC-BREATH-004 |
| Breathiness shall be mixed with vocal source | SRS-EXP-005 | DSP Pipeline | Mixer | TC-BREATH-002 |

# 16. Effects Traceability

| Requirement | SRS ID | Design Component | Implementation | Test |
|---|---|---|---|---|
| System shall support audio effects | SRS-EXP-003 | Effects Layer | AudioEffect | TC-FX-001 |
| System shall support reverb | SRS-EXP-003 | Reverb Effect | Reverb | TC-FX-001, TC-FX-002 |
| Effects shall be configurable | SRS-EXP-003 | Effect Configuration | JSON/profile configuration | TC-FX-003 |
| Effects shall be chainable | SRS-EXP-003 | Effects Pipeline | EffectChain | TC-FX-004 |
| Architecture shall permit future delay | SRS-NFR-002 | Effects abstraction | Delay extension point | GAP (no QA case) |
| Architecture shall permit future chorus | SRS-NFR-002 | Effects abstraction | Chorus extension point | GAP (no QA case) |
| Architecture shall permit future EQ | SRS-NFR-002 | Effects abstraction | Equalizer extension point | GAP (no QA case) |
| Architecture shall permit future compression | SRS-NFR-002 | Effects abstraction | Compressor extension point | GAP (no QA case) |

# 17. Composition and Sequencing Traceability

| PRD ID | Requirement | SRS ID | Design | Implementation | Test |
|---|---|---|---|---|---|
| PRD-FR-160 | System shall support compositions | SRS-COMP-002 | Composition Model | Composition | TC-RENDER-001 |
| PRD-FR-161 | Composition shall contain tracks | SRS-COMP-003 | Track Model | Track | TC-RENDER-003 |
| PRD-FR-162 | Tracks shall contain events | SRS-COMP-002 | Event Model | MusicalEvent | TC-RENDER-001 |
| PRD-FR-163 | Events shall have start times | SRS-COMP-002 | Timing Model | start_time_seconds | TC-SCHED-001 |
| PRD-FR-164 | Events shall have durations | SRS-COMP-002, SRS-ERR-002 | Timing Model | duration_seconds | TC-COMP-004 |
| PRD-FR-165 | Events shall have velocity | SRS-COMP-002, SRS-MIDI-003 | Event Model | velocity | TC-COMP-005 |
| PRD-FR-166 | Composition shall support tempo | SRS-COMP-004 | Timing System | tempo_bpm | TC-COMP-006, TC-SCHED-005 |
| PRD-FR-167 | System shall normalize timing internally to seconds | SRS-COMP-004 | Timing Normalizer | TimingNormalizer | TC-SCHED-004, TC-SCHED-005 |
| PRD-FR-168 | System shall schedule events correctly | SRS-COMP-002 | Composition Scheduler | Scheduler | TC-SCHED-001, TC-SCHED-002, TC-SCHED-003 |

# 18. JSON Composition Input Traceability

| Requirement | SRS ID | Implementation | Verification |
|---|---|---|---|
| JSON composition files shall be accepted | SRS-COMP-001 | CompositionParser | TC-COMP-001 |
| JSON shall support title | SRS-COMP-001 | Composition.title | TC-COMP-001 |
| JSON shall support tempo | SRS-COMP-001, SRS-COMP-004 | Composition.tempo_bpm | TC-COMP-006 |
| JSON shall support tracks | SRS-COMP-001, SRS-COMP-003 | Track | TC-COMP-001 |
| JSON shall support voice selection | SRS-COMP-003 | voice_id | TC-COMP-001 |
| JSON shall support note events | SRS-COMP-002 | MusicalEvent | TC-COMP-001 |
| Invalid JSON shall produce controlled errors | SRS-ERR-004, SRS-COMP-006 | Validation Layer | TC-COMP-002 |
| Required fields shall be validated | SRS-COMP-006 | Schema Validator | TC-COMP-003 |

# 19. Audio Buffer Traceability

| Requirement | SRS ID | Design Component | Test |
|---|---|---|---|
| System shall represent audio internally using buffers | SRS-AUDIO-001 | AudioBuffer | TC-AUDIO-001 |
| Buffer shall contain samples | SRS-AUDIO-001 | AudioBuffer.samples | TC-AUDIO-001 |
| Buffer shall contain sample rate | SRS-AUDIO-001, SRS-AUDIO-003 | AudioBuffer.sample_rate | TC-AUDIO-001 |
| Buffer shall support channel count | SRS-AUDIO-001, SRS-AUDIO-004 | AudioBuffer.channels | TC-AUDIO-001 |
| Buffer shall report duration | SRS-AUDIO-001 | AudioBuffer.duration | TC-AUDIO-002 |
| Buffer shall report peak level | SRS-AUDIO-005 | AudioBuffer.peak | TC-AUDIO-004 |
| Buffer shall report RMS | SRS-AUDIO-001 | AudioBuffer.rms | TC-AUDIO-004 |
| Buffer shall reject invalid numerical values | SRS-AUDIO-001 | Buffer Validation | TC-AUDIO-003, TC-AUDIO-005 |

# 20. WAV Output Traceability

| Requirement | SRS ID | Design | Implementation | Verification |
|---|---|---|---|---|
| System shall export WAV | SRS-AUDIO-002 | WAV Writer | WavOutputAdapter | TC-WAV-001 |
| WAV sample rate shall be configurable | SRS-AUDIO-003 | Audio Configuration | AudioConfig | TC-WAV-002 |
| Default sample rate shall be 44.1 kHz | SRS-PERF-001, SRS-AUDIO-003 | Audio Configuration | AudioConfig | TC-WAV-002 |
| System shall support configurable bit depth | SRS-AUDIO-002 | WAV Writer | WavOutputAdapter | TC-WAV-007 |
| System shall support configurable channels | SRS-AUDIO-004 | WAV Writer | WavOutputAdapter | TC-WAV-003 |
| Exported WAV shall be structurally valid | SRS-AUDIO-002 | Audio Infrastructure | WavOutputAdapter | TC-WAV-001 |
| Exported WAV shall have requested duration | SRS-AUDIO-002 | Renderer | Renderer pipeline | TC-WAV-004 |
| Exported WAV shall contain non-empty audio | SRS-AUDIO-002 | Audio Validation | Output validator | TC-WAV-001 |

# 21. MIDI Traceability

MIDI is part of the extensibility roadmap and is therefore represented separately from the minimum offline rendering baseline.

| Requirement | SRS ID | Architecture | Implementation | Verification | Status |
|---|---|---|---|---|---|
| System shall support MIDI input | SRS-MIDI-004 | MIDI Adapter | midi/ | GAP (no QA case) | Planned |
| System shall support NOTE_ON | SRS-MIDI-001 | MIDI Event Adapter | MidiNoteOn | GAP (no QA case) | Planned |
| System shall support NOTE_OFF | SRS-MIDI-002 | MIDI Event Adapter | MidiNoteOff | GAP (no QA case) | Planned |
| MIDI velocity shall be normalized | SRS-MIDI-003 | MIDI Adapter | Velocity converter | GAP (no QA case) | Planned |
| MIDI notes shall map to Solfège | SRS-MIDI-001, SRS-NOTE-001 | MIDI → Domain → Solfège | Pipeline | GAP (no QA case) | Planned |
| MIDI timing shall be converted to internal timing | SRS-MIDI-005 | Timing Layer | MIDI scheduler | GAP (no QA case) | Planned |

# 22. Polyphony Traceability

| Requirement | SRS ID | Design | Implementation | Verification |
|---|---|---|---|---|
| System shall support multiple simultaneous voices | SRS-CHOIR-001 | Voice Manager | VoiceManager | TC-MIX-002 |
| System shall support multiple tracks | SRS-COMP-003 | Track Mixer | Mixer | TC-RENDER-003 |
| Simultaneous events shall render concurrently | SRS-CHOIR-001 | Scheduler/Renderer | Offline Renderer | TC-MIX-002 |
| Tracks shall support independent voices | SRS-CHOIR-002 | Track/Voice Model | Voice Registry | TC-RENDER-003 |
| Mixed output shall preserve timing | SRS-CHOIR-003 | Mixer | Mixer | TC-MIX-001, TC-MIX-003 |
| Architecture shall support SATB | SRS-CHOIR-002 | Polyphonic Voice Architecture | Soprano/Alto/Tenor/Bass | GAP (no QA case) |

# 23. Choir Humanization Traceability

| Requirement | SRS ID | Design | Implementation | Test | Status |
|---|---|---|---|---|---|
| System shall support micro-detuning | SRS-CHOIR-005 | Choir Humanization | HumanizationProcessor | GAP (no QA case) | Planned |
| System shall support timing variation | SRS-CHOIR-005 | Choir Humanization | Timing variation | GAP (no QA case) | Planned |
| System shall support expression variation | SRS-CHOIR-005 | Choir Humanization | Expression variation | GAP (no QA case) | Planned |
| System shall support stereo spreading | SRS-CHOIR-004 | Spatial Processing | Stereo spread | TC-MIX-005 | Planned |
| Humanization shall support deterministic seeds | SRS-CHOIR-005 | Randomization Service | Seeded RNG | GAP (no QA case) | Planned |

# 24. CLI Traceability

| Requirement | SRS ID | Command | Test |
|---|---|---|---|
| System shall provide CLI access | SRS-CLI-001 | svs (python -m svs, installed console script) | TC-CLI-001, TC-CLI-007, TC-PKG-003, TC-PKG-006 |
| CLI shall synthesize a single note | SRS-CLI-002 | svs sing | TC-CLI-001 |
| CLI shall render compositions | SRS-CLI-003 | svs render | TC-CLI-002 |
| CLI shall validate compositions | SRS-CLI-003, SRS-COMP-006 | svs validate | TC-CLI-003 |
| CLI shall list available voices | SRS-CLI-004 | svs voices | TC-CLI-004 |
| CLI shall provide useful validation errors | SRS-CLI-001, SRS-ERR-001 | Error subsystem | TC-CLI-005, TC-CLI-006 |
| CLI shall support output path configuration | SRS-CLI-003 | CLI arguments | TC-CLI-002 |

# 25. Python API Traceability

| Requirement | SRS ID | API | Test |
|---|---|---|---|
| System shall expose a Python API | SRS-API-001 | SolfegeVoiceSynthesizer | TC-API-008 |
| API shall synthesize a note | SRS-API-003 | synthesize_note() | TC-API-001 |
| API shall render compositions | SRS-API-004 | render_composition() | TC-API-004 |
| API shall render files | SRS-API-004 | render_file() | TC-API-005 |
| API shall export WAV | SRS-AUDIO-002, SRS-API-004 | export_wav() | TC-API-006 |
| API shall list voices | SRS-API-002 | list_voices() | TC-API-002 |
| API shall retrieve a voice | SRS-API-002 | get_voice() | TC-API-002 |
| API shall validate notes | SRS-FR-002, SRS-API-001 | validate_note() | TC-API-003 |

# 26. Configuration Traceability

| Requirement | SRS ID | Design | Implementation | Test |
|---|---|---|---|---|
| Configuration shall be externalized | SRS-MAINT-002 | Configuration Layer | config/ | TC-CONFIG-001 |
| System shall support JSON configuration | SRS-MAINT-002 | Configuration Provider | JSON loader | TC-CONFIG-002 |
| Voice definitions shall be configurable | SRS-VOICE-002, SRS-VOICE-003 | Voice Registry | voices/*.json | TC-CONFIG-002 |
| Solfège mapping shall be configurable | SRS-SOL-003 | Mapper Provider | fixed_do.json | TC-SOL-005 |
| Environment variables shall override configuration | SRS-MAINT-002 | Config precedence | Environment Provider | TC-CONFIG-003 |
| Runtime configuration shall override environment/config defaults | SRS-MAINT-002 | Configuration Manager | Runtime options | TC-CONFIG-003 |

### Configuration Precedence

Default Configuration

```
        ↓
```

Configuration File

```
        ↓
```

Environment Variables

```
        ↓
```

Runtime Configuration

# 27. Error Handling Traceability

| Requirement | SRS ID | Exception | Verification |
|---|---|---|---|
| Invalid notes shall produce controlled errors | SRS-ERR-001 | InvalidNoteError | TC-ERR-002 |
| Invalid configuration shall produce controlled errors | SRS-MAINT-002, SRS-API-005 | ValidationError | TC-CONFIG-004, TC-ERR-001 |
| Invalid voice selection shall produce controlled errors | SRS-ERR-003 | VoiceRangeError / validation | TC-VOICE-003 |
| Mapping errors shall be identifiable | SRS-API-005 | SolfegeMappingError | TC-ERR-004 |
| Synthesis failures shall be identifiable | SRS-API-005 | SynthesisError | TC-ERR-005 |
| Audio failures shall be identifiable | SRS-API-005 | AudioError | TC-ERR-006 |
| MIDI failures shall be identifiable | SRS-ERR-005 | MidiError | GAP (no QA case) |
| All application exceptions shall derive from SVS error hierarchy | SRS-API-005 | SVSError | TC-ERR-001, TC-ERR-007 |

# 28. Non-Functional Requirements Traceability

## 28.1 Performance

| NFR ID | Requirement | Architecture | Verification | Test |
|---|---|---|---|---|
| PRD-NFR-001 | System should render efficiently for offline synthesis | Layered pipeline | PERF | TC-PERF-001 |
| PRD-NFR-002 | Processing shall avoid unnecessary data copies | Audio infrastructure | REVIEW/PERF | TC-PERF-002 |
| PRD-NFR-003 | DSP operations should support numerical array processing | DSP Layer | REVIEW/PERF | TC-PERF-003 |
| PRD-NFR-004 | Renderer shall scale with composition complexity | Renderer | PERF | TC-PERF-005 |

## 28.2 Audio Quality

| NFR ID | Requirement | Verification | Test |
|---|---|---|---|
| PRD-NFR-010 | Output shall contain valid numerical samples | AUD | TC-AUDIO-003 |
| PRD-NFR-011 | Output shall not contain NaN values | TEST | TC-AUDIO-003 |
| PRD-NFR-012 | Output shall not contain infinite values | TEST | TC-AUDIO-003 |
| PRD-NFR-013 | Output shall maintain requested sample rate | TEST | TC-WAV-002 |
| PRD-NFR-014 | Output shall maintain requested duration | AUD | TC-WAV-004 |
| PRD-NFR-015 | Output shall have measurable peak and RMS levels | AUD | TC-AUDIO-004 |
| PRD-NFR-016 | Synthesized pitch shall correspond to requested note | AUD | TC-VOC-003 |
| PRD-NFR-017 | Solfège phonetics shall be perceptibly distinguishable | AUD | TC-VOC-002, TC-FORM-002 |

## 28.3 Reliability

| NFR ID | Requirement | Verification | Test |
|---|---|---|---|
| PRD-NFR-020 | Invalid input shall fail predictably | TEST | TC-ERR-001 |
| PRD-NFR-021 | Rendering failures shall not silently produce corrupt output | TEST | TC-REL-003, TC-RENDER-006 |
| PRD-NFR-022 | Deterministic configuration shall produce reproducible output | TEST | TC-RENDER-005 |
| PRD-NFR-023 | Test suite shall execute consistently in CI | TEST | TC-REL-002 |

## 28.4 Maintainability

| NFR ID | Requirement | Verification | Test |
|---|---|---|---|
| PRD-NFR-030 | System shall use modular components | REVIEW | GAP (no QA case) |
| PRD-NFR-031 | Musical mapping shall be replaceable | REVIEW | GAP (no QA case) |
| PRD-NFR-032 | Vocal synthesis engines shall be replaceable | REVIEW | GAP (no QA case) |
| PRD-NFR-033 | Audio effects shall use extensible abstractions | REVIEW | GAP (no QA case) |
| PRD-NFR-034 | Configuration shall remain separate from implementation | REVIEW | GAP (no QA case) |
| PRD-NFR-035 | Public APIs shall remain documented | REVIEW | GAP (no QA case) |

## 28.5 Portability

| NFR ID | Requirement | Verification | Test |
|---|---|---|---|
| PRD-NFR-040 | System should run on supported Python platforms | E2E | TC-PORT-001, TC-PORT-002, TC-PORT-003, TC-PORT-004 |
| PRD-NFR-041 | Audio generation shall not depend on a specific GUI | REVIEW | GAP (no QA case) |
| PRD-NFR-042 | Offline renderer shall operate without real-time audio hardware | E2E | TC-RENDER-001 |

# 29. Architecture Traceability

The following table maps requirements to the major architectural layers defined in the SAD.

| Architecture ID | Component | Primary Responsibilities | Requirements Covered |
|---|---|---|---|
| ARC-001 | External Interface Layer | CLI/API/MIDI interfaces | SRS-CLI-001, SRS-CLI-002, SRS-CLI-003, SRS-COMP-006, SRS-CLI-004, SRS-ERR-001, SRS-API-001, SRS-API-003, SRS-API-004, SRS-AUDIO-002, SRS-API-002, SRS-FR-002 |
| ARC-002 | Application Layer | Application orchestration | SRS-SYN-001, SRS-SYN-003, 160–168 |
| ARC-003 | Domain Layer | Notes/events/compositions | SRS-FR-001, SRS-FR-002, SRS-FR-003, SRS-NOTE-001, SRS-NOTE-002, SRS-NOTE-003, SRS-COMP-002, SRS-MIDI-003, 160–177 |
| ARC-004 | Solfège Layer | Musical-to-Solfège mapping | SRS-SOL-001, SRS-SOL-002, SRS-SOL-003, SRS-SOL-004 |
| ARC-005 | Phonetic Layer | Syllable decomposition | SRS-PHON-001, SRS-PHON-002, SRS-PHON-003, SRS-PHON-004 |
| ARC-006 | Voice Layer | Voice profiles and registry | SRS-VOICE-001, SRS-VOICE-002, SRS-VOICE-004, SRS-VOICE-005, SRS-VOICE-003, SRS-SYN-002, SRS-SYN-003, SRS-EXP-001, SRS-EXP-002, SRS-EXP-005, SRS-EXP-003 |
| ARC-007 | Synthesis Layer | Vocal signal generation | SRS-SYN-001, SRS-SYN-003, SRS-SYN-002, SRS-SYN-004, SRS-PHON-003 |
| ARC-008 | DSP Layer | Formants/envelope/vibrato/breath/effects | SRS-EXP-001, SRS-SYN-003, SRS-VOICE-003, SRS-EXP-002, SRS-EXP-005, SRS-EXP-003, SRS-NFR-002 |
| ARC-009 | Composition Layer | Tracks/events/timing | SRS-COMP-002, SRS-COMP-003, SRS-ERR-002, SRS-MIDI-003, SRS-COMP-004, SRS-COMP-001, SRS-ERR-004, SRS-COMP-006 |
| ARC-010 | Audio Infrastructure | Buffers/mixer/WAV | SRS-AUDIO-001, SRS-AUDIO-003, SRS-AUDIO-004, SRS-AUDIO-005, SRS-AUDIO-002, SRS-PERF-001 |
| ARC-011 | MIDI Layer | MIDI event processing | SRS-MIDI-004, SRS-MIDI-001, SRS-MIDI-002, SRS-MIDI-003, SRS-NOTE-001, SRS-MIDI-005 |
| ARC-012 | Infrastructure Layer | Configuration/logging/filesystem | SRS-MAINT-002, SRS-VOICE-002, SRS-VOICE-003, SRS-SOL-003, SRS-ERR-001, SRS-API-005, SRS-ERR-003, SRS-ERR-005 |

# 30. Technical Design Traceability

| TDD ID | Technical Design | Related Requirements |
|---|---|---|
| TDD-001 | Musical Note Domain Model | SRS-FR-001, SRS-FR-002, SRS-FR-003, SRS-NOTE-001, SRS-NOTE-002, SRS-NOTE-003, SRS-NOTE-004, SRS-COMP-002, SRS-MIDI-003 |
| TDD-002 | Note Parsing | SRS-FR-001, SRS-FR-002, SRS-FR-003, SRS-NOTE-001, SRS-NOTE-004 |
| TDD-003 | Frequency Resolution | SRS-NOTE-002, SRS-NOTE-003, SRS-NOTE-005 |
| TDD-004 | Solfège Mapper Interface | SRS-SOL-001, SRS-SOL-002, SRS-SOL-003, SRS-SOL-004 |
| TDD-005 | Fixed-Do Mapper | SRS-SOL-001, SRS-SOL-002, SRS-SOL-004 |
| TDD-006 | Phonetic Resolver | SRS-PHON-001, SRS-PHON-002, SRS-PHON-003, SRS-PHON-004 |
| TDD-007 | Voice Profile Model | SRS-VOICE-001, SRS-VOICE-002, SRS-VOICE-004, SRS-VOICE-005, SRS-VOICE-003, SRS-SYN-002, SRS-SYN-003, SRS-EXP-001, SRS-EXP-002, SRS-EXP-005, SRS-EXP-003 |
| TDD-008 | Oscillator (SineOscillator, TDD 45.4.1) | SRS-SYN-001, SRS-SYN-002, SRS-SYN-005 |
| TDD-009 | Harmonic Generator | SRS-SYN-001, SRS-SYN-002 |
| TDD-010 | Vocal Synthesis Engine | SRS-SYN-001, SRS-SYN-003, SRS-SYN-002, SRS-SYN-004, SRS-PHON-003 |
| TDD-011 | ADSR Envelope Generator | SRS-EXP-001 |
| TDD-012 | Formant Processor | SRS-SYN-003, SRS-VOICE-003 |
| TDD-013 | Vibrato Processor | SRS-EXP-002 |
| TDD-014 | Breathiness Processor | SRS-EXP-005 |
| TDD-015 | Effects Framework | SRS-EXP-003, SRS-NFR-002 |
| TDD-016 | Audio Buffer | SRS-AUDIO-001, SRS-AUDIO-003, SRS-AUDIO-004, SRS-AUDIO-005 |
| TDD-017 | Mixer | SRS-CHOIR-001, SRS-COMP-003, SRS-CHOIR-002, SRS-CHOIR-003, SRS-CHOIR-004, SRS-AUDIO-004, SRS-AUDIO-005, SRS-AUDIO-006 |
| TDD-018 | Composition Model | SRS-COMP-002, SRS-COMP-003, SRS-ERR-002, SRS-MIDI-003, SRS-COMP-004 |
| TDD-019 | Composition Parser | SRS-COMP-001, SRS-COMP-004, SRS-COMP-003, SRS-COMP-002, SRS-ERR-004, SRS-COMP-006 |
| TDD-020 | Offline Renderer | SRS-SYN-001, SRS-SYN-003, SRS-SYN-002, SRS-SYN-004, SRS-PHON-003, 160–197 |
| TDD-021 | WAV Output Adapter (WavOutputAdapter) | SRS-AUDIO-002, SRS-AUDIO-003, SRS-PERF-001, SRS-AUDIO-004 |
| TDD-022 | CLI | SRS-CLI-001, SRS-CLI-002, SRS-CLI-003, SRS-COMP-006, SRS-CLI-004, SRS-ERR-001 |
| TDD-023 | Python API | SRS-API-001, SRS-API-003, SRS-API-004, SRS-AUDIO-002, SRS-API-002, SRS-FR-002 |
| TDD-024 | MIDI Adapter | SRS-MIDI-004, SRS-MIDI-001, SRS-MIDI-002, SRS-MIDI-003, SRS-NOTE-001, SRS-MIDI-005 |
| TDD-025 | Choir Humanization | SRS-CHOIR-005, SRS-CHOIR-004 |

# 31. Technical Specification Traceability

| TSD ID | Specification | Related Requirements |
|---|---|---|
| TSD-001 | MIDI range 0–127 | SRS-NOTE-001 |
| TSD-002 | MIDI velocity 0–127 | SRS-MIDI-003, 203 |
| TSD-003 | Velocity normalization 0.0–1.0 | SRS-MIDI-003, 203 |
| TSD-004 | A4 reference = 440 Hz | SRS-NOTE-002 |
| TSD-005 | MIDI frequency calculation | SRS-NOTE-002, SRS-NOTE-003 |
| TSD-006 | Audio default sample rate = 44.1 kHz | SRS-PERF-001, SRS-AUDIO-003 |
| TSD-007 | ADSR parameter validation | SRS-EXP-001 |
| TSD-008 | Vibrato rate/depth/delay | SRS-EXP-002 |
| TSD-009 | Breathiness range 0.0–1.0 | SRS-EXP-005 |
| TSD-010 | AudioBuffer structure | SRS-AUDIO-001, SRS-AUDIO-003, SRS-AUDIO-004, SRS-AUDIO-005 |
| TSD-011 | Composition timing in seconds | SRS-COMP-004 |
| TSD-012 | Voice lifecycle | SRS-EXP-001 |
| TSD-013 | WAV output | SRS-AUDIO-002, SRS-AUDIO-003, SRS-PERF-001, SRS-AUDIO-004 |
| TSD-014 | Configuration precedence | SRS-MAINT-002, SRS-VOICE-002, SRS-VOICE-003, SRS-SOL-003 |
| TSD-015 | Exception hierarchy | SRS-ERR-001, SRS-MAINT-002, SRS-API-005, SRS-ERR-003, SRS-ERR-005 |

# 32. Core Data Model Traceability

## 32.1 MusicalNote

| Attribute | Requirement |
|---|---|
| midi_number | SRS-NOTE-001 |
| note_name | SRS-FR-001, SRS-FR-002, SRS-FR-003 |
| pitch_class | SRS-FR-002 |
| octave | SRS-FR-003 |
| frequency | SRS-NOTE-002, SRS-NOTE-003 |

## 32.2 MusicalEvent

| Attribute | Requirement |
|---|---|
| note | SRS-FR-001 |
| start_time_seconds | SRS-COMP-002, 163 |
| duration_seconds | SRS-COMP-002, 164 |
| velocity | SRS-MIDI-003, 165 |

## 32.3 VoiceProfile

| Attribute | Requirement |
|---|---|
| identity | SRS-VOICE-002 |
| frequency_range | SRS-VOICE-004, SRS-VOICE-005 |
| harmonics | SRS-VOICE-003, SRS-SYN-002 |
| formants | SRS-VOICE-003, SRS-SYN-003 |
| adsr | SRS-VOICE-003, SRS-EXP-001 |
| vibrato | SRS-VOICE-003, SRS-EXP-002 |
| breathiness | SRS-VOICE-003, SRS-EXP-005 |
| brightness | SRS-VOICE-003 |
| effects | SRS-VOICE-003, SRS-EXP-003 |

## 32.4 AudioBuffer

| Attribute | Requirement |
|---|---|
| samples | SRS-AUDIO-001 |
| sample_rate | SRS-AUDIO-001, SRS-AUDIO-003 |
| channels | SRS-AUDIO-001, SRS-AUDIO-004 |
| duration | SRS-AUDIO-001 |
| peak | SRS-AUDIO-005 |
| rms | SRS-AUDIO-001 |

# 33. End-to-End Pipeline Traceability

The canonical synthesis pipeline is:

Musical Input

```
      ↓
```

Input Validation

```
      ↓
```

Musical Note Normalization

```
      ↓
```

Pitch/Frequency Resolution

```
      ↓
```

Solfège Mapping

```
      ↓
```

Phonetic Resolution

```
      ↓
```

Voice Profile Resolution

```
      ↓
```

Vocal Source Generation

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

Envelope Processing

```
      ↓
```

Expressive DSP

```
      ↓
```

Effects

```
      ↓
```

Voice/Track Mixing

```
      ↓
```

Master Audio Buffer

```
      ↓
```

WAV / Playback Output

| Pipeline Stage | Requirements |
|---|---|
| Musical Input | SRS-FR-001, SRS-FR-002, SRS-FR-003, SRS-NOTE-001 |
| Input Validation | SRS-FR-002 |
| Note Normalization | SRS-FR-002, SRS-FR-003 |
| Frequency Resolution | SRS-NOTE-002, SRS-NOTE-003 |
| Solfège Mapping | SRS-SOL-001, SRS-SOL-002, SRS-SOL-003, SRS-SOL-004 |
| Phonetic Resolution | SRS-PHON-001, SRS-PHON-002, SRS-PHON-003, SRS-PHON-004 |
| Voice Resolution | SRS-VOICE-001, SRS-VOICE-002, SRS-VOICE-004, SRS-VOICE-005, SRS-VOICE-003, SRS-SYN-002, SRS-SYN-003, SRS-EXP-001, SRS-EXP-002, SRS-EXP-005, SRS-EXP-003 |
| Vocal Source | SRS-SYN-001, SRS-SYN-003, SRS-SYN-002 |
| Harmonic Processing | SRS-SYN-002 |
| Formant Processing | SRS-SYN-003, SRS-VOICE-003 |
| Envelope Processing | SRS-EXP-001 |
| Expressive DSP | SRS-EXP-002, SRS-EXP-005 |
| Effects | SRS-EXP-003, SRS-NFR-002 |
| Mixing | SRS-CHOIR-001, SRS-COMP-003, SRS-CHOIR-002, SRS-CHOIR-003, SRS-CHOIR-004, SRS-AUDIO-004, SRS-AUDIO-005, SRS-AUDIO-006 |
| Audio Buffer | SRS-AUDIO-001, SRS-AUDIO-003, SRS-AUDIO-004, SRS-AUDIO-005 |
| WAV Output | SRS-AUDIO-002, SRS-AUDIO-003, SRS-PERF-001, SRS-AUDIO-004 |

# 34. Test Traceability Matrix

## 34.1 Unit Tests

| Test ID | Component | Primary Requirement |
|---|---|---|
| TC-NOTE-001 | Note parser | SRS-FR-001 |
| TC-NOTE-001 | Note-name parser | SRS-FR-002 |
| TC-NOTE-006 | Octave parser | SRS-FR-003 |
| TC-NOTE-003, TC-NOTE-004, TC-NOTE-005 | MIDI parser | SRS-NOTE-001 |
| TC-NOTE-006 | Canonical sharp-spelling normalization | SRS-NOTE-004 |
| TC-NOTE-002 | Input validator | SRS-FR-002 |
| TC-FREQ-001, TC-FREQ-002, TC-FREQ-003, TC-FREQ-004, TC-FREQ-005, TC-FREQ-006 | Frequency resolver | SRS-NOTE-002, SRS-NOTE-003 |
| TC-FREQ-001 | A4 frequency | SRS-NOTE-002 |
| TC-FREQ-007, TC-FREQ-008 | Reference pitch | SRS-NOTE-005 |
| TC-SOL-005 | Solfège mapper | SRS-SOL-001 |
| TC-SOL-001, TC-SOL-003 | Fixed-Do mappings | SRS-SOL-001 |
| TC-SOL-002 | Octave invariance | SRS-SOL-002 |
| TC-PHON-002, TC-PHON-001 | Phonetic mappings | SRS-PHON-001, SRS-PHON-002, SRS-PHON-003, SRS-PHON-004 |
| TC-PHON-005, TC-PHON-006 | Syllable timing | SRS-PHON-002, SRS-PHON-003, SRS-PHON-004 |
| TC-PHON-007 | Phonetic duration validation | SRS-ERR-002 |
| TC-OSC-001, TC-OSC-002 | SineOscillator | SRS-SYN-001, SRS-SYN-002, SRS-SYN-005 |
| TC-OSC-003, TC-OSC-004, TC-OSC-005 | HarmonicGenerator | SRS-SYN-001, SRS-SYN-002, SRS-SYN-005 |
| TC-VOICE-001, TC-VOICE-002, TC-VOICE-005, TC-VOICE-006, TC-VOICE-007, TC-VOICE-004, TC-VOC-004, TC-FORM-001 | Voice profile | SRS-VOICE-001, SRS-VOICE-002, SRS-VOICE-004, SRS-VOICE-005, SRS-VOICE-003, SRS-SYN-002, SRS-SYN-003, SRS-EXP-001, SRS-EXP-002, SRS-EXP-005, SRS-EXP-003 |
| TC-ADSR-001, TC-ADSR-002, TC-ADSR-003, TC-ADSR-004, TC-ADSR-005, TC-ADSR-006 | EnvelopeGenerator (applied per event by the renderer) | SRS-EXP-001 |
| TC-FORM-001, TC-FORM-002, TC-FORM-003 | FormantProcessor | SRS-SYN-003, SRS-VOICE-003, SRS-SYN-005 |
| TC-VIB-005, TC-VIB-002, TC-VIB-003, TC-VIB-004, TC-VIB-001, TC-VIB-006 to TC-VIB-015 | VibratoProcessor (frequency curve) and the engine's phase-accumulating generator (vibrato rendered) | SRS-EXP-002 |
| TC-BREATH-001, TC-BREATH-002, TC-BREATH-003, TC-BREATH-004 | BreathinessProcessor (applied per event by the renderer) | SRS-EXP-005 |
| TC-FX-001, TC-FX-002, TC-FX-003, TC-FX-004 | ReverbEffect and EffectChain (reverb applied per track by the renderer) | SRS-EXP-003, SRS-NFR-002 |
| TC-AUDIO-001, TC-AUDIO-002, TC-AUDIO-004, TC-AUDIO-003, TC-AUDIO-005 | AudioBuffer | SRS-AUDIO-001, SRS-AUDIO-003, SRS-AUDIO-004, SRS-AUDIO-005 |
| TC-WAV-007 | Bit depth | SRS-AUDIO-002 |
| TC-WAV-002, TC-WAV-003 | Audio configuration | SRS-AUDIO-003, SRS-PERF-001, SRS-AUDIO-002, SRS-AUDIO-004 |
| TC-VOICE-001, TC-VOICE-002, TC-NOTE-002 | Python API utility functions | SRS-API-002, SRS-FR-002, SRS-API-001 |
| TC-CONFIG-001, TC-CONFIG-002, TC-SOL-005, TC-CONFIG-003 | Configuration | SRS-MAINT-002, SRS-VOICE-002, SRS-VOICE-003, SRS-SOL-003 |
| TC-ERR-002, TC-CONFIG-004, TC-ERR-001, TC-VOICE-003, TC-ERR-004, TC-ERR-005, TC-ERR-006, TC-ERR-007 | Error handling | SRS-ERR-001, SRS-MAINT-002, SRS-API-005, SRS-ERR-003, SRS-ERR-005 |

# 35. Integration Test Traceability

| Test ID | Integration Area | Requirements |
|---|---|---|
| TC-NOTE-001 | Note → timing model | SRS-COMP-002 |
| TC-SOL-005 | Note → Solfège | SRS-SOL-001, SRS-SOL-002, SRS-SOL-003, SRS-SOL-004 |
| TC-VOC-001, TC-VOC-002 | Event → vocal synthesis | SRS-SYN-001, SRS-SYN-003, SRS-SYN-002, SRS-SYN-004, SRS-PHON-003 |
| TC-VOC-002 | Phonetics → vocal synthesis | SRS-SYN-004, SRS-PHON-003 |
| TC-ADSR-006 | Voice lifecycle | SRS-EXP-001 |
| TC-FORM-002 | Pitch + formant processing | SRS-SYN-003 |
| TC-BREATH-002 | Vocal source + breathiness | SRS-EXP-005 |
| TC-FX-004 | Effects chain | SRS-EXP-003 |
| TC-SCHED-004, TC-SCHED-005 | Timing normalization | SRS-COMP-004 |
| TC-SCHED-001, TC-SCHED-002, TC-SCHED-003 | Scheduler | SRS-COMP-002 |
| TC-COMP-001 | JSON → composition | SRS-COMP-001, SRS-COMP-004, SRS-COMP-003, SRS-COMP-002, SRS-ERR-004, SRS-COMP-006 |
| TC-COMP-007 | Parse → schedule → render | SRS-COMP-001, SRS-COMP-002, SRS-CORE-001 |
| GAP (no QA case) | MIDI → Solfège | SRS-MIDI-001, SRS-NOTE-001 |
| TC-MIX-002 | Multiple voices | SRS-CHOIR-001 |
| TC-MIX-007 | Track gain | SRS-AUDIO-006 |
| TC-RENDER-003 | Track → voice | SRS-CHOIR-002 |
| TC-RENDER-007 | Render to WAV | SRS-API-004, SRS-AUDIO-002, SRS-REL-001 |
| TC-RENDER-008 | Shared mixer option validator | SRS-CORE-003, SRS-CLI-003, SRS-API-004, SRS-API-005 |
| TC-RENDER-009 | Renderer validates options first | SRS-CORE-003, SRS-CLI-003, SRS-API-004, SRS-API-005 |
| TC-RENDER-010 | API validates options before parsing | SRS-CORE-003, SRS-CLI-003, SRS-API-004, SRS-API-005 |
| TC-RENDER-011 | Command rejects bad options early | SRS-CORE-003, SRS-CLI-003, SRS-API-004, SRS-API-005 |
| TC-API-001 | Note synthesis | SRS-API-003 |
| TC-API-002 | Voices | SRS-API-002 |
| TC-API-003 | Note validation and solfège | SRS-FR-002, SRS-API-001 |
| TC-API-004, TC-API-005 | Composition and file rendering | SRS-API-004, SRS-COMP-001 |
| TC-API-006 | WAV export | SRS-AUDIO-002, SRS-API-004 |
| TC-API-007 | API errors | SRS-API-005, SRS-ERR-001, SRS-ERR-003 |
| TC-API-008 | Public surface | SRS-API-001, SRS-API-002, SRS-API-005 |
| TC-PKG-001 | Project metadata | SRS-MAINT-004, SRS-PORT-001 |
| TC-PKG-002 | Build system | SRS-CLI-001, SRS-API-004 |
| TC-PKG-003 | Console script | SRS-CLI-001 |
| TC-PKG-004 | Version and typing marker | SRS-MAINT-004 |
| TC-PKG-005 | Wheel contents and metadata | SRS-CLI-001, SRS-API-004, SRS-MAINT-004 |
| TC-PKG-006 | Installed copy | SRS-CLI-001, SRS-API-004, SRS-PORT-001 |
| TC-PKG-007 | Checkout behavior unchanged | SRS-API-004 |
| TC-CI-001 | Existing pipeline preserved | SRS-MAINT-003 |
| TC-CI-002 | Step order | SRS-CLI-001, SRS-MAINT-004 |
| TC-CI-003 | Build step | SRS-MAINT-004 |
| TC-CI-004 | Smoke test | SRS-CLI-001, SRS-PORT-001 |
| TC-CI-005 | Artifact upload | SRS-MAINT-004 |
| TC-CI-006 | Pinned actions | SRS-MAINT-004 |
| TC-CI-007 | Nothing published | SRS-SEC-001 |
| TC-CI-008 | Pinned build tools | SRS-MAINT-004 |
| TC-CI-009 | The build works | SRS-CLI-001, SRS-MAINT-004 |
| TC-EDIT-001 | Editable metadata | SRS-PORT-001, SRS-MAINT-004 |
| TC-EDIT-002 | Editable import location | SRS-PORT-001, SRS-MAINT-004 |
| TC-EDIT-003 | Editable default voices | SRS-API-004 |
| TC-EDIT-004 | Editable commands | SRS-CLI-001 |
| TC-EDIT-005 | Edits are live | SRS-API-004, SRS-MAINT-004 |
| TC-EDIT-006 | Editable uninstall | SRS-PORT-001 |
| TC-LISTEN-001 | Listening protocol contract | SRS-SYN-003, SRS-SYN-004, SRS-EXP-002, SRS-EXP-003, SRS-EXP-005, SRS-CHOIR-004, SRS-CORE-003 |
| TC-LISTEN-002 | Listening stimulus package | SRS-SYN-003, SRS-SYN-004, SRS-EXP-002, SRS-EXP-003, SRS-EXP-005, SRS-CHOIR-004 |
| TC-LISTEN-003 | Stimuli differ as named | SRS-EXP-002, SRS-EXP-003, SRS-EXP-005, SRS-CHOIR-004 |
| TC-LISTEN-004 | Listening blank form | SRS-CORE-003 |
| TC-LISTEN-005 | Listening record validation and integrity | SRS-CORE-003 |
| TC-LISTEN-006 | Listening scoring rule | SRS-SYN-003, SRS-SYN-004, SRS-EXP-002, SRS-EXP-003, SRS-EXP-005, SRS-CHOIR-004, SRS-CORE-003 |
| TC-LISTEN-007 | Listening command line | SRS-CORE-003 |
| TC-LISTEN-008 | Listening shipped voices | SRS-CORE-003 |
| TC-CIHOST-001 | CI evidence matches the workflow | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |
| TC-CIHOST-002 | CI evidence is confirmed | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |
| TC-CIHOST-003 | CI evidence is insufficient | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |
| TC-CIHOST-004 | CI evidence is malformed | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |
| TC-CIHOST-005 | CI confirmation command | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |
| TC-MEM-001 | Memory measurement harness | SRS-EXP-003, SRS-CORE-003 |
| TC-MEM-002 | Reverb peak memory | SRS-EXP-003, SRS-CORE-003 |
| TC-MEM-003 | Render peak memory | SRS-EXP-003, SRS-CORE-003 |
| TC-MEM-004 | Render memory cost drivers | SRS-EXP-003, SRS-CORE-003 |
| TC-MEM-005 | Render memory scaling | SRS-EXP-003, SRS-CORE-003 |
| TC-CIHOST-006 | CI confirmation as a module | SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001 |
| TC-VIB-006 | Curve generator matches constant pitch | SRS-EXP-002, SRS-SYN-005 |
| TC-VIB-007 | Phase accumulation | SRS-EXP-002 |
| TC-VIB-008 | No aliasing during a sweep | SRS-EXP-002 |
| TC-VIB-009 | Curve validation | SRS-EXP-002, SRS-API-005 |
| TC-VIB-010 | Engine without vibrato | SRS-EXP-002, SRS-SYN-005 |
| TC-VIB-011 | Engine with vibrato | SRS-EXP-002, SRS-SYN-005 |
| TC-VIB-012 | The pitch moves | SRS-EXP-002 |
| TC-VIB-013 | Vibrato peak at Nyquist | SRS-EXP-002, SRS-API-005 |
| TC-VIB-014 | Renderer applies vibrato | SRS-EXP-002, SRS-CORE-001, SRS-SYN-005 |
| TC-VIB-015 | Shipped voices | SRS-EXP-002 |
| TC-RENDER-001 | Python API | SRS-API-001 |
| TC-CONFIG-003 | Configuration precedence | SRS-MAINT-002 |
| TC-CONFIG-003 | Runtime overrides | SRS-MAINT-002 |

# 36. Audio Verification Traceability

Audio verification is required because conventional software assertions alone cannot establish whether synthesized output actually sounds like a Solfège vocal performance.

| Test ID | Verification |
|---|---|
| TC-AUDIO-003 | Verify valid numerical audio samples |
| TC-AUDIO-003 | Verify absence of NaN |
| TC-AUDIO-003 | Verify absence of infinity |
| TC-WAV-002 | Verify sample rate |
| TC-WAV-004 | Verify duration |
| TC-AUDIO-004 | Verify peak/RMS |
| TC-VOC-003 | Verify fundamental pitch |
| TC-VOC-002, TC-FORM-002 | Verify recognizable Solfège phonetics |
| TC-VOC-002, TC-FORM-002 | Verify distinguishable syllables |
| TC-VOC-003 | Verify pitch accuracy |
| TC-VOC-005 | Verify duration accuracy |
| TC-FORM-002 | Verify vowel/formant distinction |
| TC-VIB-001 | Verify vibrato characteristics |
| TC-FX-001, TC-FX-002 | Verify reverb processing |
| TC-WAV-004 | Verify rendered duration |
| TC-MIX-002 | Verify simultaneous voices |
| TC-MIX-001, TC-MIX-003 | Verify timing after mixing |
| TC-MIX-005 | Verify choir humanization |

# 37. End-to-End Traceability

## TC-E2E-001 — Single Note

**Input:**

C4

**Expected mapping:**

```
C4 → Do
```

**Expected result:**

- Valid note accepted.
- Frequency resolved to approximately 261.63 Hz.
- Solfège resolved to `Do`.
- Phonetic sequence resolved to `d + o`.
- Voice selected.
- Vocal signal synthesized.
- Audio buffer produced.
- WAV generated successfully.

**Requirements:**

SRS-FR-001

SRS-FR-002

SRS-NOTE-002, SRS-NOTE-003

SRS-SOL-001

SRS-SOL-001

SRS-PHON-001

SRS-SYN-001, SRS-SYN-003

SRS-SYN-001

SRS-AUDIO-002

# 38. End-to-End Scale Test

## TC-E2E-002 — C Major Solfège Scale

**Input:**

C4 D4 E4 F4 G4 A4 B4 C5

**Expected Solfège:**

Do Re Mi Fa Sol La Ti Do

**Requirements covered:**

SRS-FR-001

SRS-NOTE-002, SRS-NOTE-003

SRS-SOL-001

SRS-SOL-001

SRS-SOL-001

SRS-SOL-001

SRS-SOL-001

SRS-SOL-001

SRS-SOL-001

SRS-SOL-001

SRS-SOL-002

SRS-SYN-001, SRS-SYN-003

SRS-SYN-003

SRS-SYN-001

# 39. End-to-End Composition Test

## TC-E2E-003 — JSON Composition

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

Expected processing:

JSON

```
 ↓
```

Composition Parser

```
 ↓
```

Composition

```
 ↓
```

Track

```
 ↓
```

Musical Events

```
 ↓
```

Note Parser

```
 ↓
```

Frequency Resolver

```
 ↓
```

Solfège Mapper

```
 ↓
```

Phonetic Resolver

```
 ↓
```

Voice Registry

```
 ↓
```

Vocal Synthesis Engine

```
 ↓
```

Scheduler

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

Requirements covered:

SRS-COMP-002, SRS-COMP-003, SRS-ERR-002, SRS-MIDI-003, SRS-COMP-004, SRS-COMP-001, SRS-ERR-004, SRS-COMP-006

SRS-AUDIO-001, SRS-AUDIO-003, SRS-AUDIO-004, SRS-AUDIO-005, SRS-AUDIO-002, SRS-PERF-001

SRS-CLI-001, SRS-CLI-002, SRS-CLI-003, SRS-COMP-006, SRS-CLI-004, SRS-ERR-001

# 40. SATB Polyphony Test

## TC-E2E-004 — Four-Part Vocal Rendering

The system shall render four simultaneous tracks:

Soprano

Alto

Tenor

Bass

Each track shall contain independent musical events and voice profiles.

Verification shall establish:

- Correct track isolation.
- Correct voice-profile selection.
- Correct note pitch.
- Correct timing.
- Correct event duration.
- Correct simultaneous rendering.
- Correct mixing.
- No unexpected clipping.
- Valid final WAV.

Requirements:

SRS-VOICE-001, SRS-VOICE-002, SRS-VOICE-004, SRS-VOICE-005, SRS-VOICE-003, SRS-SYN-002, SRS-SYN-003, SRS-EXP-001, SRS-EXP-002, SRS-EXP-005, SRS-EXP-003

SRS-COMP-002, SRS-COMP-003, SRS-ERR-002, SRS-MIDI-003, SRS-COMP-004

SRS-CHOIR-001, SRS-COMP-003, SRS-CHOIR-002, SRS-CHOIR-003

SRS-AUDIO-002, SRS-AUDIO-003, SRS-PERF-001, SRS-AUDIO-004

# 41. Negative Test Traceability

| Test ID | Invalid Condition | Expected Behavior |
|---|---|---|
| TC-NOTE-002, TC-ERR-002 | Invalid note name | InvalidNoteError |
| TC-NOTE-002 | Missing octave where required | Validation failure |
| TC-NOTE-005 | MIDI value < 0 | Validation failure |
| TC-NOTE-005 | MIDI value > 127 | Validation failure |
| TC-COMP-004 | Negative duration | Validation failure |
| TC-COMP-003 | Negative start time | Validation failure |
| TC-COMP-005 | Velocity > 1.0 | Validation failure |
| TC-COMP-005 | Velocity < 0.0 | Validation failure |
| TC-SOL-004, TC-ERR-004 | Unknown Solfège mapping | SolfegeMappingError |
| TC-VOICE-003 | Unknown voice | Validation/voice error |
| TC-VOICE-008 | Invalid voice profile file | ConfigurationError |
| TC-VOICE-006, TC-ERR-003 | Note outside voice range | VoiceRangeError |
| TC-ADSR-005 | Invalid ADSR sustain | ConfigurationError |
| TC-VIB-005 | Invalid vibrato parameters (rate, depth, delay, enabled) | ConfigurationError |
| TC-BREATH-003 | Invalid breathiness | ConfigurationError |
| TC-COMP-002 | Malformed composition JSON | Parser/validation error |
| TC-COMP-003 | Missing composition track | Validation error |
| TC-WAV-005 | Invalid WAV destination | AudioError |
| TC-AUDIO-003 | NaN generated during DSP | Audio validation failure |
| TC-AUDIO-003 | Infinite sample generated | Audio validation failure |
| GAP (no QA case) | Unsupported MIDI event | MidiError |

# 42. Requirements-to-Acceptance-Criteria Matrix

| AC ID | Acceptance Criterion | Requirements |
|---|---|---|
| AC-001 | C4 successfully maps to Do | SRS-SOL-001 |
| AC-002 | C major scale maps to Do-Re-Mi-Fa-Sol-La-Ti-Do | SRS-SOL-001, SRS-SOL-002 |
| AC-003 | Octave changes preserve Fixed-Do syllable | SRS-SOL-002 |
| AC-004 | Notes resolve to correct frequencies | SRS-NOTE-002, SRS-NOTE-003 |
| AC-005 | Phonetic decomposition is correct | SRS-PHON-001, SRS-PHON-002, SRS-PHON-003, SRS-PHON-004 |
| AC-006 | A basic vocal signal can be generated | SRS-SYN-001, SRS-SYN-003 |
| AC-007 | Vocal pitch corresponds to requested note | SRS-SYN-001 |
| AC-008 | Vocal duration corresponds to requested duration | SRS-SYN-004 |
| AC-009 | Voice profiles can be selected | SRS-VOICE-001, SRS-VOICE-002, SRS-VOICE-004, SRS-VOICE-005, SRS-VOICE-003, SRS-SYN-002, SRS-SYN-003, SRS-EXP-001, SRS-EXP-002, SRS-EXP-005, SRS-EXP-003 |
| AC-010 | ADSR affects vocal envelope | SRS-EXP-001 |
| AC-011 | Formant processing affects vowel character | SRS-SYN-003, SRS-VOICE-003 |
| AC-012 | Vibrato can be enabled/disabled | SRS-EXP-002 |
| AC-013 | Breathiness can be enabled/configured | SRS-EXP-005 |
| AC-014 | Reverb can be applied | SRS-EXP-003 |
| AC-015 | Composition JSON can be rendered | SRS-COMP-001, SRS-COMP-004, SRS-COMP-003, SRS-COMP-002, SRS-ERR-004, SRS-COMP-006 |
| AC-016 | WAV output is valid | SRS-AUDIO-002, SRS-AUDIO-003, SRS-PERF-001, SRS-AUDIO-004 |
| AC-017 | Multiple tracks can be mixed | SRS-CHOIR-001, SRS-COMP-003, SRS-CHOIR-002, SRS-CHOIR-003 |
| AC-018 | CLI commands execute successfully | SRS-CLI-001, SRS-CLI-002, SRS-CLI-003, SRS-COMP-006, SRS-CLI-004, SRS-ERR-001 |
| AC-019 | Python API functions operate successfully | SRS-API-001, SRS-API-003, SRS-API-004, SRS-AUDIO-002, SRS-API-002, SRS-FR-002 |
| AC-020 | Invalid inputs produce controlled errors | SRS-ERR-001, SRS-MAINT-002, SRS-API-005, SRS-ERR-003, SRS-ERR-005 |

# 43. Requirements Coverage Matrix

| Requirement Category | Total | Designed | Implemented | Verified |
|---|---|---|---|---|
| Musical Input | 11 | 11 | 11 | 11 |
| Solfège Mapping | 11 | 11 | 11 | 11 |
| Phonetics | 9 | 9 | 9 | 9 |
| Vocal Synthesis | 9 | 9 | 9 | 9 |
| Voice Profiles | 14 | 14 | 14 | 14 |
| ADSR | 6 | 6 | 6 | 6 |
| Formants | 5 | 5 | 5 | 5 |
| Vibrato | 6 | 6 | 6 | 6 |
| Breathiness | 5 | 5 | 5 | 5 |
| Effects | 8 | 8 | 8 | 8 |
| Composition | 9 | 9 | 9 | 9 |
| JSON Input | 8 | 8 | 8 | 8 |
| Audio Buffer | 8 | 8 | 8 | 8 |
| WAV Output | 8 | 8 | 8 | 8 |
| MIDI | 6 | 6 | 6 | Planned |
| Polyphony | 6 | 6 | 6 | 6 |
| Choir Humanization | 5 | 5 | Planned | Planned |
| CLI | 7 | 7 | 7 | 7 |
| Python API | 8 | 8 | 8 | 8 |
| Configuration | 6 | 6 | 6 | 6 |
| Error Handling | 8 | 8 | 8 | 8 |
| Non-Functional | 15+ | 15+ | Planned/Partial | Planned/Partial |

**Note:** The coverage values represent the intended baseline traceability structure established by the project documentation, not delivery status. Delivery status is the requirement status table (section 43, Canonical SRS-to-Test Traceability), which lists only cases that exist and states what is still pending.

# 44. Traceability by Development Phase

## Phase 1 — Foundation

Requirements:

SRS-FR-001, SRS-FR-002, SRS-FR-003, SRS-NOTE-001, SRS-NOTE-002, SRS-NOTE-003, SRS-COMP-002, SRS-MIDI-003

SRS-COMP-002, SRS-COMP-003, SRS-ERR-002, SRS-MIDI-003, SRS-COMP-004, SRS-COMP-001, SRS-ERR-004, SRS-COMP-006

SRS-AUDIO-001, SRS-AUDIO-003, SRS-AUDIO-004, SRS-AUDIO-005

SRS-MAINT-002, SRS-VOICE-002, SRS-VOICE-003, SRS-SOL-003, SRS-ERR-001, SRS-API-005, SRS-ERR-003, SRS-ERR-005

Primary deliverables:

- Project skeleton
- Domain models
- Note parser
- Validation
- Configuration
- AudioBuffer

## Phase 2 — Musical Intelligence

Requirements:

SRS-NOTE-002, SRS-NOTE-003

SRS-SOL-001, SRS-SOL-002, SRS-SOL-003, SRS-SOL-004

SRS-PHON-001, SRS-PHON-002, SRS-PHON-003, SRS-PHON-004

Primary deliverables:

- Frequency resolver
- Fixed-Do mapper
- Phonetic resolver
- Musical normalization

## Phase 3 — Vocal Synthesis

Requirements:

SRS-SYN-001, SRS-SYN-003, SRS-SYN-002, SRS-SYN-004, SRS-PHON-003

SRS-VOICE-001, SRS-VOICE-002, SRS-VOICE-004, SRS-VOICE-005, SRS-VOICE-003, SRS-SYN-002, SRS-SYN-003, SRS-EXP-001, SRS-EXP-002, SRS-EXP-005, SRS-EXP-003

SRS-EXP-001

Primary deliverables:

- Oscillator
- Harmonic generator
- Vocal synthesis engine
- ADSR
- Voice profiles

## Phase 4 — Vocal Character

Requirements:

SRS-SYN-003, SRS-VOICE-003, SRS-EXP-002, SRS-EXP-005, SRS-EXP-003, SRS-NFR-002

Primary deliverables:

- Formant processor
- Vibrato
- Breathiness
- Reverb
- Effects framework

## Phase 5 — Composition Rendering

Requirements:

SRS-COMP-002, SRS-COMP-003, SRS-ERR-002, SRS-MIDI-003, SRS-COMP-004, SRS-COMP-001, SRS-ERR-004, SRS-COMP-006, SRS-AUDIO-001, SRS-AUDIO-003, SRS-AUDIO-004, SRS-AUDIO-005, SRS-AUDIO-002, SRS-PERF-001

Primary deliverables:

- Composition parser
- Scheduler
- Renderer
- Mixer
- WAV exporter

## Phase 6 — Interfaces

Requirements:

SRS-CLI-001, SRS-CLI-002, SRS-CLI-003, SRS-COMP-006, SRS-CLI-004, SRS-ERR-001, SRS-API-001, SRS-API-003, SRS-API-004, SRS-AUDIO-002, SRS-API-002, SRS-FR-002

Primary deliverables:

- CLI
- Python API
- Validation commands
- Voice management

## Phase 7 — Advanced Input and Polyphony

Requirements:

SRS-MIDI-004, SRS-MIDI-001, SRS-MIDI-002, SRS-MIDI-003, SRS-NOTE-001, SRS-MIDI-005, SRS-CHOIR-001, SRS-COMP-003, SRS-CHOIR-002, SRS-CHOIR-003, SRS-CHOIR-005, SRS-CHOIR-004

Primary deliverables:

- MIDI
- Polyphony
- SATB
- Choir humanization

## Phase 8 — Future Real-Time Architecture

Future requirements:

MIDI

```
→ Event Queue
→ Voice Manager
→ Audio Renderer
→ Audio Buffer
→ Audio Device
```

These requirements are intentionally separated from the initial offline rendering baseline.

## Phase 9 — Future SBC and Embedded Deployment

Future requirements (SRS FR-FUTURE-009 and FR-FUTURE-010; PRD source: section 37.6, which has no PRD FR number): deployment resource profiles, optional float32 processing, headless operation on Linux single-board computers, and a feasibility study for a microcontroller port. Reserved test IDs TC-EMB-001 to TC-EMB-006. These are explicit future items and are not counted as implemented or approved requirements.

# 45. Change Impact Traceability

Requirement changes shall be evaluated using the following dependency chain:

Requirement

```
    ↓
```

SRS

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

Technical Specification

```
    ↓
```

Implementation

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

Acceptance Tests

For example, changing the Solfège mapping system could affect:

PRD-FR-020+

```
       ↓
```

SRS-SOL-001, SRS-SOL-002, SRS-SOL-003, SRS-SOL-004

```
       ↓
```

SolfegeMapper

```
       ↓
```

FixedDoMapper

```
       ↓
```

PhoneticResolver

```
       ↓
```

VocalSynthesisEngine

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

Regression Suite

# 46. Requirements Change-Control Matrix

| Change Type | Potentially Affected Components |
|---|---|
| New note notation | Note Parser, Domain Model, Tests |
| New tuning system | Frequency Resolver, Voice Range, Tests |
| New Solfège system | Solfège Mapper, Phonetics, Tests |
| New syllable | Phonetic Resolver, Vocal Engine |
| New voice | Voice Registry, Voice Profile, Tests |
| New vowel | Phonetic/Formant systems |
| New synthesis algorithm | Synthesis Layer, Audio Tests |
| New effect | Effects Layer, Audio Tests |
| New audio format | Audio Infrastructure |
| New timing format | Timing Normalizer |
| MIDI support changes | MIDI Adapter, Scheduler |
| Real-time support | MIDI, Voice Manager, Audio Device |
| API change | External Interface, E2E Tests |
| CLI change | CLI, E2E Tests |
| Configuration change | Configuration Layer, Regression Tests |

# 47. Regression Requirements

Every release shall execute regression testing against the core requirements.

Minimum regression set:

TC-NOTE-001

TC-FREQ-001, TC-FREQ-002, TC-FREQ-003, TC-FREQ-004, TC-FREQ-005, TC-FREQ-006, TC-FREQ-007, TC-FREQ-008

TC-SOL-001, TC-SOL-003

TC-PHON-002, TC-PHON-001

TC-OSC-001, TC-OSC-002, TC-OSC-003, TC-OSC-004, TC-OSC-005

TC-VOICE-001, TC-VOICE-002, TC-VOICE-005, TC-VOICE-006, TC-VOICE-007, TC-VOICE-004, TC-VOC-004, TC-FORM-001

TC-ADSR-001, TC-ADSR-002, TC-ADSR-003, TC-ADSR-004, TC-ADSR-005, TC-ADSR-006

TC-FORM-001, TC-FORM-002, TC-FORM-003

TC-VIB-005, TC-VIB-002, TC-VIB-003, TC-VIB-004, TC-VIB-001

TC-BREATH-001, TC-BREATH-002, TC-BREATH-003, TC-BREATH-004

TC-FX-001, TC-FX-002, TC-FX-003, TC-FX-004

TC-AUDIO-001, TC-AUDIO-002, TC-AUDIO-004, TC-AUDIO-003, TC-AUDIO-005

TC-E2E-001

TC-E2E-002

TC-E2E-003

TC-E2E-004

The regression suite shall verify that changes to DSP, voice models, mapping, or composition scheduling do not break previously validated behavior.

# 48. Continuous Integration Traceability

The CI pipeline shall trace development quality gates to requirements.

Source Checkout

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

Package Build

| CI Stage | Primary Purpose |
|---|---|
| Formatting | Code consistency |
| Linting | Static quality |
| Type Checking | Interface correctness |
| Unit Tests | Component requirements |
| Integration Tests | Subsystem requirements |
| Audio Tests | Vocal/audio requirements |
| Regression Tests | Existing requirements |
| E2E Tests | Product-level requirements |
| Build | Release readiness |

# 49. Quality Gates

A release candidate shall not be considered ready unless:

- All approved mandatory requirements have an identified verification method.
- All mandatory unit tests pass.
- All mandatory integration tests pass.
- Core audio verification passes.
- No generated audio contains NaN or infinite samples.
- Core pitch verification passes.
- Core Solfège mapping verification passes.
- WAV output validation passes.
- CLI smoke tests pass.
- Python API smoke tests pass.
- No critical regression failures remain unresolved.
- Documentation remains synchronized with implementation.

# 50. Minimum Release Acceptance Matrix

| Acceptance Area | Required |
|---|---|
| Note parsing | Yes |
| MIDI note representation | Yes |
| Frequency calculation | Yes |
| Fixed-Do Solfège | Yes |
| Phonetic decomposition | Yes |
| Basic vocal synthesis | Yes |
| ADSR | Yes |
| Voice profiles | Yes |
| Formant processing | Yes |
| Vibrato | Yes |
| Breathiness | Yes |
| Reverb | Yes |
| Composition rendering | Yes |
| Polyphonic track mixing | Yes |
| WAV export | Yes |
| CLI | Yes |
| Python API | Yes |
| Automated tests | Yes |
| MIDI input | Future/Planned |
| Real-time synthesis | Future/Planned |
| Neural synthesis | Future |
| GUI | Future |
| Web API | Future |

# 51. Future Requirements Traceability

The architecture deliberately provides extension points for future capabilities.

| Future Capability | Extension Point | Existing Requirement Relationship |
|---|---|---|
| Chromatic Solfège | SolfegeMapper | SRS-SOL-003, SRS-SOL-004 |
| Movable Do | SolfegeMapper | SRS-SOL-003, SRS-SOL-004 |
| Sample-Based Synthesis | VocalSynthesisEngine | SRS-SYN-001, SRS-SYN-003 |
| Neural Vocal Synthesis | VocalSynthesisEngine | SRS-SYN-001, SRS-SYN-003 |
| Real-Time MIDI | MIDI/Event Architecture | SRS-MIDI-004, SRS-MIDI-001, SRS-MIDI-002, SRS-MIDI-003, SRS-NOTE-001, SRS-MIDI-005 |
| Real-Time Audio | Audio Device Layer | SRS-AUDIO-001, SRS-AUDIO-003, SRS-AUDIO-004, SRS-AUDIO-005, SRS-AUDIO-002, SRS-PERF-001 |
| GUI | External Interface Layer | SRS-CLI-001+ |
| Web Interface | API Layer | SRS-API-001+ |
| REST API | Application/API Layer | SRS-API-001+ |
| WebSocket API | Event/API Layer | SRS-MIDI-004+ |
| Advanced Choir Simulation | Humanization Layer | SRS-CHOIR-005, SRS-CHOIR-004 |
| Advanced Effects | Effects abstraction | SRS-EXP-003, SRS-NFR-002 |
| SBC Deployment (Raspberry Pi Zero 2 W, Radxa Zero 3W, MangoPi MQ-Pro) | Configuration layer, audio/MIDI adapters | SRS FR-FUTURE-009 (PRD 37.6), SRS-EMB-001 to SRS-EMB-006 (candidate, not approved) |
| Microcontroller Port (Arduino Nano ESP32) | Separate firmware; Canonical Definitions and reference vectors | SRS FR-FUTURE-010 (PRD 37.6), SRS-EMB-007, SRS-EMB-008 (candidate, not approved) |
| Additional Languages/Phonetics | Phonetic abstraction | SRS-PHON-001, SRS-PHON-002, SRS-PHON-003, SRS-PHON-004 |

# 52. Traceability Completeness Rules

The following rules shall be applied throughout development.

## Rule 1 — No Orphan Requirements

Every approved requirement must have:

Requirement

```
→ Design
→ Implementation
→ Test
```

unless explicitly marked as future/deferred.

## Rule 2 — No Orphan Tests

Every requirement-specific test must trace to at least one requirement.

## Rule 3 — No Unverified Approved Requirements

Every approved mandatory requirement must have a verification method.

## Rule 4 — Future Requirements Must Be Explicit

Future capabilities shall not be represented as implemented requirements.

## Rule 5 — Requirement Changes Require Impact Analysis

Any requirement modification shall identify affected:

- SRS sections
- SAD components
- TDD sections
- TSD specifications
- Source modules
- Test cases
- Acceptance criteria

# 53. RTM Maintenance Process

The RTM shall be maintained throughout the software development lifecycle.

## Step 1 — Requirement Creation

Assign a unique requirement identifier.

Example:

SRS-SYN-004

## Step 2 — Requirement Approval

Record:

- Requirement description
- Source
- Priority
- Dependencies
- Acceptance criteria

## Step 3 — Design Traceability

Identify the architecture and technical design components implementing the requirement.

## Step 4 — Implementation Traceability

Identify:

- Package
- Module
- Class
- Interface
- Configuration
- Service

## Step 5 — Test Traceability

Identify all tests verifying the requirement.

## Step 6 — Verification

Record:

- Test result
- Date
- Build/version
- Environment
- Defects
- Pass/fail status

## Step 7 — Release Review

Generate requirement coverage metrics before release.

# 54. Recommended Requirement Metadata

Each requirement should ultimately contain the following metadata:

| Field | Description |
|---|---|
| Requirement ID | Unique identifier |
| Requirement Type | Functional/non-functional |
| Description | Requirement statement |
| Source | PRD/SRS/business requirement |
| Priority | Critical/High/Medium/Low |
| Status | Proposed/Approved/Implemented/Verified/etc. |
| Dependencies | Related requirements |
| Architecture Component | SAD mapping |
| Design Component | TDD mapping |
| Technical Specification | TSD mapping |
| Implementation | Source module/class |
| Unit Test | Test identifier |
| Integration Test | Test identifier |
| E2E Test | Test identifier |
| Acceptance Criterion | Acceptance reference |
| Verification Method | Test/inspection/etc. |
| Result | Pass/Fail |
| Release | Target release |
| Defect | Associated defect ID |

# 55. Requirements Priority Model

| Priority | Meaning |
|---|---|
| P0 — Critical | Required for system operation |
| P1 — High | Required for initial product release |
| P2 — Medium | Important enhancement |
| P3 — Low | Future enhancement |

Recommended baseline:

### P0

- Note input
- Note validation
- Frequency calculation
- Fixed-Do mapping
- Phonetic resolution
- Vocal synthesis
- Audio buffer
- WAV output

### P1

- Voice profiles
- ADSR
- Formants
- Vibrato
- Breathiness
- Reverb
- Composition rendering
- Polyphony
- CLI
- Python API

### P2

- MIDI
- Choir humanization
- Advanced effects

### P3

- Neural synthesis
- GUI
- Web services
- Real-time synthesis
- Advanced language/phonetic systems

# 56. Defect Traceability

Defects shall maintain traceability to the affected requirement.

Example:

DEFECT-001

```
    ↓
```

SRS-SOL-001

```
    ↓
```

G Solfège mapping

```
    ↓
```

FixedDoMapper

```
    ↓
```

TC-SOL-001, TC-SOL-003

```
    ↓
```

TC-E2E-002

This allows a defect to be evaluated for:

- Requirement impact
- Design impact
- Implementation impact
- Regression impact
- Release impact

# 57. Example Defect Impact Analysis

### Defect

`G4` incorrectly maps to `La`.

### Expected

```
G4 → Sol
```

### Traceability

PRD-FR-025

```
    ↓
```

SRS-SOL-001

```
    ↓
```

FixedDoMapper

```
    ↓
```

Solfege Mapping Configuration

```
    ↓
```

TC-SOL-001, TC-SOL-003

```
    ↓
```

TC-E2E-002

### Regression Scope

At minimum:

TC-SOL-005

TC-SOL-001, TC-SOL-003

TC-SOL-002

TC-E2E-001

TC-E2E-002

TC-VOC-002, TC-FORM-002

# 58. Requirement-to-Module Matrix

| Module | Primary Requirements |
|---|---|
| domain/note.py | SRS-FR-001, SRS-FR-002, SRS-FR-003, SRS-NOTE-001, SRS-NOTE-002, SRS-NOTE-003 |
| domain/event.py | SRS-COMP-002, SRS-MIDI-003 |
| domain/composition.py | SRS-COMP-002, SRS-COMP-003, SRS-ERR-002, SRS-MIDI-003, SRS-COMP-004 |
| domain/validation.py | SRS-FR-002, 176–177, 260–267 |
| solfege/mapper.py | SRS-SOL-001, SRS-SOL-002, SRS-SOL-003, SRS-SOL-004 |
| solfege/fixed_do.py | SRS-SOL-001, SRS-SOL-002 |
| phonetics/resolver.py | SRS-PHON-001, SRS-PHON-002, SRS-PHON-003, SRS-PHON-004 |
| voices/profile.py | SRS-VOICE-001, SRS-VOICE-002, SRS-VOICE-004, SRS-VOICE-005, SRS-VOICE-003, SRS-SYN-002, SRS-SYN-003, SRS-EXP-001, SRS-EXP-002, SRS-EXP-005, SRS-EXP-003 |
| voices/registry.py | SRS-VOICE-001, SRS-VOICE-002, SRS-VOICE-004, SRS-VOICE-005 |
| synthesis/oscillator.py | SRS-SYN-001, SRS-SYN-002 |
| synthesis/harmonics.py | SRS-SYN-001, SRS-SYN-002 |
| synthesis/base.py, synthesis/additive.py | SRS-SYN-001, SRS-SYN-002, SRS-MIDI-003 (interim: harmonic source only; SRS-SYN-003, SRS-SYN-004, SRS-PHON-003 pending Phase 4) |
| dsp/envelope.py | SRS-EXP-001 |
| dsp/formants.py | SRS-SYN-003, SRS-VOICE-003 |
| dsp/vibrato.py | SRS-EXP-002 |
| dsp/breathiness.py | SRS-EXP-005 |
| dsp/effects.py | SRS-EXP-003, SRS-NFR-002 |
| dsp/reverb.py | SRS-EXP-003 |
| audio/buffer.py | SRS-AUDIO-001, SRS-AUDIO-003, SRS-AUDIO-004, SRS-AUDIO-005 |
| audio/mixer.py | SRS-CHOIR-001, SRS-COMP-003, SRS-CHOIR-002, SRS-CHOIR-003, SRS-CHOIR-004, SRS-AUDIO-004, SRS-AUDIO-005, SRS-AUDIO-006 |
| audio/wav.py | SRS-AUDIO-002, SRS-AUDIO-003, SRS-PERF-001, SRS-AUDIO-004 |
| composition/models.py, composition/renderer.py | SRS-COMP-002, SRS-COMP-003, SRS-CORE-001, SRS-API-004, SRS-CHOIR-001, SRS-SYN-005 |
| composition/parser.py | SRS-COMP-001, SRS-COMP-004, SRS-COMP-003, SRS-COMP-002, SRS-ERR-004, SRS-COMP-006 |
| composition/scheduler.py | SRS-COMP-002, SRS-ERR-002, SRS-MIDI-003, SRS-COMP-004 |
| application/renderer.py | SRS-SYN-001, SRS-SYN-003, SRS-SYN-002, SRS-SYN-004, SRS-PHON-003, 160–197 |
| midi/adapter.py | SRS-MIDI-004, SRS-MIDI-001, SRS-MIDI-002, SRS-MIDI-003, SRS-NOTE-001, SRS-MIDI-005 |
| cli/ | SRS-CLI-001, SRS-CLI-002, SRS-CLI-003, SRS-COMP-006, SRS-CLI-004, SRS-ERR-001 |
| api/ | SRS-API-001, SRS-API-003, SRS-API-004, SRS-AUDIO-002, SRS-API-002, SRS-FR-002 |
| infrastructure/config.py | SRS-MAINT-002, SRS-VOICE-002, SRS-VOICE-003, SRS-SOL-003 |
| infrastructure/errors.py | SRS-ERR-001, SRS-MAINT-002, SRS-API-005, SRS-ERR-003, SRS-ERR-005 |

# 59. Complete Traceability Example

The following demonstrates the intended level of end-to-end traceability.

## Requirement

PRD-FR-021

C shall map to Do.

## Software Requirement

SRS-SOL-001

The Solfège mapping subsystem shall map pitch class C

to the Fixed-Do syllable Do.

## Architecture

ARC-004

Solfège Mapping Layer

## Technical Design

TDD-004

SolfegeMapper interface

TDD-005

FixedDoMapper implementation

## Technical Specification

TSD-005

Fixed-Do mapping configuration

## Implementation

solfege/mapper.py

solfege/fixed_do.py

config/mappings/fixed_do.json

## Unit Test

TC-SOL-001, TC-SOL-003

Input: C4

Expected: Do

## Integration Test

TC-SOL-005

```
MusicalNote → SolfegeResult
```

## End-to-End Test

TC-E2E-001

```
C4 → Do → d+o → synthesized audio → WAV
```

## Acceptance Criterion

AC-001

C4 successfully maps to Do.

This establishes complete:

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

CODE

```
 ↓
```

UNIT TEST

```
 ↓
```

INTEGRATION TEST

```
 ↓
```

E2E TEST

```
 ↓
```

ACCEPTANCE

# 60. Overall Traceability Model

The complete SVS traceability structure is:

```
                   PRODUCT VISION
                          │
                          ▼
                         PRD
                          │
                          ▼
                         SRS
                          │
              ┌───────────┴───────────┐
              ▼                       ▼
             SAD                     TDD
              │                       │
              └───────────┬───────────┘
                          ▼
                         TSD
                          │
                          ▼
                   IMPLEMENTATION
                          │
             ┌────────────┼────────────┐
             ▼            ▼            ▼
          UNIT TEST   INTEGRATION   AUDIO TEST
             │            │            │
             └────────────┼────────────┘
                          ▼
                    REGRESSION TEST
                          │
                          ▼
                      E2E TEST
                          │
                          ▼
                  ACCEPTANCE TEST
                          │
                          ▼
                       RELEASE
```

# 61. Final RTM Acceptance Criteria

The Requirements Traceability Matrix shall be considered complete for a release when:

- Every approved PRD requirement has an SRS mapping.
- Every mandatory SRS requirement has an architectural mapping.
- Every implemented requirement has a technical design mapping.
- Every implemented requirement has a technical specification where appropriate.
- Every mandatory requirement has at least one verification method.
- Every mandatory functional requirement has at least one test.
- Core audio requirements have dedicated audio verification.
- End-to-end workflows trace back to product requirements.
- Negative requirements are covered by negative tests.
- Future requirements are explicitly identified as planned/deferred.
- No mandatory requirement remains orphaned.
- No mandatory test remains orphaned.
- Requirement changes have documented impact analysis.
- Regression coverage exists for previously verified core behavior.
- Release acceptance criteria are satisfied.

# 62. Baseline Release Traceability Summary

The initial SVS release is centered around the following complete workflow:

Musical Note

```
     │
     ▼
```

Note Validation

```
     │
     ▼
```

Pitch Resolution

```
     │
     ▼
```

Fixed-Do Solfège

```
     │
     ▼
```

Phonetic Resolution

```
     │
     ▼
```

Voice Profile

```
     │
     ▼
```

Vocal Source

```
     │
     ▼
```

Harmonics

```
     │
     ▼
```

Formants

```
     │
     ▼
```

ADSR

```
     │
     ▼
```

Vibrato / Breathiness

```
     │
     ▼
```

Effects

```
     │
     ▼
```

Mixer

```
     │
     ▼
```

AudioBuffer

```
     │
     ▼
```

WAV

The fundamental acceptance path is therefore:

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

Voice Profile

```
 ↓
```

Vocal Synthesis

```
 ↓
```

DSP

```
 ↓
```

Audio Buffer

```
 ↓
```

WAV

The system's defining musical behavior is:

```
C  → Do
D  → Re
E  → Mi
F  → Fa
G  → Sol
A  → La
B  → Ti
```

with octave changes affecting **pitch/frequency** while preserving the Fixed-Do Solfège identity.

# 63. Document Conclusion

This Requirements Traceability Matrix establishes the verification framework for the Solfège Voice Synthesizer (SVS).

The RTM connects the project's product objectives to its software requirements, layered architecture, technical design, technical specifications, implementation modules, automated tests, audio verification, acceptance criteria, and future extension points.

The resulting traceability structure is intended to ensure that the SVS implementation remains:

- **Requirement-driven**
- **Testable**
- **Auditable**
- **Modular**
- **Maintainable**
- **Extensible**
- **Regression-safe**
- **Audio-quality aware**

The RTM should be maintained as a living engineering artifact and updated whenever requirements, architecture, technical design, implementation, tests, or release scope change.

**End of Requirements Traceability Matrix**

This RTM is structured to serve as the bridge between the previously created **PRD → SRS → SAD → TDD → TSD**documents and the eventual implementation/test repository. It can also be expanded into a **QA Test Plan and detailed Test Case Suite** with one test specification for every RTM test ID.

End of Document

43. Canonical SRS-to-Test Traceability

Generated from the SRS (requirement IDs and titles) and the QA Test Plan ('Requirement(s) Covered' on each test case). SRS category IDs are canonical. 'GAP' marks an SRS requirement with no QA test case yet.

| SRS ID | Requirement | QA Test Cases | Coverage |
|---|---|---|---|
| SRS-FR-001 | Accept Note Events | TC-NOTE-001 | Covered |
| SRS-FR-002 | Validate Note Events | TC-NOTE-001, TC-NOTE-002 | Covered |
| SRS-FR-003 | Normalize Note Representation | TC-NOTE-006 | Covered |
| SRS-API-001 | Public API | TC-API-003, TC-API-008 | Covered |
| SRS-MIDI-001 | MIDI Note On | GAP | GAP |
| SRS-MIDI-002 | MIDI Note Off | GAP | GAP |
| SRS-MIDI-003 | MIDI Velocity | GAP | GAP |
| SRS-COMP-001 | JSON Input | TC-COMP-001, TC-COMP-002, TC-COMP-003, TC-COMP-005, TC-COMP-007 | Covered |
| SRS-CLI-001 | CLI Availability | TC-CLI-005, TC-CLI-006, TC-CLI-007, TC-PKG-002, TC-PKG-003, TC-PKG-005, TC-PKG-006, TC-EDIT-004, TC-CIHOST-001 to TC-CIHOST-006 | Covered (`python -m svs` and the installed `svs` console script, tested from a wheel installed into a bare directory; the editable install also runs it, TC-EDIT-004; the CI workflow also smoke-tests the installed command on Linux, TC-CI-004, but no hosted run has confirmed it and macOS is untested; the hosted-run evidence checker is ready (TC-CIHOST) but no real run has been verified with it) |
| SRS-CORE-001 | Processing Pipeline | TC-RENDER-001, TC-RENDER-002, TC-RENDER-004, TC-COMP-007, TC-API-005, TC-CLI-002, TC-PKG-006 | Partial (parser, scheduler, renderer, API, module CLI and installed console script integrated; vibrato is rendered; listening acceptance pending) |
| SRS-CORE-002 | Stage Isolation | GAP | GAP |
| SRS-CORE-003 | Offline Rendering | TC-RENDER-001, TC-RENDER-002, TC-RENDER-007, TC-COMP-007, TC-API-005, TC-CLI-002, TC-RENDER-008 to TC-RENDER-011, TC-MEM-003 to TC-MEM-005 | Partial (parse, schedule and render work offline through the API and `python -m svs`; listening acceptance pending) |
| SRS-CORE-004 | Real-Time Processing | Deferred (Future) | Deferred |
| SRS-SOL-001 | Fixed Do Support | TC-SOL-001, TC-SOL-003 | Covered |
| SRS-SOL-002 | Octave Independence | TC-SOL-002 | Covered |
| SRS-SOL-003 | Configurable Mapping | TC-SOL-005 | Covered |
| SRS-SOL-004 | Extensible Chromatic Support | TC-SOL-004, TC-ERR-004 | Covered (TC-ERR-004 dedicated case not yet written; `SolfegeMappingError` is asserted in the mapper, renderer, API and CLI suites) |
| SRS-SOL-005 | Future Movable Do Support | GAP | GAP |
| SRS-NOTE-001 | MIDI Range | TC-NOTE-003, TC-NOTE-004, TC-NOTE-005 | Covered |
| SRS-NOTE-002 | Frequency Calculation | TC-FREQ-001, TC-FREQ-002, TC-FREQ-003, TC-FREQ-004, TC-FREQ-005, TC-FREQ-006 | Covered |
| SRS-NOTE-003 | Frequency Precision | TC-FREQ-001, TC-FREQ-002, TC-FREQ-003, TC-FREQ-004, TC-FREQ-005 | Covered |
| SRS-NOTE-004 | Note Name Resolution (canonical sharp spelling) | TC-NOTE-006 | Covered |
| SRS-NOTE-005 | Configurable Reference Pitch | TC-FREQ-007, TC-FREQ-008 | Covered |
| SRS-SYN-001 | Fundamental Frequency | TC-OSC-001, TC-OSC-002, TC-OSC-003, TC-OSC-004, TC-OSC-005, TC-VOC-003 | Covered |
| SRS-SYN-002 | Harmonic Content | TC-OSC-001, TC-OSC-002, TC-OSC-003, TC-OSC-004, TC-OSC-005 | Covered |
| SRS-SYN-003 | Voice-Like Timbre | TC-VOC-001, TC-VOC-002, TC-VOC-005, TC-FORM-001, TC-FORM-002, TC-FORM-003, TC-RENDER-001, TC-LISTEN-001, TC-LISTEN-002, TC-LISTEN-006 | Partial (formants and the envelope are applied per event by the renderer; the TC-FORM-002 listening evaluation is pending; the listening protocol is ready (TC-LISTEN) but no session has been held) |
| SRS-SYN-004 | Sustained Vowels | TC-VOC-001, TC-VOC-002, TC-VOC-005, TC-ADSR-001 to TC-ADSR-006, TC-RENDER-001, TC-LISTEN-001, TC-LISTEN-002, TC-LISTEN-006 | Partial (the renderer applies the envelope and release; sustained-vowel listening evaluation pending; the listening protocol is ready (TC-LISTEN) but no session has been held) |
| SRS-SYN-005 | Offline Determinism | TC-RENDER-005, TC-OSC-001, TC-OSC-003, TC-FORM-001, TC-VIB-010, TC-VIB-011, TC-VIB-014 | Covered (the whole rendered chain, including vibrato, is deterministic for a seed) |
| SRS-PHON-001 | Phonetic Representation | TC-PHON-001, TC-PHON-002, TC-PHON-003, TC-PHON-004 | Covered |
| SRS-PHON-002 | Consonant Attack | TC-PHON-001, TC-PHON-005, TC-PHON-006 | Covered |
| SRS-PHON-003 | Vowel Sustain | TC-PHON-001, TC-PHON-005, TC-PHON-006 | Covered |
| SRS-PHON-004 | Sol Ending | TC-PHON-002, TC-PHON-005 | Covered |
| SRS-VOICE-001 | Minimum Voice Profiles | TC-VOICE-001, TC-VOICE-007 | Covered |
| SRS-VOICE-002 | Extensible Profiles | TC-VOICE-001, TC-VOICE-002, TC-VOICE-008 | Covered |
| SRS-VOICE-003 | Independent Configuration | TC-VOICE-004, TC-VOC-004 | Covered |
| SRS-VOICE-004 | Range Validation | TC-VOICE-005, TC-VOICE-006, TC-ERR-003 | Covered (TC-ERR-003 dedicated case not yet written; `VoiceRangeError` is asserted in the validator, renderer and API suites) |
| SRS-VOICE-005 | Range Policies | TC-VOICE-006 | Covered |
| SRS-EXP-001 | ADSR | TC-ADSR-001, TC-ADSR-002, TC-ADSR-003, TC-ADSR-004, TC-ADSR-005, TC-ADSR-006 | Covered |
| SRS-EXP-002 | Vibrato | TC-VIB-001, TC-VIB-002, TC-VIB-003, TC-VIB-004, TC-VIB-005, TC-VIB-006 to TC-VIB-015, TC-LISTEN-001, TC-LISTEN-002, TC-LISTEN-003, TC-LISTEN-006 | Partial (the engine renders vibrato from the voice profile, measured by signal tests; the listening evaluation is pending; the listening protocol is ready (TC-LISTEN) but no session has been held) |
| SRS-EXP-003 | Reverb | TC-FX-001, TC-FX-002, TC-FX-003, TC-FX-004, TC-RENDER-001, TC-LISTEN-001, TC-LISTEN-002, TC-LISTEN-003, TC-LISTEN-006, TC-MEM-001 to TC-MEM-005 | Partial (applied per track by the renderer with the tail kept; listening evaluation pending; peak memory measured on Windows as regression ceilings only (TC-MEM), with no approved memory budget, Linux measured in one hosted run and one WSL2 run (one-run samples, not repeated baselines; WSL2 renders up to 20 percent higher) whose four failures raised the ceilings (no complete or repeated Linux baseline) and the maximum-size figures only extrapolated; the listening protocol is ready (TC-LISTEN) but no session has been held) |
| SRS-EXP-004 | Dynamics | GAP | GAP |
| SRS-EXP-005 | Breathiness | TC-BREATH-001, TC-BREATH-002, TC-BREATH-003, TC-BREATH-004, TC-RENDER-001, TC-LISTEN-001, TC-LISTEN-002, TC-LISTEN-003, TC-LISTEN-006 | Partial (applied per event by the renderer; listening evaluation pending; the listening protocol is ready (TC-LISTEN) but no session has been held) |
| SRS-MIDI-004 | Device Abstraction | GAP | GAP |
| SRS-MIDI-005 | Note Lifecycle | GAP | GAP |
| SRS-MIDI-006 | Multiple Notes | GAP | GAP |
| SRS-MIDI-007 | Future Controller Support | GAP | GAP |
| SRS-COMP-002 | Composition Events | TC-SCHED-001, TC-SCHED-002, TC-SCHED-003, TC-SCHED-004, TC-COMP-007 | Covered |
| SRS-COMP-003 | Multiple Voices | TC-RENDER-003, TC-COMP-001 | Covered |
| SRS-COMP-004 | Tempo | TC-COMP-006, TC-SCHED-001, TC-SCHED-002, TC-SCHED-003, TC-SCHED-004, TC-SCHED-005 | Covered |
| SRS-COMP-005 | Mapping Mode | TC-COMP-001 | Partial (optional field, fixed_do only; movable_do and chromatic rejected until approved) |
| SRS-COMP-006 | Validation | TC-COMP-001, TC-COMP-003, TC-COMP-004, TC-COMP-005, TC-COMP-006, TC-CLI-003 | Covered (parser, plus `validate` for voices and Fixed-Do; ranges are checked at render time) |
| SRS-AUDIO-001 | Audio Buffer | TC-AUDIO-001, TC-AUDIO-002, TC-AUDIO-003, TC-AUDIO-004, TC-AUDIO-005 | Covered |
| SRS-AUDIO-002 | WAV Export | TC-WAV-001, TC-WAV-004, TC-WAV-005, TC-WAV-007, TC-RENDER-007, TC-API-006, TC-CLI-001, TC-CLI-002 | Covered |
| SRS-AUDIO-003 | Sample Rate | TC-WAV-002, TC-API-008, TC-CLI-001, TC-CLI-002 | Covered |
| SRS-AUDIO-004 | Output Channels | TC-MIX-005, TC-WAV-003, TC-RENDER-007, TC-API-006, TC-CLI-002 | Covered |
| SRS-AUDIO-005 | Clipping Protection | TC-AUDIO-004, TC-MIX-004, TC-RENDER-003, TC-API-004, TC-CLI-002 | Covered |
| SRS-AUDIO-006 | Gain | TC-MIX-007 | Partial (per-track gain in the mixer only; no master gain or configuration yet) |
| SRS-CHOIR-001 | Simultaneous Voices | TC-MIX-002, TC-RENDER-003 | Partial (renderer and mixer implemented; choir listening acceptance pending) |
| SRS-CHOIR-002 | Independent Voice Parameters | GAP | GAP |
| SRS-CHOIR-003 | Mixing | TC-MIX-001, TC-MIX-003, TC-MIX-006, TC-RENDER-003 | Partial (renderer integration done; listening acceptance pending) |
| SRS-CHOIR-004 | Stereo Placement | TC-MIX-005, TC-RENDER-003, TC-LISTEN-001, TC-LISTEN-002, TC-LISTEN-003, TC-LISTEN-006 | Partial (voice pan applied in the renderer; listening evaluation pending; the listening protocol is ready (TC-LISTEN) but no session has been held) |
| SRS-CHOIR-005 | Ensemble Variation | GAP | GAP |
| SRS-API-002 | Voice Loading | TC-VOICE-002, TC-API-002, TC-API-008 | Covered |
| SRS-API-003 | Note Synthesis | TC-API-001 | Covered |
| SRS-API-004 | Sequence Rendering | TC-RENDER-001, TC-RENDER-002, TC-RENDER-004, TC-RENDER-007, TC-API-004, TC-API-005, TC-API-006, TC-RENDER-008 to TC-RENDER-011 | Covered |
| SRS-API-005 | Error Reporting | TC-RENDER-006, TC-CONFIG-004, TC-ERR-001, TC-ERR-005, TC-ERR-006, TC-API-007, TC-API-008, TC-RENDER-008 to TC-RENDER-011 | Covered (TC-CONFIG-004, TC-ERR-001, TC-ERR-005 and TC-ERR-006 dedicated case not yet written; error types are asserted in the API, CLI and component suites) |
| SRS-CLI-002 | Single Note Command | TC-CLI-001, TC-CLI-007 | Covered |
| SRS-CLI-003 | Composition Command | TC-CLI-002, TC-CLI-003, TC-CLI-006, TC-RENDER-008 to TC-RENDER-011 | Covered |
| SRS-CLI-004 | Voice Listing | TC-CLI-004, TC-CLI-007 | Covered |
| SRS-ERR-001 | Invalid Notes | TC-NOTE-002, TC-NOTE-005, TC-FREQ-006, TC-CLI-005, TC-ERR-002 | Covered (TC-ERR-002 dedicated case not yet written) |
| SRS-ERR-002 | Invalid Duration | TC-VOC-006, TC-COMP-004, TC-PHON-007 | Covered |
| SRS-ERR-003 | Unknown Voice | TC-VOICE-003 | Covered |
| SRS-ERR-004 | Invalid Composition | TC-COMP-002, TC-ERR-001 | Covered (TC-ERR-001 dedicated case not yet written; field-path errors are asserted by TC-COMP-002 to 006) |
| SRS-ERR-005 | MIDI Device Failure | GAP | GAP |
| SRS-LOG-001 | Logging | TC-LOG-002 | GAP (logging is not implemented; TC-LOG-002 not written) |
| SRS-LOG-002 | Error Logging | TC-LOG-001 | GAP (error logging is not implemented; TC-LOG-001 not written) |
| SRS-LOG-003 | Debug Mode | TC-LOG-003 | GAP (debug logging is not implemented; TC-LOG-003 not written) |
| SRS-LOG-004 | Health | GAP | GAP |
| SRS-NFR-001 | Modularity | GAP | GAP |
| SRS-NFR-002 | Extensibility | GAP | GAP |
| SRS-NFR-003 | Readability | GAP | GAP |
| SRS-NFR-004 | Type Safety | GAP | GAP |
| SRS-NFR-005 | Documentation | GAP | GAP |
| SRS-PERF-001 | Default Sample Rate | GAP | GAP |
| SRS-PERF-002 | Polyphony | TC-RENDER-003, TC-PERF-003 | Partial (four simultaneous voices render correctly; no performance measurement on reference hardware yet) |
| SRS-PERF-003 | Real-Time Latency | Deferred (Future) | Deferred |
| SRS-PERF-004 | Offline Rendering | TC-RENDER-001, TC-PERF-001, TC-PERF-002, TC-PERF-004, TC-PERF-005 | Partial (rendering is offline and not tied to playback; no performance cases written) |
| SRS-REL-001 | Controlled Failure | TC-AUDIO-003, TC-RENDER-006, TC-RENDER-007, TC-ERR-007, TC-REL-001, TC-REL-003 | Covered (TC-ERR-007, TC-REL-001 and TC-REL-003 dedicated case not yet written; recovery after a failed call is asserted in the API and CLI suites) |
| SRS-REL-002 | Audio Isolation | TC-WAV-006, TC-REL-003 | Covered (TC-REL-003 dedicated case not yet written) |
| SRS-REL-003 | Deterministic Mode | TC-RENDER-005, TC-REL-002 | Covered (TC-REL-002 repeated-render stability dedicated case not yet written; determinism is asserted by TC-RENDER-005) |
| SRS-MAINT-001 | Separation of Concerns | GAP | GAP |
| SRS-MAINT-002 | Configuration | TC-VOICE-001, TC-VOICE-002, TC-VOICE-008, TC-CONFIG-001 to TC-CONFIG-005, TC-REL-004 | Partial (voice profiles are external JSON and tested; no general configuration file, environment or runtime precedence exists, so the TC-CONFIG cases are not written) |
| SRS-MAINT-003 | Automated Testing | GAP | GAP |
| SRS-MAINT-004 | Versioning | TC-PKG-001, TC-PKG-004, TC-PKG-005, TC-CI-002, TC-CI-003, TC-CI-008, TC-CI-009, TC-CIHOST-001 to TC-CIHOST-006 | Partial (one version, `0.1.0`, in `pyproject.toml` and `svs.__version__`, tested; the CI workflow builds the sdist and wheel, but no hosted run has confirmed it and there is no tagged release process or release notes yet; the hosted-run evidence checker is ready (TC-CIHOST) but no real run has been verified with it) |
| SRS-PORT-001 | Operating Systems | TC-PORT-001, TC-PORT-002, TC-PORT-003, TC-PORT-004, TC-CIHOST-001 to TC-CIHOST-006 | Partial (CI runs Linux on Python 3.10 and 3.14, development runs on Windows; the wheel installs and runs locally on Windows, TC-PKG-006, the editable install of a checkout is tested (TC-EDIT-001 to 006), and the CI workflow smoke-tests the installed command on Linux (TC-CI-004) but no hosted run has confirmed it; macOS untested; hosted CI unconfirmed; TC-PORT cases not written; the hosted-run evidence checker is ready (TC-CIHOST) but no real run has been verified with it) |
| SRS-PORT-002 | Audio Abstraction | TC-PORT-005 | Partial (no platform audio behavior exists yet, only offline WAV output; TC-PORT-005 not written) |
| SRS-SEC-001 | Local Processing | TC-SEC-003 | Partial (no network code in `src/`; TC-SEC-003 not written) |
| SRS-SEC-002 | Input Validation | TC-COMP-002, TC-COMP-003, TC-API-007, TC-CLI-005, TC-CLI-006 | Covered (TC-SEC-001 and TC-SEC-002 dedicated case not yet written) |
| SRS-SEC-003 | File Safety | TC-SEC-004, TC-COMP-002 | Partial (strict parser tested; dedicated TC-SEC-004 case pending) |
| SRS-SEC-004 | Service Security | GAP | GAP |
| SRS-TEST-001 | Unit Tests | GAP | GAP |
| SRS-TEST-002 | Integration Tests | GAP | GAP |
| SRS-TEST-003 | End-to-End Tests | GAP | GAP |
