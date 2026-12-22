from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl, StringConstraints


class ItemModel(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    price: int = Field(gt=0, le=2_147_483_647)
    rate: float = Field(gt=0, allow_inf_nan=False)


CatalogLabel = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class ProductInput(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
    description: str = Field(default="", max_length=5000)
    category: CatalogLabel
    price: int = Field(gt=0, le=2_147_483_647)
    image_url: HttpUrl | None = None


class ProductSummary(ProductInput):
    id: UUID
    created_at: datetime | None


class ProductVariantInput(BaseModel):
    sku: CatalogLabel
    color: CatalogLabel
    size: CatalogLabel
    stock: int = Field(ge=0, le=2_147_483_647)


class ProductVariant(ProductVariantInput):
    id: UUID


class PublicVariant(BaseModel):
    id: UUID
    color: CatalogLabel
    size: CatalogLabel
    in_stock: bool


class ProductDetail(ProductSummary):
    variants: list[PublicVariant]


class ProductVisibility(BaseModel):
    is_active: bool


class ManagedProduct(ProductSummary, ProductVisibility):
    pass


class ManagedProductDetail(ManagedProduct):
    variants: list[ProductVariant]
