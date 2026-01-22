""" Service for CEDIS business operations. """


from application.dto.cedis_dto import (
    CreateCedisDTO,
    ActualizarCedisDTO
)

from core.exceptions import (
    EntityNotFoundError,
)

from domain.entities.cedis import Cedis


class CedisService:
    """ Cedis Service - Business logic for Cedis operations. """

    def __init__(self, cedis_repository, ubicacion_repository):
        self.cedis_repository = cedis_repository
        self.ubicacion_repository = ubicacion_repository


    def crear(self, dto: CreateCedisDTO) -> Cedis:
        """ Create a new cedis. """
        entity = Cedis(
            nombre=dto.nombre,
            direccion=dto.direccion,
            telefono=dto.telefono,
            email=dto.email
        )
        return self.cedis_repository.create(entity)

    def obtener_cedis_por_id(self, cedis_id: int) -> Cedis:
        """ Get a cedis by ID. """
        cedis = self.cedis_repository.get_by_id(cedis_id)
        if not cedis:
            raise EntityNotFoundError("Cedis", cedis_id)
        return cedis

    def actualizar(self, cedis_id: int, dto: ActualizarCedisDTO) -> Cedis:
        """ Update an existing cedis. """
        cedis = self.cedis_repository.get_by_id(cedis_id)
        if not cedis:
            raise EntityNotFoundError("Cedis", cedis_id)

        for field, value in dto.model_dump(exclude_unset=True).items():
            setattr(cedis, field, value)

        return self.cedis_repository.update(cedis)

    def listar(self) -> list[Cedis]:
        """ List all cedis. """
        return self.cedis_repository.get_all()

    def eliminar(self, cedis_id: int) -> bool:
        """ Delete a cedis by ID. """
        cedis = self.cedis_repository.get_by_id(cedis_id)
        if not cedis:
            raise EntityNotFoundError("Cedis", cedis_id)
        return self.cedis_repository.delete(cedis_id)