"""
Crossings v3 Linux System Backend
Provides safe, timeout-guarded inspection and live mutation across:
Display (wlr-randr/brightnessctl), Audio (pactl), Network (nmcli),
Bluetooth (bluetoothctl), Power (powerprofilesctl/sysfs), Storage (df/Trash),
Compositor (wayfire.ini/hyprland.conf), Apps (.desktop/xdg-settings/autostart),
Time (timedatectl), and Security (ufw/hostnamectl).
"""

import configparser
import glob
import os
import platform
import re
import shutil
import subprocess


def run_cmd(args, timeout=2.0):
    try:
        res = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return res.returncode, (res.stdout or "").strip(), (res.stderr or "").strip()
    except Exception as exc:
        return 1, "", str(exc)


def spawn_bg(args):
    try:
        subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return True
    except Exception:
        return False


# ----------------------------------------------------------------------
# System & Hardware Info
# ----------------------------------------------------------------------
def detect_compositor():
    for proc, label in (
        ("wayfire", "Wayfire (GPU Acrylic Blur)"),
        ("Hyprland", "Hyprland Mode"),
        ("labwc", "Labwc"),
    ):
        rc, _, _ = run_cmd(["pgrep", "-x", proc], timeout=1.0)
        if rc == 0:
            return label
    return "Wayland"


def get_cpu_model():
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            for line in f:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return platform.processor() or platform.machine()


def get_gpu_model():
    if shutil.which("lspci"):
        rc, out, _ = run_cmd(["lspci"], timeout=1.5)
        if rc == 0:
            for line in out.splitlines():
                if any(k in line for k in ("VGA compatible controller", "3D controller", "Display controller")):
                    parts = line.split(": ", 1)
                    if len(parts) == 2:
                        return parts[1].strip()
    return "Mesa / Wayland Graphics"


def get_mem_summary():
    try:
        info = {}
        with open("/proc/meminfo", encoding="utf-8") as f:
            for line in f:
                k, v = line.split(":", 1)
                info[k.strip()] = int(v.strip().split()[0])
        total_gb = info.get("MemTotal", 0) / (1024 * 1024)
        avail_gb = info.get("MemAvailable", 0) / (1024 * 1024)
        used_gb = max(0.0, total_gb - avail_gb)
        return f"{used_gb:.1f} GB / {total_gb:.1f} GB"
    except Exception:
        return "Unknown"


def get_os_pretty():
    try:
        with open("/etc/os-release", encoding="utf-8") as f:
            for line in f:
                if line.startswith("PRETTY_NAME="):
                    return line.split("=", 1)[1].strip().strip('"')
    except Exception:
        pass
    return f"{platform.system()} {platform.release()}"


# ----------------------------------------------------------------------
# Display (wlr-randr & brightnessctl)
# ----------------------------------------------------------------------
def get_displays():
    """Return list of dicts: {name, modes: [str], current: str}."""
    if not shutil.which("wlr-randr"):
        return []
    rc, out, _ = run_cmd(["wlr-randr"], timeout=2.0)
    if rc != 0 or not out:
        return []
    displays = []
    cur = None
    for line in out.splitlines():
        if not line.startswith(" ") and line.strip():
            name = line.split()[0]
            cur = {"name": name, "modes": [], "current": ""}
            displays.append(cur)
        elif cur is not None:
            m = re.search(r"(\d+x\d+)\s+px,\s+([\d.]+)\s+Hz", line)
            if m:
                mode_str = f"{m.group(1)}@{m.group(2)}Hz"
                if mode_str not in cur["modes"]:
                    cur["modes"].append(mode_str)
                if "(current)" in line:
                    cur["current"] = mode_str
    return displays


def get_brightness_pct():
    if shutil.which("brightnessctl"):
        rc, out, _ = run_cmd(["brightnessctl", "-m"], timeout=1.0)
        if rc == 0 and "%" in out:
            m = re.search(r"(\d+)%", out)
            if m:
                return int(m.group(1))
    return 80


# ----------------------------------------------------------------------
# Audio (PipeWire / PulseAudio via pactl)
# ----------------------------------------------------------------------
def get_audio_state(kind="sink"):
    target = "@DEFAULT_SINK@" if kind == "sink" else "@DEFAULT_SOURCE@"
    vol, muted = 65, False
    if not shutil.which("pactl"):
        return vol, muted
    rc_v, out_v, _ = run_cmd(["pactl", f"get-{kind}-volume", target], timeout=1.0)
    if rc_v == 0:
        m = re.search(r"(\d+)%", out_v)
        if m:
            vol = min(150, int(m.group(1)))
    rc_m, out_m, _ = run_cmd(["pactl", f"get-{kind}-mute", target], timeout=1.0)
    if rc_m == 0:
        muted = "yes" in out_m.lower()
    return vol, muted


def list_audio_devices(kind="sinks"):
    """Return list of (device_name, friendly_label)."""
    if not shutil.which("pactl"):
        return []
    rc, out, _ = run_cmd(["pactl", "list", "short", kind], timeout=1.5)
    if rc != 0:
        return []
    items = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            raw = parts[1].strip()
            if kind == "sources" and ".monitor" in raw:
                continue
            label = raw.replace("alsa_output.", "").replace("alsa_input.", "").replace("_", " ")
            items.append((raw, label[:46]))
    return items


# ----------------------------------------------------------------------
# Power & Battery
# ----------------------------------------------------------------------
def get_battery_info():
    for bat in sorted(glob.glob("/sys/class/power_supply/BAT*")):
        cap_p = os.path.join(bat, "capacity")
        st_p = os.path.join(bat, "status")
        if os.path.isfile(cap_p):
            try:
                cap = int(open(cap_p, encoding="utf-8").read().strip())
                status = open(st_p, encoding="utf-8").read().strip() if os.path.isfile(st_p) else "Unknown"
                return f"{cap}% ({status})"
            except Exception:
                pass
    return "AC Power (Desktop / VM)"


# ----------------------------------------------------------------------
# Storage & Disks
# ----------------------------------------------------------------------
def get_storage_mounts():
    """Return list of dicts: {mount, fstype, used_gb, total_gb, pct}."""
    mounts = []
    seen = set()
    rc, out, _ = run_cmd(["df", "-B1", "-T", "-x", "tmpfs", "-x", "devtmpfs", "-x", "squashfs", "-x", "overlay"], timeout=1.5)
    if rc == 0:
        for line in out.splitlines()[1:]:
            parts = line.split()
            if len(parts) >= 7:
                dev, fstype, total, used, _avail, pct_s, mount = parts[0], parts[1], int(parts[2]), int(parts[3]), parts[4], parts[5], parts[6]
                if dev in seen or total < 100 * 1024 * 1024:
                    continue
                seen.add(dev)
                mounts.append({
                    "mount": mount,
                    "fstype": fstype,
                    "used_gb": used / (1024 ** 3),
                    "total_gb": total / (1024 ** 3),
                    "pct": int(pct_s.rstrip("%")) if pct_s.rstrip("%").isdigit() else 0,
                })
    if not mounts:
        try:
            u = shutil.disk_usage("/")
            mounts.append({
                "mount": "/",
                "fstype": "root",
                "used_gb": u.used / (1024 ** 3),
                "total_gb": u.total / (1024 ** 3),
                "pct": int(100 * u.used / max(1, u.total)),
            })
        except Exception:
            pass
    return mounts


def get_dir_size_mb(path):
    total = 0
    if not os.path.isdir(path):
        return 0.0
    try:
        for root, _dirs, files in os.walk(path):
            for fn in files:
                fp = os.path.join(root, fn)
                try:
                    total += os.path.getsize(fp)
                except OSError:
                    pass
    except Exception:
        pass
    return total / (1024 * 1024)


# ----------------------------------------------------------------------
# Network (nmcli) & Bluetooth (bluetoothctl)
# ----------------------------------------------------------------------
def get_network_status():
    if shutil.which("nmcli"):
        rc, out, _ = run_cmd(["nmcli", "-t", "-f", "TYPE,STATE,CONNECTION", "dev"], timeout=1.5)
        if rc == 0 and out:
            for line in out.splitlines():
                parts = line.split(":")
                if len(parts) >= 3 and parts[1] == "connected":
                    return f"Connected ({parts[2]} • {parts[0]})"
            return "Disconnected"
    for path in glob.glob("/sys/class/net/*/operstate"):
        iface = path.split("/")[-2]
        if iface != "lo":
            try:
                if open(path).read().strip() == "up":
                    return f"Connected ({iface})"
            except OSError:
                pass
    return "Offline"


def get_wifi_enabled():
    if shutil.which("nmcli"):
        rc, out, _ = run_cmd(["nmcli", "radio", "wifi"], timeout=1.5)
        if rc == 0:
            return "enabled" in out.lower()
    return True


def scan_wifi_networks():
    """Return list of (ssid, signal, security, active)."""
    if not shutil.which("nmcli"):
        return []
    rc, out, _ = run_cmd(["nmcli", "-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "dev", "wifi", "list"], timeout=3.0)
    if rc != 0:
        return []
    nets = []
    seen = set()
    for line in out.splitlines():
        parts = line.split(":")
        if len(parts) >= 4:
            active = parts[0].strip() == "*"
            ssid = parts[1].strip()
            sig = parts[2].strip()
            sec = parts[3].strip() or "Open"
            if ssid and ssid not in seen:
                seen.add(ssid)
                nets.append((ssid, sig, sec, active))
    return nets[:12]


def get_local_ip():
    rc, out, _ = run_cmd(["hostname", "-I"], timeout=1.0)
    if rc == 0 and out:
        return out.split()[0]
    return "Unavailable"


def get_bluetooth_powered():
    if not shutil.which("bluetoothctl"):
        return False
    rc, out, _ = run_cmd(["bluetoothctl", "show"], timeout=1.5)
    return rc == 0 and "Powered: yes" in out


def list_bluetooth_devices():
    if not shutil.which("bluetoothctl"):
        return []
    rc, out, _ = run_cmd(["bluetoothctl", "devices"], timeout=1.5)
    if rc != 0:
        return []
    devs = []
    for line in out.splitlines():
        m = re.match(r"Device\s+([0-9A-Fa-f:]+)\s+(.+)", line.strip())
        if m:
            devs.append((m.group(1), m.group(2)))
    return devs[:12]


# ----------------------------------------------------------------------
# Compositor Config Live Sync (Wayfire & Hyprland)
# ----------------------------------------------------------------------
def apply_compositor_tweaks(prefs):
    """Persist blur strength, corner radius, keyboard layout, and touchpad tweaks to wayfire.ini & hyprland.conf."""
    blur_map = {
        "off": (0, 0.0, 1.0),
        "subtle": (2, 2.5, 1.2),
        "standard": (3, 4.0, 1.45),
        "heavy": (4, 6.0, 1.65),
    }
    iters, offset, sat = blur_map.get(prefs.get("blur_strength", "standard"), (3, 4.0, 1.45))
    kb = prefs.get("kb_layout", "us")
    nat = "true" if prefs.get("natural_scroll", False) else "false"
    tap = "true" if prefs.get("tap_to_click", True) else "false"
    left = "true" if prefs.get("left_handed", False) else "false"
    spd = float(prefs.get("mouse_speed", 0.0))

    wf_path = os.path.expanduser("~/.config/wayfire.ini")
    if os.path.isfile(wf_path):
        try:
            txt = open(wf_path, encoding="utf-8").read()
            replacements = [
                (r"(?m)^kawase_iterations\s*=.*$", f"kawase_iterations = {iters}"),
                (r"(?m)^kawase_offset\s*=.*$", f"kawase_offset = {offset}"),
                (r"(?m)^saturation\s*=.*$", f"saturation = {sat}"),
                (r"(?m)^xkb_layout\s*=.*$", f"xkb_layout = {kb}"),
                (r"(?m)^natural_scroll\s*=.*$", f"natural_scroll = {nat}"),
                (r"(?m)^tap_to_click\s*=.*$", f"tap_to_click = {tap}"),
                (r"(?m)^left_handed_mode\s*=.*$", f"left_handed_mode = {left}"),
                (r"(?m)^mouse_cursor_speed\s*=.*$", f"mouse_cursor_speed = {spd:.2f}"),
            ]
            for pat, rep in replacements:
                if re.search(pat, txt):
                    txt = re.sub(pat, rep, txt)
            with open(wf_path, "w", encoding="utf-8") as f:
                f.write(txt)
        except Exception:
            pass

    hypr_path = os.path.expanduser("~/.config/hypr/hyprland.conf")
    if os.path.isfile(hypr_path):
        try:
            txt = open(hypr_path, encoding="utf-8").read()
            rad = int(prefs.get("corner_radius", 12))
            txt = re.sub(r"(?m)^\s*rounding\s*=.*$", f"    rounding = {rad}", txt)
            txt = re.sub(r"(?m)^\s*kb_layout\s*=.*$", f"    kb_layout = {kb}", txt)
            txt = re.sub(r"(?m)^\s*passes\s*=.*$", f"        passes = {max(1, iters)}", txt)
            with open(hypr_path, "w", encoding="utf-8") as f:
                f.write(txt)
        except Exception:
            pass


# ----------------------------------------------------------------------
# Installed Apps & Autostart Entries
# ----------------------------------------------------------------------
def list_installed_apps():
    """Return sorted list of (name, exec_cmd, desktop_file) from standard XDG dirs."""
    apps = []
    seen = set()
    for d in ("/usr/share/applications", os.path.expanduser("~/.local/share/applications")):
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".desktop"):
                continue
            fp = os.path.join(d, fn)
            cp = configparser.ConfigParser(interpolation=None)
            try:
                cp.read(fp, encoding="utf-8")
                if "Desktop Entry" not in cp:
                    continue
                sec = cp["Desktop Entry"]
                if sec.get("NoDisplay", "false").lower() == "true":
                    continue
                name = sec.get("Name", "").strip()
                cmd = sec.get("Exec", "").strip()
                if name and cmd and name not in seen:
                    seen.add(name)
                    clean_cmd = re.sub(r"\s+%[fFuUdDnNickvm]", "", cmd)
                    apps.append((name, clean_cmd, fp))
            except Exception:
                continue
    apps.sort(key=lambda x: x[0].lower())
    return apps


def list_startup_apps():
    """Return list of (name, file_path, enabled)."""
    autostart_dir = os.path.expanduser("~/.config/autostart")
    items = []
    if not os.path.isdir(autostart_dir):
        return items
    for fn in sorted(os.listdir(autostart_dir)):
        if not fn.endswith(".desktop"):
            continue
        fp = os.path.join(autostart_dir, fn)
        cp = configparser.ConfigParser(interpolation=None)
        try:
            cp.read(fp, encoding="utf-8")
            sec = cp["Desktop Entry"]
            name = sec.get("Name", fn[:-8])
            hidden = sec.get("Hidden", "false").lower() == "true"
            items.append((name, fp, not hidden))
        except Exception:
            continue
    return items


def set_startup_enabled(file_path, enabled):
    try:
        txt = open(file_path, encoding="utf-8").read()
        val = "false" if enabled else "true"
        if re.search(r"(?m)^Hidden=", txt):
            txt = re.sub(r"(?m)^Hidden=.*$", f"Hidden={val}", txt)
        else:
            txt = txt.rstrip() + f"\nHidden={val}\n"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(txt)
        return True
    except Exception:
        return False


# ----------------------------------------------------------------------
# Timezone & Security
# ----------------------------------------------------------------------
def get_timezone():
    if shutil.which("timedatectl"):
        rc, out, _ = run_cmd(["timedatectl", "show", "-p", "Timezone", "--value"], timeout=1.5)
        if rc == 0 and out:
            return out
    try:
        return open("/etc/timezone", encoding="utf-8").read().strip()
    except Exception:
        return "UTC"


def get_ntp_enabled():
    if shutil.which("timedatectl"):
        rc, out, _ = run_cmd(["timedatectl", "show", "-p", "NTP", "--value"], timeout=1.5)
        if rc == 0:
            return out.lower() == "yes"
    return True


def get_ufw_status():
    if not shutil.which("ufw"):
        return "Not installed"
    rc, out, _ = run_cmd(["ufw", "status"], timeout=1.5)
    if rc == 0 and out:
        first = out.splitlines()[0]
        return first.replace("Status:", "").strip().capitalize()
    return "Requires sudo"


def get_ssh_active():
    if shutil.which("systemctl"):
        rc, out, _ = run_cmd(["systemctl", "is-active", "ssh"], timeout=1.0)
        if rc == 0 and out == "active":
            return "Active"
        rc2, out2, _ = run_cmd(["systemctl", "is-active", "sshd"], timeout=1.0)
        if rc2 == 0 and out2 == "active":
            return "Active"
    return "Inactive"
