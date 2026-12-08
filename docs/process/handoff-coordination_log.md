# Grace Review — NoteParser (Colin and Carl)

**Date:** 2026-12-07  
**Scope:** Colin's `tests/unit/test_note_parser.py` and Carl's current `src/svs/domain/` implementation.  
**Acceptance basis:** QA Test Plan section 10.1, TC-NOTE-001 through TC-NOTE-006; TDD NoteParser design; Canonical Definitions exception tree and pitch conventions.

## Review

**Recommendation: Accept with minor documentation cleanup.** Based on code inspection, the tests and implementation appear to satisfy the NoteParser acceptance criteria. The test suite was not run as part of this review.

- **Colin — QA:** The tests cover valid notes and accidentals, malformed and non-string inputs, MIDI range boundaries, validation error inheritance, normalization, enharmonic spellings, octave-crossing accidentals, unsupported aliases, and deterministic results. This provides coverage for TC-NOTE-001 through TC-NOTE-006.
- **Carl — implementation:** The parser strictly accepts scientific pitch notation, validates MIDI values in the 0–127 range (including rejecting booleans as MIDI integers), normalizes notes to sharp spellings, and calculates equal-tempered frequency from A4 = 440 Hz. The implementation is consistent with the reviewed parser criteria.
- **TDD sequence:** Git history shows Colin's test commit before the current `src/` implementation, supporting the tests-first sequence. The handoff record does not contain evidence that Grace reviewed/approved the tests or formally assigned implementation, so that charter step could not be verified.

## Follow-up

1. Update the test module's header: it still labels the tests “RED” and describes `from_midi` as an unresolved assumption even though implementation now exists.
2. Record the canonical sharp-spelling rule in the tests or authoritative specification. The implementation uses sharps, while the tests currently check only pitch-bearing fields for enharmonic inputs.

The implementation files were untracked at review time; this assessment is of the working tree, not a committed Carl change.

---

# Grace Review — TDD and RTM Normalization Changes

**Date:** 2026-12-07  
**Scope:** Current changes to `docs/TDD.md` and `docs/RTM.md`, reviewed alongside the related SRS and NoteParser test changes.  
**Recommendation:** Accept with one test coverage correction.

## Review

The canonical sharp-spelling rule is now stated consistently in the SRS and TDD. The RTM links the note model and parser design to SRS-NOTE-004 and maps TC-NOTE-006 to canonical spelling normalization. The `from_midi` range and boolean-rejection behavior is also specified in the TDD and reflected in tests.

**Finding — case sensitivity lacks a direct test.** The SRS and TDD require case-sensitive note names, but the updated tests use `"c4 "` (with trailing whitespace), which would be rejected even by a case-insensitive parser. Add a lowercase-only case such as `"c4"` to TC-NOTE-006. The RTM may then continue to mark SRS-NOTE-004 as covered once that test passes.

The SRS change makes canonical spelling and case handling explicit observable requirements. Per the Team Charter, Tim's approval should be recorded before treating this requirement change as baselined.

---

# Owner Decision — SRS-NOTE-004 Canonical Sharp Spelling

**Date:** 2026-12-07  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved. Every accepted note is normalized to a canonical sharp spelling derived from its MIDI number (`Db4` → `C#4`, `Bb3` → `A#3`, `Cb4` → `B3`, `B#3` → `C4`). Note names are case-sensitive and only scientific pitch notation is accepted.  
**Applied in:** `docs/SRS.md` (SRS-NOTE-004), `docs/TDD.md` (section 12.1), `docs/RTM.md`, `tests/unit/test_note_parser.py` (TC-NOTE-006), `src/svs/domain/note_parser.py`.  
**Review basis:** Grace's review of the TDD and RTM changes (2026-12-07); her case-sensitivity finding was addressed by adding lowercase cases to TC-NOTE-006.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.
