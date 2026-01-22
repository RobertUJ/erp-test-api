"""OrdenCompra entity - Purchase orders."""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

from domain.enums.estados import EstadoOrden

if TYPE_CHECKING:
    from domain.entities.orden_compra_item import OrdenCompraItem
    from domain.entities.ticket_surtido import TicketSurtido


class OrdenCompra(SQLModel, table=True):
    """Purchase order entity."""

    __tablename__ = "ordenes_compra"

    id: Optional[int] = Field(default=None, primary_key=True)
    numero_orden: str = Field(unique=True, index=True, max_length=20)
    estado: EstadoOrden = Field(default=EstadoOrden.BORRADOR)
    total: Decimal = Field(default=Decimal("0.00"), max_digits=12, decimal_places=2)
    observaciones: Optional[str] = Field(default=None, max_length=500)
    fecha_creacion: datetime = Field(default_factory=datetime.utcnow)
    fecha_confirmacion: Optional[datetime] = Field(default=None)
    fecha_entrega: Optional[datetime] = Field(default=None)

    items: list["OrdenCompraItem"] = Relationship(
        back_populates="orden_compra",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    tickets: list["TicketSurtido"] = Relationship(
        back_populates="orden_compra",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
