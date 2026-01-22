"""NumeroParte repository interface."""

from abc import abstractmethod

from domain.entities.numero_parte import NumeroParte
from domain.repositories.base_repository import BaseRepository


class NumeroParteRepository(BaseRepository[NumeroParte]):
    """Repository interface for NumeroParte operations."""

    @abstractmethod
    def get_by_codigo(self, codigo: str) -> NumeroParte | None:
        """Get part number by code."""
        pass

    @abstractmethod
    def get_activos(self, skip: int = 0, limit: int = 100) -> list[NumeroParte]:
        """Get only active part numbers."""
        pass

    @abstractmethod
    def buscar(self, query: str, skip: int = 0, limit: int = 100) -> list[NumeroParte]:
        """Search part numbers by code or description."""
        pass
