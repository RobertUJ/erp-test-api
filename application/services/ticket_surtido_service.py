"""Service for TicketSurtido business operations."""

import json
from datetime import datetime

from application.dto.ticket_surtido_dto import ActualizarEstadoTicketDTO
from core.exceptions import (
    EntityNotFoundError,
    TicketsNoCompletadosError,
    TransicionEstadoInvalidaError,
)
from domain.entities.ticket_surtido import TicketSurtido
from domain.enums.estados import EstadoOrden, EstadoTicket
from domain.repositories.numero_parte_repository import NumeroParteRepository
from domain.repositories.orden_compra_repository import OrdenCompraRepository
from domain.repositories.ticket_surtido_repository import TicketSurtidoRepository


class TicketSurtidoService:
    """Business logic for fulfillment ticket operations."""

    TRANSICIONES_VALIDAS = {
        EstadoTicket.PENDIENTE: [EstadoTicket.EN_SURTIDO],
        EstadoTicket.EN_SURTIDO: [EstadoTicket.COMPLETADO],
        EstadoTicket.COMPLETADO: [],
    }

    def __init__(
        self,
        ticket_repository: TicketSurtidoRepository,
        orden_repository: OrdenCompraRepository,
        numero_parte_repository: NumeroParteRepository,
    ):
        self.ticket_repository = ticket_repository
        self.orden_repository = orden_repository
        self.numero_parte_repository = numero_parte_repository

    def generar_tickets(self, orden_id: int) -> list[TicketSurtido]:
        """Generate fulfillment tickets for an order in EN_PROCESO state."""
        orden = self.orden_repository.get_with_items(orden_id)
        if not orden:
            raise EntityNotFoundError("OrdenCompra", orden_id)

        # Verify order is in EN_PROCESO state
        if orden.estado != EstadoOrden.EN_PROCESO:
            raise TransicionEstadoInvalidaError(
                orden.estado.value, "Generar tickets (requiere EN_PROCESO)"
            )

        # Check if tickets already exist
        existing_tickets = self.ticket_repository.get_by_orden(orden_id)
        if existing_tickets:
            return existing_tickets  # Return existing tickets instead of creating new ones

        # Create ticket with all items (single ticket since one CEDIS)
        items_data = []
        for item in orden.items:
            numero_parte = self.numero_parte_repository.get_by_id(item.numero_parte_id)
            items_data.append({
                "numero_parte_codigo": numero_parte.codigo,
                "numero_parte_descripcion": numero_parte.descripcion,
                "cantidad": item.cantidad,
                "ubicacion": numero_parte.ubicacion,
            })

        numero_ticket = self.ticket_repository.generar_numero_ticket()
        ticket = TicketSurtido(
            numero_ticket=numero_ticket,
            orden_compra_id=orden_id,
            estado=EstadoTicket.PENDIENTE,
            items_json=json.dumps(items_data),
        )
        ticket = self.ticket_repository.create(ticket)

        return [ticket]

    def obtener_por_id(self, id: int) -> TicketSurtido:
        """Get a ticket by ID."""
        entity = self.ticket_repository.get_by_id(id)
        if not entity:
            raise EntityNotFoundError("TicketSurtido", id)
        return entity

    def obtener_por_numero(self, numero_ticket: str) -> TicketSurtido:
        """Get a ticket by ticket number."""
        entity = self.ticket_repository.get_by_numero(numero_ticket)
        if not entity:
            raise EntityNotFoundError("TicketSurtido", numero_ticket)
        return entity

    def listar(self, skip: int = 0, limit: int = 100) -> list[TicketSurtido]:
        """List all tickets."""
        return self.ticket_repository.get_all(skip, limit)

    def listar_por_orden(self, orden_id: int) -> list[TicketSurtido]:
        """List all tickets for an order."""
        return self.ticket_repository.get_by_orden(orden_id)

    def listar_por_estado(
        self, estado: EstadoTicket, skip: int = 0, limit: int = 100
    ) -> list[TicketSurtido]:
        """List tickets by state."""
        return self.ticket_repository.get_by_estado(estado, skip, limit)

    def listar_pendientes(self, skip: int = 0, limit: int = 100) -> list[TicketSurtido]:
        """List pending tickets."""
        return self.ticket_repository.get_pendientes(skip, limit)

    def actualizar_estado(
        self, id: int, dto: ActualizarEstadoTicketDTO
    ) -> TicketSurtido:
        """Update ticket state."""
        ticket = self.obtener_por_id(id)
        self._verificar_transicion(ticket, dto.estado)

        ticket.estado = dto.estado
        if dto.estado == EstadoTicket.COMPLETADO:
            ticket.fecha_completado = datetime.utcnow()

        return self.ticket_repository.update(ticket)

    def completar(self, id: int) -> TicketSurtido:
        """Complete a ticket and potentially mark order as delivered.

        Note: Stock was already deducted when the order was confirmed.
        This method only updates the ticket state and checks if order should be delivered.
        """
        ticket = self.obtener_por_id(id)

        # If ticket is PENDIENTE, first move to EN_SURTIDO, then to COMPLETADO
        if ticket.estado == EstadoTicket.PENDIENTE:
            ticket.estado = EstadoTicket.EN_SURTIDO
            ticket = self.ticket_repository.update(ticket)

        self._verificar_transicion(ticket, EstadoTicket.COMPLETADO)

        ticket.estado = EstadoTicket.COMPLETADO
        ticket.fecha_completado = datetime.utcnow()
        ticket = self.ticket_repository.update(ticket)

        # Check if all tickets for the order are completed
        self._verificar_y_entregar_orden(ticket.orden_compra_id)

        return ticket

    def _verificar_transicion(
        self, ticket: TicketSurtido, estado_destino: EstadoTicket
    ) -> None:
        """Verify that the state transition is valid."""
        transiciones_permitidas = self.TRANSICIONES_VALIDAS.get(ticket.estado, [])
        if estado_destino not in transiciones_permitidas:
            raise TransicionEstadoInvalidaError(
                ticket.estado.value, estado_destino.value
            )

    def _verificar_y_entregar_orden(self, orden_id: int) -> None:
        """Check if all tickets are completed and mark order as delivered."""
        pendientes = self.ticket_repository.count_no_completados(orden_id)
        if pendientes == 0:
            orden = self.orden_repository.get_by_id(orden_id)
            if orden and orden.estado == EstadoOrden.EN_PROCESO:
                orden.estado = EstadoOrden.ENTREGADA
                orden.fecha_entrega = datetime.utcnow()
                self.orden_repository.update(orden)

    def verificar_todos_completados(self, orden_id: int) -> bool:
        """Check if all tickets for an order are completed."""
        return self.ticket_repository.count_no_completados(orden_id) == 0
