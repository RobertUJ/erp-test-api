"""TicketSurtido repository interface."""

from abc import abstractmethod

from domain.entities.ticket_surtido import TicketSurtido
from domain.enums.estados import EstadoTicket
from domain.repositories.base_repository import BaseRepository


class TicketSurtidoRepository(BaseRepository[TicketSurtido]):
    """Repository interface for TicketSurtido operations."""

    @abstractmethod
    def get_by_numero(self, numero_ticket: str) -> TicketSurtido | None:
        """Get ticket by ticket number."""
        pass

    @abstractmethod
    def get_by_orden(self, orden_compra_id: int) -> list[TicketSurtido]:
        """Get all tickets for an order."""
        pass

    @abstractmethod
    def get_by_estado(
        self, estado: EstadoTicket, skip: int = 0, limit: int = 100
    ) -> list[TicketSurtido]:
        """Get tickets by state."""
        pass

    @abstractmethod
    def get_pendientes(self, skip: int = 0, limit: int = 100) -> list[TicketSurtido]:
        """Get pending tickets."""
        pass

    @abstractmethod
    def generar_numero_ticket(self) -> str:
        """Generate a unique ticket number."""
        pass

    @abstractmethod
    def count_no_completados(self, orden_compra_id: int) -> int:
        """Count non-completed tickets for an order."""
        pass
