"""SQLModel implementation of TicketSurtidoRepository."""

from datetime import datetime

from sqlmodel import Session, select

from domain.entities.ticket_surtido import TicketSurtido
from domain.enums.estados import EstadoTicket
from domain.repositories.ticket_surtido_repository import TicketSurtidoRepository


class SQLModelTicketSurtidoRepository(TicketSurtidoRepository):
    """SQLModel implementation for TicketSurtido operations."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: int) -> TicketSurtido | None:
        return self.session.get(TicketSurtido, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[TicketSurtido]:
        statement = (
            select(TicketSurtido)
            .order_by(TicketSurtido.fecha_generacion.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.exec(statement).all())

    def create(self, entity: TicketSurtido) -> TicketSurtido:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def update(self, entity: TicketSurtido) -> TicketSurtido:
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

    def get_by_numero(self, numero_ticket: str) -> TicketSurtido | None:
        statement = select(TicketSurtido).where(
            TicketSurtido.numero_ticket == numero_ticket
        )
        return self.session.exec(statement).first()

    def get_by_orden(self, orden_compra_id: int) -> list[TicketSurtido]:
        statement = (
            select(TicketSurtido)
            .where(TicketSurtido.orden_compra_id == orden_compra_id)
            .order_by(TicketSurtido.fecha_generacion.desc())
        )
        return list(self.session.exec(statement).all())

    def get_by_estado(
        self, estado: EstadoTicket, skip: int = 0, limit: int = 100
    ) -> list[TicketSurtido]:
        statement = (
            select(TicketSurtido)
            .where(TicketSurtido.estado == estado)
            .order_by(TicketSurtido.fecha_generacion.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.session.exec(statement).all())

    def get_pendientes(self, skip: int = 0, limit: int = 100) -> list[TicketSurtido]:
        return self.get_by_estado(EstadoTicket.PENDIENTE, skip, limit)

    def generar_numero_ticket(self) -> str:
        today = datetime.utcnow().strftime("%Y%m%d")
        prefix = f"TK-{today}-"

        statement = (
            select(TicketSurtido)
            .where(TicketSurtido.numero_ticket.like(f"{prefix}%"))
            .order_by(TicketSurtido.numero_ticket.desc())
        )
        last_ticket = self.session.exec(statement).first()

        if last_ticket:
            last_num = int(last_ticket.numero_ticket.split("-")[-1])
            new_num = last_num + 1
        else:
            new_num = 1

        return f"{prefix}{new_num:04d}"

    def count_no_completados(self, orden_compra_id: int) -> int:
        statement = (
            select(TicketSurtido)
            .where(TicketSurtido.orden_compra_id == orden_compra_id)
            .where(TicketSurtido.estado != EstadoTicket.COMPLETADO)
        )
        return len(list(self.session.exec(statement).all()))
