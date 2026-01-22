from typing import Optional, TYPE_CHECKING

from sqlmodel import Field, SQLModel, Relationship

if TYPE_CHECKING:
    from domain.entities.cedis import Cedis

class Ubicacion(SQLModel, table=True):
    """Bins entity - Storage bins in a warehouse."""

    __tablename__ = "ubicaciones"

    id: int = Field(default=None, primary_key=True)
    codigo: str = Field(max_length=50, unique=True, index=True)
    descripcion: str = Field(max_length=255)
    rack: str = Field(max_length=100)
    nivel: str = Field(max_length=100)
    contenedor: str = Field(max_length=100)
    capacidad: int = Field(default=0, ge=0)

    cedis_id: int | None = Field(default=None, foreign_key="cedis.id")
    cedis: Optional["Cedis"] = Relationship(back_populates="ubicaciones")