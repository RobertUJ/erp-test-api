"""API router for NumeroParte operations."""

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from application.dto.numero_parte_dto import (
    ActualizarNumeroParteDTO,
    CrearNumeroParteDTO,
    NumeroParteResponseDTO,
)
from application.services.numero_parte_service import NumeroParteService
from core.dependencies import get_db
from infrastructure.repositories.sqlmodel_numero_parte_repository import (
    SQLModelNumeroParteRepository,
)
from infrastructure.repositories.sqlmodel_inventario_ubicacion import (
    SQLModelInventarioUbicacionRepository,
)
from presentation.api.responses import MessageResponse

router = APIRouter()


def get_service(db: Session = Depends(get_db)) -> NumeroParteService:
    """Dependency to get NumeroParteService."""
    repository = SQLModelNumeroParteRepository(db)
    inventario_repo = SQLModelInventarioUbicacionRepository(db)
    return NumeroParteService(repository, inventario_repo)


@router.post("/", response_model=NumeroParteResponseDTO, status_code=201)
def crear_numero_parte(
    dto: CrearNumeroParteDTO,
    service: NumeroParteService = Depends(get_service),
):
    """Create a new part number."""
    entity = service.crear(dto)
    return service.build_response_dto(entity)


@router.get("/", response_model=list[NumeroParteResponseDTO])
def listar_numeros_parte(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    activos_only: bool = Query(False, description="Solo mostrar activos"),
    q: str | None = Query(None, description="Buscar por código o descripción"),
    service: NumeroParteService = Depends(get_service),
):
    """List part numbers with optional filters."""
    if q:
        entities = service.buscar(q, skip, limit)
    elif activos_only:
        entities = service.listar_activos(skip, limit)
    else:
        entities = service.listar(skip, limit)
    return service.build_response_dto_list(entities)


@router.get("/{id}", response_model=NumeroParteResponseDTO)
def obtener_numero_parte(
    id: int,
    service: NumeroParteService = Depends(get_service),
):
    """Get a part number by ID."""
    entity = service.obtener_por_id(id)
    return service.build_response_dto(entity)


@router.get("/codigo/{codigo}", response_model=NumeroParteResponseDTO)
def obtener_por_codigo(
    codigo: str,
    service: NumeroParteService = Depends(get_service),
):
    """Get a part number by code."""
    entity = service.obtener_por_codigo(codigo)
    return service.build_response_dto(entity)


@router.put("/{id}", response_model=NumeroParteResponseDTO)
def actualizar_numero_parte(
    id: int,
    dto: ActualizarNumeroParteDTO,
    service: NumeroParteService = Depends(get_service),
):
    """Update a part number."""
    entity = service.actualizar(id, dto)
    return service.build_response_dto(entity)


@router.delete("/{id}", response_model=MessageResponse)
def desactivar_numero_parte(
    id: int,
    service: NumeroParteService = Depends(get_service),
):
    """Deactivate a part number (soft delete)."""
    service.desactivar(id)
    return MessageResponse(message="Número de parte desactivado correctamente")
