""" Ubicación Repository Module """

from abc import abstractmethod
from domain.entities.ubicacion import Ubicacion
from domain.repositories import BaseRepository


class UbicacionRepository(BaseRepository[Ubicacion]):
    """Repository interface for Ubicación operations."""

    @abstractmethod
    def get_by_codigo(self, codigo: str) -> Ubicacion | None:
        """Get Ubicación by its code."""
        pass

    @abstractmethod
    def get_by_cedis_id(self, cedis_id: int) -> list[Ubicacion]:
        """Get all Ubicaciones for a specific CEDIS."""
        pass

