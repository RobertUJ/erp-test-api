"""Repository interfaces."""

from domain.repositories.base_repository import BaseRepository
from domain.repositories.numero_parte_repository import NumeroParteRepository
from domain.repositories.orden_compra_repository import OrdenCompraRepository
from domain.repositories.ticket_surtido_repository import TicketSurtidoRepository
from domain.repositories.inventario_ubicacion_repository import InventarioUbicacionRepository

__all__ = [
    "BaseRepository",
    "NumeroParteRepository",
    "OrdenCompraRepository",
    "TicketSurtidoRepository",
    "InventarioUbicacionRepository",
]
