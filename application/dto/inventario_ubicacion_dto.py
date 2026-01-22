"""DTOs for InventarioUbicacion operations."""

from datetime import datetime

from pydantic import BaseModel, Field


class AsignarInventarioDTO(BaseModel):
    """DTO for assigning inventory to a location."""

    numero_parte_id: int = Field(..., ge=1)
    ubicacion_id: int = Field(..., ge=1)
    cantidad: int = Field(..., ge=1)


class ActualizarInventarioDTO(BaseModel):
    """DTO for updating inventory quantity."""

    cantidad: int = Field(..., ge=0)


class InventarioUbicacionResponseDTO(BaseModel):
    """DTO for inventory location response."""

    id: int
    numero_parte_id: int
    ubicacion_id: int
    cantidad: int
    fecha_ingreso: datetime
    created_at: datetime
    updated_at: datetime
    numero_parte_codigo: str | None = None
    numero_parte_descripcion: str | None = None
    ubicacion_codigo: str | None = None

    model_config = {"from_attributes": True}


class ProductoEnUbicacionDTO(BaseModel):
    """DTO for a product in a location."""

    inventario_id: int
    numero_parte_id: int
    numero_parte_codigo: str
    numero_parte_descripcion: str
    cantidad: int
    fecha_ingreso: datetime


class UbicacionConInventarioDTO(BaseModel):
    """DTO for a location with its inventory."""

    ubicacion_id: int
    ubicacion_codigo: str
    capacidad: int
    ocupacion_actual: int
    disponible: int
    productos: list[ProductoEnUbicacionDTO]


class UbicacionDelProductoDTO(BaseModel):
    """DTO for a location where a product is stored."""

    inventario_id: int
    ubicacion_id: int
    ubicacion_codigo: str
    cedis_nombre: str | None = None
    cantidad: int
    fecha_ingreso: datetime


class ConsumirInventarioDTO(BaseModel):
    """DTO for consuming inventory using FIFO."""

    numero_parte_id: int = Field(..., ge=1)
    cantidad: int = Field(..., ge=1)


class ConsumoFIFODetalleDTO(BaseModel):
    """DTO for FIFO consumption detail per lot."""

    inventario_id: int
    ubicacion_codigo: str
    fecha_ingreso: datetime
    cantidad_consumida: int
    cantidad_restante: int


class ConsumoFIFOResponseDTO(BaseModel):
    """DTO for FIFO consumption response."""

    numero_parte_id: int
    numero_parte_codigo: str
    cantidad_solicitada: int
    cantidad_consumida: int
    detalles: list[ConsumoFIFODetalleDTO]
