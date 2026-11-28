# Project Milestones

Version: 1.0

---

## v0.1 Foundation

Status: Completed

---

## v0.2 Build System

Status: Completed

---

## v0.3 Validation

Status: Completed

Validates: packages, rootfs, kernel, initramfs, ISO (size, SquashFS integrity, kernel/initramfs validation). `6` validation scripts in `validation/` with `xorriso` >2 GB inspection (`validation/validate_iso.sh`) and resilient unified runner (`validation/run_all.sh`).

---

## v0.4 Recovery

Status: Completed

Flock-isolated unified recovery menu (`vice-recovery.sh`), GRUB rebuild, password reset, network reset, fsck, package repair, theme restore (Option 7), diagnostics, desktop session watchdog.

---

## v0.5 Testing

Status: Completed

`296` automated test cases: `90` Python unit tests (`28` `test_vice_utils.py`, `46` `test_desktop.py`, `16` `test_tools_registry.py`), `20` integration tests, `21` apps tests, `13` build pipeline tests, `13` chroot scripts tests, `11` common-library tests, `9` system_utils tests, `100` runtime checks (`97` passed, `3` skipped), `19` recovery verification checks, `tests/__init__.py`.

---

## v0.6 Desktop

Status: Completed

Dual-session architecture (X11 Openbox + Wayland Labwc), session-aware login greeter, `95` desktop Python modules (`3` session `.sh` scripts, `style.qss` v4.2 Leonida Coastal Dusk), `29` live inline Settings pages (`vice_settings.py` + `vice_settings_pages.py`), full-width `AppCard` launcher, `16` native `vice_tool_*.py` apps, first-boot welcome wizard, crash watchdog.

---

## v0.7 Installer

Status: Completed

Hardened physical installer (`vp-installer.sh`) with live-media protection, LUKS2 disk encryption with dedicated `/boot` partition, secure credentials piping, and post-install hooks.

---

## v0.8 Optimization

Status: Completed

`chroot_scripts/90_optimize.sh`: removes ~150MB of docs, keeps only en_US locale, cleans apt cache, removes redundant kernel modules, masks non-essential services, tunes kernel parameters.

---

## v0.9 Release Candidate

Status: Completed

Release automation: `scripts/release.sh` (pre-flight checklist, build, tag) and `.github/workflows/release.yml` (split-ISO release publisher).

---

## v1.0 / 0.01-alpha (Build #16) — Public Alpha & Evolution

Status: Completed (`0.01-alpha` Build #16, Batch 4A `425 / 500` Tools, Evolution Cycles #1–#3)

Batch 4B (`425 -> 500` tools, `75` slots remaining) and Wave 2 reliability/test/icon polish remain open for upcoming evolution cycles.

---

## Rules

Update milestone status whenever major progress occurs.

Do not mark milestones complete unless success criteria are met.
