"""NumeroParte entity - Inventory part numbers."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlmodel import Field, SQLModel

from domain.enums.estados import UnidadMedida


class NumeroParte(SQLModel, table=True):
    """Part number entity for inventory management."""

    __tablename__ = "numeros_parte"

    id: Optional[int] = Field(default=None, primary_key=True)
    codigo: str = Field(unique=True, index=True, max_length=50)
    descripcion: str = Field(max_length=255)
    precio: Decimal = Field(default=Decimal("0.00"), max_digits=10, decimal_places=2)
    unidad_medida: UnidadMedida = Field(default=UnidadMedida.PIEZA)
    activo: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
