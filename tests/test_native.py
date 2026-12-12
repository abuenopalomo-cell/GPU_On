import pytest
from backend.core.native import NativeEngine

@pytest.fixture
def engine():
    try: return NativeEngine()
    except RuntimeError: pytest.skip("Compila el motor C++ para ejecutar esta prueba.")

def test_vector_add(engine):
    assert engine.vector_add([1, 2], [3, 4]) == [4.0, 6.0]

def test_scale(engine):
    assert engine.vector_scale([2, -3], 2.5) == [5.0, -7.5]

def test_dot(engine):
    assert engine.dot([1, 2, 3], [4, 5, 6]) == 32.0
