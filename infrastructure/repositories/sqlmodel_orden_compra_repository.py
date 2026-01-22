"""SQLModel implementation of OrdenCompraRepository."""

from datetime import datetime

from sqlmodel import Session, select

from domain.entities.orden_compra import OrdenCompra
from domain.entities.orden_compra_item import OrdenCompraItem
from domain.enums.estados import EstadoOrden
from domain.repositories.orden_compra_repository import OrdenCompraRepository


class SQLModelOrdenCompraRepository(OrdenCompraRepository):
    """SQLModel implementation for OrdenCompra operations."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> OrdenCompra | None:
        return self.session.get(OrdenCompra, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[OrdenCompra]:
        statement = (
            select(OrdenCompra)
            .order_by(OrdenCompra.fecha_creacion.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.exec(statement).all())

    def create(self, entity: OrdenCompra) -> OrdenCompra:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: OrdenCompra) -> OrdenCompra:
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

    def get_by_numero(self, numero_orden: str) -> OrdenCompra | None:
        statement = select(OrdenCompra).where(OrdenCompra.numero_orden == numero_orden)
        return self.session.exec(statement).first()

    def get_by_estado(
        self, estado: EstadoOrden, skip: int = 0, limit: int = 100
    ) -> list[OrdenCompra]:
        statement = (
            select(OrdenCompra)
            .where(OrdenCompra.estado == estado)
            .order_by(OrdenCompra.fecha_creacion.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.exec(statement).all())

    def get_with_items(self, id: int) -> OrdenCompra | None:
        orden = self.get_by_id(id)
        if orden:
            # Force load items relationship
            _ = orden.items
        return orden

    def generar_numero_orden(self) -> str:
        today = datetime.utcnow().strftime("%Y%m%d")
        prefix = f"OC-{today}-"

        statement = (
            select(OrdenCompra)
            .where(OrdenCompra.numero_orden.like(f"{prefix}%"))
            .order_by(OrdenCompra.numero_orden.desc())
        )
        last_order = self.session.exec(statement).first()

        if last_order:
            last_num = int(last_order.numero_orden.split("-")[-1])
            new_num = last_num + 1
        else:
            new_num = 1

        return f"{prefix}{new_num:04d}"

    def add_item(self, item: OrdenCompraItem) -> OrdenCompraItem:
        self.session.add(item)
        self.session.commit()
        self.session.refresh(item)
        return item

    def remove_item(self, item_id: int) -> bool:
        item = self.session.get(OrdenCompraItem, item_id)
        if item:
            self.session.delete(item)
            self.session.commit()
            return True
        return False

    def get_item(self, item_id: int) -> OrdenCompraItem | None:
        return self.session.get(OrdenCompraItem, item_id)

    def update_item(self, item: OrdenCompraItem) -> OrdenCompraItem:
        self.session.add(item)
        self.session.commit()
        self.session.refresh(item)
        return item
