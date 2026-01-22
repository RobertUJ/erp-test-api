"""DTOs for OrdenCompra operations."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from domain.enums.estados import EstadoOrden


class CrearOrdenDTO(BaseModel):
    """DTO for creating a new order."""

    observaciones: str | None = Field(None, max_length=500)


class ActualizarOrdenDTO(BaseModel):
    """DTO for updating an order."""

    observaciones: str | None = Field(None, max_length=500)


class AgregarItemDTO(BaseModel):
    """DTO for adding an item to an order."""

    numero_parte_codigo: str = Field(..., min_length=1)
    cantidad: int = Field(..., gt=0)


class ActualizarItemDTO(BaseModel):
    """DTO for updating an order item."""

    cantidad: int = Field(..., gt=0)


class OrdenCompraItemResponseDTO(BaseModel):
    """DTO for order item response."""

    id: int
    numero_parte_id: int
    numero_parte_codigo: str
    numero_parte_descripcion: str
    cantidad: int
    precio_unitario: Decimal
    subtotal: Decimal

    model_config = {"from_attributes": True}


class OrdenCompraResponseDTO(BaseModel):
    """DTO for order response with items."""

    id: int
    numero_orden: str
    estado: EstadoOrden
    total: Decimal
    observaciones: str | None
    fecha_creacion: datetime
    fecha_confirmacion: datetime | None
    fecha_entrega: datetime | None
    items: list[OrdenCompraItemResponseDTO] = []

    model_config = {"from_attributes": True}


class OrdenCompraListResponseDTO(BaseModel):
    """DTO for order list response (without items)."""

    id: int
    numero_orden: str
    estado: EstadoOrden
    total: Decimal
    observaciones: str | None
    fecha_creacion: datetime
    fecha_confirmacion: datetime | None
    fecha_entrega: datetime | None

    model_config = {"from_attributes": True}
