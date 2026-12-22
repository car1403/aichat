from typing import Annotated, Literal
from uuid import UUID

from fastapi import Depends, FastAPI, Query
from supabase import Client

from src.api.auth_api import require_shop_admin
from src.api.db_api import get_public_client
from src.db import item as catalog
from src.db.item import store
from src.model.ItemModel import (
    ItemModel,
    ManagedProduct,
    ManagedProductDetail,
    ProductDetail,
    ProductInput,
    ProductSummary,
    ProductVariant,
    ProductVariantInput,
    ProductVisibility,
)

app = FastAPI()
CatalogClient = Annotated[Client, Depends(get_public_client)]
CatalogOffset = Annotated[int, Query(ge=0, le=100_000)]
CatalogLimit = Annotated[int, Query(ge=1, le=100)]
ShopAdmin = Depends(require_shop_admin)


@app.get("/get/{item_id}")
def item_get(item_id: str):
    return store.get(item_id)


@app.get("/getall")
def item_getall():
    return store.list()


@app.post("/create")
def item_create(payload: ItemModel):
    return store.create(payload.model_dump())


@app.delete("/delete/{item_id}")
def item_delete(item_id: str):
    return store.delete(item_id)


@app.put("/modify/{item_id}")
def item_modify(item_id: str, payload: ItemModel):
    return store.update(item_id, payload.model_dump())


@app.get("/catalog", response_model=list[ProductSummary], summary="공개 상품 목록")
def catalog_list(
    client: CatalogClient,
    category: Annotated[str | None, Query(min_length=1, max_length=80)] = None,
    sort: Literal["newest", "price_asc", "price_desc"] = "newest",
    offset: CatalogOffset = 0,
    limit: CatalogLimit = 24,
):
    return catalog.list_products(client, category=category, sort=sort, offset=offset, limit=limit)


@app.get("/catalog/admin/products", response_model=list[ManagedProduct], dependencies=[ShopAdmin], summary="관리용 상품 목록")
def catalog_admin_list(client: CatalogClient, offset: CatalogOffset = 0, limit: CatalogLimit = 24):
    return catalog.list_products(client, offset=offset, limit=limit, include_inactive=True)


@app.get("/catalog/admin/products/{product_id}", response_model=ManagedProductDetail, dependencies=[ShopAdmin], summary="관리용 상품 상세")
def catalog_admin_detail(product_id: UUID, client: CatalogClient):
    return catalog.get_product(client, str(product_id), include_inactive=True)


@app.post("/catalog/admin/products", response_model=ManagedProduct, status_code=201, dependencies=[ShopAdmin], summary="상품 등록")
def catalog_create_product(payload: ProductInput, client: CatalogClient):
    return catalog.create_product(client, payload.model_dump(mode="json"))


@app.put("/catalog/admin/products/{product_id}", response_model=ManagedProduct, dependencies=[ShopAdmin], summary="상품 수정")
def catalog_update_product(product_id: UUID, payload: ProductInput, client: CatalogClient):
    return catalog.update_product(client, str(product_id), payload.model_dump(mode="json"))


@app.patch("/catalog/admin/products/{product_id}/visibility", response_model=ManagedProduct, dependencies=[ShopAdmin], summary="상품 게시 또는 숨김")
def catalog_set_visibility(product_id: UUID, payload: ProductVisibility, client: CatalogClient):
    return catalog.set_product_visibility(client, str(product_id), payload.is_active)


@app.post("/catalog/admin/products/{product_id}/variants", response_model=ProductVariant, status_code=201, dependencies=[ShopAdmin], summary="상품 옵션 등록")
def catalog_create_variant(product_id: UUID, payload: ProductVariantInput, client: CatalogClient):
    return catalog.create_variant(client, str(product_id), payload.model_dump())


@app.put("/catalog/admin/products/{product_id}/variants/{variant_id}", response_model=ProductVariant, dependencies=[ShopAdmin], summary="상품 옵션과 재고 수정")
def catalog_update_variant(product_id: UUID, variant_id: UUID, payload: ProductVariantInput, client: CatalogClient):
    return catalog.update_variant(client, str(product_id), str(variant_id), payload.model_dump())


@app.get("/catalog/{product_id}", response_model=ProductDetail, summary="공개 상품 상세와 옵션")
def catalog_detail(product_id: UUID, client: CatalogClient):
    return catalog.get_product(client, str(product_id))
