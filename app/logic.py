"""Logica de negocio y operaciones entre bd e items"""

from app import database
from app.modelos import Item, ItemCreate

def _to_item(record) -> Item:
    """Convierte un registro de la base de datos en un objeto Item"""
    return Item(
        id=record[0],
        nombre=record[1],
        descripcion=record[2],
        categoria=record[3]
    )

def create_item(item_data: ItemCreate) -> Item:
    """Crea un elemento y devuelve el objeto persistido"""

    record = database.insert_item(
        item_data.nombre, item_data.descripcion, item_data.categoria
    )

    return _to_item(record)

def get_items() -> list[Item]:
    """Obtiene el catálogo completo como lista de objetos Item"""
    return [_to_item(record) for record in database.select_all_items()] 

def get_item(item_id: int) -> Item | None:
    """Obtiene un elemento por ID o None cuando no está registrado."""
    record = database.select_item_by_id(item_id)
    return _to_item(record) if record is not None else None

def replace_item(item_id: int, item_data: ItemCreate) -> Item | None:
    """Sustituye los datos editables de un elemento ya creado"""
    record = database.update_item(
        item_id, item_data.nombre, item_data.descripcion, item_data.categoria
    )
    return _to_item(record) if record is not None else None

def remove_item(item_id: int) -> bool:
    """Elimina un elemento y si no existe el ID devuelve False"""

    return database.delete_item(item_id)