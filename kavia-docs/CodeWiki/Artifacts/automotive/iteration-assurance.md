[CodeWiki](../../index.md) / [Artifacts](../index.md) / [Automotive lifecycle](index.md)

# Configuration-controlled assurance across implementation revisions

## Objective

Implementation evolves through development, review, refactoring, and generated contributions. Configuration-controlled assurance evaluates each candidate against approved obligations while preserving the identity of requirements, interfaces, oracles, and evidence. Acceptance depends on demonstrated behavior within a stated scope, not on textual similarity between revisions.

**Proposed assurance design, not an implemented service.** Text similarity, a requirement ID in a comment, or an LLM's self-assessment cannot establish compliance. Different implementations can be valid; similar implementations can share the same defect.

## Stable contract and variable candidates

Freeze a versioned requirement baseline containing approved statements, applicability, interfaces, constraints, acceptance criteria and required evidence. Also control test/oracle revisions and target configurations. Model, prompt and generation settings should be recorded for provenance, but they are not the correctness oracle.

A candidate is identified by immutable source revision and build digest, not “latest.” Candidate A, B and C may have different structures; each receives a fresh, separately attributable assessment.

## Full generation, assessment and release cycle

```mermaid
flowchart TD
    B["Approved requirement baseline R1 and controlled oracle versions"] --> G["Generation job with scoped context and constraints"]
    G --> C["Immutable candidate source revision and generation provenance"]
    C --> M["Map requirements to implementation evidence"]
    B --> V["Evaluate all applicable obligations"]
    M --> V
    V --> S["Independent review, static checks and approved test runs"]
    S --> E["Per-requirement evidence matrix for this candidate"]
    E --> D{"All mandatory gates satisfied?"}
    D -->|Implementation gap| F["Regenerate or patch without editing R1"]
    F --> G
    D -->|Missing or stale evidence| T["Obtain approved evidence; remain blocked"]
    T --> S
    D -->|Requirement change requested| Q["Human impact review and approved R2"]
    Q --> B
    D -->|Yes| A["Human release decision and signed or access-controlled evidence bundle"]
    A --> P["Deployment monitoring and field feedback"]
    P --> Q
```

A request to regenerate code does not authorize changing requirements, safety controls, test expectations, or production gates.

## Proposed evidence relationships

```mermaid
flowchart LR
    P["Product clause revision"] --> R["Stable requirement ID and revision"]
    R --> I["Design and interface revision"]
    I --> C["Candidate source revision and symbols"]
    R --> O["Approved test obligations and oracle revisions"]
    O --> T["Test cases and execution environment"]
    C --> X["Candidate build digest"]
    X --> Z["Actual run results"]
    T --> Z
    Z --> H["Requirement assessment and reviewer decision"]
    R --> H
```

Implementation mappings may change between iterations. Requirement identity and approved semantics do not change without a controlled baseline update. Evidence links are suggestions until validated.

## Per-requirement states

| State | Meaning | Release implication |
| --- | --- | --- |
| Unmapped | No implementation evidence identified | Gap, not a pass |
| Mapped / unverified | Plausible source locations exist without sufficient verification | Still open |
| Verified for stated scope | All required evidence is valid for this candidate and applicability | Eligible for approval, not automatic release |
| Failed | At least one applicable mandatory obligation fails | Block candidate unless policy explicitly permits documented exception |
| Blocked | Required environment, input, approval or measurement is unavailable | Cannot claim satisfaction |
| Suspect / stale | Relevant code, requirement, interface, test or environment changed | Reassessment required |
| Not applicable | Reviewed exclusion with rationale and approving owner | Exclude only from the justified variant scope |

Absence of a failure is not equivalent to verification. A code review may support a requirement but cannot replace a mandated physical measurement.

## Illustrative comparison against one baseline

The following table is a **hypothetical example only**. A and B are not builds created or tested in this task.

| Requirement | Candidate A, baseline R1 | Candidate B, baseline R1 | Correct interpretation |
| --- | --- | --- | --- |
| `ILL-SW-001` media attenuation | Mapped / unverified | Failed in hypothetical timing run | B cannot inherit A's mapping or claim improvement from different code |
| `ILL-FW-001` control failure reporting | Unmapped | Mapped / unverified | Mapping improves visibility, not proof |
| `ILL-SYS-001` cabin intelligibility | Blocked: no cabin evidence | Blocked: no cabin evidence | Software-only checks cannot close the system requirement |
| `ILL-ME-001` mechanical constraints | Blocked: no assembly evidence | Blocked: no assembly evidence | LLM software generation does not satisfy mechanical verification |

In a real matrix, every row must include the exact requirement revision, candidate digest, applicability, evidence references, actual verdict and approving reviewer. Never aggregate incompatible candidate or variant evidence into an apparent complete product.

## Assessment algorithm and gates

For each selected candidate:

1. Resolve the approved baseline, applicable variants and mandatory obligations without dropping unmet requirements.
2. Validate source/build identity and record model/prompt/tool/context provenance with appropriate IP controls.
3. Identify candidate code and interface mappings, including missing and extra behavior.
4. Run authorized deterministic checks and independently reviewed tests; obtain required physical evidence separately.
5. Bind every result to candidate, requirement, case, tool/environment and target revisions.
6. Mark changed dependencies and unsupported reused evidence suspect.
7. Review unresolved failures, assumptions, exclusions and risk dispositions.
8. Permit a release decision only under the approved release-gate policy.

Do not allow the generator to approve its own requirement interpretation, edit its own oracle, or waive failing tests. Separate permissions and independent review are stronger safeguards than asking the same model to “double-check.”

## Evidence reuse and invalidation

Code changes can invalidate unit, integration and system evidence; interface, compiler, dependency, target, calibration or requirement changes can also invalidate it. Perform dependency-aware impact analysis and run a conservative regression set where dependencies are uncertain.

Reuse evidence only with a recorded justification that its assumptions still hold for the new candidate and configuration. A relinked report is not a new run. Cross-candidate comparison is useful for finding regressions but is not behavioral equivalence proof. Formal equivalence methods, where feasible and separately validated, supplement rather than replace system obligations.

## Metrics with explicit denominators

For a chosen baseline, candidate and variant:

- **Mapping completeness** = applicable requirements with reviewed implementation mappings / applicable approved requirements.
- **Verification completeness** = applicable requirements with every mandatory obligation backed by valid accepted evidence / applicable approved requirements.
- **Obligation execution status** = counts of PASS, FAIL, BLOCKED and NOT RUN across applicable mandatory obligations.
- **Change impact** = counts of newly unmapped, failed or suspect requirements since the prior assessed candidate.

Report safety-critical open items individually, not hidden in a weighted average. A high aggregate score cannot override one mandatory failing gate. If the denominator is zero, report NOT APPLICABLE or undefined with rationale, not 100%.

## LIVI example and limits

[E1–E3](livi-baseline.md) offer stable behavior-oriented review anchors even if symbols move in a generated candidate. Their presence alone cannot establish `ILL-SW-001`, and none establishes cabin, electrical, mechanical or safety compliance.

For LIVI, a future pilot could compare media attenuation behavior and AA format/lifecycle behavior under a fixed approved contract. No candidate generation, production gate changes, runtime execution or physical validation is performed here.

## Proposed implementation responsibilities

A deployed solution would need controlled requirements storage, repository/build identities, validated analysis tools, approved test runners, protected result storage, dependency-aware traceability, access separation, human approvals and audited integration with engineering systems.

Kavia could assist in assembling mappings, candidate comparisons and evidence-gap reports. Actual capability and correctness must be demonstrated in an approved pilot; this guide makes no claim that those integrations are already available.
