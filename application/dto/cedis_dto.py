""" DTOs for Cedis operations """

from pydantic import BaseModel, Field


class CreateCedisDTO(BaseModel):
    """DTO for creating a new Cedis."""

    nombre: str = Field(..., min_length=1, max_length=100)
    direccion: str = Field(..., min_length=1, max_length=200)
    telefono: str | None = Field(None, min_length=7, max_length=15)
    email: str | None = Field(None, min_length=5, max_length=100)


class ActualizarCedisDTO(BaseModel):
    """DTO for updating an existing Cedis."""

    nombre: str | None = Field(None, min_length=1, max_length=100)
    direccion: str | None = Field(None, min_length=1, max_length=200)
    telefono: str | None = Field(None, min_length=7, max_length=15)
    email: str | None = Field(None, min_length=5, max_length=100)


class AgregarUbicacionDTO(BaseModel):
    """DTO for adding a location to a Cedis."""

    codigo: str = Field(..., min_length=1, max_length=50)
    descripcion: str = Field(..., min_length=1, max_length=255)
    rack: str = Field(..., min_length=1, max_length=100)
    nivel: str = Field(..., min_length=1, max_length=100)
    contenedor: str = Field(..., min_length=1, max_length=100)
    capacidad: int = Field(..., ge=0)


class ActualizarUbicacionDTO(BaseModel):
    """DTO for updating a location in a Cedis."""

    descripcion: str | None = Field(None, min_length=1, max_length=255)
    rack: str | None = Field(None, min_length=1, max_length=100)
    nivel: str | None = Field(None, min_length=1, max_length=100)
    contenedor: str | None = Field(None, min_length=1, max_length=100)
    capacidad: int | None = Field(None, ge=0)


class UbicacionesResponseDTO(BaseModel):
    """DTO for location response."""

    id: int
    codigo: str
    descripcion: str
    rack: str
    nivel: str
    contenedor: str
    capacidad: int

    model_config = {"from_attributes": True}


class CedisUbicacionResponseDTO(BaseModel):
    """DTO for Cedis location response."""

    id: int
    nombre: str
    direccion: str
    telefono: str | None
    email: str | None
    ubicaciones: list[UbicacionesResponseDTO] = []

    model_config = {"from_attributes": True}