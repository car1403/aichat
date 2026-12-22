from typing import Annotated

from pydantic import BaseModel, StringConstraints


class BoardModel(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    content: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
