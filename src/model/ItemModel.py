from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


class ItemModel(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    price: int = Field(gt=0, le=2_147_483_647)
    rate: float = Field(gt=0, allow_inf_nan=False)
