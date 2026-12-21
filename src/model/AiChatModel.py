# AiChatModel.py

from pydantic import BaseModel, Field

class AiChatModel(BaseModel):
    user_id: str = Field(min_length = 1)
    question: str = Field(min_length = 1)