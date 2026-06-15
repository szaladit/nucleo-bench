import csv
import ctypes
import os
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


class ResourceMonitor:
    def __init__(self, output_path, stage, split="", epoch="", sample_interval=1):
        self.output_path = output_path
        self.stage = stage
        self.split = split
        self.epoch = epoch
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
        self.sample(step=0, force=True)

    def sample(self, step, force=False):
        if not force and step % self.sample_interval != 0:
            return

        now = time.perf_counter()
        process_now = time.process_time()

        wall_delta = now - self.last_wall_time
        process_delta = process_now - self.last_process_time
        cpu_percent = 0.0

        if wall_delta > 0:
            cpu_percent = (process_delta / wall_delta / self.cpu_count) * 100

        ram_mb = _get_ram_mb()
        gpu_memory_mb, gpu_peak_memory_mb = _get_gpu_memory_mb()

        self.rows.append({
            "stage": self.stage,
            "split": self.split,
            "epoch": self.epoch,
            "step": step,
            "elapsed_seconds": now - self.start_wall_time,
            "cpu_percent": cpu_percent,
            "ram_mb": ram_mb if ram_mb is not None else "",
            "gpu_memory_mb": gpu_memory_mb if gpu_memory_mb is not None else "",
            "gpu_peak_memory_mb": gpu_peak_memory_mb if gpu_peak_memory_mb is not None else "",
        })

        self.last_wall_time = now
        self.last_process_time = process_now

    def stop(self, step):
        self.sample(step=step, force=True)
        self.save()

    def save(self):
        if not self.rows:
            return

        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        write_header = not os.path.exists(self.output_path)

        with open(self.output_path, "a", newline="") as csv_file:
            fieldnames = [
                "stage",
                "split",
                "epoch",
                "step",
                "elapsed_seconds",
                "cpu_percent",
                "ram_mb",
                "gpu_memory_mb",
                "gpu_peak_memory_mb",
            ]
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)

            if write_header:
                writer.writeheader()

            writer.writerows(self.rows)
