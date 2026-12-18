[CodeWiki](../../index.md) / [Artifacts](../index.md) / [Automotive lifecycle](index.md)

# Evidence-led implementation review

## Objective

Implementation review connects source changes to approved requirements, interface contracts, and verification obligations. Review preparation combines deterministic checks, focused source tracing, and concise evidence packs so that specialists can assess behavior and record accountable decisions. The process applies to developer-written code as well as generated contributions.

**Proposed review process.** No new code findings have been validated through execution, and no review automation or project CI integration is implemented by this guide.

## Full review and remediation cycle

```mermaid
flowchart TD
    C["Developer commit and immutable base revision"] --> X["Gather diff, requirements, interfaces and applicable variants"]
    X --> S["Deterministic checks and focused source tracing"]
    S --> K["Kavia-assisted candidate findings and evidence pack"]
    K --> T["Deduplicate, prioritize and assess confidence"]
    T --> R["SME reviews behavior, rationale and evidence"]
    R --> D{"Disposition"}
    D -->|Confirmed defect| F["Developer correction and regression test"]
    D -->|Requirement conflict| Q["Systems clarification and controlled change"]
    D -->|False positive| N["Record reason and bounded suppression"]
    D -->|Missing evidence| B["Blocked pending trace or approved measurement"]
    F --> S
    Q --> X
    B --> X
    N --> G["Independent approval and merge gate"]
    R -->|No unresolved blocking findings| G
    G --> P["Post-merge monitoring and sampled review audit"]
    P --> U["Improve review rules using adjudicated outcomes"]
    U --> K
```

All proposed execution is subject to project permissions and a controlled environment. The diagram is not authorization to run tests, devices, sockets, or production fault injection.

## Review preparation pack

For every change, assemble the base and candidate revisions, changed symbols, approved requirements, interface versions, affected callers/callees, configuration variants, existing tests, and relevant historical defects. Record how far source tracing actually reached.

An automated reviewer should answer bounded questions, cite evidence, and abstain when required context is unavailable. Do not infer a function's behavior from its name or a requirement's satisfaction from a matching identifier.

## Review lenses

| Lens | Questions for the reviewer | Acoustics examples |
| --- | --- | --- |
| Requirement and interface correctness | Does the implementation meet the normative contract in every applicable mode? | Media attenuation versus speech, call and alert priority |
| State and concurrency | Are ownership, ordering, cancellation and stale work handled? | Source switching, setup/start/stop and teardown |
| Numeric and timing behavior | Are units, limits, precision and time references correct? | Linear gain versus dB, clipping, ramp and buffer budgets |
| Robustness and security | Are inputs bounded and errors safely handled? | Malformed frames, unavailable device, hostile phone data |
| Resource behavior | Can memory, queues, handles or CPU load become unbounded? | Long-running streams and target-dependent DSP/FFT load |
| Diagnostics and recovery | Can failures be observed and recovery verified? | Missing output, interrupted uplink and restart behavior |
| Test adequacy | Are independent oracles, fault cases and variant evidence present? | Mute restoration, sample-rate changes and physical-route confirmation |
| Product constraints | Are licensing, deployment and supplier obligations respected? | Review LIVI's documented GPL terms before distribution planning |

Language checks, compiler warnings and static analysis are complementary to contextual review. A clean tool report is not proof of requirement completeness or safety.

## Proposed finding record

| Field | Required content |
| --- | --- |
| Finding ID | Stable identity through remediation |
| Scope | Base/candidate revisions, file, symbol and applicable variant |
| Requirement/interface | Exact ID and revision, or explicit absence |
| Observation | Minimal relevant source excerpt and reproducible condition |
| Consequence | Expected versus observed behavior; distinguish hypothesis from reproduction |
| Severity and confidence | Separate impact from evidence strength; safety classification requires qualified review |
| Recommendation | Specific correction or focused investigation, not speculative broad refactoring |
| Verification | Regression obligation and required execution environment |
| Human disposition | Confirmed, rejected with rationale, duplicate, deferred risk or blocked |
| Closure evidence | Fix revision, actual results and reviewer acceptance |

Suppressions need scope, owner, rationale and expiry/revalidation conditions. Do not silently remove unresolved findings from later runs.

## LIVI worked review questions, not defect declarations

### Media attenuation arithmetic

[E1](livi-baseline.md#e1--local-media-ducking-calculation) shows a media-only multiplier and clamping. A useful review pack would ask:

- Does the approved focus policy intend attenuation only for media?
- Are gain units and priority interactions agreed across app, firmware and hardware?
- Where is the requested ramp applied, and is physical timing measured?
- What happens for non-finite inputs, concurrent requests and source handover?

These are proposed investigation questions. Only the local arithmetic was inspected; downstream output handling was not traced. There is no basis here to declare a gain-ramp defect or a compliant warning path.

### Setup and START behavior

[E2](livi-baseline.md#e2--local-android-auto-audio-lifecycle) shows zero-value format preservation and a START event even when a session update is unavailable. The parser fixture also accepts a lone session tag as zero.

A review should compare this behavior with the approved protocol contract, trace caller validation and investigate malformed/truncated payloads under approved conditions. The existing fixture demonstrates intended local behavior, not its security correctness. Do not change production validation merely to match an unapproved requirement interpretation.

### Spectrum diagnostics

[E3](livi-baseline.md#e3--spectrum-visualization-and-existing-fixtures) uses pump-count expiry. A reviewer should prevent documentation or tests from treating that constant as a wall-clock deadline. The visualization must not be presented as a calibrated cabin acoustic instrument.

## Review organization and feedback

Group evidence by affected subsystem and requirement, with deterministic results separated from interpretive findings. Provide precise excerpts plus surrounding call-chain context, identify decisions requiring specialist judgment, and avoid automatic blocking solely on an LLM confidence score.

Evaluate usefulness with human-adjudicated samples: confirmed findings, false positives, duplicate rate, preparation time, SME time, and sampled missed defects. Include a representative human-only comparison. Any time savings must be measured rather than promised.

## Merge and release boundary

A proposed merge gate requires a fixed review scope, required human approvals, resolved blocking findings, regression evidence and explicit risk acceptance where permitted. A release gate additionally requires system and physical evidence; merge approval cannot substitute for cabin-level or safety validation.

Next: [spec-and-code test generation](test-generation.md).
