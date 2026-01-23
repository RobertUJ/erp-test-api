"""API router for OrdenCompra operations."""

import json

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from application.dto.orden_compra_dto import (
    ActualizarItemDTO,
    ActualizarOrdenDTO,
    AgregarItemDTO,
    CrearOrdenDTO,
    OrdenCompraItemResponseDTO,
    OrdenCompraListResponseDTO,
    OrdenCompraResponseDTO,
)
from application.services.orden_compra_service import OrdenCompraService
from core.dependencies import get_db
from domain.enums.estados import EstadoOrden
from infrastructure.repositories.sqlmodel_numero_parte_repository import (
    SQLModelNumeroParteRepository,
)
from infrastructure.repositories.sqlmodel_orden_compra_repository import (
    SQLModelOrdenCompraRepository,
)
from infrastructure.repositories.sqlmodel_inventario_ubicacion import (
    SQLModelInventarioUbicacionRepository,
)
from infrastructure.repositories.sqlmodel_ticket_surtido_repository import (
    SQLModelTicketSurtidoRepository,
)
from presentation.api.responses import MessageResponse

router = APIRouter()


def get_service(db: Session = Depends(get_db)) -> OrdenCompraService:
    """Dependency to get OrdenCompraService."""
    orden_repo = SQLModelOrdenCompraRepository(db)
    np_repo = SQLModelNumeroParteRepository(db)
    inventario_repo = SQLModelInventarioUbicacionRepository(db)
    ticket_repo = SQLModelTicketSurtidoRepository(db)
    return OrdenCompraService(orden_repo, np_repo, inventario_repo, ticket_repo)


def _build_item_response(item) -> OrdenCompraItemResponseDTO:
    """Build item response DTO with part number info."""
    return OrdenCompraItemResponseDTO(
        id=item.id,
        numero_parte_id=item.numero_parte_id,
        numero_parte_codigo=item.numero_parte.codigo if item.numero_parte else "",
        numero_parte_descripcion=item.numero_parte.descripcion if item.numero_parte else "",
        cantidad=item.cantidad,
        precio_unitario=item.precio_unitario,
        subtotal=item.subtotal,
    )


def _build_orden_response(orden, include_items: bool = True) -> OrdenCompraResponseDTO:
    """Build order response DTO."""
    items = []
    if include_items and orden.items:
        items = [_build_item_response(item) for item in orden.items]

    return OrdenCompraResponseDTO(
        id=orden.id,
        numero_orden=orden.numero_orden,
        estado=orden.estado,
        total=orden.total,
        observaciones=orden.observaciones,
        fecha_creacion=orden.fecha_creacion,
        fecha_confirmacion=orden.fecha_confirmacion,
        fecha_entrega=orden.fecha_entrega,
        items=items,
    )


@router.post("/", response_model=OrdenCompraResponseDTO, status_code=201)
def crear_orden(
    dto: CrearOrdenDTO,
    service: OrdenCompraService = Depends(get_service),
):
    """Create a new purchase order in BORRADOR state."""
    entity = service.crear(dto)
    return _build_orden_response(entity, include_items=False)


@router.get("/", response_model=list[OrdenCompraListResponseDTO])
def listar_ordenes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    estado: EstadoOrden | None = Query(None, description="Filtrar por estado"),
    service: OrdenCompraService = Depends(get_service),
):
    """List orders with optional state filter."""
    entities = service.listar(estado, skip, limit)
    return [OrdenCompraListResponseDTO.model_validate(e) for e in entities]


@router.get("/{id}", response_model=OrdenCompraResponseDTO)
def obtener_orden(
    id: int,
    service: OrdenCompraService = Depends(get_service),
):
    """Get an order by ID with all its items."""
    entity = service.obtener_con_items(id)
    return _build_orden_response(entity)


@router.get("/numero/{numero_orden}", response_model=OrdenCompraResponseDTO)
def obtener_por_numero(
    numero_orden: str,
    service: OrdenCompraService = Depends(get_service),
):
    """Get an order by order number."""
    entity = service.obtener_por_numero(numero_orden)
    # Load items
    _ = entity.items
    return _build_orden_response(entity)


@router.put("/{id}", response_model=OrdenCompraResponseDTO)
def actualizar_orden(
    id: int,
    dto: ActualizarOrdenDTO,
    service: OrdenCompraService = Depends(get_service),
):
    """Update an order (only in BORRADOR state)."""
    entity = service.actualizar(id, dto)
    return _build_orden_response(entity, include_items=False)


@router.delete("/{id}", response_model=MessageResponse)
def eliminar_orden(
    id: int,
    service: OrdenCompraService = Depends(get_service),
):
    """Delete an order (only in BORRADOR state)."""
    service.eliminar(id)
    return MessageResponse(message="Orden eliminada correctamente")


# Items endpoints
@router.post("/{orden_id}/items", response_model=OrdenCompraItemResponseDTO, status_code=201)
def agregar_item(
    orden_id: int,
    dto: AgregarItemDTO,
    service: OrdenCompraService = Depends(get_service),
):
    """Add an item to an order (verifies stock availability)."""
    item = service.agregar_item(orden_id, dto)
    # Refresh to get numero_parte relationship
    return _build_item_response(item)


@router.put("/{orden_id}/items/{item_id}", response_model=OrdenCompraItemResponseDTO)
def actualizar_item(
    orden_id: int,
    item_id: int,
    dto: ActualizarItemDTO,
    service: OrdenCompraService = Depends(get_service),
):
    """Update an order item quantity."""
    item = service.actualizar_item(orden_id, item_id, dto)
    return _build_item_response(item)


@router.delete("/{orden_id}/items/{item_id}", response_model=MessageResponse)
def eliminar_item(
    orden_id: int,
    item_id: int,
    service: OrdenCompraService = Depends(get_service),
):
    """Remove an item from an order."""
    service.eliminar_item(orden_id, item_id)
    return MessageResponse(message="Item eliminado correctamente")


# State transition endpoints
@router.post("/{id}/confirmar", response_model=OrdenCompraResponseDTO)
def confirmar_orden(
    id: int,
    service: OrdenCompraService = Depends(get_service),
):
    """Confirm an order (BORRADOR -> CONFIRMADA)."""
    entity = service.confirmar(id)
    return _build_orden_response(entity, include_items=False)


@router.post("/{id}/procesar", response_model=OrdenCompraResponseDTO)
def procesar_orden(
    id: int,
    service: OrdenCompraService = Depends(get_service),
):
    """Process an order (CONFIRMADA -> EN_PROCESO)."""
    entity = service.procesar(id)
    return _build_orden_response(entity, include_items=False)


@router.post("/{id}/entregar", response_model=OrdenCompraResponseDTO)
def entregar_orden(
    id: int,
    service: OrdenCompraService = Depends(get_service),
):
    """Mark order as delivered (EN_PROCESO -> ENTREGADA).

    Note: Normally this happens automatically when all tickets are completed.
    This endpoint is for manual override if needed.
    """
    entity = service.entregar(id)
    return _build_orden_response(entity, include_items=False)
