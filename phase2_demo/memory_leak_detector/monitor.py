import ctypes
import os
import random
import time
from dataclasses import dataclass


@dataclass
class MonitorData:
    second: int
    memory_mb: float
    cpu_percent: float
    score: int
    leak: bool


class CState(ctypes.Structure):
    _fields_ = [
        ("second", ctypes.c_int),
        ("memory_mb", ctypes.c_double),
        ("cpu_percent", ctypes.c_double),
        ("random_state", ctypes.c_uint),
        ("history_size", ctypes.c_int),
        ("count", ctypes.c_int),
        ("memory_history", ctypes.POINTER(ctypes.c_double)),
    ]


class CData(ctypes.Structure):
    _fields_ = [
        ("second", ctypes.c_int),
        ("memory_mb", ctypes.c_double),
        ("cpu_percent", ctypes.c_double),
        ("score", ctypes.c_int),
        ("leak", ctypes.c_int),
    ]


def load_library():
    dll_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "c_core",
        "monitor_core.dll",
    )
    if not os.path.exists(dll_path):
        return None
    try:
        library = ctypes.CDLL(dll_path)
    except OSError:
        return None

    library.init_monitor.argtypes = [ctypes.POINTER(CState), ctypes.c_uint]
    library.init_monitor.restype = ctypes.c_int
    library.free_monitor.argtypes = [ctypes.POINTER(CState)]
    library.free_monitor.restype = None
    library.next_monitor_data.argtypes = [ctypes.POINTER(CState), ctypes.c_double, ctypes.POINTER(CData)]
    library.next_monitor_data.restype = ctypes.c_int
    return library


LIBRARY = load_library()


class Monitor:
    def __init__(self) -> None:
        self.use_c = LIBRARY is not None
        self.closed = False

        if self.use_c:
            self.state = CState()
            ok = LIBRARY.init_monitor(ctypes.byref(self.state), int(time.time()))
            if ok:
                return
            self.use_c = False

        self.second = 0
        self.memory_mb = 240.0
        self.cpu_percent = 25.0
        self.history_size = 5
        self.memory_history = []

    def close(self) -> None:
        if self.closed:
            return
        self.closed = True
        if self.use_c:
            LIBRARY.free_monitor(ctypes.byref(self.state))

    def next_data(self, threshold: float = 500.0) -> MonitorData:
        if self.use_c:
            data = CData()
            ok = LIBRARY.next_monitor_data(ctypes.byref(self.state), threshold, ctypes.byref(data))
            if ok:
                return MonitorData(
                    second=data.second,
                    memory_mb=data.memory_mb,
                    cpu_percent=data.cpu_percent,
                    score=data.score,
                    leak=bool(data.leak),
                )

        self.second += 1
        self.memory_mb += random.uniform(-4.0, 10.0)
        self.cpu_percent += random.uniform(-3.0, 7.0)
        self.memory_mb = max(180.0, min(700.0, self.memory_mb))
        self.cpu_percent = max(5.0, min(100.0, self.cpu_percent))

        self.memory_history.append(self.memory_mb)
        if len(self.memory_history) > self.history_size:
            self.memory_history.pop(0)

        score = self.calculate_score(threshold)
        return MonitorData(
            second=self.second,
            memory_mb=self.memory_mb,
            cpu_percent=self.cpu_percent,
            score=score,
            leak=score >= 60,
        )

    def calculate_score(self, threshold: float) -> int:
        score = 0
        average_memory = sum(self.memory_history) / len(self.memory_history)

        if self.memory_mb > threshold:
            score += 40
        if self.cpu_percent > 70.0:
            score += 20
        if average_memory > threshold * 0.90:
            score += 20
        if len(self.memory_history) >= 2 and self.memory_history[-1] > self.memory_history[0]:
            score += 20

        return min(score, 100)
