"""Service for InventarioUbicacion business operations."""

from application.dto.inventario_ubicacion_dto import (
    ActualizarInventarioDTO,
    AsignarInventarioDTO,
    ConsumirInventarioDTO,
    ConsumoFIFODetalleDTO,
    ConsumoFIFOResponseDTO,
    InventarioUbicacionResponseDTO,
    ProductoEnUbicacionDTO,
    UbicacionConInventarioDTO,
    UbicacionDelProductoDTO,
)
from core.exceptions import CapacidadInsuficienteError, EntityNotFoundError, StockInsuficienteError
from domain.entities.inventario_ubicacion import InventarioUbicacion
from domain.repositories.inventario_ubicacion_repository import InventarioUbicacionRepository
from domain.repositories.numero_parte_repository import NumeroParteRepository
from domain.repositories.ubicacion_repository import UbicacionRepository


class InventarioUbicacionService:
    """Business logic for inventory location operations."""

    def __init__(
        self,
        inventario_repo: InventarioUbicacionRepository,
        numero_parte_repo: NumeroParteRepository,
        ubicacion_repo: UbicacionRepository,
    ):
        self.inventario_repo = inventario_repo
        self.numero_parte_repo = numero_parte_repo
        self.ubicacion_repo = ubicacion_repo

    def asignar_a_ubicacion(self, dto: AsignarInventarioDTO) -> InventarioUbicacionResponseDTO:
        """Assign inventory to a location with capacity validation (creates new lot for FIFO)."""
        # 1. Verify part number exists
        numero_parte = self.numero_parte_repo.get_by_id(dto.numero_parte_id)
        if not numero_parte:
            raise EntityNotFoundError("NumeroParte", dto.numero_parte_id)

        # 2. Verify location exists
        ubicacion = self.ubicacion_repo.get_by_id(dto.ubicacion_id)
        if not ubicacion:
            raise EntityNotFoundError("Ubicacion", dto.ubicacion_id)

        # 3. Get location capacity
        capacidad = ubicacion.capacidad

        # 4. Calculate current occupation (sum of all quantities in that location)
        ocupacion_actual = self.inventario_repo.get_total_cantidad_en_ubicacion(dto.ubicacion_id)

        # 5. Calculate available capacity
        disponible = capacidad - ocupacion_actual

        # 6. If requested quantity > available → raise CapacidadInsuficienteError
        if dto.cantidad > disponible:
            raise CapacidadInsuficienteError(
                ubicacion_codigo=ubicacion.codigo,
                disponible=disponible,
                solicitado=dto.cantidad,
            )

        # 7. Always create new inventory record (each entry is a new lot for FIFO)
        entity = InventarioUbicacion(
            numero_parte_id=dto.numero_parte_id,
            ubicacion_id=dto.ubicacion_id,
            cantidad=dto.cantidad,
        )
        entity = self.inventario_repo.create(entity)

        return self._build_response(entity)

    def obtener_inventario_ubicacion(self, ubicacion_id: int) -> UbicacionConInventarioDTO:
        """Get all inventory in a specific location."""
        # Verify location exists
        ubicacion = self.ubicacion_repo.get_by_id(ubicacion_id)
        if not ubicacion:
            raise EntityNotFoundError("Ubicacion", ubicacion_id)

        inventarios = self.inventario_repo.get_by_ubicacion_id(ubicacion_id)
        ocupacion_actual = self.inventario_repo.get_total_cantidad_en_ubicacion(ubicacion_id)

        productos = []
        for inv in inventarios:
            numero_parte = self.numero_parte_repo.get_by_id(inv.numero_parte_id)
            if numero_parte:
                productos.append(
                    ProductoEnUbicacionDTO(
                        inventario_id=inv.id,
                        numero_parte_id=inv.numero_parte_id,
                        numero_parte_codigo=numero_parte.codigo,
                        numero_parte_descripcion=numero_parte.descripcion,
                        cantidad=inv.cantidad,
                        fecha_ingreso=inv.fecha_ingreso,
                    )
                )

        return UbicacionConInventarioDTO(
            ubicacion_id=ubicacion.id,
            ubicacion_codigo=ubicacion.codigo,
            capacidad=ubicacion.capacidad,
            ocupacion_actual=ocupacion_actual,
            disponible=ubicacion.capacidad - ocupacion_actual,
            productos=productos,
        )

    def obtener_ubicaciones_producto(self, numero_parte_id: int) -> list[UbicacionDelProductoDTO]:
        """Get all locations where a product is stored."""
        # Verify part number exists
        numero_parte = self.numero_parte_repo.get_by_id(numero_parte_id)
        if not numero_parte:
            raise EntityNotFoundError("NumeroParte", numero_parte_id)

        inventarios = self.inventario_repo.get_by_numero_parte_id(numero_parte_id)

        ubicaciones = []
        for inv in inventarios:
            ubicacion = self.ubicacion_repo.get_by_id(inv.ubicacion_id)
            if ubicacion:
                cedis_nombre = None
                if ubicacion.cedis:
                    cedis_nombre = ubicacion.cedis.nombre

                ubicaciones.append(
                    UbicacionDelProductoDTO(
                        inventario_id=inv.id,
                        ubicacion_id=inv.ubicacion_id,
                        ubicacion_codigo=ubicacion.codigo,
                        cedis_nombre=cedis_nombre,
                        cantidad=inv.cantidad,
                        fecha_ingreso=inv.fecha_ingreso,
                    )
                )

        return ubicaciones

    def actualizar_cantidad(
        self, inventario_id: int, dto: ActualizarInventarioDTO
    ) -> InventarioUbicacionResponseDTO:
        """Update quantity for an existing inventory record."""
        entity = self.inventario_repo.get_by_id(inventario_id)
        if not entity:
            raise EntityNotFoundError("InventarioUbicacion", inventario_id)

        # Get location to validate capacity
        ubicacion = self.ubicacion_repo.get_by_id(entity.ubicacion_id)
        if not ubicacion:
            raise EntityNotFoundError("Ubicacion", entity.ubicacion_id)

        # Calculate occupation excluding current record
        ocupacion_actual = self.inventario_repo.get_total_cantidad_en_ubicacion(entity.ubicacion_id)
        ocupacion_sin_actual = ocupacion_actual - entity.cantidad

        # Calculate available capacity
        disponible = ubicacion.capacidad - ocupacion_sin_actual

        # Validate capacity
        if dto.cantidad > disponible:
            raise CapacidadInsuficienteError(
                ubicacion_codigo=ubicacion.codigo,
                disponible=disponible,
                solicitado=dto.cantidad,
            )

        entity.cantidad = dto.cantidad
        entity = self.inventario_repo.update(entity)

        return self._build_response(entity)

    def remover_de_ubicacion(self, inventario_id: int) -> bool:
        """Remove a product from a location."""
        entity = self.inventario_repo.get_by_id(inventario_id)
        if not entity:
            raise EntityNotFoundError("InventarioUbicacion", inventario_id)

        return self.inventario_repo.delete(inventario_id)

    def consumir_fifo(self, dto: ConsumirInventarioDTO) -> ConsumoFIFOResponseDTO:
        """Consume inventory using FIFO (First In, First Out) method."""
        # 1. Verify part number exists
        numero_parte = self.numero_parte_repo.get_by_id(dto.numero_parte_id)
        if not numero_parte:
            raise EntityNotFoundError("NumeroParte", dto.numero_parte_id)

        # 2. Get total available stock
        stock_total = self.inventario_repo.get_stock_by_numero_parte_id(dto.numero_parte_id)
        if stock_total < dto.cantidad:
            raise StockInsuficienteError(
                numero_parte_codigo=numero_parte.codigo,
                disponible=stock_total,
                solicitado=dto.cantidad,
            )

        # 3. Get inventory records ordered by fecha_ingreso (oldest first)
        inventarios = self.inventario_repo.get_by_numero_parte_fifo(dto.numero_parte_id)

        # 4. Consume from oldest lots first
        cantidad_restante = dto.cantidad
        detalles = []

        for inv in inventarios:
            if cantidad_restante <= 0:
                break

            ubicacion = self.ubicacion_repo.get_by_id(inv.ubicacion_id)
            ubicacion_codigo = ubicacion.codigo if ubicacion else "N/A"

            if inv.cantidad <= cantidad_restante:
                # Consume entire lot
                cantidad_consumida = inv.cantidad
                cantidad_restante -= cantidad_consumida
                inv.cantidad = 0
                self.inventario_repo.update(inv)
                # Delete empty records
                self.inventario_repo.delete(inv.id)
            else:
                # Partial consumption
                cantidad_consumida = cantidad_restante
                inv.cantidad -= cantidad_consumida
                cantidad_restante = 0
                self.inventario_repo.update(inv)

            detalles.append(
                ConsumoFIFODetalleDTO(
                    inventario_id=inv.id,
                    ubicacion_codigo=ubicacion_codigo,
                    fecha_ingreso=inv.fecha_ingreso,
                    cantidad_consumida=cantidad_consumida,
                    cantidad_restante=inv.cantidad,
                )
            )

        return ConsumoFIFOResponseDTO(
            numero_parte_id=dto.numero_parte_id,
            numero_parte_codigo=numero_parte.codigo,
            cantidad_solicitada=dto.cantidad,
            cantidad_consumida=dto.cantidad - cantidad_restante,
            detalles=detalles,
        )

    def _build_response(self, entity: InventarioUbicacion) -> InventarioUbicacionResponseDTO:
        """Build response DTO from entity."""
        numero_parte = self.numero_parte_repo.get_by_id(entity.numero_parte_id)
        ubicacion = self.ubicacion_repo.get_by_id(entity.ubicacion_id)

        return InventarioUbicacionResponseDTO(
            id=entity.id,
            numero_parte_id=entity.numero_parte_id,
            ubicacion_id=entity.ubicacion_id,
            cantidad=entity.cantidad,
            fecha_ingreso=entity.fecha_ingreso,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            numero_parte_codigo=numero_parte.codigo if numero_parte else None,
            numero_parte_descripcion=numero_parte.descripcion if numero_parte else None,
            ubicacion_codigo=ubicacion.codigo if ubicacion else None,
        )
