from pydantic import BaseModel, Field
from typing import Literal
class AllocateRequest(BaseModel):
    size_bytes:int=Field(gt=0,le=4096*1024*1024)
class FreeRequest(BaseModel):
    size_bytes:int|None=Field(default=None,gt=0)
class MemoryWriteRequest(BaseModel):
    offset_bytes:int=Field(ge=0,le=4096*1024*1024)
    data_base64:str=Field(min_length=4,max_length=1398104)
class MemoryReadRequest(BaseModel):
    offset_bytes:int=Field(ge=0,le=4096*1024*1024)
    length_bytes:int=Field(gt=0,le=1024*1024)
class ComputeRequest(BaseModel):
    operation:Literal["vector_add","vector_scale","dot"]
    a:list[float]=Field(min_length=1,max_length=100000)
    b:list[float]|None=Field(default=None,max_length=100000)
    factor:float|None=None
class MatrixMultiplyRequest(BaseModel):
    a:list[list[float]]=Field(min_length=1,max_length=256)
    b:list[list[float]]=Field(min_length=1,max_length=256)
