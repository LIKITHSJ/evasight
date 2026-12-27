"""Bounded worker execution shared by qualification and the local API."""

import ctypes
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes

from scripts.run_phase6_guarded_diagnostics import ExtendedLimits, ProcessMemory

from .phase8_model import ROOT


class Cancelled(RuntimeError):
    """The job was cancelled before its result could be delivered."""


def resident_bytes(process):
    """Current memory of a macOS or Linux process, or None once it has ended."""
    run = subprocess.run(["ps", "-o", "rss=", "-p", str(process.pid)], capture_output=True, text=True, check=False)
    if run.stdout.strip():
        return int(run.stdout) * 1024
    if process.poll() is None:
        raise OSError("Could not read worker memory")
    return None


def run_posix_worker(payload, seconds, memory, cancel):
    """The Windows limits without a job object: the worker's own process group is watched and killed."""
    with tempfile.TemporaryFile(mode="w+b") as output:
        started = checked = time.monotonic()
        process = subprocess.Popen(
            [sys.executable, "-B", "-m", "application.phase8_worker"],
            cwd=ROOT, stdin=subprocess.PIPE, stdout=output, start_new_session=True,
        )
        peak = 0
        try:
            process.stdin.write(json.dumps(payload, allow_nan=False).encode() + b"\n")
            process.stdin.close()
            while process.poll() is None:
                if cancel is not None and cancel.is_set():
                    raise Cancelled
                now = time.monotonic()
                if now - started >= seconds:
                    raise TimeoutError("Worker exceeded deadline")
                if now - checked >= 0.1:
                    checked = now
                    peak = max(peak, resident_bytes(process) or 0)
                    if peak >= memory:
                        raise MemoryError("Worker exceeded working set")
                time.sleep(0.02)
            if process.returncode:
                raise RuntimeError("Worker failed")
            if cancel is not None and cancel.is_set():
                raise Cancelled
            output.seek(0)
            data = json.loads(output.read(1024 * 1024))
            peak = max(peak, data.pop("worker_peak_bytes"))
            if peak >= memory:
                raise MemoryError("Worker exceeded working set")
            return {**data, "wall_seconds": time.monotonic() - started, "peak_working_set_bytes": peak}
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()


def run_worker(payload, *, seconds=30, memory=2 * 1024**3, cancel=None):
    if cancel is not None and cancel.is_set():
        raise Cancelled
    if os.name != "nt":
        return run_posix_worker(payload, seconds, memory, cancel)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel.CreateJobObjectW.restype = wintypes.HANDLE
    handle = wintypes.HANDLE(kernel.CreateJobObjectW(None, None))
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    process = None
    try:
        limits = ExtendedLimits()
        limits.basic.flags = 0x200 | 0x2000
        limits.job_memory = memory
        if not kernel.SetInformationJobObject(handle, 9, ctypes.byref(limits), ctypes.sizeof(limits)):
            raise ctypes.WinError(ctypes.get_last_error())
        with tempfile.TemporaryFile(mode="w+b") as output:
            started = time.monotonic()
            process = subprocess.Popen(
                [sys.executable, "-B", "-m", "application.phase8_worker"],
                cwd=ROOT, stdin=subprocess.PIPE, stdout=output,
            )
            process_handle = wintypes.HANDLE(int(process._handle))
            if not kernel.AssignProcessToJobObject(handle, process_handle):
                raise ctypes.WinError(ctypes.get_last_error())
            process.stdin.write(json.dumps(payload, allow_nan=False).encode() + b"\n")
            process.stdin.close()
            peak = 0
            while process.poll() is None:
                if cancel is not None and cancel.is_set():
                    raise Cancelled
                if time.monotonic() - started >= seconds:
                    raise TimeoutError("Worker exceeded deadline")
                counter = ProcessMemory()
                counter.size = ctypes.sizeof(counter)
                if not psapi.GetProcessMemoryInfo(process_handle, ctypes.byref(counter), counter.size):
                    if process.poll() is None:
                        raise ctypes.WinError(ctypes.get_last_error())
                    break
                peak = max(peak, counter.peak_working_set)
                if peak >= memory:
                    raise MemoryError("Worker exceeded working set")
                time.sleep(0.02)
            if time.monotonic() - started >= seconds:
                raise TimeoutError("Worker exceeded deadline")
            if process.wait():
                raise RuntimeError("Worker failed")
            if cancel is not None and cancel.is_set():
                raise Cancelled
            output.seek(0)
            data = json.loads(output.read(1024 * 1024))
            peak = max(peak, data.pop("worker_peak_bytes"))
            if peak >= memory:
                raise MemoryError("Worker exceeded working set")
            data["wall_seconds"] = time.monotonic() - started
            data["peak_working_set_bytes"] = peak
            return data
    finally:
        kernel.CloseHandle(handle)
        if process is not None and process.poll() is None:
            process.kill()
            process.wait()
