"""DTOs for TicketSurtido operations."""

from datetime import datetime

from pydantic import BaseModel, Field

from domain.enums.estados import EstadoTicket


class ActualizarEstadoTicketDTO(BaseModel):
    """DTO for updating ticket state."""

    estado: EstadoTicket


class UbicacionFIFODTO(BaseModel):
    """DTO for location info in FIFO order."""

    ubicacion_id: int
    cantidad: int
    fecha_ingreso: str


class TicketItemDTO(BaseModel):
    """DTO for an item within a ticket."""

    numero_parte_id: int | None = None
    numero_parte_codigo: str
    numero_parte_descripcion: str
    cantidad: int
    ubicaciones_fifo: list[UbicacionFIFODTO] = []


class TicketSurtidoResponseDTO(BaseModel):
    """DTO for ticket response."""

    id: int
    numero_ticket: str
    orden_compra_id: int
    numero_orden: str | None = None
    estado: EstadoTicket
    items: list[TicketItemDTO] = []
    fecha_generacion: datetime
    fecha_completado: datetime | None

    model_config = {"from_attributes": True}
