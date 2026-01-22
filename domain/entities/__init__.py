"""Domain entities."""

from domain.entities.numero_parte import NumeroParte
from domain.entities.orden_compra import OrdenCompra
from domain.entities.orden_compra_item import OrdenCompraItem
from domain.entities.ticket_surtido import TicketSurtido
from domain.entities.inventario_ubicacion import InventarioUbicacion

__all__ = ["NumeroParte", "OrdenCompra", "OrdenCompraItem", "TicketSurtido", "InventarioUbicacion"]
