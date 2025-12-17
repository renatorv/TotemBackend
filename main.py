from datetime import datetime
from typing import List, Annotated

from fastapi import FastAPI, HTTPException
from fastapi.params import Depends
from pydantic import BaseModel, Field
from starlette import status


app = FastAPI()


db_stores = []

class Product(BaseModel):
    name: str
    description: str
    price: float

class StoreBase(BaseModel):
    name: str = Field(min_length=3, max_length=20)
    location: str | None = None


class Store(StoreBase):
    id: int


class DbStore(Store):
    created_at: datetime = datetime.now()


class CreateStore(StoreBase):
    pass

class PathStore(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=20)
    location: str | None = None


@app.post("/stores", response_model=Store)
def create_store(store: CreateStore):
    """Aqui deve-se passar um objeto Store no Body da requisição"""
    db_store = DbStore(id=len(db_stores), **store.model_dump())
    db_stores.append(db_store)
    return db_store


@app.get("/stores", response_model=List[Store])
def list_stores():
    """Lista todas as lojas criadas"""
    return db_stores


@app.get("/stores/{store_id}", response_model=Store)
def get_store(store_id: int):
    try:
        return db_stores[store_id]
    except IndexError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")


@app.put("/stores/{store_id}", response_model=Store)
def update_store(store_id: int, store: CreateStore):
    try:
        db_store = DbStore(id=store_id, **store.model_dump())
        db_stores[store_id] = db_store
        return db_store
    except IndexError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")


@app.patch("/stores/{store_id}", response_model=Store)
def patch_store(store_id: int, store: PathStore):
    try:
        db_store = db_stores[store_id]
    except IndexError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")

    if store.name:
        db_store.name = store.name
    if store.location:
        db_store.location = store.location

    return db_store


@app.delete("/stores/{store_id}")
def delete_store(store_id: int):
    try:
        db_stores.pop(store_id)
    except IndexError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")

    return {"message": "Store deleted successfully"}


def get_store_dep(store_id: int) -> DbStore:
    try:
        return db_stores[store_id]
    except IndexError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")


def get_current_user():
    pass


@app.post("/stores/{store_id}/products")
def create_store(
        store: Annotated[DbStore, Depends(get_store_dep)],
        # user: Annotated[User, Depends(get_current_user)],
        product: Product
):
    # Criar produto
    return product