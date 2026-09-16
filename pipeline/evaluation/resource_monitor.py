import csv
import ctypes
import os
import subprocess
import time


class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("cb", ctypes.c_ulong),
        ("PageFaultCount", ctypes.c_ulong),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


def _get_ram_mb():
    if os.name == "nt":
        counters = PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
        handle = ctypes.windll.kernel32.GetCurrentProcess()

        psapi = ctypes.WinDLL("psapi.dll")
        psapi.GetProcessMemoryInfo.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(PROCESS_MEMORY_COUNTERS),
            ctypes.c_ulong,
        ]
        psapi.GetProcessMemoryInfo.restype = ctypes.c_int

        success = psapi.GetProcessMemoryInfo(
            handle,
            ctypes.byref(counters),
            counters.cb,
        )

        if success:
            return counters.WorkingSetSize / (1024 * 1024)

    try:
        import resource

        usage = resource.getrusage(resource.RUSAGE_SELF)
        if os.name == "posix":
            return usage.ru_maxrss / 1024
    except (ImportError, AttributeError):
        pass

    return None


def _get_gpu_memory_mb():
    try:
        import torch

        if not torch.cuda.is_available():
            return None, None

        current = torch.cuda.memory_allocated() / (1024 * 1024)
        peak = torch.cuda.max_memory_allocated() / (1024 * 1024)
        return current, peak
    except Exception:
        return None, None


def _get_gpu_percent():
    try:
        creation_flags = (
            getattr(subprocess, "CREATE_NO_WINDOW", 0)
            if os.name == "nt"
            else 0
        )
        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=utilization.gpu",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            check=True,
            text=True,
            timeout=2,
            creationflags=creation_flags,
        )
        first_value = result.stdout.strip().splitlines()[0]
        return float(first_value)
    except Exception:
        return None


class ResourceMonitor:
    def __init__(self, output_path, epoch="", sample_interval=1, include_epoch=True):
        self.output_path = output_path
        self.epoch = epoch
        self.include_epoch = include_epoch
        self.sample_interval = max(1, sample_interval)
        self.cpu_count = os.cpu_count() or 1
        self.start_wall_time = None
        self.last_wall_time = None
        self.last_process_time = None
        self.rows = []

    def start(self):
        self.start_wall_time = time.perf_counter()
        self.last_wall_time = self.start_wall_time
        self.last_process_time = time.process_time()
        self.sample(index=0, force=True)

    def sample(self, index, force=False):
        if not force and index % self.sample_interval != 0:
            return

        now = time.perf_counter()
        process_now = time.process_time()

        wall_delta = now - self.last_wall_time
        process_delta = process_now - self.last_process_time
        cpu_percent = 0.0

        if wall_delta > 0:
            cpu_percent = (process_delta / wall_delta / self.cpu_count) * 100

        ram_mb = _get_ram_mb()
        gpu_percent = _get_gpu_percent()
        gpu_memory_mb, gpu_peak_memory_mb = _get_gpu_memory_mb()

        row = {
            "index": index,
            "elapsed_seconds": now - self.start_wall_time,
            "cpu_percent": cpu_percent,
            "ram_mb": ram_mb if ram_mb is not None else "",
            "gpu_percent": gpu_percent if gpu_percent is not None else "",
            "gpu_memory_mb": gpu_memory_mb if gpu_memory_mb is not None else "",
            "gpu_peak_memory_mb": gpu_peak_memory_mb if gpu_peak_memory_mb is not None else "",
        }

        if self.include_epoch:
            row["epoch"] = self.epoch

        self.rows.append(row)

        self.last_wall_time = now
        self.last_process_time = process_now

    def stop(self, index):
        self.sample(index=index, force=True)
        self.save()

    def save(self):
        if not self.rows:
            return

        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        write_header = not os.path.exists(self.output_path)

        with open(self.output_path, "a", newline="") as csv_file:
            fieldnames = ["index"]

            if self.include_epoch:
                fieldnames.append("epoch")

            fieldnames.extend([
                "elapsed_seconds",
                "cpu_percent",
                "ram_mb",
                "gpu_percent",
                "gpu_memory_mb",
                "gpu_peak_memory_mb",
            ])
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)

            if write_header:
                writer.writeheader()

            writer.writerows(self.rows)
