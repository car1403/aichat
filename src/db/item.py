from fastapi import HTTPException

from src.api.db_api import execute_query, require_record
from src.db.board import SupabaseStore

store = SupabaseStore("item")

PRODUCT_FIELDS = "id,name,description,category,price,image_url,created_at"
MANAGED_PRODUCT_FIELDS = PRODUCT_FIELDS + ",is_active"
VARIANT_FIELDS = "id,sku,color,size,stock"


def list_products(client, *, category=None, sort="newest", offset=0, limit=24, include_inactive=False):
    fields = MANAGED_PRODUCT_FIELDS if include_inactive else PRODUCT_FIELDS
    query = client.table("product").select(fields)
    if not include_inactive:
        query = query.eq("is_active", True)
    if category is not None:
        query = query.eq("category", category)
    if sort == "newest":
        query = query.order("created_at", desc=True, nullsfirst=False)
    else:
        query = query.order("price", desc=sort == "price_desc")
    query = query.order("id").range(offset, offset + limit - 1)
    return execute_query(query)


def get_product(client, product_id, *, include_inactive=False):
    fields = MANAGED_PRODUCT_FIELDS if include_inactive else PRODUCT_FIELDS
    variant_fields = VARIANT_FIELDS if include_inactive else "id,color,size,stock"
    query = client.table("product").select(f"{fields},variants:product_variant({variant_fields})")
    query = query.eq("id", product_id)
    if not include_inactive:
        query = query.eq("is_active", True)
    product = require_record(execute_query(query.limit(1)))
    if not include_inactive:
        product = {
            **product,
            "variants": [
                {**option, "in_stock": option["stock"] > 0}
                for option in product["variants"]
            ],
        }
    return product


def create_product(client, record):
    return require_record(execute_query(client.table("product").insert(record)))


def update_product(client, product_id, record):
    query = client.table("product").update(record).eq("id", product_id)
    return require_record(execute_query(query))


def set_product_visibility(client, product_id, is_active):
    if is_active:
        product = get_product(client, product_id, include_inactive=True)
        if not product["variants"]:
            raise HTTPException(409, "게시하려면 색상과 사이즈 옵션을 먼저 등록하세요.")
    return update_product(client, product_id, {"is_active": is_active})


def create_variant(client, product_id, record):
    parent = client.table("product").select("id").eq("id", product_id).limit(1)
    require_record(execute_query(parent))
    query = client.table("product_variant").insert({"product_id": product_id, **record})
    return require_record(execute_query(query))


def update_variant(client, product_id, variant_id, record):
    query = client.table("product_variant").update(record).eq("product_id", product_id).eq("id", variant_id)
    return require_record(execute_query(query))
