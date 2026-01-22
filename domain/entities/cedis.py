from typing import TYPE_CHECKING

from sqlmodel import Field, SQLModel, Relationship

if TYPE_CHECKING:
    from domain.entities.ubicacion import Ubicacion


class Cedis(SQLModel, table=True):
    """Cedis entity - Distribution centers."""

    __tablename__ = "cedis"

    id: int = Field(default=None, primary_key=True)
    nombre: str = Field(max_length=100, unique=True, index=True)
    direccion: str = Field(max_length=255)
    telefono: str = Field(max_length=20)
    email: str = Field(max_length=100)

    ubicaciones: list["Ubicacion"] = Relationship(
        back_populates="cedis",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
