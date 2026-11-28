# TODO

## Post-0.01-Alpha (Build #16) & Evolution Cycles #1–#3

- [x] **Backports Linux 6.12 LTS Kernel & Unattended Updates**: `bookworm-backports` kernel/firmware/microcode pinning (`config/apt/preferences.d/90-vice-backports-kernel`) and `unattended-upgrades` (`config/apt/apt.conf.d/`)
- [x] **Native Upstream Auto-Mount & Auto-Play**: `thunar-volman`, `gvfs-fuse`, `udisks2-btrfs`, `config/libfm/libfm.conf`, and `config/polkit-1/rules.d/50-vice-udisks-automount.rules`
- [x] **Applications Launcher & 29 Live Settings Pages**: Full-width `AppCard` launcher (`desktop/vice_launcher.py`) and 29 live inline Linux control panels (`desktop/vice_settings.py` + `desktop/vice_settings_pages.py`)
- [x] **Leonida Coastal Dusk Design System**: Migrated all PyQt5 modules to `desktop/vice_theme.py` & `desktop/style.qss` v4.2 (`0` legacy neon hexes)
- [x] **Batch 1–4A Tools Catalog (425 / 500)**: `18` `vice-native` tools + `407` Debian/official/Kali tools + VS Code & 11-language LTS dev stack (`tests/test_tools_registry.py` 16/16 passed)
- [x] **>2 GB ISO Validation & Release Automation**: `xorriso`-based inspection in `validation/validate_iso.sh` and split-ISO release workflow in `.github/workflows/release.yml`
- [x] **Cycle #1 & #2 — Zero-Flake8 Lint Parity**: Fixed all 14 violations in `lib/python/__init__.py` & `lib/python/vice_utils.py` (`0b38056`) and 4 violations in `system_utils/vice_usb_automount.py` (`8c06b32`)
- [x] **Cycle #3 — Settings Pages Security & Validation Hardening**: Piped `chpasswd` exclusively via stdin (`UsersPage`), validated/quoted SMB/NFS mounts (`NetworkSharesPage`), validated 5-field/`@macro` cron schedules (`CronPage`), sanitized single-line `.desktop` autostart files (`StartupPage`), added null-cell & context-managed file guards, and added 4 unit tests in `tests/test_desktop.py` (`90/90` Python tests passing)
- [x] **Documentation Sync Checkpoint (Post-Cycle #3)**: Reconciled root governance files, `docs/`, and `AI/` documents against live audit metrics

---

## Active Remaining Backlog (Non-Blocking)

- [ ] **Tools Catalog Finale (Batch 4B — `425 -> 500`)**: Curate final `75` slots in `config/tools_registry.json`, `config/packages.list`, `assets/generate_tool_icons.py`, and `docs/TOOLS_PROGRESS.md`
- [ ] **Test Runner Coverage (`TESTS-RUNNER-COVERAGE`)**: Invoke `tests/test_system_utils_runtime.sh` inside `tests/run_all_tests.sh`
- [ ] **Native Icon XDG Category Mapping (`TOOLS-NATIVE-XDG-GAP`)**: Add `vice-tool-hw-autodetect` to `NATIVE_XDG_CATEGORIES` in `assets/generate_tool_icons.py`
- [ ] **PyQt5 Worker Shutdown Guards (`DESKTOP-CLOSE-EVENT-GUARD`)**: Add clean `closeEvent()` handlers to the 14 remaining GUI apps (`login.py`, `vice_accessibility.py`, `vice_calculator.py`, `vice_cron_manager.py`, `vice_help_viewer.py`, `vice_keyboard_shortcuts.py`, `vice_log_rotation.py`, `vice_mouse_settings.py`, `vice_network_shares.py`, `vice_openbox_editor.py`, `vice_startup_apps.py`, `vice_theme_manager.py`, `vice_trash_manager.py`, `welcome_wizard.py`)
- [ ] **Legacy Root AI Doc Cleanup (`HYGIENE-LEGACY-SPACE-AI-DOCS`)**: Consolidate the 5 legacy space-named root `AI *.md` stubs (`AI Architecture_Principles.md`, `AI Coding_Standards.md`, `AI Context.md`, `AI Decision_Log.md`, `AI Mission.md`) with `AI/`

---

## Completed Foundation & Hardening (v0.1 → v1.0)

- [x] Validation Framework Resilience (`validation/run_all.sh` pipefail fix, skip counter fix, `validate_iso.sh` unified cleanup trap)
- [x] Installer & Applications Hardening (`vp-installer.sh` live-media protection, LUKS2 dedicated `/boot` partition, secure `chpasswd` stdin piping, `vp-docker.sh` dynamic repo generation, `tests/test_apps.sh` 21/21 passed)
- [x] Recovery Framework Hardening (`vice-recovery.sh` flock lock isolation, interactive stdout separation, `set -e` condition guards, `tests/test_recovery_suite.sh` 19/19 checks passed)
- [x] Build Pipeline Hardening (`create_rootfs.sh` debootstrap clean retry, ARM64 cross-architecture support, BIOS GRUB rescue module inclusion, `tests/test_build_pipeline.sh` 13/13 passed)
- [x] GUI Settings Center — PyQt5 control panel with 29 live inline pages (`desktop/vice_settings.py` + `desktop/vice_settings_pages.py`)
- [x] Wayland session support — `labwc` compositor, opt-in via `/etc/vice-os/session.conf` (`config/labwc/`, `desktop/wayland_session.sh`), `swaylock` + `swayidle`
- [x] Flatpak integration — Flatpak + Flathub support (`system_scripts/vp-flatpak.sh`)
- [x] Raspberry Pi ARM64 image & bootloader config — `config/rpi/`, U-Boot script, raspi-firmware (`chroot_scripts/47_rpi_arm64_setup.sh`, `build/create_bootloader.sh`)
- [x] Session-aware login greeter (`desktop/login.py`) and first-boot welcome wizard (`desktop/welcome_wizard.py`)
- [x] Security audit: `0` `eval` occurrences in shell subsystems (`input_manager.sh`, `user_manager.sh`), `flock` protection, panel config single source of truth (`panel_config.py`)
- [x] Expanded test coverage: `296` automated unit/integration/runtime test cases (`90` Python + `206` Bash checks) plus `6` artifact validators and QEMU smoke test
