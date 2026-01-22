"""State enumerations for the ERP system."""

from enum import Enum


class EstadoOrden(str, Enum):
    """Purchase order states."""

    BORRADOR = "BORRADOR"
    CONFIRMADA = "CONFIRMADA"
    EN_PROCESO = "EN_PROCESO"
    ENTREGADA = "ENTREGADA"


class EstadoTicket(str, Enum):
    """Fulfillment ticket states."""

    PENDIENTE = "PENDIENTE"
    EN_SURTIDO = "EN_SURTIDO"
    COMPLETADO = "COMPLETADO"


class UnidadMedida(str, Enum):
    """Units of measurement."""

    PIEZA = "PZA"
    KILOGRAMO = "KG"
    LITRO = "LT"
    METRO = "MT"
    CAJA = "CJA"
