<!-- SPDX-License-Identifier: MIT -->
# Phone compatibility research: migration, messaging and Kodiak cellular

Research note — 2026-12-28. Reference material and proposed evaluation, not shipped functionality or a device runbook. No new hardware testing has been performed for this note.

## Kodiak cellular reference material

The Pixel 11 Pro XL (`kodiak`) has experimental GrapheneOS builds, with a December 26, 2026 beta listed on its [release page](https://grapheneos.org/releases). The [FAQ](https://grapheneos.org/faq) identifies the Pixel 11 family as experimental and the [build documentation](https://grapheneos.org/build) names the target. This provides an additional Android-family reference for the device. It does not demonstrate native Linux cellular support or a drop-in radio driver.

Useful source references:

- [Google Android kernel manifests](https://android.googlesource.com/kernel/manifest) and the matching [factory image](https://developers.google.com/android/images).
- [GrapheneOS Pixel kernel source](https://github.com/GrapheneOS/kernel_pixel): check the exact device/build revision and license of each candidate file before adapting any code.
- [AOSP radio interface layer documentation](https://source.android.com/docs/core/connect/ril): understand the boundary between Android telephony, the vendor radio service and the modem.

The important distinction is a functioning Android userspace and vendor stack versus a native Linux host. Consider a read-only comparison of supported source manifests, kernel configuration, device trees, driver interfaces, firmware dependencies, and existing stock modem initialization/registration captures. Determine what is genuinely new compared with work already recorded by the device bring-up owner. Android-specific proprietary HALs and firmware are not a mainline driver implementation. An experimental Android release alone is not evidence of validated voice, SMS, data or emergency calling on native Linux.

Do not flash or boot an alternative image for this research. Follow the repository's [safety rules](../AGENTS.md) and [contribution rules](../CONTRIBUTING.md), preserve stock slot A and calibration/NV data, use existing owner-controlled safety gates, and never commit vendor binaries or identifying data.

## Apple messaging compatibility

OpenBubbles is an open-source client for Apple communication services on non-Apple platforms. Its published implementation differs from a Mac-hosted message relay:

| Approach | Apple hardware dependency | Identity |
| --- | --- | --- |
| Mac-hosted relay (e.g. BlueBubbles) | Mac stays online for message relay | Apple account / identities available to the Mac |
| OpenBubbles with Mac activation | Genuine Mac for initial activation; no ongoing connection to that Mac | Apple account email; cannot register the Android mobile number using the Mac |
| OpenBubbles with iPhone validation | Compatible iPhone or hosted equivalent remains online for validation and registration renewal | Mobile-number registration may be possible; carrier and service reliability vary |

OpenBubbles describes its client as communicating directly with Apple for normal message delivery, with message keys on the client. Its hosted service supplies Apple hardware validation. This is a third-party approach, not an official Apple-supported integration. The service can change, and long-term compatibility, phone-number registration, account behavior and operational costs need evaluation. Do not rely on an unofficial iMessage route as the only messaging path.

Primary references: [OpenBubbles quickstart](https://openbubbles.app/quickstart.html), [registration lifecycle](https://openbubbles.app/docs/renewal.html), [hosted architecture](https://openbubbles.app/docs/openbubbles_hosted.html), [open-source client](https://github.com/OpenBubbles/openbubbles-app), [Rust protocol library](https://github.com/OpenBubbles/rustpush). Verify dependency licenses before any integration.

## Migration should be a product capability

A phone transition should not require the user to rebuild their life manually. Proposed evaluation areas:

- Contacts, conversations/attachments, photos/videos and files: inventory, export/import, reconcile counts and content, document omissions and handle duplicates.
- Photo/video libraries: distinguish locally available files from cloud-only assets and shared albums; preserve dates, metadata and quality where supported. One-time import is not continuous iCloud synchronization.
- App equivalents, accounts and sessions: identify unavailable apps; reauthenticate through normal supported flows and do not imply arbitrary iOS app data can transfer.
- Phone number/eSIM: use the carrier's supported transfer process, with a documented return path. Distinguish cellular service, SMS/RCS and internet-based messaging; confirm each independently.
- Test message continuity, groups, media, delivery and notification reliability, reconnect/reboot behavior, fallback and account recovery using test identities. Evaluate accessibility and user comprehension of a reversible handoff.
- State restrictions on Apple-only hardware/services, banking/work app compatibility and mobile payments honestly. Verify before any compatibility claim.

This note does not authorize account changes, credential handling, live device tests, phone-number transfer, new engineering jobs or upstream submissions. Existing implementation and bring-up owners retain responsibility.
