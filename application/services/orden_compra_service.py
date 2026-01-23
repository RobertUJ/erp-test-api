"""Service for OrdenCompra business operations."""

import json
from datetime import datetime
from decimal import Decimal

from application.dto.orden_compra_dto import (
    ActualizarItemDTO,
    ActualizarOrdenDTO,
    AgregarItemDTO,
    CrearOrdenDTO,
)
from core.exceptions import (
    EntityNotFoundError,
    OrdenNoModificableError,
    OrdenVaciaError,
    StockInsuficienteError,
    TransicionEstadoInvalidaError,
)
from domain.entities.orden_compra import OrdenCompra
from domain.entities.orden_compra_item import OrdenCompraItem
from domain.entities.ticket_surtido import TicketSurtido
from domain.enums.estados import EstadoOrden, EstadoTicket
from domain.repositories.numero_parte_repository import NumeroParteRepository
from domain.repositories.orden_compra_repository import OrdenCompraRepository
from domain.repositories.inventario_ubicacion_repository import InventarioUbicacionRepository
from domain.repositories.ticket_surtido_repository import TicketSurtidoRepository


class OrdenCompraService:
    """Business logic for purchase order operations."""

    TRANSICIONES_VALIDAS = {
        EstadoOrden.BORRADOR: [EstadoOrden.CONFIRMADA],
        EstadoOrden.CONFIRMADA: [EstadoOrden.EN_PROCESO],
        EstadoOrden.EN_PROCESO: [EstadoOrden.ENTREGADA],
        EstadoOrden.ENTREGADA: [],
    }

    def __init__(
        self,
        orden_repository: OrdenCompraRepository,
        numero_parte_repository: NumeroParteRepository,
        inventario_ubicacion_repository: InventarioUbicacionRepository,
        ticket_repository: TicketSurtidoRepository,
    ):
        self.orden_repository = orden_repository
        self.numero_parte_repository = numero_parte_repository
        self.inventario_repo = inventario_ubicacion_repository
        self.ticket_repository = ticket_repository

    def _get_stock(self, numero_parte_id: int) -> int:
        """Get calculated stock for a part number from all locations."""
        if not self.inventario_repo:
            return 0
        return self.inventario_repo.get_stock_by_numero_parte_id(numero_parte_id)

    def crear(self, dto: CrearOrdenDTO) -> OrdenCompra:
        """Create a new purchase order in BORRADOR state."""
        numero_orden = self.orden_repository.generar_numero_orden()
        entity = OrdenCompra(
            numero_orden=numero_orden,
            estado=EstadoOrden.BORRADOR,
            observaciones=dto.observaciones,
        )
        return self.orden_repository.create(entity)

    def obtener_por_id(self, id: int) -> OrdenCompra:
        """Get an order by ID."""
        entity = self.orden_repository.get_by_id(id)
        if not entity:
            raise EntityNotFoundError("OrdenCompra", id)
        return entity

    def obtener_con_items(self, id: int) -> OrdenCompra:
        """Get an order with all its items."""
        entity = self.orden_repository.get_with_items(id)
        if not entity:
            raise EntityNotFoundError("OrdenCompra", id)
        return entity

    def obtener_por_numero(self, numero_orden: str) -> OrdenCompra:
        """Get an order by order number."""
        entity = self.orden_repository.get_by_numero(numero_orden)
        if not entity:
            raise EntityNotFoundError("OrdenCompra", numero_orden)
        return entity

    def listar(
        self, estado: EstadoOrden | None = None, skip: int = 0, limit: int = 100
    ) -> list[OrdenCompra]:
        """List orders, optionally filtered by state."""
        if estado:
            return self.orden_repository.get_by_estado(estado, skip, limit)
        return self.orden_repository.get_all(skip, limit)

    def actualizar(self, id: int, dto: ActualizarOrdenDTO) -> OrdenCompra:
        """Update an order (only in BORRADOR state)."""
        entity = self.obtener_por_id(id)
        self._verificar_modificable(entity)

        if dto.observaciones is not None:
            entity.observaciones = dto.observaciones

        return self.orden_repository.update(entity)

    def eliminar(self, id: int) -> bool:
        """Delete an order (only in BORRADOR state)."""
        entity = self.obtener_por_id(id)
        self._verificar_modificable(entity)
        return self.orden_repository.delete(id)

    def agregar_item(self, orden_id: int, dto: AgregarItemDTO) -> OrdenCompraItem:
        """Add an item to an order after verifying stock."""
        orden = self.obtener_por_id(orden_id)
        self._verificar_modificable(orden)

        # Get and validate part number
        numero_parte = self.numero_parte_repository.get_by_codigo(dto.numero_parte_codigo)
        if not numero_parte:
            raise EntityNotFoundError("NumeroParte", dto.numero_parte_codigo)

        if not numero_parte.activo:
            raise EntityNotFoundError("NumeroParte", dto.numero_parte_codigo)

        # Verify stock availability
        stock = self._get_stock(numero_parte.id)
        if stock < dto.cantidad:
            raise StockInsuficienteError(
                dto.numero_parte_codigo, dto.cantidad, stock
            )

        # Create item
        subtotal = numero_parte.precio * dto.cantidad
        item = OrdenCompraItem(
            orden_compra_id=orden_id,
            numero_parte_id=numero_parte.id,
            cantidad=dto.cantidad,
            precio_unitario=numero_parte.precio,
            subtotal=subtotal,
        )
        item = self.orden_repository.add_item(item)

        # Update order total
        self._recalcular_total(orden_id)

        return item

    def actualizar_item(
        self, orden_id: int, item_id: int, dto: ActualizarItemDTO
    ) -> OrdenCompraItem:
        """Update an order item quantity."""
        orden = self.obtener_por_id(orden_id)
        self._verificar_modificable(orden)

        item = self.orden_repository.get_item(item_id)
        if not item or item.orden_compra_id != orden_id:
            raise EntityNotFoundError("OrdenCompraItem", item_id)

        # Get part number to verify stock
        numero_parte = self.numero_parte_repository.get_by_id(item.numero_parte_id)
        stock = self._get_stock(numero_parte.id)
        if stock < dto.cantidad:
            raise StockInsuficienteError(
                numero_parte.codigo, dto.cantidad, stock
            )

        item.cantidad = dto.cantidad
        item.subtotal = item.precio_unitario * dto.cantidad
        item = self.orden_repository.update_item(item)

        # Update order total
        self._recalcular_total(orden_id)

        return item

    def eliminar_item(self, orden_id: int, item_id: int) -> bool:
        """Remove an item from an order."""
        orden = self.obtener_por_id(orden_id)
        self._verificar_modificable(orden)

        item = self.orden_repository.get_item(item_id)
        if not item or item.orden_compra_id != orden_id:
            raise EntityNotFoundError("OrdenCompraItem", item_id)

        result = self.orden_repository.remove_item(item_id)
        if result:
            self._recalcular_total(orden_id)
        return result

    def confirmar(self, id: int) -> OrdenCompra:
        """Confirm an order (BORRADOR -> CONFIRMADA).

        This method verifies stock availability across all locations.
        Stock deduction from specific locations should be managed via
        InventarioUbicacion when items are physically picked.
        """
        orden = self.obtener_con_items(id)
        self._verificar_transicion(orden, EstadoOrden.CONFIRMADA)

        # Verify order has items
        if not orden.items:
            raise OrdenVaciaError(orden.numero_orden)

        # Verify all items have sufficient stock
        for item in orden.items:
            numero_parte = self.numero_parte_repository.get_by_id(item.numero_parte_id)
            stock = self._get_stock(numero_parte.id)
            if stock < item.cantidad:
                raise StockInsuficienteError(
                    numero_parte.codigo, item.cantidad, stock
                )

        # Note: Stock deduction is now handled via InventarioUbicacion
        # when items are physically picked from specific locations

        orden.estado = EstadoOrden.CONFIRMADA
        orden.fecha_confirmacion = datetime.utcnow()
        return self.orden_repository.update(orden)

    def procesar(self, id: int) -> OrdenCompra:
        """Process an order (CONFIRMADA -> EN_PROCESO) and generate fulfillment ticket."""
        orden = self.obtener_con_items(id)
        self._verificar_transicion(orden, EstadoOrden.EN_PROCESO)

        orden.estado = EstadoOrden.EN_PROCESO
        orden = self.orden_repository.update(orden)

        # Automatically generate fulfillment ticket
        self._generar_ticket(orden)

        return orden

    def _generar_ticket(self, orden: OrdenCompra) -> TicketSurtido:
        """Generate fulfillment ticket for the order with FIFO location info."""
        # Check if tickets already exist
        existing_tickets = self.ticket_repository.get_by_orden(orden.id)
        if existing_tickets:
            return existing_tickets[0]

        # Build items data with FIFO location info
        items_data = []
        for item in orden.items:
            numero_parte = self.numero_parte_repository.get_by_id(item.numero_parte_id)
            ubicaciones = self.inventario_repo.get_by_numero_parte_fifo(numero_parte.id)
            ubicaciones_info = [
                {
                    "ubicacion_id": inv.ubicacion_id,
                    "cantidad": inv.cantidad,
                    "fecha_ingreso": inv.fecha_ingreso.isoformat()
                }
                for inv in ubicaciones
            ]
            items_data.append({
                "numero_parte_id": numero_parte.id,
                "numero_parte_codigo": numero_parte.codigo,
                "numero_parte_descripcion": numero_parte.descripcion,
                "cantidad": item.cantidad,
                "ubicaciones_fifo": ubicaciones_info,
            })

        numero_ticket = self.ticket_repository.generar_numero_ticket()
        ticket = TicketSurtido(
            numero_ticket=numero_ticket,
            orden_compra_id=orden.id,
            estado=EstadoTicket.EN_SURTIDO,
            items_json=json.dumps(items_data),
        )
        return self.ticket_repository.create(ticket)

    def entregar(self, id: int) -> OrdenCompra:
        """Mark order as delivered (EN_PROCESO -> ENTREGADA).

        Note: This method should be called by TicketSurtidoService
        after all tickets are completed.
        """
        orden = self.obtener_por_id(id)
        self._verificar_transicion(orden, EstadoOrden.ENTREGADA)

        orden.estado = EstadoOrden.ENTREGADA
        orden.fecha_entrega = datetime.utcnow()
        return self.orden_repository.update(orden)

    def _verificar_modificable(self, orden: OrdenCompra) -> None:
        """Verify that the order can be modified."""
        if orden.estado != EstadoOrden.BORRADOR:
            raise OrdenNoModificableError(orden.numero_orden, orden.estado.value)

    def _verificar_transicion(
        self, orden: OrdenCompra, estado_destino: EstadoOrden
    ) -> None:
        """Verify that the state transition is valid."""
        transiciones_permitidas = self.TRANSICIONES_VALIDAS.get(orden.estado, [])
        if estado_destino not in transiciones_permitidas:
            raise TransicionEstadoInvalidaError(
                orden.estado.value, estado_destino.value
            )

    def _recalcular_total(self, orden_id: int) -> Decimal:
        """Recalculate the order total based on items."""
        orden = self.obtener_con_items(orden_id)
        total = sum(item.subtotal for item in orden.items) if orden.items else Decimal("0.00")
        orden.total = total
        self.orden_repository.update(orden)
        return total
