<!-- SPDX-License-Identifier: MIT -->
# Waydroid, PowerVR GPU, drm_g2d, and AVF/pKVM plan (kodiak / malibu)

Status (2026-12-05): **Read-only Stock D1 PowerVR (`bvnc=70.3.2448.1042`, `dxt-volcanic-mismatch`, `trusty:virtio` `-ENOENT`), `drm_g2d` (`card1` / `card1-Writeback-4`), `/proc/config.gz` (`8` Waydroid kernel gaps), Mesa stack, and AVF/pKVM DT facts hardware-verified; mainline Tier 6 Trusty and pKVM bindings + disabled DTS nodes compiled and schema-verified offline (`status = "disabled"`).** On the Pixel 11 Pro XL (`kodiak`) running Stock `CP4A.261105.040.D1` (`6.12.81-android16-6-gf5369e7496cb-ab16467452-4k`) in RAM-only rescue on Slot B with all `108` UFS nodes `ro=1`, `pvrsrvkm` (`bvnc = 70.3.2448.1042`) fails `tipc_create_channel(gpu_secure)` with `-ENOENT` because `trusty:virtio` is unbound, leaving `/dev/dri/renderD128` absent and selecting Mesa CPU SwiftShader/llvmpipe fallback; `/sys/class/drm/card1` (`drm_g2d`, `google,g2d-drm-device`) exists in sysfs (`card1-Writeback-4`) without a `/dev/dri/card1` devnode; live `/proc/config.gz` lacks `8` required/extended Waydroid kernel flags; and `/sys/firmware/devicetree/base` exposes `avf`, `pkvm_assignable_devices`, `pkvm_smmu_v3_prot_reg@100000000`, `trusty`, and pKVM reserved-memory nodes with `/dev/kvm` absent. Offline on `linux-omamobile` (`malibu-tier6-soc-complete` `a66cbf6b2..c90ea6702`), the Trusty and pKVM bindings, `trusty*.o`, and disabled DTS nodes passed `ARCH=arm64 LLVM=1 W=1`, `dt_binding_check`, `CHECK_DTBS=y W=1`, and `checkpatch.pl --strict --no-tree` (`0` code warnings/errors; pending human DCO `Signed-off-by:`).

Goal, in order of value:

1. **Software-rendered Waydroid / Mesa fallback readiness (`SwiftShader` / `llvmpipe` + `drm_g2d` writeback)**: unblock Waydroid containers on `linux-omamobile` by enabling the `8` missing kernel `CONFIG_*` flags (plus binder/ashmem) while GPU 3D stays on CPU fallback.
2. **Hardware 2D blit / writeback (`drm_g2d` `card1`)**: expose `/dev/dri/card1` cleanly on mainline or evaluate compositor/Waydroid frame-composition acceleration (`18.89x` dirty-rect speedup measured in rescue).
3. **PowerVR DXT GPU (`bvnc = 70.3.2448.1042`) & Trusty `gpu_secure` path**: track upstream Imagination `powervr` DRM + Mesa `pvr` / `zink` gap vs Stock `pvrsrvkm` + `trusty:virtio` dependency.
4. **AVF / pKVM (`avf`, `pkvm_assignable_devices`, `pkvm_smmu_v3_prot_reg@100000000`)**: document live DT/EL2 virtualization topology before any KVM/pKVM guest enablement.

Path abbreviations:

- `D1/` = Stock `CP4A.261105.040.D1` (`6.12.81-android16-6-gf5369e7496cb-ab16467452-4k`) RAM-rescue measurements (`kodiak` Slot B, UFS `ro=1`)
- `B1/` = Stock `CD1A.260905.001.B1` baseline (`device/kodiak/NOTES.md`)
- `L/` = `linux-omamobile` staged topic branches (`malibu-tier6-soc-complete` `a66cbf6b2..c90ea6702`)

---

## 1. Facts with evidence

### 1.1 PowerVR GPU, Trusty `gpu_secure`, and Mesa fallback (`D1/`)

| What | Value | Evidence |
| --- | --- | --- |
| PowerVR BVNC & upstream gap | `pvrsrvkm` targets `bvnc = 70.3.2448.1042` (`rgx.fw.signed.70.3.2448.1042`, Imagination DXT/CXTP architecture), reported as `dxt-volcanic-mismatch`; upstream Linux `powervr` DRM currently supports only older Rogue GPUs (`33.15.11.3`, `36.52.104.182`, `36.53.104.796`) | `D1/c3`, `D1/c4`, `D1/c8` [V] |
| Trusty `gpu_secure` failure | `pvrsrvkm` `tipc_create_channel(gpu_secure)` fails with `-ENOENT` (`errno = 2`) because `trusty:virtio` is unbound in rescue (`trusty_state = "unbound-enoent"`); `/dev/dri/renderD128` is absent (`has_render_node = false`) | `D1/c3`, `D1/c4`, `D1/c7` [V] |
| Live `/run/omarchy-root` Mesa stack | `50_mesa.json` (`libEGL_mesa.so.0`), `panfrost_icd.json` (`libvulkan_panfrost.so`, `1.4.354`), `43` DRI drivers (`swrast_dri.so`, `kms_swrast_dri.so`, `zink_dri.so`), `has_lvp_icd = false`, `has_powervr_icd = false`, `vulkaninfo` / `eglinfo` absent; `kodiak_powervr_probe` selects `cpu_fallback_selected = true` (`cpu_swiftshader_llvmpipe`) | `D1/c3`, `D1/c4`, `D1/c8` [V] |
| Display PRIME limitation | `vs_drm` (`card0`) lacks `dma_buf` `get_sg_table` PRIME support (`-ENOSYS` on cross-device dmabuf import) | `D1/c4` [V] |

### 1.2 `drm_g2d` (`card1`) sysfs and writeback benchmark (`D1/`)

| What | Value | Evidence |
| --- | --- | --- |
| Live DRM cards | `/sys/class/drm/card0` (`vs-drm`, `/dev/dri/card0` present, `1344x2992@120Hz`) and `/sys/class/drm/card1` (`drm_g2d`, `226:1`, `compatible = "google,g2d-drm-device"`, `card1-Writeback-4`, `diagnostic_state = "sysfs_present_devnode_absent"` because `/dev/dri/card1` is absent in static rescue `/dev/dri/`) | `D1/c3`, `D1/c7`, `D1/c8` [V] |
| `kodiak_g2d_trusty bench-blit` (`8` iterations) | Full-frame `9.2174 ms` (`1745.07 MB/s`, `108.49 fps`); dirty-rect `0.4880 ms` (`604.32 MB/s`, `2049.16 fps`); `18.89x` speedup, deterministic checksum `915003136` (`4/4` on-device tests passed) | `D1/c7` [V] |

### 1.3 Verified `/proc/config.gz` Waydroid kernel gaps (`D1/`)

Live Stock-D1 `/proc/config.gz` (`6.12.81`) has `CONFIG_ANDROID_BINDER_IPC=y`, `CONFIG_ANDROID_BINDERFS=y`, `CONFIG_ASHMEM=y`, `CONFIG_PSI=y`, `CONFIG_BRIDGE=y`, `CONFIG_VETH=y`, `CONFIG_OVERLAY_FS=y`, and `CONFIG_NETFILTER_XTABLES=y`, while missing **8** required/extended Waydroid options (`overall_mode = "blocked"`, `kernel_ready = false`, `lxc_hardened = true`, `WaydroidHardeningAuditor` `9` blocking findings):

| Missing/Mismatched Option | Observed in Stock-D1 `6.12.81` | Expected for Waydroid | Evidence |
| --- | --- | --- | --- |
| `CONFIG_NETFILTER_XTABLES_LEGACY` | unset (required) | `y` | `D1/c4`, `D1/c6`, `D1/c8` [V] |
| `CONFIG_CGROUP_DEVICE` | `=n` | `y` | `D1/c4`, `D1/c6`, `D1/c8` [V] |
| `CONFIG_PID_NS` | `=n` | `y` | `D1/c4`, `D1/c6`, `D1/c8` [V] |
| `CONFIG_IPC_NS` | unset | `y` | `D1/c4`, `D1/c6`, `D1/c8` [V] |
| `CONFIG_NF_TABLES` | `=n` (`/usr/sbin/nft -c -f` fails with `netlink: Error: cache initialization failed: Invalid argument`) | `y` or `m` | `D1/c4`, `D1/c6`, `D1/c8` [V] |
| `CONFIG_NF_TABLES_INET` | unset | `y` or `m` | `D1/c4`, `D1/c6`, `D1/c8` [V] |
| `CONFIG_NFT_NAT` | unset | `y` or `m` | `D1/c4`, `D1/c6`, `D1/c8` [V] |
| `CONFIG_NFT_MASQ` | unset | `y` or `m` | `D1/c4`, `D1/c6`, `D1/c8` [V] |

In addition, live `/run/omarchy-root` currently lacks active `/dev/binder*`, `/dev/ashmem`, and the `waydroid` binary (`live_rootfs_waydroid_present = false`).

### 1.4 AVF / pKVM DT and runtime state (`D1/`, `L/`)

| What | Value | Evidence |
| --- | --- | --- |
| Live virtualization runtime | `/dev/kvm` absent (`dev_kvm_present = false`), `/sys/hypervisor` empty; `avf_preflight` reports `AVF preflight BLOCKED: 10/23 passed, 3 warnings, 10 errors` | `D1/c5` [V] |
| Live Stock DT virtualization nodes | `/avf`, `/pkvm_assignable_devices` (`compatible = "pkvm,device-assignment"`), `/pkvm_smmu_v3_prot_reg@100000000` (`compatible = "pkvm,smmu-v3-block-region"`), `/trusty` (`compatible = "android,trusty-smc-v1"`), `/reserved-memory/pkvm_guest_firmware` (`compatible = "linux,pkvm-guest-firmware-memory"`), `/reserved-memory/pkvm_iommu_cma` (`compatible = "pkvm,cma", "shared-dma-pool"`) | `D1/c5`, `D1/c6` [V] |
| Mainline Tier 6 staging | `vendor-prefixes.yaml` (`pkvm`), `linux,pkvm-guest-firmware.yaml`, `pkvm,cma.yaml`, `pkvm,smmu-v3-block-region.yaml`, `pkvm_guest_firmware` (`0x8af00000`) / `pkvm_iommu_cma` reserved-memory + disabled `trusty` and `pkvm_smmu_v3_prot_reg@100000000` in `malibu.dtsi`; `trusty*.o` builds `W=1` clean | `L/malibu-tier6-soc-complete` (`a66cbf6b2`, `c90ea6702`) [V] |

---

## 2. Design and options

1. **Decouple Waydroid bring-up from PowerVR 3D acceleration:**
   - Because PowerVR `70.3.2448.1042` (`dxt-volcanic-mismatch`) has neither upstream `powervr` DRM support nor an active `trusty:virtio` `gpu_secure` channel today, Waydroid on `kodiak` must target CPU Mesa (`SwiftShader` / `llvmpipe`, with `lvp_icd.aarch64.json` / `zink` evaluation only once Vulkan/DRI ICDs are packaged) over mainline `malibu-dc9x00` KMS first.
2. **Close the `8` Waydroid kernel config gaps in `omamobile`'s `linux-omamobile` config:**
   - Ensure `CONFIG_ANDROID_BINDERFS=y`, `CONFIG_ANDROID_BINDER_IPC=y`, `CONFIG_PSI=y`, `CONFIG_BRIDGE=y`, `CONFIG_VETH=y`, `CONFIG_OVERLAY_FS=y`, `CONFIG_CGROUP_DEVICE=y`, `CONFIG_PID_NS=y`, `CONFIG_IPC_NS=y`, `CONFIG_NF_TABLES=y/m`, `CONFIG_NF_TABLES_INET=y/m`, `CONFIG_NFT_NAT=y/m`, `CONFIG_NFT_MASQ=y/m`, and `CONFIG_NETFILTER_XTABLES_LEGACY=y` (where required by legacy `iptables`/`waydroid-net.sh` scripts, or verify `nftables` backend) are present in `kernel/configs/omamobile.config` + `device/kodiak/kernel.config`.
3. **Evaluate `drm_g2d` (`card1`) and `vs-drm` PRIME separately:**
   - `card1` (`google,g2d-drm-device`) provides fast 2D writeback/blit when its devnode is exposed, whereas `vs-drm` (`card0`) lacks `dma_buf` `get_sg_table` in Stock D1. On mainline `malibu-dc9x00`, standard DRM GEM/PRIME DMA-buf support resolves cross-device import cleanly without `vs-drm` hacks.
4. **Stage AVF/pKVM DT nodes `disabled` and preserve `pkvm_guest_firmware` reserved-memory:**
   - Keep `pkvm_guest_firmware@8af00000` and `pkvm_iommu_cma` accurately reserved in `malibu.dtsi` so Linux never allocates EL2/pKVM memory, while keeping `pkvm_smmu_v3_prot_reg@100000000` and `trusty` `status = "disabled"` until EL2/KVM boot state is verified.

---

## 3. What was built (staged offline on `linux-omamobile`)

| Branch / Commit | Subject | Scope |
| --- | --- | --- |
| `malibu-tier6-soc-complete` (`a66cbf6b2`) | `dt-bindings: google: add Malibu Tier 6 thermal, RTC, pKVM, AoC, and LWIS bindings` | `vendor-prefixes.yaml` (`pkvm`), `linux,pkvm-guest-firmware.yaml`, `pkvm,cma.yaml`, `pkvm,smmu-v3-block-region.yaml` |
| `malibu-tier6-soc-complete` (`c90ea6702`) | `arm64: dts: google: add Malibu Tier 6 thermal, ramoops, RTC, Trusty, pKVM, AoC, and LWIS nodes` | `pkvm_guest_firmware`, `pkvm_iommu_cma`, disabled `trusty` (`android,trusty-smc-v1` + `virtio`) and `pkvm_smmu_v3_prot_reg@100000000` in `malibu.dtsi` |

Checks (`malibu-tier6-soc-complete`, offline): `trusty.o`, `trusty-irq.o`, `trusty-log.o`, `trusty-virtio.o`, `trusty-ipc.o`, `dt_binding_check`, `CHECK_DTBS=y W=1 google/malibu-kodiak.dtb`, and `checkpatch.pl --strict --no-tree` passed with `0` code warnings/errors (pending human DCO `Signed-off-by:`).

---

## 4. Risks

- **Memory corruption if `pkvm_guest_firmware` / `gpu_fw` carveouts mismatch ABL:** Under-reserving or overlapping `pkvm_guest_firmware`, `pkvm_iommu_cma`, or `gpu_fw@b9f00000` (`33 MiB` `no-map`) corrupts EL2/GPU firmware memory silently. Keep exact Stock `reserved-memory` boundaries (`kodiak_dts_validator` `reserved_mem_overlap_count = 0`).
- **Missing `trusty:virtio` blocks `pvrsrvkm` `gpu_secure`:** Trying to load `pvrsrvkm` or secure GPU firmware without `trusty:virtio` and `gpu_secure` TIPC causes `-ENOENT` failures or SMC hangs.
- **CPU thermal load under SwiftShader/llvmpipe:** Running full Android UI in Waydroid via CPU SwiftShader/llvmpipe drives high `BIG`/`MID`/`DSU` load; ensure Malibu thermal zones (`19` zones) and fanless throttling are active before long Waydroid sessions.
- **Container network firewall rules (`nft` vs `xtables`):** Missing `CONFIG_NF_TABLES*` or `CONFIG_NETFILTER_XTABLES_LEGACY` breaks Waydroid NAT/bridge isolation (`waydroid-net.sh`) or fails closed (`nft -c -f` `Invalid argument`).

---

## 5. Gated runbook

Ask the human before any flash, reboot, or container/virtualization bring-up step (`AGENTS.md` §1). `PHONELOCK=DENIED` workers must not execute hardware gates.

### Gate W0 — Read-only PowerVR, `drm_g2d`, `/proc/config.gz`, Mesa, and AVF baseline (completed on D1)

- **Commands:** Run `kodiak_powervr_probe`, `kodiak_drm_probe scan`, `kodiak_g2d_trusty probe-g2d`, `kodiak_g2d_trusty probe-trusty`, inspect `/proc/config.gz` Waydroid flags, `/run/omarchy-root` Mesa ICDs/DRI drivers, and `/sys/firmware/devicetree/base/{avf,pkvm_*,trusty}`.
- **Expect/Pass:** `bvnc=70.3.2448.1042` (`dxt-volcanic-mismatch`), `trusty:virtio` `unbound-enoent`, `cpu_fallback_selected=true`, `card0:vs-drm` + `card1:drm_g2d`, exact `8` `/proc/config.gz` gaps recorded, `sda..sde/ro == 1`.
- **Stop if:** Any UFS disk/partition has `ro != 1` or live probe triggers GPU/Trusty hang.
- **Rollback:** None (read-only).
- **Risk:** None.

### Gate W1 — Offline kernel config, schema, and Trusty/pKVM compile check (partially completed)

- **Commands:** Audit `kernel/configs/omamobile.config` + `device/kodiak/kernel.config` against all `8` Waydroid flags (`CONFIG_NETFILTER_XTABLES_LEGACY`, `CONFIG_CGROUP_DEVICE`, `CONFIG_PID_NS`, `CONFIG_IPC_NS`, `CONFIG_NF_TABLES`, `CONFIG_NF_TABLES_INET`, `CONFIG_NFT_NAT`, `CONFIG_NFT_MASQ`) plus `ANDROID_BINDER*`, `PSI`, `BRIDGE`, `VETH`, `OVERLAY_FS`; verify `malibu-tier6-soc-complete` `trusty*.o`, `dt_binding_check`, and `CHECK_DTBS=y W=1 google/malibu-kodiak.dtb`.
- **Expect/Pass:** `0` compiler/schema warnings; `kodiak_dts_validator` reports `reserved_mem_overlap_count = 0`; all `8` Waydroid flags satisfied in mainline Omamobile kernel config.
- **Stop if:** Any `reserved-memory` overlap, missing dependency, or schema failure.
- **Rollback:** Adjust kernel config / DTS before booting.
- **Risk:** None.

### Gate W2 — Mainline Waydroid container smoke with CPU Mesa (`llvmpipe`/`SwiftShader`)

- **Commands:** Boot mainline `linux-omamobile` on Slot B (`ro=1` guard active, `malibu-dc9x00` KMS active), verify `/dev/binder*`, `/dev/binderfs`, `nft -c -f`, `waydroid init`, and `waydroid session start` under CPU Mesa (`LIBGL_ALWAYS_SOFTWARE=1` / `llvmpipe` or `SwiftShader`), monitoring `thermal_zone0..18`.
- **Expect/Pass:** Waydroid LXC namespace/cgroup/nftables setup succeeds cleanly and Android container renders frames to Wayland (`sway`/`Hyprland`) without thermal trip or OOM.
- **Stop if:** LXC/binder kernel oops, `nft` failure, or SoC temperature exceeds passive trip thresholds.
- **Rollback:** `waydroid container stop`; remove test config if needed.
- **Risk:** Low-medium.

### Gate W3 — `drm_g2d` (`card1`) & `trusty:virtio` / AVF exploration

- **Commands:** Behind single-feature bring-up overlays (blacklisted modules, `--watchdog`, `/dev/kmsg` streaming), test `trusty` + `trusty-virtio` SMC probe first, then evaluate `drm_g2d` `/dev/dri/card1` devnode and `/dev/kvm` / pKVM EL2 hypervisor support separately.
- **Expect/Pass:** `trusty:virtio` registers `/dev/trusty-ipc-dev0` without SMC abort; `pkvm_guest_firmware` memory remains untouched; `ro=1` holds.
- **Stop if:** Trusty SMC panic, EL2 hyp abort, or SError.
- **Rollback:** Reboot without overlay (`status = "disabled"`).
- **Risk:** Medium-high.

---

## 6. Results and open questions

### 6.1 Results

- **2026-12-05 (`6.12.81-android16-6-gf5369e7496cb-ab16467452-4k`, Stock D1 RAM-rescue on Kodiak Slot B, `ro=1`):**
  - PowerVR & Mesa: `kodiak_powervr_probe` confirmed `bvnc=70.3.2448.1042` (`dxt-volcanic-mismatch`), `trusty:virtio` `unbound-enoent` (`tipc_create_channel` `errno=2`), `has_render_node=false`, and `cpu_fallback_selected=true`; `/run/omarchy-root` contains `50_mesa.json` (`libEGL_mesa.so.0`), `panfrost_icd.json` (`1.4.354`), and `43` DRI drivers (`swrast_dri.so`, `kms_swrast_dri.so`, `zink_dri.so`), with `lvp_icd` / `powervr_icd` absent.
  - `drm_g2d`: `card0` (`vs-drm`) + `card1` (`drm_g2d`, `google,g2d-drm-device`, `card1-Writeback-4`, `sysfs_present_devnode_absent`); `kodiak_g2d_trusty bench-blit` (`8` iters) measured `9.2174 ms` full-frame (`108.49 fps`) vs `0.4880 ms` dirty-rect (`2049.16 fps`, `18.89x` speedup, checksum `915003136`).
  - Waydroid kernel audit: Stock-D1 `/proc/config.gz` fails `WaydroidHardeningAuditor` with `9` blocking issues matching the `8` missing/unset flags (`CONFIG_NETFILTER_XTABLES_LEGACY`, `CONFIG_CGROUP_DEVICE`, `CONFIG_PID_NS`, `CONFIG_IPC_NS`, `CONFIG_NF_TABLES`, `CONFIG_NF_TABLES_INET`, `CONFIG_NFT_NAT`, `CONFIG_NFT_MASQ`); `/usr/sbin/nft -c -f` fails closed in rescue (`netlink: Error: cache initialization failed: Invalid argument`) while passing in Docker.
  - AVF / pKVM: `/dev/kvm` absent, `/sys/hypervisor` empty, `avf_preflight` `BLOCKED` (`10/23` passed, `3` warnings, `10` errors), and DT nodes `/avf`, `/pkvm_assignable_devices`, `/pkvm_smmu_v3_prot_reg@100000000`, `/trusty`, `/reserved-memory/pkvm_guest_firmware`, and `/reserved-memory/pkvm_iommu_cma` verified live.
- **2026-12-05 (Offline compile & schema check, `malibu-tier6-soc-complete` `a66cbf6b2..c90ea6702`):**
  - `trusty*.o`, `dt_binding_check`, `CHECK_DTBS=y W=1 google/malibu-kodiak.dtb`, and `checkpatch.pl --strict --no-tree` passed with `0` code warnings/errors (human DCO `Signed-off-by:` pending).

### 6.2 Open questions

1. Should `omamobile`'s `linux-omamobile` config enable `CONFIG_NETFILTER_XTABLES_LEGACY=y` alongside `CONFIG_NF_TABLES=y`/`m` or patch `waydroid-net.sh` to use pure `nftables`?
2. Can `mesa` Lavapipe (`lvp_icd.aarch64.json`) + Zink or native Android SwiftShader (`libGLES*_swiftshader.so`) deliver usable Waydroid UI responsiveness on `kodiak`'s 7-core ARMv9 CPU while Imagination DXT (`70.3.2448.1042`) lacks an open upstream `powervr` driver?
3. Does `kodiak`'s ABL hand off Linux at EL2 (allowing mainline KVM / pKVM once `CONFIG_KVM=y` is enabled) or drop to EL1 behind Android hypervisor firmware?
