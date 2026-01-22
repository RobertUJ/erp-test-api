"""SQLModel implementation of NumeroParteRepository."""

from datetime import datetime

from sqlmodel import Session, or_, select

from domain.entities.numero_parte import NumeroParte
from domain.repositories.numero_parte_repository import NumeroParteRepository


class SQLModelNumeroParteRepository(NumeroParteRepository):
    """SQLModel implementation for NumeroParte operations."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> NumeroParte | None:
        return self.session.get(NumeroParte, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[NumeroParte]:
        statement = select(NumeroParte).offset(skip).limit(limit)
        return list(self.session.exec(statement).all())

    def create(self, entity: NumeroParte) -> NumeroParte:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: NumeroParte) -> NumeroParte:
        entity.updated_at = datetime.utcnow()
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

    def get_by_codigo(self, codigo: str) -> NumeroParte | None:
        statement = select(NumeroParte).where(NumeroParte.codigo == codigo)
        return self.session.exec(statement).first()

    def get_activos(self, skip: int = 0, limit: int = 100) -> list[NumeroParte]:
        statement = (
            select(NumeroParte)
            .where(NumeroParte.activo == True)
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.exec(statement).all())

    def buscar(self, query: str, skip: int = 0, limit: int = 100) -> list[NumeroParte]:
        statement = (
            select(NumeroParte)
            .where(
                or_(
                    NumeroParte.codigo.ilike(f"%{query}%"),
                    NumeroParte.descripcion.ilike(f"%{query}%"),
                )
            )
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.exec(statement).all())
