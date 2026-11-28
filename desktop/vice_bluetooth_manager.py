#!/usr/bin/env python3
"""
GTA VI OS (Vice OS) Bluetooth Manager.
Frontend for bluetoothctl: device scanning, pairing, connecting, and adapter status.
"""

import os
import re
import shutil
import subprocess
import sys
import time

from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QAbstractItemView, QProgressBar
)
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtGui import QColor, QBrush

sys.path.insert(0, "/opt/vice-os/lib")
sys.path.insert(0, "/opt/vice-os")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from python.vice_utils import log_error  # noqa: E402
from vice_theme import (  # noqa: E402
    COLORS,
    apply_app_theme,
    make_button,
    make_header,
)

WINDOW_WIDTH = 860
WINDOW_HEIGHT = 580
_ORPHAN_BT_WORKERS = []


def _bluetooth_adapter_present(sys_bt_dir: str = "/sys/class/bluetooth") -> bool:
    """Return True only when at least one Bluetooth controller exists in sysfs."""
    try:
        return os.path.isdir(sys_bt_dir) and any(os.scandir(sys_bt_dir))
    except OSError:
        return False


def _bluetooth_service_active() -> bool:
    """Return True if systemd reports bluetooth.service as active."""
    if not shutil.which("systemctl"):
        return True
    try:
        res = subprocess.run(
            ["systemctl", "is-active", "bluetooth"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=2,
        )
        return res.returncode == 0 and res.stdout.strip() == "active"
    except Exception:
        return False


def btctl(*args, timeout: int = 4):
    """Run bluetoothctl non-interactively after verifying hardware and service readiness."""
    if not shutil.which("bluetoothctl"):
        return "bluetoothctl not installed", False
    if not _bluetooth_adapter_present():
        return "No Bluetooth adapter available", False
    if not _bluetooth_service_active():
        return "bluetooth service is inactive", False
    try:
        r = subprocess.run(
            ["bluetoothctl"] + list(args),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = (r.stdout or "").strip() or (r.stderr or "").strip()
        return out, r.returncode == 0
    except Exception as e:
        return str(e), False


class ScanWorker(QThread):
    device_found = pyqtSignal(dict)
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._stopped = False
        self._proc = None

    def stop(self):
        self._stopped = True
        proc = self._proc
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=0.3)
            except Exception:
                try:
                    proc.kill()
                except OSError:
                    pass

    def run(self):
        if not all((
            shutil.which("bluetoothctl"),
            _bluetooth_adapter_present(),
            _bluetooth_service_active(),
        )):
            if not self._stopped:
                self.finished.emit()
            return
        try:
            subprocess.run(
                ["bluetoothctl", "power", "on"],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=4,
            )
            self._proc = subprocess.Popen(
                ["bluetoothctl", "scan", "on"],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            start = time.time()
            while not self._stopped and time.time() - start < 10:
                line = self._proc.stdout.readline()
                if not line:
                    break
                m = re.search(r"\[NEW\] Device ([0-9A-F:]+) (.+)", line)
                if m:
                    self.device_found.emit({
                        "mac": m.group(1),
                        "name": m.group(2).strip(),
                        "paired": False,
                        "connected": False,
                    })
        except Exception:
            pass
        finally:
            if self._proc is not None and self._proc.poll() is None:
                self._proc.terminate()
                try:
                    self._proc.wait(timeout=0.5)
                except Exception:
                    self._proc.kill()
            self._proc = None
            try:
                subprocess.run(
                    ["bluetoothctl", "scan", "off"],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    timeout=3,
                )
            except Exception:
                pass
        if not self._stopped:
            self.finished.emit()


class RefreshWorker(QThread):
    """Fetch adapter status and paired/connected devices off the UI thread."""

    loaded = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._stopped = False

    def stop(self):
        self._stopped = True

    def run(self):
        if not shutil.which("bluetoothctl"):
            res = {"state": "missing", "powered": False, "devices": [], "note": "bluetoothctl not installed"}
        elif not _bluetooth_adapter_present():
            res = {"state": "no_adapter", "powered": False, "devices": [], "note": "No Bluetooth hardware detected"}
        elif not _bluetooth_service_active():
            res = {"state": "inactive", "powered": False, "devices": [], "note": "Bluetooth service is inactive"}
        else:
            show, ok_show = btctl("show", timeout=3)
            if self._stopped:
                return
            if not ok_show or not show or "No default controller" in show:
                res = {"state": "no_adapter", "powered": False, "devices": [], "note": "No Bluetooth controller available"}
            else:
                powered = "Powered: yes" in show
                paired_out, _ = btctl("devices", "Paired", timeout=3)
                if self._stopped:
                    return
                conn_out, _ = btctl("devices", "Connected", timeout=3)
                if self._stopped:
                    return
                conn_macs = {
                    line.split()[1]
                    for line in conn_out.splitlines()
                    if len(line.split()) >= 2
                }
                devices = []
                for line in paired_out.splitlines():
                    parts = line.split(None, 2)
                    if len(parts) >= 3:
                        mac, name = parts[1], parts[2]
                        devices.append((mac, name, True, mac in conn_macs))
                res = {
                    "state": "on" if powered else "off",
                    "powered": powered,
                    "devices": devices,
                    "note": f"{len(devices)} paired device(s)",
                }
        if not self._stopped:
            self.loaded.emit(res)


class BtWorker(QThread):
    done = pyqtSignal(bool, str)

    def __init__(self, args, parent=None):
        super().__init__(parent)
        self.args = args
        self._stopped = False

    def stop(self):
        self._stopped = True

    def run(self):
        out, ok = btctl(*self.args, timeout=5)
        if not self._stopped:
            self.done.emit(ok, out)


class BluetoothManager(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Vice OS — Bluetooth Manager")
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setMinimumSize(700, 480)
        apply_app_theme(self)
        self._scan_worker = None
        self._bt_worker = None
        self._refresh_worker = None
        self._powered = False
        self._init_ui()
        self._refresh_all_async()

    def _init_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 14)
        root.setSpacing(10)

        header = make_header(
            title="Bluetooth Manager",
            subtitle="Scan nearby devices, pair peripherals, and manage adapter power",
            icon_name="bluetooth",
            badge_text="BLUETOOTH",
            badge_variant="aqua",
            parent=self,
        )
        root.addWidget(header)

        status_row = QHBoxLayout()
        self._power_label = QLabel("Bluetooth: checking...")
        self._power_label.setStyleSheet("font-weight: bold;")
        status_row.addWidget(self._power_label)
        status_row.addStretch()
        self._power_btn = make_button("Turn On", variant="secondary", parent=self)
        self._power_btn.clicked.connect(self._toggle_power)
        status_row.addWidget(self._power_btn)
        root.addLayout(status_row)

        self._table = QTableWidget()
        self._table.setColumnCount(4)
        self._table.setHorizontalHeaderLabels(["MAC Address", "Name", "Paired", "Connected"])
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self._table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self._table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self._table, 1)

        act_row = QHBoxLayout()
        self._scan_btn = make_button("Scan (10s)", variant="primary", parent=self)
        self._scan_btn.clicked.connect(self._start_scan)
        act_row.addWidget(self._scan_btn)

        pair_btn = make_button("Pair", variant="secondary", parent=self)
        pair_btn.clicked.connect(self._pair_selected)
        act_row.addWidget(pair_btn)

        connect_btn = make_button("Connect", variant="secondary", parent=self)
        connect_btn.clicked.connect(self._connect_selected)
        act_row.addWidget(connect_btn)

        disconnect_btn = make_button("Disconnect", variant="secondary", parent=self)
        disconnect_btn.clicked.connect(self._disconnect_selected)
        act_row.addWidget(disconnect_btn)

        remove_btn = make_button("Remove", variant="danger", parent=self)
        remove_btn.clicked.connect(self._remove_selected)
        act_row.addWidget(remove_btn)

        refresh_btn = make_button("Refresh", variant="secondary", parent=self)
        refresh_btn.clicked.connect(self._refresh_all_async)
        act_row.addWidget(refresh_btn)
        root.addLayout(act_row)

        self._progress = QProgressBar()
        self._progress.setRange(0, 0)
        self._progress.setVisible(False)
        root.addWidget(self._progress)

        self._status = QLabel("Ready")
        self._status.setObjectName("MutedLabel")
        root.addWidget(self._status)

    def _refresh_all_async(self):
        if self._refresh_worker is not None and self._refresh_worker.isRunning():
            return
        w = RefreshWorker(parent=self)
        w.loaded.connect(self._apply_refresh_state)
        self._refresh_worker = w
        w.start()

    def _apply_refresh_state(self, data: dict):
        state = data.get("state", "no_adapter")
        self._powered = bool(data.get("powered"))
        if state == "on":
            self._power_label.setText("Bluetooth: ON")
            self._power_label.setStyleSheet(f"color: {COLORS['success']}; font-weight: bold;")
            self._power_btn.setText("Turn Off")
            self._power_btn.setEnabled(True)
        elif state == "off":
            self._power_label.setText("Bluetooth: OFF")
            self._power_label.setStyleSheet(f"color: {COLORS['danger']}; font-weight: bold;")
            self._power_btn.setText("Turn On")
            self._power_btn.setEnabled(True)
        else:
            self._power_label.setText("Bluetooth: NO ADAPTER" if state == "no_adapter" else f"Bluetooth: {state.upper()}")
            self._power_label.setStyleSheet(f"color: {COLORS['text_muted']}; font-weight: bold;")
            self._power_btn.setText("Unavailable")
            self._power_btn.setEnabled(False)

        self._table.setRowCount(0)
        for mac, name, paired, conn in data.get("devices", []):
            self._add_row(mac, name, paired=paired, connected=conn)
        self._status.setText(data.get("note", "Ready"))

    def _toggle_power(self):
        action = "off" if self._powered else "on"
        self._run_bt(["power", action], f"Turning Bluetooth {action}...")

    def _load_paired(self):
        self._refresh_all_async()

    def _add_row(self, mac, name, paired=False, connected=False):
        for row in range(self._table.rowCount()):
            if self._table.item(row, 0) and self._table.item(row, 0).text() == mac:
                return
        row = self._table.rowCount()
        self._table.insertRow(row)
        self._table.setItem(row, 0, QTableWidgetItem(mac))
        self._table.setItem(row, 1, QTableWidgetItem(name))
        p_item = QTableWidgetItem("Yes" if paired else "No")
        p_item.setForeground(QBrush(QColor(COLORS["success"] if paired else COLORS["text_muted"])))
        self._table.setItem(row, 2, p_item)
        c_item = QTableWidgetItem("Yes" if connected else "No")
        c_item.setForeground(QBrush(QColor(COLORS["success"] if connected else COLORS["text_muted"])))
        self._table.setItem(row, 3, c_item)

    def _selected_mac(self):
        row = self._table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "No Selection", "Select a device first.")
            return None
        item = self._table.item(row, 0)
        return item.text() if item else None

    def _start_scan(self):
        if self._scan_worker is not None and self._scan_worker.isRunning():
            return
        self._scan_btn.setEnabled(False)
        self._progress.setVisible(True)
        self._status.setText("Scanning for devices...")
        self._scan_worker = ScanWorker()
        self._scan_worker.device_found.connect(
            lambda d: self._add_row(d["mac"], d["name"], False, False)
        )
        self._scan_worker.finished.connect(self._scan_done)
        self._scan_worker.start()

    def _scan_done(self):
        self._scan_btn.setEnabled(True)
        self._progress.setVisible(False)
        self._status.setText(f"Scan complete — {self._table.rowCount()} device(s)")

    def _pair_selected(self):
        mac = self._selected_mac()
        if mac:
            self._run_bt(["pair", mac], f"Pairing {mac}")

    def _connect_selected(self):
        mac = self._selected_mac()
        if mac:
            self._run_bt(["connect", mac], f"Connecting {mac}")

    def _disconnect_selected(self):
        mac = self._selected_mac()
        if mac:
            self._run_bt(["disconnect", mac], f"Disconnecting {mac}")

    def _remove_selected(self):
        mac = self._selected_mac()
        if not mac:
            return
        if QMessageBox.question(
            self, "Remove Device", f"Remove {mac}?",
            QMessageBox.Yes | QMessageBox.No
        ) != QMessageBox.Yes:
            return
        self._run_bt(["remove", mac], f"Removing {mac}")

    def _run_bt(self, args, msg):
        if self._bt_worker is not None and self._bt_worker.isRunning():
            self._status.setText("Another Bluetooth command is running...")
            return
        self._progress.setVisible(True)
        self._status.setText(msg)
        w = BtWorker(args, parent=self)
        w.done.connect(self._bt_done)
        w.start()
        self._bt_worker = w

    def _bt_done(self, ok, out):
        self._progress.setVisible(False)
        self._status.setText("Done" if ok else f"Failed: {out[:60]}")
        if not ok:
            log_error(f"BT op failed: {out}")
        self._load_paired()

    def closeEvent(self, event):
        workers = [self._scan_worker, self._bt_worker, self._refresh_worker]
        for w in workers:
            if w is not None and hasattr(w, "stop"):
                w.stop()
        for w in workers:
            if w is not None and w.isRunning():
                if not w.wait(2500) and w.isRunning():
                    try:
                        w.setParent(None)
                    except Exception:
                        pass
                    _ORPHAN_BT_WORKERS.append(w)
                    try:
                        w.finished.connect(
                            lambda _w=w: _ORPHAN_BT_WORKERS.remove(_w)
                            if _w in _ORPHAN_BT_WORKERS else None
                        )
                    except Exception:
                        pass
        event.accept()


def main():
    app = QApplication(sys.argv)
    win = BluetoothManager()
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
