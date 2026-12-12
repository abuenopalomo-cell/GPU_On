from __future__ import annotations
import threading
from pathlib import Path
MIB=1024*1024
MAX_IO_BYTES=1024*1024

class VirtualMemory:
    """Memoria lógica respaldada por archivo; no reserva RAM física."""
    def __init__(self,path:str,max_mib:int=4096):
        if not isinstance(max_mib,int) or isinstance(max_mib,bool) or not 1<=max_mib<=4096: raise ValueError("max_mib debe estar entre 1 y 4096.")
        self.path=Path(path); self.max_bytes=max_mib*MIB
        self.path.parent.mkdir(parents=True,exist_ok=True); self.path.touch(exist_ok=True)
        self._lock=threading.Lock()

    def info(self):
        with self._lock: return self.info_unlocked()

    def _allocated_bytes(self):
        try: return getattr(self.path.stat(),"st_blocks",0)*512
        except OSError: return 0

    def allocate(self,size_bytes):
        if not isinstance(size_bytes,int) or isinstance(size_bytes,bool) or size_bytes<=0: raise ValueError("size_bytes debe ser un entero positivo.")
        with self._lock:
            target=self.path.stat().st_size+size_bytes
            if target>self.max_bytes: raise ValueError(f"Se supera la capacidad lógica de {self.max_bytes//MIB} MiB.")
            with self.path.open("r+b") as f: f.truncate(target)
            return self.info_unlocked()

    def free(self,size_bytes=None):
        with self._lock:
            current=self.path.stat().st_size
            if size_bytes is None: target=0
            else:
                if not isinstance(size_bytes,int) or isinstance(size_bytes,bool) or size_bytes<=0: raise ValueError("size_bytes debe ser un entero positivo.")
                target=max(0,current-size_bytes)
            with self.path.open("r+b") as f: f.truncate(target)
            return self.info_unlocked()

    def write(self,offset_bytes,data):
        if not isinstance(offset_bytes,int) or isinstance(offset_bytes,bool) or offset_bytes<0: raise ValueError("offset_bytes debe ser un entero no negativo.")
        if not isinstance(data,bytes) or not data or len(data)>MAX_IO_BYTES: raise ValueError("data debe contener entre 1 byte y 1 MiB.")
        with self._lock:
            if offset_bytes+len(data)>self.path.stat().st_size: raise ValueError("La escritura supera la memoria reservada.")
            with self.path.open("r+b") as f:
                f.seek(offset_bytes); f.write(data); f.flush()
            return {"written_bytes":len(data),"offset_bytes":offset_bytes}

    def read(self,offset_bytes,length_bytes):
        if not isinstance(offset_bytes,int) or isinstance(offset_bytes,bool) or offset_bytes<0: raise ValueError("offset_bytes debe ser un entero no negativo.")
        if not isinstance(length_bytes,int) or isinstance(length_bytes,bool) or not 1<=length_bytes<=MAX_IO_BYTES: raise ValueError("length_bytes debe estar entre 1 byte y 1 MiB.")
        with self._lock:
            if offset_bytes+length_bytes>self.path.stat().st_size: raise ValueError("La lectura supera la memoria reservada.")
            with self.path.open("rb") as f: f.seek(offset_bytes); return f.read(length_bytes)

    def info_unlocked(self):
        logical=self.path.stat().st_size
        return {"capacity_mib":self.max_bytes//MIB,"reserved_bytes":logical,"reserved_mib":round(logical/MIB,3),"allocated_disk_bytes_estimate":self._allocated_bytes(),"backing_file":str(self.path),"kind":"file_backed_sparse_logical_reservation"}
