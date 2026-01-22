"""Custom exceptions for the ERP application."""


class BaseAppException(Exception):
    """Base exception for all application errors."""

    def __init__(self, message: str, details: dict | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class EntityNotFoundError(BaseAppException):
    """Raised when an entity is not found."""

    def __init__(self, entity_name: str, identifier: str | int):
        super().__init__(
            message=f"{entity_name} con identificador '{identifier}' no encontrado",
            details={"entity": entity_name, "identifier": identifier},
        )


class StockInsuficienteError(BaseAppException):
    """Raised when there is not enough stock."""

    def __init__(self, codigo: str, solicitado: int, disponible: int):
        super().__init__(
            message=f"Stock insuficiente para '{codigo}'. Solicitado: {solicitado}, Disponible: {disponible}",
            details={
                "codigo": codigo,
                "solicitado": solicitado,
                "disponible": disponible,
            },
        )


class TransicionEstadoInvalidaError(BaseAppException):
    """Raised when a state transition is not valid."""

    def __init__(self, estado_actual: str, estado_destino: str):
        super().__init__(
            message=f"Transición de estado inválida: {estado_actual} -> {estado_destino}",
            details={"estado_actual": estado_actual, "estado_destino": estado_destino},
        )


class OrdenNoModificableError(BaseAppException):
    """Raised when trying to modify a non-draft order."""

    def __init__(self, numero_orden: str, estado: str):
        super().__init__(
            message=f"La orden '{numero_orden}' no puede modificarse en estado '{estado}'",
            details={"numero_orden": numero_orden, "estado": estado},
        )


class DuplicateEntityError(BaseAppException):
    """Raised when trying to create a duplicate entity."""

    def __init__(self, entity_name: str, field: str, value: str):
        super().__init__(
            message=f"{entity_name} con {field}='{value}' ya existe",
            details={"entity": entity_name, "field": field, "value": value},
        )


class OrdenVaciaError(BaseAppException):
    """Raised when trying to confirm an empty order."""

    def __init__(self, numero_orden: str):
        super().__init__(
            message=f"La orden '{numero_orden}' no tiene items y no puede ser confirmada",
            details={"numero_orden": numero_orden},
        )


class TicketsNoCompletadosError(BaseAppException):
    """Raised when trying to deliver an order with incomplete tickets."""

    def __init__(self, numero_orden: str, pendientes: int):
        super().__init__(
            message=f"La orden '{numero_orden}' tiene {pendientes} ticket(s) sin completar",
            details={"numero_orden": numero_orden, "pendientes": pendientes},
        )


class CapacidadInsuficienteError(BaseAppException):
    """Raised when a location doesn't have enough capacity."""

    def __init__(self, ubicacion_codigo: str, disponible: int, solicitado: int):
        super().__init__(
            message=f"Capacidad insuficiente en ubicación '{ubicacion_codigo}'. Disponible: {disponible}, Solicitado: {solicitado}",
            details={
                "ubicacion_codigo": ubicacion_codigo,
                "disponible": disponible,
                "solicitado": solicitado,
            },
        )
