""" Service para manejar las ubicaciones dentro de los CEDIS. """


from application.dto.cedis_dto import (
    AgregarUbicacionDTO,
    ActualizarUbicacionDTO,
)

from core.exceptions import DuplicateEntityError, EntityNotFoundError

from domain.entities.ubicacion import Ubicacion


class UbicacionService:

    def __init__(self, ubicacion_repository):
        self.ubicacion_repository = ubicacion_repository

    def crear(self, dto: AgregarUbicacionDTO, cedis_id: int) -> Ubicacion:
        """Crear ubicacion y asignarla a un CEDIS."""
        existing = self.ubicacion_repository.get_by_codigo(dto.codigo)
        if existing:
            raise DuplicateEntityError("Ubicacion", "codigo", dto.codigo)

        entity = Ubicacion(
            codigo=dto.codigo,
            descripcion=dto.descripcion,
            rack=dto.rack,
            nivel=dto.nivel,
            contenedor=dto.contenedor,
            capacidad=dto.capacidad,
            cedis_id=cedis_id
        )
        return self.ubicacion_repository.create(entity)

    def obtener_por_id(self, ubicacion_id: int) -> Ubicacion:
        """Obtener una ubicación por su ID."""
        ubicacion = self.ubicacion_repository.get_by_id(ubicacion_id)
        if not ubicacion:
            raise EntityNotFoundError("Ubicacion", ubicacion_id)
        return ubicacion

    def listar_por_cedis(self, cedis_id: int) -> list[Ubicacion]:
        """Listar todas las ubicaciones de un CEDIS."""
        return self.ubicacion_repository.get_by_cedis_id(cedis_id)

    def actualizar(self, ubicacion_id: int, dto: ActualizarUbicacionDTO) -> Ubicacion:
        """Actualizar una ubicación existente."""
        ubicacion = self.ubicacion_repository.get_by_id(ubicacion_id)
        if not ubicacion:
            raise EntityNotFoundError("Ubicacion", ubicacion_id)

        for field, value in dto.model_dump(exclude_unset=True).items():
            setattr(ubicacion, field, value)

        return self.ubicacion_repository.update(ubicacion)

    def eliminar(self, ubicacion_id: int) -> bool:
        """Eliminar una ubicación."""
        ubicacion = self.ubicacion_repository.get_by_id(ubicacion_id)
        if not ubicacion:
            raise EntityNotFoundError("Ubicacion", ubicacion_id)
        return self.ubicacion_repository.delete(ubicacion_id)
