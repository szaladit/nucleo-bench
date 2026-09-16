"""Run the environment checks and report the host machine specification."""

import ctypes
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
ENVIRONMENT_CHECK = ROOT_DIR / "tools" / "setup" / "setup_environment.py"
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _run(command, timeout=20):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            creationflags=CREATE_NO_WINDOW,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def _windows_registry_value(path, name):
    if os.name != "nt":
        return ""
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
            return str(winreg.QueryValueEx(key, name)[0]).strip()
    except (OSError, ImportError):
        return ""


def _total_ram_bytes():
    if os.name == "nt":
        class MemoryStatus(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        status = MemoryStatus()
        status.dwLength = ctypes.sizeof(MemoryStatus)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return status.ullTotalPhys
    if hasattr(os, "sysconf"):
        try:
            return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
        except (OSError, ValueError):
            pass
    return 0


def _windows_computer_info():
    if os.name != "nt":
        return {}
    script = (
        "$c=Get-CimInstance Win32_ComputerSystem;"
        "$g=Get-CimInstance Win32_VideoController | ForEach-Object {"
        "[PSCustomObject]@{Name=$_.Name;AdapterRAM=$_.AdapterRAM}};"
        "[PSCustomObject]@{Manufacturer=$c.Manufacturer;Model=$c.Model;GPUs=@($g)}"
        " | ConvertTo-Json -Compress -Depth 4"
    )
    output = _run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script])
    try:
        return json.loads(output) if output else {}
    except json.JSONDecodeError:
        return {}


def _nvidia_gpus():
    output = _run([
        "nvidia-smi",
        "--query-gpu=name,memory.total",
        "--format=csv,noheader,nounits",
    ])
    gpus = []
    for line in output.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if len(parts) < 2:
            continue
        try:
            memory = f"{float(parts[1]) / 1024:.1f} GB VRAM"
        except ValueError:
            memory = "VRAM unknown"
        gpus.append(f"{parts[0]}, {memory}")
    return gpus


def collect_system_info():
    windows_info = _windows_computer_info()
    manufacturer = _windows_registry_value(
        r"HARDWARE\DESCRIPTION\System\BIOS", "SystemManufacturer"
    ) or str(windows_info.get("Manufacturer") or "Unknown")
    computer_model = _windows_registry_value(
        r"HARDWARE\DESCRIPTION\System\BIOS", "SystemProductName"
    ) or str(windows_info.get("Model") or "Unknown")
    os_name = platform.system() or "Unknown"
    if os.name == "nt":
        product_name = _windows_registry_value(
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion", "ProductName"
        )
        display_version = _windows_registry_value(
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion", "DisplayVersion"
        )
        build = _windows_registry_value(
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion", "CurrentBuildNumber"
        )
        if product_name.startswith("Windows 10") and build.isdigit() and int(build) >= 22000:
            product_name = product_name.replace("Windows 10", "Windows 11", 1)
        os_name = " ".join(part for part in (product_name, display_version) if part) or os_name
        if build:
            os_name += f" (build {build})"

    cpu_name = _windows_registry_value(
        r"HARDWARE\DESCRIPTION\System\CentralProcessor\0", "ProcessorNameString"
    ) or platform.processor() or "Unknown"
    ram_bytes = _total_ram_bytes()
    disk_root = Path(ROOT_DIR.anchor or os.sep)
    disk = shutil.disk_usage(disk_root)

    info = [
        ("Device name", platform.node() or "Unknown"),
        ("Manufacturer", manufacturer),
        ("Model", computer_model),
        ("Operating system", os_name),
        ("System type", f"{platform.machine() or 'Unknown'} operating system"),
        ("Processor", cpu_name.strip()),
        ("Logical processors", str(os.cpu_count() or "Unknown")),
        ("Installed RAM", f"{ram_bytes / (1024 ** 3):.1f} GB" if ram_bytes else "Unknown"),
        (
            "Storage",
            f"{disk.total / (1024 ** 3):.1f} GB total, "
            f"{disk.free / (1024 ** 3):.1f} GB free ({disk_root})",
        ),
    ]

    gpus = _nvidia_gpus()
    if not gpus:
        cim_gpus = windows_info.get("GPUs") or []
        if isinstance(cim_gpus, dict):
            cim_gpus = [cim_gpus]
        for gpu in cim_gpus:
            name = str(gpu.get("Name") or "Unknown GPU")
            memory = gpu.get("AdapterRAM")
            detail = f"{name}, {int(memory) / (1024 ** 3):.1f} GB VRAM" if memory else name
            gpus.append(detail)
    if not gpus:
        gpus = ["Not detected"]
    for index, gpu in enumerate(gpus, start=1):
        info.append((f"GPU {index}", gpu))
    return info


def _safe(value):
    return str(value).replace("|", "/").replace("\r", " ").replace("\n", " ")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    environment = os.environ.copy()
    environment["PYTHONIOENCODING"] = "utf-8"
    environment_result = subprocess.run(
        [sys.executable, str(ENVIRONMENT_CHECK)],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        creationflags=CREATE_NO_WINDOW,
        env=environment,
    )
    if environment_result.stdout:
        print(environment_result.stdout, end="")
    if environment_result.stderr:
        print(environment_result.stderr, end="", file=sys.stderr)
    print()
    print("Machine specification:")
    for label, value in collect_system_info():
        print(f"SYSTEM_INFO|{_safe(label)}|{_safe(value)}")
    return environment_result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
