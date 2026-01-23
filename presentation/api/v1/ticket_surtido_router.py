"""API router for TicketSurtido operations."""

import json

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from application.dto.ticket_surtido_dto import (
    ActualizarEstadoTicketDTO,
    TicketItemDTO,
    TicketSurtidoResponseDTO,
)
from application.services.ticket_surtido_service import TicketSurtidoService
from core.dependencies import get_db
from domain.enums.estados import EstadoTicket
from infrastructure.repositories.sqlmodel_numero_parte_repository import (
    SQLModelNumeroParteRepository,
)
from infrastructure.repositories.sqlmodel_orden_compra_repository import (
    SQLModelOrdenCompraRepository,
)
from infrastructure.repositories.sqlmodel_ticket_surtido_repository import (
    SQLModelTicketSurtidoRepository,
)
from infrastructure.repositories.sqlmodel_inventario_ubicacion import (
    SQLModelInventarioUbicacionRepository,
)

router = APIRouter()


def get_service(db: Session = Depends(get_db)) -> TicketSurtidoService:
    """Dependency to get TicketSurtidoService."""
    ticket_repo = SQLModelTicketSurtidoRepository(db)
    orden_repo = SQLModelOrdenCompraRepository(db)
    np_repo = SQLModelNumeroParteRepository(db)
    inventario_repo = SQLModelInventarioUbicacionRepository(db)
    return TicketSurtidoService(ticket_repo, orden_repo, np_repo, inventario_repo)


def _build_ticket_response(ticket) -> TicketSurtidoResponseDTO:
    """Build ticket response DTO."""
    items_data = json.loads(ticket.items_json) if ticket.items_json else []
    items = [TicketItemDTO(**item) for item in items_data]

    numero_orden = None
    if ticket.orden_compra:
        numero_orden = ticket.orden_compra.numero_orden

    return TicketSurtidoResponseDTO(
        id=ticket.id,
        numero_ticket=ticket.numero_ticket,
        orden_compra_id=ticket.orden_compra_id,
        numero_orden=numero_orden,
        estado=ticket.estado,
        items=items,
        fecha_generacion=ticket.fecha_generacion,
        fecha_completado=ticket.fecha_completado,
    )


@router.post("/generar/{orden_id}", response_model=list[TicketSurtidoResponseDTO], status_code=201)
def generar_tickets(
    orden_id: int,
    service: TicketSurtidoService = Depends(get_service),
):
    """Generate fulfillment tickets for an order in EN_PROCESO state."""
    tickets = service.generar_tickets(orden_id)
    return [_build_ticket_response(t) for t in tickets]


@router.get("/", response_model=list[TicketSurtidoResponseDTO])
def listar_tickets(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    estado: EstadoTicket | None = Query(None, description="Filtrar por estado"),
    service: TicketSurtidoService = Depends(get_service),
):
    """List tickets with optional state filter."""
    if estado:
        entities = service.listar_por_estado(estado, skip, limit)
    else:
        entities = service.listar(skip, limit)
    return [_build_ticket_response(t) for t in entities]


@router.get("/pendientes", response_model=list[TicketSurtidoResponseDTO])
def listar_pendientes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    service: TicketSurtidoService = Depends(get_service),
):
    """List pending tickets for warehouse."""
    entities = service.listar_pendientes(skip, limit)
    return [_build_ticket_response(t) for t in entities]


@router.get("/orden/{orden_id}", response_model=list[TicketSurtidoResponseDTO])
def listar_por_orden(
    orden_id: int,
    service: TicketSurtidoService = Depends(get_service),
):
    """List all tickets for a specific order."""
    entities = service.listar_por_orden(orden_id)
    return [_build_ticket_response(t) for t in entities]


@router.get("/{id}", response_model=TicketSurtidoResponseDTO)
def obtener_ticket(
    id: int,
    service: TicketSurtidoService = Depends(get_service),
):
    """Get a ticket by ID."""
    entity = service.obtener_por_id(id)
    return _build_ticket_response(entity)


@router.patch("/{id}/estado", response_model=TicketSurtidoResponseDTO)
def actualizar_estado(
    id: int,
    dto: ActualizarEstadoTicketDTO,
    service: TicketSurtidoService = Depends(get_service),
):
    """Update ticket state."""
    entity = service.actualizar_estado(id, dto)
    return _build_ticket_response(entity)


@router.post("/{id}/completar", response_model=TicketSurtidoResponseDTO)
def completar_ticket(
    id: int,
    service: TicketSurtidoService = Depends(get_service),
):
    """Complete a ticket (deducts stock and may mark order as delivered)."""
    entity = service.completar(id)
    return _build_ticket_response(entity)
