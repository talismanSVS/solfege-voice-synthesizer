# Solfège Voice Synthesizer (SVS)

A Python platform that turns musical input (MIDI notes or structured events) into sung **Solfège** syllables (Do, Re, Mi, Fa, Sol, La, Ti) using formant-based vocal synthesis.

> **Project status: pre-implementation (documentation baseline).** The repository currently contains the specification set, team governance, and repository controls. There is no application source code, tests, or packaging yet (`pyproject.toml` is an empty placeholder). Everything below describes the planned product, not working features.

## Planned capabilities (MVP)

Per [PRD §30](docs/PRD.md), the MVP is a complete end-to-end synthesis path:

```
MIDI note / event → frequency → Fixed-Do mapping → Solfège syllable
  → phonetic components → vocal DSP → ADSR envelope → audio (WAV)
```

Required MVP features:

- MIDI note-to-frequency conversion and Fixed-Do mapping (seven natural syllables)
- Harmonic source generation with basic vowel and consonant processing
- ADSR envelope and vibrato
- At least four voice profiles (JSON-configurable)
- Solo mode and four-voice choir mode
- WAV export (initial rendering mode is offline; real-time scope is defined in the PRD/SRS)
- JSON composition support
- Python API and CLI
- Automated unit tests

## Technology

- Python 3.10 or later ([TSD](docs/TSD.md))
- NumPy-class numerical library for DSP
- pytest-compatible test framework
- Windows is the primary stated platform; MIDI device support depends on the chosen Python MIDI backend

## Planned architecture

Modular, layered, pipeline-based design ([SAD](docs/SAD.md)). Target layout:

```
src/svs/   api, application, domain, solfege, phonetics, synthesis, dsp,
           voices, composition, midi, audio, configuration, infrastructure, cli
config/    voices, mappings, defaults
examples/  compositions, api
tests/     unit, integration, regression, e2e
output/    rendered audio
```

Only `docs/` exists today.

## Roadmap

0.1 Foundation → 0.2 Basic Synthesizer → 0.3 Solfège Voice → 0.4 Expressive Voice → 0.5 Musical Performance → 0.6 Choir → 1.0 Production MVP. Details in [PRD §31–32](docs/PRD.md).

## Documentation

All documents are in [docs/](docs/) (current revision v1.1, Draft, 2026-12-05).

| Document | Purpose |
|---|---|
| [CD.md](docs/CD.md) | **Canonical definitions**: voice-profile schema/units, `PhoneticEvent`, exception tree, formant baseline. Wins over any conflicting document |
| [PRD.md](docs/PRD.md) | Product requirements, MVP definition, roadmap, release plan |
| [SRS.md](docs/SRS.md) | Software requirements specification |
| [SAD.md](docs/SAD.md) | Software architecture |
| [TDD.md](docs/TDD.md) | Technical design |
| [TSD.md](docs/TSD.md) | Technical specifications (tooling, dependencies) |
| [SPV_Spec.md](docs/SPV_Spec.md) | Solfège phoneme and vowel specification |
| [VPC_Spec.md](docs/VPC_Spec.md) | Voice-profile configuration specification |
| [QMP.md](docs/QMP.md) | Quality management plan |
| [QA_TEST_PLAN.md](docs/QA_TEST_PLAN.md) | QA test plan and test cases |
| [RTM.md](docs/RTM.md) | Requirements traceability matrix |
| [process/TEAM_CHARTER.md](docs/process/TEAM_CHARTER.md) | Team roles and operating rules (PDF copy included) |
| [process/handoff-coordination.log](docs/process/handoff-coordination.log) | Agent hand-off and owner-decision log |

## Team and governance

The project is run by a human Product Owner (Tim Fuller) with AI agents in defined roles (project management, development management, development, DevOps, QA). See the [Team Charter](docs/process/TEAM_CHARTER.md). Key rules:

- **Strict TDD** (Red-Green-Refactor): QA writes failing tests first; implementation follows.
- **Scope and architecture changes** need Product Owner approval.
- **Only the Product Owner** runs repository-mutating Git commands (add, commit, merge, push). Agents work on isolated branches/worktrees and prepare commands for review.
- [CODEOWNERS](.github/CODEOWNERS) requires `@talismanSVS` approval on all changes, including CODEOWNERS itself.

## Contributing

Work is assigned through the charter's workflow; unsolicited changes to requirements, scope, or architecture will not be accepted. Branches: `main` (protected) and `development`.

## License

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE) for details.
