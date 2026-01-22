"""Data Transfer Objects (DTOs) for API requests and responses."""

from application.dto.numero_parte_dto import (
    CrearNumeroParteDTO,
    ActualizarNumeroParteDTO,
    NumeroParteResponseDTO,
)
from application.dto.orden_compra_dto import (
    CrearOrdenDTO,
    ActualizarOrdenDTO,
    AgregarItemDTO,
    ActualizarItemDTO,
    OrdenCompraItemResponseDTO,
    OrdenCompraResponseDTO,
    OrdenCompraListResponseDTO,
)
from application.dto.ticket_surtido_dto import (
    TicketSurtidoResponseDTO,
    ActualizarEstadoTicketDTO,
)

__all__ = [
    "CrearNumeroParteDTO",
    "ActualizarNumeroParteDTO",
    "NumeroParteResponseDTO",
    "CrearOrdenDTO",
    "ActualizarOrdenDTO",
    "AgregarItemDTO",
    "ActualizarItemDTO",
    "OrdenCompraItemResponseDTO",
    "OrdenCompraResponseDTO",
    "OrdenCompraListResponseDTO",
    "TicketSurtidoResponseDTO",
    "ActualizarEstadoTicketDTO",
]
