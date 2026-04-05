from pydantic import BaseModel, Field, EmailStr
from typing import Optional


class ClienteBase(BaseModel):
    nombre: str = Field(..., min_length=2, example="Juan")
    apellido: str = Field(..., min_length=2, example="Pérez")
    email: EmailStr = Field(..., example="juan.perez@mail.com")
    telefono: str = Field(..., pattern=r"^\+?\d{7,15}$", example="+5491122334455")
    credito_maximo: float = Field(gt=0, example=10000.0)
    activo: bool = True


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=2)
    apellido: Optional[str] = Field(None, min_length=2)
    email: Optional[EmailStr] = None
    telefono: Optional[str] = Field(None, pattern=r"^\+?\d{7,15}$")
    credito_maximo: Optional[float] = Field(None, gt=0)
    activo: Optional[bool] = None


class ClienteRead(ClienteBase):
    id: int


class ClienteCreditoResponse(BaseModel):
    id: int
    nombre: str
    apellido: str
    credito_maximo: float
    credito_disponible: float
    deuda_actual: float
    puede_operar: bool
