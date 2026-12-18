[CodeWiki](../../index.md) / [Artifacts](../index.md) / [Automotive lifecycle](index.md)

# Product specification to discipline-owned requirements

## Objective and input boundary

Product definition establishes the intended behavior and operating envelope of a cockpit assembly. Requirements allocation translates that intent into precise system obligations, discipline work packages, and jointly owned interfaces for hardware, firmware, embedded application, mechanical, electrical, acoustics, and safety teams.

**Proposed workflow; no controlled product specification is included in the evidence set.** The identifiers and statements on this page are illustrative, not extracted product requirements or approved safety allocations.

## Full decomposition and approval cycle

```mermaid
flowchart TD
    S["Product specification revision and attachments"] --> I["Register source sections, diagrams, tables and units"]
    I --> E["Extract candidate shall statements and operating scenarios"]
    E --> Q["Find ambiguity, conflict, missing limits and unverifiable wording"]
    Q --> R{"Systems lead and product authority resolve"}
    R -->|Needs source clarification| S
    R -->|Resolved| B["Approve system requirement baseline"]
    B --> A["Allocate primary owner and supporting disciplines"]
    A --> H["HW work package"]
    A --> F["FW work package"]
    A --> W["Embedded SW work package"]
    A --> M["Mechanical work package"]
    A --> L["Electrical work package"]
    A --> C["Acoustics work package"]
    B --> Y["Qualified safety analysis and derived obligations"]
    Y --> A
    H --> X["Joint interface and budget review"]
    F --> X
    W --> X
    M --> X
    L --> X
    C --> X
    X --> V{"Complete, consistent and verifiable?"}
    V -->|No| Q
    V -->|Yes| D["Approved discipline delivery with receipt and revision"]
    D --> T["Design, implementation and verification evidence"]
    T --> G["System validation and release review"]
    G --> N["Change request or field feedback"]
    N --> P["Impact analysis across parents, children, interfaces and tests"]
    P --> R
```

Distribution is not completion: each receiving team acknowledges ownership, revision, feasibility, dependencies and verification responsibility. Unowned or disputed allocations stay open.

## Proposed requirement record

| Field | Required purpose |
| --- | --- |
| Stable ID and revision | Preserve identity across rewrites and implementations |
| Source document revision and section/table/figure | Reproduce provenance; record extraction confidence and human confirmation |
| Parent IDs and rationale | Distinguish direct extraction from derived engineering obligations |
| Normative statement | One observable obligation with operating conditions and limits |
| Discipline and accountable owner | Separate primary ownership from supporting teams |
| Interfaces and dependencies | Identify interacting requirements and agreed boundaries |
| Variant applicability | Identify hardware, firmware, software and market configurations |
| Safety/security classification reference | Link qualified analysis; do not infer classification from keywords |
| Verification method and level | Inspection, analysis, simulation, software test, bench test or vehicle validation |
| Acceptance limits and tolerances | Include units, timing reference points and measurement method |
| Lifecycle status and approvals | Candidate, clarified, approved, changed or retired |
| Trace links and evidence status | Design/code/test/result relationships, including blocked or suspect links |

An extraction confidence score is triage information, not approval. Preserve source snapshots and any intentional deviations. Unsupported document content or illegible diagrams require manual review.

## Illustrative cockpit decomposition

Assume an illustrative product intent `ILL-PRD-001`: “Maintain intelligible navigation speech during media playback.” This statement is too vague to approve unchanged. It lacks noise conditions, occupied seats, signal levels, language/content, timing, metric and limits.

The following **candidate allocations** demonstrate the process, not LIVI guarantees.

| Candidate ID | Parent | Discipline / owner | Candidate obligation and unresolved parameters | Proposed verification |
| --- | --- | --- | --- | --- |
| `ILL-SYS-001` | `ILL-PRD-001` | Systems + acoustics | Meet an approved speech-intelligibility metric at specified seats, noise and playback conditions; metric and limits TBD | Vehicle/cabin validation |
| `ILL-SW-001` | `ILL-SYS-001` | Embedded application | Apply the approved media attenuation policy on a valid speech-focus request and restore it on release; levels, priorities and timing TBD | Unit, integration and measured end-to-end test |
| `ILL-FW-001` | `ILL-SYS-001` | Firmware | Acknowledge codec/amplifier gain commands and report failure according to an approved control contract; deadlines and responses TBD | Target test and controlled fault injection |
| `ILL-HW-001` | `ILL-SYS-001` | Hardware | Provide approved output headroom and input/output characteristics across the allocated operating envelope; limits TBD | Bench analysis and calibrated measurement |
| `ILL-EE-001` | `ILL-SYS-001` | Electrical | Maintain audio supply and grounding performance within allocated ripple/transient limits; limits and test profiles TBD | Electrical bench and EMC verification |
| `ILL-ME-001` | `ILL-SYS-001` | Mechanical | Meet approved speaker mounting, sealing and rattle constraints across tolerance and temperature variants; limits TBD | Inspection, vibration and acoustic measurement |
| `ILL-AC-001` | `ILL-SYS-001` | Acoustics | Define cabin test method, noise scenes, seat grid and intelligibility acceptance criterion | Method review and repeated calibrated measurements |

These branches jointly contribute to system performance. Passing the software branch alone cannot satisfy `ILL-SYS-001`.

A separate **safety-analysis question**, `ILL-SAF-Q001`, asks whether attenuation or loss of an acoustic indication creates a hazardous event. It is not an ASIL assignment or an approved safety requirement. Qualified personnel must determine item definition, hazards, operational situations, risk classification, safety goals and derived obligations. Comfort speech and safety-related warning paths must not be conflated.

## Interface ownership

| Interface | Contract content to approve | Joint owners |
| --- | --- | --- |
| App to firmware | Command meaning, units, sequencing, acknowledgement, timeout and failure behavior | SW + FW |
| Firmware to audio hardware | Gain range, reset behavior, mute/pop behavior, diagnostics and timing | FW + HW |
| Electrical to audio assembly | Supply envelope, ground references, connector pinout and protection | EE + HW |
| Mechanical to transducers | Mounts, cavity, sealing, tolerances, vibration and thermal limits | ME + HW + acoustics |
| System to safety mechanism | Fault detection, independence, mitigation and evidence needs | Systems + safety + affected disciplines |

Use versioned interface records and jointly approved budgets. Do not divide a system latency or noise budget arbitrarily among teams; derive allocations with margin and evidence, then validate the integrated result.

## LIVI anchor and counterexample

[LIVI evidence E1](livi-baseline.md#e1--local-media-ducking-calculation) provides a local review location for attenuation arithmetic. It does not establish a system-level focus policy, gain ramp, speaker behavior or cabin intelligibility.

Conversely, an existing implementation behavior must not automatically become a requirement. E2's zero-valued setup fields preserving prior values may be intended protocol behavior, or may need reconciliation with an approved system contract. The source behavior and the approved requirement remain distinct records.

## Change control and completion gate

A changed product clause triggers impact analysis through child requirements, interfaces, designs, code, tests, supplier work packages and prior evidence. Flag affected links as suspect until re-reviewed. Preserve obsolete revisions and supersession relationships rather than reusing IDs for unrelated obligations.

The requirements package is ready for downstream work only when every approved requirement has provenance, an accountable owner, applicability, a feasible verification method, approved acceptance criteria, and reviewed parent/interface links. TBDs, unresolved safety questions and disagreements remain explicit gates, not inferred passes.

## Proposed Kavia role

Kavia could assist with source-aware extraction, duplicate/conflict detection, draft allocation, trace-link suggestions and impact summaries. Project-specific import/export, requirements-system connectors, approvals and access policies require validated implementation. Human systems and discipline leads retain approval authority.

Next: [SME-assisted review](code-review.md), [test generation](test-generation.md), and [iteration assurance](iteration-assurance.md).
