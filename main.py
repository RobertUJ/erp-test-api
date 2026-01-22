"""Main FastAPI application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from core.db import init_db
from core.exceptions import (
    BaseAppException,
    CapacidadInsuficienteError,
    DuplicateEntityError,
    EntityNotFoundError,
    OrdenNoModificableError,
    OrdenVaciaError,
    StockInsuficienteError,
    TicketsNoCompletadosError,
    TransicionEstadoInvalidaError,
)
from presentation.api.v1.router import router as v1_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    init_db()
    yield


app = FastAPI(
    title="ERP System API",
    description="Sistema de gestión de órdenes de compra con control de inventario",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware - permite peticiones desde cualquier origen (desarrollo)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(EntityNotFoundError)
async def entity_not_found_handler(request: Request, exc: EntityNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"error": exc.message, "details": exc.details},
    )


@app.exception_handler(DuplicateEntityError)
async def duplicate_entity_handler(request: Request, exc: DuplicateEntityError):
    return JSONResponse(
        status_code=409,
        content={"error": exc.message, "details": exc.details},
    )


@app.exception_handler(StockInsuficienteError)
async def stock_insuficiente_handler(request: Request, exc: StockInsuficienteError):
    return JSONResponse(
        status_code=400,
        content={"error": exc.message, "details": exc.details},
    )


@app.exception_handler(TransicionEstadoInvalidaError)
async def transicion_invalida_handler(
    request: Request, exc: TransicionEstadoInvalidaError
):
    return JSONResponse(
        status_code=400,
        content={"error": exc.message, "details": exc.details},
    )


@app.exception_handler(OrdenNoModificableError)
async def orden_no_modificable_handler(
    request: Request, exc: OrdenNoModificableError
):
    return JSONResponse(
        status_code=400,
        content={"error": exc.message, "details": exc.details},
    )


@app.exception_handler(OrdenVaciaError)
async def orden_vacia_handler(request: Request, exc: OrdenVaciaError):
    return JSONResponse(
        status_code=400,
        content={"error": exc.message, "details": exc.details},
    )


@app.exception_handler(TicketsNoCompletadosError)
async def tickets_no_completados_handler(
    request: Request, exc: TicketsNoCompletadosError
):
    return JSONResponse(
        status_code=400,
        content={"error": exc.message, "details": exc.details},
    )


@app.exception_handler(CapacidadInsuficienteError)
async def capacidad_insuficiente_handler(
    request: Request, exc: CapacidadInsuficienteError
):
    return JSONResponse(
        status_code=400,
        content={"error": exc.message, "details": exc.details},
    )


@app.exception_handler(BaseAppException)
async def base_exception_handler(request: Request, exc: BaseAppException):
    return JSONResponse(
        status_code=400,
        content={"error": exc.message, "details": exc.details},
    )


# Include routers
app.include_router(v1_router)


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {"status": "ok", "message": "ERP System API is running"}
