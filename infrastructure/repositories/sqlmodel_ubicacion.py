""" SQLModel repository implementation for ubicacion operations.
"""


from sqlmodel import Session, select

from domain.entities.ubicacion import Ubicacion
from domain.repositories.base_repository import T
from domain.repositories.ubicacion_repository import UbicacionRepository


class SQLModelUbicacionRepository(UbicacionRepository):

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> Ubicacion | None:
        return self.session.get(Ubicacion, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Ubicacion]:
        statement = (
            select(Ubicacion)
            .order_by(Ubicacion.codigo.asc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.exec(statement).all())

    def create(self, entity: Ubicacion) -> Ubicacion:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: Ubicacion) -> Ubicacion:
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

    def get_by_codigo(self, codigo: str) -> Ubicacion | None:
        statement = select(Ubicacion).where(Ubicacion.codigo == codigo)
        return self.session.exec(statement).first()

    def get_by_cedis_id(self, cedis_id: int) -> list[Ubicacion]:
        statement = (
            select(Ubicacion)
            .where(Ubicacion.cedis_id == cedis_id)
            .order_by(Ubicacion.codigo.asc())
        )
        return list(self.session.exec(statement).all())