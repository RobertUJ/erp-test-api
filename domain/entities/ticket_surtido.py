"""TicketSurtido entity - Fulfillment tickets for warehouse."""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

from domain.enums.estados import EstadoTicket

if TYPE_CHECKING:
    from domain.entities.orden_compra import OrdenCompra


class TicketSurtido(SQLModel, table=True):
    """Fulfillment ticket for warehouse operations."""

    __tablename__ = "tickets_surtido"

    id: Optional[int] = Field(default=None, primary_key=True)
    numero_ticket: str = Field(unique=True, index=True, max_length=20)
    orden_compra_id: int = Field(foreign_key="ordenes_compra.id", index=True)
    estado: EstadoTicket = Field(default=EstadoTicket.PENDIENTE)
    items_json: str = Field(default="{}")  # JSON string with items to fulfill
    fecha_generacion: datetime = Field(default_factory=datetime.utcnow)
    fecha_completado: Optional[datetime] = Field(default=None)

    orden_compra: Optional["OrdenCompra"] = Relationship(back_populates="tickets")
