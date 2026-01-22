""" API router for Cedis operations. """


from fastapi import APIRouter, Depends, Query, Path
from sqlmodel import Session

from application.dto.cedis_dto import (
    CreateCedisDTO,
    ActualizarCedisDTO,
    AgregarUbicacionDTO,
    ActualizarUbicacionDTO,
    CedisUbicacionResponseDTO,
    UbicacionesResponseDTO,
)

from application.services.cedis_service import CedisService
from application.services.ubicacion_service import UbicacionService
from core.dependencies import get_db
from infrastructure.repositories.sqlmodel_cedis import SQLModelCedisRepository
from infrastructure.repositories.sqlmodel_ubicacion import SQLModelUbicacionRepository

router = APIRouter()


def get_cedis_service(db: Session = Depends(get_db)) -> CedisService:
    """Dependency to get CedisService."""
    cedis_repo = SQLModelCedisRepository(db)
    ubicacion_repo = SQLModelUbicacionRepository(db)
    return CedisService(cedis_repo, ubicacion_repo)


def get_ubicacion_service(db: Session = Depends(get_db)) -> UbicacionService:
    """Dependency to get UbicacionService."""
    ubicacion_repo = SQLModelUbicacionRepository(db)
    return UbicacionService(ubicacion_repo)


def _build_ubicacion_response(ubicacion) -> UbicacionesResponseDTO:
    """Build Ubicacion response DTO."""
    return UbicacionesResponseDTO(
        id=ubicacion.id,
        codigo=ubicacion.codigo,
        descripcion=ubicacion.descripcion,
        rack=ubicacion.rack,
        nivel=ubicacion.nivel,
        contenedor=ubicacion.contenedor,
        capacidad=ubicacion.capacidad,
    )


def _build_cedis_response(cedis, include_ubicaciones: bool = True) -> CedisUbicacionResponseDTO:
    """Build Cedis response DTO."""
    ubicaciones = []
    if include_ubicaciones and cedis.ubicaciones:
        ubicaciones = [
            _build_ubicacion_response(ubicacion)
            for ubicacion in cedis.ubicaciones
        ]

    return CedisUbicacionResponseDTO(
        id=cedis.id,
        nombre=cedis.nombre,
        direccion=cedis.direccion,
        telefono=cedis.telefono,
        email=cedis.email,
        ubicaciones=ubicaciones,
    )


# ==================== CEDIS ENDPOINTS ====================

@router.post("/", response_model=CedisUbicacionResponseDTO, status_code=201)
def crear_cedis(
    dto: CreateCedisDTO,
    service: CedisService = Depends(get_cedis_service),
):
    """Crear un nuevo CEDIS."""
    cedis = service.crear(dto)
    return _build_cedis_response(cedis, include_ubicaciones=False)


@router.get("/", response_model=list[CedisUbicacionResponseDTO])
def listar_cedis(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1),
    service: CedisService = Depends(get_cedis_service),
):
    """Listar todos los CEDIS con sus ubicaciones."""
    cedis_list = service.listar()
    return [_build_cedis_response(cedis, include_ubicaciones=True) for cedis in cedis_list]


@router.get("/{cedis_id}", response_model=CedisUbicacionResponseDTO)
def obtener_cedis(
    cedis_id: int = Path(..., ge=1),
    service: CedisService = Depends(get_cedis_service),
):
    """Obtener un CEDIS por su ID con todas sus ubicaciones."""
    cedis = service.obtener_cedis_por_id(cedis_id)
    return _build_cedis_response(cedis, include_ubicaciones=True)


@router.put("/{cedis_id}", response_model=CedisUbicacionResponseDTO)
def actualizar_cedis(
    dto: ActualizarCedisDTO,
    cedis_id: int = Path(..., ge=1),
    service: CedisService = Depends(get_cedis_service),
):
    """Actualizar un CEDIS existente."""
    cedis = service.actualizar(cedis_id, dto)
    return _build_cedis_response(cedis, include_ubicaciones=True)


@router.delete("/{cedis_id}", status_code=204)
def eliminar_cedis(
    cedis_id: int = Path(..., ge=1),
    service: CedisService = Depends(get_cedis_service),
):
    """Eliminar un CEDIS y todas sus ubicaciones."""
    service.eliminar(cedis_id)
    return None


# ==================== UBICACIONES ENDPOINTS ====================

@router.post("/{cedis_id}/ubicaciones", response_model=UbicacionesResponseDTO, status_code=201)
def crear_ubicacion(
    dto: AgregarUbicacionDTO,
    cedis_id: int = Path(..., ge=1),
    cedis_service: CedisService = Depends(get_cedis_service),
    ubicacion_service: UbicacionService = Depends(get_ubicacion_service),
):
    """Crear una nueva ubicación en un CEDIS."""
    # Verificar que el CEDIS existe
    cedis_service.obtener_cedis_por_id(cedis_id)
    ubicacion = ubicacion_service.crear(dto, cedis_id)
    return _build_ubicacion_response(ubicacion)


@router.get("/{cedis_id}/ubicaciones", response_model=list[UbicacionesResponseDTO])
def listar_ubicaciones(
    cedis_id: int = Path(..., ge=1),
    cedis_service: CedisService = Depends(get_cedis_service),
    ubicacion_service: UbicacionService = Depends(get_ubicacion_service),
):
    """Listar todas las ubicaciones de un CEDIS."""
    # Verificar que el CEDIS existe
    cedis_service.obtener_cedis_por_id(cedis_id)
    ubicaciones = ubicacion_service.listar_por_cedis(cedis_id)
    return [_build_ubicacion_response(u) for u in ubicaciones]


@router.get("/{cedis_id}/ubicaciones/{ubicacion_id}", response_model=UbicacionesResponseDTO)
def obtener_ubicacion(
    cedis_id: int = Path(..., ge=1),
    ubicacion_id: int = Path(..., ge=1),
    cedis_service: CedisService = Depends(get_cedis_service),
    ubicacion_service: UbicacionService = Depends(get_ubicacion_service),
):
    """Obtener una ubicación específica de un CEDIS."""
    # Verificar que el CEDIS existe
    cedis_service.obtener_cedis_por_id(cedis_id)
    ubicacion = ubicacion_service.obtener_por_id(ubicacion_id)
    return _build_ubicacion_response(ubicacion)


@router.put("/{cedis_id}/ubicaciones/{ubicacion_id}", response_model=UbicacionesResponseDTO)
def actualizar_ubicacion(
    dto: ActualizarUbicacionDTO,
    cedis_id: int = Path(..., ge=1),
    ubicacion_id: int = Path(..., ge=1),
    cedis_service: CedisService = Depends(get_cedis_service),
    ubicacion_service: UbicacionService = Depends(get_ubicacion_service),
):
    """Actualizar una ubicación existente."""
    # Verificar que el CEDIS existe
    cedis_service.obtener_cedis_por_id(cedis_id)
    ubicacion = ubicacion_service.actualizar(ubicacion_id, dto)
    return _build_ubicacion_response(ubicacion)


@router.delete("/{cedis_id}/ubicaciones/{ubicacion_id}", status_code=204)
def eliminar_ubicacion(
    cedis_id: int = Path(..., ge=1),
    ubicacion_id: int = Path(..., ge=1),
    cedis_service: CedisService = Depends(get_cedis_service),
    ubicacion_service: UbicacionService = Depends(get_ubicacion_service),
):
    """Eliminar una ubicación de un CEDIS."""
    # Verificar que el CEDIS existe
    cedis_service.obtener_cedis_por_id(cedis_id)
    ubicacion_service.eliminar(ubicacion_id)
    return None
