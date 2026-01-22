"""OrdenCompra repository interface."""

from abc import abstractmethod

from domain.entities.orden_compra import OrdenCompra
from domain.entities.orden_compra_item import OrdenCompraItem
from domain.enums.estados import EstadoOrden
from domain.repositories.base_repository import BaseRepository


class OrdenCompraRepository(BaseRepository[OrdenCompra]):
    """Repository interface for OrdenCompra operations."""

    @abstractmethod
    def get_by_numero(self, numero_orden: str) -> OrdenCompra | None:
        """Get order by order number."""
        pass

    @abstractmethod
    def get_by_estado(
        self, estado: EstadoOrden, skip: int = 0, limit: int = 100
    ) -> list[OrdenCompra]:
        """Get orders by state."""
        pass

    @abstractmethod
    def get_with_items(self, id: int) -> OrdenCompra | None:
        """Get order with all its items loaded."""
        pass

    @abstractmethod
    def generar_numero_orden(self) -> str:
        """Generate a unique order number."""
        pass

    @abstractmethod
    def add_item(self, item: OrdenCompraItem) -> OrdenCompraItem:
        """Add an item to an order."""
        pass

    @abstractmethod
    def remove_item(self, item_id: int) -> bool:
        """Remove an item from an order."""
        pass

    @abstractmethod
    def get_item(self, item_id: int) -> OrdenCompraItem | None:
        """Get a specific order item."""
        pass

    @abstractmethod
    def update_item(self, item: OrdenCompraItem) -> OrdenCompraItem:
        """Update an order item."""
        pass
