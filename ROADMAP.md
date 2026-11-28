# Vice OS Roadmap

---

## v0.1 — Foundation

Status: Completed

Minimal Debian Bookworm base, package manifests (`552` curated packages in `config/packages.list`), and modular repository structure.

---

## v0.2 — Build System

Status: Completed

Modular pipeline (`build/`), state-managed orchestrator (`build_iso.sh`), clean debootstrap retry wiping, ARM64 cross-architecture support, and Zstandard SquashFS compression.

---

## v0.3 — Validation

Status: Completed

`6` validation scripts in `validation/`: packages, rootfs, kernel, initramfs, ISO (`xorriso`-based >2 GB inspection in `validation/validate_iso.sh`), and resilient unified runner (`validation/run_all.sh`).

---

## v0.4 — Recovery

Status: Completed

Flock-isolated unified recovery menu (`recovery/vice-recovery.sh`), GRUB repair, password reset, network reset, filesystem check (`fsck`), package repair, boot theme restore, and desktop crash watchdog.

---

## v0.5 — Testing

Status: Completed

`296` automated test cases across Python and Bash suites (`90` Python unit tests across `test_vice_utils.py`, `test_desktop.py`, and `test_tools_registry.py`; `206` Bash checks across `test_apps.sh`, `test_build_pipeline.sh`, `test_chroot_scripts.sh`, `test_common_sh.sh`, `test_recovery_suite.sh`, `test_system_utils.sh`, `test_system_utils_runtime.sh`, and `test_validation.sh`), plus `6` validators and QEMU smoke test.

---

## v0.6 — Desktop Improvements

Status: Completed

Dual-session architecture: X11 (Openbox + `picom`) + Wayland (`labwc`), session-aware login greeter (`desktop/login.py`), `95` desktop Python modules (`3` session scripts, `style.qss` v4.2 Leonida Coastal Dusk), `29` live inline Settings pages (`desktop/vice_settings.py` + `desktop/vice_settings_pages.py`), full-width `AppCard` launcher (`desktop/vice_launcher.py`), first-boot welcome wizard (`desktop/welcome_wizard.py`), and `16` native `vice_tool_*.py` apps.

---

## v0.7 — Installer

Status: Completed

Hardened physical installer (`apps/vp-installer.sh`) with anti-self-overwrite protection, LUKS2 disk encryption with dedicated `/boot` partition, secure stdin `chpasswd` piping, and post-install hooks.

---

## v0.8 — Optimization

Status: Completed

Build-time optimization (`chroot_scripts/90_optimize.sh`): documentation trimming, locale deduplication, apt cache cleanup, redundant module removal, ZRAM swap, and sysctl kernel tuning.

---

## v0.9 — Release Candidate

Status: Completed

Release automation (`scripts/release.sh`), CI pipelines (`.github/workflows/ci.yml`, `lint.yml`, `build.yml`, `release.yml`) with split-ISO GitHub Release publishing, pre-flight checklists, and SHA256 checksum generation.

---

## v1.0 / 0.01-alpha (Build #16) — Public Alpha & Evolution

Status: Completed (`0.01-alpha`) / Ongoing Evolution (Batch 4B & Cycle Hardening)

First public alpha (`GTA-VI-OS 0.01 Alpha`, Build `#16`) shipped with Debian Backports Linux `6.12` LTS kernel, native `udisks2`/`thunar-volman` auto-mount, `425 / 500` curated tools (Batch 4A complete), and zero-Flake8 / security-hardened Cycles `#1`–`#3`. Next evolutionary milestone: complete Batch 4B (`425 -> 500` tools) and close remaining Wave 2 reliability/test/icon items.
