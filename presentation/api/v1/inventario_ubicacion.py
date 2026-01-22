"""API router for InventarioUbicacion operations."""

from fastapi import APIRouter, Depends, Path
from sqlmodel import Session

from application.dto.inventario_ubicacion_dto import (
    ActualizarInventarioDTO,
    AsignarInventarioDTO,
    ConsumirInventarioDTO,
    ConsumoFIFOResponseDTO,
    InventarioUbicacionResponseDTO,
    UbicacionConInventarioDTO,
    UbicacionDelProductoDTO,
)
from application.services.inventario_ubicacion_service import InventarioUbicacionService
from core.dependencies import get_db
from infrastructure.repositories.sqlmodel_inventario_ubicacion import (
    SQLModelInventarioUbicacionRepository,
)
from infrastructure.repositories.sqlmodel_numero_parte_repository import (
    SQLModelNumeroParteRepository,
)
from infrastructure.repositories.sqlmodel_ubicacion import SQLModelUbicacionRepository

router = APIRouter()


def get_inventario_ubicacion_service(db: Session = Depends(get_db)) -> InventarioUbicacionService:
    """Dependency to get InventarioUbicacionService."""
    inventario_repo = SQLModelInventarioUbicacionRepository(db)
    numero_parte_repo = SQLModelNumeroParteRepository(db)
    ubicacion_repo = SQLModelUbicacionRepository(db)
    return InventarioUbicacionService(inventario_repo, numero_parte_repo, ubicacion_repo)


@router.post("/", response_model=InventarioUbicacionResponseDTO, status_code=201)
def asignar_inventario(
    dto: AsignarInventarioDTO,
    service: InventarioUbicacionService = Depends(get_inventario_ubicacion_service),
):
    """Asignar un producto a una ubicación con validación de capacidad."""
    return service.asignar_a_ubicacion(dto)


@router.get(
    "/ubicacion/{ubicacion_id}",
    response_model=UbicacionConInventarioDTO,
)
def obtener_inventario_en_ubicacion(
    ubicacion_id: int = Path(..., ge=1),
    service: InventarioUbicacionService = Depends(get_inventario_ubicacion_service),
):
    """Obtener todos los productos en una ubicación."""
    return service.obtener_inventario_ubicacion(ubicacion_id)


@router.get(
    "/numero-parte/{numero_parte_id}",
    response_model=list[UbicacionDelProductoDTO],
)
def obtener_ubicaciones_de_producto(
    numero_parte_id: int = Path(..., ge=1),
    service: InventarioUbicacionService = Depends(get_inventario_ubicacion_service),
):
    """Obtener todas las ubicaciones donde está un producto."""
    return service.obtener_ubicaciones_producto(numero_parte_id)


@router.put("/{inventario_id}", response_model=InventarioUbicacionResponseDTO)
def actualizar_cantidad(
    dto: ActualizarInventarioDTO,
    inventario_id: int = Path(..., ge=1),
    service: InventarioUbicacionService = Depends(get_inventario_ubicacion_service),
):
    """Actualizar la cantidad de un producto en una ubicación."""
    return service.actualizar_cantidad(inventario_id, dto)


@router.delete("/{inventario_id}", status_code=204)
def remover_de_ubicacion(
    inventario_id: int = Path(..., ge=1),
    service: InventarioUbicacionService = Depends(get_inventario_ubicacion_service),
):
    """Remover un producto de una ubicación."""
    service.remover_de_ubicacion(inventario_id)
    return None


@router.post("/consumir", response_model=ConsumoFIFOResponseDTO)
def consumir_inventario_fifo(
    dto: ConsumirInventarioDTO,
    service: InventarioUbicacionService = Depends(get_inventario_ubicacion_service),
):
    """Consumir inventario usando método FIFO (primero en entrar, primero en salir)."""
    return service.consumir_fifo(dto)
