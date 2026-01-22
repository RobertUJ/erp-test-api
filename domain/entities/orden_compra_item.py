"""OrdenCompraItem entity - Line items in purchase orders."""

from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from domain.entities.numero_parte import NumeroParte
    from domain.entities.orden_compra import OrdenCompra


class OrdenCompraItem(SQLModel, table=True):
    """Line item in a purchase order."""

    __tablename__ = "orden_compra_items"

    id: Optional[int] = Field(default=None, primary_key=True)
    orden_compra_id: int = Field(foreign_key="ordenes_compra.id", index=True)
    numero_parte_id: int = Field(foreign_key="numeros_parte.id", index=True)
    cantidad: int = Field(gt=0)
    precio_unitario: Decimal = Field(max_digits=10, decimal_places=2)
    subtotal: Decimal = Field(max_digits=12, decimal_places=2)

    orden_compra: Optional["OrdenCompra"] = Relationship(back_populates="items")
    numero_parte: Optional["NumeroParte"] = Relationship()
