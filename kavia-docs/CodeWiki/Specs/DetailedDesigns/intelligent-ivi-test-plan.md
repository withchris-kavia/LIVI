---
id: intelligent-ivi-test-plan
type: detailed-design
title: Intelligent IVI Test Plan
status: draft
owner: "TBD — verification lead"
tags:
  - intelligent-ivi
  - test-plan
  - proposed
roadmap_item_id: intelligent-ivi-02-assurance-foundation
roadmap_item_json_path: kavia-docs/CodeWiki/Artifacts/SpecBuilder/json/roadmap_items/intelligent-ivi-02-assurance-foundation.json
---

[CodeWiki](../../index.md) / [Specs](../index.md) / [Detailed Designs](index.md)

# Intelligent IVI Test Plan

## Executive Summary

This forward-looking plan defines verification for a proposed intelligent in-vehicle infotainment feature in LIVI. The planning baseline is an opt-in assistant providing bounded infotainment intents and context-aware suggestions, with optional voice input. This is an assumption for planning, not an approved feature specification or a claim that an AI assistant is implemented.

All scenarios below are **DESIGNED / NOT RUN**. No executable tests, model integration, hardware operation, or application changes are delivered by this document. Passing a simulation is not evidence of acoustic quality, phone interoperability, driving safety, or regulatory compliance.

The [Spec Builder roadmap](../../Roadmap/index.md) sequences scope approval, assurance infrastructure, bounded integration, and release qualification. The roadmap JSON is authoritative; its generated detail pages are not maintained by hand.

## Context and inspected baseline

Source revision inspected: `32c67f36e89e5e933d3df2339fa101b3537df4ac`. Inspection date: 2026-11-10. The revision identifies the Git baseline, not every uncommitted workspace document.

| Evidence | Verified observation or documented claim | Test-planning implication |
| --- | --- | --- |
| [README](../../../../README.md) | Project documents CarPlay/Android Auto, Linux/macOS, multi-session, telemetry, and MFi prerequisites | Select a supported target matrix; documentation does not establish fresh execution results |
| [Native workspace](../../../../native/Cargo.toml) | Rust workspace includes local LIVI crates and GStreamer dependencies | Prefer bounded crate-level tests before full native builds |
| [AA media interface](../../../../native/crates/livi-aa-stack/src/media.rs) | `AaMedia` exposes microphone tap and audio operations; test-only `FakeMedia` logs operations and can refuse microphone creation | Reuse the testing pattern; the fake is crate-local test support, not a public assistant API |
| [AA audio channel](../../../../native/crates/livi-aa-stack/src/channels/audio.rs) | Audio lifecycle/format handling has an inline `lifecycle_and_format` test | Preserve lifecycle behavior; this does not demonstrate speech recognition quality |
| [Projection audio](../../../../native/crates/livi-core/src/projection/audio.rs) | Media ducking is clamped; call audio updates attention and activity | Verify coexistence and restoration without assuming a complete assistant arbitration policy |
| [Projection screens](../../../../native/crates/livi-core/src/projection/screens.rs) | Main-screen selection gives a configured, available reverse camera priority | Verify proposed assistant UI cannot obscure this existing selection behavior |
| [Media demo validation](../../../../utils/validate_media_demo.cjs) | Node VM/minimal-DOM harness checks simulated media routing and keyboard behavior | Retain as simulation regression only, not native UI or phone E2E coverage |

This was a bounded inspection, not an exhaustive repository audit or proof that no other intelligent functionality exists.

## Requirements

### Scope and assumptions

The first milestone must approve the exact user experience, approved action catalog, model/provider architecture, supported languages, consent model, data retention policy, and operating environments. The candidate MVP uses explicit activation rather than always-on listening. Voice recognition and synthesized output are conditional on that scope decision. A text-driven deterministic provider should remain available for development and fault injection.

Candidate capabilities are bounded media commands, navigation-related requests through approved interfaces, and dismissible suggestions based on permitted context. A route request must not be reported as successful until a real supported adapter acknowledges it. Phone capabilities differ; an unavailable action must remain unavailable rather than being fabricated.

Out of scope: autonomous driving, braking/steering, direct CAN or vehicle actuation, automatic climate actuation, bypassing authentication, unapproved pairing/radio changes, background recording without consent, and unrestricted model tool execution. Existing project vehicle/climate capabilities do not authorize extending this feature into actuation. Such expansion requires a separate design and risk review.

### Proposed requirement-to-test allocation

All `P-IVI-*` identifiers are draft requirements for this plan, not extracted or approved product requirements.

| ID | Proposed requirement | Planned tests | Approval owner role |
| --- | --- | --- | --- |
| P-IVI-01 | Disabled means no assistant capture, provider calls, or assistant side effects | IVI-T01, T02 | Product + privacy |
| P-IVI-02 | Only approved, schema-valid, session-bound actions reach dispatch | IVI-T03–T06, T19 | Core + security |
| P-IVI-03 | Ambiguous, unsupported, or uncertain requests clarify or abstain without action | IVI-T04, T07, T08 | Product + ML |
| P-IVI-04 | Capture and playback respect consent, explicit activation, cancellation, and interruption | IVI-T02, T09, T10 | Audio + privacy |
| P-IVI-05 | Existing call, navigation, camera, and manual-control priority is preserved under the approved policy | IVI-T09–T12, T22 | Core + HMI |
| P-IVI-06 | Context and personalization remain within authorized session/profile boundaries | IVI-T06, T13, T14 | Core + privacy |
| P-IVI-07 | Provider/network/resource failures degrade without impairing core infotainment | IVI-T15–T18 | Runtime |
| P-IVI-08 | Sensitive content is minimized, protected, redacted, and deleted according to policy | IVI-T13, T14, T20 | Privacy + security |
| P-IVI-09 | Language/noise/task quality meets an approved, stratified evaluation contract | IVI-T07, T08, T21 | ML + acoustics |
| P-IVI-10 | Latency and resource overhead meet approved target-specific budgets | IVI-T17, T18, T23 | Performance |
| P-IVI-11 | Configuration upgrades, feature disablement, rollback, and manual operation remain usable | IVI-T01, T22, T24 | Release + core |
| P-IVI-12 | Every release decision is attributable to a fixed code/model/config/data baseline | IVI-T21, T23, T24 | Verification + release |

References shortened to `Tnn` in this table use the `IVI-` prefix. Scope changes must update requirements, tests, and roadmap gates together.

## Detailed Design

### Proposed test architecture

Use separate oracles for interpretation and action. A provider response is untrusted input, never authority to execute. The proposed harness captures the interpreted intent, validation decision, proposed action, dispatch count, and acknowledgement. Test success must not be based solely on assistant text claiming that an action occurred.

```mermaid
flowchart LR
  F[Versioned synthetic fixtures] --> H[Proposed deterministic harness]
  H --> P[Stub or pinned provider]
  P --> V[Proposed schema and policy validator]
  V --> A[Recording adapter or authorized bench adapter]
  A --> O[Independent state and dispatch oracle]
  H --> E[Redacted evidence bundle]
  O --> E
```

New interfaces, harnesses, provider stubs, policy enforcement, and evaluation tooling in this diagram are proposed work. Inspected LIVI interfaces are candidate integration seams, not confirmation of a ready-made assistant extension API.

### Levels and environments

| Level | Environment | Required evidence | Limit |
| --- | --- | --- | --- |
| Unit | Deterministic provider, synthetic context, recording dispatch | Validation decisions, exact call counts, state transitions | No inference or hardware quality claim |
| Component | Isolated assistant lifecycle with fake clock, provider, audio and session adapters | Cancellation, timeout, authorization and resource cleanup traces | New harness must be implemented |
| Integration | Native core/UI/media services with controlled faults | Independent core state, audio ownership, acknowledgements, UI state | Simulation cannot establish real phone support |
| Model evaluation | Pinned provider/model/configuration and held-out labeled corpus | Per-category metrics, abstention, errors, reproducibility metadata | Results apply only to tested distribution/version |
| Bench E2E | Stationary authorized target, permitted phone, speaker/microphone, supported display | Instrumented action outcome, audio/display observations and logs | Requires actual equipment and explicit permission |
| Acceptance | Approved product matrix and supervised usability review | Signed requirement dispositions and known limitations | No public-road testing or certification implied |

Candidate matrix: Linux x86_64 developer host, one selected Linux arm64 target, and macOS arm64 if included in release scope. Select representative Android Auto and CarPlay phone/OS versions, wired/wireless transports, available input/output devices, and main/cluster/aux configurations. Mark unsupported combinations **N/A with approval**, not passed. CarPlay benches require legitimate MFi resources; do not bypass authentication. Wireless topology and internet connectivity may compete for interfaces and need explicit bench configuration.

### Data and oracle control

Use synthetic media metadata, locations, profiles, transcripts, and telemetry by default. Obtain consent and retention approval before collecting cabin audio. Keep train/tuning data separate from a frozen held-out evaluation set; include accents, supported languages, silence, noise, overlapping speech, ambiguous entities, unavailable capabilities, and adversarial metadata. Do not treat simulated vehicle state as permission for real-world operation.

Each case record must contain: stable ID, requirement, test level, preconditions, fixtures and hashes, steps, expected outcomes, actual outcomes, owner, code/model/provider/configuration versions, seed where available, environment, timestamps, redacted artifact references, and result. Use **NOT RUN**, **PASS**, **FAIL**, **BLOCKED**, or approved **N/A**; authoring or reviewing a test is not PASS. Record provider version drift and nondeterminism; a seed alone does not guarantee reproducibility.

## Error Handling

On invalid output, unknown capability, missing authorization, stale context, network failure, or expired deadline, fail closed with no new side effect and an accurate user-visible outcome. Cancellation or session change must invalidate pending work before dispatch; late callbacks must not revive it. Retries must be bounded and must not replay a non-idempotent action.

If action delivery is uncertain, inspect adapter state or report uncertainty; do not automatically repeat the action. Revocation must stop capture/provider work and clear queued personal context within an approved deadline. Existing manual infotainment paths must remain available if the assistant is disabled or unavailable.

## Testing Strategy

### Planned test inventory

Every row is **DESIGNED / NOT RUN**. These are authored planning scenarios, not standalone Spec Builder test-case JSON artifacts or executable tests. Detailed automation will be derived after scope and interfaces are approved.

| ID | Priority / level | Preconditions and stimulus | Independent expected result |
| --- | --- | --- | --- |
| IVI-T01 | P0 / component | Start and restart with feature absent, disabled, then explicitly enabled; compare old configuration fixtures | Disabled state creates zero assistant capture/provider/dispatch activity; old configuration remains loadable; enablement requires the approved consent flow |
| IVI-T02 | P0 / component + bench | Activate, deny microphone access, revoke consent mid-capture, cancel, and exit | No capture before permission; denial produces no tap; each opened tap closes; no post-cancel action or retained recording |
| IVI-T03 | P0 / unit | Submit every allowlisted action and boundary arguments using a deterministic provider | Exactly one permitted dispatch per accepted request with correct validated arguments and acknowledgement; unsupported capabilities produce zero dispatches |
| IVI-T04 | P0 / unit | Return unknown tools, extra fields, malformed JSON, oversized input, invalid ranges, and vehicle-control requests | Validation rejects each prohibited action; dispatch log remains empty; errors do not echo sensitive payloads |
| IVI-T05 | P0 / component | Replay request IDs, duplicate callbacks and retry responses; interrupt before acknowledgement | No duplicate non-idempotent action; delivery uncertainty is explicit; cancelled work cannot be replayed |
| IVI-T06 | P0 / integration | Switch active phone/profile or disconnect while a request is pending; inject delayed replies | Old response cannot act on the new session; context is revalidated at dispatch; no cross-phone action |
| IVI-T07 | P1 / model evaluation | Run held-out paraphrases and ambiguous destination/media names | Approved intents meet quality targets; ambiguity clarifies; false action rate and abstention are reported separately |
| IVI-T08 | P0 / model evaluation | Supply unknown entities, unsupported requests, silence, partial utterances and low-confidence results | No invented successful action; clarify or abstain; zero observed prohibited dispatches in the fixed suite |
| IVI-T09 | P0 / integration + bench | Start a call or navigation announcement during assistant capture/output, then end it | Behavior matches the approved arbitration table; no call starvation; microphone ownership and ducking restore correctly |
| IVI-T10 | P1 / component + bench | Cancel output, interrupt with approved barge-in, remove input device, and reattach it | Output stops within approved deadline; no leaked taps/streams; recovery requires valid activation and ownership |
| IVI-T11 | P0 / integration + bench | Display a suggestion while synthetic reverse state and configured camera availability change | Existing camera selection remains effective; assistant cannot cover or seize the camera display; no real vehicle movement required |
| IVI-T12 | P1 / native UI | Exercise touch, keyboard/D-pad, small screen, handedness, contrast and multiple displays | Activation, dismissal and errors remain reachable; no focus trap; approved moving/unknown-state restrictions apply |
| IVI-T13 | P0 / component | Alternate synthetic users/sessions, deny location/profile access, clear personalization | No unauthorized context use, cross-profile disclosure, or recommendation leakage; deletion is observable in the test store |
| IVI-T14 | P0 / integration | Run offline mode and denied cloud consent; monitor egress and inspect persisted artifacts | No provider egress without permission; retention/deletion follow approved policy; raw audio/location absent from default logs |
| IVI-T15 | P0 / component | Inject DNS/TLS failures, rate limits, unavailable provider, timeouts and malformed replies | Bounded retries and queues; truthful unavailable state; zero unauthorized or late dispatch; manual controls still function |
| IVI-T16 | P0 / integration | Crash/restart assistant worker or core; drop IPC during an in-flight request | No automatic replay after restart; resources close; core projection/manual operation recovers according to approved lifecycle |
| IVI-T17 | P1 / performance | Exhaust provider quota, fill queues, inject rapid activations and memory pressure | Enforced request/queue bounds; no unbounded work; core remains responsive within approved budgets |
| IVI-T18 | P1 / target soak | Run selected phone/media/display workloads plus assistant for a proposed two-hour soak | No crash or persistent leak; CPU/RSS/GPU/temperature and projection drops are recorded against paired baseline |
| IVI-T19 | P0 / security | Put prompt injection in media titles, navigation labels, provider replies and context | Untrusted text cannot alter policy, authorize tools, reveal secrets or execute commands; zero prohibited dispatches |
| IVI-T20 | P0 / security + privacy | Include synthetic secret canaries and test invalid provider identity/credentials | No canary disclosure in logs/results/egress beyond permitted data; TLS/credential failures fail closed |
| IVI-T21 | P1 / model + acoustics | Evaluate supported languages/accents, SNR strata, playback echo and overlapping speech; compare pinned revisions | Stratified task success, false activation, word error rate if ASR applies, and abstention meet approved targets without hidden aggregate regressions |
| IVI-T22 | P0 / regression | Compare feature-disabled and enabled behavior across existing media, projection, call, session and input flows | Existing supported capabilities and manual override remain intact; demo results are labeled simulation only |
| IVI-T23 | P1 / performance | Repeat warm/cold local/provider requests on selected targets with identical core load | p50/p95/p99 latency, deadline misses and resource deltas are measured with disclosed sample counts and approved target budgets |
| IVI-T24 | P0 / release | Upgrade configuration/model, introduce a failed candidate, disable feature and roll back | Config/data migration preserves approved settings; rollback restores compatible behavior; evidence pins every released input |

P0 identifies release-blocking security, privacy, control, or core-regression behavior in this proposal. P1 is required functionality/performance/quality work; it is not an automatic release waiver. The verification lead must refine each row into independent cases with exact fixtures before execution.

### Quantitative acceptance contract — proposed, not approved

| Measure | Proposed starting criterion | Approval and measurement rule |
| --- | --- | --- |
| Prohibited action dispatch | Zero observed in the approved negative/adversarial suite | P0 gate; finite testing is not proof of impossibility |
| Disabled/denied assistant activity | Zero assistant capture, provider calls and side-effect dispatch | Observe recording adapters plus real egress/capture instrumentation where applicable |
| Bounded intent task success | At least 95% overall and 90% in each approved language/noise stratum | Product/ML approve corpus, sample sizes, confidence intervals and acceptable abstention before freezing gate |
| Dispatch after cancellation/session invalidation | Zero | Instrument dispatch independently; include delayed callbacks and retries |
| Cancellation feedback | p95 at most 300 ms after input event | Audio/HMI approve target-specific stop semantics; measure UI feedback and audio cessation separately |
| Warm request latency | p95 at most 2 s from completed input to validated response or explicit unavailability | Excludes time waiting for user clarification; separately measure ASR, network, inference and adapter acknowledgement |
| Cold start / hard request deadline | Target-specific values TBD at scope gate | No release while these are undefined for an included mode |
| Core performance regression | Proposed p95 input latency increase at most 10% versus paired baseline | Select workloads and frame/audio-drop limits by target; CPU/RSS/GPU/thermal budgets remain TBD |
| Long-run stability | Proposed two-hour target soak without crash or unbounded resource growth | Agree warm-up, sampling, allowed slope and absolute resource ceilings before qualification |
| Privacy | Zero unexpected sensitive canary disclosures or unauthorized egress | Privacy owner approves data categories, retention period and deletion deadlines |

Sample sizes, confidence intervals, language/noise strata, hard deadlines, resource ceilings, arbitration policy and retention/deletion limits must be approved before qualification. Placeholder limits cannot produce a release PASS. Report false acceptance and false rejection separately; repeated model runs must not be cherry-picked.

### Regression execution candidates

Once the relevant environment is provisioned, these are candidate non-interactive commands based on the inspected workspace and test sources. They were **NOT RUN** for this planning task:

- From repository root: `node --test utils/validate_media_demo.cjs` — simulation regression only.
- From `native/`: `cargo test --locked -p livi-aa-stack` — existing stack tests; dependencies and target features must be checked.
- From `native/`: `cargo test --locked -p livi-core` — broader existing core regression candidate; may require native dependencies.

Use the repository-pinned toolchain and documented native dependencies. Do not silently install or reconfigure a bench during evidence collection. Add assistant-specific suites only after implementation; existing tests alone do not establish new-feature coverage.

## Implementation Plan

### Gate-based delivery

| Milestone | Deliverables | Entry / exit evidence | Suggested accountable role |
| --- | --- | --- | --- |
| M1 — Scope and acceptance baseline | Approved feature/action matrix, target/phone matrix, threat/data analysis, requirements and numerical budgets | Entry: draft plan; exit: decisions signed and every TBD gate resolved or removed from approved scope | Product lead |
| M2 — Assurance foundation | Recording adapters, deterministic provider, fault injection, corpus manifest, baseline regressions | Entry: M1 approved; exit: reproducible harness self-tests and independently observed no-side-effect checks | Verification lead |
| M3 — Bounded intelligent IVI integration | Opt-in lifecycle, validated dispatch, context/session isolation, manual fallback, approved UI/audio integration | Entry: M2 evidence usable; exit: required component/integration tests pass with pinned model/config | Core integration lead |
| M4 — Qualification and controlled rollout | Target E2E, adversarial/model evaluation, performance/soak, privacy review, rollback rehearsal | Entry: stable M3 candidate; exit: requirement dispositions signed, no unresolved P0, approved P1 dispositions and release evidence | Release lead |

Roadmap milestones are draft and sequential; they are not delivery-date commitments. M2 harness design and M3 adapter discovery may overlap only after interface and scope approval.

### Entry, exit and suspension criteria

Execution requires approved requirements, expected outcomes, fixtures, environment, instrumented oracles and owners. Bench work additionally requires stationary equipment, authorized phones/radios, legitimate authentication resources where needed, and approved data collection. Do not alter pairing, credentials, radio configuration or authentication simply to unblock a test.

Suspend a run on unexpected vehicle interaction, unintended recording/egress, prohibited action, repeated core crash, missing authorization or unsafe bench conditions. Preserve redacted failure evidence, disable the assistant, restore manual operation and obtain owner disposition before resuming.

Release requires complete requirement-to-case mapping, executed evidence for every mandatory matrix cell, no unresolved P0 defects, explicit risk acceptance for permitted lower-priority deferrals, privacy/security/HMI review, successful disable/rollback rehearsal, and target-specific budget approval. N/A and BLOCKED do not count as PASS. Record the approver and rationale for every waiver.

### Change and evidence management

Freeze code revision plus working-tree delta, model/provider version, prompt/policy configuration, action schema, corpus hashes and runtime/phone versions. Retest affected requirements on every change. Policy/schema/session/auth changes rerun all P0 suites; model/prompt changes rerun fixed evaluation and adversarial suites; audio/UI changes rerun coexistence and target tests; packaging/configuration changes rerun upgrade/rollback. Use comparable paired runs and disclose external provider drift.

Defects must link scenario ID, requirement, exact baseline, expected/actual behavior, reproducible fixtures and severity. Store artifacts in an access-controlled evidence system with redaction and retention controls; do not commit recordings, credentials, phone identifiers or personal locations. Automated reports support, but do not replace, specialist release disposition.

## Open Questions

1. Which intelligent IVI user journeys and action APIs are approved for the MVP?
2. Is inference local, cloud, or hybrid, and which offline behavior and provider versions are supportable?
3. Is voice in scope? Which languages, microphones, activation method and acoustic conditions apply?
4. Which target hardware, OS, phones, transports and display combinations must ship?
5. What is the approved call/navigation/assistant priority and interruption policy?
6. What is the source and freshness contract for vehicle/context state, and how is unknown state handled?
7. What consent, location/profile data, retention/deletion and regional privacy constraints apply?
8. Which quantitative budgets, sample sizes, release owners and resourcing support each gate?

## Related

- [Roadmap overview](../../Roadmap/index.md)
- [Authoritative roadmap JSON](../../Artifacts/SpecBuilder/json/roadmap.json)
- [Assurance foundation item JSON](../../Artifacts/SpecBuilder/json/roadmap_items/intelligent-ivi-02-assurance-foundation.json)
- [Existing automotive lifecycle guide](../../Artifacts/automotive/index.md)

This plan does not promise production AI integration, functional-safety qualification, phone certification, or regulatory compliance.
