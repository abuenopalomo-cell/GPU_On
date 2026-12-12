from backend.memory import VirtualMemory,MIB
import pytest
def test_allocate_and_free(tmp_path):
    vm=VirtualMemory(str(tmp_path/"mem.bin"),4)
    assert vm.info()["reserved_bytes"]==0
    vm.allocate(2*MIB); assert vm.info()["reserved_bytes"]==2*MIB
    vm.free(MIB); assert vm.info()["reserved_bytes"]==MIB
    vm.free(); assert vm.info()["reserved_bytes"]==0
def test_limit(tmp_path):
    vm=VirtualMemory(str(tmp_path/"mem.bin"),1)
    with pytest.raises(ValueError): vm.allocate(2*MIB)
def test_memory_read_write(tmp_path):
    vm=VirtualMemory(str(tmp_path/"mem.bin"),1); vm.allocate(64)
    vm.write(8,b"GPU_On v0.2")
    assert vm.read(8,11)==b"GPU_On v0.2"
def test_memory_bounds(tmp_path):
    vm=VirtualMemory(str(tmp_path/"mem.bin"),1); vm.allocate(4)
    with pytest.raises(ValueError): vm.write(2,b"123")
    with pytest.raises(ValueError): vm.read(0,5)
