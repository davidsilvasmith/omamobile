<!-- SPDX-License-Identifier: MIT -->
# Audio and haptics plan: AoC DSP, da21000.i3c amps, cs40l27b haptics, PipeWire, and HFP SCO (kodiak / malibu)

Status (2026-12-05): **Read-only Stock D1 I3C (`15-0048`/`15-0049` `tas25xx` + `15-0034` `aw88083`), haptics (`cs40l27b@43`), Bluetooth (`hci0`), rescue ALSA (`sound_card_count=0`), and PipeWire `1.6.11` / `audio_gate_rs` runtime facts hardware-verified; mainline Tier 5/6 audio, haptics, and AoC bindings + disabled DTS nodes compiled and schema-verified offline (`status = "disabled"`).** On the Pixel 11 Pro XL (`kodiak`) running Stock `CP4A.261105.040.D1` (`6.12.81-android16-6-gf5369e7496cb-ab16467452-4k`) in RAM-only rescue on Slot B (`ro=1`), `da21000.i3c-master` (`dw-i3c-master`) hosts bound `ti,tas25xx` amps (`15-0048` and `15-0049`, `/dev/tas_audio_dev`) alongside unbound `awinic,aw882xx_smartpa` (`15-0034`, `aw88083@34`), while `3a1cd000.i2c` hosts `cirrus,cs40l27b` (`8-0043` -> `/dev/input/event2` `cs40l26_input`). `/proc/asound/cards` is empty (`sound_card_count=0`) because the AoC ALSA card is unbound in rescue, while `/run/omarchy-root` runs PipeWire `1.6.11` with `effect_input.omamobile_speaker_loudness`. Offline on `linux-omamobile` (`malibu-tier5-peripherals` `d957bc81f` and `malibu-tier6-soc-complete` `ecd63410b..c90ea6702`), `dw-i3c-master.o`, `aw88081.o`, `tas2781-i2c.o`, `cs40l26-vibra.o`, reconciled YAML bindings, and disabled DTS nodes passed `ARCH=arm64 LLVM=1 W=1`, `dt_binding_check`, `CHECK_DTBS=y W=1`, and `checkpatch.pl --strict --no-tree` (`0` code warnings/errors; pending human DCO `Signed-off-by:`).

Goal, in order of value:

1. **Haptics (`cs40l27b@43` on `3a1cd000.i2c`)**: independent of AoC and already matched in `malibu-tier6-soc-complete` (`cs40l26-vibra.c` `cirrus,cs40l27b`).
2. **Bluetooth A2DP & HFP SCO planning (`hci0` on `da24000.uart`)**: A2DP over HCI ACL works without AoC once Bluetooth is up; HFP/HSP SCO routing must choose between AoC BT PCM or HCI transport.
3. **Speaker amplifiers on `da21000.i3c` (`tas25xx` `@48`/`@49` + `aw88083` `@34`)**: read-only ID/probing and I3C binding before AoC audio.
4. **AoC DSP (`google,aoc`) + Trusty bring-up -> ALSA sound card -> PipeWire `1.6.11` filter-chain/speaker-EQ and `audio_gate_rs`**.

Path abbreviations:

- `D1/` = Stock `CP4A.261105.040.D1` (`6.12.81-android16-6-gf5369e7496cb-ab16467452-4k`) RAM-rescue measurements (`kodiak` Slot B, UFS `ro=1`)
- `B1/` = Stock `CD1A.260905.001.B1` baseline (`device/kodiak/NOTES.md`)
- `L/` = `linux-omamobile` staged topic branches (`malibu-tier5-peripherals` `d6442bee8..d957bc81f`, `malibu-tier6-soc-complete` `ecd63410b..c90ea6702`)

---

## 1. Facts with evidence

### 1.1 AoC DSP and Trusty dependency (`D1/`, `B1/`, `L/`)

| What | Value | Evidence |
| --- | --- | --- |
| AoC DT & module state in rescue | `google,aoc` present in Stock DT; `aoc_core` module loaded (`aoc_core_loaded = true`); `kodiak_wifi_guard check-aoc` passes `6/6` safe params; `da9188-rtc` (`rtc0`) and `cpm_irq` present | `B1/NOTES.md`, `D1/c3`, `D1/c4` [V] |
| Trusty state in rescue | Live DT `/trusty` (`compatible = "android,trusty-smc-v1"`, `8` child nodes); `trusty:virtio` unbound (`-ENOENT`) in rescue | `D1/c3`, `D1/c5`, `D1/c6` [V] |
| Rescue ALSA sound card state | `/proc/asound/cards` has `0` cards (`sound_card_count = 0`, `aoc_card_present = false`, `rescue_alsa_unbound`); `kodiak_aoc_audio_guard --require-sysfs 1` fails closed (`EXIT=1`) | `D1/c3`, `D1/c4` [V] |
| Mainline AoC staging | `google,malibu-aoc.yaml` + disabled `aoc@a800000` + disabled `trusty` in `malibu.dtsi`; schema and DTB clean | `L/malibu-tier6-soc-complete` (`a66cbf6b2`, `c90ea6702`) [V] |

### 1.2 `da21000.i3c` smart amplifiers (`D1/`, `L/`)

| What | Value | Evidence |
| --- | --- | --- |
| I3C master controller | `/sys/devices/platform/da21000.i3c-master` (`compatible = "snps,dw-i3c-master-1.00a"`, driver `dw-i3c-master`, `status = "ok"` -> `i3c-10` / `i2c-15`) | `D1/c5`, `D1/c6` [V] |
| Top speaker amp (`15-0048`) | `tas25xx@48`, `compatible = "ti,tas25xx"`, `status = "ok"`, bound to `tas25xx` (`top_present = true`, `top_bound = true`, `revid = -1` in rescue) | `D1/c5`, `D1/c6` [V] |
| Bottom speaker amp (`15-0049`) | `tas25xx_r@49`, `compatible = "ti,tas25xx"`, `status = "ok"`, bound to `tas25xx` (`bottom_present = true`, `bottom_bound = true`, `revid = -1` in rescue) | `D1/c5`, `D1/c6` [V] |
| Co-resident Awinic amp (`15-0034`) | `aw88083@34`, `compatible = "awinic,aw882xx_smartpa"`, `status = "okay"`, `driver = unbound` in rescue (`aw88083_present = true`, `aw88083_bound = false`) | `D1/c5`, `D1/c6` [V] |
| Module & char device in rescue | `snd_soc_tas25xx` loaded (`module_loaded = true`), `/dev/tas_audio_dev` present (`dev_node_present = true`), `sound_card_count = 0` (`diagnostic_state = "rescue_i3c_bound_alsa_unbound_aw88083_copresent"`) | `D1/c6` (`kodiak_tas25xx_guard`) [V] |
| Mainline I3C amp staging | Reconciled `ti,tas25xx.yaml` and `awinic,aw882xx-smartpa.yaml` (`awinic,aw882xx_smartpa`); disabled `aw88083@34`, `tas25xx@48`, `tas25xx_r@49` in `malibu-kodiak.dts`; `dw-i3c-master.o`, `aw88081.o`, `tas2781-i2c.o` build `W=1` clean | `L/malibu-tier5-peripherals`, `L/malibu-tier6-soc-complete` (`ecd63410b`, `bebff5b2a`) [V] |

### 1.3 `cs40l27b` haptics on `3a1cd000.i2c` (`D1/`, `L/`)

| What | Value | Evidence |
| --- | --- | --- |
| Live DT node (`i2c@3a1cd000`, `i2c-8`) | `cs40l27b@43` (`compatible = "cirrus,cs40l27b"`, `status = "okay"`), child `cs40l26_codec@snd` (`cs40l26-codec`) | `D1/c5`, `D1/c6` [V] |
| Live evdev / FF device | `/dev/input/event2` (`cs40l26_input`, Product `0xa270`, Version `0x00b2`, `/devices/platform/3a1cd000.i2c/i2c-8/8-0043/input/input2`, `EV = 200001`, `FF = 124020000 0`) | `D1/c3` [V] |
| Mainline haptics reconciliation | `cirrus,cs40l26.yaml` (`cirrus,cs40l27b`), `cs40l26-vibra.c` OF match (`0b20b260a`), disabled `cs40l27b@43` in `malibu-kodiak.dts`, compiled `W=1` clean | `L/malibu-tier6-soc-complete` (`ecd63410b`, `0b20b260a`, `bebff5b2a`) [V] |

### 1.4 PipeWire `1.6.11`, speaker-EQ, `audio_gate_rs`, and Bluetooth HFP SCO (`D1/`)

| What | Value | Evidence |
| --- | --- | --- |
| PipeWire runtime in `/run/omarchy-root` | PipeWire `1.6.11` (`PulseAudio (on PipeWire 1.6.11)` `15.0.0`, `float32le 2ch 48000Hz`) + WirePlumber active; `5` nodes active | `D1/c3`, `D1/c4` [V] |
| Filter-chain / speaker-EQ drop-in | `effect_input.omamobile_speaker_loudness` active (`omamobile.speaker-eq = "package"`, `/usr/share/pipewire/pipewire.conf.d/60-omamobile-speaker-loudness.conf`); `libpipewire-module-filter-chain.so` and `libpipewire-module-loopback.so` present | `D1/c3`, `D1/c4` [V] |
| Rescue source state | `pactl get-source-mute @DEFAULT_SOURCE@` returns `No such entity` (`alsa_devices_count = 0`) until an ALSA capture/AoC card binds | `D1/c4` [V] |
| Native ARM64 `audio_gate_rs` AEC | Verified on Kodiak ARM64 (`16 kHz` mono, 256-tap NLMS AEC, zeroized on exit): WAV `p50 2.394 ms` (`mean_erle_db = 59.483 dB`), JSON-IPC `p50 541.00 us` (`0` leaked bytes) | `D1/c1`, `D1/c3` [V] |
| Bluetooth `hci0` & HFP SCO | `hci0` bound via `da24000.uart/tty/ttyS1` (`BlueZ 5.88`, flags `powered ssp br/edr le secure-conn cis-central cis-peripheral iso-broadcaster sync-receiver`); A2DP runs over HCI ACL without AoC, whereas HFP SCO voice requires either AoC BT PCM routing or switching controller SCO routing to HCI transport | `D1/c3` [V], `cheetah/AUDIO-PLAN.md` [I] |

---

## 2. Design and options

1. **Bring up `cs40l27b@43` haptics first (no AoC dependency):**
   - `cs40l26-vibra.c` + `cirrus,cs40l27b` (`0b20b260a`) runs directly on `3a1cd000.i2c` without AoC or Trusty, giving an immediate non-audio validation of `3a1cd000.i2c` and FF rumble (`FF_PERIODIC`/`FF_RUMBLE`). Note `cs40l26_codec@snd` stays disabled until AoC/ASoC TDM is active.
2. **Probe `da21000.i3c` (`tas25xx@48`/`@49` + `aw88083@34`) read-only before AoC audio:**
   - Verify `dw-i3c-master` enumerates `0x48`, `0x49`, and `0x34` cleanly and reads chip IDs without touching AoC or driving speaker protection blindly. Clarify the exact role of `aw88083@34` alongside dual `ti,tas25xx` (`@48`/`@49`) (e.g., receiver/boost/ancillary amp vs variant SKU) before binding ASoC codecs.
3. **Separate AoC ALSA bring-up from PipeWire filter-chain/speaker-EQ:**
   - Keep `kodiak_aoc_audio_guard --require-sysfs 1` fail-closed while `sound_card_count=0`, so rescue sessions keep `audio_gate_rs` + PipeWire `1.6.11` software filter-chain cleanly isolated without crashing `wireplumber` or masking unbound ALSA capture (`No such entity`). Once AoC + Trusty boot `aoc_alsa`, tune `60-omamobile-speaker-loudness.conf` against measured speaker protection (`tas25xx` / `aw88083`) and factory calibration (`persist`) without ever mounting `persist` read-write.
4. **Bluetooth A2DP before HFP SCO:**
   - Verify Bluetooth A2DP over `da24000.uart` (`hci0`) first (pure HCI ACL, no AoC needed); then test controller SCO-over-HCI vs AoC BT PCM for HFP calls.

---

## 3. What was built (staged offline on `linux-omamobile`)

| Branch / Commit | Subject | Scope |
| --- | --- | --- |
| `malibu-tier5-peripherals` (`e244b36fa`, `86815c1fc`, `ca9bae3a3`, `d957bc81f`) | Tier 5 bus, audio, and haptics bindings + disabled DTS nodes | `aoss_pg_i3c0`, `lsioe_i2c0`, `ti,tas25xx.yaml`, `cirrus,cs40l26a` (`0x43`), `ti,tas25xx` (`0x48`/`0x49`), `brcm,bcm4390-bt` |
| `malibu-tier6-soc-complete` (`ecd63410b`) | `dt-bindings: peripherals: reconcile Malibu Tier 5 audio, haptic, NFC, and modem bindings` | Reconciled `cirrus,cs40l26.yaml` (`cirrus,cs40l27b`) and `awinic,aw882xx-smartpa.yaml` (`awinic,aw882xx_smartpa`) |
| `malibu-tier6-soc-complete` (`a66cbf6b2`, `0b20b260a`, `bebff5b2a`, `c90ea6702`) | `input: cs40l26-vibra: match cirrus,cs40l27b compatible`; AoC binding & reconciled disabled DTS | `cs40l26-vibra.c` (`cirrus,cs40l27b`), `google,malibu-aoc.yaml`, disabled `aw88083@34`/`tas25xx@48`/`tas25xx_r@49`/`cs40l27b@43`/`aoc@a800000`/`trusty` |

Checks (`malibu-tier6-soc-complete`, offline): `dw-i3c-master.o`, `aw88081.o`, `tas2781-i2c.o`, `cs40l26-vibra.o`, `trusty*.o`, `dt_binding_check`, `CHECK_DTBS=y W=1 google/malibu-kodiak.dtb`, and `checkpatch.pl --strict --no-tree` all passed with `0` code warnings/errors (pending human DCO `Signed-off-by:`).

---

## 4. Risks

- **Speaker damage without protection / calibration:** Driving `tas25xx` or `aw88083` at full gain without speaker protection DSP tuning or factory `persist` calibration risks speaker thermal/excursion damage. Start muted / -20 dBFS and respect `persist` read-only (`debugfs` or `ro=1` copy only).
- **AoC reset / SError & `rmmod` shutdown hang:** Reading AoC registers while AoC is in reset aborts the SoC (SError). As seen on `cheetah`, unloading AoC modules during bring-up can oops the deferred-probe worker and hang shutdown — reboot rather than `rmmod` if AoC probe fails.
- **Unexpected physical vibration / audio:** Announce haptics (`cs40l27b`) and speaker tests to the human holding/monitoring the phone (`AGENTS.md` §1).
- **Capture privacy & UFS `ro=1`:** Keep `audio_gate_rs` fail-closed (`HARD_MUTED` / `zeroized_on_exit`) and keep all UFS partitions `ro=1`.

---

## 5. Gated runbook

Ask the human before any flash, reboot, haptic buzz, or speaker tone (`AGENTS.md` §1). `PHONELOCK=DENIED` workers must not execute hardware gates.

### Gate A0 — Read-only I3C, haptics, AoC, PipeWire, and `ro=1` baseline (completed on D1)

- **Commands:** Run `kodiak_tas25xx_guard --probe-sysfs /sys --dev-node /dev/tas_audio_dev --json`, `kodiak_aoc_audio_guard --sysfs-root /sys --require-sysfs 0 --json`, read `/proc/asound/cards`, `/dev/input/event2`, `pw-cli ls Node`, and `/sys/block/sd*/ro`.
- **Expect/Pass:** `15-0048`/`15-0049` (`ti,tas25xx`) and `15-0034` (`aw88083`, unbound) present on `da21000.i3c`, `cs40l27b@43` at `event2`, `sound_card_count=0`, PipeWire `1.6.11` exposes `effect_input.omamobile_speaker_loudness`, `ro=1` across all 108 UFS nodes.
- **Stop if:** Any UFS node is not `ro=1`, or I3C/I2C bus errors appear in `dmesg`.
- **Rollback:** None (read-only).
- **Risk:** None.

### Gate A1 — Offline compile & DT schema check (completed)

- **Commands:** Build `malibu-tier6-soc-complete` (`ARCH=arm64 LLVM=1 W=1`) with `dw-i3c-master.o`, `aw88081.o`, `tas2781-i2c.o`, `cs40l26-vibra.o`, `trusty*.o`, `dt_binding_check`, and `CHECK_DTBS=y W=1 google/malibu-kodiak.dtb`.
- **Expect/Pass:** `0` errors and `0` warnings; all new audio/haptics/AoC nodes stay `status = "disabled"`.
- **Stop if:** Any `W=1` warning or DT schema failure.
- **Rollback:** Fix branch commit before hardware testing.
- **Risk:** None.

### Gate A2 — `cs40l27b@43` haptics bring-up on `3a1cd000.i2c` (announce to human)

- **Commands:** RAM-boot Slot B with an overlay enabling `3a1cd000.i2c` and `cs40l27b@43` (`cs40l26_vibra` blacklisted at boot); stream `/dev/kmsg`, `modprobe cs40l26_vibra`, check `/dev/input/event*` FF capabilities, and run a brief low-amplitude FF rumble test.
- **Expect/Pass:** `cs40l26-vibra` probes `cirrus,cs40l27b` (`0x43`) without I2C timeouts, registers FF input device, and produces clean short buzz.
- **Stop if:** I2C write failure, firmware load timeout, or continuous vibration.
- **Rollback:** Reboot without overlay (`status = "disabled"`).
- **Risk:** Low-medium (physical vibration; announce first).

### Gate A3 — `da21000.i3c` (`tas25xx@48`/`@49` + `aw88083@34`) read-only ID & Bluetooth A2DP

- **Commands:** Enable `da21000.i3c` and `tas25xx`/`aw88083` nodes via overlay (codec drivers blacklisted at boot); `modprobe dw-i3c-master`, verify I3C/I2C target enumeration (`0x48`, `0x49`, `0x34`) and read chip revision IDs read-only; separately test Bluetooth `hci0` A2DP sink playback via PipeWire.
- **Expect/Pass:** `dw-i3c-master` enumerates all three targets cleanly without bus stalls; BlueZ + PipeWire play A2DP audio.
- **Stop if:** `dw-i3c` `-ECANCELED` storm, I3C bus hang, or kernel oops.
- **Rollback:** Reboot without overlay.
- **Risk:** Medium.

### Gate A4 — AoC + Trusty -> `aoc_alsa` sound card & HFP SCO routing (announce to human)

- **Commands:** Once Trusty + AoC firmware authentication/mailbox drivers are staged on mainline (`status = "disabled"` -> overlay, blacklisted at boot), stream `/dev/kmsg`, load AoC, verify `/proc/asound/cards` shows `sound_card_count >= 1`, test -20 dBFS speaker tone through `60-omamobile-speaker-loudness.conf` + `audio_gate_rs` capture gate, and test HFP SCO (HCI transport vs AoC BT PCM).
- **Expect/Pass:** AoC boots without SError, ALSA playback/capture PCMs register, `pactl get-source-mute @DEFAULT_SOURCE@` succeeds, speaker-EQ and `audio_gate_rs` run cleanly, HFP call audio routes both ways.
- **Stop if:** AoC boot timeout, SError, speaker distortion/overcurrent, or shutdown hang (do not `rmmod` AoC; reboot cleanly).
- **Rollback:** Reboot without overlay.
- **Risk:** Medium-high.

---

## 6. Results and open questions

### 6.1 Results

- **2026-12-05 (`6.12.81-android16-6-gf5369e7496cb-ab16467452-4k`, Stock D1 RAM-rescue on Kodiak Slot B, `ro=1`):**
  - `kodiak_tas25xx_guard`: `5/5` ARM64 test suites passed on device; `--probe-sysfs /sys --dev-node /dev/tas_audio_dev` returned `guard_passed=true`, `rescue_alsa_unbound=true`, `diagnostic_state="rescue_i3c_bound_alsa_unbound_aw88083_copresent"` (`15-0048`/`15-0049` `ti,tas25xx` bound, `15-0034` `aw88083` `awinic,aw882xx_smartpa` unbound, `/dev/tas_audio_dev` present, `sound_card_count=0`).
  - `kodiak_aoc_audio_guard`: `EXIT=0` (`--require-sysfs 0`), `EXIT=1` (`--require-sysfs 1` fail-closed on `sound_card_count=0`), confirming `aoc_core_loaded=true`, `da9188_rtc=true`, `cpm_irq=true`.
  - Haptics (`3a1cd000.i2c` `cs40l27b@43`): `/dev/input/event2` (`cs40l26_input`, `0xa270` v`0x00b2`, `FF=124020000 0`).
  - PipeWire `1.6.11` & `audio_gate_rs`: `effect_input.omamobile_speaker_loudness` (`60-omamobile-speaker-loudness.conf`) active; `audio_gate_rs` WAV (`p50 2.394 ms`, `mean_erle_db=59.483 dB`) and JSON-IPC (`p50 541.00 us`, `0` leaked bytes) verified natively on Kodiak ARM64.
  - Bluetooth `hci0`: live via `da24000.uart/tty/ttyS1` (`BlueZ 5.88`).
- **2026-12-05 (Offline compile & schema check, `malibu-tier6-soc-complete` `ecd63410b..c90ea6702`):**
  - `dw-i3c-master.o`, `aw88081.o`, `tas2781-i2c.o`, `cs40l26-vibra.o`, `trusty*.o`, `dt_binding_check`, `CHECK_DTBS=y W=1 google/malibu-kodiak.dtb`, and `checkpatch.pl --strict --no-tree` all passed with `0` code warnings/errors (human DCO `Signed-off-by:` pending).

### 6.2 Open questions

1. What role does `aw88083@34` (`awinic,aw882xx_smartpa`) play alongside dual `ti,tas25xx` (`15-0048`, `15-0049`) on `da21000.i3c` (e.g., earpiece/boost/ancillary amp vs board-variant node), and which `ti,tas25xx` vs `tas2781-i2c` / `aw88081` driver path binds each cleanly?
2. Which exact `persist` calibration path and `60-omamobile-speaker-loudness.conf` filter-chain tuning apply to `kodiak`'s speaker pair once `aoc_alsa` exposes PCM devices?
3. Does `kodiak`'s `hci0` (`da24000.uart` / BCM4390) support HCI-transport SCO routing cleanly under PipeWire/BlueZ, or must HFP/HSP use AoC `BT_RX`/`BT_TX` PCM?
