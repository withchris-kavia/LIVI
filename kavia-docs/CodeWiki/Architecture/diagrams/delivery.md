[CodeWiki](../../index.md) / [Historical / extracted](../../Historical/index.md) / [Architecture](../index.md) / [Diagrams](index.md)

# Build, release, update, and Link boot

[Diagram catalog](index.md) · [Application lifecycle](lifecycle.md) · [Evidence](evidence.md)

## D1 — Build and publication lifecycle

Sources: [E12](evidence.md#e12--build-and-publication). This diagram covers observed workflow orchestration, not an assertion that CI ran for this documentation change.

```mermaid
flowchart TD
    Checks["checks workflow completes successfully on main"] --> Plan["build workflow plans platform matrix"]
    Manual["Manual build workflow with platform choices"] --> Plan
    Plan --> Matrix["Linux x64 / arm64 and macOS arm64 / x64 as selected"]
    Matrix --> Deps["Checkout selected source; prepare platform dependencies and Rust"]
    Deps --> Package["cargo xtask package-linux or package-mac"]
    Package --> Build["Native release binaries; embed version/build metadata"]
    Build --> Assets["Package AppImage or DMG; upload workflow artifacts"]
    Assets --> Nightly{"Manual build and publish_nightly enabled?"}
    Nightly -->|"yes"| Rolling["Collect app assets; optionally fetch Link tool; stage firmware"]
    Rolling --> Prerelease["Replace rolling nightly prerelease"]
    Assets --> Release["Separate manually invoked release workflow"]
    Release --> Pick["Pick supplied build run or latest successful main build"]
    Pick --> Guard["Derive version / source; refuse existing release"]
    Guard --> Collect["Download artifacts; optional Link tool; stage firmware"]
    Collect --> Publish["Create release; draft defaults true"]
```

`build-native` builds media host, helper, core, UI, and on Linux the compositor, then stages executables under `out/bin`. CI uses locked dependency resolution in that build helper. Cross builds add the target as needed.

The automatic build trigger checks the prior checks-workflow conclusion. A supplied release build ID is not independently proven successful by that selection step; do not interpret manual selection as a fresh quality gate. Optional Link-tool download is allowed to fail in the workflows.

The separate macOS candidate-command path uses a verified source identifier, private target directory, allowlisted environment, and locked/offline release build. It does not inherit development controls or assert historical approval.

## D2 — In-app update lifecycle

Sources: [E13](evidence.md#e13--in-app-update). Capitalized phase names here correspond to update phases. Checking latest release metadata is a separate boolean activity, not its own phase.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Idle: Check metadata and select matching platform asset
    Idle --> Download: Download with available URL
    Idle --> Error: Download without usable URL
    Error --> Download: Retry download
    Download --> Download: publish streamed progress
    Download --> Ready: download succeeds
    Download --> Error: download fails or Abort
    Idle --> Error: Abort
    Ready --> Error: Abort removes staged download
    Ready --> Installing: Install command
    Installing --> Relaunching: platform replacement succeeds
    Installing --> Error: replacement fails
    Relaunching --> [*]: core relaunch request
```

The metadata feed can be latest, nightly, or an override. Asset selection matches architecture/platform `.AppImage` or `.dmg`. `Download` is accepted only from `Idle` or `Error`; it uses a temporary file and periodic progress publication. Abort is not limited to an active download: when handled, it cancels any active download, removes any staged file, and reports `Error` with an aborted message. Install runs inline, so this does not imply that Abort interrupts an in-progress platform replacement.

Install is accepted only from `Ready`. Linux stages a replacement `.new`, sets executable permissions, and renames into the AppImage location. macOS mounts the DMG, locates the app, swaps the bundle (with an administrative fallback where needed), and detaches the image. Successful install publishes `Relaunching` and requests core relaunch; the UI-owned macOS status-75 path is in [L3](lifecycle.md#l3--macos--ui-owned-launch-and-relaunch).

No artifact-signature/hash verification is inferred from the inspected update implementation. This is a behavioral description, not a security endorsement or a guarantee against interrupted installation.

## D3 — LIVI Link shared rootfs boot

Sources: [E14](evidence.md#e14--livi-link-rootfs-boot). This starts at the shared rootfs `rcS`; boot ROM, bootloader, initramfs selection, board-specific radio initialization, and firmware flashing internals are outside this view.

```mermaid
sequenceDiagram
    autonumber
    participant Init as Rootfs init
    participant RC as Shared rcS
    participant Board as Board configuration
    participant Config as livid config
    participant Net as Bridge / network services
    participant Aux as LED / MFi services
    participant Radio as livi-radio
    Init->>RC: Execute boot script
    RC->>Board: Source board-specific settings
    RC->>Config: Restore persistent configuration into tmpfs
    RC->>Net: Configure hostname, loopback and br0, attach USB NCM
    RC->>Net: Start DHCP / mDNS network daemon
    RC->>Net: Start HTTP service and shell telnet service
    RC->>Aux: Start LED daemon
    opt Board has MFi I2C configuration
        RC->>Aux: Background wait for I2C node and start MFi bridge if found
    end
    RC->>RC: Clear initramfs bootstate mark once management paths are started
    RC->>Radio: boot
    Note over Radio: Enable Wi-Fi / Bluetooth according to configuration
    RC->>RC: Reduce kernel console logging and finish
```

Host USB and phone WLAN share a layer-2 bridge; `hostapd` attaches the WLAN side. Background service launch does not mean every daemon or radio is healthy. The script exposes management HTTP and a shell telnet listener; this diagram does not imply authentication, encryption, or network isolation. MFi startup retries are bounded to twenty half-second polls. Board-specific implementations remain separate from this common sequence.

## D4 — Update download, replacement, and relaunch sequence

Sources: [E13](evidence.md#e13--in-app-update), [E1–E2](evidence.md#e1--application-orchestration).

```mermaid
sequenceDiagram
    autonumber
    participant UI
    participant Core
    participant Update as Update task
    participant Remote as Release metadata / asset server
    participant Temp as Temporary asset
    participant Platform as Platform installer
    UI->>Core: Update Check action
    Core->>Update: Check
    Update->>Remote: Select feed and fetch metadata
    Remote-->>Update: Release metadata or error
    Update->>Core: Publish checking false and available release / error
    UI->>Core: Update Download action
    Core->>Update: Download
    alt Not Idle or Error
        Update->>Update: Ignore Download command
    else Usable asset URL exists
        Update->>Remote: Stream selected asset
        Update->>Temp: Write asset and report progress through core state
        alt Abort handled or transfer fails
            Update->>Temp: Remove download as applicable
            Update->>Core: Publish Error
        else Transfer completes
            Update->>Core: Publish Ready
            UI->>Core: Update Install action
            Core->>Update: Install
            Update->>Update: Require Ready and staged file
            Update->>Core: Publish Installing
            Update->>Platform: Replace AppImage or mounted-DMG app bundle
            alt Replacement fails
                Platform-->>Update: Error
                Update->>Core: Publish Error
            else Replacement succeeds
                Platform-->>Update: Replacement path
                Update->>Temp: Remove downloaded asset
                Update->>Core: Publish Relaunching and request relaunch
                Core->>Core: Bounded shutdown and platform exit selection
                Note over UI,Core: Normal UI-owned macOS relaunch uses child status 75
            end
        end
    else No usable asset URL
        Update->>Core: Publish Error
    end
```

State publications above reach UI through Hub/IPC, not a new updater transport. The diagram does not imply Abort can preempt inline installation, a failed install rolls back automatically, downloaded assets were cryptographically verified, or replacement implies the next launch succeeds. Use L6 for shutdown bounds and L3 for UI-owned relaunch.
