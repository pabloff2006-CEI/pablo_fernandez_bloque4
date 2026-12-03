"""Modelos de dominio y esquemas de validación"""

from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict, Field

@dataclass
class Item:
    """Será un elemento del catalogo"""

    id: int
    nombre: str
    descripcion: str
    categoria:str

class ItemCreate(BaseModel):
    """Datos necesarios para crear un item"""

    nombre: str = Field(min_length=1, max_length= 150)
    descripcion: str = Field(min_length=1, max_length= 1000)
    categoria: str = Field(min_length=1, max_length= 100)


class ItemResponse(BaseModel):
    """Datos de respuesta de un item"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    descripcion: str
    categoria: str