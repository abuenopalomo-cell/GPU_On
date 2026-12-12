from pydantic import BaseModel, Field
from typing import Literal

class AllocateRequest(BaseModel):
    size_bytes: int = Field(gt=0, le=4096 * 1024 * 1024)

class FreeRequest(BaseModel):
    size_bytes: int | None = Field(default=None, gt=0)

class ComputeRequest(BaseModel):
    operation: Literal["vector_add", "vector_scale", "dot"]
    a: list[float] = Field(min_length=1, max_length=100000)
    b: list[float] | None = Field(default=None, max_length=100000)
    factor: float | None = None
