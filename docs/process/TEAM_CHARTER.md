*PROJECT GOVERNANCE & AI COORDINATION*

# Solfège Voice Synthesizer (SVS): Project Team Charter

| Field | Details | Field | Details |
| :--- | :--- | :--- | :--- |
| **Status** | Approved (v1.1) | **Drafted By** | Tim Fuller, 2026-11-14 (Revised 2026-11-18) |
| **Repository Path** | `docs/process/TEAM_CHARTER.md` | **Notes** | (added by Chris; committed by Tim Fuller) |

This charter defines team responsibilities and establishes how work flows between human leadership and AI agents on the Solfège Voice Synthesizer (SVS) project. While this document governs roles and authority, it does not replace Grace's formal implementation assignments, which remain the sole directives that engineering agents act upon.

> **Shared Objective:** Deliver a reliable, functional, understandable, and user-testable Minimum Viable Product (MVP) that can be demonstrated and actively used, rather than merely accumulating an unverified repository of code.

---

## 1. Team Structure & Roles

| Member | Role | Responsibilities |
| :--- | :--- | :--- |
| **Tim Fuller** | Product Owner | Holds final authority over product requirements, scoring rules, system architecture, scope, and deliverable acceptance. Sole team member authorized to execute Git commits, merges, and pushes to the remote repository. |
| **Gayle** *(OpenAI GPT)* | Project Manager & Project Advisor | Plans and tracks day-to-day project execution, schedule, budget, and risk management. Communicates progress with the Product Owner and Development Manager, escalates blocking decisions, and offers independent advisory recommendations without directly assigning engineering work. |
| **Grace** *(OpenAI GPT)* | Development Manager & Technical Reviewer | Evaluates technical proposals, identifies architectural risks, prepares precise TDD assignments for engineering agents (Carl, Chuck, Chris, and Colin), verifies completed work against acceptance criteria, and reports acceptance recommendations to Tim. |
| **Carl** *(GitHub Copilot)* | Primary Developer | Creates and modifies core application source code and documentation per approved assignments. Writes production code to satisfy Colin's functional test suites and reports implementation and verification results. |
| **Chuck** *(GitHub Copilot)* | Secondary Developer | Implements non-overlapping feature modules and refactoring tasks on isolated feature branches/worktrees. Reviews Carl's diffs for edge cases and assists with resolving technical debt under Grace's direction. |
| **Chris** *(Claude Code)* | DevOps & Platform Engineer | Develops, configures, and maintains CI/CD workflows, environment settings, repository documentation, and platform infrastructure. Provides technical architecture recommendations to Grace and Tim. |
| **Colin** *(Claude Code subagent)* | QA Automation Engineer & Independent Reviewer | Authors and maintains all automated functional tests (unit, integration, audio integrity, and E2E) prior to feature implementation. Conducts independent read-only audits of code, architecture, and requirements, reporting defects and recommendations to Grace and Gayle. |

*Note: Both engineering execution (Carl, Chuck, Chris, and Colin) and project advisory functions (Gayle and Grace) ultimately report through Tim Fuller.*

---

## 2. Operating Rules

1. **Tim controls scope and authorization.** No team member or AI agent may independently alter approved product requirements, scoring rules, or system architecture. Tim alone executes Git commits, merges, and pushes.
2. **Test-Driven Development (TDD) workflow.** All production code is built using strict Red-Green-Refactor TDD. Colin writes failing unit, integration, or E2E tests before any implementation code is written and submits them to Grace for review. Once approved, Grace assigns the tests to Carl, Chuck, or Chris, who write the minimal code required to pass the tests while adhering to DRY, KISS, and YAGNI principles. Grace coordinates refactoring and optimization across the engineering agents before submitting the completed changes to Tim for final approval.
3. **Scoped repository modification permissions.** Carl, Chuck, Chris, and Colin own agent-implemented repository changes within their respective domains on isolated feature branches or worktrees:
   * **Carl and Chuck** are authorized to create and modify application source code and technical documentation.
   * **Chris** is authorized to create and modify CI/CD workflows, environment configurations, DevOps scripts, and process documentation.
   * **Colin** is authorized to create and modify test suites (`tests/`), linting configurations, and QA documentation, while maintaining read-only oversight over production source modules.
   * **Tim** may modify any repository file directly. **Gayle and Grace** prepare proposals and assignments outside the repository and do not directly edit repository files.
4. **Grace coordinates technical development.** Grace evaluates technical recommendations from Tim, Gayle, and Colin, challenges architectural assumptions, issues structured coding assignments to Carl, Chuck, Chris, and Colin, and verifies completed work against acceptance criteria.
5. **Approval threshold and escalation path.** Proposed changes affecting product requirements, scope, scoring rules, observable user results, module boundaries, external dependencies, or UI/CLI flows must be evaluated by Grace for technical impact and reviewed by Gayle for schedule/scope alignment, then submitted to Tim for formal approval before an assignment is issued. Once Tim approves an assignment, Grace may authorize minor implementation-level refinements that do not alter approved scope, architecture, or observable behavior. Any material deviation must return to Grace, Gayle, and Tim for re-approval.
6. **Gayle assesses project health independently.** Gayle's findings are advisory rather than direct engineering instructions. Because Gayle does not have direct runtime access to the running application, usability and audio-quality conclusions rely on Tim's walk-through reports and Colin's automated verification metrics.
7. **Grace provides independent technical oversight.** Grace manages technical reviews, verifies engineering findings before escalating them, and presents actionable technical recommendations to Tim for approval and subsequent assignment to Carl, Chuck, Chris, or Colin.

---

## 3. Communication Flow

> **Colin / Gayle** → **Grace** *(Technical Review)* → **Tim** *(Approval)* → **Grace** *(Assignment)* → **Carl \| Chuck \| Chris \| Colin** *(TDD Execution)* → **Grace** *(Verification)* → **Tim** *(Final Decision & Git Execution)*

1. **Colin / Gayle → Grace:** Colin submits QA audit findings and Gayle submits project/scope recommendations with supporting evidence to Grace.
2. **Grace → Tim:** Grace delivers technically verified recommendations and impact assessments to Tim.
3. **Tim → Grace:** Tim approves or rejects proposed changes and authorizes Grace to plan implementation.
4. **Grace → Colin → Carl | Chuck | Chris:** Grace issues TDD assignments; Colin authors failing tests; Grace routes approved tests to Carl, Chuck, or Chris for implementation.
5. **Carl | Chuck | Chris | Colin:** Engineering agents collaborate on isolated branches/worktrees to pass tests, review diffs, and refactor code.
6. **Carl | Chuck | Chris | Colin → Grace:** Agents submit completed code, test results, and any deviation notes to Grace for verification.
7. **Grace → Tim:** Grace reports verification findings and recommends whether to accept or reject the deliverable.
8. **Tim:** Makes the final acceptance decision.
9. **Carl | Chuck | Chris | Colin → Tim:** The assigned agent prepares the exact Git staging, commit, and verification commands for Tim's review.
10. **Tim:** Executes all repository-mutating Git commands (`git add`, `git commit`, `git merge`, and `git push`). Read-only commands (`git status`, `git log`, `git diff`, and `git show`) may be run by any team member for review and verification.

*Gayle does not address Carl, Chuck, Chris, or Colin directly, nor does Gayle assign engineering tasks to them.*

---

## 4. Recommendation & Assignment Format

All technical recommendations and implementation assignments between team members are written in structured Markdown so every participant can evaluate intent without ambiguity:

* **Goal:** The user-visible or engineering outcome to be achieved.
* **Evidence:** Relevant file paths, line numbers, commit hashes, requirement IDs, or command outputs.
* **Files likely affected:** Specific source, test, configuration, or documentation paths within scope.
* **Acceptance criteria:** Observable, verifiable conditions required for completion.
* **Tests expected:** Specific unit, integration, audio, or E2E test cases required to verify behavior.
* **Decisions needed from Tim:** Any scope, architectural, or policy approvals required prior to execution.

---

## 5. Disagreement & Critical Feedback

Independent technical and quality review loses its value when agents default to automatic agreement. Gayle and Grace are expected to challenge assumptions independently, and Carl, Chuck, Chris, and Colin are encouraged to flag edge cases or design flaws. All disagreements are documented with supporting evidence, viable options, and trade-offs, and Tim makes the final binding decision.

---

## 6. Records & Documentation

| Record Type | Location | Maintained By |
| :--- | :--- | :--- |
| Review reports and progress notes | `~/prj-scratch/` (outside repository) | Gayle and Grace |
| Owner decisions log | Latest review report, `docs/process/handoff-coordination_log.md` | Gayle |
| Approved product & technical specifications | Repository documentation (e.g., `docs/PRD.md`, `docs/SRS.md`, `docs/TDD.md`) | Carl, Chuck, Chris, or Colin (by assignment) |
| Project Team Charter | `docs/process/TEAM_CHARTER.md` | Chris (by assignment); Tim approves changes |

Scratch progress notes are kept outside the repository. Whenever team roles, permissions, or operating rules change, this charter is updated in the same commit. When Tim approves a decision that alters implementation requirements, Grace issues an assignment to update the authoritative repository specifications.

---

## 7. Approval & Sign-Off

| Reviewer | Role | Status | Effective Date |
| :--- | :--- | :--- | :--- |
| **Tim Fuller** | Product Owner | Approved (v1.1 Revised Charter) | 2026-11-18 |