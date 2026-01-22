""" SQLModel implementation for CEDIS operations. """

from sqlmodel import Session, select

from domain.entities.cedis import Cedis
from domain.entities.ubicacion import Ubicacion
from domain.repositories.base_repository import T

from domain.repositories.cedis_repository import CedisRepository

class SQLModelCedisRepository(CedisRepository):
    """ SQLModel implementation for CEDIS operations. """

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> T | None:
        return self.session.get(Cedis, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[T]:
        statement = (
            select(Cedis)
            .order_by(Cedis.nombre.asc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.exec(statement).all())

    def create(self, entity: Cedis) -> Cedis:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: Cedis) -> Cedis:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def delete(self, id: int) -> bool:
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.commit()
            return True
        return False

    def get_by_nombre(self, nombre: str) -> Cedis | None:
        statement = select(Cedis).where(Cedis.nombre == nombre)
        return self.session.exec(statement).first()