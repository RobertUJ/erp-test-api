"""Main API v1 router that combines all sub-routers."""

from fastapi import APIRouter

from presentation.api.v1.numero_parte_router import router as numero_parte_router
from presentation.api.v1.orden_compra_router import router as orden_compra_router
from presentation.api.v1.ticket_surtido_router import router as ticket_surtido_router
from presentation.api.v1.cedis import router as cedis_router
from presentation.api.v1.inventario_ubicacion import router as inventario_ubicacion_router

router = APIRouter(prefix="/api/v1")

router.include_router(numero_parte_router, prefix="/numeros-parte", tags=["Números de Parte"])
router.include_router(orden_compra_router, prefix="/ordenes-compra", tags=["Órdenes de Compra"])
router.include_router(ticket_surtido_router, prefix="/tickets-surtido", tags=["Tickets de Surtido"])
router.include_router(cedis_router, prefix="/cedis", tags=["Cedis"])
router.include_router(inventario_ubicacion_router, prefix="/inventario", tags=["Inventario por Ubicación"])
