[CodeWiki](../../index.md) / [Historical / extracted](../../Historical/index.md) / [Architecture](../index.md) / [Diagrams](index.md)

# Media, input, state, and vehicle services

[Diagram catalog](index.md) · [Phone connectivity](connectivity.md) · [Evidence](evidence.md)

## M1 — Lazy media-host launch and failure lifecycle

Sources: [E9](evidence.md#e9--media-host-and-plane-lifetimes). This describes `GstHost` orchestration rather than individual GStreamer pipeline states.

```mermaid
stateDiagram-v2
    [*] --> Dormant
    Dormant --> Launching: first send / watcher / tap
    Launching --> Connected: child connects to bound Unix socket
    Launching --> Dormant: socket bind fails
    Launching --> Reset: spawn fails or matching child exits before connection
    Connected --> Connected: commands and media events
    Connected --> Reset: matching launch epoch child exits
    Reset --> Dormant: shared native reset or ordinary legacy child exit
    Reset --> Unavailable: isolated native reset or ordinary legacy spawn failure
    Unavailable --> [*]
```

Before connection, commands can queue. A matching-epoch reset clears the running connection, feed state, native owners/capabilities, and pending native work. Native mode clears its queue; ordinary legacy mode does not clear that queue in `reset`. Old child exits cannot reset a newer launch. Reader EOF alone clears the output connection; child-exit handling performs the broader reset.

The child initializes GStreamer/GLib and connects back to the core-owned socket. Host socket EOF/HUP/error ends the child. Shared native video uses a separate process/socket/feed/queue from legacy media/HFP; this selects rendering, not radio authorization.

Representative bounds:

- Feed/video/audio-open requests wait four seconds before fallback results.
- Native capabilities negotiation has a two-second deadline.
- Native writers use two-second write bounds.
- Native command queue is bounded to 32 messages / 8 MiB; owners are bounded to three.

On-demand restart is not seamless reconstruction or replay of the previous session. The calling protocol/plane still needs valid ownership and stream setup.

## M2 — Plane generation fencing, rendering, and input

Sources: [E4, E8–E9](evidence.md#e9--media-host-and-plane-lifetimes).

```mermaid
sequenceDiagram
    autonumber
    participant Protocol as CP / AA media adapter
    participant Plane as MainPlane / ClusterPlanes
    participant Comp as Compositor control / UI planes
    participant GST as Media host
    participant View as Display / native view
    participant UI
    participant Projection
    participant Phone
    Protocol->>Plane: Prepare codec and stream identity
    Plane->>Plane: Dispose replaced player and advance generation
    Plane->>Comp: Asynchronously claim screen region
    Comp-->>Plane: Claim result
    alt Generation still current
        Plane->>GST: Create player with valid claim
        GST->>View: Route decoded output
        Plane-->>Projection: Player-created event
    else Stale generation
        Plane->>Plane: Ignore obsolete claim completion
    end
    opt Cluster slot shown and codec known
        Plane->>GST: Start eligible cluster player
    end
    UI->>Projection: Normalized touch / key input through core IPC
    Projection->>Projection: Check front, active session and applicable readiness
    alt CarPlay touch
        Projection->>Phone: Normalized protocol touches
    else Android Auto touch
        Projection->>Projection: Convert crop/display position to AA stream coordinates
        Projection->>Phone: MultiTouch event
    end
    opt Native surface hidden / owner switched / cancelled
        Projection->>Phone: Cancel held touches with Up
        Projection->>Projection: Invalidate native readiness
    end
```

Main and cluster lifetimes have generation fences. Camera/URL video planes use stop epochs to reject stale asynchronous opens. Cluster slots start only when shown, configured, and not already started; hiding stops the corresponding player.

Native presentation has the additional ownership and feedback gates in [C6](connectivity.md#c6--guarded-native-android-auto-presentation-readiness). Ordinary touch requires the projection front; some media/key commands are intentionally allowed outside that front. A player-created notification or an encoded frame's arrival is not proof of visible presentation.

## M3 — Telemetry ingestion, state fan-out, and vehicle adapters

Sources: [E10](evidence.md#e10--telemetry-and-vehicle-adapters). The network router and local core socket have different security boundaries.

```mermaid
sequenceDiagram
    autonumber
    participant Producer as External telemetry producer
    participant HTTP as HTTP / Socket.IO listener
    participant Queue as Telemetry queue
    participant Store as Telemetry state
    participant Hub
    participant UI
    participant Projection
    participant CP as CP adapter / helper
    participant AA as AA sensor adapter
    Producer->>HTTP: POST /telemetry or telemetry:push
    alt Invalid HTTP JSON shape
        HTTP-->>Producer: HTTP 400
    else Object accepted
        HTTP->>Queue: Enqueue patch
        HTTP-->>Producer: HTTP 204 for POST
        Note over Producer,Queue: Acceptance means queued, not fully applied
        Queue->>Store: Consume patch
        Store->>Store: Merge nested fields, normalize aliases/source, add timestamp
        Store->>Hub: Publish telemetry snapshot
        Store-->>Producer: Socket.IO telemetry:update snapshot
        Hub-->>UI: State patch
        Hub-->>Projection: Follow telemetry changes
        par CarPlay mapping
            Projection->>CP: Gauges / climate / notices / location / vehicle status
        and Android Auto mapping
            Projection->>AA: Changed, converted sensor values
        end
    end
    opt New protocol session
        Projection->>CP: Hydrate current snapshot
        Projection->>AA: Reset sent cache and hydrate snapshot
    end
```

The listener binds port 4000 (IPv6 unspecified, with IPv4 fallback), uses permissive CORS, and shows no authentication layer in the inspected router. Local core IPC peer-UID checks do not apply to this HTTP surface.

Nested GPS, CAN, climate, tire pressure, and notification objects merge by field; other values replace. `turn` normalizes to `turnSignal`. Selected telemetry fields can update configuration through `set_config`; this is not merely a read-only dashboard path.

AA adapters convert units and suppress unchanged effective sensor values. CP location/vehicle status goes through helper services; delivery depends on the accessory subscription/runtime. CP-origin climate is not echoed straight back; hydration intentionally supplies current climate to a new session. These are data mappings, not proof of physical vehicle actuation.

## M4 — GNSS receiver lifecycle

Sources: [E11](evidence.md#e11--gnss-camera-and-dab). Linux-only core service; receiver parsing and serial hardware are abstracted.

```mermaid
stateDiagram-v2
    [*] --> PlatformCheck
    PlatformCheck --> [*]: non-Linux
    PlatformCheck --> Disabled: Linux
    Disabled --> Opening: enabled with device / baud
    Opening --> Receiving: serial open succeeds
    Opening --> RetryWait: open fails
    Receiving --> Receiving: bytes produce receiver info / fix
    Receiving --> RetryWait: receiver or port failure
    Receiving --> Opening: device / baud settings change
    RetryWait --> Opening: receiver retry deadline
    Opening --> Disabled: disabled
    Receiving --> Disabled: disabled
    RetryWait --> Disabled: disabled
    Disabled --> [*]: task ends
```

On reconfiguration, stop the old receiver before opening the new one. Fix output becomes internal telemetry patches consumed by M3. The service can schedule timezone application/persistence and trusted-clock adjustment jobs. Disable/drop stops the receiver, closes the serial port, releases clock ownership, and publishes disconnected status. A parsed fix is not a claim about satellite accuracy.

## M5 — Reverse camera discovery, selection, and cancellation

Sources: [E11](evidence.md#e11--gnss-camera-and-dab), plus projection screen arbitration in [E4](evidence.md#e4--projection-session-ownership).

```mermaid
sequenceDiagram
    autonumber
    participant Host as Media host / camera watcher
    participant Camera as Core camera task
    participant Hub
    participant Screen as Projection front arbitration
    participant Plane as CameraPlane
    participant Comp as Screen claim service
    Host-->>Camera: Host ready, then camera inventory
    Camera->>Hub: Publish camera list and selected fallback
    Camera->>Screen: CameraFound
    Hub-->>Screen: Reverse / camera configuration changes
    Screen->>Screen: Evaluate reversing, autoswitch, found and main camera settings
    Note over Screen: Eligible reverse camera takes main-front priority
    Screen-->>Camera: Main front is Camera
    Camera->>Plane: Close previous selection and open current camera with turn epoch
    Plane->>Comp: Claim screen asynchronously
    Comp-->>Plane: Claim result
    alt Open epoch still current
        Plane->>Host: Start camera player
    else Camera/front changed during open
        Plane->>Plane: Suppress stale completion
    end
    opt Front leaves Camera or selection changes
        Camera->>Plane: Close and advance stop epoch
        Plane->>Host: Stop player and release claim
    end
```

An empty camera list or non-camera main front prevents opening. Discovery does not mean frames are visible, and reverse telemetry alone does not override missing/configuration-disabled camera prerequisites.

## M6 — DAB discovery, scan, playback, and loss

Sources: [E11](evidence.md#e11--gnss-camera-and-dab). This is an explanatory state machine around the core task and dedicated radio thread.

```mermaid
stateDiagram-v2
    [*] --> Loading
    Loading --> Searching: restore saved station metadata and images
    Searching --> Available: SDR found
    Searching --> Searching: throttled device search
    Available --> Scanning: Scan command
    Scanning --> Available: Found events and ScanDone merge / persist
    Available --> Tuning: Play selected service
    Tuning --> Playing: format available and audio enabled
    Tuning --> Available: tuning / decode failure
    Playing --> Playing: AAC units fed to media host
    Playing --> Available: Stop / pause / audio close
    Playing --> Scanning: Scan closes prior audio
    Available --> Searching: receiver loss
    Scanning --> Searching: receiver loss
    Tuning --> Searching: receiver loss
    Playing --> Searching: receiver loss / error
    Available --> [*]: command channel disconnected
    Searching --> [*]: command channel disconnected
```

Missing hardware retains station metadata while reporting inactive/not-playing. SDR searches are throttled to three seconds. Scan timing includes channel sync and label-stability bounds; results merge user order/favorites/hide settings before saving. Scan/stop/pause/error/receiver loss closes audio. Disabled audio skips opening a feed. Successful format/feed setup does not guarantee audible output from the OS device.

## M7 — Media-host exit, stale results, and on-demand recovery

Sources: [E9](evidence.md#e9--media-host-and-plane-lifetimes). Launch epochs, plane generations, and native owners solve different stale-result problems.

```mermaid
sequenceDiagram
    autonumber
    participant Caller as Media caller / plane
    participant Host as GstHost
    participant Child as Media child
    participant Watch as Child wait task
    participant Native as Native feedback consumer
    Caller->>Host: Demand media work
    Host->>Host: Increment launch epoch and bind socket
    Host->>Child: Spawn and accept back-connection
    Child-->>Host: Connected
    Child-->>Watch: Process exits
    Watch->>Host: reset_launch with captured epoch
    alt Epoch no longer current
        Host->>Host: Ignore obsolete exit
    else Matching epoch
        Host->>Host: Clear running connection, feed and native pending state
        opt Native owners exist
            Host-->>Native: Failed with Disconnected for each drained owner
        end
        alt Isolated native mode
            Host->>Host: Clear native queue and mark unavailable
            Caller->>Host: Later demand
            Host-->>Caller: No relaunch on this host instance
        else Shared native or ordinary legacy child exit
            Host->>Host: Permit later on-demand start
            Note over Host: Native queue cleared, legacy queue retained by reset
            Caller->>Host: Later demand with valid stream setup
            Host->>Child: Launch with newer epoch
        end
    end
    Note over Caller,Native: New process does not restore old player ownership or prove presentation
```

This is not a continuous watchdog or an automatic retry loop. A later operation must demand a restart. Ordinary legacy spawn failure marks that host unavailable; shared-native reset permits demand-driven relaunch. A plane's asynchronous screen claim still needs its current generation/stop epoch, and native rendering still needs C6's full owner and visibility checks. Retained legacy commands are not a guarantee of seamless stream reconstruction.
