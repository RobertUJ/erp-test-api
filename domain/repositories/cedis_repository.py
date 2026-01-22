""" Cedis Repository Module """

from abc import abstractmethod
from domain.entities.cedis import Cedis
from domain.repositories.base_repository import BaseRepository


class CedisRepository(BaseRepository[Cedis]):
    """Repository interface for Cedis operations."""

    @abstractmethod
    def get_by_nombre(self, nombre: str) -> Cedis | None:
        """Get Cedis by its name."""
        pass

