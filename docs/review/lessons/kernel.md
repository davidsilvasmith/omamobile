<!-- SPDX-License-Identifier: MIT -->
# Review lessons: Kernel (linux-omamobile) (part 1 of 6)

Part of [the review lessons](../LESSONS.md), which says how they are used and how they grow.

- **L-1583. An irqchip flag in shared GIC code is mapped to phones by who has
  the block and who calls it, before asking for a reference-phone boot.**
  *Why:* kernel #573 is built for every phone, but the Pixels' GICv3 has no
  ITS node, and the only PCI caller needs a device with wake on. *Check:* `git
  grep -l 'arm,gic-v3-its' arch/arm64/boot/dts` and `msi-map` per SoC, then
  `git grep -n enable_irq_wake drivers/pci`. Extends L-206. *From:* kernel
  #573, round 104, 2027-01-02.
- **L-1576. When a contributor suspects one mux write, list every writer of
  that mux on the same path and search mainline for each.** *Why:* kernel #542
  suspected SAFE on unregister, while mainline had just fixed the USB write a
  few lines later. *Check:* `grep -n typec_set_mode
  drivers/usb/typec/ucsi/*.c`, then the file's log in Linus's tree since our
  base. Extends L-79. *From:* kernel #542, round 104, 2027-01-02.
- **L-1575. An optional firmware file added to a shared service's probe is
  tried missing.** *Why:* q6core's probe now fails without the calibration
  file, and all sound goes through that service. *Check:* follow
  `request_firmware()`'s error to the probe's return value. *From:* kernel
  #569, round 104, 2027-01-02.
- **L-1574. In an imported driver, each caller's check is compared with what
  the callee returns on failure.** *Why:* `session_create_v3()` tested for
  NULL where every failure is an `ERR_PTR`, and working calls never showed it.
  *Check:* list the functions that `return ERR_PTR`, then grep their callers
  for `== NULL` and `if (!`. *From:* kernel #569, round 104, 2027-01-02.
- **L-1573. Amplifier limits from a community tree are compared with the
  vendor's device tree.** *Why:* 2600 mA against Google's 1800. *Check:* fetch
  the board's audio dtsi on each Android branch and tabulate every `cirrus,*`
  value. *From:* kernel #568, round 104, 2027-01-02.
- **L-1572. "The other path stays as it was" is checked for device tree
  properties that start to be read.** *Why:* r8q set a property that the old
  driver ignored. *Check:* for each new property read in a shared driver, `git
  grep` it over all board files and overlays. Extends L-849. *From:* kernel
  #568, round 104, 2027-01-02.
- **L-1571. A mainline commit taken as a backport is searched for later fixes
  on the list, not only in mainline.** *Why:* kernel #568 carried f29b683543cc
  exactly, and its fix was posted three weeks later and not merged yet.
  *Check:* search patchwork for the commit's 12-character id and its subject,
  in every state, and look for `Fixes:`. *From:* kernel #568, round 104,
  2027-01-02.
- **L-1570. A sensor mode "rebuilt from another mode" is diffed against that
  mode, and every differing byte is derived.** *Why:* on kernel #549 the 13
  remaining differences could each be computed from binning, crop and timing,
  which shows more than "the flagged values are gone". *Check:* parse both
  tables into address/value maps, print the differences, and write the formula
  beside each. *From:* kernel #549, round 104, 2027-01-02.
- **L-1569. Before asking what a CPU supply driver leaves to the bootloader,
  read the platform's SMP bring-up code.** *Why:* in kernel #564 the missing
  PMIC phase setup looked like a gap until `platsmp.c` turned out to enable
  all phases already. *Check:* `git grep -n 'VCTL\|phase' arch/arm/mach-qcom`.
  *From:* kernel #564, round 104, 2027-01-02.
- **L-1568. `cancel_delayed_work_sync()` is read for the locks its caller
  holds and the locks the work takes.** *Why:* the imported gauge driver waits
  under a mutex for a worker that wants the same mutex. *Check:* for each
  `_sync` cancel, list the callers' locks and the first lock in the worker.
  *From:* kernel #562, round 104, 2027-01-02.
- **L-1567. A driver that writes a table index to a register is compared with
  the vendor's table in order, not only in values.** *Why:* kernel #562's
  termination table held the right eight values, sorted, and so wrote 50 mA
  for 100. *Check:* for each `find_closest()` or index-to-register write,
  print the vendor's array and ours side by side by index. *From:* kernel
  #562, round 104, 2027-01-02.
- **L-1566. A board file that lowers an OPP's `required-opps` is checked
  against the vendor's voltage-corner table for that frequency.** *Why:*
  kernel #561 moved 450 MHz from turbo to nominal-plus to hide a display
  fault, while the vendor's table allows only 400 MHz there. *Check:* read the
  vendor clock driver's fmax table for the SoC (`<corner>, <Hz>` pairs) and
  compare each overridden OPP; if the corner is too low, ask for the OPP to be
  deleted instead. *From:* kernel #561, round 104, 2027-01-02.
- **L-1563. Before a board enables its GPU, every setting above the PLL's
  minimum rate is worked through the clock driver.** *Why:* on the MSM8917
  three settings ask GPLL3 for less than its 700 MHz minimum, and a missing
  post-divider width makes them all run at 700. *Check:* for each setting,
  find its source in the clock's frequency table, compare with the PLL's
  range, and check that the post-divider has a `.width`; ask for `clk_rate`
  from debugfs. *From:* kernel #553, round 104, 2027-01-02.
- **L-1562. A vendor panel sequence is compared across all the vendor's
  release branches before extra writes are questioned.** *Why:* the branch
  named after the phone lacked seven writes that a later branch has. *Check:*
  fetch the panel file from each release branch and diff the sequences.
  *From:* kernel #552, round 104, 2027-01-02.
- **L-1560. A board's LED limit is compared with the vendor's running current,
  not only its maximum.** *Why:* jeter's 200 mA is Motorola's maximum while
  stock runs 120 mA, and our torch tile writes 100 % of the limit. *Check:* in
  the vendor device tree read `qcom,current` beside `qcom,max-current`, and
  find what the torch tile writes. *From:* kernel #551, round 104, 2027-01-02.
- **L-1556. When a probe step turns from "fail" to "warn", check what the
  early return now skips.** *Why:* kernel #545 was asked to warn instead of
  failing. It kept the `return` after the warning, so a failed write to a
  register that doesn't matter would skip the two that do. *Check:* for each
  `dev_warn(); return`, list the writes after it and ask whether any is the
  point of the function. *From:* kernel #545, round 104, 2027-01-02.
- **L-1554. When a board file drops a property, look at what the included file
  then supplies.** *Why:* kernel #507 removed a zero `local-bd-address`, and
  the tablet inherited a fixed address from the common file, the same on every
  unit. *Check:* `git grep -n '<property>' <head> -- <every included .dtsi>`,
  or read the property in the built DTB. *From:* kernel #507, round 104,
  2027-01-02.
- **L-1553. A new binding's compatible is compared with the driver's match
  table and with the board file in the sibling PR.** *Why:* kernel #501's
  binding said `renesas,`, its driver and kernel #507 said `isil,`, and CI was
  green because no board in the PR used the chip. *Check:* `git grep -h
  'compatible = "' <head> -- <driver>` beside the binding's `const`/`enum`,
  and grep the sibling heads' DTS for the part number. *From:* kernel #501,
  round 104, 2027-01-02.
- **L-1552. When one field of a vendor recovery path turns out wrong, compare
  the whole recovery path, object by object.** *Why:* on kernel #487 the
  render target fix was right, and the free-list reset a few functions away
  missed three fields that the vendor clears. *Check:* list every assignment
  the vendor makes per object in its reset functions and find each one in our
  driver by offset, not by name. *From:* kernel #487, round 104, 2027-01-02.
- **L-1551. A sleep test shorter than the board's watchdog timeout does not
  show that the phone can sleep.** *Why:* on kernel #421 both watchdogs kept
  counting in s2idle, and the local kernel had its own watchdog changes.
  *Check:* compare the longest sleep with `timeout-sec` of every enabled
  watchdog node, and ask who stops or feeds them. *From:* kernel #421, round
  104, 2027-01-02.
- **L-1550. A thermal zone on a block that can be powered off is checked for
  what its `get_temp` returns while the block is off.** *Why:* any error other
  than "no reading yet" makes the thermal core disable the zone for good after
  about two minutes of back-off, critical trip included, and a short test
  never shows it. *Check:* read the driver's error returns against
  `thermal_zone_recheck()`, and ask for the zone's `mode` after five idle
  minutes. *From:* kernel #419 and #422 (found by jemmel), round 104,
  2027-01-02.
- **L-1547. A renumbering rule ("old id plus an offset") is checked over the
  whole published list, not over the two ends.** *Why:* on kernel #394 a short
  script compared all 208 command ids and 42 structures in both headers, which
  settled what two spot checks could not. *Check:* parse both headers, apply
  the driver's rule, print every mismatch and every id missing on one side.
  *From:* kernel #394, round 104, 2027-01-02.
- **L-1546. Google's tree can hold two regulator lists for related PMICs; find
  the one the driver uses before calling an index wrong.** *Why:* LDO19M is 28
  in `pmic_service.h`'s "morro" list and 31 in `da9188-regulator.c`; the
  driver's 0x1f is the second and right. The review nearly called it a bug.
  *Check:* follow the index from the regulator's `desc->id` to the request.
  *From:* kernel #397, round 104, 2027-01-02.
- **L-1545. A `Fixes:` tag that names a commit of the same pull request
  dangles after the merge.** *Why:* a rebase merge on GitHub gives every
  commit a new hash. *Check:* `git merge-base --is-ancestor <hash> <base>` for
  every `Fixes:` line; if it fails, fold the fix or drop the line. *From:*
  kernel #392, round 104, 2027-01-02.
- **L-1544. A driver that requests firmware in `phy_power_on()` also does it
  in noirq resume.** *Why:* the firmware cache holds only files that were
  found, so a missing file means a filesystem lookup with the storage
  suspended. *Check:* trace every caller of the function that calls
  `request_firmware()`. *From:* kernel #367, round 104, 2027-01-02.
- **L-1543. In DesignWare PCIe glue, follow the second suspend after a failed
  resume.** *Why:* `dw_pcie_resume_noirq()` tears down on failure but leaves
  `pci->suspended` true, so the next suspend runs `deinit` again and the PHY
  counts go negative. *Check:* does the glue's suspend return early when
  `pci->suspended` is set? *From:* kernel #367, round 104, 2027-01-02.
- **L-1542. Compare register names, not only values, with the vendor's GPL
  header.** *Why:* in kernel #367 every value was right, but nine names were
  invented (an "interrupt enable" was a flush time, `INIT_DONE` was another
  bit), which also showed that no source had been cited. *Check:* look each
  offset up in Google's source and put both names side by side. *From:* kernel
  #367, round 104, 2027-01-02.
- **L-1506. Each mode of a camera sensor driver is compared with the named
  source on its own, and comments are searched for vendor names.** *Why:* this
  driver came from a GPL tree with its authors kept, and only one added mode
  took its values from a vendor's camera package. The credit of the whole file
  hid that. *Check:* `git diff <base>...<head> -- drivers/media/i2c | grep -n
  -i 'camera files\|vendor\|xiaomi\|chromatix\|sensormodule'`, then diff every
  register table against the file at the cited commit and ask for a source for
  each table that isn't there. Extends L-544 and L-1404. *From:* kernel #549,
  round 103, 2027-01-01.
- **L-1505. A camss change is mapped to phones by its operation tables, not by
  its title.** *Why:* a series written for SDM670 changed `camss-vfe.c`, which
  SM8250 and later phones share. *Check:* for each changed function, `git grep
  -n '<function>' <head> -- drivers/media/platform/qcom/camss` for the
  `vfe_hw_ops` that name it, then the `.hw_ops` of each SoC in `camss.c`, and
  ask one owner per group for a run. *From:* kernel #548, round 103,
  2027-01-01.
- **L-1504. When a handler re-registers an object, compare it with the other
  places that register it.** *Why:* the other paths may queue follow-up work
  the new one misses. In #542 the replaced UCSI partner lost its altmodes,
  because only the power-mode and CAM bits queue that scan, and the author's
  own logged change word had neither. *Check:* list every caller of the
  register function and what each does next; decode the logged event bits by
  hand. *From:* kernel #542, round 103, 2027-01-01.
- **L-1503. Before a PR passes on a return value that was ignored, read every
  implementation of that callback.** *Why:* an ignored value can carry a
  deliberate non-zero result. `tcpci_maxim_core.c` returns -1 to skip the
  generic setup, and #525 would have removed the USB-C port on the Pixel 9a at
  every boot, with CI green. *Check:* grep for every assignment of the
  callback, read each return, then list our phones with that driver enabled
  and not blacklisted. *From:* kernel #525, round 103, 2027-01-01.
- **L-1502. A "the module won't load with an unknown parameter" sentence is
  checked in the kernel.** *Why:* `unknown_module_param_cb()` warns and
  returns 0, so the module loads with the option ignored; two people stated
  the opposite on this PR, and for a safety option the real case (running
  without it) is the one to review. *Check:* `git grep -n -A12
  'unknown_module_param_cb' kernel/module/main.c`, then read what the driver
  does with that option at its default. *From:* #1792, round 103, 2027-01-01.
- **L-1501. An interrupt number copied from a binding example is checked
  against the vendor's device tree.** *Why:* the example in
  `qcom,pmi8998-fg.yaml` has 4 where the vendor's `msoc-delta` is 3. The
  vendor driver's enum is only a table index and looks like it confirms 4.
  *Check:* read `interrupt-names` beside `interrupts` in the vendor dtsi, and
  compare with a sibling PMIC on main. *From:* kernel #496 (a near miss here),
  round 102, 2026-12-31.
- **L-1500. A "harmless" probe warning is followed to the code that runs
  because of it.** *Why:* #496's "Failed to get charger supply: -2" switched
  the gauge to a fallback whose sign test is inverted. *Check:* grep the
  driver for the pointer or flag the warning leaves unset, and read every
  branch that tests it. *From:* kernel #496, round 102, 2026-12-31.
- **L-1499. A panel init sequence that matches the vendor's panel file is also
  compared with the board files that include it.** *Why:* #218 equals the
  shared panel `.dtsi` byte for byte, while the production board's
  `dipper-p0.dtsi` overrides `qcom,mdss-dsi-on-command` without nine of its
  commands. *Check:* follow the includes from the production board's dts and
  grep each file for `mdss-dsi-on-command`; the last one wins. *From:* kernel
  #218, round 102, 2026-12-31.
- **L-1498. For a charger that raises a limit, list what the chip does alone
  when the kernel hangs.** *Why:* every clean exit restored the float, while
  probe had turned off the chip's watchdog and charge timer. *Check:* grep the
  probe for the watchdog and timer fields, and add a "kernel hung" row to the
  table of exits. *From:* kernel #267, round 102, 2026-12-31.
- **L-1497. A driver table folded from a vendor's table is compared by script
  with the folding rule written down.** *Why:* a plain diff of k#513's pin
  table showed 106 differing lines, all of them `qup1_se0_l0` against
  `qup1_se0` or `qdss_gpio15` against `qdss_gpio`; with "the new name is a
  prefix of the old one" as the rule, none was left. *Check:* parse both
  tables into cells, state the allowed renames, and list only cells outside
  them. Extends L-1357. *From:* kernel #513, round 102, 2026-12-31.
- **L-1496. A board series is checked against the device's own notes for nodes
  that have only booted badly.** *Why:* the pen node arrived enabled while the
  notes recorded a black screen from the one kernel that had it. *Check:* grep
  `device/<x>/*.md` for each new node's part name and "black screen", "hang"
  or "not established". *From:* kernel #507, round 102, 2026-12-31.
- **L-1495. A driver that serves two buses is built with each bus off and with
  one as a module.** *Why:* the normal configuration has both, so the gate's
  W=1 build passes. *Check:* `scripts/config -d SPI`, then I2C=m with the
  driver built in, and `llvm-nm -u` for symbols that live in a module. *From:*
  kernel #506, round 102, 2026-12-31.
- **L-1494. A quirk set in a shared `case` is checked against every label
  above it.** *Why:* the labels share the code, so the quirk reaches every
  chip listed there. *Check:* list the labels, then `git grep` their
  compatibles in the DTS files and name the phones. *From:* kernel #505, round
  102, 2026-12-31.
- **L-1493. A fix ported from another kernel version is looked up in our
  branch's own log before it is reviewed.** *Why:* the QRTR wait was written
  for a tree without the upstream fix, and the PR's own base already had it.
  *Check:* `git log --oneline <base> -- <dir>` and `git log -S'<the state
  variable>'` for each ported fix. *From:* kernel #505, round 102, 2026-12-31.
- **L-1492. A reserved-memory region added to a shared SoC dtsi is checked for
  overlap on every board that includes it.** *Why:* a disabled remoteproc's
  region still takes effect, and this one covered two Chromebook-class boards'
  video and audio firmware memory; W=1 builds stay silent. *Check:* decompile
  each including board's DTB before and after and compare the `reg` ranges
  under `/reserved-memory` pairwise. *From:* kernel #504, round 102,
  2026-12-31.
- **L-1491. "Ported from the mailing list" is checked by parsing both register
  tables, then reading the posting's ` *From:* ` and sign-offs.** *Why:*
  kernel #503's tables were identical to the 2020 posting, so the provenance
  was clean and the authorship wasn't. *Check:* the patchwork API's `diff` and
  `content` for the named posting. From: kernel #503, round 102, 2026-12-31.
- **L-1490. A register-width fix in a later commit means the earlier one wrote
  neighbouring registers.** *Why:* rebase merges keep both commits, so a
  bisect can land on the bad one. *Check:* compare `val_bits` across the
  commits. *From:* kernel #502, round 102, 2026-12-31.
- **L-1489. A driver described as "telemetry only" is read at every commit,
  not only the head.** *Why:* kernel #502's first commit programmed charge
  limits and enabled charging; the third removed it, and rebase merges keep
  both. *Check:* `git show <each commit>:<driver> | grep -n
  'regmap_\(write\|update\)\|i2c_smbus_write'`. *From:* kernel #502, round
  102, 2026-12-31.
- **L-1488. `GPIOD_ASIS` needs a direction call later.** *Why:* a value set on
  an input returns -EPERM, usually ignored. *Check:* grep the driver for
  `gpiod_direction_`. *From:* kernel #501, round 102, 2026-12-31.
- **L-1487. When a callback starts using driver data, check that the data is
  set before the object that owns the callback is registered.** *Why:* kernel
  #501 changed backlight callbacks from `dsi` to `mipi_dsi_get_drvdata(dsi)`,
  while probe sets it after registering the backlight. *Check:* for each new
  `*_get_drvdata()` in a callback, compare the line of `*_set_drvdata()` with
  the register call. *From:* kernel #501, round 102, 2026-12-31.
- **L-1486. A missing speed-bin entry is a safety question, not only a missing
  feature.** *Why:* `a6xx_set_supported_hw()` falls back to bin 0, whose table
  may allow a higher clock than the part's rating. *Check:* compare the top
  OPP of bin 0 with the vendor's top level for the new fuse. *From:* kernel
  #500, round 102, 2026-12-31.
- **L-1485. When a PR defines firmware structures from a public vendor header,
  compile that header with the vendor's production config and print the
  offsets of every field the driver writes.** *Why:* k#487's sizes and
  `static_assert`s were all consistent with each other, and two rounds passed
  them, while `state` sat 16 bytes from where the firmware reads it. *Check:*
  a small C file with the vendor's include paths and config header that prints
  `offsetof` for each field, compared with the PR's asserts; check the vendor
  tag's version against the one the firmware reports. *From:* kernel #487,
  round 102, 2026-12-31.
- **L-1484. Before reporting that a driver leaves out a mechanism the vendor's
  driver has, find the flag that turns it on for this chip.** *Why:* on kernel
  #401 Google's SPMI driver has a hardware lock and its device tree gives the
  lock's registers, but the flag isn't set for `google,smartdv-spmi`, so
  leaving it out is right; the review nearly asked for it. *Check:* read the
  vendor's match data for the compatible and grep each use of the flag.
  Extends C-1. *From:* kernel #401, round 102, 2026-12-31.
- **L-1483. Before judging a "not in the vendor's published source" statement,
  look in the newest published tree, not the one the author used.** *Why:* on
  kernel #394 the post-quantum load command and Malibu's audio command
  numbers, described as unpublished and partly read from a compiled driver,
  are in the Android 17 QPR2 source. That changes a provenance question into a
  message fix. *Check:* `grep -rni '<the constant>'` over the newest branch
  that carries the SoC, and note the file, line and licence. *From:* kernel
  #394, round 102, 2026-12-31.
- **L-1482. A PCI quirk that removes an ASPM capability is read for what
  `pcie_aspm_cap_init()` then skips.** *Why:* k#510 said nothing changes with
  the policy at `performance`, but the early return also skips the common
  clock setup and its retrain. *Check:* read the function from the first
  `aspm_*_support` test down and list each write it no longer makes, on every
  phone that has the device ID. *From:* kernel #510, round 101, 2026-12-30.
- **L-1481. A status newly accepted as success is checked for every answer
  that carries it.** *Why:* on kernel #514 a Type 2 tag's ACK and NAK both
  arrive with status 0x14, so accepting the status turned a refused write into
  a reported success. *Check:* list the replies that share the status, then
  read the consumer (here neard's `data_write_resp()`) for whether it looks at
  the payload, and look for a sibling stack in the same tree that already
  decides it (`net/nfc/digital_technology.c`). *From:* kernel #514, round 101,
  2026-12-30.
- **L-1480. "Affects every dwc3 host" is narrowed with `dr_mode` per board
  before a phone test is asked for.** *Why:* `git grep dr_mode` showed the
  reference phone is peripheral only, so a 7 Pro test would have proved
  nothing. *Check:* grep the board and SoC files for `dr_mode` and
  `usb-role-switch`, and list who can be a host. *From:* kernel #520, round
  101, 2026-12-30.
- **L-1479. Work moved to a freezable queue is checked against every suspend
  path that cancels it, and the "pending" flag its producer tests.** *Why:*
  `ucsi_suspend()` cancels the work and leaves `EVENT_PENDING` set, so the
  producer never queues again. *Check:* grep for `cancel_work_sync` on the
  moved work and for the `test_and_set_bit` in front of `queue_work`, and find
  who clears the bit when the work never ran. *From:* kernel #519, round 101,
  2026-12-30.
- **L-1478. A shared SoC patch is looked up on patchwork by file and topic
  before it is reviewed as new.** *Why:* two of three commits here had
  mainline equivalents from September with one more line (`use_rpm`) and a
  stricter binding. *Check:* `curl
  'https://patchwork.kernel.org/api/1.3/patches/?project=<list>&q=<words>&order=-date'`
  (the `project` parameter is required), then compare the hunks. *From:*
  kernel #508, #519 and #520, round 101, 2026-12-30.
- **L-1477. A derived board file is diffed for what it dropped, not only for
  what it changed.** *Why:* kernel #509 left out the SD card's two supplies
  that its source board has, and nothing in the message or the checks mentions
  it. *Check:* `diff <source board> <new board> | grep '^<'`, and for each
  dropped supply, pin state or reservation find the reason or ask. *From:*
  kernel #509, round 101, 2026-12-30.
- **L-1476. Before a probe refusal is "fixed", every other driver that matches
  the same compatible is listed.** *Why:* kernel #494 read max17042's -ENODEV
  on `maxim,max77705-battery` as a bug, while it is what lets `simple-mfd-i2c`
  bind the device and create the battery and hwmon children. *Check:* `git
  grep -n '"<compatible>"' -- drivers` for each compatible whose probe result
  changes. With two drivers on one bus, ask which one should own the device
  and what is lost if the other wins. *From:* kernel #494, round 101,
  2026-12-30.
- **L-1475. A new SoC's device tree is compared line by line with what was
  posted upstream, not only with what was merged.** *Why:* kernel #493's pin
  file matched an unmerged 2025 posting. Every gate passed, and upstream's
  tree has no such file to compare with. *Check:* search commits and
  mailing-list archives for the SoC name with "add initial support", fetch the
  patch, and count how many of the PR's non-blank lines are in it. Report the
  count and ask, without assuming how it happened. Extends L-1207. *From:*
  kernel #493, round 101, 2026-12-30.
- **L-1474. A reset added to an init path is checked for every software copy
  of a register it clears.** *Why:* #489 added a soft reset after
  `msm_devfreq_resume()` had saved the busy counter, and the review checked
  only what the reset would wipe in hardware. *Check:* for a new reset, list
  what the resume path reads before it (`gpu_busy`, saved counters, shadow
  registers) and who subtracts or restores it later. *From:* kernel #491 with
  #489, round 101, 2026-12-30.
- **L-1473. A PR that accepts a new chip revision is checked for everything
  the vendor driver does differently on it, not only the values the PR adds.**
  *Why:* #384's three B2 addresses were right, while our driver's
  unconditional errata for older revisions would have run on B2 too; the old
  "unsupported revision" refusal had hidden that. *Check:* `grep -n
  'revid\|REVID' <vendor file>`, and for each branch find the matching code in
  our driver and whether it is conditional. *From:* kernel #384, round 101,
  2026-12-30.
- **L-1472. A "suspended?" check in an interrupt handler is read for whether
  it still answers when runtime PM is disabled.** *Why:*
  `pm_runtime_suspended()` is false whenever `disable_depth` is above 0, which
  is the case in late suspend and after a shutdown callback's
  `pm_runtime_disable()`. *Check:* for each `pm_runtime_suspended()` that
  guards a register access, list the phases it can run in; where runtime PM
  may be off, ask for `pm_runtime_status_suspended()`, and check that the
  status is set active before the interrupt is requested. *From:* kernel #382,
  round 101, 2026-12-30.
- **L-1471. A wait for a device's first frame is checked on the close path
  too.** *Why:* `ndlc_close()` calls `enable()` to reset the chip, so a boot
  wait added for opening also delays every close. *Check:* `git grep -n
  'ops->enable'` for every caller of the function that gains the wait. *From:*
  kernel #381, round 101, 2026-12-30.
- **L-1399. Two devices on one SPI bus with GPIO chip selects are checked
  against what the controller does with its native chip select.** *Why:* on
  `omamobile` the s3c64xx driver drives the native one as well, so a volume or
  limit written to one of k#460's amplifiers would reach both. *Check:* for a
  board with `cs-gpios`, read the host's `set_cs` on the base for GPIO devices,
  and `git merge-base --is-ancestor` each fix the message names. *From:* kernel
  #460, round 98, 2026-12-24.
- **L-1398. When a driver change turns on a firmware handshake offload, read
  what the supplicant does with that flag for every key type, not only the one
  tested.** *Why:* wpa_supplicant 2.11 and 2.12 stop handling handshake frames
  for all key types once the PSK offload is advertised, but hand over the key
  only for PSK and FT-PSK. *Check:* grep `WPA_DRIVER_FLAGS_4WAY_HANDSHAKE_PSK`
  in `wpa_supplicant.c`, and walk PSK, PSK-SHA256, FT-PSK, SAE and Enterprise
  through the driver's connect function. *From:* kernel #471, round 98 (from
  reading the source; not yet confirmed on a phone), 2026-12-24.
- **L-1397. When two PRs add a guard for the same missing state, compare their
  return values, not only the conflict.** *Why:* #464 leaves a bound device
  without driver data and returns 0 from suspend; #390 returns -EBUSY there,
  which would block every suspend. *Check:* `git grep` the guard's condition in
  both heads and walk the state one creates through the other. *From:* kernel
  #464 with #390, round 98, 2026-12-24.
- **L-1396. When a driver asks the firmware again while handling a queued
  event, treat "the answer is about something newer" and "no answer" as
  different cases.** *Why:* #464 treated both as an unknown target and
  disconnected a working link. *Check:* for each event handler with a second
  firmware query, walk two events in a row before the first is handled, and see
  what the second one finds. *From:* kernel #464, round 98, reported by
  Somnius, 2026-12-24.
