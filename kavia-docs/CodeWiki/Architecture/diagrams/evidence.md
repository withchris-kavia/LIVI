[CodeWiki](../../index.md) / [Historical / extracted](../../Historical/index.md) / [Architecture](../index.md) / [Diagrams](index.md)

# Source evidence and interpretation boundaries

[Diagram catalog](index.md)

Baseline: `32c67f3` (verified against repository HEAD during regeneration). Source links are relative to the repository and name the functions/modules that establish the behavior. Short excerpts below are literal anchors, not complete implementations. Re-check the surrounding code when changing behavior; line numbers can drift. A1–A2 are in the [system overview](../overview.md); all other diagrams are listed in the [catalog](index.md).

## E1 — Application orchestration

Supports A1–A2, L1, L2, L6, D4.

- [`livi-core/main.rs`](../../../../native/crates/livi-core/src/main.rs): `main`, `run`, `goodbye`, instance locking, lifeline and signal paths.
- [`livi-core/services.rs`](../../../../native/crates/livi-core/src/services.rs): `Services::start`, `Services::stop`, `CarPlay::start`, display/host followers and `carplay_listener`.
- [`livi-core/helper.rs`](../../../../native/crates/livi-core/src/helper.rs): helper spawn/restart/stop supervision; configured bounds are supplied by `services.rs`.

Shutdown order excerpt from `run`:

```rust
    goodbye(&core).await;
    services.stop().await;
```

`goodbye` separately bounds projection goodbye to three seconds and normal-mode phone leaving to four seconds. `main` bounds runtime shutdown to two seconds. `Services::stop` covers UI, compositor, and helper; this is not evidence of joining every task.

`CarPlay::start` composes both protocol managers and Projection when the listener path is present. Isolated-development launch intentionally omits normal shared services.

## E2 — UI process ownership

Supports A1–A2, L1–L3, D4.

- [`livi-ui/main.rs`](../../../../native/crates/livi-ui/src/main.rs): `main`, `connect`, `follow_core`; platform-specific connection and Slint integration.
- [`livi-ui/core_process.rs`](../../../../native/crates/livi-ui/src/core_process.rs): `CoreProcess::start`, `stop`, `RELAUNCH`.

The UI-owned child receives `LIVI_NO_UI`, lifeline, and UI-plane environment settings. Normal macOS first attempts the existing core; Linux and already-core-owned UI wait for its socket. `CoreProcess::stop` sends SIGTERM immediately if the child has not ended, then waits for its exit status with the caller's eight-second timeout; it does not wait eight seconds before sending the signal. Exit status 75 carries the macOS relaunch convention. Native view attachment belongs to the UI render lifecycle, not to Bluetooth authorization.

## E3 — IPC and durable state

Supports A1, L4, L7.

- [`livi-core/server.rs`](../../../../native/crates/livi-core/src/server.rs): `client`, `serve`, `Core::set_config`, `Core::act`.
- [`livi-core/hub.rs`](../../../../native/crates/livi-core/src/hub.rs): `Hub::welcome`, `Hub::update`, applied-configuration tracking.
- [`livi-core-client/lib.rs`](../../../../native/crates/livi-core-client/src/lib.rs): `Client::start`, `read_loop`, `wait_for_socket`.
- [`livi-core/config_file.rs`](../../../../native/crates/livi-core/src/config_file.rs): `ConfigFile::load`, `save`, `apply_patch`, typed/default merge and atomic file replacement.
- [`livi-core/paths.rs`](../../../../native/crates/livi-core/src/paths.rs): configuration, mirror, runtime and isolated-development path selection.

Peer identity anchor:

```rust
    let peer = stream.peer_cred()?.uid();
    if peer != core.uid {
```

`set_config` validates and saves before:

```rust
        self.hub.update(|s| s.config = next);
```

`Hub::welcome` holds the state lock while producing the snapshot/subscription pair. Updates compute a diff and publish only changes. Lagged clients receive a fresh Welcome. Tests in `server.rs` cover configuration reaching clients/file, resync, protocol refusal, and the side-effect-free native contract rejection; these were inspected, not executed for this documentation task.

Startup selection anchor from `ConfigFile::load`:

```rust
        let source = [&self.path, &self.backup].into_iter().find(|p| p.exists());
```

Only the first existing file is read. Invalid primary JSON falls back to defaults, not to a second read of the mirror. Startup correction-save errors are logged while returning configuration; runtime `set_config` propagates primary-save failure before Hub publication. Mirror-save failure is best effort.

## E4 — Projection session ownership

Supports A1, L5–L6, M2, M5.

- [`projection.rs`](../../../../native/crates/livi-core/src/projection.rs): `Projection` event loop, command dispatch, `NativeReadiness`.
- [`projection/sessions.rs`](../../../../native/crates/livi-core/src/projection/sessions.rs): `upsert`, `activate`, `on_active_changed`, `changed`, `close_by_link`, `goodbye`, `publish`.
- [`projection/input.rs`](../../../../native/crates/livi-core/src/projection/input.rs): front/readiness guards, CP touches and AA coordinate mapping.
- [`projection/screens.rs`](../../../../native/crates/livi-core/src/projection/screens.rs): `front_main`, reverse-camera priority, attention/front selection.

Ownership, selected foreground, video ownership, and protocol connection are related but distinct. `goodbye` waits for paging/session conditions, while the caller imposes a timeout. “Select another phone” does not inherently recreate transport.

## E5 — CarPlay bootstrap and session

Supports A1, C1–C2.

- [`livi-runtime/bringup.rs`](../../../../native/crates/livi-runtime/src/bringup.rs): `run_accessory`, identification/authentication/subscriptions and availability handling.
- [`livi-cp/manager.rs`](../../../../native/crates/livi-cp/src/manager.rs): accept, controller supersession, cable handover and close.
- [`livi-cp/stack.rs`](../../../../native/crates/livi-cp/src/stack.rs): main session loop, silence detection and final teardown.
- [`stack/control.rs`](../../../../native/crates/livi-cp/src/stack/control.rs): control decryption, endpoint routing, response-before-cipher enable, RECORD.
- [`stack/setup.rs`](../../../../native/crates/livi-cp/src/stack/setup.rs): pairing prerequisite, stream-key derivation, screen/audio/mic setup.
- [`stack/teardown.rs`](../../../../native/crates/livi-cp/src/stack/teardown.rs): selective/full resource cleanup.

Screen setup emits:

```rust
            self.emit(StackEvent::MainScreenReady);
```

The manager converts that setup event to Connected once. It is not a display presentation callback. Phone-selected endpoint ordering and optional auth variants must not be interpreted as one universal handshake transcript.

## E6 — Android Auto transports and bootstrap

Supports A1, C3–C4.

- [`livi-aa/usb.rs`](../../../../native/crates/livi-aa/src/usb.rs): hotplug candidate filtering, AOAP switching, local socket, reset/park.
- [`livi-helperd/aa.rs`](../../../../native/crates/livi-helperd/src/aa.rs): WPP exchange, wired suppression, strict native exchange policy.
- [`livi-aa/wpp.rs`](../../../../native/crates/livi-aa/src/wpp.rs): WPP message builders/readers.
- [`livi-aa/server.rs`](../../../../native/crates/livi-aa/src/server.rs): TCP listener and local session handoff.
- [`livi-helperd/linux_main.rs`](../../../../native/crates/livi-helperd/src/linux_main.rs): Linux composition, Bluetooth ownership health handling, USB restoration.
- [`livi-helperd/mac_main.rs`](../../../../native/crates/livi-helperd/src/mac_main.rs): macOS composition, native handoff, Link and wired CP services.

An `aa-session` event conveys an attachable local endpoint, not a successful TLS handshake or a visible video frame. Qualified native context does not downgrade to a legacy identity path.

## E7 — Android Auto session and core driver

Supports A1, C5, C7.

- [`livi-aa/session.rs`](../../../../native/crates/livi-aa/src/session.rs): helper-side version/TLS session, control/media split, microphone encryption, socket lifetime.
- [`livi-aa-stack/manager.rs`](../../../../native/crates/livi-aa-stack/src/manager.rs): helper attachment epochs, native context admission and session dispatch.
- [`livi-aa-stack/driver.rs`](../../../../native/crates/livi-aa-stack/src/driver.rs): `begin_close`, `push_video_sink`, protocol outputs, down/media cleanup.
- [`livi-aa-stack/protocol.rs`](../../../../native/crates/livi-aa-stack/src/protocol.rs): source-named `State`, `on_link_ready`, `on_control_event`, main-video setup, watchdog and bounded shutdown.

Timeout constants:

```rust
const NODE_ACCEPT_TIMEOUT: Duration = Duration::from_secs(10);
const SETUP_TIMEOUT: Duration = Duration::from_secs(30);
```

The latter is used in the session's setup waiting logic as an inactivity bound, not a universal thirty-second wall-clock lifetime. Driver media preparation starts with:

```rust
        self.media.prime_video(self.id, cluster, codec);
```

Media feed goes directly from the helper-side transport path to the selected media sink rather than crossing the core state Hub.

The helper's `Phase::Running` means TLS transport readiness, while the core protocol's `State::Running` follows main-video setup and emits `Connected`. Neither establishes native visible presentation. `request_shutdown` schedules `SHUTDOWN_ACK` (one second); `finish_shutdown` transitions to `Closed`. The driver's down/media cleanup precedes the goodbye wait and final link destruction.

## E8 — Native Android Auto readiness

Supports A1, C6–C7, M2.

- [`server.rs`](../../../../native/crates/livi-core/src/server.rs): `Core::act` rejects the public connect action.
- [`projection/aa.rs`](../../../../native/crates/livi-core/src/projection/aa.rs): `on_aa`, `on_native_feedback`, `cancel_native`, `expire_native`, `invalidate_native`.
- [`projection.rs`](../../../../native/crates/livi-core/src/projection.rs): `NativeReadiness::note_decoded`, `presented`.
- [`native_renderer.rs`](../../../../native/crates/livi-video-view/src/native_renderer.rs): `serve`, `tick`, ownership, visibility and presentation feedback.

Public action excerpt:

```rust
            Action::NativeWirelessAaConnect(_) => {
                Err("native wireless Android Auto is unavailable (contracts only)".into())
```

Presentation prerequisite excerpt:

```rust
        if !self.tls || !self.main_video || self.owner.is_none() || !visible
```

The full condition additionally checks visibility/frame/timing correspondence. Bounded pending decoded frames and matching owner fields prevent stale feedback from granting readiness. UI native renderer implementation emits separate Invalidated, Decoded and Presented feedback. Protocol metadata, IP address, and TCP context do not establish selected-phone cryptographic authentication.

## E9 — Media host and plane lifetimes

Supports A1–A2, M1–M2, M7.

- [`livi-media/gst_host.rs`](../../../../native/crates/livi-media/src/gst_host.rs): lazy startup, `select_shared_native`, launch epoch and `reset_launch`, bounded native work.
- [`livi-media/planes.rs`](../../../../native/crates/livi-media/src/planes.rs): main/cluster generation checks, CameraPlane/VideoPlane stop epochs.
- [`livi-gst-host/process.rs`](../../../../native/crates/livi-gst-host/src/process.rs): child socket, GLib/GStreamer initialization, event pumping and exit.

Isolation contract excerpt:

```rust
    /// Native video/control never share a socket, queue, feed, or process with
    /// legacy video/audio/HFP. This selects rendering, not radio authorization.
```

A reset clears resources but does not prove all sessions can recreate streams. Native mode clears its queue and sets unavailable according to isolated/shared mode; ordinary legacy `reset` retains its queue. A legacy spawn failure marks unavailable, unlike an ordinary child exit. Bind failure clears running so later demand can try again. Per-plane stale-result checks are separate from subprocess launch epochs and from native owner/visibility checks.

## E10 — Telemetry and vehicle adapters

Supports A1, M3.

- [`telemetry.rs`](../../../../native/crates/livi-core/src/telemetry.rs): listener, ingest/merge/publish and selected configuration effects.
- [`cp_telemetry.rs`](../../../../native/crates/livi-core/src/cp_telemetry.rs): `follow`, `hydrate`, climate source suppression and helper forwarding.
- [`aa_telemetry.rs`](../../../../native/crates/livi-core/src/aa_telemetry.rs): `follow`, `hydrate`, unit conversion and sent-value cache.
- [`bringup.rs`](../../../../native/crates/livi-runtime/src/bringup.rs): accessory subscription-dependent vehicle delivery.

Publication excerpt:

```rust
        self.core.hub.update(|s| s.telemetry = snap);
```

HTTP acceptance branch:

```rust
                    let _ = pushes.send(patch);
                    StatusCode::NO_CONTENT
```

That response follows enqueueing, not completed state publication. The queue is unbounded. The inspected listener's permissive CORS and absence of an authentication layer are observations, not a comprehensive security audit.

## E11 — GNSS, camera, and DAB

Supports A1, M4–M6.

- [`gnss/mod.rs`](../../../../native/crates/livi-core/src/gnss/mod.rs): `run`, receiver/port lifecycle, telemetry output, clock/timezone jobs.
- [`camera.rs`](../../../../native/crates/livi-core/src/camera.rs): host readiness, camera inventory and wanted/order/open management.
- [`dab.rs`](../../../../native/crates/livi-core/src/dab.rs): core async task, dedicated radio thread, persisted stations, scan/play/audio close.

GNSS platform guard:

```rust
    if !cfg!(target_os = "linux") {
        return;
```

Serial receiver parsing, SDR decoder algorithms, camera drivers, and actual speaker/display output are external/subordinate implementations not individually proven by these diagrams.

## E12 — Build and publication

Supports D1.

- [`native/xtask/src/main.rs`](../../../../native/xtask/src/main.rs): build/package/candidate command dispatch.
- [`build_native.rs`](../../../../native/xtask/src/build_native.rs): `run`, native package selection/staging and `candidate_command`.
- [`build.yml`](../../../../.github/workflows/build.yml): checks-success gate, platform matrix, artifacts and nightly publication.
- [`release.yml`](../../../../.github/workflows/release.yml): manual release selection, asset collection, existing-release guard and draft default.

Candidate build argument excerpt:

```rust
            "--release",
            "--locked",
            "--offline",
```

Packaging internals and all dependency workflows are not expanded here. Workflow declarations are not evidence of a specific successful CI execution or artifact approval.

## E13 — In-app update

Supports D2, D4.

- [`update.rs`](../../../../native/crates/livi-core/src/update.rs): metadata/download event loop, install readiness guard, platform replacement and relaunch.

Phase-transition anchor:

```rust
                            state.phase = UpdatePhase::Relaunching;
```

The state follows successful platform replacement. The source phase is `UpdatePhase::Download`, not `Downloading`. Download admission is limited to `Idle`/`Error`, installation to `Ready`. Abort removes any staged file and reports `Error` when handled; installation is awaited inline, so Abort is not evidence of preemptible replacement. Network/download/install errors are reported rather than constituting a rollback guarantee. No signature/hash check is asserted.

## E14 — LIVI Link rootfs boot

Supports A2, D3.

- [`common/rootfs/etc/init.d/rcS`](../../../../scripts/livi-link/common/rootfs/etc/init.d/rcS): shared boot order, bridge, management daemons, bounded MFi launch, bootstate clear and radio start.

Radio delegation anchor:

```sh
/usr/bin/livi-radio boot
```

This script sources board settings and starts some services in the background; completing the script does not verify their health. Kernel/device-tree/initramfs/firmware-provisioning algorithms are outside the expanded rootfs view.

## Verification scope

This regeneration is documentation-only. Source behavior was traced at the documented orchestration boundaries; subordinate algorithms, every optional platform branch, and every existing test were not exhaustively audited.

Document-integrity checks completed:

- All **27 proposed Mermaid diagrams** (A1–A2, L1–L7, C1–C7, M1–M7, D1–D4) parsed and rendered to SVG with Mermaid 11.12.2 in headless Chrome. Proposed text was supplied in memory using checked transformations of the original diagrams and the added diagram text; indentation was normalized for the added diagrams. A semicolon in M7's note caused a parse failure, was replaced with a comma, and the corrected diagram passed.
- All **47 distinct cited source-file targets** were checked for existence. The **14 preserved document/repository-guide targets** linked from CodeWiki home were also checked for existence.
- The ten regenerated/new pages were read through the file-reading interface. Breadcrumbs, relative navigation, evidence references, and the catalog's 27 unique diagram IDs were reviewed against the proposed content.
- The shell continued to see the original documentation snapshot while the file-reading interface exposed the confirmed proposed pages. Consequently, an automated traversal of links/anchors in the final proposed tree was **not completed**. In-memory rendering, source-target existence checks, and page review do not substitute for that traversal.

No application build, application test suite, phone interoperability test, or hardware acceptance test is claimed for this documentation-only change.

Mermaid rendering and link review can establish aspects of document integrity, not protocol interoperability, hardware readiness, security assurance, successful CI delivery, or physical vehicle behavior.
