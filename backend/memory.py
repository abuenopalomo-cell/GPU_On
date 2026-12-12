from __future__ import annotations
import threading
from pathlib import Path

MIB = 1024 * 1024

class VirtualMemory:
    """Reserva lógica respaldada por un archivo disperso; no reserva RAM física."""
    def __init__(self, path: str, max_mib: int = 4096):
        if not isinstance(max_mib, int) or not 1 <= max_mib <= 4096:
            raise ValueError("max_mib debe estar entre 1 y 4096.")
        self.path = Path(path)
        self.max_bytes = max_mib * MIB
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(exist_ok=True)
        self._lock = threading.Lock()

    def info(self) -> dict:
        with self._lock:
            return self.info_unlocked()

    def _allocated_bytes(self) -> int:
        try:
            st = self.path.stat()
            return getattr(st, "st_blocks", 0) * 512
        except OSError:
            return 0

    def allocate(self, size_bytes: int) -> dict:
        if not isinstance(size_bytes, int) or isinstance(size_bytes, bool) or size_bytes <= 0:
            raise ValueError("size_bytes debe ser un entero positivo.")
        with self._lock:
            current = self.path.stat().st_size
            target = current + size_bytes
            if target > self.max_bytes:
                raise ValueError(f"Se supera la capacidad lógica de {self.max_bytes // MIB} MiB.")
            with self.path.open("r+b") as f:
                f.truncate(target)
            return self.info_unlocked()

    def free(self, size_bytes: int | None = None) -> dict:
        with self._lock:
            current = self.path.stat().st_size
            if size_bytes is None:
                target = 0
            else:
                if not isinstance(size_bytes, int) or isinstance(size_bytes, bool) or size_bytes <= 0:
                    raise ValueError("size_bytes debe ser un entero positivo.")
                target = max(0, current - size_bytes)
            with self.path.open("r+b") as f:
                f.truncate(target)
            return self.info_unlocked()

    def info_unlocked(self) -> dict:
        logical = self.path.stat().st_size
        return {
            "capacity_mib": self.max_bytes // MIB,
            "reserved_bytes": logical,
            "reserved_mib": round(logical / MIB, 3),
            "allocated_disk_bytes_estimate": self._allocated_bytes(),
            "backing_file": str(self.path),
            "kind": "file_backed_sparse_logical_reservation",
        }
