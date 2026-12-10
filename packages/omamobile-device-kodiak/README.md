<!-- SPDX-License-Identifier: MIT -->
# omamobile-device-kodiak

Draft first-light userspace device package for the Google Pixel 11 Pro XL
(codename `kodiak`, Tensor G6 / `malibu`), modeled on `omamobile-device-felix`
and `omamobile-device-cheetah`. It hides the Android partitions from desktop
tools, keeps the USB gadget address, gives `pacman` the `[omamobile]`
repository, keeps suspend on `s2idle`, provides the `omamobile.bar` corner
inset, and installs `reboot-to`.

All values come from stock builds `CD1A.260905.001.B1` and
`CP4A.261105.040.D1` (`device/kodiak/NOTES.md`). This package is strictly
scoped to Slot B (`*_b`) and `userdata`: it does not ship `omamobile-bootctl`,
`omamobile-boot-success.service`, or anything that writes `devinfo` or slot
flags, and it does not drive the modem, charger, cameras, audio, or haptics.
Wait to open an upstream PR until `malibu-kodiak.dts` lands in
`linux-omamobile`.

| Path | Installs to | What it does |
| --- | --- | --- |
| `vendor/udev/rules.d/10-omamobile-storage.rules` | `/usr/lib/udev/rules.d` | Hides `sda` and every Android partition except `userdata` from desktop tools. Same bytes as `omamobile-device-cheetah` |
| `vendor/systemd/network/20-usb-gadget.network` | `/usr/lib/systemd/network` | Sets `usb0` to `172.16.42.1/24` as the last gateway (`Metric=2000`). Same bytes as `omamobile-device-husky` |
| `vendor/systemd/logind.conf.d/10-omamobile-power-key.conf` | `/usr/lib/systemd/logind.conf.d` | Keeps a short power press from powering off; long press stays the PMIC reset. Same bytes as `omamobile-device-cheetah` |
| `vendor/systemd/sleep.conf.d/10-omamobile.conf` | `/usr/lib/systemd/sleep.conf.d` | Pins suspend to `s2idle` and disables hibernation (`device/kodiak/SUSPEND-PLAN.md`). Settings match `omamobile-device-cheetah` |
| `vendor/systemd/system.conf.d/10-omamobile-reboot-watchdog.conf` | `/usr/lib/systemd/system.conf.d` | Sets `RebootWatchdogSec=1min` so shutdown hangs reset via the hardware watchdog. Same bytes as `omamobile-device-cheetah` |
| `vendor/NetworkManager/conf.d/10-omamobile-usb.conf` | `/usr/lib/NetworkManager/conf.d` | Keeps NetworkManager off `usb0`. Same bytes as `omamobile-device-husky` |
| `shell/bar-cutout.json` | `/usr/share/omamobile/shell/bar-cutout.json` | Logical px corner insets (`left: 28`, `right: 28`) for `omamobile.bar` on the `1344x2992` rounded `kodiak` panel |
| `firmware-map.conf` | `/usr/share/omamobile/device-kodiak/firmware-map.conf` | Declarative user-extracted firmware map (`vendor/firmware/*` -> `/usr/lib/firmware/updates`, zero blobs shipped) |
| `etc/omamobile-mirrorlist` | `/etc/pacman.d/omamobile-mirrorlist` | `[omamobile]` repository mirrorlist. Same bytes as `omamobile-device-cheetah` |
| `omamobile-device-kodiak.install` | pacman hook | Adds `[omamobile]` ahead of `[omarchy]` once and preserves `local` channel. Same bytes as `omamobile-device-cheetah` |
| `src/reboot-to.c` | `/usr/bin/reboot-to` | Reboot with a bootloader reason (`bootloader`, `recovery`). Same bytes as `omamobile-device-cheetah` |
| `device.conf` | `/usr/share/omamobile/device.conf` | Device descriptor (`DTB_OVERLAYS=""`, Slot B `UFS_RW`), same bytes as `device/kodiak/device.conf` |

`./build [DIR]` compiles `reboot-to`, `./install DESTDIR [DIR]` stages the
package, and `test/all` checks parity with `cheetah`, `husky`, and
`device/kodiak/device.conf`.

Held out of this initial package until their kernel/upstream dependencies land:
- `malibu-kodiak.dtb` board DTS and `omamobile-boot-update` boot-files staging (`DTB_OVERLAYS=""` here; bring-up overlays stay in `device/kodiak/` runbooks, with any modem overlay never default)
- `omamobile-bootctl` / `omamobile-boot-success.service` (no `devinfo` or slot-flag writes)
- Haptics udev/preload policy (held behind `cs40l26-b2` in `linux-omamobile` and upstream `feedbackd` `FF_PERIODIC` support)
- Wi-Fi, Bluetooth `bt_addr`, charger/fuel-gauge guards, AoC audio, cameras, fingerprint, and MediaTek `a900a` modem units
