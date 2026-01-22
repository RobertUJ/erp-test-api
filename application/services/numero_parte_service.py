"""Service for NumeroParte business operations."""

from application.dto.numero_parte_dto import (
    ActualizarNumeroParteDTO,
    CrearNumeroParteDTO,
    NumeroParteResponseDTO,
)
from core.exceptions import DuplicateEntityError, EntityNotFoundError
from domain.entities.numero_parte import NumeroParte
from domain.repositories.numero_parte_repository import NumeroParteRepository
from domain.repositories.inventario_ubicacion_repository import InventarioUbicacionRepository


class NumeroParteService:
    """Business logic for part number operations."""

    def __init__(
        self,
        repository: NumeroParteRepository,
        inventario_repo: InventarioUbicacionRepository | None = None,
    ):
        self.repository = repository
        self.inventario_repo = inventario_repo

    def crear(self, dto: CrearNumeroParteDTO) -> NumeroParte:
        """Create a new part number."""
        existing = self.repository.get_by_codigo(dto.codigo)
        if existing:
            raise DuplicateEntityError("NumeroParte", "codigo", dto.codigo)

        entity = NumeroParte(
            codigo=dto.codigo,
            descripcion=dto.descripcion,
            precio=dto.precio,
            unidad_medida=dto.unidad_medida,
        )
        return self.repository.create(entity)

    def obtener_por_id(self, id: int) -> NumeroParte:
        """Get a part number by ID."""
        entity = self.repository.get_by_id(id)
        if not entity:
            raise EntityNotFoundError("NumeroParte", id)
        return entity

    def obtener_por_codigo(self, codigo: str) -> NumeroParte:
        """Get a part number by code."""
        entity = self.repository.get_by_codigo(codigo)
        if not entity:
            raise EntityNotFoundError("NumeroParte", codigo)
        return entity

    def listar(self, skip: int = 0, limit: int = 100) -> list[NumeroParte]:
        """List all part numbers."""
        return self.repository.get_all(skip, limit)

    def listar_activos(self, skip: int = 0, limit: int = 100) -> list[NumeroParte]:
        """List only active part numbers."""
        return self.repository.get_activos(skip, limit)

    def buscar(self, query: str, skip: int = 0, limit: int = 100) -> list[NumeroParte]:
        """Search part numbers by code or description."""
        return self.repository.buscar(query, skip, limit)

    def actualizar(self, id: int, dto: ActualizarNumeroParteDTO) -> NumeroParte:
        """Update a part number."""
        entity = self.obtener_por_id(id)

        if dto.descripcion is not None:
            entity.descripcion = dto.descripcion
        if dto.precio is not None:
            entity.precio = dto.precio
        if dto.unidad_medida is not None:
            entity.unidad_medida = dto.unidad_medida
        if dto.activo is not None:
            entity.activo = dto.activo

        return self.repository.update(entity)

    def desactivar(self, id: int) -> NumeroParte:
        """Soft delete a part number (mark as inactive)."""
        entity = self.obtener_por_id(id)
        entity.activo = False
        return self.repository.update(entity)

    def obtener_stock(self, numero_parte_id: int) -> int:
        """Get calculated stock for a part number from all locations."""
        if not self.inventario_repo:
            return 0
        return self.inventario_repo.get_stock_by_numero_parte_id(numero_parte_id)

    def verificar_disponibilidad(self, codigo: str, cantidad: int) -> bool:
        """Check if there is enough stock available."""
        entity = self.repository.get_by_codigo(codigo)
        if not entity or not entity.activo:
            return False
        stock = self.obtener_stock(entity.id)
        return stock >= cantidad

    def build_response_dto(self, entity: NumeroParte) -> NumeroParteResponseDTO:
        """Build response DTO with calculated stock."""
        stock = self.obtener_stock(entity.id) if entity.id else 0
        return NumeroParteResponseDTO(
            id=entity.id,
            codigo=entity.codigo,
            descripcion=entity.descripcion,
            stock=stock,
            precio=entity.precio,
            unidad_medida=entity.unidad_medida,
            activo=entity.activo,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    def build_response_dto_list(self, entities: list[NumeroParte]) -> list[NumeroParteResponseDTO]:
        """Build list of response DTOs with calculated stock."""
        return [self.build_response_dto(entity) for entity in entities]
