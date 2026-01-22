"""InventarioUbicacion repository interface."""

from abc import abstractmethod

from domain.entities.inventario_ubicacion import InventarioUbicacion
from domain.repositories.base_repository import BaseRepository


class InventarioUbicacionRepository(BaseRepository[InventarioUbicacion]):
    """Repository interface for InventarioUbicacion operations."""

    @abstractmethod
    def get_by_ubicacion_id(self, ubicacion_id: int) -> list[InventarioUbicacion]:
        """Get all inventory records for a specific location."""
        pass

    @abstractmethod
    def get_by_numero_parte_id(self, numero_parte_id: int) -> list[InventarioUbicacion]:
        """Get all locations for a specific part number."""
        pass

    @abstractmethod
    def get_by_numero_parte_y_ubicacion(
        self, numero_parte_id: int, ubicacion_id: int
    ) -> InventarioUbicacion | None:
        """Get specific inventory record by part number and location."""
        pass

    @abstractmethod
    def get_total_cantidad_en_ubicacion(self, ubicacion_id: int) -> int:
        """Get total quantity of all items in a specific location."""
        pass

    @abstractmethod
    def get_stock_by_numero_parte_id(self, numero_parte_id: int) -> int:
        """Get total stock for a part number across all locations."""
        pass

    @abstractmethod
    def get_by_numero_parte_fifo(self, numero_parte_id: int) -> list[InventarioUbicacion]:
        """Get all inventory records for a part number ordered by fecha_ingreso (FIFO)."""
        pass
