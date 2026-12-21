# ItemModel.py

from pydantic import BaseModel, Field

class ItemModel(BaseModel):
    name: str = Field(min_length = 1) 
    price: int = Field(gt= 0)
    rate: float = Field(gt= 0)