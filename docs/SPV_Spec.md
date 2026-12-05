# Solfège Phoneme and Vowel Specification

**Product:** Solfège Voice Synthesizer (SVS)

**Primary Implementation Language:** Python

**Document Type:** Phonetic and Vowel Technical Specification

**Revision History:** v1.0 – initial draft (date not recorded). v1.1 – 2026-12-05 – consistency revision (traceability, canonical definitions, real-time scope, missing values, editorial cleanup). Author: TBD.

Version: 1.1 | Status: Draft

## 1. Purpose and Scope

This specification defines the phonetic decomposition rules, syllable-to-phoneme mappings, consonant synthesis categories, vowel formant targets, timing allocation models, data structures, and extensibility interfaces for the **Solfège Voice Synthesizer (SVS)**.

In SVS, musical notes are not converted into conventional spoken lyrics; instead, pitch classes are resolved into Solfège syllables, which are then decomposed into discrete phonetic units (`Onset`, `Vowel`, and `Ending`) prior to vocal synthesis. The phonetic layer is strictly decoupled from both the Solfège mapping layer and the underlying vocal synthesis engine, allowing synthesis engines (e.g., additive, sample-based, or neural) to be replaced without altering phonetic definitions.

## 2. Solfège Vocabulary and Pitch Mapping

### 2.1 Primary Natural Vocabulary (Fixed Do MVP)

The MVP supports the seven primary natural Solfège syllables mapped in Fixed-Do mode, independent of musical octave:

| Pitch Class | Solfège Syllable | Octave Independence Example |
|---|---|---|
| C | Do | C3, C4, C5 → Do |
| D | Re | D3, D4, D5 → Re |
| E | Mi | E3, E4, E5 → Mi |
| F | Fa | F3, F4, F5 → Fa |
| G | Sol | G3, G4, G5 → Sol |
| A | La | A3, A4, A5 → La |
| B | Ti | B3, B4, B5 → Ti |

### 2.2 Future Chromatic Vocabulary

The phonetic architecture is designed to accommodate future chromatic Solfège extensions (both ascending and descending variants):

- **C# / Db:** `Di` / `Ra`
- **D# / Eb:** `Ri` / `Me`
- **F# / Gb:** `Fi` / `Se`
- **G# / Ab:** `Si` / `Le`
- **A# / Bb:** `Li` / `Te`

## 3. Phonetic Syllable Decomposition

### 3.1 Structural Model

Every Solfège syllable is decomposed into three sequential phonetic slots:

- **Onset (**`onset`**):** Initial consonant articulation preceding the sustained vowel.
- **Vowel (**`vowel`**):** Sustained vocalic core that carries the target fundamental frequency ($f_0$) and formant timbre.
- **Ending (**`ending`**):** Optional trailing consonant articulation at the conclusion of the syllable.

### 3.2 Canonical Syllable-to-Phoneme Mapping

The initial phonetic decomposition table for the seven natural syllables is defined as follows:

| Solfège Syllable | Onset (Consonant) | Nucleus (Vowel) | Ending (Coda) | Phonetic Sequence |
|---|---|---|---|---|
| Do | d | o | None (—) | /d/ + /o/ |
| Re | r | e | None (—) | /r/ + /e/ |
| Mi | m | i | None (—) | /m/ + /i/ |
| Fa | f | a | None (—) | /f/ + /a/ |
| Sol | s | o | l | /s/ + /o/ + /l/ |
| La | l | a | None (—) | /l/ + /a/ |
| Ti | t | i | None (—) | /t/ + /i/ |

## 4. Consonant Articulation Specification

### 4.1 Consonant Inventory and Synthesis Categories

The natural Solfège vocabulary requires seven distinct consonant phonemes (`d`, `r`, `m`, `f`, `s`, `l`, `t`), which map to five acoustic synthesis categories:

| Phoneme | Role | Syllable(s) | Synthesis Category | Acoustic Modeling Strategy |
|---|---|---|---|---|
| d | Onset | Do | Transient | Short plosive burst/transient preceding vowel onset |
| t | Onset | Ti | Transient | Short unvoiced plosive transient preceding vowel onset |
| f | Onset | Fa | Noise-Based | Band-filtered noise burst simulating labiodental frication |
| s | Onset | Sol | Noise-Based | High-frequency filtered noise simulating alveolar sibilance |
| m | Onset | Mi | Nasal | Low-pass / nasal-resonant harmonic signal pitched at $f_0$ |
| l | Onset & Ending | La (Onset), Sol (Ending) | Resonant | Pitched resonant transition into or out of the adjacent vowel |
| r | Onset | Re | Modulated | Rapid pitch/amplitude modulation transition into vowel /e/ |

### 4.2 Consonant Control Parameters

- **Consonant Intensity / Strength:** Configurable via `VoiceProfile` and dynamically scaled by MIDI velocity (higher velocity produces stronger consonant attacks; lower velocity produces gentler attacks).
- **Ending Articulation (**`Sol`**):** The trailing `/l/` ending on `Sol` must be supported as a distinct post-vowel articulation stage and remain configurable/optional for legato or sustained phrasing.

## 5. Vowel and Formant Specification

### 5.1 Minimum Vowel Inventory

The system defines four core vowels to support all seven natural Solfège syllables:

- `a` — used in **Fa**, **La**
- `e` — used in **Re**
- `i` — used in **Mi**, **Ti**
- `o` — used in **Do**, **Sol**

### 5.2 Formant Frequency Targets ($F_1, F_2, F_3$)

Vowels are synthesized by passing the harmonic vocal source signal ($x(t) = \sum A_n \sin(2\pi n f t + \phi_n)$) through a formant filter bank configured with three primary resonant frequencies ($F_1, F_2, F_3$ in Hz).

Profile A is the normative default baseline (see Canonical Definitions, section 4); tests assert against it. Profile B (Development Guide) is shown for information only and is not used by default:

| Vowel | Associated Syllables | Profile A (normative default): F1, F2, F3 (Hz) | Profile B (informative only, non-normative): F1, F2, F3 (Hz) |
|---|---|---|---|
| a | Fa, La | 800 Hz, 1150 Hz, 2900 Hz | 800 Hz, 1150 Hz, 2900 Hz |
| e | Re | 500 Hz, 1700 Hz, 2500 Hz | 400 Hz, 1700 Hz, 2600 Hz |
| i | Mi, Ti | 300 Hz, 2200 Hz, 3000 Hz | 350 Hz, 2200 Hz, 3000 Hz |
| o | Do, Sol | 500 Hz, 900 Hz, 2400 Hz | 450 Hz, 800 Hz, 2830 Hz |

### 5.3 Voice-Profile Formant Scaling

- Formant frequencies must be stored as external configuration data rather than hard-coded in synthesis orchestration logic.
- Individual `VoiceProfile` configurations (`soprano`, `alto`, `tenor`, `bass`, `mezzo-soprano`, `contralto`, `baritone`) may override or scale baseline vowel formant frequencies to reflect distinct vocal tract sizes and timbres.

## 6. Temporal Allocation and Envelope Alignment

### 6.1 Syllable Segment Timing

A note's total duration ($T_{\text{total}}$) is partitioned across its active phonetic components so that the vowel dominates the sustained portion of the note while consonants occupy brief boundary windows:

Open Syllable (Do, Re, Mi, Fa, La, Ti):

| Onset (d) |------------------- Vowel Sustain (o) -------------------|

```
   ~20–80 ms                      Majority of Duration
```

Closed Syllable (Sol):

| Onset (s) |--------------- Vowel Sustain (o) ---------------| Ending (l) |

```
    ~8%                            ~84%                            ~8%
```

- **Timing formula (normative): for each boundary consonant, duration = clamp(pct × T_total, min_s, max_s); the vowel receives T_total minus the onset and ending durations.**
- **Defaults (pct, min, max): Transient d,t = 4%, 10 ms, 40 ms. Noise-based f,s = 8%, 20 ms, 80 ms. Nasal m = 6%, 20 ms, 60 ms. Resonant l (onset or ending) = 8%, 15 ms, 80 ms. Modulated r = 6%, 15 ms, 60 ms.**
- **Short-note fallback: if onset + ending exceeds 40% of T_total, both are scaled proportionally so their sum equals 40% of T_total. Defaults may be overridden per phonetic rule or voice profile. Worked examples: Sol at 1.0 s = 80/840/80 ms; Do at 500 ms = 20/480 ms; Sol at 250 ms = 20/210/20 ms.**

### 6.2 Interaction with ADSR and Expressive DSP

- **Vowel Sustain: The vowel nucleus sustains for the active note duration, modulated by the voice's ADSR envelope (attack_seconds, decay_seconds, sustain_level, release_seconds).**
- **Pitch Modulation (Vibrato):** Vibrato ($f(t) = f_0 \times (1 + d \sin(2\pi r t))$) applies primarily across the pitched vowel sustain segment.
- **Breathiness:** Controlled filtered noise (`0.0` to `1.0`) is blended with the harmonic vowel signal according to the `VoiceProfile` and MIDI velocity.

## 7. Data Models and Software Interfaces

### 7.1 Phonetic Data Models (Python)

To preserve immutability and strict layer boundaries between phonetic resolution and DSP synthesis, the phonetic layer produces a `PhoneticEvent` embedded inside a `SingingEvent`:

```
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class SolfegeResult:
    syllable: str              # e.g., "Do", "Sol"
    source_pitch_class: str    # e.g., "C", "G"
    mapping_mode: str          # e.g., "fixed_do"

@dataclass(frozen=True)
class PhoneticEvent:
    syllable: str              # e.g., "Sol"
    onset: Optional[str]       # e.g., "s" (or None)
    vowel: str                 # e.g., "o"
    ending: Optional[str]      # e.g., "l" for "Sol", None for open syllables
    duration_seconds: float    # Total event duration in seconds
    onset_duration_seconds: float = 0.0
    ending_duration_seconds: float = 0.0
```

### 7.2 Resolver and Formant Processor Interfaces

```
from abc import ABC, abstractmethod

class PhoneticResolver:
    """Translates a SolfegeResult and duration into a PhoneticEvent."""
    def resolve(
        self,
        solfege: SolfegeResult,
        duration_seconds: float
    ) -> PhoneticEvent:
        ...

class FormantProcessor(ABC):
    """Applies vowel-specific formant filtering to a harmonic source buffer."""
    @abstractmethod
    def process(
        self,
        samples,
        vowel: str,
        voice_profile: "VoiceProfile",
        sample_rate: int
    ):
        ...
```

## 8. Validation and Testing Requirements

- **Phoneme Mapping Accuracy:** Unit tests for `PhoneticResolver` must verify 100% deterministic decomposition of all seven natural Solfège syllables (`Do`, `Re`, `Mi`, `Fa`, `Sol`, `La`, `Ti`) into their exact `onset`, `vowel`, and `ending` fields.
- **Error Handling:** Passing an unsupported or unrecognized Solfège syllable to `PhoneticResolver` must raise a controlled `PhoneticResolutionError` (subclass of `SVSError`).
- **Formant Intelligibility & Signal Integrity:** Audio verification tests must confirm that vowel formant filtering produces non-empty buffers with no `NaN` or infinite values, maintains expected spectral peaks corresponding to the target vowel's $F_1/F_2/F_3$ formants, and preserves the fundamental pitch $f_0$.
- **Future Extensibility:** Adding new vowels (e.g., for chromatic syllables like `Di`, `Ra`, `Me`, `Se`, `Le`, `Te` or international Solfège dialects) must only require updating phonetic/formant configuration mappings without modifying core synthesis orchestration.

# References

Adapted from TSD, TDD, and SAD Appendix Data Models.

Adapted from TDD Sections 15.2 & 18.2.
