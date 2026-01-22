"""DTOs for NumeroParte operations."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from domain.enums.estados import UnidadMedida


class CrearNumeroParteDTO(BaseModel):
    """DTO for creating a new part number."""

    codigo: str = Field(..., min_length=1, max_length=50)
    descripcion: str = Field(..., min_length=1, max_length=255)
    precio: Decimal = Field(default=Decimal("0.00"), ge=0)
    unidad_medida: UnidadMedida = Field(default=UnidadMedida.PIEZA)


class ActualizarNumeroParteDTO(BaseModel):
    """DTO for updating a part number."""

    descripcion: str | None = Field(None, min_length=1, max_length=255)
    precio: Decimal | None = Field(None, ge=0)
    unidad_medida: UnidadMedida | None = None
    activo: bool | None = None


class NumeroParteResponseDTO(BaseModel):
    """DTO for part number response."""

    id: int
    codigo: str
    descripcion: str
    stock: int = Field(default=0, description="Stock calculado desde InventarioUbicacion")
    precio: Decimal
    unidad_medida: UnidadMedida
    activo: bool
    created_at: datetime
    updated_at: datetime
