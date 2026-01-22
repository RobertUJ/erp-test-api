"""SQLModel implementation of InventarioUbicacionRepository."""

from datetime import datetime

from sqlmodel import Session, select, func

from domain.entities.inventario_ubicacion import InventarioUbicacion
from domain.repositories.inventario_ubicacion_repository import InventarioUbicacionRepository


class SQLModelInventarioUbicacionRepository(InventarioUbicacionRepository):
    """SQLModel implementation for InventarioUbicacion operations."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> InventarioUbicacion | None:
        return self.session.get(InventarioUbicacion, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[InventarioUbicacion]:
        statement = select(InventarioUbicacion).offset(skip).limit(limit)
        return list(self.session.exec(statement).all())

    def create(self, entity: InventarioUbicacion) -> InventarioUbicacion:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: InventarioUbicacion) -> InventarioUbicacion:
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

    def get_by_ubicacion_id(self, ubicacion_id: int) -> list[InventarioUbicacion]:
        statement = select(InventarioUbicacion).where(
            InventarioUbicacion.ubicacion_id == ubicacion_id
        )
        return list(self.session.exec(statement).all())

    def get_by_numero_parte_id(self, numero_parte_id: int) -> list[InventarioUbicacion]:
        statement = select(InventarioUbicacion).where(
            InventarioUbicacion.numero_parte_id == numero_parte_id
        )
        return list(self.session.exec(statement).all())

    def get_by_numero_parte_y_ubicacion(
        self, numero_parte_id: int, ubicacion_id: int
    ) -> InventarioUbicacion | None:
        statement = select(InventarioUbicacion).where(
            InventarioUbicacion.numero_parte_id == numero_parte_id,
            InventarioUbicacion.ubicacion_id == ubicacion_id,
        )
        return self.session.exec(statement).first()

    def get_total_cantidad_en_ubicacion(self, ubicacion_id: int) -> int:
        statement = select(func.coalesce(func.sum(InventarioUbicacion.cantidad), 0)).where(
            InventarioUbicacion.ubicacion_id == ubicacion_id
        )
        result = self.session.exec(statement).one()
        return int(result)

    def get_stock_by_numero_parte_id(self, numero_parte_id: int) -> int:
        statement = select(func.coalesce(func.sum(InventarioUbicacion.cantidad), 0)).where(
            InventarioUbicacion.numero_parte_id == numero_parte_id
        )
        result = self.session.exec(statement).one()
        return int(result)

    def get_by_numero_parte_fifo(self, numero_parte_id: int) -> list[InventarioUbicacion]:
        """Get inventory ordered by fecha_ingreso ascending (oldest first for FIFO)."""
        statement = (
            select(InventarioUbicacion)
            .where(
                InventarioUbicacion.numero_parte_id == numero_parte_id,
                InventarioUbicacion.cantidad > 0,
            )
            .order_by(InventarioUbicacion.fecha_ingreso.asc())
        )
        return list(self.session.exec(statement).all())
