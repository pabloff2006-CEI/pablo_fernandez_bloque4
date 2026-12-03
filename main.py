"""Punto de entrada de la API REST"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.database import initialize_database
from app.logic import create_item, get_item, get_items, remove_item, replace_item
from app.logging_config import logger
from app.modelos import ItemCreate, ItemResponse

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa la bd y registra ciclo de vida"""

    initialize_database()
    logger.info("API iniciada correctamente. BD lista")
    yield
    logger.info("API detenida")


app = FastAPI(
    title="API de Catálogo digital",
    description="API REST para practica del pec 04",
    version="1.0.0",
    lifespan=lifespan,
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Registra las peticiones con datos incorrectos y devuelve un 422."""
    logger.warning(
        "Datos de petición no válidos | método=%s | ruta=%s | errores=%s",
        request.method,
        request.url.path,
        exc.errors(),
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": jsonable_encoder(exc.errors())},
    )


@app.exception_handler(Exception)
async def unexpected_exception_handler(request: Request, exc: Exception):
    """Registra errores inesperados y devuelve una respuesta genérica 500."""
    logger.exception(
        "Error interno no controlado | método=%s | ruta=%s",
        request.method,
        request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Error interno del servidor"},
    )



@app.get("/", tags=["Inicio"])
def home():
    """Devuelve un mensaje de bienvenida y la ruta docs"""
    return {"mensaje": "API del catalogo digital", "documentacion": "/docs"}


@app.post(
    "/items",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Elementos"],
)
def create_catalog_item(item_data: ItemCreate):
    """Registra un nuevo elemento en el catálogo."""
    item = create_item(item_data)
    logger.info("Elemento creado | id=%s | nombre=%s", item.id, item.nombre)
    return item


@app.get("/items", response_model=list[ItemResponse], tags=["Elementos"])
def read_catalog_items():
    """Devuelve todos los elementos almacenados."""
    items = get_items()
    logger.info("Listado de elementos consultado | cantidad=%s", len(items))
    return items


@app.get("/items/{item_id}", response_model=ItemResponse, tags=["Elementos"])
def read_catalog_item(item_id: int):
    """Devuelve el elemento solicitado y si no existe 404"""
    item = get_item(item_id)

    if item is None:
        logger.warning("Consulta de elemento inexistente | id=%s", item_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Elemento no encontrado"
        )

    logger.info("Elemento consultado | id=%s", item_id)
    return item


@app.put("/items/{item_id}", response_model=ItemResponse, tags=["Elementos"])
def update_catalog_item(item_id: int, item_data: ItemCreate):
    """Reemplaza los datos de un elemento existente."""
    item = replace_item(item_id, item_data)

    if item is None:
        logger.warning("Actualización de elemento inexistente | id=%s", item_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Elemento no encontrado",
        )

    logger.info("Elemento actualizado | id=%s | nombre=%s", item.id, item.nombre)
    return item


@app.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Elementos"],
)
def delete_catalog_item(item_id: int):
    """Elimina por completo un elemento del catalogo"""
    if not remove_item(item_id):
        logger.warning("Eliminación de elemento inexistente | id=%s", item_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Elemento no encontrado",
        )

    logger.info("Elemento eliminado | id=%s", item_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)