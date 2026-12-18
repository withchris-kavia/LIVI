[CodeWiki](../../index.md) / [Historical / extracted](../../Historical/index.md) / [Architecture](../index.md) / [Diagrams](index.md)

# Application and session lifecycles

[Diagram catalog](index.md) · [Connectivity](connectivity.md) · [Evidence](evidence.md)

## L1 — Application lifecycle

This state view summarizes `livi-core` orchestration. Labels are explanatory states, not a single Rust enum. Sources: [E1, E2](evidence.md#e1--application-orchestration).

```mermaid
stateDiagram-v2
    [*] --> Entry
    Entry --> TelemetryCLI: telemetry command
    TelemetryCLI --> [*]
    Entry --> Initializing: normal core invocation
    Initializing --> Exiting: fatal initialization error / instance unavailable
    Initializing --> Restart: host setup requests replacement invocation
    Initializing --> Services: private paths / instance lock / saved state / Hub / socket
    Services --> Running: services composed and tasks started
    Running --> Draining: signal / quit / UI lifeline gone / server completion
    Draining --> ServicesStopped: bounded projection goodbye and phone leave
    ServicesStopped --> ExitChoice: stop owned UI / compositor / helper and release AP
    ExitChoice --> Restart: restart requested
    ExitChoice --> PowerOff: quit requested and host owned
    ExitChoice --> Exiting: ordinary quit
    Restart --> [*]: reboot / macOS exit 75 / exec
    PowerOff --> [*]
    Exiting --> [*]
```

Host setup can end initialization with a restart request; this is a replacement invocation, not an in-process retry loop. Configuration loading normally corrects/defaults invalid values rather than failing startup; see L7. Isolated native Bluetooth development suppresses normal helper/service paths; it is not equivalent to normal launch. Media-host launch is lazy, so “services started” does not imply every subprocess or decoder is running.

## L2 — Linux / core-owned launch

Sources: [E1–E2](evidence.md#e1--application-orchestration).

```mermaid
sequenceDiagram
    autonumber
    actor Operator
    participant Core as livi-core
    participant Disk as Paths / config / saved state
    participant Hub
    participant Services
    participant Helper as livi-helperd
    participant Comp as Optional Linux compositor
    participant UI as LIVI UI
    Operator->>Core: Launch core
    Core->>Disk: Create private runtime state and acquire instance lock
    Core->>Disk: Load configuration, host facts, saved state
    Core->>Hub: Construct initial state
    Core->>Core: Bind Unix core socket
    Core->>Core: Start telemetry and shared state/audio-device followers
    opt Normal mode
        Core->>Core: Start GNSS, vehicle, update and other normal-mode followers
    end
    Core->>Services: start
    opt Normal mode
        Services->>Helper: Start supervised helper
    end
    opt Compositor configured
        Services->>Comp: Start and watch display/control readiness
        Comp-->>Services: Display and render-node configuration
    end
    opt UI enabled and resource present
        Services->>UI: Start UI supervisor
        UI->>Core: Wait for socket, then connect
        Core-->>UI: Welcome and subsequent state changes
    end
    Services->>Services: Compose media planes and projection managers
    Note over Services: CP listener availability gates the combined CarPlay/AA composition
    Core->>Core: Select server, signal, or quit notification
```

Helper restart supervision is bounded (two-second delay, maximum five restarts in the configured supervisor). Composition and spawned tasks overlap; this sequence does not imply the UI waits for every background service.

## L3 — macOS / UI-owned launch and relaunch

Sources: [E2](evidence.md#e2--ui-process-ownership). This is the normal macOS branch; UI started by core follows the existing-core path instead.

```mermaid
sequenceDiagram
    autonumber
    actor Operator
    participant UI as LIVI / Slint
    participant View as Native renderer and UI plane servers
    participant Child as CoreProcess
    participant Core as livi-core
    Operator->>UI: Open app
    UI->>View: Enable native projection and serve UI control endpoints
    UI->>Core: Try existing core socket for one second
    alt Existing core reachable
        Core-->>UI: Connected
        Note over UI,Core: UI does not own this pre-existing core
    else No existing core
        UI->>Child: start
        Child->>Core: Spawn with LIVI_NO_UI and lifeline environment
        Note over Child,Core: Piped stdin is the owned-core lifeline
        UI->>Core: Wait for socket up to fifteen seconds
    end
    UI->>Core: Client Hello
    Core-->>UI: Welcome / Patch
    UI->>UI: Apply state via Slint event loop
    UI->>View: Attach live native view and tick renderer
    Operator->>UI: Close window
    UI->>View: Stop native renderer and detach resources
    opt UI owns core child
        UI->>Child: stop
        Child->>Core: SIGTERM if still running
        Child->>Child: Wait up to eight seconds for exit status
        Core-->>Child: Exit status if received before timeout
    end
    opt Owned child requests relaunch with status 75
        UI->>UI: Relaunch bundle / executable
    end
```

Failure to reach the socket within the wait is an error, not a guarantee of successful launch. Native view setup is a rendering choice, not radio or selected-phone authorization.

## L4 — Core IPC, durable configuration, and state fan-out

Sources: [E3](evidence.md#e3--ipc-and-durable-state). The same socket transports actions and input; only the configuration path is expanded here.

```mermaid
sequenceDiagram
    autonumber
    participant Client as UI / local client
    participant Server as Core Unix-socket server
    participant Hub
    participant File as ConfigFile
    participant Others as Other connected clients
    Client->>Server: Connect
    Server->>Server: Check peer UID equals core UID
    Client->>Server: Hello with protocol version
    alt UID / Hello / protocol rejected
        Server-->>Client: Refuse or terminate
    else Accepted
        Server->>Hub: Snapshot and subscribe under lock
        Hub-->>Server: Welcome and patch receiver
        Server-->>Client: Welcome
        Client->>Server: SetConfig action with request ID
        Server->>Server: Serialize configuration writes and validate patch
        Server->>File: Save next configuration
        alt Save fails
            Server-->>Client: Reply with error
        else Save succeeds
            Server->>Hub: Update configuration
            Hub->>Hub: Diff state and increment revision if changed
            par State propagation
                Hub-->>Client: Patch
                Hub-->>Others: Patch
            and Action completion
                Server-->>Client: Reply
            end
        end
        opt Explicit resync or lagged patch receiver
            Server->>Hub: Obtain fresh Welcome snapshot
            Server-->>Client: Welcome
        end
    end
```

Persistence precedes publication. Action replies and asynchronous patches have no guaranteed relative ordering. `livi-core-client` applies snapshots/patches and emits state changes; its read loop does not expose action replies as state events. No-op state changes do not increment the revision.

## L5 — Projection session ownership and switching

Sources: [E4](evidence.md#e4--projection-session-ownership). This is a logical state view for the session registry, not an assertion that disconnected phones remain stored as live sessions.

```mermaid
stateDiagram-v2
    [*] --> NoSessions
    NoSessions --> Active: first eligible session connects
    Active --> Multiple: another session connects
    Multiple --> Multiple: choose another retained session
    Multiple --> Active: one remaining session after close
    Active --> NoSessions: final session closes
    Multiple --> NoSessions: all sessions removed
    Active --> Draining: core goodbye
    Multiple --> Draining: core goodbye
    Draining --> NoSessions: paging stopped and sessions removed
    NoSessions --> [*]: goodbye acknowledged
```

On an active switch:

1. Select an existing eligible entry; failed/cancelled native entries cannot be activated.
2. Clear prior native input/readiness as applicable.
3. Request a keyframe for the new target; dispose main/cluster planes when no target remains.
4. Recompute video ownership. Disable the prior video owner and enable the new owner; push volume levels.
5. Publish session/front/device state through the Hub.

A switch normally retains other live sessions rather than reconnecting them. Identity-aware upsert favors wired over matching wireless; wireless cannot steal a matching wired session. CarPlay has additional controller and cable-handover logic in [C2](connectivity.md#c2--carplay-protocol-and-teardown).

## L6 — Bounded shutdown and exit selection

Sources: [E1, E4](evidence.md#e1--application-orchestration).

```mermaid
sequenceDiagram
    autonumber
    participant Trigger as Signal / action / lifeline / server
    participant Core
    participant Projection
    participant Phones as Device services
    participant Services
    participant AP as Wi-Fi AP
    participant OS
    Trigger->>Core: End serving loop
    opt GVFS helper exists
        Core->>Core: Stop helper with two-second bound
    end
    Core->>Projection: goodbye with three-second bound
    Projection->>Projection: Stop paging and request all session closes
    Note over Projection: Complete when paging stopped and sessions removed
    opt Normal mode
        Core->>Phones: leave_phones with four-second bound
    end
    Core->>Services: stop
    Services->>Services: Stop UI, stop and await compositor, stop helper
    opt Normal mode
        Core->>AP: release with two-second bound
    end
    Core->>Core: Remove core socket
    alt Restart requested
        Core->>OS: Owned host reboot / macOS status 75 / other exec
    else Explicit quit and host owned
        Core->>OS: Power off
    else Ordinary exit
        Core->>OS: Exit
    end
    Note over Core: Tokio runtime shutdown has a separate two-second timeout
```

These are per-operation bounds, not a single end-to-end shutdown SLA. Expired goodbye waits permit progress; the source does not promise every spawned task is joined. Platform relaunch details are in L3.

## L7 — Configuration load, correction, and recovery

Sources: [E3](evidence.md#e3--ipc-and-durable-state). Startup loading is deliberately more forgiving than runtime `SetConfig` validation in L4.

```mermaid
sequenceDiagram
    autonumber
    participant Core
    participant File as ConfigFile
    participant Primary as Primary config
    participant Mirror as Backup mirror
    Core->>File: load with host facts
    File->>Primary: Check existence
    alt Primary exists
        File->>Primary: Read and parse JSON
    else Primary absent and mirror exists
        File->>Mirror: Read and parse JSON
    else Neither exists
        File->>File: Use empty object
    end
    opt Selected file unreadable or invalid JSON
        File->>File: Use empty object and defaults
        Note over File,Mirror: Invalid primary does not trigger a second read of mirror
    end
    File->>File: Apply legacy names, host defaults and typed merge
    File->>File: Correct invalid values including WPA passphrase length
    opt Primary missing or serialized configuration changed
        File->>Primary: Write temporary file then rename
        alt Primary save succeeds
            File->>Mirror: Attempt atomic mirror write
            opt Mirror write fails
                File->>File: Log mirror failure, retain successful result
            end
        else Primary save fails
            File->>File: Log error and continue startup with loaded configuration
        end
    end
    File-->>Core: Effective configuration
```

The mirror is selected only when the primary is absent, not as a universal corruption-recovery fallback. `ConfigFile::save` requires the primary write but treats mirror failure as best effort. At startup, `load` logs save failure and still returns the effective configuration; runtime `Core::set_config` instead returns primary-save failure without publishing the proposed configuration. Atomic rename is an implementation mechanism, not a guarantee of power-loss durability or multi-file transactional storage.
