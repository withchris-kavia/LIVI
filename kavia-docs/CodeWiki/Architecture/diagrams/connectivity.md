[CodeWiki](../../index.md) / [Historical / extracted](../../Historical/index.md) / [Architecture](../index.md) / [Diagrams](index.md)

# Phone connectivity sequences

[Diagram catalog](index.md) · [Application lifecycle](lifecycle.md) · [Evidence](evidence.md)

## C1 — CarPlay accessory bring-up

Sources: [E5](evidence.md#e5--carplay-bootstrap-and-session). Bluetooth, USB discovery, and MFi signing are external/provider boundaries; the accessory runtime supplies the source-visible ordering.

```mermaid
sequenceDiagram
    autonumber
    participant Phone
    participant Helper as Platform helper / accessory runtime
    participant Auth as MFi provider
    participant AP as Live AP / Link configuration
    Phone->>Helper: Accessory transport available
    Helper->>Phone: Accessory identification exchange
    Helper->>Phone: Authentication certificate exchange
    Phone->>Helper: Authentication challenge
    Helper->>Auth: Sign challenge
    Auth-->>Helper: Signature or error
    Helper->>Phone: Authentication result exchange
    opt Wired charging supported
        Helper->>Phone: Charging configuration
    end
    Helper->>Phone: Subscribe to now-playing, navigation, power, cell, calls
    loop Accessory events
        opt Wi-Fi information requested
            Helper->>AP: Read current configuration
            Helper-->>Phone: Wi-Fi information
        end
        opt CarPlay availability event
            alt Wired
                Helper->>Helper: Wait for late link-local/interface up to five seconds
            else Wireless
                Helper->>AP: Wait for AP readiness up to thirty seconds
                Note over Helper,AP: Availability response can still report AP down
            end
            alt Required addressing is available and no cable suppression
                Helper->>Phone: Start CarPlay session with endpoint and public key
            else Prerequisite fails
                Helper->>Helper: Report failed prerequisite or suppress wireless start
            end
        end
    end
```

The requested start does not prove the phone subsequently opens projection. Wireless CP availability depends on helper platform/configuration; Linux requires the explicit wireless CP enable setting. No Wi-Fi credentials or device identities are embedded in these diagrams.

## C2 — CarPlay protocol and teardown

Sources: [E5](evidence.md#e5--carplay-bootstrap-and-session). Endpoint requests are phone-driven; the optional authentication calls below are not a universal mandatory ordering for every phone/version.

```mermaid
sequenceDiagram
    autonumber
    participant Phone
    participant Manager as CP manager
    participant Stack as CP stack / RTSP control
    participant Media as CP media adapter
    participant Projection as Core Projection
    Phone->>Manager: Connect projection TCP endpoint
    Manager->>Stack: Spawn session
    Manager-->>Projection: Spawned
    opt Pair setup / authentication exchange required
        Phone->>Stack: pair-setup / auth-setup
        Stack-->>Phone: Protocol-specific response
    end
    Phone->>Stack: pair-verify exchange
    Stack-->>Phone: Verification response
    Note over Stack: Enable control cipher after response when control keys exist
    Phone->>Stack: SETUP with stream descriptions
    Stack->>Stack: Require pairing shared secret and derive stream keys
    Stack->>Media: Open configured video / audio / mic streams
    opt Main screen successfully opened
        Stack-->>Manager: MainScreenReady
        Manager-->>Projection: Connected once
    end
    Phone->>Stack: RECORD
    Stack->>Stack: Mark live and open iAP relay
    Stack-->>Manager: Active with controller identity
    Note over Manager: Matching controller supersession and wired handover are identity-aware
    loop Live session
        Phone->>Media: Encoded video / audio
        Projection->>Stack: Input / activity / media commands
        Stack-->>Phone: Corresponding protocol requests
    end
    alt Selected stream teardown
        Phone->>Stack: TEARDOWN selected streams
        Stack->>Media: Close selected resources
    else Full teardown / Stop / EOF / error
        Stack->>Media: Close screens, audio and microphone
        Stack->>Stack: Clear timing, keepalive, iAP, relay and event listener
        Stack-->>Manager: Closed
        Manager-->>Projection: Disconnected
    end
```

`MainScreenReady` is setup completion, not proof of display presentation. Silence closure applies when timing history exists and the latest relevant timing/request activity is older than ten seconds; it is not an unconditional timer on every accepted socket.

Cable handover can close matching wireless and retry wired startup (initial 500 ms, then one-second retries, bounded to ten). The manager waits eight seconds for wired CP and can request one USB reset; arrival cancels pending timers.

## C3 — Android Auto wired USB / AOAP

Sources: [E6](evidence.md#e6--android-auto-transports-and-bootstrap).

```mermaid
sequenceDiagram
    autonumber
    participant USB as OS USB hotplug
    participant Watch as AA USB watcher
    participant Phone
    participant Node as Local AA session socket
    participant Core as AA manager / driver
    USB-->>Watch: Initial enumeration or arrival
    Watch->>Watch: Match allowed candidate descriptors
    alt Not already Android accessory mode
        Watch->>Phone: Request 51: accessory protocol
        Phone-->>Watch: Protocol version
        Watch->>Phone: Request 52: six identity strings
        Watch->>Phone: Request 53: start accessory
        Phone-->>USB: Re-enumerate in Google accessory mode
        USB-->>Watch: Accessory arrival
    end
    Watch->>Watch: Wait for core subscriber
    Watch->>Node: Bind local session socket
    Watch-->>Core: aa-session event with USB transport and serial
    Core->>Node: Attach control link
    Watch->>Phone: Run AA session over UsbStream
    Note over Phone,Core: Continue with C5 version, TLS and protocol flow
    alt USB removed
        USB-->>Watch: Device departure
        Watch->>Watch: Cancel active transport
    else Session ends
        Watch->>Phone: Reset accessory where possible
        Note over Watch: Busy reset retries bounded, core-close can park serial until unplug
    end
```

Startup can reset leftover accessory devices. Watcher-level errors retry after five seconds. Physical enumeration and reset success remain OS/hardware outcomes.

## C4 — Wireless Android Auto bootstrap

Sources: [E6](evidence.md#e6--android-auto-transports-and-bootstrap). This is the legacy/helper WPP flow, not an authorization claim about the guarded macOS native path.

```mermaid
sequenceDiagram
    autonumber
    participant Phone
    participant BT as Bluetooth WPP helper
    participant Wired as Wired-device registry
    participant AP as Host AP / Link
    participant TCP as AA TCP listener
    participant Core as AA manager
    BT->>Phone: Wi-Fi version request
    Phone-->>BT: Version response and device identity
    BT->>Wired: Check wired ownership by known identity
    alt Phone already wired
        BT->>BT: Suppress AP offer and return
    else Wireless eligible
        BT->>AP: Obtain live AP endpoint/configuration
        BT->>Phone: Wi-Fi start request with AA endpoint
        Phone->>BT: Wi-Fi information request
        BT-->>Phone: AP information
        opt Ping / connection-status exchange
            Phone->>BT: Ping or status
            BT-->>Phone: Appropriate response
        end
        Phone->>AP: Join Wi-Fi
        Phone->>TCP: Connect AA projection endpoint
        TCP->>TCP: Bind per-session Unix socket
        TCP-->>Core: aa-session event
        Core->>TCP: Attach local control link
        Note over Phone,Core: Continue with C5, TCP acceptance is not TLS readiness
    end
```

Legacy WPP version response has a ten-second bound and subsequent reads a thirty-second inactivity bound. The strict macOS native variant adds a whole-exchange deadline, exact identity policy, bounded body/message counts, ordered validation, and repeated wired-ownership checks. Those checks and TCP ownership context are not proof of cryptographic selected-phone authentication. The public core native connect action remains unavailable.

## C5 — Android Auto protocol, media handoff, and close

Sources: [E7](evidence.md#e7--android-auto-session-and-core-driver).

```mermaid
sequenceDiagram
    autonumber
    participant Phone
    participant Session as Helper-side AA session
    participant Manager as Core AA manager
    participant Driver as AA driver / protocol state machine
    participant Media as GstAaMedia / media host
    participant Projection as Core Projection
    Session-->>Manager: aa-session with local socket and transport
    Manager->>Session: Attach within local-node accept window
    Manager->>Driver: Spawn driver
    Manager-->>Projection: Spawned
    Session->>Phone: Version request
    Phone-->>Session: Version response
    Session->>Phone: TLS handshake exchange
    Phone-->>Session: TLS handshake exchange
    Session-->>Driver: Ready control with mic path
    Driver->>Phone: Protocol setup via helper control link
    Note over Session: Setup inactivity bound is thirty seconds
    Driver-->>Projection: Translated connection and stream events
    Driver->>Media: Prime video and prepare sink
    Media-->>Driver: Feed path and channel configuration
    Driver->>Session: Sink control with feed/channel mapping
    loop Media flow
        Phone->>Session: Encrypted AV
        Session->>Media: Direct decrypted AV feed
        Session-->>Driver: Protocol/control events
        Driver-->>Projection: Metadata / audio / navigation events
    end
    opt Microphone requested and capture opens
        Media-->>Session: Captured mic data via configured path
        Session->>Phone: Encrypted microphone stream
    end
    Projection->>Driver: Close session
    Driver->>Driver: Emit down, reset bridge and release mic/media
    Driver-->>Projection: Disconnected
    Driver->>Session: Request BYEBYE / shutdown
    alt Peer completes goodbye
        Session-->>Driver: Shutdown complete
    else Peer silent
        Driver->>Driver: Bounded goodbye expiry
    end
    Driver->>Session: Close and destroy local link
    Session->>Session: Remove session and microphone socket paths
```

The transport session waits up to ten seconds for local core attachment. Video/audio feeds have bounded backlogs. The driver's down event can precede final transport destruction. An existing test covers unanswered goodbye completing after one second; it is not a global bound for all cleanup.

Helper detach invalidates the attachment epoch and closes associated sessions. Asynchronous attach results are rejected if stale. Legacy same-peer wireless supersession does not supersede wired or native sessions.

## C6 — Guarded native Android Auto presentation readiness

Sources: [E8](evidence.md#e8--native-android-auto-readiness). This is an internal readiness path **only after a qualified native context/session exists**. It does not bypass the public action rejection.

```mermaid
sequenceDiagram
    autonumber
    participant Public as Public core action
    participant Server as Core action handler
    participant Projection
    participant Driver as Qualified native AA session
    participant Plane as Native plane / media host
    participant View as UI native renderer
    Public->>Server: NativeWirelessAaConnect
    Server-->>Public: Unavailable: contracts only
    Note over Driver,View: Separate conditional internal path below, not initiated by rejected action
    Driver-->>Projection: NativeSession with runtime / attempt / generation
    Projection->>Projection: Track TCP milestone and thirty-second deadline
    Driver-->>Projection: Matching TLS milestone
    Driver-->>Projection: MainVideo milestone with valid dimensions
    Projection->>Plane: Prepare owned native player
    Plane->>View: Negotiate capabilities, Create / Route / Active
    View-->>Projection: Feedback via media path with full owner identity
    View-->>Projection: Decoded frame and ready timestamp
    Note over Projection: Decoded alone is not connected or input-ready
    View-->>Projection: Presented frame / visibility epoch / timestamp
    Projection->>Projection: Match owner, active session, visibility, frame and timestamps
    alt All readiness checks pass and main surface visible
        Projection->>Projection: Mark presented / publish Connected
        Projection->>Projection: Permit guarded native input
    else Stale / hidden / invalid feedback
        Projection->>Projection: Reject readiness and cancel native touches when invalidated
    end
    opt Timeout / render failure / cancellation / feedback loss
        Projection->>Driver: Close matching session
        Projection->>Projection: Clear readiness and publish failed/cancelled progress
    end
```

Readiness rejects mismatched ownership, zero/stale visibility epochs, non-finite/non-positive timestamps, stale frames, and presentation without the corresponding pending decode. Cancellation is owner/attempt scoped. Native remote metadata is deliberately not merged into wired/CarPlay identity or used to retain HFP. A hidden or switched-away surface invalidates readiness.

## C7 — Android Auto transport and protocol state boundaries

Sources: [E7](evidence.md#e7--android-auto-session-and-core-driver), [E8](evidence.md#e8--native-android-auto-readiness). The nodes below are the core protocol's `State` variants, not the helper transport's `Phase`.

```mermaid
stateDiagram-v2
    [*] --> Init
    Init --> Auth: local link ready after helper version and TLS
    Auth --> ServiceDiscovery: AUTH_COMPLETE sent
    ServiceDiscovery --> ChannelSetup: SERVICE_DISCOVERY_REQUEST handled and response sent
    ChannelSetup --> ChannelSetup: channel opens and non-main media setup
    ChannelSetup --> Running: main video SETUP sends CONFIG and focus, emits Connected
    Running --> ChannelSetup: renewed service discovery request
    Init --> Closed: close / helper closed / pre-Running watchdog
    ServiceDiscovery --> Closed: close / helper closed / pre-Running watchdog
    ChannelSetup --> Closed: close / helper closed / pre-Running watchdog
    Running --> Closed: close / helper closed / ping timeout / completed shutdown
    Closed --> [*]
```

Milestones must not be collapsed:

1. The helper transport goes through `Version`, `Handshake`, then `Running` after TLS; its `ready` control message makes the core link ready.
2. The core protocol sends `AUTH_COMPLETE`, answers service discovery, handles channel setup, and emits `Connected` on main-video media setup. This does not require a visible presented frame.
3. The guarded native path additionally requires matching context, media ownership, active/visible surface, and correlated decoded/presented feedback before publishing native readiness (C6).

The pre-`Running` protocol watchdog is thirty seconds; the helper's setup inactivity timeout is a separate thirty-second mechanism. Locally requested goodbye schedules a one-second acknowledgement timeout; reply or timeout can finish shutdown. The driver first emits down and releases media, so the user's disconnected state can precede final transport destruction (C5). This diagram summarizes the primary progression and close paths, not every accepted out-of-order protocol message.
