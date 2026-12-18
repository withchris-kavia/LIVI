[CodeWiki](../../index.md) / [Artifacts](../index.md) / [Automotive lifecycle](index.md)

# Verification planning and test derivation

## Objective and status

Verification planning links approved obligations to observable outcomes at component, integration, system, and vehicle levels. Specifications define intended behavior; implementation analysis identifies states, boundaries, and failure paths that refine the verification inventory. The two views are reconciled before test approval and execution.

**This page defines a proposed method and an illustrative obligation inventory.** It does not create executable tests or formal Spec Builder test-case artifacts. Existing fixtures were read, not run; proposed cases below have status NOT RUN or BLOCKED pending approved inputs.

## Dual-source generation and feedback cycle

```mermaid
flowchart TD
    R["Approved requirements and interface baseline"] --> S["Spec-derived scenarios and acceptance oracles"]
    C["Versioned code and configuration"] --> A["Code-derived branches, states, boundaries and faults"]
    S --> M["Reconcile by stable requirement and test identities"]
    A --> M
    M --> D{"Missing, conflicting or unowned behavior?"}
    D -->|Yes| Q["Systems or SME clarification"]
    Q --> M
    D -->|No| O["Independent oracle and test review"]
    O --> P["Prepare approved environments, fixtures and calibration"]
    P --> E["Execute software and authorized physical tests"]
    E --> V["Validate evidence identity and expected versus actual result"]
    V --> G{"Meets all applicable obligations?"}
    G -->|No: implementation defect| F["Fix and rerun affected regression set"]
    F --> C
    G -->|No: requirement ambiguity| Q
    G -->|Evidence unavailable| B["BLOCKED or NOT RUN; retain obligation"]
    G -->|Yes| L["Verification acceptance and system validation"]
    L --> H["Release and field feedback"]
    H --> R
```

Tests must not be removed or their expected results weakened just because a candidate fails. Changes to oracles and acceptance criteria require independent approval and traceable revisions.

## V-cycle and verification levels

```mermaid
flowchart LR
    P["Product needs"] --> S["System requirements"]
    S --> D["Discipline requirements and interfaces"]
    D --> U["Software and firmware design"]
    U --> I["Implementation"]
    I --> UT["Unit and component verification"]
    UT --> IT["Integration and target verification"]
    IT --> ST["System bench verification"]
    ST --> VT["Vehicle and intended-use validation"]
    U -.->|"Design obligations"| UT
    D -.->|"Interface and allocation obligations"| IT
    S -.->|"System acceptance criteria"| ST
    P -.->|"Intended use and cabin scenarios"| VT
```

This is a proposed lifecycle, not evidence that a particular process standard has been satisfied. Hardware, mechanical and electrical verification need discipline-specific methods beyond software execution.

## Derivation rules

| Source | Generate | Avoid |
| --- | --- | --- |
| Product/system requirements | Nominal scenarios, prohibited behavior, operating envelope, performance and variant obligations | Inventing numeric limits or deriving expected behavior from current code |
| Interfaces | Units, ranges, sequencing, timeouts, version compatibility and failure semantics | Testing only happy-path connectivity |
| Code | Branch boundaries, parser edge cases, error handling, resource lifecycle and concurrency scenarios | Automatically treating observed behavior as the approved oracle |
| Safety/security analysis | Fault detection, mitigation, independence and misuse cases determined by specialists | Automatically assigning ASILs or assuming ordinary unit tests prove safety |
| Field issues | Reproductions, regression scenarios and affected variants | Publishing private traces or treating a single reproduction as full coverage |

Use equivalence partitions, boundary values, state transitions, property-based tests and approved fuzzing where appropriate. Consider combinatorial selection for configuration coverage, but preserve mandatory safety and interface combinations. Mutation testing can assess oracle sensitivity under separate authorization; no such execution occurred here.

## Illustrative obligation inventory

These `ILL-TO-*` identifiers are guide examples, not approved product test-case IDs.

| Obligation | Origin and requirement relation | Proposed stimulus and oracle | Level / status |
| --- | --- | --- | --- |
| `ILL-TO-001` | `ILL-SW-001` attenuation policy | Apply/release an approved focus request during media; compare gain and timing with approved limits | Integration/target; BLOCKED: policy and limits TBD |
| `ILL-TO-002` | E1 local code behavior | Exercise duck levels below, inside and above the intended range; compare media versus non-media calculation with an independently approved contract | Unit; NOT RUN |
| `ILL-TO-003` | E2 format behavior | Apply nonzero setup then zero fields; check retained format only if protocol authority approves that oracle | Component; existing `lifecycle_and_format` fixture NOT RUN |
| `ILL-TO-004` | E2 parser boundary | Exercise empty, truncated, unknown-field and repeated START/STOP inputs; compare against approved malformed-input policy | Component/security; BLOCKED: policy reconciliation |
| `ILL-TO-005` | E3 visualization behavior | Inject known synthetic tones and rate changes; assert expected bands and stale-stream behavior | Unit; existing spectrum fixtures NOT RUN |
| `ILL-TO-006` | `ILL-SYS-001`, `ILL-AC-001` | Measure approved intelligibility metric across seat/noise configurations | Cabin; BLOCKED: method, limits and equipment |
| `ILL-TO-007` | `ILL-HW-001`, `ILL-EE-001` | Exercise approved supply/load/temperature profiles; measure output quality and electrical limits | Bench; BLOCKED: approved designs and profiles |
| `ILL-TO-008` | `ILL-ME-001` | Exercise approved vibration/tolerance scenarios; inspect sealing and measure rattle effects | Mechanical/acoustic lab; BLOCKED: fixtures and limits |
| `ILL-TO-009` | `ILL-FW-001` | Induce an authorized codec/amplifier command failure; check diagnostic and recovery contract | Target/HIL; BLOCKED: target contract and authorization |
| `ILL-TO-010` | Safety-analysis outcome | Verify approved warning-path fault response and any required independence | Safety verification; BLOCKED: qualified analysis |

The illustrative requirements are defined in [requirements allocation](requirements-allocation.md). E1–E3 refer to the [source baseline](livi-baseline.md). A local visualization test does not verify `ILL-SYS-001`.

## Proposed case and result records

A future test record should contain stable ID/revision, source requirement IDs/revisions, risk rationale, verification level, applicability, preconditions, controlled stimuli, explicit oracle, tolerances, cleanup, equipment, automation/manual method, and reviewer approval.

Each execution result is separate and immutable: run ID, test revision, requirement baseline, code/build digest, target hardware and firmware, configuration, environment/tool versions, calibrated equipment identity where needed, timestamps, actual outputs, evidence references, verdict and reviewer.

Use PASS, FAIL, BLOCKED, NOT RUN and justified NOT APPLICABLE. A skipped test is not PASS. A pass on one target does not transfer automatically to another. Retain timeout, crash, teardown and restoration evidence.

## Traceability and completeness

Maintain the chain:

**Product clause → system requirement → discipline requirement → design/interface → implementation → test obligation → executable/manual case → actual result → approval.**

Use bidirectional checks:

- Every approved requirement has all required verification obligations.
- Every test has a requirement or explicitly approved robustness rationale.
- Every applicable obligation has valid evidence for the selected candidate and variant.
- Unimplemented requirements remain visible even when no code-derived test exists.
- Unspecified code behavior is reviewed, not silently promoted into the baseline.

Report requirement-to-test mapping completeness separately from valid execution coverage. Report line/branch coverage separately from both. None proves semantic completeness or physical system correctness.

## Physical testing controls

Use approved bench or parked-vehicle conditions, safe sound levels, controlled power/fault equipment and consenting participants where calls are involved. Hardware stimulus must be independently observed; a tool command returning success is not proof of the intended physical condition. Record calibration, uncertainty and restoration.

The existing [Bluetooth hardware checklist](../../Specs/ArchitectureSpecs/bluetooth-hardware-acceptance.md) remains an unexecuted, separately restricted plan. This guide neither executes it nor authorizes tests against its protected surfaces.

## Proposed Kavia role

Kavia could suggest scenarios, trace links, fixtures, gaps and draft case descriptions. An independent engineer approves oracles; approved runners and lab personnel produce actual evidence. Requirements/CI/lab integrations and authoritative test storage require project-specific implementation.

Next: [fixed-baseline LLM iteration assurance](iteration-assurance.md).
