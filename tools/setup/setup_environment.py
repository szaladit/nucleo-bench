import argparse
import importlib.metadata
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
REQUIREMENTS_PATH = Path(__file__).resolve().parent / "requirements.txt"

PACKAGE_IMPORTS = {
    "numpy": "numpy",
    "Pillow": "PIL",
    "opencv-python": "cv2",
    "scipy": "scipy",
    "matplotlib": "matplotlib",
}

PROJECT_PATHS = [
    "config/usr_config.py",
    "config/sys_config.py",
    "datasets",
    "generated_files",
    "models",
    "pipeline",
    "tools",
    "utils",
]

MIN_PYTHON = (3, 10)
RECOMMENDED_RAM_GB = 32
RAM_WARNING_TOLERANCE_GB = 1
RECOMMENDED_CPU_CORES = 8
RECOMMENDED_DISK_FREE_GB = 30
LOCAL_GPU_VRAM_GB = 8
LARGE_MODEL_VRAM_GB = 24


def status_line(label, status, detail=""):
    if detail:
        print(f"{label}: {status} - {detail}")
    else:
        print(f"{label}: {status}")


def read_requirements(path):
    if not path.exists():
        return []

    packages = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            packages.append(line)
    return packages


def package_status(package_name):
    import_name = PACKAGE_IMPORTS.get(package_name, package_name)
    if importlib.util.find_spec(import_name) is None:
        return "missing", ""

    try:
        version = importlib.metadata.version(package_name)
    except importlib.metadata.PackageNotFoundError:
        version = "installed"

    return "OK", version


def check_pip():
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as error:
        return "missing", str(error)

    if result.returncode != 0:
        return "missing", (result.stderr or result.stdout).strip()

    return "OK", result.stdout.strip()


def bytes_to_gb(value):
    return value / (1024 ** 3)


def get_ram_gb():
    if os.name == "nt":
        import ctypes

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
            return bytes_to_gb(status.ullTotalPhys)

    if hasattr(os, "sysconf"):
        page_size = os.sysconf("SC_PAGE_SIZE")
        physical_pages = os.sysconf("SC_PHYS_PAGES")
        return bytes_to_gb(page_size * physical_pages)

    return None


def query_nvidia_smi():
    try:
        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return []

    if result.returncode != 0:
        return []

    gpus = []
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) >= 2:
            try:
                memory_gb = float(parts[1]) / 1024
            except ValueError:
                memory_gb = None
            gpus.append({"name": parts[0], "memory_gb": memory_gb})
    return gpus


def check_torch():
    if importlib.util.find_spec("torch") is None:
        return {
            "status": "missing",
            "version": "",
            "cuda_available": False,
            "gpus": query_nvidia_smi(),
            "error": "",
        }

    try:
        import torch
    except Exception as error:
        return {
            "status": "error",
            "version": "",
            "cuda_available": False,
            "gpus": query_nvidia_smi(),
            "error": str(error),
        }

    gpus = []
    if torch.cuda.is_available():
        for index in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(index)
            gpus.append({
                "name": props.name,
                "memory_gb": bytes_to_gb(props.total_memory),
            })
    else:
        gpus = query_nvidia_smi()

    return {
        "status": "OK",
        "version": getattr(torch, "__version__", "installed"),
        "cuda_available": torch.cuda.is_available(),
        "gpus": gpus,
        "error": "",
    }


def check_environment():
    requirements = read_requirements(REQUIREMENTS_PATH)
    missing_packages = []

    print("NucleoBench environment check")
    print()

    python_version = sys.version_info
    python_status = "OK" if python_version >= MIN_PYTHON else "WARNING"
    status_line(
        "Python",
        python_status,
        f"{python_version.major}.{python_version.minor}.{python_version.micro}",
    )

    in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    status_line("Virtual env", "OK" if in_venv else "WARNING", "active" if in_venv else "not active")

    pip_status, pip_detail = check_pip()
    status_line("pip", pip_status, pip_detail)

    print()
    print("Packages:")
    for package in requirements:
        status, detail = package_status(package)
        status_line(package, status, detail)
        if status != "OK":
            missing_packages.append(package)

    torch_info = check_torch()
    print()
    print("PyTorch:")
    if torch_info["status"] == "OK":
        status_line("torch", "OK", torch_info["version"])
        status_line("CUDA", "OK" if torch_info["cuda_available"] else "WARNING", "available" if torch_info["cuda_available"] else "not available")
    elif torch_info["status"] == "error":
        status_line("torch", "ERROR", torch_info["error"])
    else:
        status_line("torch", "MISSING", "install manually for CPU or CUDA")

    if torch_info["gpus"]:
        for index, gpu in enumerate(torch_info["gpus"]):
            memory = gpu["memory_gb"]
            if memory is None:
                detail = gpu["name"]
            else:
                detail = f"{gpu['name']}, {memory:.1f} GB VRAM"
            status = "OK" if memory and memory >= LOCAL_GPU_VRAM_GB else "WARNING"
            status_line(f"GPU {index}", status, detail)
    else:
        status_line("GPU", "WARNING", "not detected")

    print()
    print("Hardware:")
    cpu_count = os.cpu_count() or 0
    status_line(
        "CPU cores",
        "OK" if cpu_count >= RECOMMENDED_CPU_CORES else "WARNING",
        str(cpu_count),
    )

    ram_gb = get_ram_gb()
    if ram_gb is None:
        status_line("RAM", "WARNING", "could not detect")
    else:
        status_line(
            "RAM",
            "OK" if ram_gb + RAM_WARNING_TOLERANCE_GB >= RECOMMENDED_RAM_GB else "WARNING",
            f"{ram_gb:.1f} GB",
        )

    disk_usage = shutil.disk_usage(ROOT_DIR)
    free_gb = bytes_to_gb(disk_usage.free)
    status_line(
        "Disk free",
        "OK" if free_gb >= RECOMMENDED_DISK_FREE_GB else "WARNING",
        f"{free_gb:.1f} GB at {ROOT_DIR}",
    )

    print()
    print("Project paths:")
    for relative_path in PROJECT_PATHS:
        path = ROOT_DIR / relative_path
        status_line(relative_path, "OK" if path.exists() else "MISSING")

    print()
    if missing_packages:
        print("Missing non-Torch packages:")
        for package in missing_packages:
            print(f"- {package}")
    else:
        print("Missing non-Torch packages: none")

    if torch_info["status"] != "OK":
        print()
        print("PyTorch is not installed by this tool.")
        print("Install the CPU or CUDA build that matches the target machine:")
        print("https://pytorch.org/get-started/locally/")

    if torch_info["gpus"]:
        best_vram = max(
            [gpu["memory_gb"] for gpu in torch_info["gpus"] if gpu["memory_gb"] is not None],
            default=0,
        )
        if best_vram < LARGE_MODEL_VRAM_GB:
            print()
            print(
                f"Note: {best_vram:.1f} GB VRAM is suitable for local experiments, "
                f"but large models may need about {LARGE_MODEL_VRAM_GB} GB or more."
            )

    return missing_packages


def install_missing_packages(packages):
    if not packages:
        print("No non-Torch packages to install.")
        return 0

    print()
    print("The following non-Torch packages will be installed:")
    for package in packages:
        print(f"- {package}")

    answer = input("Install missing packages now? [y/N] ").strip().lower()
    if answer not in {"y", "yes"}:
        print("Install cancelled.")
        return 1

    command = [sys.executable, "-m", "pip", "install", "-r", str(REQUIREMENTS_PATH)]
    print()
    print("Running:", " ".join(command))
    return subprocess.call(command)


def parse_args():
    parser = argparse.ArgumentParser(description="Check and optionally prepare the NucleoBench Python environment.")
    parser.add_argument(
        "--install",
        action="store_true",
        help="Ask for confirmation, then install missing non-Torch packages from tools/setup/requirements.txt.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    missing_packages = check_environment()

    if args.install:
        exit_code = install_missing_packages(missing_packages)
        if exit_code == 0:
            print()
            print("Rechecking environment after install:")
            print()
            check_environment()
        sys.exit(exit_code)

    if missing_packages:
        print()
        print("Run with --install to install missing non-Torch packages.")


if __name__ == "__main__":
    main()
