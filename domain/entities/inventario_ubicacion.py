"""InventarioUbicacion entity - Inventory at specific locations."""

from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlmodel import Field, SQLModel, Relationship

if TYPE_CHECKING:
    from domain.entities.numero_parte import NumeroParte
    from domain.entities.ubicacion import Ubicacion


class InventarioUbicacion(SQLModel, table=True):
    """Inventory location entity - relates part numbers to locations with quantity."""

    __tablename__ = "inventario_ubicacion"

    id: Optional[int] = Field(default=None, primary_key=True)
    numero_parte_id: int = Field(foreign_key="numeros_parte.id", index=True)
    ubicacion_id: int = Field(foreign_key="ubicaciones.id", index=True)
    cantidad: int = Field(default=0, ge=0)
    fecha_ingreso: datetime = Field(default_factory=datetime.utcnow, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    numero_parte: Optional["NumeroParte"] = Relationship()
    ubicacion: Optional["Ubicacion"] = Relationship()
