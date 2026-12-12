import pytest
from backend.core.native import NativeEngine
@pytest.fixture
def engine():
    try: return NativeEngine()
    except RuntimeError: pytest.skip("Compila el motor C++ para ejecutar esta prueba.")
def test_vector_add(engine): assert engine.vector_add([1,2],[3,4])==[4.0,6.0]
def test_scale(engine): assert engine.vector_scale([2,-3],2.5)==[5.0,-7.5]
def test_dot(engine): assert engine.dot([1,2,3],[4,5,6])==32.0
def test_matrix_multiply(engine):
    assert engine.matrix_multiply([[1,2,3],[4,5,6]],[[7,8],[9,10],[11,12]])==[[58.0,64.0],[139.0,154.0]]
def test_matrix_multiply_rejects_bad_dimensions(engine):
    with pytest.raises(ValueError): engine.matrix_multiply([[1,2]],[[1,2]])
