[CodeWiki](../index.md) / [Historical / extracted](../Historical/index.md) / [Architecture](index.md)

# System and deployment overview

[Architecture index](index.md) · [Diagram catalog](diagrams/index.md) · [Source evidence](diagrams/evidence.md)

Baseline: `32c67f3`. Boxes represent logical modules or named processes; they are not all independent services. Optional and platform-specific paths are labeled.

## A1 — Components and runtime boundaries

Sources: [E1–E4](diagrams/evidence.md#e1--application-orchestration), [E5–E9](diagrams/evidence.md#e5--carplay-bootstrap-and-session), [E10–E11](diagrams/evidence.md#e10--telemetry-and-vehicle-adapters).

```mermaid
flowchart LR
    User["Operator"] --> UI["LIVI UI / Slint"]
    UI <-->|"Same-UID Unix IPC: Hello, actions, state"| Core["livi-core"]
    Core --> Config["ConfigFile / saved state"]
    Core --> Hub["Hub: snapshots, revisions, patches"]
    Hub --> UI
    Core --> Projection["Projection: sessions, front, input, readiness"]
    Projection <--> CP["CarPlay manager / stack"]
    Projection <--> AA["AA manager / driver / protocol"]
    Core --> Helper["livi-helperd: platform transport services"]
    Phone["Phone"] <-->|"Accessory / USB / Bluetooth bootstrap"| Helper
    Phone <-->|"Projection TCP / RTSP and streams"| CP
    Helper <-->|"Local AA control socket"| AA
    Helper -->|"Dedicated AA AV feed"| Media["GstHost / livi-gst-host"]
    CP -->|"Media adapter"| Media
    AA -->|"Media adapter / sink control"| Media
    Projection --> Planes["Main / cluster / camera planes"]
    Planes --> Media
    Planes --> Comp["Compositor control / UI planes"]
    Media --> Output["Display / audio / mic devices"]
    Media -->|"Conditional native route"| View["macOS UI native renderer"]
    View -->|"Owned decode / present feedback"| Projection
    Producer["Telemetry producers"] -->|"HTTP / Socket.IO port 4000"| Telemetry["Telemetry ingestion"]
    GNSS["Linux GNSS"] --> Telemetry
    Telemetry --> Hub
    Hub --> Projection
    Projection --> Adapters["CP / AA vehicle adapters"]
    Core --> Vehicle["Camera / DAB service tasks"]
    Vehicle --> Media
```

`Services::start` composes these paths; availability of the CP listener currently gates composition of **both** protocol managers and Projection. Most arrows represent ongoing asynchronous interactions, not launch order. AA media bypasses Hub state fan-out. Native renderer feedback uses the media path and full ownership checks; the arrow is a logical dependency, not a direct arbitrary UI authorization channel.

The telemetry listener is a separate network surface, not protected by the core socket's peer-UID check. No selected-phone authentication or physical vehicle actuation is inferred from these component connections.

## A2 — Platform deployment and process ownership

Sources: [E1–E2](diagrams/evidence.md#e1--application-orchestration), [E9](diagrams/evidence.md#e9--media-host-and-plane-lifetimes), [E14](diagrams/evidence.md#e14--livi-link-rootfs-boot).

```mermaid
flowchart TB
    subgraph Linux["Linux host — core-owned application"]
        LC["livi-core"] -->|"Supervise if enabled"| LU["LIVI UI"]
        LC -->|"Normal mode helper supervision"| LH["livi-helperd"]
        LC -->|"Optional compositor child"| LComp["livi-compositor"]
        LC -->|"Lazy media host"| LG["livi-gst-host"]
        LU <-->|"Core socket"| LC
    end
    subgraph Mac["Normal macOS app — UI-owned core when newly spawned"]
        MU["LIVI app UI / native view"] -->|"Try existing socket first"| Existing["Pre-existing core, not owned by UI"]
        MU -->|"Otherwise spawn with piped lifeline"| MC["livi-core"]
        MC -->|"Normal mode"| MH["livi-helperd"]
        MC -->|"Lazy legacy media"| MG["livi-gst-host"]
        MC -->|"Separate lazy shared-native media path"| MNG["Native media host process"]
        MNG <-->|"Native plane rendering / feedback"| MU
    end
    subgraph Link["Optional LIVI Link — shared rootfs view"]
        RC["init / rcS"] --> Net["Bridge / DHCP / mDNS"]
        RC --> Mgmt["HTTP / shell telnet"]
        RC --> Aux["LED / optional MFi"]
        RC --> Radio["livi-radio boot"]
    end
    LH -.->|"Optional Link service integration"| Net
    MH -.->|"Optional Link service integration"| Net
```

Normal macOS UI launch reuses a reachable core or owns a newly created child. UI launched by core follows the existing-core path instead. On Linux, UI and compositor can be absent by configuration/resources. Media processes start on demand, not merely because `Services` exists.

The isolated native Bluetooth development mode deliberately changes normal launch/service behavior. It is not interchangeable with the normal macOS shared-native rendering path. Link board bootloader/kernel/initramfs internals, vendor radio stacks, decoder algorithms, and physical output are outside this overview; follow [D3](diagrams/delivery.md#d3--livi-link-shared-rootfs-boot) for the common rootfs sequence.
