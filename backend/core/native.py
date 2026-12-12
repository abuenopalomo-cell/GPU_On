from __future__ import annotations
import ctypes
import os
from pathlib import Path
from typing import Sequence

class NativeEngine:
    def __init__(self, library_path: str | None = None):
        candidates = []
        if library_path: candidates.append(Path(library_path))
        env_path = os.getenv("GPU_ON_NATIVE_LIB")
        if env_path: candidates.append(Path(env_path))
        base = Path(__file__).resolve().parent
        candidates += [base / "build" / "libgpu_on_engine.so", base / "libgpu_on_engine.so", base.parent / "lib" / "libgpu_on_engine.so"]
        lib = next((p for p in candidates if p.is_file()), None)
        if lib is None: raise RuntimeError("No se encuentra libgpu_on_engine.so. Ejecuta scripts/build.sh o configura GPU_ON_NATIVE_LIB.")
        self.lib = ctypes.CDLL(str(lib))
        ptr = ctypes.POINTER(ctypes.c_double)
        self.lib.gpu_on_vector_add.argtypes=[ptr,ptr,ptr,ctypes.c_size_t]; self.lib.gpu_on_vector_add.restype=ctypes.c_int
        self.lib.gpu_on_vector_scale.argtypes=[ptr,ctypes.c_double,ptr,ctypes.c_size_t]; self.lib.gpu_on_vector_scale.restype=ctypes.c_int
        self.lib.gpu_on_dot.argtypes=[ptr,ptr,ptr,ctypes.c_size_t]; self.lib.gpu_on_dot.restype=ctypes.c_int
        self.lib.gpu_on_matrix_multiply.argtypes=[ptr,ptr,ptr,ctypes.c_size_t,ctypes.c_size_t,ctypes.c_size_t]
        self.lib.gpu_on_matrix_multiply.restype=ctypes.c_int

    @staticmethod
    def _array(values: Sequence[float]):
        if not values: raise ValueError("El vector no puede estar vacío.")
        return (ctypes.c_double * len(values))(*[float(x) for x in values])

    def vector_add(self,a,b):
        if len(a)!=len(b): raise ValueError("Los vectores deben tener la misma longitud.")
        aa,bb=self._array(a),self._array(b); out=(ctypes.c_double*len(a))()
        rc=self.lib.gpu_on_vector_add(aa,bb,out,len(a))
        if rc: raise RuntimeError(f"El motor nativo devolvió {rc}")
        return list(out)

    def vector_scale(self,a,factor):
        aa=self._array(a); out=(ctypes.c_double*len(a))()
        rc=self.lib.gpu_on_vector_scale(aa,float(factor),out,len(a))
        if rc: raise RuntimeError(f"El motor nativo devolvió {rc}")
        return list(out)

    def dot(self,a,b):
        if len(a)!=len(b): raise ValueError("Los vectores deben tener la misma longitud.")
        aa,bb=self._array(a),self._array(b); result=ctypes.c_double()
        rc=self.lib.gpu_on_dot(aa,bb,ctypes.byref(result),len(a))
        if rc: raise RuntimeError(f"El motor nativo devolvió {rc}")
        return float(result.value)

    def matrix_multiply(self,a,b):
        if not a or not b or not a[0] or not b[0]: raise ValueError("Las matrices no pueden estar vacías.")
        rows,inner,cols=len(a),len(a[0]),len(b[0])
        if any(len(row)!=inner for row in a) or any(len(row)!=cols for row in b): raise ValueError("Las matrices deben ser rectangulares.")
        if len(b)!=inner: raise ValueError("Dimensiones incompatibles: columnas de A deben coincidir con filas de B.")
        aa=self._array([v for row in a for v in row]); bb=self._array([v for row in b for v in row])
        out=(ctypes.c_double*(rows*cols))()
        rc=self.lib.gpu_on_matrix_multiply(aa,bb,out,rows,inner,cols)
        if rc: raise RuntimeError(f"El motor nativo devolvió {rc}")
        flat=list(out)
        return [flat[i*cols:(i+1)*cols] for i in range(rows)]
