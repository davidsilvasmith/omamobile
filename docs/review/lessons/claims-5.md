<!-- SPDX-License-Identifier: MIT -->
# Review lessons: Claims and evidence (part 5 of 5)

Part of [the review lessons](../LESSONS.md), which says how they are used and how they grow.

- **L-593. A negative record that drops earlier positive facts is diffed
  against the contributor's earlier versions.** Asked to "record what
  happened", #330 rewrote a section as "not established", dropping a verified
  15-partition compare and the NV `ro=1` observations its first version had.
  *Check:* `git show <first version>:device/<x>/STATE.md` (or the old NOTES)
  for every fact the new paragraph calls unknown, and hand back the ones they
  already had (here the `backup-stock` list answered "is `logdump` backed
  up"). Extends L-198 and L-313. *From:* #330, round 45, 2026-11-08.
- **L-594. A PR description's "retaining … sign-offs" is checked per commit.**
  Kernel #219 and #220 both claimed it, and neither held. *Check:* `git log
  --format='%an%n%(trailers:key=Signed-off-by)'` over the PR's commits against
  the upstream originals. Extends L-29 and L-216. *From:* kernel #219 and
  #220, round 45, 2026-11-08.
- **L-595. A fix for a host-side prompt is tested on that host.** #510 was
  tested from a Linux laptop for a macOS "Allow accessories" prompt, and it
  keeps the random first enumeration the prompt may key on. *Check:* ask for a
  run on the reporter's OS with the reporter's setting, or reword the claim to
  what was measured. Extends L-29. *From:* #510, round 45, 2026-11-08.
- **L-596. "Stock" line numbers are checked against Google's file at the
  branch named.** #514 cited `modem_ctrl_s5100.c:874-903` and `:990-991` from
  a third-party copy of the shusky tree; Google's
  `android-gs-shusky-6.1-android16` file has those functions at 906-933 and
  1022-1027. *Check:* fetch the file from android.googlesource.com
  (`?format=TEXT | base64 -d`), grep the function names, and give the
  contributor the right lines. Extends L-76 and L-412. *From:* #514, round 45,
  2026-11-08.
- **L-597. A comment that says "the test fails if X" is checked against where
  X would actually appear.** #493's `allow = a` guard tests our own include
  file, while the hazard is a line after the include in Waydroid's generated
  config, which only `verify` sees at start. *Check:* for each hazard a
  comment names, find the file it would be in and the gate that reads that
  file. Extends L-540. *From:* #493, round 45, 2026-11-08.
- **L-647. A flag file for an app from `[omarchy]` is checked against that
  app's launcher in the signed package.** #542's whole fix rests on
  `/usr/bin/grok-bot` reading `~/.config/grok-bot-flags.conf`, and on the
  app's 512 px minimum. *Check:* `pacman -Sp <pkg>` for the URL, download the
  package and its `.sig` into an empty scratch directory, `gpgv --keyring
  /etc/pacman.d/gnupg/pubring.gpg <pkg>.sig <pkg>` (name both files: a glob
  like `*.pkg.tar.*` matches the `.sig` too and reports a BAD signature), then
  read the launcher and grep the `app.asar` for the claimed constant. Extends
  L-498 and C-32. *From:* #542, round 46, 2026-11-09.
- **L-648. A thread reply posted next to a notes commit is compared with the
  commit, fact by fact, in UTC.** #330's 11-09 entry (08:52Z) said "not
  compared, not complete, no reply"; the replies at 08:53Z said "matches,
  complete, reachable", and the record that would land was the older one.
  *Check:* `git log -1 --format=%cI` on the notes commit against each reply's
  `createdAt`, then list every fact the reply adds and ask for it in the file.
  Extends L-109 and L-591. *From:* #330 with #499 and #505, round 46,
  2026-11-09.
- **L-649. A tool's documentation isn't a record of a run, and a console that
  ends at the confirm prompt doesn't show the write.** Kodiak's "both slots"
  came from the installer's online description, through the contributor's
  assistant; the correction's evidence then ended at "Flash these images? …
  ^C". *Check:* for any "the installer wrote X" or "didn't write Y", ask for
  the run's own write lines (`install.log`, the `fastboot flash` output), and
  read a pasted console to its last step before accepting it as evidence of a
  write. Extends L-29 and L-562. *From:* #511, round 46, 2026-11-09.
- **L-650. A phone run in an app's preview or demo mode is checked for what
  the mode skips.** #526's `--preview` replaces the device reads with
  fictional data and skips the D-Bus registration, so the phone screenshot and
  smoke report covered neither the real About page nor the single-instance
  path, and the contributor's private app owned the same bus name. *Check:*
  `grep -n 'preview\|demo' main.*` for every branch the flag skips, and ask
  for the run on a phone where no other owner of the app's bus name or files
  is installed. Extends L-361 and L-567. *From:* #526, round 46, 2026-11-09.
- **L-651. A shell page with a pluggable backend is tested on the backend the
  repository ships, not only on a private one.** #539 ran on the 9a against an
  off-tree hostapd backend; NetworkManager, what every other phone gets, ran
  only against a fake `nmcli`. *Check:* `git grep` the hook path
  (`hotspot-backend`) on main and the open heads; if no shipped backend
  implements it, ask for a phone run of the default path and a README line on
  where a device's backend comes from. Extends L-61 and L-567. *From:* #539,
  round 46, 2026-11-09.
- **L-652. "Stopped after X" in a report about an upstream script is checked
  against that script's order at the version the phone runs.** #548's body
  and #549's known issue said `omarchy update` "stops after updating" in
  `omarchy-update-dev`, but Omarchy 4.0.6's `omarchy-update` calls
  `omarchy-update-dev` before `omarchy-update-system-pkgs`, so nothing was
  installed, and that decides what the user is told. *Check:* extract the
  pinned package
  (`~/.cache/omamobile-rootfs/pkg/omarchy-<ver>-aarch64.pkg.tar.zst`, reading
  its own `usr/bin` per L-498), then `grep -n` the failing step's
  position in the caller. Extends L-29 and L-499. *From:* #548 with #549,
  round 46, 2026-11-09.
- **L-653. Release notes started from the previous release's are grepped for
  that release's version and for every sentence that rested on its
  evidence.** #549's Installing section kept `omamobile-cheetah-2026.11.03.tar`
  and its URL, and the Updates line kept "the release was tested with a
  kernel update" from a run of the previous kernel; `tools/release tag` checks
  only the kernel tag and `uname -r`. *Check:* `grep -n '<previous version>'
  docs/release-notes/<new>.md`, `diff` the new notes against the previous
  ones, and for each unchanged claim find the dated NOTES entry for this
  release (or reword it to the date it was shown); the tag stage could refuse
  any other `YYYY.MM.DD` outside a "previous release" line. Extends L-433 and
  L-435. *From:* #549, round 46, 2026-11-09.
- **L-654. A "fixed" line in release notes is checked against the open issue
  and the notes' own known issues.** #549 said a flat battery "recovers by
  itself on most boots" while #169 was open, NOTES said the retry "waits for
  the next real flat battery", and the same notes' known issue told people to
  recover in fastboot. *Check:* for each "new" item that cites an issue, `gh
  issue view N --json state`, and grep NOTES for "not yet", "waits for" and
  "untested" next to the fix. Extends L-29 and L-435. *From:* #549, round 46,
  2026-11-09.
- **L-655. "A kernel update through the hook" is checked against which images
  the hook wrote.** On cheetah the kernel is in `boot` and the DTB and
  initramfs in `vendor_kernel_boot`; #560's record shows `boot_b` "already
  there" and only `vendor_kernel_boot_b` written, with one `linux-omamobile`
  in the release repository, so the "kernel update" was a rewrite of the same
  kernel. *Check:* for a hook or `push` claim, read the per-image "written" and
  "already there" lines and the package versions before and after; a changed
  kernel writes `boot_b`. Extends L-435. *From:* #549 with #560, round 46,
  2026-11-09.
- **L-656. A record of a hook or `push` write that names only some images is
  a reproducibility question.** With the same packages,
  `omamobile-boot-update`'s hook should find all five images "already there"
  on a fresh bundle install (RELEASES §11.4); #560's hook rewrote
  `vendor_kernel_boot_b` alone. *Check:* when a record shows a partial write
  on a fresh release install, ask for the package transaction and for which
  part of the image differs, and compare the hook's saved previous set with
  the bundle's image. Extends L-425. *From:* #560, round 46, 2026-11-09.
- **L-657. A NOTES entry that records harm from a step also updates the older
  gotcha that prescribes that step.** NOTES 11-03 says root over SSH "needs
  `OMARCHY_PATH=…`", the step that let 59 migrations run as root on 11-09
  (#560). *Check:* `grep -n` the older entries for the command the new entry
  warns about. See L-623. *From:* #560, round 46, 2026-11-09.
