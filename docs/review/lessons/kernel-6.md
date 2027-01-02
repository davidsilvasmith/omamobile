<!-- SPDX-License-Identifier: MIT -->
# Review lessons: Kernel (linux-omamobile) (part 6 of 6)

Part of [the review lessons](../LESSONS.md), which says how they are used and how they grow.

- **L-628. A PMIC register a fix clears at power off is checked for who sets
  it again at boot.** Kernel #233 clears WTSR at power off; our kernel never
  writes it on the S2MPG12, and the value read (0x0f) matches neither stock's
  probe (0x07) nor its restart (0x7f), so the bootloader re-arms it, and if it
  doesn't, a manual reset turns cold and pstore is lost. *Check:* `git grep`
  the register in the driver for every writer, decode the read value against
  the vendor's probe and restart values, and ask for one read after a cold
  boot. Extends L-213 and L-437. *From:* kernel #233, round 46, 2026-11-09.
- **L-629. A stopgap that publishes a sensor's fallback state publishes only
  the values the fallback gets right.** Kernel #234 accepted a MAX77779 with no
  model and, with it, five capacity and time values scaled by the default
  8.5 Ah for a 5 Ah pack. *Check:* for each property a relaxed readiness check
  now publishes, ask whether it depends on what's missing (the model, a
  calibration), and ask for `-ENODATA` for those. Extends L-99 and L-161.
  *From:* kernel #234, round 46, 2026-11-09.
- **L-630. A "logging only" change to a retry path is re-counted against the
  base's current retry count.** Kernel #223 was written against a driver that
  tried the model load once; the release kernel now tries 8 times with 3 inner
  retries per loop, so its two messages can print up to 48 times. *Check:* for
  a new message in a loop, find every loop that reaches it on today's base
  (`git log -L :<function>:<file>` on the callers) and give the worst-case
  count. Extends L-29. *From:* kernel #223 with `28bab7f602ca`, round 46,
  2026-11-09.
