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

---


---

# Grace Final Verification — Configurable Reference Pitch

**Date:** 2026-12-07  
**Scope:** Approved PRD FR-029 / SRS-NOTE-005 implementation, TDD, RTM, QA cases, FrequencyResolver, and NoteParser integration.  
**Result:** Implementation and executable tests meet the approved criteria, with two documentation cleanups outstanding.

## Verification

- The resolver defaults to 440 Hz, validates the approved inclusive 400–480 Hz reference range, and calculates frequency from the configured reference.
- `NoteParser` uses the supplied resolver while preserving note identity.
- RTM and QA inventories include TC-FREQ-007/008, and the updated default-reference constant assertion is covered.
- Ran focused FrequencyResolver and NoteParser tests: **500 passed**. Pytest reported one cache-directory warning; it did not affect the result.

## Remaining cleanup

1. SRS-NOTE-005 is marked approved, but its final range sentence still says the range is proposed and awaits confirmation. Remove or update that sentence in `docs/SRS.md`.
2. The header of `tests/unit/test_frequency_resolver.py` still says the file covers only TC-FREQ-001–006, describes the removed `A4_FREQUENCY` constant, and says tolerance approval is pending. Update it to reflect TC-FREQ-007/008 and the approved design.

# Grace Review — FrequencyResolver (Colin and Carl)

**Date:** 2026-12-07  
**Scope:** Current `FrequencyResolver` implementation and tests, plus related TDD, QA Test Plan, RTM, and PRD criteria.  
**Recommendation:** Accept the core implementation, with traceability correction and documentation cleanup. Review was by inspection; tests were not run.

## Review

- **Carl — implementation:** `FrequencyResolver` applies the specified equal-temperament formula for MIDI 0–127 and rejects out-of-range values, non-integers, and booleans. `NoteParser` now delegates frequency calculation to it, keeping both paths consistent.
- **Colin — tests:** The new tests cover A4 and C4 reference values, the formula across the MIDI range, semitone ratio, octave doubling, finite positive boundary results, and invalid inputs.

## Findings and recommendations

1. **Correct the RTM / PRD mismatch.** The RTM describes PRD-FR-008 as configurable reference pitch and notes there is no QA case. In the current PRD, FR-008 is Harmonic Generation. The FrequencyResolver and TDD specify fixed A4 = 440 Hz. Reconcile the RTM trace with the actual PRD before treating configurable reference pitch as an acceptance criterion. If configurability is intended, establish the requirement and design explicitly, then add a QA case.
2. **Document the numerical tolerance.** The QA plan calls for a project-defined floating-point tolerance but does not state one. Colin's tests use relative and absolute tolerances; document the accepted values in the QA plan or TDD so verification is reproducible.
3. **Refresh the test header.** `tests/unit/test_frequency_resolver.py` still labels the tests “RED” despite the implementation now being present. Update the status when the work is finalized.


---

# Review Request — Configurable Reference Pitch (Proposed)

**Date:** 2026-12-07  
**Requested by:** Tim Fuller, Product Owner  
**Status:** Awaiting Grace's review, then Tim's approval. No tests or code written yet.  
**Proposed artifacts:** `docs/PRD.md` FR-029; `docs/SRS.md` SRS-NOTE-005; `docs/TDD.md` section 13.1.1; `docs/QA_TEST_PLAN.md` TC-FREQ-007 and TC-FREQ-008; `docs/RTM.md` (PRD-FR-008 row, SRS-NOTE-005, TDD-003).  
**Open decisions for review:**
1. Accepted range 400.0–480.0 Hz (proposed).
2. Invalid reference raises `ConfigurationError` (CD section 3 has no better fit; it is currently documented for config files).
3. Reference is fixed at construction (immutable resolver) and `NoteParser` takes an optional resolver.
4. Replaces the `A4_FREQUENCY` constant with `DEFAULT_REFERENCE_FREQUENCY`, which would require updating the existing FrequencyResolver tests.
5. Exposure through voice profiles, compositions, or the CLI is out of scope.

---

# Grace Review — Configurable Reference Pitch Proposal

**Date:** 2026-12-07  
**Scope:** Proposed PRD FR-029, SRS-NOTE-005, TDD 13.1.1, QA cases TC-FREQ-007/008, and related RTM updates.  
**Recommendation:** Approve the proposal for Tim's decision after resolving traceability issues. The range and feature remain proposed; implementation and executable tests are not yet present.

## Review

The PRD, SRS, TDD, and QA cases describe a coherent design: A4 defaults to 440 Hz; a configured reference changes frequencies without changing note identity; and values outside 400–480 Hz are rejected. The range remains proposed and requires Tim's confirmation. Tolerance values are now explicit and align with the proposed QA comparisons.

## Findings and recommendations

1. **Resolve requirement ID conflicts.** The RTM labels the feature `PRD-FR-008`, but PRD FR-008 is Harmonic Generation and the new PRD requirement is FR-029. The RTM already uses `PRD-FR-029` for configurable mapping. Reconcile identifiers so each trace points to the correct requirement.
2. **Refresh coverage summaries.** The QA matrix includes TC-FREQ-007/008, while Appendix A lists only TC-FREQ-001–006. The RTM test-to-component table still lists the reference-pitch gap and only TC-FREQ-001–005 for FrequencyResolver. Update these after the proposal is approved.
3. **Update the existing constant assertion.** The TDD proposes replacing `A4_FREQUENCY` with `DEFAULT_REFERENCE_FREQUENCY`, while the current TC-FREQ-001 test asserts that `FrequencyResolver.A4_FREQUENCY` exists. Update the test or preserve a compatibility alias during implementation.

Keep the PRD/SRS/TDD/QA changes marked Proposed until Tim confirms the range and requirement.

---

# Owner Decision — Configurable Reference Pitch

**Date:** 2026-12-07  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved Grace's recommendations and the proposed requirement, design, and QA cases (PRD FR-029, SRS-NOTE-005, TDD 13.1.1, TC-FREQ-007/008), including the 400.0–480.0 Hz range, `ConfigurationError`, and a resolver fixed at construction.  
**Applied:** "Proposed" status removed from all documents. RTM-local `PRD-FR-nnn` numbering clarified (RTM PRD-FR-008 sources from PRD FR-029). RTM and QA coverage summaries refreshed. Colin wrote the failing tests and updated the `A4_FREQUENCY` assertion to `DEFAULT_REFERENCE_FREQUENCY`; Carl implemented `ConfigurationError`, the configurable `FrequencyResolver`, and an optional resolver on `NoteParser`. 500 tests pass.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

# Grace Review — Developer Tooling and Setup Changes

**Date:** 2026-12-08  
**Scope:** Latest README, `pyproject.toml`, formatting, and static-analysis changes.  
**Recommendation:** Request changes before treating the tooling setup as ready.

## Findings

1. **Pyright cannot resolve pytest.** Running `python -m pyright` reports `reportMissingImports` in both `tests/unit/test_frequency_resolver.py` and `tests/unit/test_note_parser.py`, although pytest is installed in `.venv`. Configure Pyright to use the project virtual environment or otherwise make test dependencies visible. The documented “all checks must pass” workflow currently fails.
2. **Clarify the README setup description.** It says `pyproject.toml` is “not populated yet,” but it now contains Ruff and Pyright configuration. State that project metadata and dependencies are not yet defined instead.
3. **Separate formatting from validation.** `ruff format .` changes files; describe it as a formatting action. `ruff format --check .` is the verification step.

## Checks performed

- Ruff lint: passed.
- Ruff format check: passed; all nine Python files were already formatted.
- Pyright: failed with two unresolved `pytest` imports.
- The test suite was not rerun in this review.

---

# Grace Follow-up Review — Developer Tooling Fixes

**Date:** 2026-12-08  
**Scope:** Colin's fixes to the README setup guidance and Ruff/Pyright configuration.  
**Recommendation:** Approved.

Colin addressed all three findings from the prior review: Pyright now targets the repository `.venv`, the README correctly describes `pyproject.toml` as tooling-only without project metadata/dependencies, and `ruff format .` is identified as a file-changing action while `ruff format --check .` is the validation command.

**Verification:** Ruff lint passed; Ruff format check passed for all nine Python files; Pyright completed with 0 errors, warnings, or information messages. Functional tests were not rerun in this review.

**Future recommendation:** Pin Ruff and Pyright versions when project dependencies are formalized.

---

# Grace Review — CI Workflow and CODEOWNERS

**Date:** 2026-12-08  
**Scope:** `.github/workflows/ci.yml`, `.github/CODEOWNERS`, and the README's CI guidance.  
**Recommendation:** Request changes before relying on this workflow for CI or review enforcement. Review was static; no GitHub Actions run was triggered.

## Findings and recommendations

1. **Update the JavaScript action versions.** The workflow uses `actions/checkout@v4` and `actions/setup-python@v5`, which use the Node 20 runtime. GitHub removed Node 20 from Actions runners on September 23, 2026; these references need Node 24 compatible releases. Update to supported releases (currently checkout v7 and setup-python v7) and preferably pin each to a verified full commit SHA. See [GitHub's Node 20 removal notice](https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/), [checkout releases](https://github.com/actions/checkout/releases), [setup-python releases](https://github.com/actions/setup-python/releases), and [GitHub's action security guidance](https://docs.github.com/en/actions/reference/security/secure-use).
2. **Verify the CODEOWNERS owner.** `.github/CODEOWNERS` assigns `@talismanSVS`. This is valid only if that handle is a GitHub user with write access. If it refers to the organization, use a write-enabled team such as `@talismanSVS/team-name` or the actual Product Owner account. GitHub skips invalid or inaccessible owners; the [CODEOWNERS syntax guide](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) documents the accepted user/team form.
3. **Verify enforcement details in repository settings.** Tim confirmed branch protection is in place for both `main` and `development`. Confirm those rules require the appropriate matrix CI checks and code-owner approval if that is intended. The README currently calls out CI protection for `main` only; update it to cover both branches and state that code-owner review must be enabled separately.

## Positive observations

- The workflow has read-only `contents` permissions, a 15-minute timeout, a Python 3.10/3.14 matrix, pip caching keyed to `requirements-dev.txt`, and executes the documented lint, format, type, and test checks.
- Concurrency cancels superseded runs for the same ref, and `fail-fast: false` preserves results from both Python versions.

---

# Grace Final CI Verification

**Date:** 2026-12-08  
**Scope:** Current `.github/workflows/ci.yml`, pinned action versions, local equivalents of the CI commands, and recorded branch-protection state.  
**Result:** Local checks pass. Hosted GitHub Actions and repository settings were not independently verified from this workspace.

## Verification results

Ran the workflow's four commands locally on Windows with Python 3.14.2:

- Ruff lint: passed.
- Ruff format check: passed; all nine Python files are formatted.
- Pyright: passed with 0 errors, warnings, or informational messages.
- Pytest: **500 passed**, with one `PytestCacheWarning` about an existing cache path.

The workflow now pins `actions/checkout` and `actions/setup-python` to full SHAs for Node 24 releases, addressing the prior Node 20 compatibility finding. The release SHAs were checked against [checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1) and [setup-python v7.1.0](https://github.com/actions/setup-python/releases/tag/v7.1.0). GitHub's [Node 20 removal notice](https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/) records runner removal on September 23, 2026.

Tim confirmed branch protection is in place for both `main` and `development`. I could not verify that the hosted runs pass on Ubuntu for both Python 3.10 and 3.14, or inspect whether the matrix checks and code-owner review are required by those rules. The `CODEOWNERS` owner `@talismanSVS` also remains to be confirmed as a valid user or a write-enabled team; GitHub's [CODEOWNERS documentation](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) requires a valid `@username` or `@org/team` owner.

---

# Grace Review — SolfegeMapper Tests

**Date:** 2026-12-08  
**Scope:** Colin's `tests/unit/test_solfege_mapper.py`, reviewed against QA cases TC-SOL-001–005 and SRS-SOL-001–004.  
**Recommendation:** Request one correction before approving the test suite; the other cases provide broad coverage of the mapped behaviors. Review was static; no mapper implementation exists yet, so the tests were not run.

## Finding

**Incorrect natural-note count in TC-SOL-003 test.** `test_sol_003_every_natural_midi_note_maps_by_pitch_class` expects 76 natural notes and comments that MIDI 0–127 contains 52 sharps. In fact, the 128-note range contains 53 sharp pitch classes and 75 natural notes: ten complete octaves (50 sharps) plus three sharps from MIDI 120–127. Change the assertion to `natural_count == 75` and the comment to `128 MIDI notes minus 53 sharps`.

## Coverage review and recommendations

- TC-SOL-001 covers all seven Fixed-Do syllables, complete pitch-class coverage, the result type, and result immutability.
- TC-SOL-002 and TC-SOL-003 exercise octave independence and natural pitch-class mapping over the supported MIDI range.
- TC-SOL-004 checks accidental rejection, identifiable domain errors, invalid inputs, and recovery after an error. The rejection expectation is consistent with the canonical error definition for unsupported accidentals before chromatic support.
- TC-SOL-005 exercises the abstract interface, FixedDoMapper substitutability, a replacement strategy, and stateless behavior; this gives useful evidence for SRS-SOL-003's extension path.
- Keep `mapping_mode == "fixed_do"` and the assumed module paths as explicit contract decisions in TDD/specs, since they are not fully fixed by the SRS/QA text alone.

---

# Owner Decision — SolfegeMapper Contract

**Date:** 2026-12-08  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved the SolfegeMapper module paths (`svs.domain.solfege_result`, `svs.solfege.mapper`) and rejection of accidentals with `SolfegeMappingError` until a chromatic convention is approved, as recommended in Grace's test review.  
**Applied:** Colin corrected the natural-note count (75) in `tests/unit/test_solfege_mapper.py`. Chuck recorded the contract in `docs/TDD.md` (14.2.1), `docs/SRS.md` (SRS-SOL-004), and `docs/RTM.md` (TDD-005). Carl implemented `SolfegeMappingError`, `SolfegeResult`, `SolfegeMapper`, and `FixedDoMapper`. Ruff, Pyright, and 606 tests pass.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

# Grace Final Verification — SolfegeMapper

**Date:** 2026-12-08  
**Scope:** Approved SolfegeMapper contract, implementation, tests, and linked requirements.  
**Result:** Accepted. The reviewed correction is present and the implementation meets the approved mapping behavior by inspection.

## Verification results

On Windows with Python 3.14.2:

- `pytest tests`: **606 passed**, with one non-failing `PytestCacheWarning` about an existing cache path.
- Ruff lint: passed.
- Ruff format check: passed; all 13 Python files are formatted.
- Pyright: passed with 0 errors, warnings, or informational messages.

The corrected TC-SOL-003 expectation counts 75 natural notes and 53 sharps across MIDI 0–127. Tests cover all natural pitch classes, octave independence, accidental rejection with `SolfegeMappingError`, invalid inputs, error recovery, immutable results, and mapper interface substitutability. The module paths, fixed-do mode, and pre-chromatic rejection behavior are recorded in the TDD/SRS and owner decision.

---

# Grace Review — PhoneticResolver Tests

**Date:** 2026-12-08  
**Scope:** Colin's `tests/unit/test_phonetic_resolver.py`, reviewed against QA cases TC-PHON-001–004, SRS-PHON-001–004, TDD sections 11.4/15, Canonical Definitions section 7, and SPV Specification section 6.  
**Recommendation:** The four numbered QA cases are well covered. Keep the supplemental timing and duration tests clearly provisional until their requirements and traceability are approved. Review was static; the PhoneticResolver implementation is not present, so the tests were not run.

## Review

- TC-PHON-001–004 cover decomposition, all seven syllables, supported phonetic inventory and order, unsupported syllables, and sequence integrity.
- Additional tests exercise immutable `PhoneticEvent` output, statelessness, end-to-end compatibility with `FixedDoMapper`, duration validation, and error inheritance.
- Supplemental timing tests cover the canonical worked examples, consonant-category clamping, Sol's ending, proportional short-note fallback, and timing invariants. The duration edge set includes zero, negatives, non-finite values, booleans, and wrong types.
- Ruff lint on the new test file passed.

## Recommendations

1. **Formalize the supplemental acceptance cases.** Timing and duration tests go beyond QA cases TC-PHON-001–004. The test header itself proposes TC-PHON-005–007. Add those cases to `docs/QA_TEST_PLAN.md` and map them in the RTM before treating these assertions as release acceptance criteria; obtain Tim's approval for any resulting observable scope changes.
2. **Trace duration validation explicitly.** The supplemental invalid-duration tests cite SRS-ERR-002 in the header, but TC-PHON-001–004 do not cover it and the test cases are not yet in the QA/RTM trace. Give duration validation its own QA case and trace to SRS-ERR-002.
3. **Confirm the resolver contract assumptions.** The tests require case-sensitive syllable names, `PhoneticResolutionError` for unsupported syllables and non-`SolfegeResult` input, and `InvalidDurationError` for non-positive/non-finite/non-real durations. Record these API/error details in the approved TDD/QA contract. The module paths are also listed as assumptions and should be settled before implementation.
4. **Keep the timing expectations aligned with the canonical formula.** The examples, category constants, and 40% short-note fallback currently match CD section 7 and SPV section 6.1. Preserve those sources as the authority if the timing policy is revised.

---

# Grace Final Verification — PhoneticResolver

**Date:** 2026-12-08  
**Scope:** Approved PhoneticResolver design, timing and validation cases, implementation, and RTM traceability.  
**Result:** Accepted with one minor test-header cleanup.

## Verification results

On Windows with Python 3.14.2:

- `pytest tests`: **719 passed**, with one non-failing `PytestCacheWarning` about an existing cache path.
- Ruff lint: passed.
- Ruff format check: passed; all 17 Python files are formatted.
- Pyright: passed with 0 errors, warnings, or informational messages.

TC-PHON-005–007 are now in the QA plan and RTM, covering canonical segment timing, short-note fallback/invariants, and invalid-duration handling. The resolver behavior and test expectations align with the approved TDD contract and Canonical Definitions timing formula by inspection.

## Remaining cleanup

`tests/unit/test_phonetic_resolver.py` still says “TDD status: RED” and “Written before the implementation exists.” Update this header to reflect that the implementation exists and the suite passes.

---

# Owner Decision — PhoneticResolver Contract and Timing Cases

**Date:** 2026-12-08  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved QA cases TC-PHON-005 to 007 (syllable timing, short-note fallback, invalid duration), the TDD 15.2.1 resolver contract, and the module paths `svs.domain.phonetic_event` and `svs.phonetics.resolver`, as recommended in Grace's test review.  
**Applied:** "Proposed" status removed from `docs/QA_TEST_PLAN.md`, `docs/TDD.md`, `docs/RTM.md`, and the test header; Colin's tests renamed to the TC-PHON-005 to 007 IDs. Carl implemented `InvalidDurationError`, `PhoneticResolutionError`, `PhoneticEvent`, and `PhoneticResolver`. Ruff, Pyright, and 719 tests pass.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

## Grace Verification Addendum — PhoneticResolver

**Date:** 2026-12-08

Final checks on Windows / Python 3.14.2 confirmed **719 tests passed** (one non-failing pytest cache warning), Ruff lint passed, Ruff format check passed for all 17 Python files, and Pyright reported zero diagnostics. TC-PHON-005–007 are now included in the QA plan and RTM.

One discrepancy remains: the owner decision above says the test header was updated, but the current `tests/unit/test_phonetic_resolver.py` still says “TDD status: RED” and “Written before the implementation exists.” Update those lines to match the verified implementation state.

---

# Grace Review — VoiceRegistry Tests

**Date:** 2026-12-08  
**Scope:** Colin's `tests/unit/test_voice_registry.py`, reviewed against TC-VOICE-001/002/003/007, SRS-VOICE-001/002, the Voice-Profile Configuration Specification, and Canonical Definitions section 1.  
**Recommendation:** Good coverage for the stated registry cases, with contract assumptions and validation gaps to resolve before treating the suite as complete. Review was static; the implementation and `config/voices/` data are not present, so the tests were not run.

## Review

- The tests cover loading shipped and custom profiles, required fields, unique identifiers, list isolation, lookup behavior, unknown voices, error inheritance, and the four MVP profile identities/ranges/harmonics.
- They check preservation of configured values, defaults and optional fields, immutable profiles/formants, profile usability, timbral distinction, and descending range order. The expected MVP ranges/harmonics and Profile A formants align with the canonical definitions.
- Load-failure tests cover a missing directory, malformed JSON, missing required keys, retired `name` in place of `display_name`, duplicate IDs, and ignoring non-JSON files.
- Ruff lint on the new test file passed.

## Recommendations

1. **Settle registry API and lookup semantics.** The test header marks constructor paths/behavior and case-sensitive `voice_id` lookup as assumptions. Record in TDD whether the directory is always passed or has a default, and whether identifiers are case-sensitive, before implementation is accepted.
2. **Complete invalid-file coverage.** The canonical definition says invalid profile files raise `ConfigurationError`. The current tests cover syntax errors and missing keys, but not valid JSON with the wrong top-level type or malformed nested structures/types. Add these cases to the profile-validation test set (TC-VOICE-004 or a supplemental registry-load case) and keep the error type/message expectations explicit.
3. **Provide the shipped fixture data.** `config/voices/` is currently absent, while `test_voice_001_shipped_profiles_load` and TC-VOICE-007 depend on soprano, alto, tenor, and bass JSON files there. Include those approved profile files with Carl's implementation so those tests can run.


---

# Owner Decision — VoiceRegistry Contract and Load Validation

**Date:** 2026-12-08  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved QA case TC-VOICE-008 and the TDD 23.2.1 registry contract (module paths `svs.domain.voice_profile` and `svs.voices.registry`, explicit directory argument, case-sensitive lookup, `ConfigurationError` for invalid profile files), as recommended in Grace's test review.  
**Applied:** "Proposed" status removed from `docs/QA_TEST_PLAN.md`, `docs/TDD.md`, `docs/RTM.md`, and the test header. Carl implemented `VoiceNotFoundError`, `VoiceProfile`, and `VoiceRegistry`, and created the shipped MVP profiles in `config/voices/` (soprano, alto, tenor, bass). Ranges, harmonics, and formants come from the Canonical Definitions; ADSR, vibrato, breathiness, brightness, and reverb values were chosen by Carl from the VPC Spec guidance and are **awaiting review by Grace and Tim**. Ruff, Pyright, and 803 tests pass.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

# Grace Final Verification — VoiceRegistry

**Date:** 2026-12-08  
**Scope:** Final review of Carl's `VoiceRegistry`, `VoiceProfile`, shipped MVP voice profiles, approved TDD registry contract, TC-VOICE-008, and RTM/QA traceability.  
**Status:** Implementation is usable for the covered happy paths and structural-error cases, but final acceptance has open validation gaps and the complete test run could not finish cleanly in this environment.

## Findings

- Registry construction loads the four shipped profiles; lookup is exact and case-sensitive; `list()` returns a copy; formant mappings are read-only; duplicate IDs and malformed JSON/object shapes raise `ConfigurationError`. Ruff lint, Ruff formatting, and Pyright checks pass.
- **Contract gap — empty identifiers and labels:** VPC section 3.1 requires non-empty `voice_id` and `display_name`; TDD 23.2.1 says `get("")` raises `VoiceNotFoundError`. The loader currently accepts empty strings, and a configured empty `voice_id` can make `get("")` succeed. Reject empty values (at minimum) during profile load and add a TC-VOICE-008 assertion. Confirm/implement the slug character rule if “slug” is intended to constrain more than non-emptiness.
- **Schema gap — formant vowel keys:** VPC section 3.1 specifies vowel keys `a`, `e`, `i`, and `o`. The loader validates that each provided value has three numbers but accepts missing vowel keys and arbitrary keys. Require the approved key set (and reject unsupported keys), or clarify the spec if partial/custom vowel maps are intended; add coverage to TC-VOICE-008.
- Numeric range and finiteness checks are explicitly deferred in the TDD loader docstring and TC-VOICE-008 to TC-VOICE-004. Ensure TC-VOICE-004 and implementation separately enforce the VPC section 8 bounds; this review did not treat that planned separation as a registry blocker.

## Verification

- `.venv\Scripts\python.exe -m ruff check .` — passed.
- `.venv\Scripts\python.exe -m ruff format --check .` — passed (21 files already formatted).
- `.venv\Scripts\python.exe -m pyright` — passed (0 errors, 0 warnings, 0 informations).
- Full pytest collected 803 tests. The initial run completed 750 and produced 53 setup errors because pytest could not enumerate the restricted host temp directory. A rerun with a workspace-local `--basetemp` again encountered `PermissionError` accessing the pytest temp root; fixture setup errors prevented a clean full-suite result. The collected tests that ran before setup failures passed. Re-run pytest in an environment with a writable pytest temp root for final green evidence.

## Recommendation

Address the two schema mismatches (non-empty identity strings and required formant vowel keys), add regression cases, then rerun the complete test suite in an environment where pytest can create and enumerate temporary directories. Until then, record final verification as conditional rather than fully accepted.

**Entry recorded by:** Grace.

---

---

---

---

## Colin and Carl Response — VoiceRegistry Final Verification

**Date:** 2026-12-08

- **Empty identifiers:** `voice_id` and `display_name` that are empty or whitespace-only now raise `ConfigurationError` at load, so `get("")` can never succeed. Four TC-VOICE-008 regression cases added.
- **Formant vowel keys:** `formants` must define exactly `a`, `e`, `i`, `o`; a missing vowel, an extra vowel, or an empty mapping raises `ConfigurationError`. Three regression cases added.
- **Slug character rule:** not implemented. VPC section 3.1 says "non-empty, unique slug" without defining allowed characters; awaiting a Product Owner decision.
- **TC-VOICE-004:** numeric range and finiteness checks remain for that test set.
- **Test run:** Colin and Carl's environment ran the full suite cleanly (810 passed, Ruff and Pyright clean). Grace's environment could not create pytest temp directories; the registry tests use `tmp_path`, so they need a writable temp root.


---

# Grace Re-verification: VoiceRegistry

**Date:** 2026-12-08  
**Scope:** Follow-up verification of the two findings in Grace's prior VoiceRegistry final review, the corresponding TC-VOICE-008 cases, shipped profiles, and static checks.  
**Result:** The two identified schema gaps are resolved in the current working tree. The slug character policy remains unspecified by the VPC text, and this environment still cannot run pytest cases requiring `tmp_path`.

## Review

- `_non_empty_string()` rejects empty and whitespace-only `voice_id` and `display_name` values. TC-VOICE-008 includes empty/blank regression cases, preventing `get("")` from resolving a loaded profile.
- The registry now requires exactly the vowel keys `a`, `e`, `i`, and `o`; TC-VOICE-008 covers an empty map, a missing vowel, and an extra vowel.
- All four shipped JSON profiles provide non-empty IDs and display names and the exact approved vowel key set. Lookup, immutable formant mapping, duplicate detection, and malformed structure handling remain consistent with the approved TDD contract.
- The VPC wording unique slug still does not specify an allowed character set. No slug-character validation was added; resolve the character policy with the Product Owner if stricter syntax is required.
- Value-bound validation remains assigned to TC-VOICE-004, as documented previously.

## Verification

- Ruff lint on `registry.py`, `voice_profile.py`, and `test_voice_registry.py`: passed.
- Ruff format check on those three files: passed (all formatted).
- Pyright: passed (0 errors, 0 warnings, 0 informations).
- Local VoiceRegistry pytest attempt: 31 passed; 60 errored during fixture setup because pytest could not access its temporary directory. Errors occurred on `tmp_path` setup before test execution, so these are environment failures, not observed assertion failures. The full suite could not be independently confirmed in this environment.
- Colin and Carl's preceding handoff reports a clean full suite of 810 passed, with Ruff and Pyright clean. That result is noted as their environment's evidence; this re-verification could not reproduce it due to the temp-directory restriction.

## Recommendation

The two previous blocking schema findings can be closed. Treat VoiceRegistry verification as conditionally complete based on the reported clean 810-test run and current static checks; for independent confirmation, rerun the full suite with a pytest temp root that is readable and writable in Grace's execution environment. Product Owner clarification is only needed if the project wants a defined slug character set.

**Entry recorded by:** Grace.


---

# Grace Review: TC-VOICE-004 Parameter Validation Tests

**Date:** 2026-12-08  
**Scope:** Colin's `tests/unit/test_voice_profile_validation.py`, reviewed against TC-VOICE-004, VPC Specification sections 3.1 and 8, Canonical Definitions section 1, current registry implementation, and RTM mapping.  
**Recommendation:** The boundary and rejection matrix is thorough and aligned with the canonical bounds. Approve the core cases for implementation, with two test clarifications and explicit owner confirmation for assumptions that extend the written bounds. Review was static; tests were not run.

## Review

- The suite checks shipped profiles, acceptance at inclusive/exact limits, rejection below and above limits, integer numeric input normalization, small positive frequency gaps, and preservation of accepted boundary values.
- It covers the canonical frequency ordering, non-empty/non-negative harmonics, ADSR bounds, vibrato rate/depth minima, 0..1 sustain/breathiness/brightness/reverb, and the Canonical Definitions optional constraints for consonant intensity, pan, and range policy. It also verifies validation when vibrato is disabled, file/field context in errors, and whole-registry rejection when one profile is invalid.
- The tests correctly exercise validation through `VoiceRegistry` loading, matching VPC section 8. The RTM maps TC-VOICE-004 to voice configuration parameter requirements, including SRS-VOICE-003.
- **RED status is expected at this point:** current `src/svs/voices/registry.py` parses numeric types but does not enforce these value bounds or finite numbers. The invalid-profile tests will fail until the implementation adds the validator at profile load; do not treat the suite as green implementation evidence yet.
- **Field attribution correction:** `max_below_min` and `max_negative` currently expect an error message naming `minimum_frequency`, although the invalid input is `maximum_frequency`. Require at least the invalid `maximum_frequency` field (or explicitly allow both fields/a range-level diagnostic) so the assertion does not encode a misleading attribution.
- The tests explicitly call out assumptions needing Grace/Tim confirmation: all numeric values must be finite, validation applies when vibrato is disabled, and optional constraints are enforced on load. Optional constraints are supported by CD section 1; finite-number rejection is prudent because NaN/infinity undermine numeric bounds, but it is not stated explicitly in VPC section 8. Record the finite-number rule in the authoritative spec/QA criteria or keep it clearly labeled as an approved defensive rule before implementation is assigned.
- The non-finite formant case tests NaN and positive infinity but omits negative infinity, despite the header saying all numeric fields must be finite. Add `-inf` to make that assumption consistent. Negative infinity for harmonics is already rejected by the non-negative constraint, though adding it to the finiteness cases would make the intent explicit.

## Recommendation

Approve the core TC-VOICE-004 coverage after correcting maximum-frequency error attribution and adding negative infinity to formant finiteness coverage. Confirm the defensive finite-number rule with Tim and add it to the authoritative acceptance text if approved. Then assign implementation of load-time value checks; re-review and run the full focused validation suite after the code is present.

**Entry recorded by:** Grace.

---

# Owner Decision — Voice Profile Bounds, Finite Numbers, and Disabled Vibrato

**Date:** 2026-12-08  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved the finite-number rule (NaN and infinity rejected in every numeric field), enforcement of vibrato bounds even when vibrato is disabled, and naming both frequency fields for an ordering violation, as recommended in Grace's TC-VOICE-004 test review.  
**Applied:** "Proposed" status removed from `docs/VPC_Spec.md` (section 8), `docs/QA_TEST_PLAN.md` (TC-VOICE-004), and the test header. Colin corrected the maximum-frequency attribution and added negative infinity to the finiteness cases. Carl implemented load-time finiteness and bound checks in `src/svs/voices/registry.py`. Ruff, Pyright, and 914 tests pass.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.


---

# Grace Final Verification: TC-VOICE-004

**Date:** 2026-12-08  
**Scope:** Final verification of Colin's TC-VOICE-004 parameter-boundary tests and Carl's VoiceRegistry load-time checks against the approved VPC section 8, Canonical Definitions section 1, and owner decision recorded above.  
**Result:** The approved constraints and test corrections are present, and static checks pass. Verification remains conditional due to one unhandled oversized-integer exception and this environment's pytest temporary-directory restriction.

## Verification

- TC-VOICE-004 covers valid shipped profiles; inclusive and exact boundaries; below/above-bound rejection; finite-value rejection for all scalar fields, harmonics and formants; disabled vibrato; optional canonical bounds; diagnostic fields; and rejection of the complete load when one profile is invalid.
- The prior review corrections are present: frequency-order errors expect both field names, non-positive maximum errors identify `maximum_frequency`, and formant finiteness includes negative infinity. The finite-number and disabled-vibrato rules are approved and now appear in VPC section 8 and the QA case.
- Registry implementation applies `_check_bounds()` during loading and rejects ordinary NaN/infinity via `_number()`. Ruff lint and format checks pass on the changed implementation and test module; Pyright reports zero diagnostics.
- Focused pytest was attempted: 1 test passed and 103 errored during `tmp_path` fixture setup because pytest cannot access its temporary directory in this environment. Colin and Carl's owner-decision entry reports a clean 914-test run, but Grace could not independently reproduce that result here.

## Finding

**Oversized integer escapes the configuration error contract.** `_number()` calls `math.isfinite(value)` on an arbitrary Python integer. For a JSON integer too large to convert to float (reproduced with `10**10000`), this raises `OverflowError: int too large to convert to float` rather than `ConfigurationError`. Since invalid numeric configuration must fail in a controlled way, convert safely or catch overflow and raise the file/field-qualified `ConfigurationError`; add a TC-VOICE-004 regression using an oversized integer. The registry module docstring also still says value-bound validation is a separate later concern, which is stale now that `_check_bounds()` runs at load.

## Recommendation

Do not mark TC-VOICE-004 fully verified until the oversized-integer case is handled as `ConfigurationError`, the stale module docstring is corrected, and focused tests pass in an environment with a readable/writable pytest temp root. The boundaries and approved test corrections otherwise match the reviewed criteria.

**Entry recorded by:** Grace.

---

## Colin and Carl Response — Oversized-Integer Handling

**Date:** 2026-12-08

- **Registry (Grace's TC-VOICE-004 finding):** an integer too large for a float now raises `ConfigurationError` naming the file and field; 30 regression cases added. The stale module docstring was corrected.
- **Same defect elsewhere, at Tim's direction:** `FrequencyResolver(reference_frequency=10**400)` and `PhoneticResolver.resolve(..., 10**400)` raised `OverflowError`. They now raise `ConfigurationError` and `InvalidDurationError` respectively. Colin added 4 regression cases first (TC-FREQ-008, TC-PHON-007); Carl added `svs/domain/numeric.py` (`finite_float`, `short_repr`) and used it in both components. Error messages no longer print oversized values in full.
- **Verification:** Ruff, Pyright, and 948 tests pass in Colin and Carl's environment.


---

# Grace Verification: Oversized-Integer Fixes

**Date:** 2026-12-08  
**Scope:** Verify the reported TC-VOICE-004 oversized-integer fix in `VoiceRegistry`, regression coverage, stale-docstring cleanup, and related numeric-helper changes.  
**Result:** The VoiceRegistry overflow fix is verified by direct reproduction and the regression matrix is present. The focused pytest module remains unverified end-to-end in this environment because its `tmp_path` fixtures cannot access pytest's temporary directory.

## Verification

- `_number()` now converts to `float` inside an `OverflowError` guard and raises a file/field-qualified `ConfigurationError` when an integer cannot be represented. Direct check with `10**10000` returned `ConfigurationError: oversized.json: 'minimum_frequency' is too large to be a valid number`; the prior `OverflowError` is resolved.
- TC-VOICE-004 adds positive and negative oversized-integer cases across scalar numeric fields, harmonics, and formants (30 cases). Its JSON helper writes the large integer as a raw JSON number, exercising the parser path rather than only calling the helper directly.
- The VoiceRegistry module docstring now accurately states that finite-number and value-bound checks occur at load time. Ruff lint and format checks pass on the changed files; Pyright reports 0 errors, warnings, or informations.
- `test_voice_004_shipped_profiles_satisfy_every_constraint` passed (1 passed). The full focused validation module was attempted but reported 1 passed and 103 fixture setup errors due to denied pytest temp-directory access. Colin and Carl's preceding response reports 948 tests passing in their environment; that suite result was not independently reproduced here.

## Recommendation

The oversized-integer defect is fixed for VoiceRegistry and its regression cases are present. Accept the fix subject to a clean focused TC-VOICE-004 run in an environment with working pytest temporary storage. The same helper changes in FrequencyResolver and PhoneticResolver were not independently reviewed as part of this VoiceRegistry-specific check.

**Entry recorded by:** Grace.

---

# Grace Review — VoiceRangeValidator Tests

**Date:** 2026-12-08  
**Scope:** `tests/unit/test_voice_range_validator.py` reviewed against TC-VOICE-005/006, SRS-VOICE-004/005, TDD section 24, VPC Specification sections 6 and 7.2, and Canonical Definitions section 5.  
**Recommendation:** Request changes to the test contract before assigning implementation. Review was static; no `VoiceRangeValidator` implementation is present in the current tree, so tests were not run.

## Review

The suite provides useful coverage of inclusive bounds, unchanged in-range frequencies, strict rejection, octave shifts up and down (including no fitting octave), pitch clamping, profile-selected policy, and configured-reference-pitch integration. The tests also exercise invalid frequency inputs and error details, but those expectations need alignment with approved specifications before they become implementation acceptance criteria.

## Findings and recommendations

1. **Resolve rounded profile-boundary conflicts.** The test marks soprano C4 and bass E2 as strict expected failures because their parsed frequencies (approximately 261.6256 Hz and 82.4069 Hz) fall just below the configured minima (261.63 Hz and 82.41 Hz). Canonical Definitions section 5 names C4 and E2 as the lower endpoints, while VPC section 6 specifies inclusive bounds. Tim should approve exact unrounded bounds or a comparison tolerance. Then update the tests and profile data to encode that decision; remove strict xfails from accepted coverage.
2. **Align the validator interface and error contract.** The tests introduce optional `note_name` and require it in `VoiceRangeError`, and expect `validate()` to return the effective frequency for octave shifting and clamping. VPC section 6 requires the requested note in the error, but VPC section 7.2 and TDD section 24 show a validator accepting only frequency and profile; TDD also declares a `None` return. Update the approved interface and TDD/VPC documentation consistently, or revise the test expectations to match the approved contract, before implementation is assigned.
3. **Confirm invalid-frequency behavior.** The tests expect non-positive values, booleans, non-numbers, NaN/infinities, and oversized integers to raise `InvalidNoteError`. This is a reasonable validation contract, but it is not established by the cited SRS requirements. Add the rule to the authoritative design/acceptance criteria or remove it from the acceptance suite until approved.

## Recommendation

Hold implementation assignment until the range-boundary and interface decisions are reflected consistently in the authoritative specifications and tests. The invalid-frequency matrix also needs an explicit approval or authoritative requirement. Once resolved, the policy coverage is a sound basis for implementation.

**Entry recorded by:** Grace.

---

# Owner Decision — VoiceRangeValidator Contract

**Date:** 2026-12-08  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved Grace's recommendations as proposed: (1) a 0.01 Hz absolute range tolerance (Option A) so the rounded profile bounds contain the documented endpoint notes; (2) `validate(frequency, profile, note_name=None) -> float`, returning the frequency to synthesize and naming the requested note in the error when supplied; (3) invalid frequencies raise `InvalidNoteError`.  
**Applied:** Chuck updated `docs/TDD.md` (section 24), `docs/VPC_Spec.md` (sections 6 and 7.2), and `docs/QA_TEST_PLAN.md` (TC-VOICE-005/006). Colin removed the two strict xfails, added tolerance tests, and corrected two strict-rejection cases that sat inside the tolerance. Carl implemented `VoiceRangeError` and `VoiceRangeValidator` (`svs/voices/range_validator.py`). Shipped profile data is unchanged. Ruff, Pyright, and 1049 tests pass.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

# Grace Final Verification — VoiceRangeValidator

**Date:** 2026-12-08  
**Scope:** `src/svs/voices/range_validator.py`, `src/svs/domain/errors.py`, `tests/unit/test_voice_range_validator.py`, and the approved TC-VOICE-005/006 contract in TDD section 24, VPC sections 6 and 7.2, QA Test Plan, and the Owner Decision recorded above.  
**Result:** Accepted. The implementation and tests satisfy the approved VoiceRangeValidator contract by inspection and focused verification.

## Verification

- The implementation accepts in-range frequencies unchanged, including documented endpoints within the approved 0.01 Hz tolerance. Strict mode rejects values beyond tolerance; octave-shift mode returns a fitting whole-octave frequency or raises `VoiceRangeError`; pitch-clamp mode returns the nearest configured bound.
- Invalid frequencies are converted through the shared finite-number helper and raise `InvalidNoteError`. Unknown policies raise `ConfigurationError`. Error messages include the requested frequency, voice ID, configured bounds, and the optional note name when supplied.
- The tests cover inclusive bounds, shipped profile notes and endpoints, values inside and outside tolerance, all three policies, octave-shift failure, error details and inheritance, invalid inputs, unknown policies, validator statelessness, and configured-reference-pitch integration.
- `.venv\\Scripts\\python.exe -m pytest -q tests/unit/test_voice_range_validator.py` — **101 passed**. Pytest emitted a cache-directory warning because it could not create a cache path; test execution completed successfully.
- Ruff lint and format checks passed for the implementation, error module, and test module. Pyright reported **0 errors, 0 warnings, 0 informations** for the implementation and test module.

## Recommendation

Accept VoiceRangeValidator against the approved contract. Focused verification is complete; this entry does not claim an independently rerun full-project test suite.

**Entry recorded by:** Grace.

---

# Grace Review — AudioBuffer Tests

**Date:** 2026-12-08  
**Scope:** `tests/unit/test_audio_buffer.py` reviewed against TC-AUDIO-001 through TC-AUDIO-005, SRS-AUDIO-001/003/004/005, SRS-REL-001, TDD section 30, CD section 8, SAD AudioBuffer design, and QA Test Plan section 7.1.  
**Recommendation:** Request contract decisions and dependency clarification before treating the suite as approved for implementation. Review was static; `src/svs/audio/buffer.py` is not present, so tests were not run.

## Review

The suite gives broad unit coverage for mono and stereo layout, metadata consistency, frame-based duration, sample conversion, input copying and read-only access, invalid rates/channels/shapes, non-numeric and non-finite samples, peak and RMS calculations, and empty-buffer handling. The test-first status is consistent with the charter's TDD workflow.

## Findings and recommendations

1. **Resolve the sample amplitude range conflict.** CD section 8 and SRS-AUDIO-002 say internal floating-point samples are normalized to `[-1.0, 1.0]`. The tests currently treat values outside that range as valid buffer data and require `peak` to report them (for example, `-1.5`; test `test_audio_004_peak_reports_values_beyond_full_scale`). Confirm whether AudioBuffer permits over-range intermediate values for mixing headroom. If so, document that exception in the authoritative specs and define where normalization or clipping protection occurs; otherwise change the test to require rejection or another approved behavior.
2. **Approve the empty-buffer contract.** TC-AUDIO-005 says empty-buffer behavior follows an approved contract, while the test header explicitly describes rejection as only a proposed contract. Tim should decide whether construction rejects zero frames, whether export alone rejects them, or whether empty buffers are valid. Then update the TDD/QA criteria and remove the provisional wording before implementation acceptance.
3. **Declare the numerical-array dependency.** The tests require NumPy (`import numpy as np`) and specify float64 arrays, but TDD and QA describe NumPy or an equivalent library, and `requirements-dev.txt` does not include NumPy. Select and declare the runtime array dependency (or make the tests library-agnostic against the approved interface) so a clean project environment can execute the suite reproducibly.
4. **Clarify the duration terminology.** TC-AUDIO-002 says duration equals “sample count divided by sample rate,” which can mean scalar samples for stereo. The tests correctly use frame count divided by sample rate. Update the QA case wording to say frame count and preserve its explicit stereo expectation.

## Recommendation

The mathematical cases for frame-based duration and peak/RMS are well formed, and the suite has useful validation coverage. Resolve the amplitude-range and empty-buffer contracts, declare the array dependency, and clarify frame terminology before assigning implementation. The remaining tests can then serve as acceptance coverage for the implementation.

**Entry recorded by:** Grace.

---

# Owner Decision — AudioBuffer Contract and NumPy Dependency

**Date:** 2026-12-08  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved Grace's AudioBuffer recommendations as proposed: (1) an `AudioBuffer` may hold sample values beyond [-1.0, 1.0] (mixing headroom), with clipping protection applied at the output stage; (2) zero-frame buffers are rejected at construction with `AudioError`; (3) NumPy is the declared array library, pinned with environment markers because NumPy 2.5.5 needs Python 3.12+ while the project minimum is 3.10.  
**Applied:** Chuck added TDD section 30.1.1, a frame-based duration definition in TDD 30.2, a CD section 8 note on headroom, and the TC-AUDIO-002/005 wording. Chris pinned `numpy==2.2.6; python_version < "3.11"` and `numpy==2.5.5; python_version >= "3.12"` in `requirements-dev.txt` (Python 3.11 is not covered by CI and has no pin). Colin replaced the provisional test-header wording. Carl implemented `AudioError` and `AudioBuffer` (`svs/audio/buffer.py`). Ruff, Pyright, and 1129 tests pass on Python 3.14; the Python 3.10 job with NumPy 2.2.6 is verified only by the hosted CI run.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

# Grace Final Verification — AudioBuffer

**Date:** 2026-12-08  
**Scope:** `src/svs/audio/buffer.py`, `src/svs/domain/errors.py`, `tests/unit/test_audio_buffer.py`, and the approved AudioBuffer contract in TDD section 30, CD section 8, QA Test Plan TC-AUDIO-001 through TC-AUDIO-005, and the Owner Decision recorded above.  
**Result:** Conditional. Constructor validation, metadata, duration, peak/RMS, and empty-buffer behavior match the approved contract and focused checks pass. One mutability gap remains against the read-only sample-array contract.

## Verification

- The implementation copies samples into a float64 NumPy array, checks numeric conversion, shape/channel agreement and finite values, rejects zero-frame buffers, and accepts over-range finite samples as approved mixing headroom.
- `frame_count`, `len(buffer)`, and duration use frame semantics; peak and RMS aggregate all samples across all channels. `AudioError` is part of the documented `SVSError` tree.
- Focused tests cover mono/stereo layout, input copying, direct write rejection, metadata and duration, invalid sample rates/channels/shapes/data, non-finite values, peak/RMS, over-range peak, and empty buffers.
- `.venv\\Scripts\\python.exe -m pytest -q tests/unit/test_audio_buffer.py` — **80 passed**. Pytest emitted a cache-directory warning because it could not create a cache path; test execution completed successfully.
- Ruff lint and format checks passed for the implementation, error module, and test module. Pyright reported **0 errors, 0 warnings, 0 informations** for the implementation and test module.

## Finding

**The exposed array can be made writable again.** `data.setflags(write=False)` prevents ordinary item assignment, as tested, but the array owns its data. A caller can invoke `buffer.samples.setflags(write=True)` and mutate the buffer; direct reproduction changed `[0.1, 0.2]` to `[0.9, 0.2]`. This conflicts with TDD 30.1.1's read-only `samples` contract and the test header's statement that later caller changes cannot alter buffer data. Back samples with storage that cannot be made writable, or formally narrow the contract to best-effort/conventional read-only access and test/document that weaker guarantee.

## Recommendation

Do not mark the immutability portion fully verified until the bypass is addressed or the Product Owner approves a weaker contract. The remaining AudioBuffer behaviors are accepted based on the focused run. Full-project tests and hosted CI were not independently rerun as part of this verification.

**Entry recorded by:** Grace.

---

# Fix Note — AudioBuffer Immutability Gap

**Date:** 2026-12-08  
**In response to:** Grace Final Verification — AudioBuffer (`setflags(write=True)` bypass)  
**Action:** Kept the approved read-only contract (no weaker contract proposed). Colin added `test_audio_001_samples_cannot_be_made_writable_again` (mono and stereo), which failed first. Carl now backs `samples` with an array built on immutable `bytes` via `np.ndarray(buffer=...)`, so `setflags(write=True)` raises `ValueError`. Ruff, format, and Pyright (0 errors) pass; 1131 tests pass on Python 3.14. Hosted CI for Python 3.10 / NumPy 2.2.6 remains unverified here.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

## Grace Re-verification Addendum — AudioBuffer Read-Only Samples

**Date:** 2026-12-08  
**Scope:** Follow-up to Grace's AudioBuffer final verification; reviewed the sample storage fix and mono/stereo regression cases against the approved read-only contract in TDD section 30.1.1.  
**Result:** The prior mutability finding is resolved in the current working tree.

## Verification

- `AudioBuffer` now builds its exposed float64 array over immutable `bytes` storage created from the validated copy. This prevents callers from re-enabling writes through `samples.setflags(write=True)` while preserving the approved array shape and values.
- `test_audio_001_samples_cannot_be_made_writable_again` checks both mono and stereo arrays; both cases pass. Direct item assignment remains rejected, and source-array changes still do not alias the buffer.
- Focused suite: `.venv\\Scripts\\python.exe -m pytest -q tests/unit/test_audio_buffer.py` — **82 passed**. Pytest emitted the same non-blocking cache-directory warning; execution completed successfully.
- Ruff lint and format checks passed for the AudioBuffer implementation, error module, and test module. Pyright reported **0 errors, 0 warnings, 0 informations** for the implementation and test module.

## Recommendation

Accept the AudioBuffer read-only sample behavior; the prior finding is closed. This follow-up verifies the mutability correction and focused AudioBuffer suite only; it does not claim a full-project test or hosted CI rerun.

**Entry recorded by:** Grace.

---

# Grace Review — SineOscillator Tests

**Date:** 2026-12-09  
**Scope:** `tests/unit/test_sine_oscillator.py` reviewed against QA Test Plan TC-OSC-001/002, SRS-SYN-001/002/005, TSD section 21, SAD section 17.3, and the project floating-point guidance in QA Test Plan section 7.3.  
**Recommendation:** Request contract approval and one tolerance/traceability correction before implementation. Review was static; the test module states that `svs.synthesis.oscillator` and its implementation do not yet exist, so tests were not run.

## Review

The proposed tests provide broad coverage for mono output metadata, frame counts, finite/non-empty samples, dominant frequency, direct sine-formula agreement, amplitude scaling, phase offsets, within-event continuity, deterministic repeated calls, and invalid input handling. The parameter sets cover multiple sample rates and frequencies, including values near Nyquist.

## Findings and recommendations

1. **The public contract is still provisional.** The test header says the API and six design choices await Grace review and Tim approval, but these requirements are not established by the cited SRS/TSD interface text. In particular, confirm the module/API and return type; duration-to-frame rounding and zero-frame behavior; whether each call restarts at the supplied phase or preserves phase across calls; amplitude range `[0, 1]`; Nyquist rejection and its error type; and validation/error types for frequency, duration, amplitude, phase, and sample rate. Record approved choices in TDD, SRS/QA as applicable, then replace the provisional header before assigning implementation.
2. **Formula tolerance conflicts with QA guidance.** The test header and assertions use absolute tolerance `1e-9` (`rtol=0`), while QA Test Plan section 7.3 specifies relative tolerance `1e-9` for formula comparisons. Define a synthesis-sample-specific tolerance in the QA plan or update these assertions to the approved rule, including behavior near zero-valued samples.
3. **Traceability does not identify SineOscillator.** The test scope targets a new `SineOscillator`, while the RTM maps TC-OSC-001/002 under the Oscillator/HarmonicGenerator group and the SRS requirement describes the synthesis engine rather than this class. Clarify in RTM/TDD whether SineOscillator is a separately verifiable component or an implementation detail of HarmonicGenerator, and map the test accordingly.
4. **The duration quantization rule needs a tie case.** The proposed rule is Python `round(duration_seconds * sample_rate)`, but the tests do not cover an exact half-frame value. Since Python uses ties-to-even rounding, add cases at half-frame boundaries (or specify a different rounding rule) so the behavior at the quantization boundary is deliberate and stable.

## Recommendation

The DSP assertions are a useful foundation, especially the direct sample-formula, FFT, amplitude, and determinism checks. Hold implementation assignment until the proposed interface and behavior choices are approved, the comparison tolerance agrees with the QA plan, and RTM traceability is explicit. Add a half-frame quantization case once that rule is confirmed.

**Entry recorded by:** Grace.

---

# Owner Decision — SineOscillator Contract

**Date:** 2026-12-09  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved all four of Grace's SineOscillator recommendations: (1) the six proposed contract decisions (module `svs.synthesis.oscillator`, mono `AudioBuffer` output, stateless per-event rendering with a radians phase argument, amplitude in [0, 1], Nyquist rejection with `AudioError`, and the stated error types); (2) absolute 1e-9 tolerance for synthesized samples; (3) `SineOscillator` as a separately verifiable component mapped to TC-OSC-001/002; (4) frame count rounded half up, with half-frame tests.  
**Applied:** Chuck added TDD 45.4.1, a QA 7.3 sample-tolerance row, expanded TC-OSC-001/002 expected results (adding SRS-SYN-005 to TC-OSC-001), and updated the RTM (PRD-FR-061/064, TDD-008, the TC-OSC mapping rows, and SRS-SYN-005); the PRD-FR-064 GAP is closed. Colin replaced the provisional header, switched the test helper to half-up rounding, and added four half-frame cases. Carl implemented `svs/synthesis/oscillator.py`. Ruff, Pyright, and 1292 tests pass on Python 3.14.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

# Grace Final Verification — SineOscillator

**Date:** 2026-12-09  
**Scope:** `src/svs/synthesis/oscillator.py`, `tests/unit/test_sine_oscillator.py`, approved TDD section 45.4.1, QA Test Plan sections 7.3 and 11.2, and RTM mappings for TC-OSC-001/002.  
**Result:** Conditional. The approved interface, duration rounding rule, tolerance, and RTM trace are reflected in the current documents and tests. Standard-path focused tests pass, but one invalid-duration edge case and one lint issue remain.

## Verification

- The implementation matches the approved API and renders a mono `AudioBuffer`; it uses the approved half-up frame calculation, stateless phase formula, amplitude bounds, Nyquist rejection, and error types.
- Tests now cover the approved half-frame ties, formula tolerance, amplitude/phase behavior, determinism, and validation matrix. SineOscillator is separately traced from HarmonicGenerator in the RTM.
- `.venv\\Scripts\\python.exe -m pytest -q tests/unit/test_sine_oscillator.py` — **161 passed**. Pytest emitted a cache-path permission warning; execution completed successfully.
- Ruff format check passed and Pyright reported **0 errors, 0 warnings, 0 informations**. Ruff lint reported one fixable `I001` import-order error in `tests/unit/test_sine_oscillator.py`.

## Findings

1. **Very large finite duration leaks `OverflowError`.** `generate(440.0, 1e308)` passes the finite-positive check, but `seconds * sample_rate` overflows to infinity and `math.floor()` raises `OverflowError: cannot convert float infinity to integer`. The approved contract routes invalid durations through `InvalidDurationError`; convert this case into a controlled error (and add a regression), or define and enforce an explicit maximum duration/frame count before calculating or allocating frames.
2. **Ruff import ordering fails.** `ruff check` reports `I001` in the test module because `from svs.synthesis.oscillator import SineOscillator` appears before the other project imports. Reorder the imports and rerun lint.

## Recommendation

Do not mark final verification complete until the oversized-duration failure is controlled and the Ruff import-order finding is cleared. The remaining reviewed behavior and the 161 focused tests are consistent with the approved contract. Full-project tests and hosted CI were not independently rerun.

**Entry recorded by:** Grace.

---

# Owner Decision and Fix Note — SineOscillator Maximum Duration

**Date:** 2026-12-09  
**Decided by:** Tim Fuller, Product Owner  
**In response to:** Grace Final Verification — SineOscillator (findings 1 and 2)  
**Decision:** Approved a 600-second maximum duration per `generate()` call; longer durations raise `InvalidDurationError` before any frame calculation or allocation. Without a cap, `1e308` raised `OverflowError`, `1e300` raised `ValueError`, and `1e12` raised `MemoryError`.  
**Applied:** Chuck recorded the cap in TDD 45.4.1 and TC-OSC-001. Colin added regression tests (seven oversized values, plus an exactly-600-second case at 8 kHz), which failed first. Carl added `MAX_DURATION_SECONDS` and the check. Finding 2 (`I001` import order in the test module) was fixed with `ruff check --fix`; it appeared once `svs.synthesis` existed on disk. Ruff, format, and Pyright (0 errors) pass; 1300 tests pass on Python 3.14.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

## Grace Re-verification Addendum — SineOscillator

**Date:** 2026-12-09  
**Scope:** Follow-up to Grace Final Verification — SineOscillator; rechecked the approved 600-second duration cap, oversized-duration regression cases, Ruff import-order correction, and the focused oscillator suite.  
**Result:** Accepted against the approved contract. Both prior findings are resolved in the current working tree.

## Verification

- `generate()` rejects durations above the approved 600-second maximum with `InvalidDurationError` before frame calculation or allocation. Regression cases cover `600.001`, `601`, `3600`, `1e12`, `1e300`, `1e308`, and an oversized integer; exactly 600 seconds is accepted at the tested sample rate.
- The test module imports are now Ruff-compliant. Half-frame tests continue to verify the approved round-half-up rule.
- Focused suite: `.venv\\Scripts\\python.exe -m pytest -q tests/unit/test_sine_oscillator.py` — **169 passed**. Pytest emitted a cache-path permission warning; execution completed successfully.
- Ruff lint passed; Ruff format check reports both files already formatted; Pyright reports **0 errors, 0 warnings, 0 informations** for the implementation and tests.

## Recommendation

Accept SineOscillator. The oversized-duration `OverflowError` and import-order finding are closed. This re-verification covers the oscillator implementation and focused tests only; full-project tests and hosted CI were not rerun independently.

**Entry recorded by:** Grace.

---

# Grace Review — HarmonicGenerator Tests

**Date:** 2026-12-09  
**Scope:** `tests/unit/test_harmonic_generator.py` reviewed against QA Test Plan TC-OSC-003/004/005, TDD section 17, SRS-SYN-001/002/005, VPC harmonic-profile requirements, Canonical Definitions sections 5/6, and the approved SineOscillator contract.  
**Recommendation:** Request approval and specification alignment for the proposed signal-level and Nyquist behavior before implementation. Review was static; `svs.synthesis.harmonics` is not present, so tests were not run.

## Review

The suite has broad proposed coverage for output shape and finiteness, partial frequencies and amplitudes, spectral leakage, profile values, determinism, invalid inputs, and high-frequency behavior. Tests also exercise shipped voice harmonic profiles and use exact-bin FFT cases for partial-amplitude measurements, which makes those checks straightforward to interpret.

## Findings and recommendations

1. **Choose normalized versus raw partial amplitudes.** The tests define each retained partial's absolute amplitude as `weight / sum(retained_weights)` and require profile-wide scale invariance and peak <= 1. TDD section 17 instead gives a raw weighted sum (`sum amplitude(n) * sin(...)`), while VPC/CD describe harmonic weights as relative amplitudes without specifying output normalization. This choice changes absolute loudness; renormalizing only retained weights also changes the fundamental level as upper partials are removed near Nyquist. Tim should approve the intended rule and record it in TDD/QA. Reconcile it with the approved AudioBuffer headroom behavior, which permits over-range intermediate samples.
2. **Specify Nyquist behavior in acceptance criteria.** The tests omit partials at or above Nyquist, normalize using only the remaining partials, reject a fundamental at/above Nyquist, and require no aliased energy. TC-OSC-005 currently says behavior follows the synthesis design and aliasing is controlled by the selected strategy. Approve the omission/rejection policy and its exact boundary (`n*f < sample_rate/2`) in TDD and QA before implementation.
3. **Align the all-zero profile contract with voice-profile validation.** Tests reject a non-empty profile when all weights are zero, but VPC section 8 and CD section 1 require a non-empty profile with non-negative finite weights and do not require any positive weight. Decide whether all-zero profiles are invalid at registry load, invalid only for this generator, or valid and produce silence; ensure VoiceRegistry and HarmonicGenerator tests agree. The separate test allowing a valid profile whose retained weights are all zero to produce silence makes the distinction especially important.
4. **Confirm API and error behavior.** The test header marks the signature, mono AudioBuffer return, list/tuple support, 600-second duration cap, fundamental Nyquist error, and error types as proposals. Align these with the approved SineOscillator contract where appropriate, and record HarmonicGenerator-specific requirements in TDD/QA. In particular, decide whether sample rate belongs per call and whether an invalid harmonic profile raises `ConfigurationError`.

## Recommendation

The spectral and profile-mapping tests are a strong starting point, and the use of exact FFT bins supports meaningful amplitude checks. Hold implementation assignment until normalization, Nyquist handling, all-zero profile semantics, and the proposed API/error contract are approved and documented. Then update the test header and traceability as needed before Carl implements the generator.

**Entry recorded by:** Grace.

---

# Owner Decision — HarmonicGenerator Contract

**Date:** 2026-12-09  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved all four of Grace's HarmonicGenerator recommendations: (1) output is divided by the sum of the whole profile (replacing the raw sum in TDD section 17), so samples never exceed 1.0 and the level of retained partials does not change when higher partials are omitted; (2) a partial is retained only when `n * f < sample_rate / 2`, others are omitted, and a fundamental at or above Nyquist raises `AudioError`; (3) a harmonic profile needs at least one weight above 0, enforced by both `HarmonicGenerator` and `VoiceRegistry` (a valid profile whose retained weights are all zero gives silence); (4) the TDD 17.1 signature with `sample_rate` per call, a mono `AudioBuffer`, list or tuple profiles, `ConfigurationError` for invalid profiles, and `SineOscillator`'s frequency, duration (600 s maximum) and sample-rate rules.  
**Applied:** Chuck added TDD 17.3, expanded TC-OSC-003/004/005 and TC-VOICE-004, added the at-least-one-positive rule to CD section 1 and VPC_Spec section 8, and updated the RTM (TC-OSC-003 to 005 mapped to HarmonicGenerator, SRS-SYN-005). Colin rewrote the harmonic test header and normalization helper, added a fundamental-level-invariance test, and added two all-zero profile cases to the voice-profile validation tests, which failed first. Carl implemented `svs/synthesis/harmonics.py` and the registry check. Ruff, Pyright, and 1473 tests pass on Python 3.14.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

# Grace Follow-up Review — HarmonicGenerator Contract and Test Changes

**Date:** 2026-12-09  
**Scope:** Current changes to `tests/unit/test_harmonic_generator.py`, `src/svs/synthesis/harmonics.py`, the HarmonicGenerator contract in TDD section 17.3, QA Test Plan TC-OSC-003/004/005 and TC-VOICE-004, VPC/CD profile validation, and RTM traceability.  
**Recommendation:** The prior contract decisions are resolved and reflected consistently in the tests and specifications. Request two final corrections for numeric robustness and API typing before treating the implementation contract as fully aligned. Review was static; tests were not run.

## Review

The changes address the previous review's four open items: normalization uses the sum of the whole profile; partials at or above Nyquist are omitted and a fundamental at/above Nyquist is rejected; all-zero input profiles are rejected at registry load and generator use while a valid profile with no retained positive weights yields silence; and the proposed API, validation rules, traceability, and TDD/QA text are now recorded. The added fundamental-level-invariance and all-zero profile tests exercise the key resolved cases.

## Findings and recommendations

1. **Finite harmonic weights can overflow during normalization.** The approved profile contract permits any finite non-negative weights and sets no upper bound. The implementation calculates `sum(weights)` directly and accumulates `weight * sin(...)` before dividing. A valid profile such as `[1e308, 1e308]` makes the divisor infinite and can overflow the numerator, yielding incorrect silence or non-finite samples. Normalize weights with a stable scale (for example, divide each by the maximum weight before summing and accumulating), or approve and enforce a finite upper bound. Add a regression showing that large finite weights produce the same output as their ordinary-scale ratio, while keeping the current profile-scale invariance cases.
2. **The type annotation is broader than runtime acceptance.** `generate()` annotates `harmonic_profile` as `Sequence[float]`, but `_validated_weights()` accepts only `list` or `tuple`. The test header and TDD section 17.3 specify list or tuple, while the original TDD section 17.1 still shows only `list[float]`. Align the Python annotation and both TDD signatures with the approved list-or-tuple contract, or intentionally support the full annotated `Sequence` at runtime.

## Recommendation

The test changes are a substantial improvement and the prior review findings can be closed. Before final acceptance, make normalization safe for all inputs allowed by the finite-weight contract and make the API annotation agree with runtime validation and TDD. Then run the HarmonicGenerator and voice-profile validation suites plus Ruff/Pyright.

**Entry recorded by:** Grace.

---

# Fix Note — HarmonicGenerator Follow-up Findings

**Date:** 2026-12-09  
**In response to:** Grace Follow-up Review — HarmonicGenerator Contract and Test Changes (findings 1 and 2)  
**Action:** Both fixes stay within the approved contract (profile-scale invariance, list-or-tuple profiles), so no new decision was needed.  
1. **Overflow:** Colin added regressions for huge finite weights (`1e100`, `1e200`, `1e308`), equal maximum weights `[1e308, 1e308]`, and mixed tiny and huge weights; the equal-maximum case failed first (the divisor overflowed to infinity and the output was silent). Carl now divides every weight by the largest weight before summing and accumulating, so no sum can exceed the profile length. Chuck added this to TDD 17.3.  
2. **Typing:** the `generate()` annotation is now `list[float] | tuple[float, ...]`, and TDD 17.1 shows the same signature (and the `AudioBuffer` return type).  
Ruff, format, and Pyright (0 errors) pass; 1478 tests pass on Python 3.14.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

## Grace Re-verification Addendum — HarmonicGenerator

**Date:** 2026-12-09  
**Scope:** Follow-up to Grace's HarmonicGenerator contract/test review; rechecked stable weight normalization, the list-or-tuple API contract, large-weight regression coverage, and validation/static checks.  
**Result:** The two findings from the prior review are resolved in the current working tree. HarmonicGenerator is accepted based on its focused suite; independent VoiceRegistry test verification remains incomplete in this environment.

## Verification

- The implementation scales weights by their maximum before summing and accumulating, avoiding overflow for very large finite weights while preserving ratios. Tests cover `[1e308, 1e308]`, mixed huge/tiny weights, and scaled profiles.
- `generate()` now annotates `harmonic_profile` as `list[float] | tuple[float, ...]`, matching runtime validation. TDD sections 17.1 and 17.3 specify the same accepted containers.
- Focused HarmonicGenerator suite: `.venv\\Scripts\\python.exe -m pytest -q tests/unit/test_harmonic_generator.py` — **176 passed**. Pytest emitted a cache-path warning; execution completed successfully.
- Ruff lint and format checks passed for the generator, registry, and both related test modules. Pyright reported **0 errors, 0 warnings, 0 informations** for those files.
- The combined HarmonicGenerator and voice-profile validation run collected and passed HarmonicGenerator tests, but voice-profile tests had **135 setup errors** before test execution because pytest could not use its temporary-directory fixtures in this environment. The new registry-level all-zero-profile regression therefore needs a rerun where pytest temp storage is accessible.

## Recommendation

Accept the HarmonicGenerator normalization and API-typing fixes. Re-run `tests/unit/test_voice_profile_validation.py` in an environment with working pytest temporary storage to independently confirm registry rejection of all-zero profiles; the generator's own all-zero and large-weight cases pass in the focused suite.

**Entry recorded by:** Grace.

---

# Grace Review — AdditiveVocalSynthesisEngine Tests

**Date:** 2026-12-09  
**Scope:** `tests/unit/test_additive_engine.py` reviewed against QA Test Plan TC-VOC-001 through TC-VOC-006, TDD sections 16, 47.1 and 49.1, SAD synthesis interfaces, SRS-SYN-001 through 005, SRS-MIDI-003, and RTM mappings.  
**Recommendation:** Request resolution of shared event contracts and explicit approval of the staged engine scope before implementation. Review was static; `svs.synthesis.base`, `svs.synthesis.additive`, and the referenced event models are not present, so tests were not run.

## Review

The proposed suite covers base-class behavior, harmonic-source integration, natural-note/Solfège mapping, pitch and duration, voice-profile effects, velocity scaling, determinism, and invalid inputs. Separating range validation into the caller is consistent with the TDD 47.1 sequence, which invokes `VoiceRangeValidator` before the synthesis engine. Resolving unknown IDs through `VoiceRegistry` rather than the engine also respects that boundary.

## Findings and recommendations

1. **Resolve the event-model dependency first.** These tests rely on `MusicalEvent` with normalized float velocity and `SingingEvent(musical_event, solfege, phonetics, voice_id)`. `tests/unit/test_event_models.py` explicitly says those models are provisional and conflict with the SRS/PRD `SingingEvent` shape (event ID, MIDI note, duration in milliseconds, integer velocity). Approve one shared event contract and its conversion boundary before baselining the engine tests; otherwise the engine interface and velocity tests rest on types that may change.
2. **Clarify phased scope versus full synthesis acceptance.** The test header says this engine only generates a harmonic source and excludes formants, envelope, vibrato, breathiness, and reverb. However, SRS-SYN-003 requires harmonic generation, formant processing, and envelope processing, SRS-SYN-004 requires sustained-vowel behavior, and TDD 16.2 lists those stages in the initial engine pipeline. Confirm whether this is an explicitly partial Phase 3 milestone. If so, label these tests as interim source-generation coverage and defer claiming full TC-VOC/SRS-SYN-003/004 acceptance until the formant and envelope integration tests exist; otherwise include the required stages now.
3. **Align module ownership and paths.** The proposed ABC is `svs.synthesis.base.VocalSynthesisEngine` and the implementation is `svs.synthesis.additive.AdditiveVocalSynthesisEngine`, while SAD/RTM refer to `vocal_engine.py` / `synthesis/vocal_engine.py` and TDD 45.4 uses another layout. Choose the approved module boundary and update TDD, SAD, RTM, and test imports together.
4. **Record velocity conversion and gain behavior.** The tests assume event velocity is already normalized to 0..1 and applies as a linear multiplier to every output sample (including zero-to-silence). SRS-MIDI-003 only requires MIDI velocity input and influence on amplitude; RTM records a MIDI 0..127 to normalized 0..1 conversion elsewhere. Confirm the boundary owns normalization and approve linear gain as this engine's behavior, then document it in TDD/QA. Do not conflate raw MIDI velocity with the engine's normalized event field.
5. **Approve provisional error and duration behavior.** The tests propose `SynthesisError` for wrong event/profile types and voice-ID mismatch, and no release tail before ADSR is implemented. They also expect over-600-second durations to fail at engine entry. Align these with the shared event validation and duration contract, and clarify whether the release-tail expectation is temporary until ADSR or a permanent engine contract.

## Recommendation

The integration and signal assertions are useful, including exact harmonic-amplitude checks and deterministic repeated calls. Hold implementation assignment until the event-model contract and partial-versus-complete engine scope are settled. Then reconcile module paths and record the normalized-velocity and error boundaries in the authoritative design and QA cases. Keep range validation in the caller as shown in TDD 47.1.

**Entry recorded by:** Grace.

---

# Owner Decision — AdditiveVocalSynthesisEngine Contract

**Date:** 2026-12-09  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved all five of Grace's AdditiveVocalSynthesisEngine recommendations: (1) the TDD 11.2/11.5 `MusicalEvent` and `SingingEvent` are the internal event contract, and the SRS/PRD `SingingEvent` shape is the external input shape, converted by adapters (velocity / 127, milliseconds / 1000); (2) Phase 3 is an explicitly interim milestone covering harmonic source generation only, so SRS-SYN-003 and SRS-SYN-004 are marked Partial until formant and envelope integration tests exist; (3) module paths follow TDD 45.4 (`svs/synthesis/base.py`, `additive.py`), with the SAD layout and RTM updated; (4) the engine takes normalized velocity and applies it as a linear gain, with the caller or adapter owning the MIDI conversion; (5) `SynthesisError` for wrong argument types and voice mismatch, the 600-second cap enforced through `HarmonicGenerator`, and "no release tail" is temporary until ADSR.  
**Applied:** Chuck added TDD 16.1.1, notes in SRS 15.2 and the PRD, the SAD layout and RTM path changes, Partial statuses for SRS-SYN-003/004, and interim-scope and error wording in QA section 11.3 and TC-VOC-005/006. Colin rewrote both test headers. Carl implemented `SynthesisError`, `MusicalEvent`, `SingingEvent`, `VocalSynthesisEngine` and `AdditiveVocalSynthesisEngine`. Ruff, Pyright, and 1583 tests pass on Python 3.14.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

# Grace Final Verification — AdditiveVocalSynthesisEngine

**Date:** 2026-12-09  
**Scope:** `src/svs/synthesis/base.py`, `src/svs/synthesis/additive.py`, the internal event models and `SynthesisError`, `tests/unit/test_additive_engine.py`, `tests/unit/test_event_models.py`, approved TDD section 16.1.1, QA Test Plan section 11.3, and RTM interim coverage.  
**Result:** Accepted for the approved Phase 3 harmonic-source scope. Focused tests and static checks pass. One QA traceability cleanup remains before the documentation can be considered fully consistent.

## Verification

- The approved internal `MusicalEvent` / `SingingEvent` contract and MIDI conversion boundary are documented and implemented. The engine accepts normalized velocity and applies it as linear gain; range checking remains the caller's responsibility.
- The engine returns a mono `AudioBuffer` from the voice's harmonic profile at the event pitch and duration. It checks event/profile types and voice-ID agreement; HarmonicGenerator enforces frequency, sample-rate, Nyquist, frame-count, and 600-second duration rules.
- The approved Phase 3 boundary is explicit: formants, ADSR, vibrato, breathiness, and reverb are deferred. RTM marks SRS-SYN-003/004 as partial pending those stages.
- `.venv\\Scripts\\python.exe -m pytest -q tests/unit/test_additive_engine.py tests/unit/test_event_models.py` — **105 passed**. Pytest emitted a cache-path warning; execution completed successfully.
- Ruff lint and format checks passed on the engine, event models, errors, and test modules. Pyright reported **0 errors, 0 warnings, 0 informations** on the implementation and tests.

## Finding

**QA test metadata overstates interim requirement coverage.** The introductory note in QA Test Plan section 11.3 says TC-VOC-001 through 006 do not establish SRS-SYN-003 or SRS-SYN-004, and the RTM marks both requirements partial. However, TC-VOC-001, TC-VOC-002, and TC-VOC-005 still list SRS-SYN-003/004 under “Requirement(s) Covered.” Change those rows to identify them as interim/partial or otherwise distinguish association from verified coverage. Also reconcile the stale `vocal_engine.py` entry in the TDD 45.4 file list with the approved `base.py` and `additive.py` paths.

## Recommendation

Accept the AdditiveVocalSynthesisEngine implementation and tests for Phase 3 harmonic-source generation. Keep SRS-SYN-003/004 marked partial until formant and envelope integration is implemented and verified; update the QA metadata and stale TDD file listing for consistent traceability. Full-project tests and hosted CI were not independently rerun.

**Entry recorded by:** Grace.

---

# Fix Note — AdditiveVocalSynthesisEngine Traceability

**Date:** 2026-12-09  
**In response to:** Grace Final Verification — AdditiveVocalSynthesisEngine (QA metadata and stale file listing)  
**Action:** Documentation only. Chuck changed the "Requirement(s) Covered" rows of TC-VOC-001, 002 and 005 to list SRS-SYN-003 and SRS-SYN-004 as "associated; interim, partial", and tightened the QA 11.3 interim note to say such cases are linked to the requirement but do not yet verify it. The stale `vocal_engine.py` entry was removed from the TDD 45.4 file list (`base.py`, `additive.py`, `oscillator.py` and `harmonics.py` remain). No code or tests changed.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

## Grace Re-verification Addendum — AdditiveVocalSynthesisEngine

**Date:** 2026-12-09  
**Scope:** Follow-up to Grace Final Verification — AdditiveVocalSynthesisEngine; rechecked QA interim traceability, the TDD 45.4 synthesis module list, focused tests, and static analysis.  
**Result:** Accepted for the approved Phase 3 harmonic-source scope. The prior documentation finding is resolved in the current working tree.

## Verification

- QA Test Plan section 11.3 now explains that SRS-SYN-003/004 are associated but not verified by interim TC-VOC cases; TC-VOC-001, 002, and 005 label them “associated; interim, partial.” The RTM continues to report both requirements as Partial pending formant and envelope integration.
- The TDD 45.4 file list now names `base.py` and `additive.py` and no longer includes the stale `vocal_engine.py` entry. This matches the implemented module paths.
- Focused engine and event-model suites: `.venv\\Scripts\\python.exe -m pytest -q tests/unit/test_additive_engine.py tests/unit/test_event_models.py` — **105 passed**. Pytest emitted a cache-path warning; execution completed successfully.
- Ruff lint and format checks passed for the engine, event models, errors, and test modules. Pyright reported **0 errors, 0 warnings, 0 informations** for the implementation and tests.

## Recommendation

Accept AdditiveVocalSynthesisEngine for Phase 3 harmonic-source generation. The prior QA traceability and TDD module-list findings are closed. SRS-SYN-003/004 correctly remain partial until formant and ADSR integration is implemented and tested. Full-project tests and hosted CI were not independently rerun.

**Entry recorded by:** Grace.

---

# Grace Review — FormantProcessor Tests

**Date:** 2026-12-09  
**Scope:** `tests/unit/test_formant_processor.py` reviewed against QA Test Plan TC-FORM-001/002/003, TDD section 18, TSD section 22, SAD formant architecture, VPC Specification formant data, Canonical Definitions section 4, and SRS-SYN-003.  
**Recommendation:** Request approval of the filter and signal-level contract before implementation. Review was static; `svs.dsp.formants` is not present, so tests were not run.

## Review

The proposed tests provide broad coverage of response peaks for all configured vowels, voice-specific overrides, spectral differentiation, input scaling, silence, determinism, no cross-call state, input preservation, common sample rates, Nyquist handling, and invalid inputs. Impulse-response analysis and a separate harmonic-source check give useful automated evidence that the configured resonances affect both the filter response and a source signal.

## Findings and recommendations

1. **Approve the filter model and gain contract.** TDD 18 specifies the input/output concept and profile formant frequencies, but not the proposed cascade of three second-order resonators, fixed bandwidths (80/100/120 Hz), or unity peak-gain normalization. These choices determine the sound and absolute output level. Tim should approve the filter structure, bandwidth policy, and gain normalization, or direct the tests toward a different contract; then record the decision in TDD and QA. The far-above-formant attenuation threshold (`< 0.1` of peak) should be tied to that approved response design.
2. **Approve Nyquist and error behavior.** The tests propose omitting F2/F3 at or above Nyquist while raising `AudioError` when F1 is at or above Nyquist. TDD 18 does not define this rule or the exception contract. Approve the distinction and its exact boundary, and record how a formant set with F1 below Nyquist but F2/F3 omitted should behave.
3. **Keep automated spectral coverage distinct from listening acceptance.** TC-FORM-002 requires a listening evaluation that can identify vowel differences. The tests quantify impulse-response separation and processed-signal differences, but do not conduct or report a listening evaluation. Retain these as automated evidence and keep the manual listening check explicit; spectral separation alone does not verify perceptual vowel quality.
4. **Clarify response-peak tolerance.** `PEAK_TOLERANCE = 0.08` allows each measured maximum to differ by 8% from the configured center, but neither TDD nor QA defines that threshold. Approve/document the tolerance and local-maximum method so it is reproducible and does not become an accidental filter-accuracy requirement.
5. **Align the proposed API and validation contract.** The test header proposes `svs.dsp.formants.FormantProcessor.process(samples, vowel, voice_profile, sample_rate) -> AudioBuffer`, selected-vowel-only profile validation, stateless zero-initial-condition processing, fixed input length without an appended ring-out, and specific exception types. Confirm these details in TDD/QA before implementation. In particular, the tests intentionally permit an invalid formant entry for a different vowel; make clear that this component validates only the selected vowel and relies on `VoiceRegistry` for whole-profile validation.

## Recommendation

The suite is a strong starting point for deterministic DSP tests, particularly its response-peak, voice-override, linearity, and Nyquist cases. Hold implementation assignment until the filter/gain and Nyquist/error decisions are approved and documented. Keep TC-FORM-002's manual listening evaluation as a separate acceptance activity alongside these spectral tests.

**Entry recorded by:** Grace.

---

# Owner Decision — FormantProcessor Contract

**Date:** 2026-12-09  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved all five of Grace's FormantProcessor recommendations: (1) a cascade of three second-order resonators with fixed 80, 100 and 120 Hz bandwidths, scaled to unity peak gain; (2) formants at or above Nyquist are omitted (the remaining resonators apply, with gain computed over those used), and `AudioError` is raised only when F1 is at or above Nyquist; (3) TC-FORM-002's listening evaluation stays a separate manual acceptance activity, with the automated spectral tests as evidence only; (4) the 8 percent peak tolerance and local-maximum method are recorded as a QA test-analysis tolerance, not a filter-accuracy requirement; (5) the API `process(samples, vowel, voice_profile, sample_rate) -> AudioBuffer` (same length as the input, no ring-out, stateless, only the selected vowel validated).  
**Applied:** Chuck added TDD 18.4, the QA 7.3 tolerance row and expanded TC-FORM-001/002/003 expected results, and updated the RTM (SRS-SYN-003 note and SRS-SYN-005 now includes TC-FORM-001). Colin rewrote the test header. Carl implemented `svs/dsp/formants.py` (NumPy only, no new dependency). Ruff, Pyright, and 1693 tests pass on Python 3.14. SRS-SYN-003 stays Partial: the processor is not yet integrated into the synthesis engine, the envelope is pending, and the TC-FORM-002 listening evaluation has not been performed.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

---

# Grace Final Verification — FormantProcessor

**Date:** 2026-12-09  
**Scope:** `src/svs/dsp/formants.py`, `tests/unit/test_formant_processor.py`, approved TDD section 18.4, QA Test Plan TC-FORM-001/002/003 and section 7.3, and RTM formant coverage.  
**Result:** Accepted for the standalone FormantProcessor contract. Focused tests and static checks pass. Synthesis-engine integration and manual listening acceptance remain outside this component verification.

## Verification

- The implementation matches the approved API and uses the selected voice profile's F1/F2/F3 values, fixed 80/100/120 Hz resonators, unity peak-gain normalization, and the approved Nyquist rules. It validates only the selected vowel, returns a same-length mono AudioBuffer, uses zero initial conditions, and does not retain state between calls.
- Tests cover formant response peaks, unity gain, high-frequency roll-off, voice-specific and scaled formants, pairwise spectral differences and ordering, pitch-independent response, linearity, silence, deterministic behavior, state isolation, input preservation, Nyquist handling, and invalid inputs.
- `.venv\\Scripts\\python.exe -m pytest -q tests/unit/test_formant_processor.py` — **110 passed**. Pytest emitted a cache-path warning; test execution completed successfully.
- Ruff lint and format checks passed for the implementation and test module. Pyright reported **0 errors, 0 warnings, 0 informations** for both files.

## Remaining acceptance scope

- The processor is not yet integrated into `AdditiveVocalSynthesisEngine`; RTM correctly keeps SRS-SYN-003 partial pending integration and envelope processing.
- TC-FORM-002's manual listening evaluation has not been performed. The automated spectral tests do not close that acceptance activity.

## Recommendation

Accept FormantProcessor as a standalone DSP component against the approved contract. Do not treat the broader voice-like timbre requirement as fully verified until formant and envelope integration is tested and the TC-FORM-002 listening evaluation is performed and recorded. Full-project tests and hosted CI were not independently rerun.

**Entry recorded by:** Grace.

# Grace Review - EnvelopeGenerator Tests

**Date:** 2026-12-09
**Scope:** `tests/unit/test_envelope_generator.py` reviewed statically against QA Test Plan TC-ADSR-001 to 006, TDD section 19, SAD section 18.1, VPC Specification section 3.1, and SRS-EXP-001/SRS-SYN-004. The module documents a RED state because `svs.dsp.envelope` is not present; tests were not run.

## Review

The suite is broad and organized around the ADSR lifecycle. It covers output representation, duration/rate sizing, attack/decay/sustain/release behavior, zero-valued boundaries, invalid values, overlong segments, shipped voice profiles, determinism, and state isolation. It also distinguishes standalone envelope generation from later audio application and synthesis-engine integration, which is appropriate for this component scope.

## Findings and recommendations

1. **Approve and document the proposed envelope semantics before implementation.** The tests prescribe linear curves; sample times at `i / sample_rate`; an endpoint at `(frames - 1) / sample_rate`; a release contained within total duration and ending at zero; zero-release ending at sustain; and proportional scaling when attack + decay + release exceed the available time. TDD 19.2-19.3 and SAD 18.1 currently do not specify these details (TDD allows either adjustment or rejection). These choices are internally coherent and tested against an independent reference formula, but affect note timing and sound. Tim should approve the choices and Chuck should record them in TDD/QA before Carl implements them.
2. **Confirm the proposed API and validation/error contract.** The tests require a read-only 1-D `float64` NumPy array, at least two frames, half-up frame rounding, a 600-second duration cap, `InvalidDurationError` for duration failures, `AudioError` for sample-rate failures, and `ConfigurationError` for invalid ADSR parameters. The cited design documents currently give only basic positivity/range rules and do not establish these return-type, cap, rounding, or exception details. Document the exact sample-rate domain and error mapping as part of the approval; otherwise the tests risk establishing unreviewed interface policy.
3. **Preserve the boundary and regression coverage.** Zero attack/decay/release, sustain endpoints, segments longer than a note, one-sample/under-two-frame outcomes, and the exact maximum duration are valuable edge cases. The 600-second acceptance case allocates about 4.8 million samples at 8 kHz; retain it if that upper bound is approved, and avoid duplicating large allocations unnecessarily.
4. **Keep component and system claims separate.** These tests generate a control curve only; they do not apply it to synthesized audio or demonstrate SRS-SYN-004's sustained-vowel behavior. Keep SRS-SYN-004 partial until ADSR is integrated into the synthesis engine and the integration behavior is tested. Any listening acceptance should remain separately identified in QA.

## Recommendation

Accept the suite as a strong proposed standalone ADSR test design, conditional on owner approval and documentation of the curve, timing, overlong-segment, output, and validation contracts above. Do not treat SRS-SYN-004 as verified by this module alone. Review was static; no tests or implementation checks were run.

**Entry recorded by:** Grace.

---

# Owner Decision — EnvelopeGenerator Contract

**Date:** 2026-12-09  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved all four of Grace's EnvelopeGenerator recommendations: (1) the envelope semantics as tested: linear segments, sample times `i / sample_rate`, the envelope ending at the last sample's time, the release contained in the total duration and ending at exactly zero, zero release ending at the sustain level, and proportional scaling (not rejection) of segments longer than the note; (2) the API and error contract: a read-only 1-D float64 gain array, at least 2 frames, half-up rounding, a 600-second cap, `InvalidDurationError`, `AudioError` (any positive integer is a valid sample rate) and `ConfigurationError`; (3) the boundary and regression coverage kept as is; (4) the tests verify the standalone control curve only, so SRS-SYN-004 stays Partial until the envelope is integrated into the synthesis engine.  
**Applied:** Chuck added TDD 19.4, a QA 11.5 scope note and expanded TC-ADSR-001/002/004/005 expected results, and updated the RTM (invalid ADSR values now map to `ConfigurationError`; TC-ADSR cases map to the standalone `EnvelopeGenerator`). Colin rewrote the test header. Carl implemented `svs/dsp/envelope.py`. Ruff, Pyright, and 1817 tests pass on Python 3.14. Because the envelope's duration includes the release, a note's buffer will not grow by a release tail when the envelope is integrated; the TC-VOC-005 release-tail wording will be revisited then.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

# Grace Final Verification - EnvelopeGenerator

**Date:** 2026-12-09
**Scope:** Static final review of `src/svs/dsp/envelope.py`, `tests/unit/test_envelope_generator.py`, approved TDD 19.4, QA TC-ADSR-001 to 006, and the RTM updates. Tests were not rerun in this review.

## Verification

- The implementation follows the approved standalone API and generates a stateless, read-only float64 gain curve. Frame rounding, sample-time convention, linear ADSR phases, zero-duration phase behavior, release endpoint, proportional scaling, duration cap, and ADSR parameter error mapping match TDD 19.4.
- The tests cover the approved formula and phase behavior, boundary and invalid values, oversized ADSR phases, shipped voice profiles, determinism, and state isolation. The test header and QA section correctly scope this as control-curve testing only. RTM now maps TC-ADSR cases to the standalone EnvelopeGenerator and keeps engine integration separate.
- The owner decision records Ruff, Pyright, and 1817 tests passing after implementation. I relied on that recorded evidence; I did not independently rerun those checks.

## Finding

The approved sample-rate contract says every positive integer is valid, but the implementation calculates `seconds * sample_rate` using floating-point conversion and allocates one NumPy value per resulting frame. A sufficiently large positive integer can therefore raise an incidental `OverflowError` during frame calculation, or request an impractically large allocation and fail with `MemoryError`. The current tests cover malformed and non-positive rates, but not this positive-integer extreme. This means the implementation does not safely uphold the unbounded positive-integer contract for all accepted inputs.

Resolve the contract before calling verification complete: define and document a practical maximum sample rate or maximum frame count with a controlled `AudioError`/`InvalidDurationError`, and add boundary coverage; alternatively, define a resource policy that safely rejects unrepresentable frame counts before allocation. Update TDD 19.4 and QA accordingly. Do not silently narrow the approved rule in implementation alone.

## Recommendation

The implementation and suite are otherwise consistent with the approved standalone ADSR contract. Hold final acceptance pending the sample-rate/frame-count resource-bound decision and corresponding regression coverage. SRS-SYN-004 remains partial until the envelope is applied in synthesis-engine integration tests.

**Entry recorded by:** Grace.

---

# Owner Decision and Fix Note — Maximum Sample Rate

**Date:** 2026-12-09  
**Decided by:** Tim Fuller, Product Owner  
**In response to:** Grace Final Verification — EnvelopeGenerator (unbounded sample rate)  
**Decision:** Approved a project-wide maximum sample rate of 192,000 Hz (valid range 1 to 192,000), enforced with `AudioError` in all five components that accept a sample rate: `AudioBuffer`, `SineOscillator`, `HarmonicGenerator`, `FormantProcessor` and `EnvelopeGenerator` (the synthesis engine inherits it through `HarmonicGenerator`). With the 600-second duration cap this bounds one event at about 115 million frames; very long events at very high rates should be rendered in segments. Grace's finding applied beyond the envelope: before this change, a huge rate could raise an incidental `OverflowError` or `MemoryError` in all five.  
**Applied:** Chuck recorded the rule in CD section 8 (which wins on conflicts), QA 7.3, and TDD 19.4, 18.4, 17.3, 30.1.1 and 45.4.1, replacing the earlier "any positive integer" wording in 19.4. Colin added boundary tests to each component's suite (192,000 accepted; 192,001, 384,000, 10^9 and 10^30 rejected; also through the engine), 23 of which failed first, and updated the affected test headers. Carl added `svs/audio/limits.py` (`MAX_SAMPLE_RATE`) and the check in the five components. Ruff, Pyright, and 1846 tests pass on Python 3.14.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

# Grace Re-verification - EnvelopeGenerator

**Date:** 2026-12-09
**Scope:** Rechecked the sample-rate finding from Grace Final Verification against `src/svs/dsp/envelope.py`, `tests/unit/test_envelope_generator.py`, CD section 8, TDD 19.4, QA TC-ADSR-005, and the Owner Decision and Fix Note for Maximum Sample Rate. Static review only; tests were not rerun.

## Verification

- The implementation now uses the shared `MAX_SAMPLE_RATE` limit and rejects booleans, non-integers, values below 1, and values above 192,000 with `AudioError`. This matches the revised project-wide contract and avoids the previous unbounded-rate overflow path.
- Tests now cover acceptance at 192,000 Hz and rejection above the limit, including very large integers. The existing ADSR tests continue to cover the curve and validation contract. The decision note reports Ruff, Pyright, and 1846 tests passing after the change; I relied on that recorded evidence.
- SRS-SYN-004 remains partial: the component generates a standalone control curve and is not yet integrated into the synthesis engine.

## Remaining resource-bound issue

The rate cap does not guarantee the memory behavior claimed in TDD 19.4. At the approved maximum duration (600 seconds) and maximum sample rate (192,000 Hz), the call requests 115,200,000 frames. The implementation constructs multiple full-length arrays (`time`, `level`, and masks/intermediates), so peak memory can substantially exceed the roughly 0.9 GB required by one float64 output array. This call can still exhaust memory. CD section 8 acknowledges the frame count and says very long, high-rate events should be rendered in segments, but `EnvelopeGenerator.generate()` has no segmentation or maximum-frame guard. TDD 19.4's statement that the rate cap prevents memory exhaustion is therefore too strong.

Define a maximum frame count or memory budget and reject larger requests with a documented controlled error before allocating arrays, or provide a chunked envelope API and update the relevant contracts and tests. The current sample-rate boundary tests do not exercise the combined duration/rate resource boundary.

## Recommendation

The previous unbounded sample-rate finding is resolved, and the implementation matches the new 1-192,000 Hz rate rule. Hold full resource-safety acceptance pending a documented frame/memory policy and corresponding boundary coverage. The 600-second duration case at 8 kHz remains covered according to the earlier decision note; this review did not rerun it.

**Entry recorded by:** Grace.

---

# Owner Decision and Fix Note — Maximum Frame Count

**Date:** 2026-12-09  
**Decided by:** Tim Fuller, Product Owner  
**In response to:** Grace Re-verification — EnvelopeGenerator (resource-bound issue)  
**Decision:** Approved a maximum of 2^25 (33,554,432) frames per event or buffer, enforced on all five components before any allocation: `SineOscillator`, `HarmonicGenerator` and `EnvelopeGenerator` raise `InvalidDurationError` (the synthesis engine inherits this through `HarmonicGenerator`), and `AudioBuffer` and `FormantProcessor`, which receive an existing array, raise `AudioError`. Grace was right that the sample-rate cap alone does not bound memory: 600 seconds at 192 kHz is 115 million frames, and the generators hold several full-length arrays at peak. The earlier TDD 19.4 and CD 8 statements that the rate cap prevents memory exhaustion were corrected.  
**Applied:** Chuck rewrote the CD section 8 wording (the 600-second cap is still met in full up to 48 kHz; about 349 seconds at 96 kHz and 175 seconds at 192 kHz; one array is about 270 MB and the generators peak at a small multiple), and updated QA 7.3 and TDD 30.1.1, 45.4.1, 17.3, 18.4 and 19.4. Colin added tests to each suite: real over-limit requests rejected (including 600 seconds at 192 kHz), broadcast-view arrays checked before any copy, and an inclusive-boundary check per component using a lowered module limit (17 of these failed first). Carl added `MAX_FRAMES` to `svs/audio/limits.py` and the checks, which in `AudioBuffer` and `FormantProcessor` run before the array is copied. Ruff, Pyright, and 1863 tests pass on Python 3.14.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

# Grace Re-verification - EnvelopeGenerator Maximum Frame Count

**Date:** 2026-12-09
**Scope:** Rechecked the maximum-frame finding against `src/svs/dsp/envelope.py`, `src/svs/audio/limits.py`, `tests/unit/test_envelope_generator.py`, CD section 8, TDD 19.4, QA section 7.3/TC-ADSR-005, and the Owner Decision and Fix Note for Maximum Frame Count. Static review only; tests were not rerun.

## Verification

- `MAX_FRAMES` is centrally defined as `2**25` (33,554,432). `EnvelopeGenerator.generate()` validates duration and sample rate, calculates the frame count, and raises `InvalidDurationError` when the count exceeds the limit before constructing `time`, `level`, or any NumPy masks. This closes the prior oversized-allocation path for the envelope generator.
- Tests cover over-limit requests at 192 kHz and 600 seconds, at 192 kHz and 175 seconds, and at 96 kHz and 350 seconds. The inclusive-boundary test lowers the module limit to 100 frames and verifies 100 is accepted while 101 is rejected. The shared decision note reports 1863 tests, Ruff, and Pyright passing after the change; I relied on that recorded evidence and did not rerun those checks.
- CD section 8 and TDD 19.4 now distinguish the sample-rate limit from the frame-count limit, state the controlled error behavior, and describe the bounded peak memory. QA records the cross-component limit. The prior statement that a sample-rate cap alone prevented memory exhaustion has been corrected.
- The envelope remains a standalone control curve. SRS-SYN-004 remains partial pending synthesis-engine integration and integration testing.

## Recommendation

Accept EnvelopeGenerator against the approved standalone contract, including the 2^25-frame ceiling. The prior maximum-frame/resource-bound finding is resolved for this component. Re-verification was static; the test and static-check results cited above come from the coordination record, not an independent run in this review.

**Entry recorded by:** Grace.

# Grace Review - VibratoProcessor Tests

**Date:** 2026-12-09
**Scope:** Static review of `tests/unit/test_vibrato_processor.py` against QA Test Plan TC-VIB-001 to 005, TDD section 20, SAD section 18.2, SRS-EXP-002, VPC Specification sections 3.1 and 8, and Canonical Definitions sections 1 and 8. `svs.dsp.vibrato` is not present, so the test module documents a RED state and was not run.

## Review

The proposed suite gives useful formula-level coverage for a stateless frequency curve: output shape and read-only behavior, half-up frame counts, absolute and delayed modulation, disabled/zero-depth behavior, rate and depth measurements, continuity, shipped voice profiles, parameter validation, Nyquist handling, maximum sample rate, and maximum frame count. The test header also appropriately separates curve generation from later oscillator integration.

## Findings and recommendations

1. **Approve and document the API and curve contract before implementation.** TDD 20.3 currently lists only five positional parameters and says the result may be supplied to an oscillator. The tests add `delay_seconds=0.0` and `enabled=True`, a read-only 1-D float64 frequency array, sample times `i / sample_rate`, half-up sizing, statelessness, and exact behavior for a delay longer than the event. Confirm and record these in TDD/QA, including that delay means no modulation before the delay and phase-zero sinusoidal modulation starting at the delay, without a fade-in. QA TC-VIB-004 currently allows modulation to be "absent or reduced," which is looser than the test contract; make the approved expected result precise.
2. **Resolve the vibrato depth bound consistently across authoritative documents.** The tests require `0 <= depth < 1`; the header says this needs approval and application to voice-profile loading. CD section 1 and VPC section 3.1 currently say only `depth >= 0`, and `test_voice_profile_validation.py` still marks depth-under-one as RED/pending approval even though a nearby case comment says Approved 2026-12-09. Treat this as a documentation/status inconsistency: verify the recorded approval, then update the canonical/VPC constraints, test header, and registry behavior together. The proposed rationale is sound: depth at or above 1 can drive instantaneous frequency to zero or below.
3. **Approve Nyquist and error semantics.** The tests reject a curve if `base_frequency * (1 + depth)` reaches or exceeds Nyquist, use `AudioError` for this and invalid sample rates, `InvalidNoteError` for invalid base frequency, and `ConfigurationError` for vibrato parameter failures. TDD 20 does not define these rules. Approve/document the limits and exception mapping. Also add an exact-equality Nyquist case: current "reaching Nyquist" examples actually exceed Nyquist, while the stated contract rejects equality as well as values above it.
4. **Fix the RTM exception mismatch.** TC-VIB-005 tests expect `ConfigurationError` for invalid rate/depth/delay/enabled values, while the RTM error mapping currently lists `ValidationError` for invalid vibrato depth. Align the RTM with the approved exception contract and make sure all invalid vibrato fields, not only depth, use the intended error type.
5. **Retain the resource-bound cases and add safe-duration acceptance.** The tests correctly cover maximum sample rate and over-limit frame counts, including a lowered-limit inclusive boundary without allocating the real maximum. Add an exact 600-second acceptance case at a sample rate whose resulting frame count stays within `MAX_FRAMES`; current duration tests reject values above 600 seconds but do not appear to verify the allowed duration boundary for this component.
6. **Keep standalone and integration claims distinct.** The suite validates a frequency control curve, not a phase-accumulating oscillator or audible vibrato. Keep oscillator consumption and perceptual quality as later integration/acceptance work; automated curve tests alone do not establish audible vibrato quality.

## Recommendation

Accept the test suite as a strong proposed component test design, conditional on owner confirmation and documentation of the API, delay/enable behavior, depth upper bound, Nyquist rule, and error mapping. Correct the RTM mismatch and the voice-profile depth-bound status before implementation. Keep oscillator integration and any listening assessment separate from this unit-level verification. Review was static; no tests or implementation checks were run.

**Entry recorded by:** Grace.

---

# Owner Decision — VibratoProcessor Contract

**Date:** 2026-12-09  
**Decided by:** Tim Fuller, Product Owner  
**Decision:** Approved all six of Grace's VibratoProcessor recommendations: (1) the API and curve contract: `generate_frequency_curve(base_frequency, duration_seconds, rate_hz, depth, sample_rate, delay_seconds=0.0, enabled=True)` returning a read-only float64 frequency array, stateless, half-up sizing, and delay meaning exactly the base frequency before the delay then phase-zero modulation with no fade-in (QA TC-VIB-004 tightened from "absent or reduced"); (2) `0 <= depth < 1`, applied to voice-profile loading and to CD section 1 and VPC sections 3.1 and 8; (3) a curve whose highest frequency reaches Nyquist (equality included) raises `AudioError`, with `InvalidNoteError`, `InvalidDurationError`, `AudioError` and `ConfigurationError` mapped as tested; (4) the RTM exception mapping corrected from `ValidationError` to `ConfigurationError` for all invalid vibrato parameters; (5) the resource-bound cases kept, with exact-Nyquist and exact-600-second acceptance tests added; (6) the tests verify the standalone frequency curve only, so SRS-EXP-002 is Partial until an oscillator consumes the curve and a listening evaluation is performed.  
**Applied:** Chuck added TDD 20.4, expanded QA 11.6 and TC-VIB-001 to 005, updated CD 1, VPC 3.1 and 8, and the RTM (SRS-EXP-002 now Partial). Colin rewrote the test headers (and corrected a comment that had called the depth bound approved before it was). Carl implemented `svs/dsp/vibrato.py` and the registry check `vibrato.depth < 1`. Ruff, Pyright, and 2007 tests pass on Python 3.14.  
**Entry recorded by:** Claude Code, at Tim Fuller's direction.

# Grace Verification - VibratoProcessor

**Date:** 2026-12-09
**Scope:** Static verification of `src/svs/dsp/vibrato.py`, `tests/unit/test_vibrato_processor.py`, the approved TDD 20.4 contract, QA TC-VIB-001 to 005, CD/VPC depth constraints, RTM error mapping, and the owner decision recorded above. Tests were not rerun.

## Verification

- The API, output type, frame rounding, delay and disabled behavior, statelessness, and standalone-curve scope match the approved contract. Invalid parameters use the documented exception classes; the curve's peak frequency is rejected at or above Nyquist; maximum sample rate and frame count are checked before array allocation.
- The suite now includes exact-Nyquist rejection, a safe 600-second acceptance case, maximum-frame boundary cases, disabled-parameter validation, delay continuity, profile-based curves, determinism, and state isolation. The depth bound is now in CD/VPC and enforced by `VoiceRegistry`; QA specifies the exact delay behavior; RTM maps invalid vibrato parameters to `ConfigurationError`. The owner decision reports Ruff, Pyright, and 2007 tests passing after implementation. I relied on that recorded evidence and did not rerun the checks.
- SRS-EXP-002 remains partial in RTM because no oscillator consumes this frequency curve yet and listening acceptance is pending.

## Finding: unbounded finite modulation rate

The implementation accepts any finite positive `rate_hz`, as specified by TDD 20.4, but directly calculates `2 * pi * rate_hz * (time - delay)` before calling `sin`. For sufficiently large but finite rates (for example, near `1e308`), the phase multiplication can overflow to infinity; at the first sample, infinity multiplied by zero can become NaN. The method can then return a curve containing NaNs even though all inputs are finite. The test suite rejects non-finite and non-positive rates, but does not cover very large finite rates or define an upper bound. Rates above the sample-rate Nyquist limit would also be undersampled as a modulation signal.

Define a maximum vibrato rate, preferably tied to the sample rate's representable modulation bandwidth, and reject out-of-range values with the approved parameter error; or use a numerically safe phase-reduction method and specify the aliasing policy. Add boundary tests for the selected rule and verify finite output for the largest accepted rate before marking the numerical contract complete.

## Recommendation

The implementation and tests match the approved contract for ordinary vibrato rates, and the prior API, depth, Nyquist-equality, error-mapping, and duration-boundary findings are resolved. Hold complete verification pending a defined upper bound or safe behavior for extreme finite `rate_hz`. Keep SRS-EXP-002 partial until oscillator integration and listening acceptance are completed. This review was static; the passing checks cited above are from the owner decision record, not an independent run.

**Entry recorded by:** Grace.

---

# Owner Decision — VibratoProcessor Rate Bound

**Date:** 2026-12-09
**Responds to:** Grace Verification - VibratoProcessor (unbounded finite `rate_hz`).

**Decision (approved by Tim):** `rate_hz` must satisfy `0 < rate_hz < sample_rate / 2`. A rate at or above that limit raises `ConfigurationError`, including when vibrato is disabled. The bound keeps the phase finite, so no accepted rate can produce inf or NaN.

**Changes:**
- Chuck: TDD 20.4 (new Rate rule and error list) and QA TC-VIB-005.
- Colin: new tests for rejection at, above and far above the limit (including 1e300 and 1.7e308) at 8,000, 44,100 and 192,000 Hz with vibrato enabled and disabled; a finite-output test at the largest accepted rate (`nextafter(nyquist, 0)`); a test that the bound scales with the sample rate. One existing test used rate 5 Hz at a 4 Hz sample rate and now passes `rate_hz=1.0`.
- Carl: rate check added to `VibratoProcessor.generate_frequency_curve` after the rate finiteness check, before any allocation.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 2014 tests pass (Python 3.14).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Re-verification - VibratoProcessor Rate Bound

**Date:** 2026-12-09
**Scope:** Rechecked the extreme finite-rate finding against `src/svs/dsp/vibrato.py`, `tests/unit/test_vibrato_processor.py`, approved TDD 20.4, QA TC-VIB-005, and the Owner Decision for VibratoProcessor Rate Bound. Static review only; tests were not rerun.

## Verification

- The processor rejects `rate_hz <= 0` or non-finite values as `ConfigurationError`, then rejects `rate_hz >= sample_rate / 2` with the same error before frame allocation or phase calculation. Because sample rates are capped at 192,000 Hz, every accepted rate is below 96,000 Hz; with the 600-second duration limit this keeps the phase calculation finite. The rule is enforced even when vibrato is disabled, as approved.
- Tests cover rate values at, above, and far above the modulation Nyquist limit (including `1e300` and `1.7e308`) for 8,000, 44,100, and 192,000 Hz with vibrato both enabled and disabled. They also check finite output at `nextafter(sample_rate / 2, 0)`, the sample-rate-dependent boundary, and rate-bound scaling. The owner decision reports Ruff and format checks clean, Pyright with zero errors, and 2014 tests passing; I relied on that recorded evidence and did not rerun the checks.
- The prior API, depth, Nyquist, error-mapping, duration, frame-count, and extreme-rate findings are documented as resolved. SRS-EXP-002 remains partial because oscillator consumption and listening acceptance are still pending.

## Recommendation

Accept VibratoProcessor against the approved standalone frequency-curve contract, including the sample-rate-relative rate bound. The extreme finite-rate overflow and undersampled-LFO cases are addressed by the bound and regression coverage. Verification was static; the reported test and static-check results were not independently reproduced in this review.

**Entry recorded by:** Grace.

---

# Owner Request — Future SBC and Embedded Deployment (Documentation)

**Date:** 2026-12-10
**Requested by:** Tim. Documentation only; no code or tests changed.

**Request:** Add a future enhancement to the PRD and the other planning documents for a version of SVS deployable to single-board computers such as the Raspberry Pi Zero 2 W, Radxa Zero 3W, MangoPi MQ-Pro and Arduino Nano ESP32.

**Chuck — changes (all Future, post-MVP, nothing approved):**
- PRD: new §37.6, a Requirements Summary row, and a pointer from §9.2 (Embedded Device Firmware and Physical Hardware Production stay out of scope).
- SRS: FR-FUTURE-009 and FR-FUTURE-010 with candidate requirements SRS-EMB-001 to SRS-EMB-008.
- SAD: §32.4, §39.5 and a risk row. TSD: "TSD 5.x". TDD: §53.1.
- QA plan: §26.7, with reserved IDs TC-EMB-001 to TC-EMB-006 (not written). QMP: §111 subsection.
- RTM: two future-traceability rows and a "Phase 9" note.
- CD: one line stating the sample-rate and frame-count limits are desktop maximums, which a deployment profile may lower but never raise.

**Scoping notes for review:**
- Targets are split into Class A (Linux SBCs: Pi Zero 2 W, Radxa Zero 3W, MangoPi MQ-Pro; same Python package) and Class B (Arduino Nano ESP32). Class B has no Linux, CPython or NumPy, so it needs a separate firmware port and a feasibility study first. Class A should come first.
- MangoPi MQ-Pro is RISC-V, so NumPy availability needs per-board verification.
- Board specifications are marked indicative and to be verified. No RAM or CPU figures are stated for the Nano ESP32.
- At the desktop 2^25 frame limit, one float64 array is about 270 MB, so a 512 MB board needs lower, configurable limits. float32 would need its own tolerance.
- Success criteria (supported boards, polyphony, render-time targets) are undefined.

**Grace — review requested:** please check the SBC/embedded additions for consistency with CD, the real-time scope, and RTM Rule 4 (future requirements stay explicit and are not counted as implemented).

**Evidence:** 2014 tests still pass (Python 3.14); no source files changed.

**Entry recorded by:** Claude (Owner Request).

# Grace Review - Future SBC and Embedded Deployment Documentation

**Date:** 2026-12-10
**Scope:** Review of the new future-deployment material in PRD 37.6 and its summary; SRS FR-FUTURE-009/010 and SRS-EMB-001 to 008; SAD 32.4/39.5; TSD 5.x; TDD 53.1; QA 26.7; QMP; RTM Phase 9 and future-capability mapping; and CD deployment-limit guidance. No code or tests were changed or run.

## Review

The additions establish a sensible planning boundary: Linux SBCs (Class A) are a possible same-Python-package target, while the Arduino Nano ESP32 (Class B) is treated as a separate, reduced-feature firmware effort with feasibility work first. The material consistently marks these ideas as Future/post-MVP and candidate/not approved; the RTM explicitly says they are not implemented or approved, consistent with Rule 4. The resource, NumPy/RISC-V, audio-backend, float32, thermal and sustained-load risks are acknowledged rather than presented as solved. Manufacturer information supports the broad target descriptions (Pi Zero 2 W has 512 MB RAM; Radxa ZERO 3W uses an RK3566 Arm processor; MangoPi MQ-Pro uses a Linux-capable RISC-V D1; Nano ESP32 is an ESP32-S3 microcontroller), while the documents appropriately say board/software details require per-board verification.

## Findings and recommendations

1. **Correct two broken or misleading section references.** PRD 37.6 says real-time scope is in section 37.3, but that is Advanced Performance; the 50 ms real-time latency is in PRD FR-020/section 26 and SRS-PERF-003. Point the sentence to those sources. TDD 53.1 says sections 20.1 to 20.4 cover formants, envelope and vibrato; in TDD, sections 18, 19 and 20 are the respective formant, ADSR and vibrato designs. Reference the approved component contracts (17.3, 18.4, 19.4 and 20.4) accurately.
2. **Make the future requirement source IDs unambiguous in RTM.** RTM Phase 9 and its matrix cite `FR-FUTURE-009/010`, but those headings are in SRS; the PRD addition has no matching FR identifiers, while the RTM normally labels product requirements `PRD-FR-*`. Label these as SRS IDs or add and map corresponding PRD IDs, keeping every item visibly candidate/not approved.
3. **Define how a deployment resource profile reaches runtime components.** CD/SRS require a profile to lower sample-rate and frame limits and also constrain event length, polyphony and harmonic count. The current code uses shared desktop constants, while SAD says the profile is loaded through configuration and the pipeline stays unchanged. At detailed design, specify an immutable per-render or per-engine policy, how it is passed through the engine, DSP and AudioBuffer checks, how it is validated never to exceed desktop defaults, and how concurrent profiles avoid mutable global-limit cross-talk. Include direct-component paths, not only the synthesis-engine entry point.
4. **Specify numeric-mode scope and measurable acceptance before approval.** Float32 affects more than selecting a dtype at one DSP boundary: AudioBuffer, each DSP stage, mixing, and WAV conversion must have a coherent type policy. Define separate float32 tolerances against the float64 reference and reference-vector format. SRS-EMB-006 and the PRD acknowledge that supported-board lists, polyphony/render-time targets and audio-quality parity are not yet defined; set per-board targets and map each SRS-EMB requirement to the reserved TC-EMB cases before any release or verification claim. These gaps are appropriate for unapproved future items, not MVP blockers.
5. **Preserve the offline-first and two-class scope.** The PRD correctly keeps real-time playback conditional and the 50 ms goal non-binding; it keeps physical hardware production and certification out of scope. Class A should remain gated on OS, Python/NumPy, audio/MIDI backend, resource and thermal verification. Class B should remain a separate feasibility/firmware effort, with reference-vector conformance rather than a claim of Python-package parity.

## Recommendation

Accept these additions as planning-level future documentation. They do not conflict with current desktop limits or the MVP boundary, and they follow RTM Rule 4 by staying explicitly unapproved and unimplemented. Correct the two section references and clarify the RTM requirement-ID source. Keep resource-policy plumbing, float32 tolerances, and per-board performance/acceptance targets open for detailed design before approving implementation or supported-board claims. No tests were run because this was a documentation review.

**Entry recorded by:** Grace.

---

# Owner Decision — SBC Documentation Review Findings

**Date:** 2026-12-10
**Responds to:** Grace Review - Future SBC and Embedded Deployment Documentation.

- Finding 1 (fixed): PRD 37.6 now points to FR-020, PRD section 26 and SRS-PERF-003 for real-time scope. TDD 53.1 now cites the contracts 17.3, 18.4, 19.4 and 20.4.
- Finding 2 (fixed): RTM Phase 9 and the future-capability rows now label the IDs as SRS FR-FUTURE-009/010 with PRD source section 37.6. Adding PRD FR numbers is left to the later requirements pass.
- Findings 3 and 4 (recorded, deferred): the immutable resource-policy plumbing, the float32 type policy and tolerances, and per-board targets mapped to TC-EMB-001 to 006 are listed as open design items in TDD 53.1. They remain unapproved future work.
- Finding 5 (no change): offline-first and two-class scope already stand as written.

Documentation only; no code or tests changed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - SBC and Embedded Deployment Documentation

**Date:** 2026-12-10
**Scope:** Final documentation verification of the future SBC/embedded additions and fixes against the prior Grace review, PRD 37.6, SRS FR-FUTURE-009/010, SAD 32.4/39.5, TSD 5.x, TDD 53.1, QA 26.7, QMP, RTM Phase 9/Rule 4, and CD deployment limits. No tests were run; this was a documentation-only change set.

## Verification

- The PRD's real-time reference now points to FR-020, section 26, and SRS-PERF-003. TDD 53.1 now cites the component contracts in 17.3, 18.4, 19.4 and 20.4. Both section-reference findings are closed.
- RTM Phase 9 and the future-capability matrix now identify `FR-FUTURE-009/010` as SRS IDs and give PRD section 37.6 as their source; they explicitly remain candidate, unapproved and unimplemented. This is consistent with RTM Rule 4 and the reserved, unwritten TC-EMB-001 to TC-EMB-006 cases.
- The deferred design questions from the review are now explicit in TDD 53.1: an immutable resource policy must reach direct component and engine paths without global-limit cross-talk; float32 needs a consistent type policy and reference-vector tolerance; and per-board performance/acceptance targets need to be set and mapped before approval. QA, QMP and the SRS/PRD retain these as future verification needs, not existing MVP coverage.
- The Class A Linux SBC and Class B microcontroller distinction, offline-first approach, lower-only deployment limits, separate Class B feasibility work, and out-of-scope hardware production remain consistent across the documents. The recorded hardware specifications remain indicative and subject to target-board verification.

## Recommendation

Accept the SBC/embedded documentation update as final planning-level documentation. The prior cross-reference and RTM source-ID findings are resolved. Resource-policy implementation, float32 behavior, supported-board commitments and acceptance targets remain deferred by design; do not treat them as approved requirements or verified capabilities until their open design and QA work is completed. No code or tests were changed or run.

**Entry recorded by:** Grace.

# Grace Review - BreathinessProcessor Tests

**Date:** 2026-12-10
**Scope:** Static review of `tests/unit/test_breathiness_processor.py` against QA TC-BREATH-001 to 004, TDD section 21.1, SAD section 18.3, SRS-EXP-005, VPC Specification section 3.1, Canonical Definitions section 1, and RTM breathiness/error mappings. `svs.dsp.breathiness` is not present; the test module records a RED state. Tests were not run.

## Review

The proposed suite covers the component boundary well: mono AudioBuffer output and preserved input length, array-like inputs, input immutability, disabled/zero and full-strength boundaries, blend behavior, spectral noise content, low sample-rate and short-input fallbacks, voice-profile values, deterministic seeds, validation order, and maximum sample-rate/frame limits. The seeded tests are especially useful for making the otherwise stochastic DSP stage reproducible.

## Findings and recommendations

1. **Approve the blend law and normalization before implementation.** VPC describes breathiness as a mix ratio of filtered aspiration noise with the harmonic source, but TDD 21.1 and SAD 18.3 do not choose a blend equation. The tests define a linear cross-fade, normalize each generated noise vector so its absolute peak equals the source peak, require output peak not to exceed the source peak, make amount 1 replace the source entirely, and return silence for a silent source. These choices are internally consistent but set timbre and loudness behavior. Tim should approve them and record the exact contract in TDD/QA.
2. **Set the noise-band and short-signal contract.** The proposal uses seeded white Gaussian noise shaped into `[min(1000, high/2), high]`, where `high=min(8000, sample_rate/2)`, requires at least 99.9% of energy in the band for realistic lengths, and falls back to unshaped noise when no FFT bin is in-band. TDD currently only says filtered aspiration noise. Approve the band edges, energy threshold, and short-input fallback, or weaken tests to verify the intended audible/spectral outcome without prescribing an implementation-specific FFT-bin rule. Document a spectral tolerance in QA.
3. **Confirm the API, seed and error contract.** TDD 21.1 has only `process(vocal_samples, amount, sample_rate)`. The proposed API adds `seed=0`, promises a read-only same-length mono `AudioBuffer`, defines seed range `[0, 2**32)`, always-deterministic behavior, and a stream based only on seed, frame count and sample rate (no shorter-prefix guarantee). Approve/document these additions and the proposed validation order and error mapping before implementation. QA TC-BREATH-004 currently says reproducible only when deterministic mode and a fixed seed are enabled, but the tests require deterministic-by-default behavior; make the QA expectation match the chosen contract.
4. **Resolve the RTM exception mismatch.** The tests propose `ConfigurationError` for out-of-range breathiness, seeds, and other configuration values, while RTM TC-BREATH-003 currently maps invalid breathiness to `ValidationError`. Decide and align RTM, TDD, QA and the implementation contract; `ConfigurationError` is consistent with invalid voice-profile configuration, but this processor's runtime amount is a separate API input and should be explicit.
5. **Keep signal evidence distinct from perceptual acceptance.** Spectral band-energy, correlation, peak and deterministic-output checks can show that noise is added as configured, but they do not establish that the resulting breathiness sounds natural or musically appropriate. If perceptual quality is an acceptance goal, keep a listening assessment separate from automated TC-BREATH coverage.
6. **Keep the resource guards.** Maximum sample rate and frame-count validation, including rejection of an oversized broadcast view before copying and an inclusive boundary test, are valuable and consistent with the shared audio limits. Preserve them in the implementation and keep TC-BREATH-003 scoped to validated DSP input behavior as these cases are expanded.

## Recommendation

Accept the suite as a strong proposed standalone BreathinessProcessor test design, conditional on owner approval and documentation of the blend/normalization, noise-band, seed/API, deterministic-by-default, and error contracts. Fix the RTM error mapping and align QA TC-BREATH-004 before implementation. Keep SRS-EXP-005 system coverage distinct from this component's spectral tests; any listening acceptance should be explicit. Review was static; no implementation or tests were run.

**Entry recorded by:** Grace.

---

# Owner Decision — BreathinessProcessor Contract

**Date:** 2026-12-10
**Responds to:** Grace Review - BreathinessProcessor Tests. Tim approved all six recommendations.

**Approved contract (TDD 21.2):**
- `BreathinessProcessor().process(samples, amount, sample_rate, seed=0)` returns a read-only mono `AudioBuffer` of the same length; stateless, no enable flag (amount 0 is disabled).
- Cross-fade `(1 - amount) * samples + amount * noise`, noise peak equal to the input peak, so output never exceeds the input peak. Amount 1 replaces the signal; silent input stays silent.
- Seeded Gaussian noise limited to `[min(1000, high/2), high]` Hz, `high = min(8000, sample_rate/2)`, with at least 99.9 percent of energy in band; unshaped fallback when no bin is in band.
- Always deterministic; noise depends only on seed, frame count and sample rate. Seed range [0, 2^32).
- Errors: sample rate and samples/frame limit `AudioError`; amount and seed `ConfigurationError` (never clamped). Order: sample rate, amount, seed, samples.
- Signal tests are not perceptual acceptance; a listening evaluation stays separate and manual.

**Changes:**
- Chuck: TDD 21.2 (new); QA 11.7 scope note, TC-BREATH-001 to 004 expectations and the section 7.3 tolerance; RTM TC-BREATH-003 mapping `ValidationError` to `ConfigurationError`, module name `dsp/breathiness.py` (was `dsp/breath.py`), and SRS-EXP-005 status Covered to Partial (standalone processor only; engine integration and listening evaluation pending).
- Colin: test header changed to GREEN, with the decisions marked approved.
- Carl: `src/svs/dsp/breathiness.py`.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 2124 tests pass (Python 3.14).

**Open:** the BreathinessProcessor is not wired into the engine; no listening evaluation yet; nothing is committed.

**Entry recorded by:** Claude (Owner Decision).

# Grace Final Verification - BreathinessProcessor

**Date:** 2026-12-10
**Scope:** Static final review of `src/svs/dsp/breathiness.py`, `tests/unit/test_breathiness_processor.py`, approved TDD 21.2, QA TC-BREATH-001 to 004 and section 7.3, SAD 18.3, CD/VPC breathiness bounds, RTM mappings, and the owner decision recorded above. Tests were not rerun.

## Verification

- The implementation follows the approved API and signal contract for ordinary inputs: it returns a same-length mono `AudioBuffer`, uses the approved linear cross-fade and input-peak-scaled noise, preserves zero and silent inputs, uses seeded deterministic noise, validates sample rate/amount/seed/samples in the approved order, and applies the documented aspiration-band rule and short-input fallback.
- The tests cover the approved blend equation, peak bound, spectral band and uncorrelated noise, low-rate and short-input behavior, voice-profile amounts, deterministic seeds, invalid input classes and error types, and max sample-rate/frame-count limits. QA now specifies deterministic-by-default behavior and manual listening as separate acceptance. RTM maps invalid breathiness to `ConfigurationError` and keeps SRS-EXP-005 partial pending integration and listening. The owner decision reports Ruff, format, Pyright and 2124 tests passing; I relied on that recorded evidence and did not rerun the checks.

## Finding: sized inputs are copied before the frame-limit check

The contract requires an input over `MAX_FRAMES` to raise `AudioError` before any copy. The implementation calls `np.asarray(samples)` before checking `source.shape[0]`. For an existing NumPy array this normally creates a view, which is what the broadcast-view regression exercises. For a sized list or tuple, however, `np.asarray()` allocates and converts the full array before the frame limit is checked; a very large input can incur substantial memory use or raise `MemoryError` before the promised controlled `AudioError`.

Preflight the length/shape of supported sized inputs before conversion/copy, or explicitly narrow and document the accepted input types. Add a small lowered-limit regression proving an oversized list is rejected before `np.asarray`/conversion. Preserve the existing broadcast-view case as well.

## Recommendation

The prior contract and documentation findings are resolved, and the processor otherwise matches the approved standalone contract. Hold complete verification pending the pre-conversion frame-limit guard and regression coverage. Keep SRS-EXP-005 partial until the processor is integrated into the engine and listening acceptance is recorded. Verification was static; the reported checks come from the owner decision record, not an independent run.

**Entry recorded by:** Grace.

---

# Owner Decision — BreathinessProcessor Frame-Limit Guard

**Date:** 2026-12-10
**Responds to:** Grace Final Verification - BreathinessProcessor.

- Finding (fixed): a list or tuple longer than `MAX_FRAMES` was converted by `np.asarray` before the limit check. `BreathinessProcessor.process` now checks the length of lists and tuples first and raises `AudioError` before any conversion. NumPy arrays (including the broadcast view) keep the existing view-based check.
- Test: lowered-limit regression for an oversized list and tuple, with `np.asarray` replaced by a function that fails if reached. The broadcast-view and inclusive-boundary tests are unchanged.
- Noted, not changed: `FormantProcessor` and `AudioBuffer` use the same `np.asarray`-first pattern, so an oversized list or tuple is converted before the check there too. Raised with Tim for a decision.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 2126 tests pass (Python 3.14).

**Entry recorded by:** Claude (Owner Decision).

# Grace Re-verification - BreathinessProcessor Frame-Limit Guard

**Date:** 2026-12-10
**Scope:** Rechecked the frame-limit finding against `src/svs/dsp/breathiness.py`, `tests/unit/test_breathiness_processor.py`, TDD 21.2 and the Owner Decision for the BreathinessProcessor Frame-Limit Guard. Static review only; tests were not rerun.

## Verification

- The previously identified list/tuple path is fixed: `process()` checks `len()` for lists and tuples before calling `np.asarray()`, and raises `AudioError` when over the limit. The new lowered-limit tests replace `np.asarray()` with a failure sentinel and cover both lists and tuples, proving the rejected input does not reach conversion. The broadcast-view NumPy regression remains in place; its `np.asarray()` is a view, and the frame count is checked before the subsequent float64 copy.
- The implementation otherwise continues to match the approved blend, seed, noise-band, validation, output, and error contracts. The owner decision reports 2126 tests passing, Ruff/format clean and Pyright with zero errors; I relied on that recorded evidence and did not rerun checks.
- SRS-EXP-005 remains partial pending synthesis-engine integration and the manual listening acceptance.

## Remaining API-scope caveat

TDD 21.2 still accepts a non-empty 1-D "array-like," but the pre-conversion guard is limited to built-in lists and tuples. Other sized array-like inputs that `np.asarray()` materializes (for example, `array.array` or a custom `Sized` wrapper) can still allocate before their frame count is checked. The reviewed tests explicitly cover lists, tuples and NumPy arrays, so the owner fix closes those paths; it does not close the broader documented array-like contract.

Before claiming the pre-copy guarantee for all accepted inputs, either check the size of every supported sized input before conversion and add a representative regression, or narrow/document the accepted input types to the currently guarded forms. This caveat does not affect ordinary-size inputs.

## Recommendation

The prior list/tuple frame-guard finding is resolved and the corresponding regression is present. Final verification is conditional on aligning the broad array-like input contract with the pre-conversion guard. The passing checks cited above are from the owner decision record, not an independent run in this review.

**Entry recorded by:** Grace.

---

# Owner Decision — BreathinessProcessor Sized-Input Guard

**Date:** 2026-12-10
**Responds to:** Grace Re-verification - BreathinessProcessor Frame-Limit Guard (API-scope caveat).

- Fixed: the pre-conversion frame check now covers every non-ndarray input that has a length (`Sized`), not only lists and tuples, so `array.array` and custom sized wrappers are rejected before `np.asarray`. NumPy arrays keep the view-based check.
- Tests: the lowered-limit regression now runs for a list, a tuple, a custom sized wrapper and `array.array` (conversion replaced by a failing sentinel), and the inclusive-boundary test also covers the wrapper.
- TDD 21.2 states the guarantee: checked before conversion for NumPy arrays and anything with a length; an array-like with no length is converted first and checked afterwards.
- Still open (unchanged): `FormantProcessor` and `AudioBuffer` use the older `np.asarray`-first pattern; no decision yet.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 2128 tests pass (Python 3.14).

**Entry recorded by:** Claude (Owner Decision).

# Grace Final Re-verification - BreathinessProcessor

**Date:** 2026-12-10
**Scope:** Final static recheck of the sized-input frame guard, implementation, focused regression coverage, TDD 21.2 and related status recorded in the owner decision above. Tests were not rerun.

## Verification

- The prior array-like scope caveat is resolved. Before conversion, `process()` checks `len()` for every non-NumPy input implementing `Sized`; NumPy arrays are converted as views and have their first dimension checked before the float64 copy. Inputs without a length are converted first and checked immediately afterward, as TDD 21.2 now specifies.
- The lowered-limit regression replaces `np.asarray()` with a failure sentinel and covers `list`, `tuple`, `array.array` and a custom sized wrapper. The inclusive boundary is covered for both a NumPy array and the wrapper; the oversized broadcast-view test remains for the NumPy path.
- Reviewed signal behavior and validation continue to match the approved contract: deterministic seeded aspiration noise, the documented blend and peak bound, band shaping and short-input fallback, validation order/error types, and same-length mono `AudioBuffer` output. The owner decision reports Ruff/format clean, Pyright with zero errors, and 2128 tests passing; this review relies on that recorded evidence and does not claim an independent run.

## Recommendation

The frame-limit guard is now consistent with the documented sized and unsized input behavior, and the regression coverage addresses the previous finding. Final verification of the standalone processor is complete. SRS-EXP-005 remains partial until engine integration and manual listening acceptance are completed.

**Entry recorded by:** Grace.

---

# Grace Review - Reverb Effect Tests

**Date:** 2026-12-10
**Scope:** Static review of `tests/unit/test_reverb_effect.py` against TDD section 22, QA cases TC-FX-001 to 004, and the current repository state. No tests were run. The test file identifies itself as RED and the referenced `svs.dsp.effects` and `svs.dsp.reverb` modules are absent, so runtime behavior is not yet reviewable.

## Review

The proposed suite covers the main behavior well: output type and length, wet/dry blend, peak bound, decay estimate, deterministic seeds, validation boundaries, bypass behavior, and effect-chain order and composition. The helper tests for time invariance, short inputs and empty chains also make several otherwise implicit design choices concrete.

## Findings and recommendations

- **Frame-limit preflight is not covered for sized non-NumPy inputs.** TDD's proposed contract says the maximum frame count is checked before conversion or copy, but `test_fx_003_input_above_the_maximum_frame_count_rejected_before_copying` uses only a NumPy broadcast view. Add a lowered-limit regression that replaces `np.asarray` with a failure sentinel and covers representative sized inputs such as a list, tuple, `array.array` and a custom `Sized` wrapper. Keep the broadcast-view case for the NumPy path.
- **The proposed algorithm needs a practical cost constraint.** At the maximum sample rate and decay, the stated impulse response can be about 1.92 million frames, while the input limit is 2^25 frames. The tests do not constrain processing cost at meaningful input lengths. Before implementation, document the expected processing approach or practical performance target; FFT convolution is one possible way to avoid an impractical direct-convolution path. Add a bounded performance or integration check if this is part of the supported workload.
- **Separate signal assertions from perceptual acceptance.** The deterministic T30 estimate and decay-window checks are useful reproducible signal checks, but do not establish that the reverb sounds natural or appropriate. Keep the manual listening evaluation required by the test header as a distinct acceptance item.
- **Keep implementation and traceability status honest.** Since the test file is marked RED and its import targets are absent, it is a proposed contract, not passing verification. Reconcile the RTM's current SRS-EXP-003 “Covered” status with implementation and executed test evidence when that work lands; retain an open status until the effect and chain are implemented and verified.

## Recommendation

The proposed tests provide a strong behavioral starting point, subject to approval of the listed `[DECISION]` items. Add sized-input preflight coverage and settle the practical convolution cost and acceptance approach before treating TC-FX-001 to 004 as complete. No runtime conclusions are made in this static review.

**Entry recorded by:** Grace.

---

# Owner Decision — Reverb Effect Contract

**Date:** 2026-12-10
**Responds to:** Grace Review - Reverb Effect Tests. Tim approved all four recommendations.

**Approved contract (TDD 22.2):**
- `svs.dsp.effects`: abstract `AudioEffect` and `EffectChain(effects)` (ordered, nestable, empty chain is a pass-through, non-effect member or non-list is `ConfigurationError`). `svs.dsp.reverb`: `ReverbEffect(amount, decay_seconds=1.5, seed=0)`, immutable and stateless; `process` returns a read-only mono `AudioBuffer` of the same length (the tail is cut; callers pad).
- Amount in [0, 1], decay in [0.1, 10.0] s, seed in [0, 2^32): `ConfigurationError` at construction, never clamped. Sample rate and samples/frame limit: `AudioError`, with the size checked before any conversion for arrays and anything with a length.
- Seeded exponential-noise impulse response (RT60 = decay), convolved by FFT, wet peak matched to the input peak, `(1 - amount) * dry + amount * wet`; always deterministic; time-invariant; amount 0 is an exact bypass.
- FFT convolution is required; the peak-memory figure (roughly 1.5 to 2 GB at the 2^25-frame limit with a long decay) is an estimate, not measured, and chunking is deferred.
- Signal tests are not perceptual acceptance; a listening evaluation stays separate and manual.

**Grace's first finding:** the sized-input regression she asked for (list, tuple, custom `Sized`, `array.array`, plus the broadcast view and the inclusive boundary) was already in the proposed suite; no change was needed.

**Changes:**
- Chuck: TDD 22.2 (new); QA 12.1 scope note, TC-FX-001 to 004 expectations and the section 7.3 tolerances; RTM effects row, new `dsp/reverb.py` row, and SRS-EXP-003 Covered to Partial.
- Colin: header changed to GREEN; one bounded performance test (30 s input, 10 s decay, under 30 s; it ran in about 0.2 s).
- Carl: `src/svs/dsp/effects.py` and `src/svs/dsp/reverb.py`.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 2286 tests pass (Python 3.14).

**Open:** effects are not wired into the engine or rendering pipeline; no listening evaluation; peak memory unmeasured; nothing is committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - ReverbEffect

**Date:** 2026-12-10
**Scope:** Static final review of `src/svs/dsp/reverb.py`, `src/svs/dsp/effects.py`, `tests/unit/test_reverb_effect.py`, TDD 22.2, QA TC-FX-001 to 004 and RTM status. Tests were not rerun.

## Verification

- `ReverbEffect` matches the approved standalone contract on inspection: it validates constructor parameters and process inputs, checks sized non-NumPy inputs before conversion, checks NumPy frame counts before copying, uses deterministic seeded noise with an exponential decay envelope, performs linear convolution with NumPy FFTs, peak-matches the wet signal, and returns the documented same-length blend. The test suite now includes sized-input preflight cases, decay/signal checks, and a bounded long-input performance case. The owner decision reports 2286 tests passing, Ruff/format clean and Pyright with zero errors; these are recorded results, not independently rerun here.
- The earlier performance and traceability recommendations are reflected in TDD/QA/RTM. TDD documents the estimated 1.5–2 GB peak memory at the configured maximum and defers chunking. SRS-EXP-003 remains partial pending rendering-pipeline integration and manual listening acceptance.

## Remaining EffectChain boundary caveat

An empty `EffectChain` returns `AudioBuffer(samples, sample_rate)` directly. `AudioBuffer` calls `np.asarray()` before checking `MAX_FRAMES`, so an oversized sized input such as a list may be materialized before the resulting `AudioError`. The ReverbEffect path itself has the pre-conversion guard, but the empty-chain pass-through path does not. If the pre-conversion frame-limit guarantee is intended for every `AudioEffect`, apply a shared guard or add one in the empty-chain path, and add a lowered-limit regression with a conversion sentinel. Otherwise, explicitly limit that guarantee to `ReverbEffect` in the contract.

## Recommendation

Final static verification of `ReverbEffect` is positive. Treat the EffectChain contract as conditional on resolving or explicitly scoping the empty-chain frame-limit behavior. Keep SRS-EXP-003 partial until pipeline integration and listening acceptance are complete. No tests were run for this review.

**Entry recorded by:** Grace.

---

# Owner Decision — EffectChain Empty-Chain Frame-Limit Guard

**Date:** 2026-12-10
**Responds to:** Grace Final Verification - ReverbEffect (empty-chain caveat).

- Fixed: an empty `EffectChain` now checks the length of any non-NumPy sized input against `MAX_FRAMES` before passing it to `AudioBuffer`, so an oversized list, tuple, `array.array` or custom sized wrapper raises `AudioError` before conversion. For a non-empty chain the first effect applies its own check. TDD 22.2 states this.
- Tests: lowered-limit regression for list, tuple, wrapper and `array.array` with `np.asarray` replaced by a failing sentinel, plus an inclusive-boundary test for the empty chain.
- Root cause, not changed: `AudioBuffer` (and `FormantProcessor`) call `np.asarray` before the frame check, so any caller that hands raw samples straight to `AudioBuffer` has the same exposure. Fixing `AudioBuffer` once would close it everywhere; this needs Tim's decision because both components are approved.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 2291 tests pass (Python 3.14).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Re-verification - ReverbEffect and EffectChain

**Date:** 2026-12-10
**Scope:** Rechecked the prior empty-chain frame-limit finding against `src/svs/dsp/effects.py`, `src/svs/dsp/reverb.py`, `tests/unit/test_reverb_effect.py`, TDD 22.2, and the owner decision above. Static review only; tests were not rerun.

## Verification

- The empty-chain gap is resolved: `EffectChain.process()` checks `len()` for a non-NumPy `Sized` input before passing it to `AudioBuffer`. Its regression replaces `np.asarray()` with a failure sentinel for list, tuple, `array.array`, and custom sized inputs; inclusive-boundary coverage is also present. Non-empty chains delegate initial validation to their first effect, and `ReverbEffect` has the corresponding sized-input and NumPy-view checks.
- The standalone implementation still aligns with TDD 22.2 on inspection: validated immutable parameters, deterministic seeded impulse response, NumPy FFT convolution, same-length wet/dry mix, and a performance regression for a long input/decay. The owner decision reports 2291 tests passing, Ruff/format clean and Pyright with zero errors; those results were not independently rerun in this verification.
- TDD documents the estimated peak-memory range and defers chunking. SRS-EXP-003 remains partial pending rendering-pipeline integration and manual listening acceptance.

## Recommendation

The previous empty-chain pre-conversion finding is resolved and the focused regressions are present. Final static verification of the standalone ReverbEffect and EffectChain contracts is complete. Retain the documented memory limitation and partial SRS status until integration and listening acceptance are complete.

**Entry recorded by:** Grace.

---

# Grace Review - Audio Mixer Tests

**Date:** 2026-12-10
**Scope:** Static review of `tests/unit/test_audio_mixer.py` against TDD sections 26.1 and 31, QA TC-MIX-001 to 006, and the current RTM. No tests were run. The test header marks the suite RED and `src/svs/audio/mixer.py` is absent, so executable behavior cannot yet be verified.

## Review

The proposed cases are thorough across timeline alignment, summing, gain, clipping strategies and diagnostics, mono/stereo conversion and pan, track validation, and boundary frame counts. Exact low-rate placement cases and separate checks for normalize, hard-clip, and no-protection behavior give the contract useful precision.

## Findings and recommendations

- **Gain traceability is incomplete.** The test header lists SRS-AUDIO-006, and the suite has per-track gain cases, but the RTM still lists SRS-AUDIO-006 as GAP and the QA test cases do not explicitly map a gain case to that requirement. Assign the gain behavior to a TC (or add a dedicated case) and update RTM coverage only after implementation and passing evidence.
- **The “runs quickly” test has no timing assertion.** `test_mix_006_a_realistic_mix_runs_quickly` checks output shape, finiteness and peak, but never measures elapsed time. Add a generous documented runtime bound if performance is a requirement, or rename it to describe the correctness it actually checks.
- **The contract remains proposed and RED.** TDD 26.1 and 31 state broad mixer behaviors but do not yet define the proposed `MixerTrack`, clipping modes, rounding rule, pan laws, or `MixResult` diagnostics. Product-owner approval of the `[DECISION]` items and implementation under `svs.audio.mixer` are needed before these tests can be treated as executable acceptance evidence.
- **Keep coverage claims tied to implementation.** RTM currently marks several mixing requirements covered while the new suite cannot import its mixer module. Reconcile coverage rows with the existing renderer/mixer evidence after the implementation and tests land; do not count the proposed cases as passing coverage yet.

## Recommendation

This is a strong proposed behavioral suite. Resolve the gain traceability, make the performance case match its name or remove the implied performance claim, and approve the open contract decisions before implementation. Then run the focused suite and record the actual results. No runtime findings are asserted in this static review.

**Entry recorded by:** Grace.

---

# Owner Decision — Audio Mixer Contract

**Date:** 2026-12-10
**Responds to:** Grace Review - Audio Mixer Tests. Tim approved all four recommendations.

**Approved contract (TDD 31.1):**
- `svs.audio.mixer`: `MixerTrack(buffer, start_seconds, gain, pan)` (immutable; start >= 0, gain 0 to 16, pan -1 to 1, otherwise `ConfigurationError`), `AudioMixer.mix` / `mix_detailed`, and a frozen `MixResult` (peak before protection, clipped flag, gain applied, clipped-sample count).
- Start rounded half up to a frame; one shared sample rate; output runs to the last-ending track; more than 2^25 frames is `AudioError` before allocation.
- Constant-power pan for mono tracks, balance for stereo tracks, stereo averaged in a mono mix, pan ignored in mono mixes.
- Clipping `normalize` (default; scales the whole mix by 1/peak only above 1.0), `hard_clip` or `none`.
- Empty list, non-list, non-track member, or sample-rate mismatch is `AudioError`; `channels` and `clipping` are validated first (`ConfigurationError`).

**Grace's findings:** gain now has its own case, TC-MIX-007 (SRS-AUDIO-006 moves from GAP to Partial: per-track gain only). The "runs quickly" test was renamed `test_mix_006_a_realistic_multi_track_mix_is_valid` (no timing claim; there is no mixer performance requirement). RTM rows for SRS-AUDIO-004, SRS-AUDIO-005, SRS-CHOIR-001, SRS-CHOIR-003 and SRS-CHOIR-004 changed from Covered to Partial (standalone mixer; renderer and WAV export pending). Those rows were written before any code existed. Other RTM rows that read Covered for components not yet built probably have the same meaning ("test case planned"); a wider RTM reconciliation is a separate item for Tim.

**Changes:**
- Chuck: TDD 31.1 (new); QA 12.2 scope note, TC-MIX-001 to 006 expectations, new TC-MIX-007, the inventory tables, and section 7.3 tolerances; RTM statuses, TC-MIX-007 and `audio/mixer.py` rows.
- Colin: header changed to GREEN; gain tests renamed under TC-MIX-007; one test renamed.
- Carl: `src/svs/audio/mixer.py`.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 2458 tests pass (Python 3.14).

**Open:** the mixer is not used by any renderer or composition layer; no listening evaluation of the stereo placement; nothing is committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - AudioMixer

**Date:** 2026-12-10
**Scope:** Static final review of `src/svs/audio/mixer.py`, `tests/unit/test_audio_mixer.py`, TDD 31.1, QA TC-MIX-001 to 007, and RTM mappings/status. Tests were not rerun.

## Verification

- The implementation aligns with the approved standalone contract on inspection: immutable validated track settings; half-up timeline placement and pre-allocation frame-limit checks; common sample-rate enforcement; float64 summing; mono/stereo conversion and pan; configurable normalize, hard-clip and no-protection behavior; and detailed clipping metadata. The tests cover these behaviors, including empty/invalid tracks, boundary placement and gain, and four or more simultaneous voices.
- The prior review findings are resolved. Track gain has dedicated QA case TC-MIX-007 mapped to SRS-AUDIO-006, which the RTM now marks partial for per-track gain only. The former “runs quickly” test was renamed to describe a valid realistic multi-track mix and no longer implies a timing assertion.
- The owner decision reports Ruff/format clean, Pyright with zero errors, and 2458 tests passing. These are owner-recorded results; I did not independently run the suite.
- RTM keeps mixer-related requirements partial where renderer/WAV integration remains outstanding. The owner record also keeps stereo listening acceptance open. The module cross-reference for TDD-017 still lists a narrower requirement set than the `audio/mixer.py` module row; consider aligning that cross-reference for complete traceability.

## Recommendation

Final static verification of the standalone AudioMixer contract is positive, with no blocking discrepancy found in the reviewed implementation or focused tests. Preserve the partial requirement statuses until renderer/composition integration and stereo listening acceptance are complete; align the TDD-017 RTM cross-reference as documentation cleanup. No tests were run for this review.

**Entry recorded by:** Grace.

---

# Owner Decision — AudioMixer RTM Cross-Reference

**Date:** 2026-12-10
**Responds to:** Grace Final Verification - AudioMixer (documentation cleanup).

- Fixed: RTM TDD-017 (Mixer) and the "Mixing" component row now list the same requirement set as the `audio/mixer.py` module row (adds SRS-CHOIR-004, SRS-AUDIO-004, SRS-AUDIO-005, SRS-AUDIO-006).
- Documentation only; no code or tests changed (last run: 2458 passing).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - WAV Exporter Tests

**Date:** 2026-12-10
**Scope:** Static review of `tests/unit/test_wav_output_adapter.py` against TDD section 32, QA TC-WAV-001 to 006, and RTM section 20. No tests were run. The test header marks the suite RED and `src/svs/audio/wav.py` is absent, so executable behavior cannot yet be verified.

## Review

The proposed suite exercises important file-level behavior rather than relying on the exporter to read its own output. It checks the standard-library reader, RIFF header/chunk fields, PCM sample quantization and byte order, stereo interleaving, metadata, duration, range rejection, path validation, overwrite behavior, deterministic output, and source-buffer immutability.

## Findings and recommendations

- **Bit-depth traceability is stale.** The tests explicitly cover both 16-bit and 24-bit PCM, while RTM section 20 still says configurable bit depth has no QA case. Map that requirement to TC-WAV-001 (or an explicit new TC) and keep implementation coverage partial until the exporter is implemented and the case passes.
- **Failure atomicity covers replacement failure, not a write-stage failure.** The proposed contract promises that a failed export preserves an existing target and removes its temporary file. The regression currently injects an `os.replace` failure, which is useful, but does not exercise failure while creating or writing the temporary WAV. Add a write-stage failure regression as well and verify both target preservation and temporary-file cleanup.
- **The format/path decisions still need approval and specification.** TDD section 32 gives only a broad write interface and validation summary; the test header proposes PCM tags, quantization/rounding, full-scale rejection, a `.wav` extension policy, and atomic replacement. Approve these decisions and record them in TDD/QA before treating this as the accepted exporter contract.
- **Do not treat the RED suite as verification evidence.** The import target is missing, so the tests cannot run yet. Reconcile RTM coverage rows and statuses after `WavOutputAdapter` exists and independent file-reader results are recorded.

## Recommendation

The tests are a strong format-focused starting point. Resolve the bit-depth traceability, add coverage for a write-stage failure, and approve/document the proposed contract before implementation. Then run the focused suite and retain independent-reader validation as acceptance evidence. No runtime conclusions are asserted in this static review.

**Entry recorded by:** Grace.

---

# Owner Decision — WAV Exporter Contract

**Date:** 2026-12-10
**Responds to:** Grace Review - WAV Exporter Tests. Tim approved all four recommendations.

**Approved contract (TDD 32.3):**
- `svs.audio.wav.WavOutputAdapter(bit_depth=16)` with `write(buffer, path) -> None`; bit depth 16 or 24 (`ConfigurationError` otherwise); stateless.
- Plain PCM, little-endian, `fmt ` and `data` chunks only (44 bytes plus data), written with the standard-library `wave` module; `rint(x * full_scale)` half to even, no dither, deterministic bytes.
- A value above 1.0 in magnitude raises `AudioError` and writes nothing (the caller applies mixer protection first).
- Path: str or PathLike ending in `.wav`, existing parent directory, not a directory, not empty, no null character; otherwise `AudioError`.
- Atomic replace through a temporary file and `os.replace`; a failed export (including a write-stage failure) leaves an existing file unchanged and no temporary file behind.

**Grace's findings:** bit depth now has its own case, TC-WAV-007 (the former "GAP (no QA case)" RTM row maps to it). A write-stage failure regression was added (`wave.Wave_write.writeframes` raising `OSError` or `wave.Error`), checking target preservation and temporary-file cleanup. RTM: SRS-AUDIO-002 and SRS-AUDIO-003 changed from Covered to Partial (standalone file writer; renderer, CLI and API pending); TC-WAV-005 removed from SRS-ERR-001 (invalid notes) and SRS-SEC-003 (composition parsing) and mapped to SRS-AUDIO-002 instead; component names aligned to `WavOutputAdapter` in the RTM, QA plan and SAD.

**Changes:**
- Chuck: TDD 32.3 (new); QA 14.1 scope note, TC-WAV-001 to 006 expectations, new TC-WAV-007, inventory tables and section 7.3 tolerance; RTM and SAD as above.
- Colin: header changed to GREEN; bit-depth tests moved under TC-WAV-007; two write-stage failure tests added.
- Carl: `src/svs/audio/wav.py`.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 2560 tests pass (Python 3.14).

**Open:** nothing calls the exporter (no renderer, CLI or `export_wav()` API); no listening check; nothing is committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - WavOutputAdapter

**Date:** 2026-12-10
**Scope:** Static final review of `src/svs/audio/wav.py`, `tests/unit/test_wav_output_adapter.py`, approved TDD 32.3, QA TC-WAV-001 to 007, and RTM WAV mappings/status. Tests were not rerun.

## Verification

- The implementation aligns with the approved standalone contract on inspection: it validates the buffer, path, and sample range before creating a file; encodes deterministic little-endian 16- or 24-bit PCM using the documented scale and rounding; supports mono/stereo metadata; rejects values outside full scale; and writes through a same-directory temporary followed by atomic replacement with cleanup on errors.
- The earlier review findings are resolved. TC-WAV-007 now covers bit-depth configuration and the RTM maps it. Tests inject write-stage failures as well as replacement failures and verify preservation of an existing target and temporary-file cleanup.
- The test suite uses Python's `wave` reader and direct RIFF parsing, covering sample conversion, headers, channels, duration, paths, source immutability, and determinism. The owner decision reports Ruff/format clean, Pyright with zero errors, and 2560 tests passing; I did not rerun them.
- Minor documentation cleanup: the test module's opening docstring still describes the range as TC-WAV-001 to TC-WAV-006, while its scope includes TC-WAV-007.
- RTM correctly keeps SRS-AUDIO-002 and SRS-AUDIO-003 partial pending renderer, CLI/API, and default-rate integration. The owner decision says no renderer or API currently calls the adapter.

## Recommendation

Final static verification of the standalone `WavOutputAdapter` is positive. Update the test module's opening TC range to include TC-WAV-007, then retain partial status until renderer, CLI, and API integration is complete. The cited check results are owner-reported, not independently rerun in this review.

**Entry recorded by:** Grace.

---

# Owner Decision — WAV Exporter Test Header

**Date:** 2026-12-10
**Responds to:** Grace Final Verification - WavOutputAdapter (documentation cleanup).

- Fixed: the opening line of `tests/unit/test_wav_output_adapter.py` now reads TC-WAV-001 to TC-WAV-007 (it still said 006). Comment-only change; the WAV tests pass (102 tests, Python 3.14), Ruff and format clean.

**Entry recorded by:** Claude (Owner Decision).

---

# Owner Decision — Reverb Decay Test Flaky on Hosted CI

**Date:** 2026-12-10
**Reported by:** Tim: `tests/unit/test_reverb_effect.py:252: AssertionError` when `ci.yml` runs.

- Cause: `test_fx_001_tail_energy_decays_over_time` compared four 0.5 s windows starting at 0.2 s, but the reverb ends at 1.1 s (0.1 s burst plus a 1.0 s decay). The last two windows held only floating-point rounding noise (about 1e-29), so `later < earlier` between them depended on the platform's FFT and NumPy build. It passed locally by chance and failed on hosted CI. This was a test defect, not a reverb defect.
- Fix: the windows are now four 0.2 s windows inside the tail (0.15 to 0.95 s), with a check that the last has real energy. They differ by roughly an order of magnitude each, and the ordering held for 200 seeds.
- Checked for similar fragility: the decay-time estimate (worst error 1.4 percent against a 15 percent limit over 90 runs), the seed-correlation test (worst 0.03 against 0.1), and the breathiness band test (minimum 0.9999999999999998 against 0.999). The other exact-zero assertions are on code paths that return the input unchanged, not on FFT output.
- Not reproduced on the hosted runner (Python 3.10, NumPy 2.2.6) from here; only the cause was confirmed locally. Tim to confirm on the next CI run.

**Evidence:** Ruff check and format clean, 2560 tests pass locally (Python 3.14, NumPy 2.4.3).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - Offline Renderer Tests

**Date:** 2026-12-10
**Scope:** Static review of `tests/unit/test_offline_renderer.py` against TDD section 27, TSD section 34, SAD 22, QA TC-RENDER-001 to 006, and RTM status. No tests were run. The test header marks the suite RED; `src/svs/composition/models.py` and `src/svs/composition/renderer.py` are absent, so execution and implementation behavior cannot yet be verified.

## Review

The proposed tests cover a wide end-to-end path: immutable composition models, event timing and pitch, range policies, ADSR/formants/breathiness/reverb, track mixing and pan, deterministic seeds, error context, and WAV output. Several useful lifecycle checks assert that voices are resolved before synthesis and that failures do not leave output files.

## Findings and recommendations

- **This suite is not executable evidence yet.** The imports fail because the composition models and renderer modules are missing, despite the test header's detailed behavioral contract. Keep the suite RED until implementation exists and a focused run passes.
- **The proposed behavior goes well beyond the current design text.** TDD section 27 and the referenced TSD/SAD sections do not yet specify the detailed event pipeline, seed derivation, voice lookup order, error wrapping, reverb tail padding, or render-to-WAV atomicity in the test header. Approve the `[DECISION]` items and put the accepted rules in TDD/QA before using the suite as a gate.
- **RTM coverage currently overstates implementation evidence.** The RTM marks SRS-CORE-001, SRS-API-004, SRS-SYN-005 and SRS-COMP-003 covered via renderer cases, while the renderer/model modules are absent and the suite is RED. Reconcile those rows with real implementation and passing test evidence; retain partial/GAP status where integration is still pending.
- **`render_to_wav` needs explicit test traceability.** The proposed test file has separate success, format, invalid-path, invalid-bit-depth, and failed-render cases for `render_to_wav`, but the QA offline-rendering cases stop at TC-RENDER-006 and do not clearly identify this API integration behavior. Add a dedicated QA/integration case or map these checks to the WAV/API cases and requirements they actually verify.
- **The scope boundary is useful and should remain explicit.** The tests intentionally take in-memory compositions with events already expressed in seconds; JSON parsing and beat-to-second scheduling are separate work. Keep those behaviors outside this suite unless the product scope changes.

## Recommendation

This is a comprehensive proposed renderer contract, not a test review of working implementation. Approve and document the open design decisions, align requirement and `render_to_wav` traceability, implement the missing composition modules, and then run the suite. Keep listening-quality acceptance separate from deterministic signal assertions. No runtime conclusions are asserted in this static review.

**Entry recorded by:** Grace.

---

# Owner Decision - Offline Renderer

**Date:** 2026-12-10
**Decision:** The Product Owner approved all five recommendations from Grace's offline renderer test review: keep the suite RED until implemented, document DECISIONS 1 to 8, set the overstated RTM rows to Partial, add TC-RENDER-007 for `render_to_wav`, and keep JSON parsing and scheduling outside this suite.

**Implementation:** `src/svs/composition/models.py` (`Track`, `Composition`) and `src/svs/composition/renderer.py` (`OfflineRenderer`: `render`, `render_to_wav`). Per event: solfège, range policy, phonetics, engine, formants, ADSR, breathiness. Per track: placement, summation, reverb with the tail kept. Master: `AudioMixer`. Vibrato is not rendered.

**Docs (Chuck):** TDD 27.3 (the approved rules), TSD 34.1, SAD 22.3, QA 13.3 (scope note, TC-RENDER-004 expected results, new TC-RENDER-007, scope tables), RTM (TC-RENDER-007 map and file rows). RTM statuses changed from Covered to Partial: SRS-CORE-001, SRS-API-004, SRS-SYN-005, SRS-COMP-003. SRS-CHOIR-001, SRS-CHOIR-003 and SRS-AUDIO-002 were updated (still Partial). SRS-REL-001 gains TC-RENDER-007.

**Test header:** `tests/unit/test_offline_renderer.py` changed from RED to GREEN (153 tests).

**Evidence:** Ruff check and format clean, Pyright 0 errors, 2713 tests pass locally (Python 3.14, NumPy 2.4.3). The suite was first validated against a scratch stub (153 pass), then against the implementation. Test fixes made on the way: `dict` has a callable `get`; C3 is below the alto range; Python `round` is half-to-even where the contract is half-up; frame quantization needed a one-frame tolerance.

**Open:** no JSON parser or scheduler; vibrato not rendered; peak reverb memory unmeasured; listening evaluations pending (formants, vibrato, breathiness, reverb, stereo placement); the `AudioBuffer`/`FormantProcessor` frame-guard decision; the wider stale "Covered" RTM rows; the 3.10 CI job and the reverb test fix are unconfirmed on hosted CI; the README is not updated; nothing is committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - OfflineRenderer

**Date:** 2026-12-10
**Scope:** Static review of `src/svs/composition/models.py`, `src/svs/composition/renderer.py`, `tests/unit/test_offline_renderer.py`, approved TDD 27.3, QA TC-RENDER-001 to 007, and RTM status. Tests were not rerun.

## Verification

- The missing models and renderer are now implemented, and the earlier review items are reflected in the approved contract: TC-RENDER-007 covers `render_to_wav`, traceability now marks renderer work partial where API/JSON/scheduler integration remains, and the tests clearly keep parsing/scheduling outside this renderer scope. The owner decision reports 153 focused tests and 2713 total tests passing, Ruff/format clean and Pyright with zero errors; I relied on that record and did not independently run checks.
- Static inspection finds the event pipeline, per-track voice resolution, contextual domain errors, deterministic seed derivation, mixer master stage and WAV write-after-render sequence consistent with TDD 27.3. Vibrato is explicitly deferred and signal assertions remain separate from listening acceptance.

## Remaining findings

- **Aggregate frame-limit validation happens after event rendering.** The renderer builds every event buffer and per-track mix before the master `AudioMixer` checks the total timeline against `MAX_FRAMES`. A composition with several valid, long events can therefore allocate a large amount of audio before the controlled over-limit error. Consider preflighting the full composition end frame (including configured reverb tails) before synthesis, and add a lowered-limit test that verifies the engine is not called when the aggregate timeline is already too long.
- **RTM status for SRS-CORE-003 remains `GAP`.** The approved SRS defines it as processing without real-time playback constraints, and the standalone offline renderer plus TC-RENDER cases now exist. Map the requirement to the relevant render tests and record an appropriately partial status while JSON/scheduling/public-interface work remains outstanding, or document why this requirement is intentionally out of scope.

## Recommendation

Final verification of the implemented offline-renderer flow is positive, subject to the aggregate preflight recommendation and correction or explanation of the SRS-CORE-003 traceability gap. Retain partial status for the integrations and listening evaluations listed in the owner decision. No tests were run for this review.

**Entry recorded by:** Grace.

---

# Owner Decision - Offline Renderer Final Verification Fixes

**Date:** 2026-12-10

**Grace's findings fixed:**
- **Aggregate frame limit:** `OfflineRenderer` now preflights each track's end frame (latest start plus duration, plus the reverb tail when the voice has reverb) against `MAX_FRAMES` before any synthesis, raising `AudioError` that names the track. Two regression tests lower the limit and check that the engine is never called, one of them for a timeline that fits only without the reverb tail. TDD 27.3 records the rule. A huge duration now fails this check before the per-event duration check.
- **SRS-CORE-003:** RTM changed from GAP to Partial, mapped to TC-RENDER-001, 002 and 007 (offline renderer for in-memory compositions; JSON, scheduler and public interfaces pending).

**Evidence:** Ruff check and format clean, Pyright 0 errors, 2715 tests pass locally (Python 3.14, NumPy 2.4.3).

**Open:** unchanged from the previous entry (no parser or scheduler, vibrato not rendered, reverb memory unmeasured, listening evaluations pending, `AudioBuffer`/`FormantProcessor` frame guard, hosted CI unconfirmed, README not updated, nothing committed).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Re-verification - OfflineRenderer Timeline Guard

**Date:** 2026-12-10
**Scope:** Rechecked the aggregate timeline preflight and SRS-CORE-003 RTM update against the renderer, focused regressions, TDD 27.3, and the owner decision above. Static review only; tests were not rerun.

## Verification

- The aggregate timeline finding is resolved for ordinary finite frame calculations. `_check_timeline()` runs after voice resolution but before event synthesis, accounts for the latest start plus duration and configured reverb tail, and the new lowered-limit tests assert the engine receives no calls when the limit would be exceeded.
- RTM now maps SRS-CORE-003 to TC-RENDER-001, 002 and 007 and marks it partial for the in-memory renderer while JSON, scheduling and public interfaces remain pending.
- The owner decision reports 2715 tests passing, Ruff/format clean and Pyright with zero errors. I relied on those recorded checks and did not rerun them.

## Remaining numeric edge

`MusicalEvent` permits any finite non-negative start and finite positive duration. In `_check_timeline()`, multiplying either by `sample_rate` can overflow to infinity for sufficiently large finite values; `_half_up()` then calls `math.floor(inf)`, which raises `OverflowError` instead of the contract's controlled `AudioError` for a timeline beyond `MAX_FRAMES`. Check scaled frame values for finiteness and/or against the frame limit before calling `_half_up()`, and add a regression using a finite extreme start or duration that confirms `AudioError` occurs before the engine is called.

## Recommendation

The previous aggregate-preflight and SRS-CORE-003 findings are resolved. Final verification remains conditional on handling numeric overflow in the new preflight so extreme finite timelines produce the documented controlled error. Renderer/API integration and the listening work listed in the owner decision remain partial. No tests were run for this review.

**Entry recorded by:** Grace.

---

# Owner Decision - Offline Renderer Re-verification Fix

**Date:** 2026-12-10

**Grace's finding fixed:** the timeline preflight scaled start and duration by the sample rate and rounded before checking them, so an extreme finite value overflowed to infinity and `math.floor` raised `OverflowError`. The preflight now converts through `OfflineRenderer._frames`, which raises `AudioError` (naming the track) when the scaled value is not finite or exceeds `MAX_FRAMES`, before rounding. Four regression cases (starts and durations from 1e305 to 1e308) check that `AudioError` is raised and the engine is never called.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 2719 tests pass locally (Python 3.14, NumPy 2.4.3).

**Open:** unchanged (no parser or scheduler, vibrato not rendered, reverb memory unmeasured, listening evaluations pending, `AudioBuffer`/`FormantProcessor` frame guard, hosted CI unconfirmed, README not updated, nothing committed).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Re-verification - OfflineRenderer Numeric Guard

**Date:** 2026-12-10
**Scope:** Rechecked the extreme finite timeline finding against `OfflineRenderer._frames()`, `_check_timeline()`, the new regression cases, TDD 27.3, and the RTM update. Static review only; tests were not rerun.

## Verification

- The numeric overflow issue is resolved. `_frames()` checks the sample-rate-scaled value for finiteness and against `MAX_FRAMES` before calling the half-up rounding helper; an extreme finite start or duration therefore raises a track-contextual `AudioError` instead of leaking `OverflowError`.
- Four regression cases cover extreme finite starts and durations and assert that the synthesis engine is not called. The aggregate timeline preflight still accounts for event end positions and reverb tails before synthesis.
- RTM maps SRS-CORE-003 to TC-RENDER-001, 002 and 007 and marks it partial for in-memory rendering. The owner decision reports Ruff/format clean, Pyright with zero errors, and 2719 tests passing; I relied on that recorded evidence and did not rerun checks.

## Recommendation

The previous aggregate preflight, SRS-CORE-003 traceability, and extreme-value error findings are resolved. Final static verification of the offline renderer is complete for the reviewed contract. JSON/scheduler/public API work, vibrato, listening acceptance, reverb-memory measurement, and the separate AudioBuffer/FormantProcessor guard decision remain open as recorded by the owner.

**Entry recorded by:** Grace.

---

# Grace Review - Composition Parser and Scheduler Tests

**Date:** 2026-12-11
**Scope:** Static review of `tests/unit/test_composition_parser.py` and `tests/unit/test_composition_scheduler.py` against QA TC-COMP-001 to 006 and TC-SCHED-001 to 005, TDD sections 27.2 and 28, relevant RTM entries, and the current composition package. Tests were not run.

## Review

The proposed suites are broad and thoughtfully partitioned. Parser cases cover JSON and decoded input, required and unknown fields, malformed and hostile numeric input, duplicate keys, file/UTF-8 failures, size/count/depth limits, beats conversion, immutability, error paths and an end-to-end fixture. Scheduler cases cover stable per-track ordering, simultaneous and overlapping events, exact timing preservation, pass-through metadata, idempotence, invalid types, large event counts, and beat conversion boundaries. These examples make important behavior explicit before implementation.

## Findings and recommendations

- **The suites are not currently executable.** Both headers correctly identify the parser and scheduler as proposed/RED, and `src/svs/composition/parser.py` and `src/svs/composition/scheduler.py` are absent. Imports therefore fail; the tests provide contract review material, not passing implementation evidence. Keep their status RED until the modules exist and focused runs pass.
- **The behavioral contracts need Product Owner approval before implementation.** The tests introduce detailed choices not settled by TDD section 28's recommended JSON structure: strict unknown/duplicate-key rejection and resource limits; empty parser collections; optional `time_unit` and beat conversion; `mapping_mode` restricted to `fixed_do`; which validations are deferred to rendering; precise error classes and field-path format; stable sorting; and the acknowledged effect of event reordering on per-index noise seeds. Record these decisions in TDD/QA, and confirm the accepted seed behavior in particular.
- **QA and RTM do not yet support a “Covered” claim.** RTM rows currently mark SRS-COMP-001, SRS-COMP-002, SRS-COMP-004 and SRS-COMP-006 Covered, while the production modules are absent and the suites are RED. Mark them GAP/Partial as appropriate until implementation and evidence exist; then map the individual parser and scheduler cases to the actual requirement scope. SRS-COMP-005 remains a gap, consistent with the test proposal rejecting unsupported mapping modes.
- **Align test contracts with QA wording.** QA TC-COMP-004 requests rejection of non-finite durations and TC-COMP-005 says invalid velocities may be rejected or handled according to the approved contract, while the proposed suite chooses strict rejection and specific errors. Make those decisions explicit in QA and TDD so there is one acceptance contract. Likewise clarify that JSON parser empty lists are allowed while the renderer rejects an empty renderable composition.
- **Tighten the test header and integration boundary after approval.** Replace “proposed/awaiting approval” only after the decisions are recorded, then update the RED status once implementation lands. Preserve the parser-to-scheduler-to-renderer integration check; the parser suite's baseline end-to-end test is useful, but it cannot substitute for isolated scheduler/parser cases or a successful focused test run.

## Recommendation

Accept the suites as a strong draft contract, subject to Product Owner decisions and cross-document alignment. Do not treat parser/scheduler requirements as implemented or verified yet: the source modules are absent, the imports cannot currently resolve, and no tests were run for this review. Re-review implementation and focused test output after the contracts are approved and modules are added.

**Entry recorded by:** Grace.

---

# Owner Decision - Composition Parser and Scheduler

**Date:** 2026-12-11
**Decision:** The Product Owner approved all five recommendations from Grace's parser and scheduler test review: keep the suites RED until implemented, record the contract (parser D1 to D7, scheduler D1 to D4) in TDD and QA, align the RTM, align the QA wording for TC-COMP-004 and TC-COMP-005, and keep the parser, scheduler and renderer integration check. Velocity stays required (no default); the seed effect of sorting is accepted.

**Implementation:** `src/svs/composition/scheduler.py` (`CompositionScheduler`: `beats_to_seconds`, `schedule`) and `src/svs/composition/parser.py` (`CompositionParser`: `parse`, `parse_data`, `parse_file`; limits `MAX_COMPOSITION_BYTES`, `MAX_TRACKS`, `MAX_EVENTS`). Fixture: `tests/fixtures/ascending_solfege.json`.

**Docs (Chuck):** TDD 27.4 (rules; 27.3 "not rendered yet" line corrected), TSD 30 pointer, SAD 22.4, QA 13.1 (scope note, TC-COMP-004 and TC-COMP-005 expected results, new TC-COMP-007, scope tables). RTM: SRS-COMP-001, 002, 003 and 004 Covered (SRS-COMP-004 unchanged); SRS-COMP-005 changed from GAP to Partial (fixed_do only); SRS-COMP-006 changed from Covered to Partial (`svs validate` pending); SRS-SEC-003 changed from Covered to Partial (dedicated TC-SEC-004 pending); TC-COMP-007 mapped.

**Test headers:** both suites changed from RED to GREEN (309 tests; the baseline integration test is now named for TC-COMP-007).

**Evidence:** Ruff check and format clean, Pyright 0 errors, 3028 tests pass locally (Python 3.14, NumPy 2.4.3). The suites were first validated against scratch stubs (309 pass), then against the implementation. One test fix: `NoteParser` normalizes flats to sharps ("Bb3" becomes "A#3").

**Open:** no render-from-file API function, CLI or packaging; measures and ticks not supported; vibrato not rendered; peak reverb memory unmeasured; listening evaluations pending; the `AudioBuffer`/`FormantProcessor` frame-guard decision; hosted CI unconfirmed; README not updated; nothing committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - Composition Parser and Scheduler

**Date:** 2026-12-11
**Scope:** Static verification of `src/svs/composition/parser.py`, `src/svs/composition/scheduler.py`, their unit tests, approved TDD 27.4, QA TC-COMP-001 to 007 and TC-SCHED-001 to 005, and the related RTM entries. Tests were not rerun.

## Verification

- The approved parser and scheduler contracts are recorded in TDD 27.4 and the QA scope note. The implementations provide the documented interfaces and behavior: strict schema and numeric validation with contextual errors and input limits; beat-to-second conversion; stable per-track sorting that retains simultaneous/overlapping events; and an immutable new composition result.
- Static review found the tests exercise the important edge cases and integration path, including malformed/hostile input, field paths, file errors, limits, order stability, invalid conversions, and parse→schedule→render. The modules and tests are present, and both test headers now report GREEN. The owner decision records 309 focused tests and 3028 total tests passing, plus Ruff/format clean and Pyright with zero errors. I relied on that recorded evidence and did not rerun checks.
- The RTM now maps the parser and scheduler coverage and appropriately leaves CLI validation partial and mapping mode partial. However, **SRS-CORE-001 and SRS-CORE-003 still describe JSON parsing and scheduling as pending**, despite the implemented modules and TC-COMP-007 parse→schedule→render integration test. Update those status notes to reflect the current integration; retain partial status for outstanding listening acceptance and public API/CLI work.

## Recommendation

Final static verification of the parser and scheduler is positive; no blocking implementation or test-coverage issue was found in the reviewed contract. The remaining action is RTM wording: remove the stale claim that JSON parsing and scheduling are pending from SRS-CORE-001 and SRS-CORE-003, while preserving the true outstanding work. No tests were run for this verification.

**Entry recorded by:** Grace.

---

# Owner Decision - Composition Parser and Scheduler Final Verification Fix

**Date:** 2026-12-11

**Grace's finding fixed:** RTM SRS-CORE-001 and SRS-CORE-003 no longer say JSON parsing and scheduling are pending. Both now cite TC-COMP-007 and describe parse, schedule and render as integrated and tested end to end. They stay Partial for vibrato, listening acceptance, the render-from-file API and the CLI.

**Evidence:** documentation change only; no code or tests changed (Ruff, Pyright and 3028 tests as recorded in the previous entry).

**Open:** unchanged (no render-from-file API, CLI or packaging; measures and ticks unsupported; vibrato not rendered; reverb memory unmeasured; listening evaluations pending; `AudioBuffer`/`FormantProcessor` frame guard; hosted CI unconfirmed; README not updated; nothing committed).

**Entry recorded by:** Claude (Owner Decision).

---

# Gayle Project Progress and Health Assessment

**Date:** 2026-12-11
**Role:** Gayle — Project Manager & Project Advisor
**Scope:** Repository and documentation snapshot at `d083227` (`feat: add composition parsing and scheduling`), current working tree, README, RTM, CI configuration, team charter, and recent owner/review records. This is a read-only project assessment apart from this requested log entry. No tests or CI jobs were run.

## Progress summary

SVS has progressed from foundational domain and DSP work to a functioning **offline composition rendering core**. The repository contains note/frequency and Fixed-Do mapping, phonetic resolution, voice profiles and range policies, audio/event models, additive synthesis, formant/envelope/breathiness processing, vibrato curve generation, reverb, mixing, WAV writing, immutable composition models, strict JSON composition parsing, beat conversion and stable scheduling, and an `OfflineRenderer`. The parser/scheduler work is integrated with the renderer through a baseline composition test case. Four voice profile files are present.

The latest committed change is `d083227`, which is also the current local `development` and `feat-publicAPI` tip. The recorded implementation evidence in the README and owner log is 3,028 passing tests on Python 3.14 with NumPy 2.4.3, Ruff lint/format clean and Pyright reporting zero errors. The CI workflow is configured to run lint, format, Pyright and tests on Ubuntu for Python 3.10 and 3.14. This assessment did not rerun any checks, and the handoff history says hosted CI confirmation is outstanding; the local evidence should therefore be read as owner-reported, not independently verified here.

## Current work and delivery status

- **Public API is the visible next development slice, but remains at test proposal.** `tests/unit/test_public_api.py` is currently untracked and marks itself RED; it says `svs.api`, package exports and an API QA section are not yet in place. No API implementation or CLI module is present under `src/svs`. The contract is detailed but still labels its decisions proposed and awaiting Product Owner approval. It should not be reported as implemented or accepted.
- **The end-to-end core is useful but not yet the specified MVP product.** The renderer can produce an in-memory composition buffer and `render_to_wav` can export a rendered composition, while parser and scheduler feed the renderer. However, there is no supported public facade, CLI, installable package metadata or declared runtime dependency set. A user-facing/API-and-command workflow is therefore not complete.
- **Audio quality and product acceptance remain open.** Vibrato is a standalone frequency curve not consumed by an oscillator. The signal-based tests do not establish that formants, breathiness, reverb, vibrato or stereo placement sound acceptable. The recorded reverb memory estimate at maximum workloads is material (about 1.5–2 GB peak) and has not been measured. No listening sign-off is recorded.
- **Some product scope remains deliberately future or undefined.** Real-time playback, device MIDI, measures/ticks, movable/chromatic mapping beyond the fixed-do baseline, ensemble humanization and future SBC/embedded support are not current MVP deliveries. SBC/embedded documentation labels that work future and unapproved.

## Project health and risks

The project is in a strong implementation position for the offline synthesis engine and has substantial automated coverage. The primary delivery risk is the gap between that core and a consumable MVP: API, CLI, packaging/runtime dependency declaration, and listening acceptance are still absent. A second risk is that the requirements traceability matrix is not a reliable single source of delivery status yet. For example, it marks SRS-API-002 and SRS-API-005 Covered even though the facade is absent, and marks CLI requirements Covered despite no CLI implementation. In the other direction, some rows still describe capabilities as unintegrated although the offline renderer now applies envelope, formant, breathiness and reverb processing. These inconsistencies can misstate both progress and remaining work.

README status text also needs reconciliation: it describes several processors, mixer and WAV output as not integrated, then later describes the renderer integrating them. Its current 3,028-test count is an owner-reported baseline and predates the untracked public-API test file; do not present it as the current result of that new work.

## Recommended priorities for Tim and Grace

1. Review the proposed public API contract and its decisions against the approved PRD/SRS/TDD, then have the Product Owner accept or revise scope before the API test suite becomes an implementation gate.
2. Complete and verify the API slice, then decide/plan CLI and packaging as explicit MVP work. Update the RTM as each capability gains implementation and test evidence; do not equate a planned QA case with a delivered capability.
3. Reconcile the RTM and README with the current renderer implementation and actual API/CLI state. Preserve `Partial` for genuine integration, listening, or user-facing gaps and remove `Covered` claims that only have test plans or lower-level component coverage.
4. Schedule listening acceptance and a measured reverb memory assessment before claiming product/audio acceptance. Keep real-time, MIDI-device and embedded work outside the MVP unless scope is explicitly changed.
5. Confirm hosted CI on both configured Python versions and refresh the total test count after the public API work lands.

## Overall assessment

**Status: core implementation substantially advanced; MVP delivery remains in progress.** The repository has a broad, tested offline audio pipeline and composition path, but the key user-facing interfaces and packaging are not implemented, and subjective audio acceptance is outstanding. The most useful management action is to focus the next milestone on the public API and executable delivery path while bringing the status documents back into line with actual code and evidence. These are advisory priorities, not engineering assignments or Product Owner decisions.

**Evidence caveat:** Working tree status showed only the new `tests/unit/test_public_api.py` as untracked at assessment time; current branch tip was `d083227`. CI/test claims above come from repository records and were not independently re-run.

**Entry recorded by:** Gayle.

---

# Grace Review - Public API Tests

**Date:** 2026-12-11
**Scope:** Static review of the proposed `tests/unit/test_public_api.py` against the existing renderer, scheduler, parser, registry and WAV writer, plus SRS-API-001 to 005 and the API design in TDD 34 and TSD 38. No tests were run.

## Review

The proposal gives the API a useful, testable facade shape: voice discovery and lookup, note validation and Fixed-Do mapping, single-note synthesis, composition/file rendering, and WAV export. It generally reuses existing components rather than specifying new synthesis behavior. The cases cover output types, determinism, validation, voice range policy, scheduling, beat input, WAV properties, and exception families, including a public-name end-to-end flow.

The suite is **not executable evidence yet**. The file marks itself RED; `src/svs/api.py` is absent and `src/svs/__init__.py` currently exports no facade or public symbols. The API cases also have no corresponding QA section or approved TC-API-001 to 008 definitions in `docs/QA_TEST_PLAN.md`.

## Findings and recommendations

- **Approve the API decisions before implementation.** The tests define material observable choices: one facade and exact exports; mapping `load_voice` to `get_voice` and `render_sequence` to `render_composition`; inclusion of `map_solfege`; registry snapshot behavior; repository-local default voice path; how `synthesize_note` routes through the renderer (including range policy and reverb tail); implicit scheduling for composition rendering; no combined render-and-write method; and the all-public-errors-in-the-`SVSError`-tree rule. Record Product Owner decisions in TDD and QA before treating these assertions as acceptance criteria.
- **Resolve naming and requirement traceability.** SRS-API-001 lists `render_sequence` and `load_voice`, while TDD 34/TSD 38 use `render_composition` and `get_voice`; SAD also includes `map_solfege`. Decide whether the facade is a thin one-name mapping or must preserve SRS names, then align SRS/TDD/TSD/SAD/QA/RTM. Add QA cases for the proposed TC-API-001 to 008 and map them to the API requirement rows. Avoid counting registry/renderer tests as proof of a public API that does not yet exist.
- **Make the default voice-location contract compatible with distribution.** The proposed default points into the repository's `config/voices`, while the package has no build metadata or package-resource strategy. This works in a checkout but is not a portable installed-package default. Either make the API require an explicit voice directory until packaging is approved, or define and test how voice profiles are included and found in an installed distribution. Keep the default-path test scoped to the chosen distribution contract.
- **Bound the universal error promise.** DECISION 7 says every invalid public argument must avoid native exceptions. The cases cover many ordinary wrong types, but not every parameter for every method (for example invalid `seed`/`clipping` on `render_file`, and invalid `seed` on `render_composition`). Add parameterized coverage for each public option and clarify that the guarantee covers supported ordinary Python inputs; arbitrary user objects whose conversion hooks raise are not under API control. Continue asserting errors are `SVSError` subclasses and messages identify the relevant argument.
- **Keep API-level scope separated from lower-level acceptance.** The equality checks against `OfflineRenderer`, `CompositionParser`, `CompositionScheduler` and `WavOutputAdapter` are good delegation checks. They do not replace those components' focused tests or manual audio-quality acceptance. The velocity/pitch signal checks and deterministic WAV test are useful, but should not be presented as listening sign-off.
- **Confirm exported surface and compatibility policy.** The exact `__all__` assertion is a strong public contract and makes every future export a compatibility decision. Approve that intentionally; ensure the exported exception list is complete for supported API failures and document how API additions/deprecations are managed.

## Recommendation

Accept this as a strong draft test contract, pending Product Owner approval and cross-document alignment. Add the API requirements and TC-API cases to QA/RTM, resolve the method-name and default-resource decisions, and fill the parameter-validation gaps before implementation starts. Keep the suite RED until `svs.api` and package exports exist and a focused test run passes. No runtime verification or test execution was performed for this review.

**Entry recorded by:** Grace.

---

# Owner Decision - Public API

**Date:** 2026-12-11
**Decision:** The Product Owner approved all six recommendations from Grace's public API test review: approve DECISIONS 1 to 8 and record them in TDD and QA; map `load_voice` to `get_voice` and `render_sequence` to `render_composition` (no duplicate methods) and add TC-API-001 to 008 with RTM rows; keep the repository `config/voices` default as an interim for source checkouts, with a `ConfigurationError` asking for a directory elsewhere; bound the error guarantee to ordinary Python inputs and cover every option; keep delegation checks separate from listening acceptance; approve the exact `svs.__all__` with an additions-compatible, removals-need-approval policy. Gayle's RTM point is handled for the API rows now; the CLI and other stale rows are a separate reconciliation pass.

**Implementation:** `src/svs/api.py` (`SolfegeVoiceSynthesizer`: `list_voices`, `get_voice`, `validate_note`, `map_solfege`, `synthesize_note`, `render_composition`, `render_file`, `export_wav`; `DEFAULT_VOICES_DIRECTORY`) and `src/svs/__init__.py` (the exports).

**Tests (Colin):** `tests/unit/test_public_api.py` changed from RED to GREEN (257 tests). Added per Grace: seed, channels and clipping coverage for `render_composition` and `render_file`, a bit-depth leak check, the no-checkout default-path error, and header notes on the error guarantee, the export policy and the delegation scope.

**Docs (Chuck):** TDD 34.1 (the approved rules), SRS-API-001 and SAD 25 name-mapping sentences, QA 13.4 (TC-API-001 to 008, scope note, scope tables), RTM (TC-API map and API traceability table). RTM statuses: SRS-API-001, 003 and 004 changed to Covered (SRS-API-001 and 003 from GAP, SRS-API-004 from Partial); SRS-API-002 and 005 keep Covered, now backed by TC-API cases; SRS-AUDIO-002 stays Partial (CLI pending).

**Evidence:** Ruff check and format clean, Pyright 0 errors, 3285 tests pass locally (Python 3.14, NumPy 2.4.3). The suite was first validated against a scratch stub (235 pass), then against the implementation, then extended (257).

**Observation for Grace and Tim (no change made):** `OfflineRenderer.render` validates `channels` and `clipping` only in the final mixer stage, after all synthesis. An invalid value (or an unknown voice, which is checked first) is therefore reported only after a full render. This is a correctness-preserving ordering but wastes work on long compositions; a cheap up-front check in the renderer would fix it. It is a change to a verified component, so it is left for a decision.

**Open:** the CLI and packaging; the stale CLI and other "Covered" RTM rows and the README status text (a separate reconciliation pass); late `channels`/`clipping` validation; vibrato not rendered; peak reverb memory unmeasured; listening evaluations pending; the `AudioBuffer`/`FormantProcessor` frame-guard decision; hosted CI unconfirmed; README not updated for the API; nothing committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - Public API

**Date:** 2026-12-11
**Scope:** Static verification of `src/svs/api.py`, `src/svs/__init__.py`, `tests/unit/test_public_api.py`, approved TDD 34.1, QA TC-API-001 to 008, and API RTM rows. Related WAV/export traceability was also checked. Tests were not rerun.

## Verification

- The facade implements the approved operations and delegates to the existing voice registry, note parser, Fixed-Do mapper, composition parser/scheduler, offline renderer and WAV adapter. Composition rendering schedules before rendering; file rendering parses and then uses the same path. The source-checkout default voice path and controlled error when it is unavailable match the approved interim distribution contract.
- `svs.__init__` exports the approved `SolfegeVoiceSynthesizer`, models, buffer and exception set. Static inspection found the implementation consistent with the approved ordinary-input error boundary and no duplicate `load_voice` or `render_sequence` aliases.
- The earlier review findings are addressed: decisions are recorded in TDD 34.1; the API methods are aligned across the SRS/design docs; QA defines TC-API-001 to 008; RTM maps those cases; error-option tests now cover seed, channels, clipping and bit depth; and exact exports have an additions-compatible/removals-approved policy. The owner decision reports 257 public API tests and 3,285 total tests passing, Ruff/format clean and Pyright with zero errors on Python 3.14 / NumPy 2.4.3. I relied on that recorded evidence and did not rerun checks.

## Remaining documentation finding

QA section 14.1 still says renderer and `export_wav()` API integration are later work and that these requirements remain partial pending those integrations. That statement is stale: `OfflineRenderer.render_to_wav` and `SolfegeVoiceSynthesizer.export_wav` are implemented and separately covered by TC-RENDER-007 and TC-API-006. Keep TC-WAV-001 to 007 scoped to the standalone adapter, but revise the note to point to those integration tests and leave only the CLI integration pending. Reconcile adjacent RTM descriptions for output channels, clipping and stereo placement where they still say renderer/WAV integration is pending; listening acceptance may remain partial.

## Recommendation

Final static verification of the public API is positive for the approved contract; no blocking implementation or test gap was found in the reviewed API suite. The outstanding follow-up is documentation-only: correct the stale WAV scope and related RTM status descriptions. CLI, packaging, hosted CI confirmation and listening acceptance remain open at project level. No tests were run for this verification.

**Entry recorded by:** Grace.

---

# Owner Decision - Public API Final Verification Fix

**Date:** 2026-12-11

**Grace's finding fixed (documentation only):** QA 14.1 no longer says renderer and `export_wav()` integration is later work; it now points to TC-RENDER-007 and TC-API-006 and leaves only the CLI pending, with TC-WAV-001 to 007 still scoped to the standalone adapter. Adjacent RTM rows reconciled: SRS-CORE-001 and SRS-CORE-003 (the render-from-file API is no longer pending; TC-API-005 added), SRS-AUDIO-003, SRS-AUDIO-004 and SRS-AUDIO-005 (renderer, WAV and API integration cited; CLI option pending), SRS-CHOIR-004 (voice pan applied in the renderer, TC-RENDER-003 added; listening evaluation pending). All stay Partial.

**Evidence:** documentation change only; no code or tests changed (Ruff, Pyright and 3285 tests as recorded in the previous entry).

**Open:** unchanged (the CLI and packaging; the wider RTM and README reconciliation pass, including the CLI "Covered" rows; late `channels`/`clipping` validation; vibrato not rendered; reverb memory unmeasured; listening evaluations pending; the `AudioBuffer`/`FormantProcessor` frame guard; hosted CI unconfirmed; README not updated for the API; nothing committed).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - CLI Tests

**Date:** 2026-12-11
**Scope:** Static review of the proposed `tests/unit/test_cli.py` against TDD 35, TSD 39, SAD 26, SRS-CLI-001 to 004, the existing Python API, and QA TC-CLI-001 to 005. Tests were not run.

## Review

The proposed suite describes a practical thin CLI over the public API: `sing`, `render`, `validate` and `voices`. It covers WAV metadata and parity with the API, command options, deterministic output, beat-based input, voice validation, no-synthesis validation, safe handling of output files, malformed and missing inputs, usage/help behavior, stdout/stderr, exit codes, repeated calls, and process behavior through `python -m svs`. This is a useful draft contract and includes meaningful integration coverage.

The suite is **not executable yet**. The header marks it RED; neither `src/svs/cli.py` nor `src/svs/__main__.py` exists. The current QA plan describes TC-CLI-001 to 005 but does not yet define the proposed TC-CLI-006 (exit codes and streams) or TC-CLI-007 (module entry point).

## Findings and recommendations

- **Approve the observable CLI contract before implementation.** The tests add significant behavior beyond the general design: `main(argv)` returns 0/1/2/3 and never calls `sys.exit`; no packaged `svs` command yet; only `python -m svs` is supported; option abbreviations and positional composition paths are rejected; API/domain errors are one-line `error:` messages on stderr while usage errors use code 2 and internal errors code 3; exact success output formats; `validate` checks voice existence and Fixed-Do mapping but not ranges or render-time limits; and failed commands preserve existing output files. Record these choices in TDD and QA with Product Owner approval.
- **Reconcile command examples and interface requirements.** SRS and TSD examples use `svs ...`, while the proposal treats that syntax as shorthand for `python -m svs` because a console script requires packaging. Clarify this in authoritative docs so users are not told to run a command that is not installed. Keep packaging and the console entry point an explicit later decision.
- **Add all proposed cases to QA and map the requirements.** Expand QA 14.2 with TC-CLI-006/007 and the approved exit-stream, module-execution, output-safety and validation-only expectations. Map the new cases and implementation evidence in RTM. Current RTM rows list SRS-CLI-001 to 004 as Covered even though there is no CLI code and the test file is RED; downgrade them to GAP/Partial until implementation and focused tests pass. The same applies to SRS-COMP-006/CLI validation coverage and SRS-AUDIO-002/CLI WAV integration.
- **Preserve the API boundary and clarify validation semantics.** The tests correctly check that validation does not synthesize and intentionally leaves range checks to rendering. Document that `validate` checks parser schema, known voice IDs and Fixed-Do mappability, and does not guarantee the composition will render (for example, range or timeline checks can still fail later). Ensure command options are forwarded to the API rather than duplicating domain validation.
- **Tighten negative-path coverage and semantics.** The suite covers many malformed numbers and failures, but specify whether syntactically valid yet out-of-range settings (sample rate, bit depth, channels, velocity, seed) are domain errors with exit code 1 while malformed numeric syntax is a usage error with code 2. Add file-preservation coverage for a write-stage failure as well as render failure, unless the WAV adapter's atomic-write regression is explicitly accepted as sufficient delegation coverage. Define the guarantee for ordinary exceptions while avoiding an unbounded promise to suppress process-level interrupts such as `KeyboardInterrupt`.

## Recommendation

Accept the CLI suite as a strong proposed contract, pending Product Owner approval and alignment with QA/TDD/TSD/RTM. Keep the tests RED until the CLI module and module entry point are implemented and focused tests pass. Do not report CLI requirements as covered based on proposed tests. No test execution or runtime verification was performed for this review.

**Entry recorded by:** Grace.

---

# Owner Decision - CLI

**Date:** 2026-12-11
**Decision:** The Product Owner approved all five recommendations from Grace's CLI test review: approve the observable contract (DECISIONS 1 to 7: `main(argv)` returns the exit code, `python -m svs` only, named options with `--input`, no abbreviations, exit codes 0/1/2/3, one-line `error:` messages, the output formats, the `validate` scope, file safety) and record it in TDD and QA; reconcile `svs ...` as shorthand for `python -m svs` until packaging is approved; add TC-CLI-006 and 007 and map the RTM on evidence; document the `validate` semantics and forward options to the API; and tighten the negative paths (syntax errors are exit 2, well-formed out-of-range values are exit 1, a write-stage failure test, and no promise to catch `KeyboardInterrupt`).

**Implementation:** `src/svs/cli.py` (`main`, `build_parser`; commands `sing`, `render`, `validate`, `voices`) and `src/svs/__main__.py`. The CLI uses only `SolfegeVoiceSynthesizer` and `CompositionParser` (for `validate`).

**Tests (Colin):** `tests/unit/test_cli.py` changed from RED to GREEN (102 tests, including 4 that run `python -m svs` in a subprocess). Added per Grace: a write-failure case for `sing` (existing file and no temporary file preserved) and for `render` (no file created), a `KeyboardInterrupt` pass-through test, a syntax-versus-value exit-code test, and header notes on argument semantics and the `validate` limit.

**Docs (Chuck):** TDD 35.2, a shorthand note in TSD 39, SRS-CLI and SAD 26, QA 14.2 (scope note, TC-CLI-006 and 007, scope tables), RTM (CLI traceability rows). RTM statuses: SRS-CLI-002, 003 and 004 Covered with their evidence; SRS-CLI-001 changed from Covered to Partial (module entry only, no installed command); SRS-COMP-006 changed from Partial to Covered (with the render-time range note); SRS-AUDIO-002, 003, 004 and 005 changed from Partial to Covered now that the CLI options exist (format, sample rate, channels, clipping); SRS-AUDIO-006 (gain) unchanged.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 3387 tests pass locally (Python 3.14, NumPy 2.4.3). The suite was first validated against a scratch stub (95 pass), then against the implementation, then extended (102).

**For Grace and Tim (no change made):** (1) `sing` errors from the API carry the internal prefix `track 'note', event 0:`, which is accurate but not helpful to CLI users; stripping it is an API change. (2) `OfflineRenderer.render` validates `channels` and `clipping` only in the final mixer stage, so `render --channels 3` fails after a full render. (3) The AUDIO-002 to 005 promotion rests on format and signal tests, not listening acceptance; Grace should confirm that reading of those requirements.

**Open:** packaging and an installed `svs` command; the wider RTM and README reconciliation pass; README not updated for the CLI; vibrato not rendered; peak reverb memory unmeasured; listening evaluations pending; the `AudioBuffer`/`FormantProcessor` frame-guard decision; hosted CI unconfirmed; nothing committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - CLI Implementation

**Date:** 2026-12-11
**Scope:** Static review of `src/svs/cli.py`, `src/svs/__main__.py`, `tests/unit/test_cli.py`, approved TDD 35.2, QA TC-CLI-001 to 007, SRS-CLI-001 to 004, and relevant RTM rows. Tests were not rerun.

## Review

The implementation follows the approved thin-layer design. The four commands delegate to `SolfegeVoiceSynthesizer` and `CompositionParser`; the module entry point calls `main`; `argparse` abbreviations are disabled; syntax errors, SVS errors and unexpected exceptions map to the agreed exit codes and streams; and process-level interrupts are allowed through. `validate` checks the parser schema, voice IDs and Fixed-Do mapping without synthesis. Rendering completes before export, and the WAV adapter's atomic write behavior is exercised through CLI write-failure tests.

The tests now cover both `main(argv)` and subprocess execution through `python -m svs`, plus the cases added from the prior review. The owner decision reports 102 CLI tests and 3,387 total tests passing, Ruff/format clean and Pyright with zero errors on Python 3.14 / NumPy 2.4.3. I relied on those recorded checks and did not rerun them.

## Findings and recommendations

- **Core CLI verification is positive.** The implementation and current TDD/QA contract align on commands, output behavior, option forwarding, validation-only scope, no-traceback handling, error-versus-usage exit codes, write safety and the `python -m svs` invocation. No blocking correctness issue was found in this static review. SRS-CLI-001 appropriately remains Partial because there is no installed console command until packaging is approved; SRS-CLI-002 to 004 have direct command coverage.
- **The RTM still describes the CLI as pending in two core requirement notes.** SRS-CORE-001 and SRS-CORE-003 say the CLI is pending, although TDD 35.2, TC-CLI-001 to 007 and the implementation now include it. Update those notes to say the module CLI is integrated, while keeping the requirements Partial for the uninstalled console script (if required by the accepted scope), vibrato and listening acceptance. Do not imply packaging is complete.
- **Strengthen the clipping option assertion.** `test_cli_002_the_seed_and_clipping_options_are_applied` confirms that seeded WAV files differ and that the `hard_clip` command exits successfully, but does not inspect the `hard_clip` file or compare it with the API result. Add a measurable assertion that hard clipping bounds samples to full scale or that the output matches the equivalent API-rendered/exported file. The implementation forwards `args.clipping` correctly, so this is a coverage improvement rather than a found code defect.
- **Keep the late render-option validation as a non-blocking efficiency concern.** The CLI forwards channel and clipping values to the API as designed. The renderer validates these options at its final mix stage, so a syntactically valid but invalid channel/clipping value can fail after synthesis work. This is correctness-preserving and was already recorded as an owner observation; consider preflight validation only if the owner chooses to optimize this path.
- **Do not overstate coverage from tests alone.** The current matrix reasonably keeps SRS-CLI-001 partial for lack of an installed command. Audio export/sample rate/channels/clipping are covered at the CLI/API/component contract level; these signal/file assertions do not constitute listening acceptance. Keep listening status separate.

## Recommendation

Accept the CLI implementation against the approved module-based CLI contract, subject to the RTM wording correction and the focused hard-clipping assertion. Packaging and an installed `svs` console command remain out of scope until approved; hosted CI confirmation and the project-level listening evaluations also remain open. No tests were run for this review.

**Entry recorded by:** Grace.

---

# Owner Decision - CLI Implementation Review Fixes

**Date:** 2026-12-11

**Grace's findings fixed:**
- **RTM wording:** SRS-CORE-001 and SRS-CORE-003 no longer say the CLI is pending. Both now cite TC-CLI-002 and say the `python -m svs` CLI is integrated and tested end to end; they stay Partial for vibrato (SRS-CORE-001), listening acceptance and the uninstalled console command (packaging is not claimed).
- **Clipping coverage:** the previous test only checked a successful exit. New `test_cli_002_the_clipping_option_is_applied_to_a_loud_composition` renders a twelve-track loud composition with `--clipping hard_clip`, compares the file byte for byte with the API's `hard_clip` export, checks that it differs from the default `normalize` output, and reads the WAV back to confirm samples reach full scale (32767).

**Not changed (Grace marked non-blocking):** late `channels` and `clipping` validation in the renderer, left for the Product Owner to decide.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 3388 tests pass locally (103 CLI tests; Python 3.14, NumPy 2.4.3).

**Open:** unchanged (packaging and an installed `svs` command; the wider RTM and README reconciliation pass; README not updated for the CLI; late render-option validation; vibrato not rendered; reverb memory unmeasured; listening evaluations pending; the `AudioBuffer`/`FormantProcessor` frame guard; hosted CI unconfirmed; nothing committed).

**Entry recorded by:** Claude (Owner Decision).

---

# Owner Decision - Reconciliation Pass

**Date:** 2026-12-11

**Scope:** documentation only (RTM, QA plan, TDD, README). No source or test changes.

**Method:** an audit script compared every RTM requirement row with the TC ids referenced in test files and defined in the QA plan. All cited TC ids exist in the QA plan. 27 rows marked Covered cite cases that no test references.

**Status changes (judgment calls for Grace and the Product Owner to check):**
- **Covered, annotated "dedicated case not yet written":** SRS-SOL-004, SRS-VOICE-004, SRS-API-005, SRS-ERR-001, SRS-ERR-004, SRS-REL-001, SRS-REL-002, SRS-REL-003. Implemented tests assert the behavior in other suites.
- **SRS-SEC-002:** re-mapped to TC-COMP-002, TC-COMP-003, TC-API-007, TC-CLI-005 and TC-CLI-006; stays Covered.
- **Covered to GAP (logging is not implemented):** SRS-LOG-001, 002, 003.
- **Covered to Partial:** SRS-PERF-002, SRS-PERF-004, SRS-MAINT-002, SRS-PORT-001, SRS-PORT-002, SRS-SEC-001.
- **Partial rows refreshed** (renderer now applies formants, envelope, breathiness and reverb; TC-RENDER-001 added; still Partial for listening evaluation): SRS-SYN-003, SRS-SYN-004, SRS-EXP-003, SRS-EXP-005.

**Stale text fixed:** RTM component map rows and the section 43 summary note (now states it is the intended baseline, not delivery status); QA scope notes for ADSR, breathiness, effects and mixer; TDD status notes for the envelope, breathiness, effects, mixer, WAV adapter and additive engine; README "not yet applied/used" wording.

**Evidence:** Ruff check and format clean, Pyright 0 errors, 3388 tests pass locally (docs-only change; Python 3.14, NumPy 2.4.3). Not run on hosted CI.

**Open:** unchanged (packaging and an installed `svs` command; late render-option validation; vibrato not rendered; reverb memory unmeasured; listening evaluations pending; the `AudioBuffer`/`FormantProcessor` frame guard; hosted CI unconfirmed; nothing committed).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Verification - RTM and README Reconciliation Pass

**Date:** 2026-12-11
**Scope:** Static verification of the documentation-only reconciliation recorded above, focusing on RTM requirement statuses and mappings, README implementation/status text, component integration notes in TDD/QA, and recorded source/test evidence. No tests were run.

## Verification

- The RTM pass makes a useful correction to the former “Covered” overclaims. It marks logging gaps explicitly, moves performance/configuration/platform/security rows to Partial where measurements, implementations or dedicated tests are absent, and refreshes renderer integration for forms/envelope, reverb and breathiness while retaining Partial for listening acceptance. The updated CLI/core, composition, API and audio rows generally match the implementation now present. The owner reports an audit compared RTM test-case IDs against the test files and QA definitions; I did not rerun that audit or tests.
- The design and QA edits correctly distinguish the standalone additive engine and DSP components from the offline renderer that composes them. The mixer, WAV adapter, API and module CLI are described as integrated; vibrato, listening work, packaging and an installed console command remain open. README also now documents the API and `python -m svs` commands, and its 3,388 test count matches the latest owner-reported local result.
- **The README is not fully reconciled yet.** In the same status paragraph that now documents the CLI, it still says “There is no CLI” (twice), and says audio mixing, gain and clipping requirements remain partial until stereo listening evaluation. The latter is too broad: RTM treats audio export/sample-rate/channels/clipping as covered by file/signal tests, while choir mixing and stereo placement remain partial for listening acceptance. Replace the contradictory CLI wording and distinguish those objective signal requirements from the listening-dependent choir/stereo requirements. Clarify that `SRS-CLI-001` is partial because the installed console script is not packaged, while core pipeline requirements remain partial for their actual outstanding work (vibrato/listening).

## Recommendation

The reconciliation is substantially accurate and improves traceability; I do not see a blocking mismatch in the refreshed RTM statuses or component integration notes. Keep the reconciliation open until the README removes the false “no CLI” statements and narrows its listening-dependent partial-coverage statement. The updated RTM should remain the status source for each requirement, with owner-reported test evidence distinguished from hosted CI and listening acceptance. No tests or audit scripts were run for this verification.

**Entry recorded by:** Grace.

---

# Owner Decision - Reconciliation Verification Fixes

**Date:** 2026-12-11

**Grace's finding fixed (README only):**
- The status paragraph no longer says "There is no CLI". It now states that SRS-CLI-001 is partial because no installed console command is packaged, and that SRS-CORE-001 and SRS-CORE-003 are partial for vibrato not being rendered and pending listening evaluations. It also keeps the earlier note that measures-and-ticks timing is not supported.
- The mixer sentence now separates signal-level behavior (sample rate, channels, gain, clipping protection; covered by file and signal tests) from the choir requirements (simultaneous voices, stereo placement), which stay partial until a listening check.

**Evidence:** documentation-only change; the test suite was not rerun after this edit (last local result: 3388 passed).

**Open:** unchanged (packaging and an installed `svs` command; late render-option validation; vibrato not rendered; reverb memory unmeasured; listening evaluations pending; the `AudioBuffer`/`FormantProcessor` frame guard; hosted CI unconfirmed; nothing committed).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - Documentation Reconciliation Pass

**Date:** 2026-12-11
**Scope:** Final static verification of the RTM and supporting README, QA, TDD, SRS, SAD and TSD reconciliation, including the corrections requested in my prior review. No tests or reconciliation audit scripts were run.

## Verification

- The two README issues from my prior review are corrected. It now describes the usable `python -m svs` interface and identifies the missing installed console command as the reason `SRS-CLI-001` remains Partial. It no longer says that no CLI exists. It also distinguishes signal-level mixer coverage from choir and stereo-placement listening acceptance.
- The RTM rows agree with that distinction: WAV export, sample rate, output channels and clipping protection are Covered; master gain remains Partial; choir mixing and stereo placement remain Partial pending listening acceptance. CLI/core rows correctly retain their packaging, vibrato and listening limitations. The integration rows describe parser, scheduler, renderer, API and module CLI as integrated, and retain signal/listening and performance gaps where applicable.
- The QA mixer scope note had still grouped all mixer-related requirements under a broad listening-dependent partial statement. I clarified it to state that signal measurements cover objective behavior such as gain and clipping, while choir mixing and stereo placement remain Partial pending listening acceptance. Other reviewed QA scope notes distinguish standalone processor tests from renderer integration and human listening acceptance.
- The earlier RTM status corrections remain coherent on inspection: unimplemented logging is GAP; performance, general configuration, platform audio and local-processing security are Partial where measurement, implementation or dedicated cases are absent; effect and vocal-timbre requirements remain Partial where listening or memory evidence is outstanding.

## Recommendation

The documentation reconciliation is verified and internally consistent for the reviewed areas. Treat test counts, lint/type-check results and the RTM case audit as owner-reported evidence; this verification was static. Hosted CI and manual listening acceptance remain unconfirmed, and the open items recorded in the owner decision remain open. The QA scope clarification above was a documentation-only correction; no tests were run.

**Entry recorded by:** Grace.

---

# Grace Review - Packaging Tests

**Date:** 2026-12-11
**Scope:** Static review of `tests/unit/test_packaging.py` and its alignment with the current project configuration, QA plan, TDD, RTM and source implementation. Tests were not run.

## Review

- The suite covers a useful packaging boundary: project metadata and dependency separation, build backend, CLI entry point, version consistency, `py.typed`, wheel contents and metadata, packaged voice profiles, imports/default voices from an isolated target install, `python -m svs`, and continued source-checkout behavior. Building from a temporary source copy and testing away from the checkout are good isolation choices.
- **The suite is explicitly proposed and RED, not an approved baseline.** Its header says the packaging decisions await Product Owner approval; QA labels TC-PKG-001 to 007 as new/proposed, but they are not yet defined in QA, and the RTM still marks SRS-MAINT-004 as GAP and SRS-CLI-001 Partial. Do not treat the proposed assertions as accepted product requirements until those decisions and traceability rows are approved.
- **Python 3.10 test collection dependency is missing.** `tomli` is imported at module import time on Python <3.11, but `requirements-dev.txt` currently does not include it. The test module will fail to import before any skip marker can apply in a Python 3.10 environment. Add the proposed `tomli` version with a Python <3.11 marker before enabling this suite there.
- The `needs_setuptools` marker skips wheel tests only when setuptools is absent, while the build-system decision requires setuptools >=77 and `--no-build-isolation` uses the environment's installed copy. A present but older setuptools will fail the fixture rather than skip with a useful explanation. Pin/install the required compatible version in test environments, and either enforce that version or improve the skip/failure diagnostic.
- The suite intentionally resolves and calls the console-script target rather than executing the generated platform launcher; its own proposal documents this limit. If approval requires confidence in the installed command itself, add a platform-aware installed-launcher smoke test. Also retain the current distinction between `python -m svs` and the installed script.

## Recommendation

Keep these tests as a proposal until the Product Owner approves the backend, runtime dependency floor, version policy, console script, packaged voice location and typing-marker decisions. Before making them an active CI gate, define TC-PKG cases in QA, map them in the RTM, reconcile the packaging sections of TDD/TSD and the source-checkout assumptions in the API/CLI tests, add the Python 3.10 TOML dependency, and ensure CI has the required setuptools version. The static review found no basis to report packaging as verified or green. No tests were run.

**Entry recorded by:** Grace.

---

# Owner Decision - Packaging

**Date:** 2026-12-11

**Approved by the Product Owner:** all seven packaging decisions and two additions (the installed-launcher smoke test and pinned `setuptools` and `tomli`).

**Colin (tests):** `tests/unit/test_packaging.py` (TC-PKG-001 to 007, 23 tests). The header is now GREEN. Grace's findings: `tomli` and the setuptools pin are in `requirements-dev.txt` (`setuptools==84.2.1`, which supports Python 3.10; `tomli==2.5.0` below Python 3.11); the skip is version aware (setuptools 77 or later); a launcher test runs the installed `svs` (`--version`, `voices`, and a usage error that exits 2).

**Carl (implementation):** `pyproject.toml` (setuptools backend, metadata, `numpy>=2.2`, `svs = svs.cli:main`, explicit package list, `config/voices` mapped to `svs.voices.profiles`); `svs.__version__ = "0.1.0"`; `python -m svs --version`; empty `src/svs/py.typed`; `DEFAULT_VOICES_DIRECTORY` prefers the packaged directory, else `config/voices`. The `__all__` list is unchanged, and `config/voices` was not moved.

**Chuck (docs):** QA 14.3 (TC-PKG-001 to 007) and scope tables; RTM test-case map and CLI row; TDD 43.1 and the API and CLI notes; TSD 50 pointer; SRS CLI note; README. RTM status changes (judgment calls for Grace): SRS-CLI-001 Partial to Covered; SRS-MAINT-004 GAP to Partial (one version tested; no tagged release process); SRS-PORT-001 stays Partial with the local wheel install noted.

**Evidence:** Ruff check and format clean, Pyright 0 errors. Python 3.14 environment without setuptools: 3401 passed, 10 skipped (the wheel and install tests). A scratch virtual environment with setuptools 84.2.1: all 3411 passed, including the wheel build, the install into a bare directory and the launcher run. Local Windows only; hosted CI (Linux, Python 3.10 and 3.14) is unconfirmed, and the installed launcher has not run on Linux.

**Open:** a CI package-build step; publishing, an sdist and a release process; the editable-install path; macOS; late render-option validation; vibrato not rendered; reverb memory unmeasured; listening evaluations pending; the `AudioBuffer`/`FormantProcessor` frame guard; hosted CI unconfirmed; nothing committed. Packages are listed explicitly, so a new subpackage needs a `pyproject.toml` entry (the wheel tests catch a miss).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - Packaging

**Date:** 2026-12-11
**Scope:** Final static verification of the approved packaging implementation and `tests/unit/test_packaging.py` against `pyproject.toml`, development requirements, source defaults, QA, TDD, TSD and RTM. Tests were not run.

## Verification

- Packaging is implemented and traced: the project metadata declares the supported Python floor, NumPy runtime dependency, setuptools backend and `svs` entry point; the wheel configuration includes the source modules, typing marker and voice profiles. The API selects packaged profiles when installed and keeps the checkout fallback. The packaging suite covers wheel metadata/content, isolated target installation, packaged defaults, module invocation and the installed launcher. Its header records Product Owner approval and marks the suite GREEN; I did not independently run it.
- Development requirements now include pinned setuptools and the Python <3.11 `tomli` dependency, addressing the collection/build-environment gaps from my prior review. The setuptools skip checks the required minimum version.
- QA cases TC-PKG-001 to 007 are defined, the RTM maps them, and TDD/TSD describe the implemented packaging. SRS-CLI-001 is Covered based on the local installed-wheel checks; SRS-MAINT-004 remains Partial for absent release tags/notes, and SRS-PORT-001 remains Partial for macOS and hosted-CI evidence.
- I corrected stale statements that claimed the console script was not installed in the CLI source/test descriptions and corrected the dependency-file comment. I also corrected RTM SRS-CORE-001 and SRS-CORE-003 wording that still listed the installed console command as pending; SRS-CORE-001 now maps the installed-package smoke case.

## Recommendation

The approved packaging change is internally coherent in the reviewed files, with no blocking static issue found. Keep release publication, sdist/editable-install coverage, macOS validation and hosted-CI confirmation as separate follow-up work, consistent with the QA scope. The suite's GREEN designation and any test outcomes remain owner-reported here because tests were not run. `git diff --check` reports no whitespace errors.

**Entry recorded by:** Grace.

---

# Owner Decision - README Packaging Update

**Date:** 2026-12-11

README only: new "Installing the package" section (install command, `svs` command, packaged voices, NumPy-only dependency, setuptools backend and pin, version source, the explicit package list rule) and a "Not done yet" list (publishing, sdist, release process, editable install, CI package-build step, macOS, hosted-CI confirmation). The stale "runtime dependencies are not defined yet" sentence is corrected. No source, test or other doc changes; the test suite was not rerun.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - CI Package Build Tests

**Date:** 2026-12-12
**Scope:** Static review of `tests/unit/test_ci_package_build.py`, the current GitHub Actions workflow, development requirements and related QA/RTM/TDD/TSD coverage. Tests were not run.

## Review

- The proposed suite checks the existing quality gates and their ordering, build and smoke-test commands, artifact upload policy, pinned-action syntax, publication safeguards and a real sdist-to-wheel build. The smoke test installs into a fresh environment outside the checkout and exercises the installed CLI and WAV output. Building in a temporary source copy keeps the repository clean. These are useful checks for a Linux CI package artifact.
- **The suite is explicitly RED and awaits Product Owner approval.** The current workflow still ends after unit tests; none of the proposed build, smoke-test or upload steps is active. Do not report hosted package-build coverage until the decision is approved, implementation is merged and a hosted run succeeds.
- **Test collection currently has an unmet dependency.** The test module imports `yaml` at module import time, but `requirements-dev.txt` has no PyYAML pin. The planned tests therefore fail collection in a clean CI environment before skip markers apply. The proposal calls for `pyyaml==6.0.3`; add and pin it before making this test file an active suite.
- **The behavioral build case also needs its tools installed.** The test fixture skips when `build` or compatible setuptools is missing, but the CI job itself needs `build==1.6.1` and `setuptools==84.2.1` installed for the workflow command. Those pins are not in current `requirements-dev.txt`. Add them with the approved decision, and ensure the workflow builds with the same environment represented by the tests.
- TC-CI-001 to 009 are listed in the proposal header, but no matching cases are currently defined in QA or mapped in the RTM. Add those definitions and mappings before treating the assertions as approved requirements. Verify that the full-SHA upload-artifact pin and its release comment correspond to the intended upstream action when approving the workflow change; the current test checks SHA/comment shape, not their correspondence.
- The scope is appropriately limited: it publishes nothing, uses read-only workflow permissions, builds on Linux for Python 3.10 and 3.14, and uploads the distribution only from 3.14. It does not prove sdist installation, macOS behavior or a successful GitHub-hosted run; preserve those limits in status reporting.

## Recommendation

Request changes before enabling this proposed suite: obtain Product Owner approval; add the pinned `pyyaml`, `build` and setuptools requirements; define TC-CI-001 to 009 in QA and map them in the RTM; then implement the workflow steps and verify the action pin against its upstream release. Afterward, confirm a hosted Linux matrix run and artifact upload before marking CI package build as verified. No tests were run for this static review.

**Entry recorded by:** Grace.

---

# Owner Decision - CI Package Build

**Date:** 2026-12-12

**Approved by the Product Owner:** all six decisions and the artifact upload.

**Grace's findings fixed:**
- `requirements-dev.txt` now pins `build==1.6.1` and `pyyaml==6.0.3` (`setuptools==84.2.1` was already pinned with packaging).
- TC-CI-001 to 009 are defined in QA 14.4 and mapped in the RTM; TDD 44.1, TSD 51 and the README describe the build.
- The `upload-artifact` pin was checked against upstream: tag `v7.0.2` resolves to `cf430e030ddbb5b0abf93d22962f4752f3646cd9`, the SHA in the workflow.

**Colin (tests):** `tests/unit/test_ci_package_build.py` (15 tests) header is GREEN.

**Carl (implementation):** `.github/workflows/ci.yml` gains, after `Tests`: `Build sdist and wheel` (`python -m build --no-isolation --outdir dist`), `Smoke test the built wheel` (fresh environment outside the checkout; `svs --version`, `svs voices`, `svs sing`; WAV starts with `RIFF`) and `Upload distribution` (Python 3.14 leg, artifact `dist`, 7 days). No publishing, secrets or write permission. A test caught a mistake of mine: a workflow comment contained the word "PyPI", which TC-CI-007 forbids; I reworded the comment.

**Chuck (docs):** RTM: SRS-MAINT-004 stays Partial (adds TC-CI cases); SRS-CLI-001 stays Covered and SRS-PORT-001 stays Partial, with the unconfirmed Linux smoke test noted.

**Evidence:** Ruff check and format clean, Pyright 0 errors. Python 3.14 without setuptools and build: 3413 passed, 13 skipped. Scratch environment with them: 3426 passed (the sdist and wheel build ran offline). Local Windows only. **Not verified:** the workflow has never run on GitHub; the smoke script passed `bash -n` but has not run on Linux; Python 3.10 and the artifact upload are unconfirmed.

**Open:** a hosted run of the workflow (Linux, Python 3.10 and 3.14, artifact visible); publishing and a release process; editable-install and sdist installation tests; macOS; late render-option validation; vibrato not rendered; reverb memory unmeasured; listening evaluations; the `AudioBuffer`/`FormantProcessor` frame guard; nothing committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - CI Package Build

**Date:** 2026-12-12
**Scope:** Final review of `.github/workflows/ci.yml`, `tests/unit/test_ci_package_build.py`, pinned development tools and the QA/RTM status. Ran the focused CI package-build test module locally; no GitHub-hosted run was performed.

## Verification

- The approved build is now present after the unit-test step on both Ubuntu matrix legs (Python 3.10 and 3.14). It builds the sdist and wheel using the pinned, no-isolation build command; then the workflow installs the wheel into a clean environment outside the checkout, exercises the installed `svs` command and checks the generated WAV signature. The 3.14 leg uploads `dist/` for seven days. Workflow permissions remain read-only and no publishing step or secret is configured.
- `requirements-dev.txt` now pins `build`, PyYAML and setuptools as specified. QA 14.4 defines TC-CI-001 to 009 and explicitly says the tests inspect the workflow rather than execute GitHub Actions; RTM maps the cases and leaves hosted verification unconfirmed. The workflow action pins and proposal/owner decision were reviewed; the owner records the upload-artifact SHA was checked against upstream v7.0.2.
- Local focused result: `python -m pytest tests/unit/test_ci_package_build.py -q` yielded **12 passed, 3 skipped**. The three TC-CI-009 cases skipped because this Python 3.14 environment has neither `build` nor setuptools installed. Pytest emitted a cache-path warning because it could not create the configured cache nodeids path; the test run itself exited successfully. `git diff --check` found no whitespace errors.
- Static review and the local test module do not establish that GitHub executed the workflow, the Linux smoke script passed on-host, or the artifact uploaded. The owner decision also records those as unverified. Keep the CI package build and Linux/Python 3.10 behavior pending until a hosted run is green and the artifact is visible.

## Recommendation

The workflow and its static contract tests are now aligned with the approved design, with no blocking issue found in the reviewed configuration. Confirm the first hosted run across both Python versions, including smoke-test output and the uploaded artifact, before closing CI verification. Keep sdist installation, editable installs, macOS, publishing and release automation as explicit follow-up scope. No further local tests were run.

**Entry recorded by:** Grace.

---

# Owner Decision - README CI Package Build Update

**Date:** 2026-12-12

README only: the "Continuous integration" section now lists the pipeline as four ordered stages (quality checks, package build, smoke test, artifact), states that nothing is published and that no new required status check is needed, adds upload-artifact v7.0.2 to the pinned actions, and states plainly that the package build has not run on GitHub yet. Not covered is listed (sdist installation, editable installs, macOS, publishing). No source, test or other doc changes; tests not rerun.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - Editable Install Tests

**Date:** 2026-12-12
**Scope:** Static review of `tests/unit/test_editable_install.py`, its environment setup, and current packaging/QA/RTM/TDD traceability. Tests were not run.

## Review

- The proposal covers the developer-install contract well: editable metadata and import location, checkout voice defaults, module and console commands from outside the checkout, source/module/profile changes without reinstalling, and uninstall cleanup. Copying the source/configuration into a temporary checkout and checking cleanup in `finally` blocks protects repository files. The tests intentionally constrain behavior to setuptools' non-strict editable mode.
- **The test environment is not isolated to NumPy and setuptools as claimed.** `_site_parent("numpy")` and `_site_parent("setuptools")` return the host interpreter's complete `site-packages` directories, then place them on `PYTHONPATH`. The child venv can therefore see every package installed in those directories. A host-installed `svs` can shadow the editable install or make the post-uninstall `import svs` assertion fail for unrelated reasons. Isolate only the required dependency distributions, or otherwise explicitly guard against host-package leakage and test uninstall using an import path that cannot resolve the checkout or a globally installed `svs`.
- **PEP 660 pip support is implicit.** The fresh venv uses its bundled pip without checking its version. Editable builds require a pip version that supports PEP 660; if an older Python installation seeds an older pip, setup fails at installation rather than reporting an actionable compatibility condition. Pin/upgrade pip in the agreed test setup or check and state the minimum version before running the editable cases.
- The file says it is awaiting Product Owner approval. TC-EDIT-001 to 006 are not currently defined in QA or mapped in the RTM, and TDD 43.1 still lists editable-install testing as not implemented. Keep these tests as a proposal until the install contract and scope are approved and traced. Preserve the declared limits: strict mode, sdist installation and macOS are not covered.

## Recommendation

Request changes to the test harness before treating it as a reliable editable-install gate: prevent global `site-packages` leakage, make the PEP 660 pip requirement explicit, then approve the decisions and define/map TC-EDIT cases in QA/RTM and update TDD/TSD. The coverage design is otherwise useful, especially the live-edit and cleanup checks. No tests were run for this review.

**Entry recorded by:** Grace.

---

# Owner Decision - Editable Install

**Date:** 2026-12-12

**Approved by the Product Owner:** all five decisions, with decision 1 amended.

**Grace's findings fixed (test harness):**
- **Host leakage:** the test environments no longer put the host's whole `site-packages` on `PYTHONPATH`. One private directory per run holds copies of only the `numpy` and `setuptools` distribution files (listed from installed metadata), and each new environment must fail `import svs` before the install, so a host-installed `svs` cannot shadow the editable install.
- **PEP 660:** the harness reads the environment's bundled pip version and skips with a message when it is below 21.3.

**Colin (tests):** `tests/unit/test_editable_install.py` (10 tests, TC-EDIT-001 to 006) header is GREEN. These are characterization tests: no source change was needed, and the editable path already worked. In an editable install the default voices are the checkout's `config/voices`; `svs.voices.profiles` exists only in a built wheel.

**Chuck (docs):** QA 14.5 (TC-EDIT-001 to 006) and scope tables; RTM map and SRS-CLI-001 / SRS-PORT-001 notes (statuses unchanged); TDD 43.1; TSD 50 pointer; README (editable install paragraph, test counts, CI note).

**Evidence:** Ruff check and format clean, Pyright 0 errors. Python 3.14 without setuptools: 3413 passed, 23 skipped. Scratch environment with setuptools 84.2.1 and build: 3436 passed (the editable tests add about 30 seconds). Local Windows only; hosted CI is unconfirmed (the editable tests would run in its `pytest` step).

**Open:** a hosted CI run (Linux, Python 3.10 and 3.14, artifact); strict editable mode, sdist installation, macOS; publishing and a release process; late render-option validation; vibrato not rendered; reverb memory unmeasured; listening evaluations; the `AudioBuffer`/`FormantProcessor` frame guard; nothing committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - Editable Install

**Date:** 2026-12-12
**Scope:** Final review of `tests/unit/test_editable_install.py`, the approved editable-install decisions and QA/RTM/TDD/TSD alignment. I attempted the focused test module locally; the host sandbox prevented pytest from using its temporary directory.

## Verification

- The prior findings are addressed in the test proposal. It now copies only the NumPy and setuptools distribution files into a private dependency directory, checks that the fresh environment cannot import a host `svs` before installation, and checks for pip 21.3+ support for PEP 660. It retains the temporary checkout, live source/module/profile edit and uninstall coverage.
- The Product Owner approved the editable-install decisions. QA 14.5 defines TC-EDIT-001 to 006; RTM maps the cases; TDD 43.1 and TSD 50 describe the behavior and its limits. The approved scope is setuptools non-strict mode on the host platform; strict mode, sdist installation and macOS remain out of scope.
- I corrected two stale documentation statements: the test module no longer says TDD 43.1 treats editable installation as untested, and QA now accurately explains that TC-EDIT-001 to 005 share the module-scoped environment while TC-EDIT-006 creates a second environment.
- **Local test attempt was inconclusive.** The repository `.venv` has setuptools 84.2.1 and pip 25.3, but pytest could not enumerate/access its temporary base directory under the sandbox. All 10 cases errored during setup before editable-install behavior was exercised. Treat the owner-reported scratch-environment result (3,436 passed) as the available behavioral evidence; I did not reproduce it here. `git diff --check` found no whitespace errors.

## Recommendation

The updated harness and docs resolve the reviewed isolation and pip-support concerns, and no additional static blocker was found. Keep the owner-reported test result distinct from this sandbox-blocked run; the editable-install suite remains to be confirmed in an unrestricted local or CI environment. Platform scope remains host-only, with strict editable mode, sdist installation and macOS outside the approved coverage.

**Entry recorded by:** Grace.

---

# Owner Decision - Editable Install Verification Fix

**Date:** 2026-12-12

While re-checking Grace's final verification, I ran the editable-install tests in the repository `.venv` (setuptools 84.2.1, pip 25.3) and found a flaky test: `test_edit_005_a_source_edit_is_seen_without_reinstalling` failed in about half of the runs (the restore step still reported `svs 9.8.7`). Likely cause (inferred from the pattern, not separately proven): the old and new version strings had the same length, so when the edit and restore fell in the same whole second as an earlier compile, Python reused the cached bytecode, whose check is source size plus whole-second timestamp. This is a test defect, not a product defect, and my earlier scratch-environment passes were luck.

**Fix:** the edited version is now `98.76.54` (a different length from `0.1.0`), with a comment explaining why. Three consecutive runs of the module passed in the `.venv` (10 passed each).

**Evidence:** Ruff and Pyright clean. This corrects the earlier "all passing" report for the editable-install tests, which was true only for the runs I made.

**Entry recorded by:** Claude (Owner Decision).

---

# Owner Decision - README Editable Install Update

**Date:** 2026-12-12

README only: the editable install now has its own subsection ("Editable install (development)") with the commands, what it does (live edits to sources and `config/voices`, voices from the checkout, uninstall behavior), the checkout-must-stay-in-place caveat, a note that a new subpackage still needs its `pyproject.toml` entry for a wheel, what the TC-EDIT tests do and their cost, and the covered and not-covered scope (strict mode, sdist installation, macOS). No source, test or other doc changes; tests not rerun.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - Vibrato Rendering Tests

**Date:** 2026-12-13
**Scope:** Static review of `tests/unit/test_vibrato_rendering.py` against the current additive engine, harmonic generator, vibrato curve contract and QA/RTM traceability. Tests were not run.

## Review

- The proposal covers the planned integration path well: phase accumulation and constant-frequency compatibility, swept-partial alias rejection, input/error handling, enabled/disabled engine behavior, velocity scaling, determinism, measurable fundamental modulation, renderer integration/error context and all shipped voice profiles. The independent reference function gives a clear signal-level oracle. Its header accurately says the implementation does not yet consume the vibrato curve and marks the suite RED pending Product Owner approval.
- **A stated boundary is not directly tested:** DECISION 4 requires `InvalidDurationError` for a curve longer than `2^25` frames, but TC-VIB-009 only tests empty curves and has no maximum-frame case. Add a boundary pair (maximum accepted and one over) that verifies the rejection happens before a large allocation; a lightweight length-reporting sequence can avoid allocating a 268 MB array for the over-limit case.
- The validation tests cover Nyquist at and above the limit, invalid sample rates and malformed curves. Consider one accepted `nextafter(Nyquist, 0)` curve value to lock in the strict `< Nyquist` boundary, provided its synthesis case remains numerically stable.
- Traceability is not yet approved: the file proposes TC-VIB-006 to 015, while QA and RTM currently define/map only TC-VIB-001 to 005 and still describe vibrato rendering as pending. Keep these assertions as a proposed red test suite until the integration design, error contract, existing constant-pitch test adjustments and requirement statuses are approved and documented. The proposed switch-off of vibrato in harmonic-source tests should preserve those tests' original purpose without weakening their assertions.
- Listening acceptance remains a separate requirement. The signal tests can establish the frequency curve reaches the harmonic generator and renderer, but cannot establish that the vibrato sounds natural or appropriate.

## Recommendation

Approve the API/design decisions only after confirming the phase convention, peak-frequency partial omission and exception boundaries. Add the missing frame-limit coverage, define TC-VIB-006 to 015 in QA and map them in the RTM, then implement the curve consumer and update the existing constant-pitch tests as proposed. Keep SRS-EXP-002 Partial until both automated integration and listening acceptance are complete. No tests were run for this review.

**Entry recorded by:** Grace.

---

# Owner Decision - Vibrato Rendering

**Date:** 2026-12-13

**Approved by the Product Owner:** all six decisions and the two tests added after Grace's review.

**Grace's findings fixed:**
- **Frame limit:** `test_vib_009_a_curve_one_frame_over_the_limit_is_rejected_before_any_copy` passes a zero-copy broadcast view of 2^25 + 1 frames, and the implementation checks the size before any copy; the limit constant is pinned (the maximum-size accepted case is not run, since it needs about 1 GB of working memory).
- **Strict Nyquist:** `test_vib_009_the_highest_value_below_nyquist_is_accepted` uses `nextafter(Nyquist, 0)`.
- **Traceability:** TC-VIB-006 to 015 are defined in QA 11.6 and mapped in the RTM; TDD 17.4 and 20.5 and the README describe the change.
- **Existing tests:** the five constant-pitch tests (`test_voc_001` and four `test_voc_004` cases) now run on copies of the shipped voices with `vibrato_enabled=False`; their assertions are unchanged.

**Colin (tests):** `tests/unit/test_vibrato_rendering.py` (62 tests) header is GREEN.

**Carl (implementation):** `HarmonicGenerator.generate_from_curve` (phase accumulation, peak-based partial omission, validation with the frame check before any copy); `AdditiveVocalSynthesisEngine` builds the curve from the voice's vibrato settings and uses it; docstrings updated. No change to the renderer logic, the profile schema or the public API.

**Chuck (docs):** QA 11.6 and scope tables; RTM map and rows. Status changes (judgment calls for Grace): SRS-EXP-002 stays Partial (rendered and measured, listening pending); **SRS-SYN-005 Partial to Covered** (the whole rendered chain, including vibrato, is deterministic for a seed: TC-RENDER-005, TC-VIB-010, 011, 014); SRS-CORE-001 wording no longer lists vibrato as pending.

**Evidence:** Ruff check and format clean, Pyright 0 errors; 3498 tests pass in the repository `.venv` (setuptools present). Local Windows only. **Not verified:** how the vibrato sounds (no listening evaluation); hosted CI; real-time use (the phase accumulation is whole-curve and offline).

**Open:** the listening evaluations (formants, vibrato, breathiness, reverb, stereo); peak reverb memory unmeasured; hosted CI; late render-option validation; the `AudioBuffer`/`FormantProcessor` frame guard; publishing and a release process; strict editable mode, sdist installation, macOS; logging and general configuration; stale GAP rows in the RTM (NFR, TEST, MAINT); nothing committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - Vibrato Rendering

**Date:** 2026-12-13
**Scope:** Final verification of vibrato curve consumption in `HarmonicGenerator`, `AdditiveVocalSynthesisEngine`, the offline renderer tests, and QA/RTM traceability.

## Verification

- The approved implementation now follows the reviewed contract: the engine builds a curve from the voice profile; `generate_from_curve` accumulates phase before each sample, drops partials whose peak sweep reaches Nyquist, validates the curve and checks the frame limit before copying it. QA defines TC-VIB-006 to 015 and the RTM maps them. SRS-SYN-005 is Covered for deterministic renders; SRS-EXP-002 remains Partial pending listening evaluation.
- The frame-limit and strict-below-Nyquist tests requested in my review are present. Existing harmonic-source tests disable vibrato on copied profiles, preserving their constant-pitch assertions. I corrected stale test-header text that still claimed no component consumed the vibrato curve or described that adaptation as merely proposed.
- Focused result: `.venv/Scripts/python.exe -m pytest tests/unit/test_vibrato_rendering.py tests/unit/test_additive_engine.py -q -p no:tmpdir` — **126 passed**. Disabling pytest's tmpdir plugin avoided the sandbox's denied temporary-directory access; pytest emitted a cache-path warning. `git diff --check` found no whitespace errors.

## Recommendation

The reviewed implementation and signal tests are verified locally for the focused suites. Keep SRS-EXP-002 Partial until a listening evaluation confirms the sound quality, and retain hosted CI confirmation as an open project item. No broader test suite or listening test was run for this verification.

**Entry recorded by:** Grace.

---

# Grace Review - Listening Evaluation Protocol Tests

**Date:** 2026-12-14
**Scope:** Static review of `tests/unit/test_listening_protocol.py` against its proposed stimulus/form/scoring contract, QA 6.6 and 17.7, QMP 47 to 49, SRS coverage and repository implementation status. Tests were not run.

## Review

- The proposal correctly tests the *instrument* for manual review rather than claiming automated tests can judge sound. Coverage includes 22 reproducible stimuli, manifest metadata and WAV hashes, category coverage, a manifest-bound blank form, strict record validation, comment requirements, scoring aggregation, CLI behavior, privacy-conscious reviewer identifiers, and stimulus-generation safety. It explicitly keeps the actual listening session and acceptance decision manual.
- **The proposed feature is not implemented or traced yet.** The test file is marked RED and imports `svs.evaluation`, but no `src/svs/evaluation` module is present. TC-LISTEN-001 to 008 are not yet defined in QA or mapped in the RTM, and TDD has no approved design. Treat the file as a proposal; its tests cannot currently run against the repository.
- **Package integrity is not verified at evaluation time.** The package-build tests check each WAV against the manifest once, and the blank form binds to the manifest digest. But the record-validation cases do not modify or remove a WAV after package creation and verify rejection. A changed audio file could then be reviewed while the manifest and form digest remain unchanged, allowing a score to be accepted for a different stimulus. Add tampered/missing-stimulus cases and require the scorer to check each manifest file/hash before accepting a record.
- **The score outcome policy exceeds the current QMP text.** Tests hard-code 3 as the minimum Pass, any 1 as Fail, and otherwise any 2 as Needs Review; QMP 49 currently defines the 1-to-5 labels and says a minimum should be agreed, but does not specify these thresholds or aggregation rules. Approve and document the thresholds and per-category/per-requirement aggregation in QMP before binding implementation tests to them.
- QA 17.7 has no Stereo Placement category. The proposal identifies this gap and adds a stereo stimulus with explicit pans; update the QA category list and SRS/RTM mapping as part of approval. Keep listening scores as evidence, not an automatic requirement-status transition; the proposal properly says a single reviewer Pass cannot move an RTM row to Covered.
- The package/form privacy checks cover generated metadata and an opaque reviewer ID, but completed score comments are arbitrary free text and can contain names or contact details. Clarify that the privacy guarantee applies to generated package/reviewer fields, or add guidance/validation if completed records are expected to be shared.
- Fixed, descriptive stimulus IDs and playback order make this a non-blind protocol. That matches the stated out-of-scope decision for ABX/blind testing, but it should remain explicit when interpreting comparative A/B scores.

## Recommendation

Before approval, add package-integrity tests for missing/modified WAVs, align QMP 49 with the implemented scoring/aggregation policy, define/map TC-LISTEN-001 to 008 and add the Stereo Placement category to QA 17.7 and RTM. Preserve the manual reviewer as the authority for perceptual acceptance and keep the non-blind protocol limitation visible in results. No tests were run for this review.

**Entry recorded by:** Grace.

---

# Owner Decision - Listening Evaluation Protocol

**Date:** 2026-12-14

**Approved by the Product Owner:** all recommendations, with the minimum passing score of 3.

**Grace's findings fixed:**
- **Package integrity:** `evaluate_record` checks every manifest WAV against its SHA-256 before accepting a record, and requires each manifest `file` to be a plain `.wav` name. New tests: modified WAV, missing WAV, five bad file names, extra files ignored, and `summarize` exit 1 for a modified stimulus.
- **Non-blind visibility:** the manifest says `"blind": false`, `EvaluationSummary.blind` carries it, and `summarize` prints `blind: no` on its second line.
- **Thresholds:** QMP 49.1 now states the rule (3 is the minimum, any 1 is Fail, otherwise any 2 is Needs Review) and the aggregation, and that results are evidence only.
- **Stereo Placement:** added to QA 17.7 and mapped to SRS-CHOIR-004.
- **Traceability:** TC-LISTEN-001 to 008 are defined in QA 14.6 and mapped in the RTM; TDD 42.5 describes the design.
- **Comment privacy:** documented in QA 17.7 and QMP 49.1: the no-personal-data guarantee covers generated package and reviewer fields only; comments are free text and are not screened.

**Colin (tests):** `tests/unit/test_listening_protocol.py` (131 tests) header is GREEN. One test defect found on the first real run: the `python -m` test did not set `PYTHONPATH` (it only passed in my scratch shell); it now follows `test_cli.py`.

**Carl (implementation):** new `src/svs/evaluation.py`: `build_listening_package`, `evaluate_record`, `EvaluationSummary`, `main`; not exported from `svs`. No other source change.

**Chuck (docs):** QA 17.7, 14.6 and scope table; RTM map and the six requirement rows (statuses unchanged: still Partial, notes say the protocol is ready but no session has been held); QMP 49.1; TDD 42.5. README not yet updated.

**Evidence:** Ruff check and format clean, Pyright 0 errors; 3629 tests pass in the repository `.venv` (3498 + 131). A deliberate break of the hash check was caught by two tests. Local Windows only. **Not verified:** how any stimulus sounds (no listening session has been held), hosted CI.

**Open:** a first listening session by the Product Owner or a named reviewer; the stimulus levels are unmatched on purpose; peak reverb memory; hosted CI; late render-option validation; the `AudioBuffer`/`FormantProcessor` frame guard; publishing and a release process; strict editable mode, sdist installation, macOS; logging and general configuration; stale GAP rows in the RTM; nothing committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - Listening Evaluation Protocol

**Date:** 2026-12-14
**Scope:** Final review of `svs.evaluation`, the listening-protocol tests and QA/QMP/TDD/RTM alignment. I collected the focused test module and attempted execution locally; pytest fixture execution was blocked by sandbox temporary-directory permissions.

## Verification

- The protocol is implemented and approved. It builds the 22-stimulus package, binds the blank form to the manifest, validates records and file names, verifies each WAV hash before scoring, exposes the non-blind status, and reports evidence without changing RTM status. The prior review's missing-WAV/hash, QMP threshold, Stereo Placement and comment-privacy findings are addressed in implementation and docs. TC-LISTEN-001 to 008 are defined and mapped.
- During final review I found that the scorer accepted a missing or altered numeric score-label scale: it checked the score values but ignored `record.scale`. I fixed this by requiring the exact approved scale, added missing/altered-scale rejection cases, and updated QA 14.6 and TDD 42.5. This prevents a form with reversed or changed labels from being summarized under the approved numeric thresholds.
- `pytest --collect-only` discovers **133 tests**. Ruff lint and format checks passed for the implementation and focused test file; `git diff --check` found no whitespace errors.
- The runtime test attempt was inconclusive: the four non-fixture contract tests ran, but pytest could not access its temporary base directory for the package fixture and exited with setup errors. This is a sandbox filesystem limitation, not a reported assertion failure. The earlier owner-reported 131-pass result predates the two scale-validation cases and is not independent evidence for this final change.
- No human listening session was conducted. Automated protocol tests validate the tool and signal properties only; they do not evaluate whether the audio sounds acceptable. The affected quality requirements correctly remain Partial.

## Recommendation

The protocol design and traceability are coherent, and the scale binding issue is now covered in code and tests. Re-run the full 133-case protocol suite in a host environment where pytest can use temporary directories, then conduct and record the first manual listening session before changing any listening-dependent RTM status. No perceptual acceptance is claimed here.

**Entry recorded by:** Grace.

---

# Owner Decision - README Listening Evaluation Update

**Date:** 2026-12-14

README only: a new subsection "Listening evaluation (manual)" (the two commands, what `prepare` writes, what the reviewer fills in, how `summarize` scores and exits, and the limits: evidence only, not blind, unmatched levels, free-text comments, no session held), the test count (3631) and `test_listening_protocol.py` in the test list. No source, test or other doc changes; tests not rerun after the final verification run (3631 passed).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - Hosted CI Confirmation Tests

**Date:** 2026-12-14
**Scope:** Static review of `tests/unit/test_ci_confirmation.py`, its proposed verifier contract, `.github/workflows/ci.yml`, and CI/package traceability. Tests were not run; the proposal imports `svs.ci_confirmation`, which is not present in `src/svs/`.

## Review

- The proposal has a useful safety boundary: it consumes saved GitHub REST JSON offline, uses no credentials or network client, does not modify the RTM, distinguishes malformed evidence from a failed run, and requires success for both configured Ubuntu/Python matrix jobs plus the 3.14 distribution artifact. Adversarial cases cover failed/missing steps, wrong commits/run IDs, unexpected jobs, artifact expiry/size/name, malformed JSON and CLI behavior. The suite correctly says only a real hosted run can establish hosted CI success.
- **Repository identity is not bound.** `verify_run` accepts only the run, jobs, artifacts and expected commit SHA. It checks the workflow path and commit but not the repository's `full_name` (or stable repository ID) or workflow ID. A run from another repository using the same path, matrix, artifact name and commit could therefore satisfy the contract and produce a false confirmation. Require the expected repository identity and workflow ID as inputs (or otherwise bind evidence to the intended repository/workflow), validate them, and add mismatch/missing-field rejection tests before approval.
- **The fixtures are synthetic.** They imitate the documented REST shape but are not captured from an actual completed run. The proposal appropriately calls this out, but must verify field names, job labels and step naming against the first live run; schema drift must fail closed with a useful validation error rather than accepting incomplete evidence.
- The tests assert that all expected checks ran successfully and the artifact is present, but do not prove artifact contents correspond to the successful run's `dist/` output beyond the artifact name, size and unexpired flag. This is adequate for the stated limited confirmation only if explicitly described as existence evidence; do not imply artifact reproducibility, package integrity, or installation from the uploaded artifact.
- Scope and status boundaries are sound: a successful run confirms only one commit and Linux Python 3.10/3.14. It does not close cross-platform support, sdist installation, release/publishing, or the broader SRS-PORT-001 requirement. Retain those limits in the verifier output and RTM wording.
- The test header says RED and pending Product Owner approval. TC-CIHOST-001 to 006 are not yet present in the QA plan, and the verifier design has not been added to TDD or mapped in the RTM. Do not treat this proposal as implemented or CI confirmation as complete. Upon approval, add those traceability entries and implement the verifier before running the focused tests.

## Recommendation

Request changes to the proposal before approval: bind evidence to the intended repository and workflow ID, add negative tests for other/missing identities, and clarify that artifact checks confirm only presence and metadata. Then approve and implement with QA/TDD/RTM traceability. Validate the JSON assumptions against a real hosted run and retain the explicit per-commit/platform limits. No tests were run for this static review.

**Entry recorded by:** Grace.

---

# Owner Decision - Hosted CI Confirmation

**Date:** 2026-12-14

**Approved by the Product Owner:** all recommendations.

**Grace's findings fixed:**
- **Identity binding:** `verify_run` and the command now require the expected repository (`OWNER/NAME`, compared without regard to case) and workflow id, which must come from outside the evidence; the run's `repository.full_name` and `workflow_id` and the artifact's `workflow_run.id` must match. Only the base repository is bound, so a pull request from a fork still passes. New tests cover wrong or missing identities (findings or `ValidationError`) and invalid expected values.
- **Artifact evidence:** every result ends with a `scope:` line saying the artifact is existence evidence only (name, size, not expired) and that the result covers one commit on Linux with Python 3.10 and 3.14, not macOS, Windows, sdist installation or release.
- **Synthetic fixtures:** the field names follow the published REST shape and have not been checked against a live run. QA 14.7 adds a manual first-run procedure: verify the first real run's documents with the tool and fix the verifier and fixtures together if the shape differs, before recording anything.
- **Traceability:** TC-CIHOST-001 to 006 are defined in QA 14.7 and mapped in the RTM (SRS-PORT-001, SRS-MAINT-004, SRS-CLI-001; statuses unchanged); TDD 44.2 describes the design.

**Colin (tests):** `tests/unit/test_ci_confirmation.py` (131 tests) header is GREEN.

**Carl (implementation):** new `src/svs/ci_confirmation.py` (`verify_run`, `CIConfirmation`, `main`; not exported from `svs`; no network library, no environment access). No other source change.

**Chuck (docs):** QA 14.7 and scope table; RTM map and three requirement rows (notes only); TDD 44.2. README not yet updated.

**Evidence:** Ruff check and format clean, Pyright 0 errors. Two deliberate breaks of the new identity checks (repository, artifact run id) were each caught. Local Windows only. **Not done:** hosted CI is still unconfirmed. Nobody has fetched a real run's documents or run the checker on them, so nothing here shows that GitHub ran or passed the workflow.

**Open:** the first live-run verification (by a person with access to the repository); the synthetic-shape risk; a first listening session; peak reverb memory; late render-option validation; the `AudioBuffer`/`FormantProcessor` frame guard; publishing and a release process; strict editable mode, sdist installation, macOS; logging and general configuration; stale GAP rows in the RTM; nothing committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - Hosted CI Confirmation

**Date:** 2026-12-14
**Scope:** Final review of `svs.ci_confirmation`, its 131 focused tests, CI workflow alignment and QA/TDD/RTM traceability. Focused test execution was attempted locally; the host could not provide pytest an accessible temporary directory.

## Verification

- The prior review's blocking identity gap is closed. The verifier requires the intended repository and workflow ID as external inputs, compares them with `run.repository.full_name` and `run.workflow_id`, and requires the artifact's `workflow_run.id` to match the run. Tests include wrong/missing repository/workflow identity and wrong artifact-run cases. The API remains offline, does not load tokens or make network calls, and does not edit the RTM.
- The output clearly limits confirmation to one commit on Linux/Python 3.10 and 3.14 and describes the artifact as existence evidence only. The first-run procedure and the unchanged Partial RTM status preserve the synthetic-fixture and no-hosted-run limits. TC-CIHOST-001 to 006 are now defined in QA 14.7, described in TDD 44.2 and mapped in the RTM.
- Static checks passed: Ruff lint, Ruff format check, Pyright (0 errors/warnings), and `git diff --check`. Pytest collection found **131 tests**. The execution attempt showed **115 passed and 16 fixture setup errors** because pytest could not access its temporary directory (`WinError 5`); these errors are environmental, so the full focused suite is not runtime-verified in this sandbox.
- One minor hardening item remains: workflow path matching uses `startswith(".github/workflows/ci.yml")`, which also accepts suffixes such as `.github/workflows/ci.yml-malicious`. The expected workflow ID is the stronger repository-bound identifier, so this does not bypass the intended identity check when the caller supplies the correct external ID; nevertheless, constrain the path to the exact filename or the GitHub `@refs/...` suffix form and add a near-prefix rejection test.
- No real GitHub run was fetched or checked. These results verify the evidence checker locally only; they do not establish that hosted CI has passed or that the uploaded artifact's contents are correct.

## Recommendation

Accept the implementation and traceability with the path-boundary hardening noted above. Re-run all 131 focused tests in a host environment with working pytest temp storage, then use an actual completed GitHub Actions run's run/jobs/artifacts JSON with the independently sourced repository and workflow ID. Record that result before changing hosted-CI RTM status. Keep cross-platform, sdist-install and artifact-content claims out of scope.

**Entry recorded by:** Grace.

---

# Owner Decision - Hosted CI Confirmation Verification Fix

**Date:** 2026-12-14

Grace accepted the implementation with one hardening item, now fixed: the workflow path was matched with `startswith`, which also accepted `.github/workflows/ci.yml-malicious`. It must now be exactly `.github/workflows/ci.yml` or that name followed by `@` and a non-empty ref. Four rejection tests were added (near-prefix, longer name, sub-path, empty ref); the existing `@refs/heads/...` acceptance test still passes.

**Evidence:** Ruff check and format clean, Pyright 0 errors; 3766 tests pass in the repository `.venv` (the 131 focused tests became 135). This is independent runtime evidence for the full focused suite, which Grace could not run in her sandbox. Local Windows only. **Still not done:** no real GitHub run has been fetched or checked, so hosted CI remains unconfirmed; QA 14.7's manual first-run procedure is the next step for someone with repository access.

**Entry recorded by:** Claude (Owner Decision).

---

# Owner Decision - README Hosted CI Confirmation Update

**Date:** 2026-12-14

README only: a new subsection "Confirming a hosted CI run" (what to save, where the repository and workflow id must come from, the command, the output and exit codes, what "confirmed" means and its limits: one commit, Linux only, artifact existence only, no RTM change, synthetic-shape risk), the test count (3766) and `test_ci_confirmation.py` in the test list. The README still says hosted CI is unconfirmed, which remains true. No source, test or other doc changes; tests not rerun after the last full run (3766 passed).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - Early Render-Option Validation Tests

**Date:** 2026-12-14
**Scope:** Static review of `tests/unit/test_render_option_validation.py` against `AudioMixer`, `OfflineRenderer`, the public API and CLI. Tests were not run because the proposal is marked RED and its imported implementation is not present.

## Review

- The proposed coverage is broad and targets the actual late-failure cost: strict channel/clipping type and value checks, shared error messages, validation before DSP, no output on failure, API validation before parsing (including absent/malformed files), CLI exit/output behavior, valid-option regression cases, and renderer reuse/determinism. `bit_depth` precedence and argparse syntax errors are explicitly kept intact. The separation between correctness and efficiency is accurately described; current late validation does not produce an incorrect render, but wastes work and delays feedback.
- **Not implemented:** the test imports `validate_mix_options` from `svs.audio.mixer`, but that symbol is absent. `OfflineRenderer.render` currently checks composition type and seed, looks up voices and synthesizes events, then delegates `channels` and `clipping` checks to the final `AudioMixer.mix`. `SolfegeVoiceSynthesizer.render_file` parses before rendering. The test cannot pass until the shared validator and the proposed early call sites are implemented. The test header correctly says RED and awaits Product Owner approval.
- **Traceability is not yet defined.** TC-RENDER-008 to 011 appear only in the proposal; no matching cases or approved decision were found in QA/TDD/RTM. The proposal intentionally changes error precedence (options before voice/content errors and before file access), so record that behavior in QA/TDD and map the tests before treating it as contract.
- One assertion is too permissive: `test_render_009_an_option_error_now_comes_before_voice_and_content_errors` uses `pytest.raises(Exception, match="no-such-voice")`. The registry has a specific `VoiceNotFoundError`; assert that class so unrelated exceptions cannot satisfy the regression check.
- The planned validation order is internally clear: composition type, seed, channels, clipping, then content; `render_to_wav` still creates the WAV adapter first so invalid bit depth wins; `render_file` validates options before parsing. Preserve these explicit precedence tests when implementing the shared helper and avoid duplicating the validation rules in renderer/API.
- CLI integration coverage checks numeric syntax separately from a valid-but-out-of-range value and confirms no parse, synthesis or output occurs. Add the same no-work assertion for bad clipping with a missing input only if the implementation routes both values through the same API preflight and the additional case is useful; the current valid-file clipping case plus API missing/malformed-file cases otherwise cover the main contract.

## Recommendation

Request Product Owner approval before promoting the RED proposal. On approval, add one shared mixer validator and invoke it at the specified renderer/API boundaries; define TC-RENDER-008 to 011 and the changed error precedence in QA/TDD/RTM; tighten the unknown-voice test to `VoiceNotFoundError`; then run the focused module and relevant existing mixer, renderer, API and CLI suites. No tests were run for this static review.

**Entry recorded by:** Grace.

---

# Owner Decision - Early Render-Option Validation

**Date:** 2026-12-14

**Approved by the Product Owner:** all recommendations.

**Grace's findings fixed:**
- **Exact exception class:** the unknown-voice regression check now asserts `VoiceNotFoundError`, not `Exception`.
- **CLI clipping case:** added `svs render --clipping soft` with a missing input file; it reports the clipping error and does no parse or synthesis.
- **Traceability:** TC-RENDER-008 to 011 are defined in QA (after TC-RENDER-007) and mapped in the RTM (SRS-CORE-003, SRS-CLI-003, SRS-API-004, SRS-API-005; statuses unchanged). The test header's requirement list was corrected from "SRS-CLI-002 to 004" to SRS-CLI-003 (the render command). TDD 27.3, 31.1 and 34.1 record the new validation order.
- **Changed error precedence (recorded, as Grace asked):** an invalid `channels` or `clipping` is now reported before an unknown voice, an empty composition, a timeline error and (for `render_file`) a missing or malformed input file.

**Colin (tests):** `tests/unit/test_render_option_validation.py` (75 tests) header is GREEN.

**Carl (implementation):** `svs.audio.mixer.validate_mix_options` (the two checks the mixer already made, same messages, now called by `mix_detailed`); `OfflineRenderer.render` calls it after the seed check and before the voice lookup; `render_file` calls it before parsing. No other source change.

**Chuck (docs):** QA scope note, cases and scope table; RTM map and four requirement rows (reference only); TDD 27.3, 31.1, 34.1. I also fixed a stale line in TDD 27.3 ("Not rendered yet. Vibrato"), which had survived the vibrato rendering change. README not yet updated.

**Evidence:** Ruff check and format clean, Pyright 0 errors; 3841 tests pass in the repository `.venv` (3766 + 75). All existing renderer, mixer, API and CLI tests pass unchanged. Four deliberate breaks of the new behavior were caught earlier against the scratch implementation. Local Windows only.

**Open:** a first listening session; the first live hosted-CI verification (by a person with repository access); peak reverb memory unmeasured; the `AudioBuffer`/`FormantProcessor` frame guard; publishing and a release process; strict editable mode, sdist installation, macOS; logging and general configuration; stale GAP rows in the RTM; nothing committed. Late render-option validation is closed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - Early Render-Option Validation

**Date:** 2026-12-14
**Scope:** Final verification of the shared mix-option validator, renderer/API call order, focused tests and QA/TDD/RTM updates. Verification was local on Windows.

## Verification

- The approved implementation is present: `AudioMixer.mix_detailed`, `OfflineRenderer.render`, and `SolfegeVoiceSynthesizer.render_file` use the same `validate_mix_options` checks and preserve the established error messages. Renderer validation occurs after composition type/seed checks and before voice lookup or synthesis; file rendering validates before parsing. Valid options continue to flow through the existing rendering path.
- The prior review recommendations are closed: the unknown-voice assertion now requires `VoiceNotFoundError`, and the CLI has a bad-clipping/missing-input case that checks parsing and synthesis do not occur. QA defines TC-RENDER-008 to 011, TDD records the precedence, and RTM maps the cases without changing requirement status.
- Local static checks passed: Ruff lint, Ruff format check, Pyright (0 errors/warnings), and `git diff --check`. I ran the no-temp-path portion of the new test module: **60 passed, 15 deselected**. The combined focused and integration test run could not complete its temp-path cases because pytest received `WinError 5` accessing its temporary directory; those fixture setup errors are environmental, so I do not claim an independently completed full-suite run. The owner records 75 new cases and 3,841 total tests passing in its environment.
- The behavior is an efficiency and feedback improvement; this review found no change to valid-option output or correctness semantics. The defined precedence intentionally reports bad channels/clipping before content and file errors, while invalid bit depth remains first in `render_to_wav`.

## Recommendation

Accept the early-validation change against the approved contract. The 60 executable no-temp-path cases and static checks pass here; repeat the complete 75-case module and related mixer, renderer, API and CLI suites in an environment where pytest temporary directories work. The owner-reported full run provides additional evidence, but I could not reproduce it in this sandbox.

**Entry recorded by:** Grace.

---

# Owner Decision - README Early Render-Option Validation Update

**Date:** 2026-12-14

README only: the renderer, `render_file` and CLI `render` descriptions now say that `channels` and `clipping` are checked first (a bad option is reported before an unknown voice, an empty composition, a timeline error or a missing or malformed input file, with no work done and no output file), the test count (3841) and `test_render_option_validation.py` in the test list. No source, test or other doc changes; tests not rerun after the last full run (3841 passed).

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - Peak Reverb Memory Tests

**Date:** 2026-12-14
**Scope:** Static review of `tests/unit/test_memory_peak.py`, its child-process probe, the reverb/renderer frame limits and current memory requirements. Tests were not run; the file is a characterization proposal awaiting review and Product Owner approval.

## Review

- The measurement design has useful strengths: each operation runs in a fresh child process, the input is allocated before the baseline, and the operating-system high-water mark captures NumPy/FFT allocations that `tracemalloc` misses. It covers `ReverbEffect.process` and realistic 60-second renders with one/four tracks, mono/stereo and reverb on/off. The tests distinguish observations from an approved memory guarantee and explicitly skip unsupported platforms.
- **These are regression ceilings, not an acceptance budget.** No requirement sets an acceptable memory ceiling. The 10x reverb and render-factor limits are based on Windows/Python 3.14/NumPy 2.5.5 observations with margin. Same thresholds on Linux may vary with allocator, FFT and OS behavior; the first Linux CI run is still an empirical compatibility check. Do not use a passing result to claim that memory use is acceptable without Product Owner agreement on a supported workload and budget.
- **Maximum-workload figures are extrapolated, not measured.** The largest direct reverb input is five million frames; the renderer tests use 50�60 seconds. The configured buffer limit is 2^25 frames, and the 1.5�2 GB maximum estimate is derived from observed factors. FFT workspace changes at power-of-two boundaries, and workload parameters such as sample rate and decay affect the response size. Keep the estimate labeled as an estimate and do not claim a measured bound at the maximum frame count or across all allowed settings.
- **The tests do not establish a hard resource bound.** They check observed peak-memory ratios after the operation; the implementation still has no aggregate render-memory estimator, configurable budget, or controlled rejection before allocation. A large composition can therefore exhaust available memory even if all characterization cases pass. The proposed follow-ups (estimate/budget or reduce copies) correctly remain separate decisions.
- The Windows `PeakWorkingSetSize` and Linux `/proc/self/status` `VmHWM` are comparable peak-resident measures, but results are platform-specific. Report platform/runtime/NumPy details with any recorded number and retain a margin based on observed CI variance. The fresh-process comparison test also should assert the second subprocess return code before parsing stdout, so a probe failure produces a direct diagnostic.
- **Traceability is pending.** TC-MEM-001 to 005 and a TDD section are named in the test proposal but are not yet defined in QA/TDD/RTM. The TSD has a broad statement about avoiding unnecessary full-buffer duplication, but it does not define numerical thresholds. The proposal says no source change is needed; treat it as measurement evidence only unless the Product Owner separately approves a limit or implementation work.

## Recommendation

The measurement suite is a reasonable characterization baseline, subject to a decision on the intended supported workload and whether the proposed ceilings are only regression alarms or an approved requirement. Before approval, add TC-MEM-001 to 005 to QA, document measurement method and limitations in TDD, map them in RTM without implying a memory guarantee, and assert the uncached probe's return code. Run it on both Windows and Linux and record platform-specific factors. Keep the maximum-size figure explicitly extrapolated; consider an estimator, memory budget or incremental mixing as separately approved follow-up work.

No tests were run for this static review.

**Entry recorded by:** Grace.

---

# Owner Decision - Peak Reverb Memory Measurement

**Date:** 2026-12-14

**Approved by the Product Owner:** all recommendations.

**Grace's findings fixed:**
- **Return code:** the fresh-process test now asserts the second subprocess's return code (with its stderr) before parsing stdout.
- **Workload parameters:** the probe takes a decay time, and two cases were added. The longest decay (10 s) at 2^21 frames stays within the budget, and a longer decay can double the cost by crossing an FFT size: 1,990,000 frames measured 4.3 times the input at 1.5 s and 8.7 times at 10 s. Sample-rate cases were not added (frame count dominates).
- **Not an acceptance budget:** QA 14.8, TDD 42.6 and the RTM say these are regression ceilings, not an approved requirement; a pass does not mean the memory use is acceptable.
- **Estimates labeled:** the maximum-size figures (2.1 to 2.7 GB for the reverb alone, about 4 GB for four reverb voices, about 20 GB for 64 tracks) are extrapolations; the largest direct measurement is about 70 MB. Every number carries its platform: Windows, Python 3.14, NumPy 2.5.5, peak working set.
- **Traceability:** TC-MEM-001 to 005 are defined in QA 14.8 and mapped in the RTM (SRS-EXP-003, SRS-CORE-003; statuses unchanged, the SRS-EXP-003 note now says peak memory is measured as regression ceilings only).

**Colin (tests):** `tests/unit/test_memory_peak.py` (18 tests, about 35 seconds) and the child process `tests/unit/memory_probe.py`; header GREEN (characterization, no source change). **Carl:** no change. **Chuck:** QA 14.8 and scope table; RTM map and two rows; TDD 42.6. README not yet updated.

**Evidence:** Ruff check and format clean, Pyright 0 errors. A deliberate break (three extra FFT arrays held in the reverb) was caught by four tests. Full suite: 3858 passed, **1 failed**: `test_ci_006_every_action_is_pinned_to_a_full_commit_sha_with_a_version_comment`. The failure is not from this work. `.github/workflows/ci.yml` has an uncommitted edit by someone else that changes `actions/upload-artifact@cf430e0...` to `actions/upload-artifact@v7 # v7.0.2`, which breaks the SHA-pinning rule (TC-CI-006) and the README's statement that actions are pinned to full commit SHAs. I did not change or revert it. Windows only; no Linux measurement.

**Open:** the `ci.yml` edit above (revert it, or decide to drop SHA pinning and update TC-CI-006, TDD, TSD and README); an estimator plus configurable memory limit, or fewer copies (separate decisions; the 64-track worst case is the real exposure); a Linux measurement; a first listening session; the first live hosted-CI verification; the `AudioBuffer`/`FormantProcessor` frame guard; publishing and a release process; strict editable mode, sdist installation, macOS; logging and general configuration; stale GAP rows in the RTM; nothing committed.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - Peak Reverb Memory Tests

**Date:** 2026-12-14
**Scope:** Final verification of `tests/unit/test_memory_peak.py`, `tests/unit/memory_probe.py`, measurement claims, and QA/TDD/RTM alignment. Runtime was Windows, Python 3.14, NumPy 2.5.5.

## Verification

- All **18 peak-memory tests passed** locally in 34.72 seconds. Ruff lint and formatting passed, Pyright reported 0 errors/warnings, and `git diff --check` found no whitespace errors. The uncached child-process probe now asserts its return code, and the tests exercise both the default and maximum 10-second reverb decay, including an FFT-size boundary crossing.
- The suite measures peak working set in a fresh process and uses the current renderer/reverb implementation. It provides characterization and regression ceilings only. It does not prove an acceptable memory budget or impose a hard cap; no estimator or controlled failure exists for large renders. No Linux run was performed, and the maximum-size numbers remain extrapolations.
- **Documentation/input-size mismatch remains:** direct probe inputs top out at 5,000,000 reverb frames (40,000,000 bytes); the render cases produce at most 60 seconds of stereo output (2,646,000 frames, 42,336,000 bytes). QA 14.8 says the largest input is about 8.4 million frames/70 MB, while TDD 42.6 says inputs span 17 to 70 MB. Those sizes are not represented by the test arguments. Correct the statements to actual tested input/output sizes, or add a matching probe case if 70 MB was intended. Do not present an intermediate FFT allocation size as the input size.
- Traceability is now present: TC-MEM-001 to 005 appear in QA 14.8 and the RTM, and TDD 42.6 records method, thresholds, platform, extrapolations and limits. SRS-EXP-003 remains Partial; regression ceilings do not constitute perceptual or memory-budget acceptance.

## Recommendation

Accept the test harness and its Windows characterization result, with a documentation correction for the 70 MB/8.4-million-frame claim. Keep the regression ceilings explicitly separate from an approved resource budget. Run on Linux before relying on the same ceilings in hosted CI, and keep the maximum-frame estimates labeled as extrapolations. No source change or production memory guarantee is claimed.

**Entry recorded by:** Grace.

---

# Owner Decision - Peak Reverb Memory Verification Fix

**Date:** 2026-12-14

Grace accepted the harness and the Windows characterization with one documentation correction, now made. The documents said the tests used inputs of "17 to 70 MB" and "about 8.4 million frames"; the sizes actually exercised are reverb inputs of 4 to 40 MB (2^19 to 5,000,000 frames) and render outputs of 21 MB (mono, 60 s) or 42 MB (stereo), with a largest measured peak of about 0.4 GB. The larger figures (100 and 200 second renders, up to 142 MB of output, and an 8.4 million frame reverb) came from my exploratory runs, which are not part of the suite; QA 14.8, TDD 42.6 and the test header now say so. No probe case was added.

**Evidence:** documentation and a test-file comment only; the 18 memory tests, Ruff and Pyright are unaffected (last run: 18 passed, Ruff and Pyright clean). Windows only; no Linux run.

**Still open, and not from this work:** the uncommitted `.github/workflows/ci.yml` change (`actions/upload-artifact@v7` in place of the pinned SHA) still fails `test_ci_006_every_action_is_pinned_to_a_full_commit_sha_with_a_version_comment`; the full suite is 3858 passed, 1 failed until that is reverted or the pinning rule is changed deliberately.

**Entry recorded by:** Claude (Owner Decision).

---

# Owner Decision - README Peak Reverb Memory Update

**Date:** 2026-12-14

README only: a new subsection "Memory use" (the measured factors for the reverb and four render configurations, linear growth and about one mono buffer per extra track, the extrapolated maximum-size estimates including about 3 GB for ten minutes of four reverb voices at 44.1 kHz, and the warning that nothing estimates or limits memory before rendering), the test count (3859) and `test_memory_peak.py` with `memory_probe.py` in the test list. The ceilings are described as regression alarms, not an approved requirement; the Windows-only basis and the lack of a Linux or macOS result are stated. The suite sentence now says "with the committed `ci.yml` all pass" because the working copy of `ci.yml` has an uncommitted unpinned `upload-artifact@v7` that fails TC-CI-006 (last full run: 3858 passed, 1 failed). No source, test or other doc changes; tests not rerun.

**Entry recorded by:** Claude (Owner Decision).


# Owner Decision - Memory Budgets Adjusted After First Hosted Linux Run

The hosted CI run (Ubuntu, `VmHWM`) failed four TC-MEM tests: reverb 10.34 times the input (budget 10), render without reverb 8.47 (8), four voices in stereo 10.48 (10), and 1.52 mono buffers per extra track (upper bound 1.5). The charter note in `test_memory_peak.py` already said a failing first Linux run would be adjusted with evidence.

- Colin/Carl: budgets raised to 12, 10 and 12 times, and the per-track bound to 2.0 mono buffers (about 15 to 30 percent above the Linux values). The other budgets passed and are unchanged. No source change.
- Chuck: README, QA 14.8, TDD 42.6 and the test header now record both platforms.
- Caveat: the Linux figures come from the failure output only; the passing configurations' Linux values were not reported. The budgets remain regression alarms, not an approved requirement. Local rerun on Windows: 18 passed; Ruff and Pyright clean. Hosted CI not rerun.

---

# Grace Review - Peak Memory Budget Adjustment

**Date:** 2026-12-15
**Scope:** Review of the Linux-driven threshold changes in `tests/unit/test_memory_peak.py`, the reported hosted failure measurements, and README/QA/TDD/RTM consistency. No tests were run for this review; the adjustment record reports an 18-test Windows rerun.

## Review

- Raising only the ceilings implicated by the Ubuntu run is evidence-based and keeps the checks framed as regression alarms. The new limits are 12x for reverb, 10x for one-voice/no-reverb rendering, 12x for four-voice stereo, and 2.0 mono buffers per additional track. They exceed the recorded Ubuntu observations (10.34x, 8.47x, 10.48x and 1.52x) by about 16%, 18%, 15% and 32%, respectively. The one-voice/reverb and four-voice mono limits remain unchanged because they reportedly passed.
- The adjustment is calibrated from one hosted Linux run. It establishes that the old ceilings were too tight for that runner, but it is a limited basis for predicting run-to-run variance across GitHub hosts, Python versions and NumPy builds. The cited failure output did not include measurements for the configurations that passed, so the full Linux baseline is not yet known. Keep the new limits provisional regression thresholds and record all factors from a complete successful run, with its runner/Python/NumPy context, before claiming stable cross-platform characterization.
- The test and README correctly keep the figures out of product acceptance: there is no approved memory budget, hard limit, estimator or controlled rejection. The maximum-frame workload remains extrapolated. A wider ceiling can also mask an actual regression smaller than the newly allowed margin, so future adjustments should continue to require measurement evidence and owner review rather than being made just to green CI.
- **Traceability is stale in two places.** QA 14.8, README and the adjustment entry acknowledge the hosted Linux measurements, but TDD 42.6 still lists Linux measurements as not implemented, and the SRS-EXP-003 RTM note still says there is no Linux result. Update those statements to say Linux was measured in one hosted run and its partial failure drove the threshold changes; do not imply a repeated or complete Linux baseline.
- The thresholds described as �about 25 percent above measurements� are anchored in Windows exploratory values for some configurations and the single Linux failure values for others. Document the basis per configuration, rather than implying every limit is 25 percent above a complete two-platform measurement set.

## Recommendation

Accept the targeted threshold increases as a practical CI compatibility adjustment, not as proof of an acceptable memory budget or a stable Linux baseline. Reconcile TDD 42.6 and the SRS-EXP-003 RTM note with QA/README. On a green hosted run, capture every configuration�s measured factor and the Python/NumPy context; consider at least one repeat before calling the ceilings stable. Retain the explicit maximum-size extrapolation and keep resource estimation or pre-allocation limits as separate decisions.

**Entry recorded by:** Grace.


---

# Owner Decision - Memory Budget Adjustment Verification Fix

**Date:** 2026-12-15

Grace accepted the targeted increases as provisional regression thresholds. Fixed the two stale statements: TDD 42.6 ("Not implemented") and the SRS-EXP-003 RTM note now say Linux was measured in one hosted run (only its four failures reported; no complete or repeated baseline). TDD 42.6 now documents the basis per configuration (14 and 18 from Windows exploratory values, passing on Linux; 12, 10, 12 and 2.0 from the Linux failures), and the README margin reads "about 15 to 30 percent". Open: on a green hosted run, record every factor with runner, Python and NumPy versions, and repeat once before calling the ceilings stable. Documentation only; tests not rerun.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - Peak Memory Budget Adjustment

**Date:** 2026-12-15
**Scope:** Final verification of the revised `test_memory_peak.py` ceilings and their documentation. Focused tests were run locally on Windows; no new hosted Linux run was available.

## Verification

- All **18 memory tests passed** locally in 40.69 seconds. Ruff lint and format passed, Pyright reported 0 errors/warnings, and `git diff --check` found no whitespace errors. Pytest emitted a non-fatal cache-path warning; the test run itself completed successfully.
- The changes raise only the ceilings that exceeded the first hosted Ubuntu run: reverb 10 to 12, one-voice/no-reverb render 8 to 10, four-voice stereo 10 to 12, and per-extra-track upper bound 1.5 to 2.0. These cover the observed factors 10.34, 8.47, 10.48, and 1.52, respectively. This is a defensible calibration for regression tests, not a product memory budget.
- QA 14.8 and TDD 42.6 now describe the actual tested input/output sizes, distinguish Windows measurements from the limited Linux run, explain the per-configuration basis for ceilings, and preserve the maximum-size estimates as extrapolations. The SRS-EXP-003 RTM note now acknowledges one Linux run and that only its four failures were reported. No complete or repeated Linux baseline exists, and no resource estimator or controlled memory limit is implemented.
- One small wording mismatch remains: README says the revised margin is �about 15 to 30 percent,� while TDD says 15 to 32 percent. The 2.0 per-track ceiling is about 31.6% above the observed 1.52, so README should say 15 to 32 percent (or state the per-track margin separately).

## Recommendation

Accept the revised ceilings as provisional, evidence-based regression thresholds. Align the README margin wording with TDD, and retain the limitations that only one Linux run is represented, the passing Linux configurations lack reported factors, and maximum-size values are extrapolated. Capture all Linux factors with runner, Python and NumPy versions on a green hosted run, then repeat once before describing the thresholds as stable. A passing suite does not establish acceptable peak memory.

**Entry recorded by:** Grace.


---

# Owner Decision - Memory Budget Adjustment Final Fix

**Date:** 2026-12-15

Grace accepted the revised ceilings as provisional. Fixed the one wording mismatch: README now says "about 15 to 32 percent", matching TDD 42.6. README only; tests not rerun (Grace's run: 18 passed, Ruff, Pyright clean). Still open: capture every Linux factor with runner, Python and NumPy versions on a green hosted run and repeat once before calling the ceilings stable; the uncommitted `ci.yml` edit awaits Tim's decision.

**Entry recorded by:** Claude (Owner Decision).


---

# Owner Decision - README Memory Budget Adjustment Update

**Date:** 2026-12-15

README only ("Memory use"): states which four ceilings were raised and why (hosted Linux measured 10.34, 8.47, 10.48 and 1.52), that Linux used more than Windows, and that the new ceilings are provisional until a complete green hosted run is recorded and repeated once. No other change; tests not rerun.

**Entry recorded by:** Claude (Owner Decision).


---

# Owner Decision - Memory Budgets Adjusted After WSL Ubuntu Run

**Date:** 2026-12-15

At Tim's request the memory tests were run on Ubuntu under WSL2 (Python 3.14.4, NumPy 2.5.5, virtualenv outside the repo). 15 of 18 passed. Failures: four voices with reverb 18.17 (budget 18), four voices in stereo 12.54 (12), stereo against mono 1.38 (1.3). Also measured: reverb 9.12, 6.68, 7.76, 5.33 and 10.32 (10 s decay); one voice without reverb 8.61; one voice with reverb 12.67; 1.83 mono buffers per extra track. The reverb matches hosted CI (10.32 against 10.34); renders ran up to 20 percent higher, so the cause is probably allocator or kernel behaviour (not confirmed).

- Colin/Carl: ceilings raised to 22 (four voices), 15 (four voices stereo) and 1.5 (stereo against mono), about 20 percent above the highest value seen. No source change.
- Chuck: README, QA 14.8, TDD 42.6 and the test header record the second environment.
- Caveats: one run per environment, no spread measured (the test module caches each measurement, so repeats inside one process add nothing); hosted CI not rerun; the Python 3.10 job is not covered. Still provisional regression alarms, not an approved requirement.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - WSL Memory Budget Adjustment

**Date:** 2026-12-15
**Scope:** Static review of the WSL2 peak-memory results, revised test ceilings and README/QA/TDD/RTM estimates. No tests were run for this review; the WSL2 results are owner-reported from one run on Ubuntu, Python 3.14.4 and NumPy 2.5.5.

## Review

- The WSL2 results show higher renderer factors than the hosted Ubuntu run: four voices with reverb 18.17x (prior ceiling 18), four voices stereo 12.54x (12), and stereo/mono 1.38x (1.3). Raising the first two ceilings to 22 and 15 leaves about 21% and 20% margin, respectively. The per-track increment of 1.83 is covered by the existing 2.0 bound with about 9% margin.
- **The adjustment note overstates the per-track margin.** It says all new limits are about 20% above the highest WSL value, but 2.0/1.83 is only 9.3% above, and the stereo/mono limit 1.5/1.38 is 8.7% above. The test now permits stereo/mono up to 1.5, so either justify that narrower margin with repeat measurements or raise it to a value consistent with the intended margin (about 1.7 for 20%). Avoid describing the one-run measurements as a stable variance estimate.
- **Maximum-size estimates have not been recalculated for the higher WSL factors.** README, QA 14.8 and TDD 42.6 still cite about 4 GB for a four-voice mono render and about 20 GB for 64 tracks, based on earlier factors. Applying the WSL four-voice factor 18.17 to a 2^25-frame mono output (about 268 MB) gives roughly 4.9 GB. Using the measured one-voice reverb factor 12.67 plus 63 additional tracks at 1.83 mono buffers each gives roughly 34 GB for 64 tracks. These remain extrapolations and assume the measured linear scaling continues; either recalculate/document platform-specific estimates or explicitly state that the published estimates use the Windows factors and are not updated for WSL.
- **Traceability is incomplete:** QA, TDD and README record WSL2 as a second Linux environment, but the SRS-EXP-003 row in the RTM still mentions only Windows and one hosted Linux run. Update it to include the single WSL2 result and preserve the caveat that both Linux datasets are one-run samples, not repeated CI baselines.
- It is useful that the suite remains a characterization tool without changing renderer code or claiming an approved memory budget. The WSL2 run does not establish a hard bound, Linux stability, Python 3.10 behavior or maximum-size memory use. The 15/18 result is enough to identify undersized ceilings, but not enough to settle normal run-to-run variation.

## Recommendation

Accept the 22 and 15 ceilings provisionally as evidence-based regression thresholds. Before treating the WSL adjustment as final, resolve the stereo/mono margin rationale, recalculate or explicitly qualify the maximum-size estimates using the new WSL factors, and update the RTM's platform evidence. Repeat the WSL/hosted measurements before calling the ceilings stable; keep all maximum-size figures labeled as extrapolations and all thresholds separate from an approved memory budget.

**Entry recorded by:** Grace.


---

# Owner Decision - WSL Memory Budget Adjustment Verification Fix

**Date:** 2026-12-15

Grace accepted 22 and 15 provisionally. Fixed her findings:
- **Margins overstated:** the per-track bound (2.0 against 1.83, 9 percent) and stereo against mono (1.5 against 1.38, 9 percent) were raised to 2.2 and 1.7 (about 20 percent), in the test, README, QA and TDD.
- **Maximum-size estimates:** README, QA 14.8 and TDD 42.6 keep the Windows figures (about 4 GB and 20 GB) and add the WSL2 ones: about 4.9 GB (18.17 x 268 MB) and about 34 GB (12.67 plus 63 tracks at 1.83 mono buffers), labelled extrapolations that assume linear scaling.
- **RTM:** the SRS-EXP-003 note now includes the single WSL2 run and says both Linux datasets are one-run samples.

Reruns: 18 passed on Windows and 18 passed on WSL Ubuntu; Ruff and Pyright clean. Hosted CI not rerun.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - WSL Memory Budget Adjustment

**Date:** 2026-12-15
**Scope:** Final review of the WSL2-driven memory ceilings, estimates and QA/TDD/RTM/README alignment. I reran the focused suite on Windows; the sandbox denied WSL distro enumeration, so I could not rerun the measurements in WSL.

## Verification

- The revised ceilings now provide the intended margin over the reported WSL2 values: four-voice mono 22 vs 18.17 (about 21%); four-voice stereo 15 vs 12.54 (about 20%); stereo/mono 1.7 vs 1.38 (about 23%); per-extra-track 2.2 vs 1.83 (about 20%). This corrects the previous 1.5 and 2.0 ceilings, which had only about 9% headroom for the latter two measurements.
- TDD and QA now record the WSL2 environment, per-configuration ceilings, the one-run limitation and recalculated maximum-frame extrapolations (about 4.9 GB for four voices and 34 GB for 64 tracks using WSL2 factors). README reflects the higher projections and provisional status. The RTM now acknowledges one hosted Linux run and one WSL2 run; neither is a repeated baseline, and the hosted run has not been rerun green. The owner decision records a post-adjustment WSL rerun with all 18 cases passing; I could not independently repeat it because this sandbox denies WSL distro enumeration.
- The focused memory suite passes on Windows: **18 passed** in 37.66 seconds. The owner records a post-adjustment WSL rerun with **18 passed**; that confirms the revised ceilings on that one WSL2 environment, but I could not independently reproduce it because WSL access failed with `Wsl/EnumerateDistros/Service/E_ACCESSDENIED`. Ruff lint/format, Pyright (0 errors/warnings) and `git diff --check` passed. Pytest emitted a non-fatal cache-path warning. Hosted CI has not been rerun green.
- Two minor document mismatches remain. README still says �Linux has only the hosted CI run� despite describing WSL2 earlier; clarify it has one hosted run and one WSL2 run. QA 14.8's opening scope still describes all ceilings as �about 25 percent above what was measured,� although the WSL-adjusted ceilings are about 20 to 23 percent above the reported values. Replace that blanket statement with the per-configuration basis already documented in TDD.
- No memory acceptance budget, estimator or controlled allocation limit is established. Maximum-size figures remain extrapolations under a linear-scaling assumption; no claim is made that they are measured or safe for a particular machine.

## Recommendation

Accept the revised 22, 15, 1.7 and 2.2 ceilings as provisional regression thresholds: their margins now match the WSL observations. Correct the two summary phrases in README and QA. Keep the estimates platform-labeled and extrapolated, and treat stability as pending until a green hosted run records all factors and the WSL suite passes again in a repeated run. A passing Windows run verifies the adjusted tests locally but does not validate Linux behavior.

**Entry recorded by:** Grace.


---

# Owner Decision - WSL Memory Budget Adjustment Final Fix

**Date:** 2026-12-15

Grace accepted 22, 15, 1.7 and 2.2 as provisional. Fixed her two wording items: the README now says Linux has one hosted run and one WSL2 run, each a single sample; the QA 14.8 scope no longer says all ceilings are "about 25 percent above what was measured" and instead says 15 to 32 percent above the values of the environment that set each, with the per-configuration basis in TDD 42.6. Documentation only; tests not rerun (the 18 passed on Windows and WSL before this edit). Her sandbox could not enumerate WSL, so the WSL rerun is mine alone. Open: a green hosted run recording every factor, and a repeated WSL run, before the ceilings are called stable; the uncommitted `ci.yml` edit awaits Tim.

**Entry recorded by:** Claude (Owner Decision).


---

# Owner Decision - README WSL Memory Budget Update

**Date:** 2026-12-15

README only ("Memory use"): the single long paragraph about the ceilings is replaced by a table (check, ceiling, Windows / hosted Linux / WSL2 values, what raised it), the provisional-status text, and a short procedure for repeating the Linux measurement from Windows (WSL2 or Docker, not Git Bash; virtual environment outside the repository). The figures are those already in QA and TDD; nothing new was measured and tests were not rerun.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Review - README Memory Budget Update

**Date:** 2026-12-15
**Scope:** Review of the README "Memory use" section against the revised memory tests, the WSL2/hosted Linux evidence, and QA/TDD/RTM notes. This was a documentation review; no tests were run.

## Review

- The update is substantially clearer: Windows characterization figures are identified by their runtime, the Linux table distinguishes hosted Ubuntu from WSL2 and marks unreported values, the regression ceilings are separated from acceptance limits, and the maximum-size WSL2 projections (about 4.9 GB for four voices and 34 GB for 64 tracks) are explicitly tied to the higher factors. The reproduction instructions specify a Linux kernel and keep the virtual environment outside the checkout.
- **Run-count wording is stale.** README says each Linux environment has one run and only one WSL2 run exists. The handoff now records an initial WSL2 measurement run (15/18 passing under the previous ceilings) and a post-adjustment WSL2 verification run (18/18 passing). Clarify that there are two WSL2 executions but only one reported calibration sample; the post-adjustment pass does not establish run-to-run variance. The hosted CI run has not been repeated green.
- The table's one-voice/reverb row shows 11.8 Windows and 12.67 WSL2 against a ceiling of 14, but its reason says only "not raised." This ceiling has about 18.6% headroom over its Windows calibration value but only about 10.5% over the WSL2 result. The TDD documents its Windows basis; consider saying that in the README table/nearby note so readers do not infer every ceiling has 15�32% headroom over every environment's highest observation.
- The revised ceiling values and the WSL2 extrapolations agree with TDD 42.6. The section correctly states that estimates are not measured maximums, no memory limiter exists, and these regression tests do not define acceptable memory use. Keep those cautions visible.

## Recommendation

Keep the README update, with a small correction to describe the two WSL2 executions and distinguish the original calibration sample from the post-adjustment pass. Clarify that the 14x one-voice/reverb ceiling is based on Windows exploratory measurements and sits about 10.5% above the single WSL2 factor (12.67); retain the provisional status until a green hosted run records all factors and the adjusted suite is repeated. No memory acceptance guarantee is supported by these tests.

**Entry recorded by:** Grace.


---

# Owner Decision - README Memory Budget Update Verification Fix

**Date:** 2026-12-15

Grace kept the README update with two corrections, now made: (1) the run-count wording says WSL2 was executed twice (15/18 before the adjustment, 18/18 after) but gave one calibration sample, and the second pass says nothing about variance; the hosted run is not repeated green. (2) The one-voice reverb ceiling (14) is described as set from Windows values and only about 10.5 percent above the WSL2 value (12.67), so the README (and the matching QA 14.8 sentence) no longer claim every ceiling has 15 to 32 percent headroom everywhere. README and QA only; tests not rerun.

**Entry recorded by:** Claude (Owner Decision).

---

# Grace Final Verification - README Memory Budget Update

**Date:** 2026-12-15
**Scope:** Final review of the README memory section against the WSL2 rerun record, test ceilings and QA/TDD/RTM estimates. This was a documentation-only verification; no tests were run.

## Verification

- The earlier review findings are addressed: README identifies the 14x one-voice/reverb ceiling as based on Windows values and states that it has about 10.5% margin over the WSL2 value (12.67). It distinguishes the WSL2 pre-adjustment 15/18 run from the post-adjustment 18/18 verification and correctly says that the latter does not establish run-to-run variance.
- The table and narrative consistently list the revised ceilings (12, 10, 14, 22, 15, 1.7 and 2.2) and separate Windows, hosted Linux and WSL2 observations. The WSL2 maximum-frame projections (about 4.9 GB for four voices and 34 GB for 64 tracks) match QA/TDD and remain labeled as extrapolations. The text keeps the ceilings provisional and does not call them an approved memory budget.
- One small wording ambiguity remains in the preceding paragraph: it says Linux has �one hosted CI run and one WSL2 run,� while the following paragraph explains that WSL2 was executed twice (one calibration run and one post-adjustment verification). Change the earlier phrase to �one hosted CI calibration sample and one WSL2 calibration sample,� with the separate WSL2 verification run noted, to avoid implying there was only one WSL2 execution.
- Hosted CI still has no green rerun recording every factor, and the reported WSL2 results are one calibration sample plus one post-adjustment pass. The latter confirms the revised ceilings in that run but does not quantify variance. No memory acceptance limit or pre-allocation guard is established.

## Recommendation

Accept the README update. Make the small �one WSL2 run� to �one WSL2 calibration sample� wording refinement, then retain the provisional status until hosted CI records every factor on a green run and the adjusted suite is repeated. Keep maximum-size values clearly labeled as estimates and avoid treating passing regression checks as evidence of acceptable memory consumption.

**Entry recorded by:** Grace.


---

# Owner Decision - README Memory Budget Update Final Fix

**Date:** 2026-12-15

Grace accepted the README update. Fixed the one wording item: the paragraph before the table now says Linux has one hosted CI calibration sample and one WSL2 calibration sample, and that WSL2 was run once more after the adjustment (which only confirms the new ceilings). README only; tests not rerun. Open: a green hosted run recording every factor and a repeated adjusted suite before the ceilings are called stable; the uncommitted `ci.yml` edit awaits Tim; nothing is committed.

**Entry recorded by:** Claude (Owner Decision).
