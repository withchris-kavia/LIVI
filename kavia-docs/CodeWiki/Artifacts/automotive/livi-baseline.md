[CodeWiki](../../index.md) / [Artifacts](../index.md) / [Automotive lifecycle](index.md)

# LIVI acoustics baseline and evidence boundaries

## Scope

This page records static inspection of selected local audio behavior, manifests, and embedded build configuration. It is not a complete architecture extraction or an end-to-end phone-to-speaker trace. Product code, tests and hardware were not executed.

Paths below link to the inspected sources. Symbols and excerpts are the evidence anchors; source revisions must be recorded before using them as controlled assurance evidence.

## Repository structure observed

| Evidence | Observation | What it does not establish |
| --- | --- | --- |
| [Workspace manifest](../../../../native/Cargo.toml), workspace declarations | Rust workspace members are `crates/*` and `xtask`; local dependencies include audio, protocol, runtime, Wi-Fi and media crates | Runtime deployment topology or target qualification |
| [Core manifest](../../../../native/crates/livi-core/Cargo.toml), dependencies | Core declares dependencies on the AA stack, CarPlay, media, DAB, Wi-Fi and host protocol crates | Every dependency is active in every configuration |
| [GStreamer host manifest](../../../../native/crates/livi-gst-host/Cargo.toml), binary and dependencies | Host binary declares audio/video, host protocol and FFT dependencies | Measured audio latency or in-vehicle performance |
| [Audio library root](../../../../native/crates/livi-audio/src/lib.rs), module declarations | Exposes `player`, `stream` and `uplink` modules | Their complete runtime behavior, not traced here |
| [Board configuration](../../../../scripts/livi-link/arm/imx6ul/board.sh), `RADIO`, `BUNDLE_IMAGES` | Selects radio build variants and kernel/rootfs bundle image variables | Successful firmware build, flashed hardware or cockpit electrical design |
| [README](../../../../README.md) | Project describes a CarPlay/Android Auto head unit and platform/media support | Independently reproduced interoperability or certified safety behavior |

Representative structural evidence:

```toml
members = ["crates/*", "xtask"]
```

```rust
pub mod player;
pub mod stream;
pub mod uplink;
```

```sh
BUNDLE_IMAGES=("2:$KERNEL_IMG" "3:$ROOTFS_IMG")
```

Only the board file's declarations were inspected; its sourced helpers and build chain were not traced.

## E1 — Local media ducking calculation

Source: [projection/audio.rs](../../../../native/crates/livi-core/src/projection/audio.rs), `Projection::level` and `Projection::duck`.

```rust
let duck = if kind == AudioKind::Media {
    self.duck_level
} else {
    1.0
};
self.levels.get(kind) * duck
```

```rust
self.duck_level = level.clamp(0.0, 1.0);
self.duck_ramp_ms = ramp_ms;
self.push_level(AudioKind::Media, ramp_ms);
```

**Verified locally:** the calculation applies the duck multiplier to `Media`, not to other kinds; `duck` clamps its stored multiplier and requests a media-level update.

**Boundary:** downstream dispatch, gain application, ramp timing, simultaneous source arbitration, device routing, and acoustic output were not traced or measured. This excerpt cannot prove warning audibility, a maximum sound pressure level, or actual fade duration.

**Lifecycle relevance:** controlled media attenuation has a plausible code-review anchor here. Requirement acceptance still needs an approved contract and end-to-end evidence.

## E2 — Local Android Auto audio lifecycle

Source: [channels/audio.rs](../../../../native/crates/livi-aa-stack/src/channels/audio.rs), `AudioChannel::new`, `handle_setup_request`, `handle_message`, and `tests::lifecycle_and_format`.

```rust
sample_rate: 48000,
channel_count: 2,
```

```rust
if sample_rate != 0 {
    self.sample_rate = sample_rate;
}
if channel_count != 0 {
    self.channel_count = channel_count;
}
```

```rust
if let Some(start) = decode_start(payload) {
    self.session = start.session_id;
}
```

**Verified locally:** setup preserves the stored rate/count when zero is supplied; START emits a Start event and updates the stored session only if decoding yields a value; STOP emits Stop; unhandled messages return `None`. An existing fixture asserts these behaviors, including an empty START retaining the prior session.

Supporting inspection: [wire.rs](../../../../native/crates/livi-aa-stack/src/wire.rs), `decode_start` and `read_varint`; [protocol constants](../../../../native/crates/livi-aa-proto/src/consts.rs), `ch` and `media_msg`. `decode_start` returns a value when it observes the session field; its fixture also accepts a lone `0x08` as session zero. These are observed parser semantics, not a conclusion that malformed input is safely rejected.

### Local lifecycle/event diagram

```mermaid
flowchart TD
    N["AudioChannel::new: stored format 48000 Hz, 2 channels"] --> S["handle_setup_request"]
    S --> F["Update nonzero format fields; emit Setup"]
    F --> M["handle_message"]
    M --> A{"Message"}
    A -->|START| D["decode_start"]
    D --> O{"Decoded session available?"}
    O -->|Yes| U["Store session ID"]
    O -->|No| K["Retain previous session ID"]
    U --> E["Emit Start"]
    K --> E
    A -->|STOP| T["Emit Stop"]
    A -->|Other| Z["Return None"]
    E --> M
    T --> M
    Z --> M
```

This is a local method/event view, not an enforced state machine. The class does not establish a setup-before-start admission rule in the inspected handler. Caller validation, packet transport, media allocation, and physical playback are outside this trace.

## E3 — Spectrum visualization and existing fixtures

Source: [spectrum.rs](../../../../native/crates/livi-gst-host/src/spectrum.rs), `Analyzer::push`, `Spectrum::push`, `Spectrum::pump`, `levels`, and inline tests.

```rust
pub const BANDS: usize = 24;
const STALE_PUMPS: u32 = 8;
```

```rust
if rate == 0 {
    return;
}
```

```rust
if self.silent {
    return None;
}
self.silent = true;
return Some([0.0; BANDS]);
```

**Verified locally:** PCM samples are read as little-endian signed 16-bit values; the implementation aggregates frequency-band power, ignores zero sample-rate input, expires quiet streams by pump count, and emits one all-zero frame when no streams remain before returning no further frame until state changes.

The inspected inline fixtures include:

| Exact test name | Assertion focus | Execution status here |
| --- | --- | --- |
| `a_tone_lights_its_own_band` | Synthetic tone has its expected strongest band | NOT RUN |
| `the_streams_add_up_whatever_their_rate` | Contributions at different rates appear in aggregate bands | NOT RUN |
| `a_quiet_tap_sends_one_empty_frame_then_nothing` | Stale-stream behavior and single silent-frame emission | NOT RUN |
| `a_short_tap_waits_for_a_full_window_and_a_rate_change_starts_over` | Short window, rate change, and ignored zero rate | NOT RUN |

Band normalization is a software visualization behavior. It is not a calibrated cabin SPL, frequency-response, THD+N, intelligibility, or microphone-directivity measurement. Pump count must not be described as elapsed milliseconds without independently establishing scheduling.

## Existing restrictions and historical reports

The [hardware acceptance checklist](../../Specs/ArchitectureSpecs/bluetooth-hardware-acceptance.md) identifies unexecuted lab work and unresolved source conflicts. The [Android Auto briefing](../livi-android-auto-presentation.md) distinguishes broad project-documented LIVI Link support from incomplete direct-native macOS wireless work.

These are document-reported boundaries, not newly traced connectivity findings. Their production gates, identity rejection, permission restrictions, and NOT RUN statuses are not changed by this guide. Nothing here authorizes authentication changes, hardware operations, or execution of their recipes.

## What is still unknown

- Controlled cockpit product specification and regulatory/safety scope.
- Complete phone-to-output audio path and target-dependent deployment.
- Hardware BOM, codec/amplifier designs, harness and power architecture.
- Mechanical CAD, tolerances, speaker/microphone packaging and thermal models.
- Product-specific firmware and safety-control behavior.
- Approved acoustic limits, environments, tolerances and instrument calibration.
- Actual test pass results, safety assessment, variant coverage and production readiness.
- Availability and correctness of project-specific Kavia/requirements/CI/lab integrations.

The remaining guide pages propose how to obtain and govern this evidence. They do not fill these gaps by inference.
