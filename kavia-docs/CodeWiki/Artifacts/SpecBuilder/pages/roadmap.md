---
id: "spec_builder.spec_builder.roadmap.LIVI Intelligent IVI Roadmap"
type: "spec_builder.roadmap"
title: "LIVI Intelligent IVI Roadmap"
source_json: "Artifacts/SpecBuilder/json/roadmap.json"
generated: true
---


# LIVI Intelligent IVI Roadmap

Planning baseline: bounded media/navigation intents and context-aware suggestions with optional explicit-activation voice input. Scope, provider architecture, supported targets, languages, consent, budgets, and release ownership require approval. All work is proposed; no new feature implementation or execution evidence is claimed.

<meta name="sb-artifact-type" content="spec_builder.roadmap">
<meta name="sb-artifact-id" content="LIVI Intelligent IVI Roadmap">

<div id="sb-page-root" class="sb-page sb-page-spec-builder-roadmap" data-loading="true"></div>

<script type="application/json" id="sb-page-data">
{
  "id": "roadmap",
  "type": "spec_builder.roadmap",
  "title": "LIVI Intelligent IVI Roadmap",
  "summary": "Draft, evidence-gated delivery of opt-in intelligent infotainment capabilities while preserving LIVI projection, audio, manual controls, privacy, and session isolation.",
  "description": "Planning baseline: bounded media/navigation intents and context-aware suggestions with optional explicit-activation voice input. Scope, provider architecture, supported targets, languages, consent, budgets, and release ownership require approval. All work is proposed; no new feature implementation or execution evidence is claimed.",
  "status": "draft",
  "owner": "TBD — product and engineering leads",
  "horizon": "Gate-based; dates and effort to be estimated after scope approval",
  "grouping": {
    "mode": "milestone",
    "past_statuses": [
      "done",
      "completed",
      "shipped",
      "cancelled"
    ],
    "current_statuses": [
      "in_progress",
      "blocked",
      "in_review",
      "active"
    ],
    "upcoming_statuses": [
      "draft",
      "approved",
      "planned",
      "todo"
    ]
  },
  "presentation": {
    "show_kpis": true,
    "show_timeline": false,
    "show_current_focus": false,
    "show_past_work": false,
    "default_grouping": "milestone",
    "past_section_title": "Completed Evidence Gates",
    "upcoming_section_title": "Proposed Delivery Gates"
  },
  "items": [
    "intelligent-ivi-01-scope-baseline",
    "intelligent-ivi-02-assurance-foundation",
    "intelligent-ivi-03-bounded-integration",
    "intelligent-ivi-04-release-qualification"
  ],
  "milestones": [
    {
      "id": "intelligent-ivi-m1",
      "title": "Scope and acceptance baseline",
      "description": "Approve the MVP action catalog, target matrix, data boundaries, arbitration policy, test oracles and numerical acceptance budgets before implementation commitments.",
      "status": "draft",
      "confidence": "low",
      "theme": "Agreed scope and measurable requirements",
      "item_ids": [
        "intelligent-ivi-01-scope-baseline"
      ],
      "sprint_ids": []
    },
    {
      "id": "intelligent-ivi-m2",
      "title": "Assurance foundation",
      "description": "After M1 approval, build deterministic test seams, fault injection, held-out evaluation data and baseline regression evidence.",
      "status": "draft",
      "confidence": "low",
      "theme": "Independent and reproducible verification",
      "item_ids": [
        "intelligent-ivi-02-assurance-foundation"
      ],
      "sprint_ids": []
    },
    {
      "id": "intelligent-ivi-m3",
      "title": "Bounded intelligent IVI integration",
      "description": "After the M2 harness is usable, implement the approved opt-in assistant and policy-validated session-bound adapters while preserving core infotainment.",
      "status": "draft",
      "confidence": "low",
      "theme": "Controlled capability integration",
      "item_ids": [
        "intelligent-ivi-03-bounded-integration"
      ],
      "sprint_ids": []
    },
    {
      "id": "intelligent-ivi-m4",
      "title": "Qualification and controlled rollout",
      "description": "Qualify a pinned M3 candidate on approved targets, complete specialist dispositions and rehearse disablement and rollback before rollout.",
      "status": "draft",
      "confidence": "low",
      "theme": "Attributable release evidence",
      "item_ids": [
        "intelligent-ivi-04-release-qualification"
      ],
      "sprint_ids": []
    }
  ],
  "sprints": [],
  "releases": [],
  "risks": [
    {
      "title": "Feature scope and performance budgets are unapproved",
      "description": "M1 must resolve open requirements, target limits and staffing; milestone order is not a schedule commitment.",
      "status": "open",
      "owner": "TBD — product lead"
    },
    {
      "title": "Untrusted model output and context",
      "description": "Enforce schema, allowlist, authorization and freshness outside the model; evaluate injection, ambiguity, duplicate delivery and cross-session actions.",
      "status": "open",
      "owner": "TBD — security and core leads"
    },
    {
      "title": "Audio/display contention and constrained target resources",
      "description": "Measure call/navigation/camera coexistence and target-specific latency, memory, thermal and projection regression before qualification.",
      "status": "open",
      "owner": "TBD — audio, HMI and performance leads"
    },
    {
      "title": "Privacy and provider drift",
      "description": "Approve consent, data minimization, retention and egress; pin available versions and disclose nondeterministic or unversioned provider changes.",
      "status": "open",
      "owner": "TBD — privacy and ML leads"
    }
  ],
  "dependencies": [
    {
      "title": "M1 precedes M2",
      "description": "intelligent-ivi-02-assurance-foundation requires approved requirements and evaluation criteria from intelligent-ivi-01-scope-baseline.",
      "status": "unmet",
      "owner": "TBD — verification lead"
    },
    {
      "title": "M2 precedes M3 acceptance",
      "description": "intelligent-ivi-03-bounded-integration requires independent test seams and baseline evidence from intelligent-ivi-02-assurance-foundation.",
      "status": "unmet",
      "owner": "TBD — core integration lead"
    },
    {
      "title": "M3 precedes M4",
      "description": "intelligent-ivi-04-release-qualification requires a stable pinned candidate from intelligent-ivi-03-bounded-integration.",
      "status": "unmet",
      "owner": "TBD — release lead"
    },
    {
      "title": "Authorized qualification environment",
      "description": "Approved stationary targets, phones, microphone/speakers, network topology, legitimate MFi resources for CarPlay and explicit hardware permission must exist before applicable bench tests.",
      "status": "unconfirmed",
      "owner": "TBD — bench owner"
    }
  ],
  "assumptions": [
    "The MVP is opt-in infotainment assistance; voice is optional pending scope approval.",
    "No autonomous driving, vehicle actuation, authentication bypass, unapproved radio/pairing changes or unrestricted model tool execution is in scope.",
    "Dates, named owners, effort, provider architecture, supported languages and targets are not yet committed.",
    "The authored test plan is a detailed-design artifact, not proof of implemented automation or passed tests."
  ],
  "notes": "Primary test plan: kavia-docs/CodeWiki/Specs/DetailedDesigns/intelligent-ivi-test-plan.md. Every roadmap item links it through links.detailed_designs. No epics, stories or standalone test-case artifacts are created in this planning pass. Test inventory state is DESIGNED / NOT RUN. Generated Spec Builder pages must be produced from JSON by the platform pipeline, not hand-authored.",
  "provenance": {
    "created_at": "2026-11-10T13:55:50Z",
    "updated_at": "2026-11-10T13:55:50Z",
    "source": "spec_builder"
  }
}
</script>
