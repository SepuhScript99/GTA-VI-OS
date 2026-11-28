# Technical Debt

Version: 1.0

---

## Purpose

Track known engineering debt.
Do not hide technical debt — document it, prioritize it.

---

# High Priority

None remaining.

---

# Medium Priority

- **`TESTS-RUNNER-COVERAGE`**: `tests/test_system_utils_runtime.sh` (`100` checks) is not yet invoked by `tests/run_all_tests.sh` (currently executed separately in `ci.yml` and `gtavios_verify_gate.py`).
- **`TOOLS-NATIVE-XDG-GAP`**: `vice-tool-hw-autodetect` is present in `config/tools_registry.json` (`18` `vice-native` tools) but missing from `NATIVE_XDG_CATEGORIES` in `assets/generate_tool_icons.py`.

---

# Low Priority

- **`DESKTOP-CLOSE-EVENT-GUARD`**: `14` PyQt5 GUI modules in `desktop/` (`login.py`, `vice_accessibility.py`, `vice_calculator.py`, `vice_cron_manager.py`, `vice_help_viewer.py`, `vice_keyboard_shortcuts.py`, `vice_log_rotation.py`, `vice_mouse_settings.py`, `vice_network_shares.py`, `vice_openbox_editor.py`, `vice_startup_apps.py`, `vice_theme_manager.py`, `vice_trash_manager.py`, `welcome_wizard.py`) still lack explicit `closeEvent()` worker shutdown guards.
- **`HYGIENE-LEGACY-SPACE-AI-DOCS`**: `5` legacy space-named root `AI *.md` stubs (`AI Architecture_Principles.md`, `AI Coding_Standards.md`, `AI Context.md`, `AI Decision_Log.md`, `AI Mission.md`) remain alongside the canonical `AI/` directory.

---

# Deferred

- **`TOOLS-EXPANSION-500`** (Roadmap Feature): `75` remaining tool slots in `config/tools_registry.json` (`425 / 500`, `85.0%` complete after Batch 4A) planned for Batch 4B.
- **`HYGIENE-ISO-BUILD-PREP-TREE`** (Local Workspace Policy): `iso_build_prep/` is intentionally ignored in `.gitignore` (`line 10`) and preserved untouched locally.

---

# Resolved

- **Cycle #3 (`desktop/vice_settings_pages.py`, `tests/test_desktop.py`)**: Replaced password interpolation inside `bash -c` argv with stdin `chpasswd` piping + control-char rejection, validated/quoted network mounts (`cifs`/`nfs`/`nfs4`), validated 5-field/`@macro` cron entries, sanitized `.desktop` autostart fields, and added null-cell & context-managed file guards + 4 unit tests.
- **Cycles #1 & #2 (`lib/python/`, `system_utils/vice_usb_automount.py`)**: Resolved all 18 remaining Flake8 lint violations (`14` in `lib/python/`, `4` in `vice_usb_automount.py`), bringing repo-wide Flake8 errors to `0`.
- **>2 GB ISO Validator (`validation/validate_iso.sh`)**: Replaced legacy `isoinfo` extraction with `xorriso` (`-osirrox on -extract` and `-lsl`) and removed `grep -q` `SIGPIPE` hazards under `pipefail`.
- Critical chroot_scripts ordering bug (`06_cleanup.sh` -> `99_cleanup.sh`)
- Syntax errors in 4 `system_utils` scripts (`dependency_checker.sh`, `input_manager.sh`, `shortcut_manager.sh`, `wallpaper_manager.sh`) (Decision 022)
- Critical runtime bug: `bootstrap_script` circular dependency across ~70 scripts (Decision 021)
- `test_common_sh.sh` aborting under `set -e` (Decision 023)
- Missing packages (`thunar`, `stalonetray`), Firefox MIME associations, and `zram-setup.conf` installation
- Validation suite `pipefail` resilience and unified `TEMP_FILES`/`TEMP_DIRS` cleanup trap (`validation/run_all.sh`, `validation/validate_iso.sh`)
- Recovery `flock` trap isolation (`LOCKED`/`MOUNTED` guards) and stdout prompt pollution (`recovery/`)
- Debootstrap dirty retry wipe and BIOS GRUB rescue module inclusion (`build/`)
- Installer safety (`is_live_media()`), LUKS2 dedicated `/boot`, and `chpasswd` stdin piping (`apps/vp-installer.sh`)
- Shell `eval` injection fixes in `input_manager.sh` and `user_manager.sh` (`0` `eval` occurrences remaining)

---

## Notes

Technical debt should decrease over time.
Never ignore repeated problems.
